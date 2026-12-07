import logging
import re
from base64 import b64encode
from pathlib import Path
from unittest.mock import patch

import pytest
from werkzeug.datastructures import MultiDict

from powerdnsadmin.models.api_key import ApiKey
from powerdnsadmin.models.base import db
from powerdnsadmin.models.domain import Domain
from powerdnsadmin.models.domain_user import DomainUser
from powerdnsadmin.models.role import Role
from powerdnsadmin.models.user import User


def _basic_auth_headers(username, password):
    token = b64encode(f"{username}:{password}".encode("utf-8")).decode("utf-8")
    return {"Authorization": f"Basic {token}"}


def _csrf_token(response):
    match = re.search(rb'name="_csrf_token" value="([^"]+)"', response.data)
    if match is None:
        match = re.search(rb"'_csrf_token': '([^']+)'", response.data)
    assert match is not None
    return match.group(1).decode("utf-8")


def _session_authenticate(app, client, username, auth_type="LOCAL"):
    with app.app_context():
        user_id = User.query.filter_by(username=username).one().id
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user_id)
        sess["_fresh"] = True
        sess["authentication_type"] = auth_type


@pytest.fixture(scope="module")
def sec_users(app, initial_data):
    op_name = "phase1-operator"
    op_pass = "OperatorPass123!"
    with app.app_context():
        op = User.query.filter_by(username=op_name).first()
        if not op:
            op = User(
                username=op_name,
                plain_text_password=op_pass,
                email=f"{op_name}@example.com",
            )
            assert op.create_local_user()["status"]
        assert op.set_role("Operator")["status"]
    try:
        yield {
            "op_name": op_name,
            "op_pass": op_pass,
            "op_headers": _basic_auth_headers(op_name, op_pass),
        }
    finally:
        with app.app_context():
            User.query.filter_by(username=op_name).delete()
            db.session.commit()


def test_record_update_blocks_cross_zone_body_override(app, client, initial_data, test_user):
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        owned = Domain(name="p1-owned.example", type="Slave")
        victim = Domain(name="p1-victim.example", type="Slave")
        db.session.add_all([owned, victim])
        db.session.flush()
        db.session.add(DomainUser(owned.id, user.id))
        db.session.commit()

    try:
        _session_authenticate(app, client, test_user)
        csrf = _csrf_token(client.get("/user/profile"))

        with patch.object(Domain, "update_from_master", return_value={"status": "ok", "msg": "queued"}) as mock_upd:
            res_override = client.post(
                "/domain/p1-owned.example/update",
                json={"domain": "p1-victim.example"},
                headers={"X-CSRFToken": csrf},
            )
            assert res_override.status_code == 403
            mock_upd.assert_not_called()

            res_bad_payload = client.post(
                "/domain/p1-owned.example/update",
                json=["not-a-dict"],
                headers={"X-CSRFToken": csrf},
            )
            assert res_bad_payload.status_code == 400
            mock_upd.assert_not_called()

            res_valid = client.post(
                "/domain/p1-owned.example/update",
                json={},
                headers={"X-CSRFToken": csrf},
            )
            assert res_valid.status_code == 200
            mock_upd.assert_called_once_with("p1-owned.example")
    finally:
        with app.app_context():
            owned = Domain.query.filter_by(name="p1-owned.example").first()
            victim = Domain.query.filter_by(name="p1-victim.example").first()
            if owned:
                DomainUser.query.filter_by(domain_id=owned.id).delete()
                db.session.delete(owned)
            if victim:
                db.session.delete(victim)
            db.session.commit()


def test_domain_template_update_from_primary_url_encodes_and_drops_body_domain():
    template_text = Path("powerdnsadmin/templates/domain.html").read_text(encoding="utf-8")
    assert "encodeURIComponent(domain) + '/update'" in template_text


def test_operator_cannot_manage_administrator_apikeys_or_bypass_collation(app, client, sec_users):
    with app.app_context():
        admin_key = ApiKey(desc="p1-admin-key", role_name="Administrator")
        admin_key.create()
        user_key = ApiKey(desc="p1-user-key", role_name="User")
        user_key.create()
        admin_key_id = admin_key.id
        user_key_id = user_key.id

    try:
        # Web UI checks
        _session_authenticate(app, client, sec_users["op_name"])
        op_edit_page = client.get("/admin/key/edit")
        assert op_edit_page.status_code == 200
        assert 'value="Administrator"' not in op_edit_page.get_data(as_text=True)
        csrf = _csrf_token(op_edit_page)

        # Cannot create Administrator key via web form
        res = client.post(
            "/admin/key/edit",
            data=MultiDict([
                ("_csrf_token", csrf),
                ("create", "True"),
                ("description", "op-mint-admin"),
                ("key_role", "Administrator"),
            ]),
        )
        assert res.status_code == 403

        # Case-variant collation bypass rejected
        for variant in ("administrator", "ADMINISTRATOR"):
            res_var = client.post(
                "/admin/key/edit",
                data=MultiDict([
                    ("_csrf_token", csrf),
                    ("create", "True"),
                    ("description", "op-collation-bypass"),
                    ("key_role", variant),
                ]),
            )
            assert res_var.status_code == 400

        # Cannot promote existing User key to Administrator
        res_prom = client.post(
            f"/admin/key/edit/{user_key_id}",
            data=MultiDict([
                ("_csrf_token", csrf),
                ("create", "False"),
                ("description", "promoted"),
                ("key_role", "Administrator"),
            ]),
        )
        assert res_prom.status_code == 403

        # Cannot modify or delete existing Administrator key via web UI
        res_mod_adm = client.post(
            f"/admin/key/edit/{admin_key_id}",
            data=MultiDict([
                ("_csrf_token", csrf),
                ("create", "False"),
                ("description", "tampered"),
                ("key_role", "Operator"),
            ]),
        )
        assert res_mod_adm.status_code == 403

        res_del_adm = client.post(
            "/admin/manage-keys",
            json={"action": "delete_key", "data": admin_key_id, "_csrf_token": csrf},
        )
        assert res_del_adm.status_code == 403

        # JSON API checks
        res_api_var = client.post(
            "/api/v1/pdnsadmin/apikeys",
            headers=sec_users["op_headers"],
            json={"description": "api-case", "role": "administrator", "domains": [], "accounts": []},
        )
        assert res_api_var.status_code == 400

        res_api_mod = client.put(
            f"/api/v1/pdnsadmin/apikeys/{admin_key_id}",
            headers=sec_users["op_headers"],
            json={"description": "changed", "role": "Operator"},
        )
        assert res_api_mod.status_code == 401

        res_api_del = client.delete(
            f"/api/v1/pdnsadmin/apikeys/{admin_key_id}",
            headers=sec_users["op_headers"],
        )
        assert res_api_del.status_code == 401
    finally:
        with app.app_context():
            for kid in (admin_key_id, user_key_id):
                row = db.session.get(ApiKey, kid)
                if row:
                    db.session.delete(row)
            ApiKey.query.filter_by(description="op-mint-admin").delete()
            db.session.commit()


def test_api_get_apikey_closes_id_existence_oracle_for_ordinary_user(
    app, client, basic_auth_user_headers
):
    with app.app_context():
        other_key = ApiKey(desc="p1-oracle-admin-key", role_name="Administrator")
        other_key.create()
        other_key_id = other_key.id

    try:
        res_existing = client.get(
            f"/api/v1/pdnsadmin/apikeys/{other_key_id}",
            headers=basic_auth_user_headers,
        )
        res_missing = client.get(
            "/api/v1/pdnsadmin/apikeys/9999999",
            headers=basic_auth_user_headers,
        )
        assert res_existing.status_code == res_missing.status_code
        assert res_existing.get_json() == res_missing.get_json()
    finally:
        with app.app_context():
            row = db.session.get(ApiKey, other_key_id)
            if row:
                db.session.delete(row)
            db.session.commit()


def test_apikey_creation_does_not_log_bcrypt_hash(app, caplog):
    with app.app_context():
        with caplog.at_level(logging.DEBUG):
            _ = ApiKey(desc="no-hash-log", role_name="User")
        assert "Hashed key:" not in caplog.text


def test_operator_cannot_attack_admin_via_manage_user_actions(app, client, sec_users, test_admin_user):
    _session_authenticate(app, client, sec_users["op_name"])
    csrf = _csrf_token(client.get("/admin/manage-user"))

    for action in ("user_otp_disable", "delete_user", "revoke_user_privileges"):
        res = client.post(
            "/admin/manage-user",
            json={"action": action, "data": test_admin_user, "_csrf_token": csrf},
        )
        assert res.status_code == 403, f"Action {action} should be blocked for Operator targeting Admin"


def test_empty_password_update_preserves_existing_hash(app, client, initial_data, basic_auth_admin_headers):
    uname = "p2-empty-pw-user"
    orig_pw = "OrigSecret123!"
    with app.app_context():
        u = User(username=uname, plain_text_password=orig_pw, email=f"{uname}@example.com")
        assert u.create_local_user()["status"]
        uid = u.id
        orig_hash = User.query.filter_by(username=uname).one().password

    try:
        # API PUT omitting plain_text_password or sending ""
        for payload in ({"username": uname, "firstname": "First"}, {"username": uname, "plain_text_password": ""}):
            res = client.put(f"/api/v1/pdnsadmin/users/{uid}", headers=basic_auth_admin_headers, json=payload)
            assert res.status_code == 204
            with app.app_context():
                assert db.session.get(User, uid).password == orig_hash

        # Model update_profile with empty string preserves hash
        with app.app_context():
            updater = User(username=uname, plain_text_password="", firstname="Second", reload_info=False)
            assert updater.update_profile() is True
            assert db.session.get(User, uid).password == orig_hash
    finally:
        with app.app_context():
            row = db.session.get(User, uid)
            if row:
                row.delete()


def test_external_account_password_backdoor_and_session_leak_blocked(app, client, initial_data, monkeypatch):
    ldap_user = "p2-ldap-admin"
    ldap_pw = "LdapPass123!"
    with app.app_context():
        role = Role.query.filter_by(name="Administrator").one()
        u = User(
            username=ldap_user,
            firstname="Ldap",
            lastname="Admin",
            email=f"{ldap_user}@example.com",
            role_id=role.id,
            reload_info=False,
        )
        u.create_user()
        uid = u.id

    def fake_validate(self, method, src_ip="", trust_user=False):
        return method == "LDAP" and self.username == ldap_user and self.password == ldap_pw

    monkeypatch.setattr(User, "is_validate", fake_validate)

    try:
        # 1. Failed login must not leave session['authentication_type']
        login_page = client.get("/login")
        fail_res = client.post(
            "/login",
            data={
                "username": "nonexistent-user",
                "password": "bad",
                "auth_method": "LOCAL",
                "_csrf_token": _csrf_token(login_page),
            },
        )
        assert fail_res.status_code == 200
        with client.session_transaction() as sess:
            assert "authentication_type" not in sess

        # 2. Request-loader Basic Auth with stale session['authentication_type']='LOCAL' blocked on /user/profile
        with client.session_transaction() as sess:
            sess["authentication_type"] = "LOCAL"
        csrf = _csrf_token(client.get("/login"))
        res_prof = client.post(
            "/user/profile?auth_method=LDAP",
            headers=_basic_auth_headers(ldap_user, ldap_pw),
            data={
                "firstname": "X",
                "lastname": "Y",
                "email": f"{ldap_user}@example.com",
                "password": "Backdoor123!",
                "_csrf_token": csrf,
            },
        )
        assert res_prof.status_code == 403

        # 3. LDAP Basic Auth blocked from setting local password via API
        res_api = client.put(
            f"/api/v1/pdnsadmin/users/{uid}?auth_method=LDAP",
            headers=_basic_auth_headers(ldap_user, ldap_pw),
            json={"plain_text_password": "Backdoor123!"},
        )
        assert res_api.status_code == 401
        assert "local password" in res_api.get_json()["msg"]

        # 4. LDAP browser session blocked from setting own password in /user/profile and /admin/user/edit
        res_login = client.post(
            "/login",
            data={
                "username": ldap_user,
                "password": ldap_pw,
                "auth_method": "LDAP",
                "_csrf_token": _csrf_token(client.get("/login")),
            },
        )
        assert res_login.status_code == 302

        prof_page = client.get("/user/profile")
        client.post(
            "/user/profile",
            data={
                "firstname": "X",
                "lastname": "Y",
                "email": f"{ldap_user}@example.com",
                "password": "Backdoor123!",
                "_csrf_token": _csrf_token(prof_page),
            },
        )
        editor_page = client.get(f"/admin/user/edit/{ldap_user}")
        assert editor_page.status_code == 200
        assert b"Externally authenticated users cannot set a local password." in editor_page.data
        res_edit = client.post(
            f"/admin/user/edit/{ldap_user}",
            data={
                "firstname": "Ldap",
                "lastname": "Admin",
                "email": f"{ldap_user}@example.com",
                "password": "Backdoor123!",
                "_csrf_token": _csrf_token(editor_page),
            },
        )
        assert res_edit.status_code == 403

        with app.app_context():
            assert db.session.get(User, uid).password == "*"
    finally:
        with app.app_context():
            row = db.session.get(User, uid)
            if row:
                row.delete()
