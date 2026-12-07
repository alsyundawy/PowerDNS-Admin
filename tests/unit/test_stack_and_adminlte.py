import importlib.metadata as importlib_metadata
import json
import re
from pathlib import Path
from unittest.mock import patch

import yaml
from bravado_core.spec import Spec

from powerdnsadmin.assets import js_main
from powerdnsadmin.models.base import db
from powerdnsadmin.models.domain import Domain
from powerdnsadmin.models.user import User

ROOT = Path(__file__).resolve().parents[2]


def test_requirements_and_installed_stack_versions():
    reqs = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    expected_pins = {
        "Flask": "3.1.3",
        "Flask-Migrate": "4.1.0",
        "Flask-SQLAlchemy": "3.1.1",
        "Flask-Session": "0.8.0",
        "SQLAlchemy": "2.0.59",
        "jsonschema[format-nongpl]": "4.26.0",
        "itsdangerous": "2.2.0",
    }
    for pkg, ver in expected_pins.items():
        assert f"{pkg}=={ver}" in reqs, f"Missing exact pin {pkg}=={ver} in requirements.txt"

    for dist_name, expected_ver in (
        ("Flask", "3.1.3"),
        ("Flask-Migrate", "4.1.0"),
        ("Flask-SQLAlchemy", "3.1.1"),
        ("Flask-Session", "0.8.0"),
        ("SQLAlchemy", "2.0.59"),
        ("jsonschema", "4.26.0"),
        ("itsdangerous", "2.2.0"),
    ):
        assert importlib_metadata.version(dist_name) == expected_ver

    with open(ROOT / "powerdnsadmin" / "swagger-spec.yaml", encoding="utf-8") as handle:
        spec = Spec.from_dict(yaml.safe_load(handle))
    assert len(spec.resources) > 0


def test_frontend_manifests_and_dockerfile_synced_to_adminlte_32():
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert pkg["dependencies"]["admin-lte"] == "^3.2.0"
    assert pkg["dependencies"]["bootstrap"] == "^4.6.2"

    yarn_lock = (ROOT / "yarn.lock").read_text(encoding="utf-8")
    assert "admin-lte@^3.2.0:" in yarn_lock
    assert 'version "3.2.0"' in yarn_lock

    dockerfile = (ROOT / "docker" / "Dockerfile").read_text(encoding="utf-8")
    assert "/tmp/static/custom" in dockerfile


def test_sqlalchemy2_modernization_and_no_utcnow_in_models():
    py_root = ROOT / "powerdnsadmin"
    legacy_query_get = re.compile(r"\.query\.get\(")
    utcnow_default = re.compile(r"\bdatetime\.utcnow\b")

    offending_get = []
    offending_utcnow = []
    for path in py_root.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        if legacy_query_get.search(text):
            offending_get.append(str(path.relative_to(ROOT)))
        if path.parent.name == "models" and path.name != "sessions.py" and utcnow_default.search(text):
            offending_utcnow.append(str(path.relative_to(ROOT)))

    assert not offending_get, f"Legacy Query.get() remaining in: {offending_get}"
    assert not offending_utcnow, f"datetime.utcnow remaining in models: {offending_utcnow}"


def test_adminlte32_features_present_in_templates_assets_and_dashboard(app, client, initial_data, test_admin_user):
    assert "custom/js/adminlte-features.js" in js_main.contents

    custom_js_path = ROOT / "powerdnsadmin" / "static" / "custom" / "js" / "adminlte-features.js"
    assert custom_js_path.exists()
    custom_js = custom_js_path.read_text(encoding="utf-8")
    assert "pdaToast" in custom_js
    assert "dark-mode" in custom_js
    assert "Toasts" in custom_js

    custom_css = (ROOT / "powerdnsadmin" / "static" / "custom" / "css" / "custom.css").read_text(encoding="utf-8")
    assert ".dark-mode" in custom_css

    with app.app_context():
        admin_id = User.query.filter_by(username=test_admin_user).one().id
        dom = Domain(name="adminlte-zone.example", type="Native")
        db.session.add(dom)
        db.session.commit()

    try:
        with client.session_transaction() as sess:
            sess["_user_id"] = str(admin_id)
            sess["_fresh"] = True

        with patch.object(Domain, "update", return_value=None):
            dash = client.get("/dashboard/")
        assert dash.status_code == 200
        html = dash.get_data(as_text=True)

        for marker in (
            'data-widget="pushmenu"',
            'data-enable-remember="true"',
            'data-widget="navbar-search"',
            'data-widget="sidebar-search"',
            'data-widget="fullscreen"',
            'data-widget="control-sidebar"',
            'id="pda-dark-mode-toggle"',
            'class="control-sidebar control-sidebar-dark"',
            'id="pda-customizer-reset"',
            'id="pda-back-to-top"',
            'class="main-footer"',
            'data-card-widget="collapse"',
            'data-card-widget="maximize"',
        ):
            assert marker in html, f"Missing AdminLTE feature marker: {marker}"

        with patch.object(Domain, "get_domain_info", return_value={"rrsets": [], "kind": "Native"}), patch(
            "powerdnsadmin.models.record.Record.get_rrsets",
            return_value=[
                {
                    "name": "adminlte-zone.example.",
                    "type": "A",
                    "ttl": 300,
                    "comments": [],
                    "records": [{"content": "192.0.2.5", "disabled": False}],
                }
            ],
        ):
            dom_res = client.get("/domain/adminlte-zone.example")
        assert dom_res.status_code == 200
        dom_html = dom_res.get_data(as_text=True)
        assert 'data-card-widget="collapse"' in dom_html
        assert 'data-card-widget="maximize"' in dom_html

        alt_base = (ROOT / "powerdnsadmin" / "templates" / "1base.html").read_text(encoding="utf-8")
        assert "includes/adminlte_navbar_tools.html" in alt_base
        assert "includes/adminlte_sidebar_search.html" in alt_base
        assert "includes/adminlte_control_sidebar.html" in alt_base

        # Also verify admin_history card tools render cleanly
        hist_res = client.get("/admin/history")
        assert hist_res.status_code == 200
        assert 'data-card-widget="collapse"' in hist_res.get_data(as_text=True)

        # Verify anonymous error pages still render safely with navbar tools
        with client.session_transaction() as sess:
            sess.clear()
        err_res = client.get("/this-route-does-not-exist-anywhere")
        assert err_res.status_code == 404
    finally:
        with app.app_context():
            Domain.query.filter_by(name="adminlte-zone.example").delete()
            db.session.commit()
