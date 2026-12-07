import json
import re
from pathlib import Path
from unittest.mock import patch

import pyotp
import pytest
import sqlalchemy as sa

from powerdnsadmin.lib.settings import AppSettings
from powerdnsadmin.models.base import db
from powerdnsadmin.models.domain import Domain
from powerdnsadmin.models.history import History
from powerdnsadmin.models.setting import Setting
from powerdnsadmin.models.user import User


def _csrf_token(response):
    match = re.search(rb'name="_csrf_token" value="([^"]+)"', response.data)
    if not match:
        match = re.search(rb"'_csrf_token':\s*'([^']+)'", response.data)
    assert match, "CSRF token not found in response"
    return match.group(1).decode("utf-8")


def test_totp_policy_and_legacy_fallback():
    from powerdnsadmin.lib.totp import (
        OTP_SECRET_MAX_LENGTH,
        LegacyTOTP,
        decoded_secret_bits,
        secret_is_legacy_length,
        secret_meets_enrollment_policy,
    )

    legacy_secret = "JBSWY3DPEHPK3PXP"  # 16 chars = 80 bits
    compliant_secret = pyotp.random_base32()  # 32 chars = 160 bits

    assert OTP_SECRET_MAX_LENGTH == 64
    assert decoded_secret_bits(legacy_secret) == 80
    assert decoded_secret_bits(compliant_secret) == 160
    assert secret_is_legacy_length(legacy_secret) is True
    assert secret_is_legacy_length(compliant_secret) is False
    assert secret_is_legacy_length("") is False
    assert secret_is_legacy_length("!!!invalid!!!") is False

    assert secret_meets_enrollment_policy(legacy_secret) is False
    assert secret_meets_enrollment_policy(compliant_secret) is True
    assert secret_meets_enrollment_policy("") is False
    assert secret_meets_enrollment_policy("A" * 65) is False
    assert secret_meets_enrollment_policy("INVALID*SECRET") is False

    legacy_code = LegacyTOTP(legacy_secret).now()
    assert LegacyTOTP(legacy_secret).verify(legacy_code) is True


def test_totp_pending_secret_profile_enrollment_and_cancel(app, client, initial_data, test_user):
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        uid = user.id
        user.otp_secret = ""
        user.otp_pending_secret = None
        user.otp_last_used = None
        db.session.commit()

    with client.session_transaction() as sess:
        sess["_user_id"] = str(uid)
        sess["_fresh"] = True
        sess["authentication_type"] = "LOCAL"

    csrf = _csrf_token(client.get("/user/profile"))

    # Step 1: start enrollment -> creates 160-bit otp_pending_secret without enabling otp_secret
    res = client.post(
        "/user/profile",
        json={"action": "enable_otp", "data": {"enable_otp": True}, "_csrf_token": csrf},
    )
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "pending"
    assert payload["enabled"] is False
    pending_secret = payload["otp_secret"]
    assert len(pending_secret) >= 32

    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        assert not user.otp_secret
        assert user.otp_pending_secret == pending_secret
        assert user.otp_secret_pending_confirmation() is True

    # QR code is served with no-store while pending
    qr = client.get("/user/qrcode")
    assert qr.status_code == 200
    assert qr.headers["Content-Type"].startswith("image/svg+xml")
    assert "no-store" in qr.headers.get("Cache-Control", "")

    # Step 2: wrong confirmation code fails and leaves otp_secret inactive
    bad_res = client.post(
        "/user/profile",
        json={"action": "enable_otp", "data": {"enable_otp": True, "otp_token": "000000"}, "_csrf_token": csrf},
    )
    if bad_res.status_code == 200:
        pytest.fail("Expected invalid confirmation code to be rejected")
    assert bad_res.status_code == 400

    # Step 3: valid confirmation code promotes pending -> active & records otp_last_used
    valid_code = pyotp.TOTP(pending_secret).now()
    ok_res = client.post(
        "/user/profile",
        json={"action": "enable_otp", "data": {"enable_otp": True, "otp_token": valid_code}, "_csrf_token": csrf},
    )
    assert ok_res.status_code == 200
    assert ok_res.get_json()["enabled"] is True

    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        assert user.otp_secret == pending_secret
        assert user.otp_pending_secret is None
        assert user.otp_last_used is not None
        assert user.otp_secret_pending_confirmation() is False
        # Replay of confirming code must be rejected
        assert user.verify_totp(valid_code) is False

    # Step 4: disabling active OTP requires current code
    no_tok = client.post(
        "/user/profile",
        json={"action": "enable_otp", "data": {"enable_otp": False}, "_csrf_token": csrf},
    )
    assert no_tok.status_code == 400

    # Cancel flow for fresh pending secret without code
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        user.otp_secret = ""
        user.otp_pending_secret = None
        user.otp_last_used = None
        db.session.commit()

    start_res = client.post(
        "/user/profile",
        json={"action": "enable_otp", "data": {"enable_otp": True}, "_csrf_token": csrf},
    )
    assert start_res.status_code == 200
    cancel_res = client.post(
        "/user/profile",
        json={"action": "enable_otp", "data": {"enable_otp": False}, "_csrf_token": csrf},
    )
    assert cancel_res.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        assert not user.otp_secret
        assert user.otp_pending_secret is None


def test_welcome_otp_pending_enrollment_and_api_secret_policy(
    app, client, initial_data, test_user, basic_auth_admin_headers
):
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        uid = user.id
        user.otp_secret = ""
        user.otp_pending_secret = None
        user.otp_last_used = None
        db.session.commit()

    with client.session_transaction() as sess:
        sess["welcome_user_id"] = uid

    res = client.get("/welcome")
    assert res.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        assert not user.otp_secret
        assert user.otp_pending_secret is not None
        pending_secret = user.otp_pending_secret
        assert pending_secret in res.get_data(as_text=True)

    # Confirm via /welcome POST
    csrf = _csrf_token(res)
    code = pyotp.TOTP(pending_secret).now()
    post_res = client.post("/welcome", data={"otptoken": code, "_csrf_token": csrf})
    assert post_res.status_code == 302
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        assert user.otp_secret == pending_secret
        assert user.otp_pending_secret is None

    # API rejects 80-bit secret on create/update and exposes otp_secret_is_legacy
    weak_create_res = client.post(
        "/api/v1/pdnsadmin/users",
        headers=basic_auth_admin_headers,
        json={"username": "weakotp", "plain_text_password": "Password123!", "otp_secret": "JBSWY3DPEHPK3PXP"},
    )
    assert weak_create_res.status_code == 400

    weak_res = client.put(
        f"/api/v1/pdnsadmin/users/{uid}",
        headers=basic_auth_admin_headers,
        json={"otp_secret": "JBSWY3DPEHPK3PXP"},
    )
    assert weak_res.status_code == 400

    strong_secret = pyotp.random_base32()
    strong_res = client.put(
        f"/api/v1/pdnsadmin/users/{uid}",
        headers=basic_auth_admin_headers,
        json={"otp_secret": strong_secret},
    )
    assert strong_res.status_code == 204

    get_res = client.get(
        f"/api/v1/pdnsadmin/users/{test_user}",
        headers=basic_auth_admin_headers,
    )
    assert get_res.status_code == 200
    user_json = get_res.get_json()
    assert user_json["otp_secret_is_legacy"] is False

    # Restore clean user state
    with app.app_context():
        user = User.query.filter_by(username=test_user).one()
        user.otp_secret = ""
        user.otp_pending_secret = None
        user.otp_last_used = None
        db.session.commit()


def test_login_forms_specify_login_action_attribute(client, initial_data):
    res = client.get("/login?restart=1")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'action="/login"' in html or "action='/login'" in html

    templates_dir = Path(__file__).resolve().parents[2] / "powerdnsadmin" / "templates"
    for tpl in templates_dir.glob("*login*.html"):
        text = tpl.read_text(encoding="utf-8")
        if "<form" in text:
            assert 'action=""' not in text, f"{tpl.name} still has empty form action"
            assert re.search(r"action=\"\{\{\s*url_for\('index\.login'\)\s*\}\}\"", text), (
                f"{tpl.name} must submit to url_for('index.login')"
            )


def test_healthcheck_and_ping_do_not_mutate_session_or_insert_db_session(app, client, initial_data):
    from powerdnsadmin.models.sessions import Sessions

    with app.app_context():
        before_count = Sessions.query.count()

    for path in ("/healthcheck", "/ping"):
        res = client.get(path)
        assert res.status_code == 200
        assert res.get_data(as_text=True) == "ok"
        set_cookies = res.headers.getlist("Set-Cookie")
        assert not any(c.startswith("session=") for c in set_cookies), f"{path} emitted session cookie"

    with app.app_context():
        after_count = Sessions.query.count()
        assert after_count == before_count


def test_optin_apl_https_svcb_defaults_merge_and_domain_modal_helpers(app, client, initial_data, test_admin_user):
    for key in ("forward_records_allow_edit", "reverse_records_allow_edit"):
        for rtype in ("APL", "HTTPS", "SVCB"):
            assert AppSettings.defaults[key][rtype] is False

    with app.app_context():
        existing = Setting.query.filter_by(name="forward_records_allow_edit").first()
        prev_val = existing.value if existing else None
        Setting().set("forward_records_allow_edit", json.dumps({"A": True}))
        merged = Setting().get("forward_records_allow_edit")
        assert merged["A"] is True
        assert merged["APL"] is False
        assert merged["HTTPS"] is False
        assert merged["SVCB"] is False

        dom = Domain.query.filter_by(name="optin-types.example").first()
        if not dom:
            dom = Domain(name="optin-types.example", type="Native")
            db.session.add(dom)
            db.session.commit()
        admin_id = User.query.filter_by(username=test_admin_user).one().id

    with client.session_transaction() as sess:
        sess["_user_id"] = str(admin_id)
        sess["_fresh"] = True

    prev_helper = None
    try:
        with app.app_context():
            prev_helper = Setting().get("record_helper")
            Setting().set("record_helper", True)
        with (
            patch.object(Domain, "get_domain_info", return_value={"rrsets": [], "kind": "Native"}),
            patch(
                "powerdnsadmin.models.record.Record.get_rrsets",
                return_value=[
                    {
                        "name": "optin-types.example.",
                        "type": "A",
                        "ttl": 300,
                        "comments": [],
                        "records": [{"content": "192.0.2.10", "disabled": False}],
                    }
                ],
            ),
        ):
            res = client.get("/domain/optin-types.example")
        assert res.status_code == 200
        html = res.get_data(as_text=True)
        assert "Address Prefix List" in html
        assert "SvcPriority" in html
        assert "TargetName" in html
        assert "SvcParams" in html
    finally:
        with app.app_context():
            Domain.query.filter_by(name="optin-types.example").delete()
            if prev_helper is not None:
                Setting().set("record_helper", prev_helper)
            if prev_val is None:
                Setting.query.filter_by(name="forward_records_allow_edit").delete()
            else:
                Setting().set("forward_records_allow_edit", prev_val)
            db.session.commit()


def test_domain_remove_json_and_dashboard_delete_modal_markup(app, client, initial_data, test_admin_user, test_user):
    zone_name = "modal-remove.example"
    with app.app_context():
        prev_allow = Setting().get("allow_user_remove_domain")
        Setting().set("allow_user_remove_domain", True)
        dom = Domain(name=zone_name, type="Native")
        db.session.add(dom)
        db.session.commit()
        admin_id = User.query.filter_by(username=test_admin_user).one().id
        user_id = User.query.filter_by(username=test_user).one().id

    try:
        # Regular user denied in JSON mode when zone is not assigned to them
        with client.session_transaction() as sess:
            sess["_user_id"] = str(user_id)
            sess["_fresh"] = True
        user_csrf = _csrf_token(client.get("/domain/remove"))
        deny_res = client.post(
            "/domain/remove",
            data={"domainid": zone_name, "_csrf_token": user_csrf},
            headers={"Accept": "application/json"},
        )
        assert deny_res.status_code == 403
        assert deny_res.get_json()["status"] == "error"

        # Admin sees modal markup on dashboard
        with client.session_transaction() as sess:
            sess["_user_id"] = str(admin_id)
            sess["_fresh"] = True
        with patch.object(Domain, "update", return_value=None):
            dash = client.get("/dashboard/")
        assert dash.status_code == 200
        dash_html = dash.get_data(as_text=True)
        assert "modal_delete_zone" in dash_html
        assert "dashboard-zone-delete.js" in dash_html
        admin_csrf = _csrf_token(dash)

        templates_dir = Path(__file__).resolve().parents[2] / "powerdnsadmin" / "templates"
        dd_tpl = (templates_dir / "dashboard_domain.html").read_text(encoding="utf-8")
        assert "dashboard-remove-zone" in dd_tpl
        assert "url_for('domain.remove')" not in dd_tpl
        alt_dash = (templates_dir / "1dashboard.html").read_text(encoding="utf-8")
        assert "dashboard_zone_delete.html" in alt_dash
        assert "dashboard-zone-delete.js" in alt_dash

        # Admin removes zone via JSON POST
        with patch.object(Domain, "delete", return_value={"status": "ok", "msg": "deleted"}) as mock_del:
            del_res = client.post(
                "/domain/remove",
                data={"domainid": zone_name, "_csrf_token": admin_csrf},
                headers={"Accept": "application/json"},
            )
        assert del_res.status_code == 200
        assert del_res.get_json()["status"] == "ok"
        mock_del.assert_called_once_with(zone_name)
    finally:
        with app.app_context():
            Setting().set("allow_user_remove_domain", prev_allow)
            History.query.filter(History.msg.like(f"%{zone_name}%")).delete(synchronize_session=False)
            Domain.query.filter_by(name=zone_name).delete()
            db.session.commit()


def test_history_fk_on_delete_set_null_and_composite_indexes(app, initial_data):
    with app.app_context():
        inspector = sa.inspect(db.engine)
        fks = inspector.get_foreign_keys("history")
        domain_fks = [fk for fk in fks if fk.get("constrained_columns") == ["domain_id"]]
        assert domain_fks, "Missing FK on history.domain_id"
        assert (domain_fks[0].get("options") or {}).get("ondelete", "").upper() == "SET NULL"

        expected_indexes = {
            "history": ["domain_id", "created_on"],
            "domain_user": ["user_id", "domain_id"],
            "account_user": ["user_id", "account_id"],
            "domain_setting": ["domain_id", "setting"],
        }
        for table_name, cols in expected_indexes.items():
            idx_cols = [idx["column_names"] for idx in inspector.get_indexes(table_name)]
            assert cols in idx_cols, f"Missing composite index {cols} on {table_name}; got {idx_cols}"

        # Runtime check with SQLite FK enforcement enabled via direct SQL DELETE
        dom = Domain(name="fk-set-null.example", type="Native")
        db.session.add(dom)
        db.session.flush()
        dom_id = dom.id
        hist = History(msg="FK test", created_by="admin", domain_id=dom_id)
        db.session.add(hist)
        db.session.commit()
        hist_id = hist.id

        try:
            db.session.execute(sa.text("PRAGMA foreign_keys=ON"))
            db.session.execute(sa.text("DELETE FROM domain WHERE id = :id"), {"id": dom_id})
            db.session.commit()
            db.session.expire_all()
            refreshed = db.session.get(History, hist_id)
            assert refreshed is not None
            assert refreshed.domain_id is None
        finally:
            History.query.filter_by(id=hist_id).delete()
            Domain.query.filter_by(name="fk-set-null.example").delete()
            db.session.commit()
