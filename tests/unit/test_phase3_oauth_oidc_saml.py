import logging
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlparse

from authlib.integrations.base_client.errors import MismatchingStateError

from powerdnsadmin.models.role import Role
from powerdnsadmin.models.user import User


def test_ensure_openid_scope_adds_required_scope():
    from powerdnsadmin.services.oidc import _ensure_openid_scope

    assert _ensure_openid_scope("email profile") == "openid email profile"
    assert _ensure_openid_scope("openid email profile") == "openid email profile"
    assert _ensure_openid_scope("profile openid-custom") == "openid profile openid-custom"
    assert _ensure_openid_scope("") == "openid"
    assert _ensure_openid_scope(None) == "openid"


def test_merge_oidc_claims_combines_userinfo_and_id_token():
    from powerdnsadmin.services.oidc import merge_oidc_claims

    token = {
        "access_token": "tok",
        "userinfo": {"sub": "123", "preferred_username": "alice", "email": "alice@idtoken"},
    }
    merged = merge_oidc_claims(token, {"email": "alice@userinfo", "given_name": "Alice"})
    assert merged == {
        "sub": "123",
        "preferred_username": "alice",
        "email": "alice@userinfo",
        "given_name": "Alice",
    }
    assert merge_oidc_claims({"access_token": "tok"}, {"sub": "123"}) == {"sub": "123"}


def test_update_token_callbacks_accept_kwargs_and_preserve_tokens(app):
    from powerdnsadmin.services.oidc import oidc_oauth
    from powerdnsadmin.services.github import github_oauth
    from powerdnsadmin.services.google import google_oauth

    setting_values = {
        "oidc_oauth_enabled": True,
        "oidc_oauth_key": "k",
        "oidc_oauth_secret": "s",
        "oidc_oauth_api_url": "https://idp.example/",
        "oidc_oauth_scope": "email",
        "oidc_oauth_auto_configure": False,
        "oidc_oauth_token_url": "https://idp.example/token",
        "oidc_oauth_authorize_url": "https://idp.example/auth",
        "github_oauth_enabled": True,
        "github_oauth_key": "k",
        "github_oauth_secret": "s",
        "github_oauth_api_url": "https://api.github.com/",
        "github_oauth_scope": "user:email",
        "github_oauth_auto_configure": False,
        "github_oauth_token_url": "https://github.com/token",
        "github_oauth_authorize_url": "https://github.com/auth",
        "google_oauth_enabled": True,
        "google_oauth_client_id": "k",
        "google_oauth_client_secret": "s",
        "google_base_url": "https://www.googleapis.com/",
        "google_oauth_scope": "email",
        "google_oauth_auto_configure": False,
        "google_token_url": "https://oauth2.googleapis.com/token",
        "google_authorize_url": "https://accounts.google.com/auth",
    }

    captured = {}

    class FakeOAuthClient:
        def register(self, name, **kwargs):
            captured[name] = kwargs
            return MagicMock()

    with (
        app.test_request_context("/"),
        patch("powerdnsadmin.services.oidc.Setting") as s1,
        patch("powerdnsadmin.services.github.Setting") as s2,
        patch("powerdnsadmin.services.google.Setting") as s3,
        patch("powerdnsadmin.services.oidc.authlib_oauth_client", FakeOAuthClient()),
        patch("powerdnsadmin.services.github.authlib_oauth_client", FakeOAuthClient()),
        patch("powerdnsadmin.services.google.authlib_oauth_client", FakeOAuthClient()),
    ):
        for s in (s1, s2, s3):
            s.return_value.get.side_effect = lambda key: setting_values.get(key, "")

        oidc_oauth()
        github_oauth()
        google_oauth()

        from flask import session

        session["oidc_token"] = {"access_token": "old", "refresh_token": "rt_session"}
        merged = captured["oidc"]["update_token"]({"access_token": "fresh"}, refresh_token="rt_kwarg")
        assert merged["access_token"] == "fresh"
        assert merged["refresh_token"] == "rt_session"

        # Empty session accepts refresh_token kwarg without raising TypeError
        session.clear()
        for provider, sess_key in (("oidc", "oidc_token"), ("github", "github_token"), ("google", "google_token")):
            res = captured[provider]["update_token"]({"access_token": "tok2"}, refresh_token="kw_rt")
            assert res == {"access_token": "tok2", "refresh_token": "kw_rt"}
            assert session[sess_key] == res


def test_oauth_callbacks_are_static_routes_and_prevent_reflected_xss(app, client):
    # Ensure app has already served requests before checking OAuth callbacks (Flask 3 setup check)
    assert client.get("/ping").status_code == 200

    for path, mod_attr, flag_key in (
        ("/oidc/authorized", "oidc", "oidc_oauth_enabled"),
        ("/google/authorized", "google", "google_oauth_enabled"),
        ("/github/authorized", "github", "github_oauth_enabled"),
        ("/azure/authorized", "azure", "azure_oauth_enabled"),
    ):
        fake_client = MagicMock()
        fake_client.authorize_access_token.return_value = None
        with (
            patch(f"powerdnsadmin.routes.index.{mod_attr}", fake_client),
            patch("powerdnsadmin.routes.index._modules_registered", True),
            patch("powerdnsadmin.routes.index.Setting") as mock_setting,
        ):
            mock_setting.return_value.get.side_effect = lambda key, fk=flag_key: True if key == fk else (10 if key == "session_timeout" else False)
            res = client.get(
                f"{path}?error=%3Cscript%3Ealert(1)%3C%2Fscript%3E&error_reason=%3Csvg%3E&error_description=%3Cb%3Exss%3C%2Fb%3E"
            )
            assert res.status_code in (302, 400)
            assert b"<script>alert(1)</script>" not in res.data
            assert b"<b>xss</b>" not in res.data


def test_oauth_callback_handles_mismatching_state_gracefully(app, client):
    fake_oidc = MagicMock()
    fake_oidc.authorize_access_token.side_effect = MismatchingStateError()
    with (
        patch("powerdnsadmin.routes.index.oidc", fake_oidc),
        patch("powerdnsadmin.routes.index._modules_registered", True),
        patch("powerdnsadmin.routes.index.Setting") as mock_setting,
    ):
        mock_setting.return_value.get.side_effect = lambda key: True if key == "oidc_oauth_enabled" else (10 if key == "session_timeout" else False)
        res = client.get("/oidc/authorized")
        assert res.status_code in (200, 302, 400)
        assert res.status_code != 500


def test_oidc_login_uses_discovery_userinfo_merges_id_token_and_handles_missing_username(app, client, initial_data):
    uname = "p3-oidc-user"
    with app.app_context():
        role = Role.query.filter_by(name="User").one()
        u = User(username=uname, email=f"{uname}@example.com", role_id=role.id, reload_info=False)
        u.create_user()

    try:
        fake_oidc = MagicMock()
        fake_oidc.load_server_metadata.return_value = {"userinfo_endpoint": "https://idp.example/userinfo"}
        fake_resp = MagicMock()
        fake_resp.json.return_value = {"given_name": "Oidc", "family_name": "User", "email": f"{uname}@example.com"}
        fake_oidc.get.return_value = fake_resp

        def _setting_map(key):
            return {
                "maintenance": False,
                "session_timeout": 10,
                "oidc_oauth_enabled": True,
                "oidc_oauth_username": "preferred_username",
                "oidc_oauth_firstname": "given_name",
                "oidc_oauth_last_name": "family_name",
                "oidc_oauth_email": "email",
            }.get(key, "")

        # 1. preferred_username arrives via id_token userinfo while HTTP userinfo omits it
        with client.session_transaction() as sess:
            sess["oidc_token"] = {"access_token": "a", "userinfo": {"preferred_username": uname}}
        with (
            patch("powerdnsadmin.routes.index.oidc", fake_oidc),
            patch("powerdnsadmin.routes.index._modules_registered", True),
            patch("powerdnsadmin.routes.index.Setting") as mock_setting,
        ):
            mock_setting.return_value.get.side_effect = _setting_map
            res = client.get("/login")
            assert res.status_code == 302
            assert res.headers["Location"].endswith("/")

        # 2. Username claim completely absent -> clears oidc_token & redirects safely (no KeyError 500)
        client.get("/logout")
        fake_resp.json.return_value = {"given_name": "OnlyName"}
        with client.session_transaction() as sess:
            sess["oidc_token"] = {"access_token": "a"}
        with (
            patch("powerdnsadmin.routes.index.oidc", fake_oidc),
            patch("powerdnsadmin.routes.index._modules_registered", True),
            patch("powerdnsadmin.routes.index.Setting") as mock_setting,
        ):
            mock_setting.return_value.get.side_effect = _setting_map
            res_missing = client.get("/login")
            assert res_missing.status_code == 302
            with client.session_transaction() as sess:
                assert "oidc_token" not in sess
    finally:
        with app.app_context():
            row = User.query.filter_by(username=uname).first()
            if row:
                row.delete()


def test_saml_logout_redirects_to_index_login_and_logout_logs_username_and_oidc_params(app, client, initial_data, test_user, caplog):
    # 1. saml_logout must not raise BuildError for url_for('login')
    fake_auth = MagicMock()
    fake_auth.process_slo.return_value = None
    fake_auth.get_errors.return_value = []
    fake_saml = MagicMock()
    fake_saml.prepare_flask_request.return_value = {}
    fake_saml.init_saml_auth.return_value = fake_auth
    with (
        patch("powerdnsadmin.routes.index.saml", fake_saml),
        patch("powerdnsadmin.routes.index._modules_registered", True),
    ):
        res_slo = client.get("/saml/sls")
        assert res_slo.status_code == 302
        assert res_slo.headers["Location"].endswith("/login")

    # 2. logout() logs username before clear_session() & uses OIDC RP-Initiated Logout parameters
    with app.app_context():
        uid = User.query.filter_by(username=test_user).one().id
    with client.session_transaction() as sess:
        sess["_user_id"] = str(uid)
        sess["_fresh"] = True
        sess["oidc_token"] = {"access_token": "a", "id_token": "id-jwt-123"}

    app.config["REMOTE_USER_ENABLED"] = True
    app.config["REMOTE_USER_LOGOUT_URL"] = "https://sso.example/out"
    try:
        with (
            caplog.at_level(logging.DEBUG),
            patch("powerdnsadmin.routes.index.Setting") as mock_setting,
        ):
            mock_setting.return_value.get.side_effect = lambda key: {
                "maintenance": False,
                "session_timeout": 10,
                "oidc_oauth_logout_url": "https://idp.example/logout",
                "oidc_oauth_key": "client-1",
            }.get(key, "")
            res_out = client.get("/logout")
            assert res_out.status_code == 302
            assert test_user in caplog.text
            assert 'remote user "Anonymous"' not in caplog.text

        # Test OIDC redirect query uses post_logout_redirect_uri when not overridden by REMOTE_USER_LOGOUT_URL
        app.config["REMOTE_USER_ENABLED"] = False
        with client.session_transaction() as sess:
            sess["_user_id"] = str(uid)
            sess["oidc_token"] = {"access_token": "a", "id_token": "id-jwt-123"}
        with patch("powerdnsadmin.routes.index.Setting") as mock_setting:
            mock_setting.return_value.get.side_effect = lambda key: {
                "maintenance": False,
                "session_timeout": 10,
                "oidc_oauth_logout_url": "https://idp.example/logout",
                "oidc_oauth_key": "client-1",
            }.get(key, "")
            res_oidc_out = client.get("/logout")
            assert res_oidc_out.status_code == 302
            parsed = urlparse(res_oidc_out.headers["Location"])
            qs = parse_qs(parsed.query)
            assert "post_logout_redirect_uri" in qs
            assert qs.get("id_token_hint") == ["id-jwt-123"]
            assert qs.get("client_id") == ["client-1"]
    finally:
        app.config["REMOTE_USER_ENABLED"] = False
        app.config.pop("REMOTE_USER_LOGOUT_URL", None)
