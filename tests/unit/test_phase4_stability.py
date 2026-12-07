import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from powerdnsadmin.lib import utils
from powerdnsadmin.models.base import db
from powerdnsadmin.models.domain import Domain
from powerdnsadmin.models.history import History
from powerdnsadmin.models.user import User


def test_history_handles_null_comments_and_missing_or_null_disabled(app, client, initial_data, test_admin_user):
    from powerdnsadmin.routes.admin import extract_changelogs_from_history

    for disabled_val in ("missing", None, False):
        old_rec = {"content": "192.0.2.1"}
        new_rec = {"content": "192.0.2.1"}
        if disabled_val != "missing":
            old_rec["disabled"] = disabled_val
            new_rec["disabled"] = disabled_val

        h = SimpleNamespace(
            created_on="2026-01-01",
            created_by="admin",
            detail=json.dumps(
                {
                    "domain": "hist.example",
                    "del_rrsets": [{"name": "a.hist.example.", "type": "A", "ttl": 300, "records": [old_rec], "comments": None}],
                    "add_rrsets": [{"name": "a.hist.example.", "type": "A", "ttl": 300, "records": [new_rec], "comments": None}],
                }
            ),
        )
        changes = extract_changelogs_from_history([h])
        assert len(changes) == 1
        before, after, change_type = changes[0].changeSet[0]
        assert change_type == "unchanged"
        assert before["disabled"] is False
        assert after["disabled"] is False

    # domain() view with null comments & missing disabled
    with app.app_context():
        uid = User.query.filter_by(username=test_admin_user).one().id
        dom = Domain(name="p4-nullrec.example", type="Native")
        db.session.add(dom)
        db.session.commit()
    try:
        with client.session_transaction() as sess:
            sess["_user_id"] = str(uid)
            sess["_fresh"] = True
        with patch("powerdnsadmin.routes.domain.Record") as mock_rec:
            mock_rec.return_value.get_rrsets.return_value = [
                {
                    "name": "p4-nullrec.example.",
                    "type": "A",
                    "ttl": 300,
                    "comments": None,
                    "records": [{"content": "192.0.2.9"}],
                }
            ]
            res = client.get("/domain/p4-nullrec.example")
            assert res.status_code == 200
            assert b"192.0.2.9" in res.data
    finally:
        with app.app_context():
            Domain.query.filter_by(name="p4-nullrec.example").delete()
            db.session.commit()


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("xn--e1aybc.xn--g1af", "тест.кз"),
        ("www.xn--e1aybc.xn--g1af.", "www.тест.кз."),
        ("*.xn--e1aybc.xn--g1af.", "*.тест.кз."),
        ("_sip._tcp.xn--e1aybc.xn--g1af.", "_sip._tcp.тест.кз."),
        ("XN--BCHER-KVA.example", "bücher.example"),
        ("xn--.example", "xn--.example"),
        ("example.org.", "example.org."),
        ("@", "@"),
        ("", ""),
        (None, None),
    ],
)
def test_pretty_domain_name_multilabel_idn(value, expected):
    assert utils.pretty_domain_name(value) == expected


def test_api_v1_unknown_route_returns_json_404(client):
    res = client.get("/api/v1/this-endpoint-does-not-exist")
    assert res.status_code == 404
    assert res.is_json
    assert res.get_json() == {"msg": "Not Found"}


def test_api_delete_zone_encodes_slash_and_clears_history_domain_id(app, client, initial_data, basic_auth_admin_headers):
    zone_name = "0/25.2.0.192.in-addr.arpa"
    with app.app_context():
        dom = Domain(name=zone_name, type="Native")
        db.session.add(dom)
        db.session.commit()

    try:
        with (
            patch("powerdnsadmin.routes.api.utils.fetch_json", return_value={}) as mock_fetch,
            patch.object(Domain, "update", return_value=None),
        ):
            res = client.delete(
                f"/api/v1/pdnsadmin/zones/{zone_name}",
                headers=basic_auth_admin_headers,
            )
            assert res.status_code == 204
            called_url = mock_fetch.call_args[0][0]
            assert called_url.endswith("/servers/localhost/zones/0%2F25.2.0.192.in-addr.arpa")

        with app.app_context():
            hist = History.query.filter(History.msg == f"Delete zone {zone_name}").order_by(History.id.desc()).first()
            assert hist is not None
            assert hist.domain_id is None
    finally:
        with app.app_context():
            History.query.filter(History.msg == f"Delete zone {zone_name}").delete()
            Domain.query.filter_by(name=zone_name).delete()
            db.session.commit()


def test_dashboard_does_not_foreground_sync_for_regular_users(app, client, initial_data, test_user, test_admin_user):
    with app.app_context():
        user_id = User.query.filter_by(username=test_user).one().id
        admin_id = User.query.filter_by(username=test_admin_user).one().id

    with client.session_transaction() as sess:
        sess["_user_id"] = str(user_id)
        sess["_fresh"] = True

    with patch.object(Domain, "update") as mock_update, patch("powerdnsadmin.routes.dashboard.Setting") as mock_setting:
        mock_setting.return_value.get.side_effect = lambda key: {
            "pdns_api_url": "http://127.0.0.1:8081",
            "pdns_api_key": "k",
            "pdns_version": "4.9.0",
            "bg_domain_updates": False,
            "session_timeout": 10,
            "maintenance": False,
            "default_domain_table_size": 10,
        }.get(key, False)
        res = client.get("/dashboard/")
        assert res.status_code == 200
        mock_update.assert_not_called()

    with client.session_transaction() as sess:
        sess["_user_id"] = str(admin_id)
        sess["_fresh"] = True

    with patch.object(Domain, "update") as mock_update, patch("powerdnsadmin.routes.dashboard.Setting") as mock_setting:
        mock_setting.return_value.get.side_effect = lambda key: {
            "pdns_api_url": "http://127.0.0.1:8081",
            "pdns_api_key": "k",
            "pdns_version": "4.9.0",
            "bg_domain_updates": False,
            "session_timeout": 10,
            "maintenance": False,
            "default_domain_table_size": 10,
        }.get(key, False)
        res_admin = client.get("/dashboard/")
        assert res_admin.status_code == 200
        mock_update.assert_called_once()
