import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from powerdnsadmin.lib import helper
from powerdnsadmin.models.api_key import ApiKey
from powerdnsadmin.models.role import Role
from powerdnsadmin.models.user import User


def _fake_escape_filter_chars(value):
    escaped = value
    for src, dst in (("\\", "\\5c"), ("*", "\\2a"), ("(", "\\28"), (")", "\\29"), ("\x00", "\\00")):
        escaped = escaped.replace(src, dst)
    return escaped


def _make_fake_ldap():
    fake_filter = SimpleNamespace(escape_filter_chars=_fake_escape_filter_chars)
    return SimpleNamespace(filter=fake_filter, SCOPE_SUBTREE=2, OPT_X_TLS_REQUIRE_CERT=0, OPT_X_TLS_NEVER=0)


def test_ldap_escape_filter_chars_requires_python_ldap():
    user = User(username="alice*)(|(uid=*))", reload_info=False)
    fake_ldap = _make_fake_ldap()

    with patch("powerdnsadmin.models.user.ldap", fake_ldap):
        escaped = user.escape_filter_chars("alice*)(|(uid=*))")
        assert escaped == "alice\\2a\\29\\28|\\28uid=\\2a\\29\\29"

    with patch("powerdnsadmin.models.user.ldap", None):
        with pytest.raises(RuntimeError, match="python-ldap is required"):
            user.escape_filter_chars("alice")


def test_ldap_read_entitlements_escapes_username_and_fails_closed(app):
    user = User(username="alice)(|(cn=*)", reload_info=False)
    fake_ldap = _make_fake_ldap()

    with app.app_context():
        with (
            patch("powerdnsadmin.models.user.ldap", fake_ldap),
            patch("powerdnsadmin.models.user.Setting") as mock_setting,
            patch.object(User, "ldap_search", return_value=[]) as mock_search,
        ):
            mock_setting.return_value.get.side_effect = lambda key: {
                "ldap_base_dn": "dc=example,dc=com",
                "ldap_filter_username": "uid",
                "ldap_filter_basic": "(objectClass=person)",
            }.get(key, "")

            assert user.read_entitlements("memberOf") == []
            called_filter = mock_search.call_args[0][0]
            assert called_filter == "(&(uid=alice\\29\\28|\\28cn=\\2a\\29)(objectClass=person))"

        with patch("powerdnsadmin.models.user.ldap", None):
            with pytest.raises(RuntimeError, match="python-ldap is required"):
                user.read_entitlements("memberOf")


def test_ldap_methods_fail_closed_without_python_ldap(app):
    user = User(username="alice", reload_info=False)
    with app.app_context():
        with patch("powerdnsadmin.models.user.ldap", None):
            for fn in (
                user.ldap_init_conn,
                lambda: user.ldap_search("(uid=alice)", "dc=example,dc=com"),
                lambda: user.ldap_auth("uid=alice", "secret"),
                lambda: user.is_validate("LDAP"),
            ):
                with pytest.raises(RuntimeError, match="python-ldap is required"):
                    fn()


def test_user_image_ldap_escapes_username_and_falls_back_when_ldap_missing(app, client):
    malicious_user = "alice*)(uid=*"
    fake_user = SimpleNamespace(
        id=1,
        username=malicious_user,
        email="",
        is_authenticated=True,
        is_active=True,
        is_anonymous=False,
        role=SimpleNamespace(name="User"),
        get_id=lambda: "1",
    )
    fake_ldap = _make_fake_ldap()

    with (
        patch("powerdnsadmin.routes.base.User") as mock_base_user,
        patch("powerdnsadmin.routes.user.current_user", fake_user),
        patch("powerdnsadmin.routes.user.Setting") as mock_setting,
        patch("powerdnsadmin.routes.user.User") as mock_route_user,
        patch("powerdnsadmin.routes.user.ldap", fake_ldap),
    ):
        mock_base_user.query.get.return_value = fake_user
        mock_setting.return_value.get.side_effect = lambda key: {
            "maintenance": False,
            "session_timeout": 10,
            "ldap_filter_username": "uid",
            "ldap_filter_basic": "(objectClass=person)",
            "ldap_base_dn": "dc=example,dc=com",
            "gravatar_enabled": False,
        }.get(key, "")
        mock_route_user.return_value.ldap_search.return_value = []

        with client.session_transaction() as sess:
            sess["_user_id"] = "1"
            sess["authentication_type"] = "LDAP"

        res = client.get("/user/image", query_string={"username": malicious_user})
        assert res.status_code == 200
        search_filter = mock_route_user.return_value.ldap_search.call_args[0][0]
        assert search_filter == "(&(uid=alice\\2a\\29\\28uid=\\2a)(objectClass=person))"

    with (
        patch("powerdnsadmin.routes.base.User") as mock_base_user,
        patch("powerdnsadmin.routes.user.current_user", fake_user),
        patch("powerdnsadmin.routes.user.Setting") as mock_setting,
        patch("powerdnsadmin.routes.user.User") as mock_route_user,
        patch("powerdnsadmin.routes.user.ldap", None),
    ):
        mock_base_user.query.get.return_value = fake_user
        mock_setting.return_value.get.side_effect = lambda key: {
            "maintenance": False,
            "session_timeout": 10,
            "gravatar_enabled": False,
        }.get(key, "")

        with client.session_transaction() as sess:
            sess["_user_id"] = "1"
            sess["authentication_type"] = "LDAP"

        res = client.get("/user/image", query_string={"username": malicious_user})
        assert res.status_code == 200
        mock_route_user.return_value.ldap_search.assert_not_called()


def test_forward_request_invalid_url_returns_response_with_status_code(app):
    with app.test_request_context("/api/v1/servers", method="GET"):
        with patch("powerdnsadmin.lib.helper.Setting") as mock_setting:
            mock_setting.return_value.get.side_effect = lambda key: {
                "pdns_api_url": "ftp://invalid-scheme",
                "pdns_api_key": "secret",
                "verify_ssl_connections": True,
            }.get(key, "")
            resp = helper.forward_request()
            assert resp.status_code == 500
            flask_resp, status_code = helper.make_forward_response(resp)
            assert status_code == 500
            assert flask_resp.mimetype == "application/json"
            assert json.loads(resp.content.decode("utf-8")) == {"error": "invalid backend API configuration"}


def test_make_forward_response_uses_jsonify_for_non_json_and_xss_payloads(app):
    with app.app_context():
        raw_html = MagicMock()
        raw_html.status_code = 400
        raw_html.content = b"<script>alert(document.domain)</script>"
        flask_resp, status_code = helper.make_forward_response(raw_html)
        assert status_code == 400
        assert flask_resp.mimetype == "application/json"
        assert flask_resp.get_json() == {"message": "<script>alert(document.domain)</script>"}

        json_resp = MagicMock()
        json_resp.status_code = 200
        json_resp.content = b'{"ok": true}'
        flask_json_resp, ok_status = helper.make_forward_response(json_resp)
        assert ok_status == 200
        assert flask_json_resp.mimetype == "application/json"
        assert flask_json_resp.get_json() == {"ok": True}

        empty_resp = MagicMock()
        empty_resp.status_code = 204
        empty_resp.content = b""
        body, status_204 = helper.make_forward_response(empty_resp)
        assert body == ""
        assert status_204 == 204


def test_api_blueprint_adds_nosniff_header_and_sanitizes_xss(app, client, admin_apikey):
    mock_api_resp = MagicMock()
    mock_api_resp.status_code = 200
    mock_api_resp.content = b'[{"id": "localhost"}]'

    with app.app_context():
        fake_apikey = ApiKey(desc="admin-key", role_name="Administrator", domains=[])
        fake_apikey.role = Role(name="Administrator")

    with (
        patch("powerdnsadmin.decorators.ApiKey") as mock_dec_apikey,
        patch("powerdnsadmin.decorators.Setting") as mock_dec_setting,
        patch("powerdnsadmin.routes.api.helper.forward_request", return_value=mock_api_resp),
    ):
        mock_dec_setting.return_value.get.return_value = False
        mock_dec_apikey.return_value.is_validate.return_value = fake_apikey

        res = client.get("/api/v1/servers", headers=admin_apikey)
        assert res.status_code == 200
        assert res.headers.get("X-Content-Type-Options") == "nosniff"
        assert res.mimetype == "application/json"

        mock_api_resp.status_code = 400
        mock_api_resp.content = b"<script>alert(1)</script>"
        xss_res = client.get("/api/v1/servers", headers=admin_apikey)
        assert xss_res.status_code == 400
        assert xss_res.headers.get("X-Content-Type-Options") == "nosniff"
        assert xss_res.mimetype == "application/json"
        assert xss_res.get_json() == {"message": "<script>alert(1)</script>"}
