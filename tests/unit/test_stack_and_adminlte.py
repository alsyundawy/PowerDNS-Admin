import importlib.metadata as importlib_metadata
import json
import re
from pathlib import Path
from unittest.mock import patch

import yaml
from bravado_core.spec import Spec

from powerdnsadmin.assets import css_login, css_main, js_login, js_main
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


def test_frontend_manifests_and_assets_synced_to_adminlte_4():
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    deps = pkg["dependencies"]
    assert deps["admin-lte"] == "4.10.4"
    assert deps["bootstrap"] == "5.3.9"
    assert deps["@fortawesome/fontawesome-free"] == "6.7.2"
    assert "datatables.net-bs5" in deps
    assert "datatables.net-bs4" not in deps

    yarn_lock = (ROOT / "yarn.lock").read_text(encoding="utf-8")
    assert "admin-lte@4.10.4:" in yarn_lock
    assert 'version "4.10.4"' in yarn_lock
    assert "bootstrap@5.3.9:" in yarn_lock
    assert 'version "5.3.9"' in yarn_lock
    assert '"@fortawesome/fontawesome-free@6.7.2":' in yarn_lock
    assert 'version "6.7.2"' in yarn_lock

    assert "node_modules/admin-lte/dist/css/adminlte.css" in css_main.contents
    assert "node_modules/datatables.net-bs5/css/dataTables.bootstrap5.css" in css_main.contents
    assert "node_modules/@fortawesome/fontawesome-free/css/all.css" in css_main.contents
    assert "node_modules/admin-lte/dist/css/adminlte.css" in css_login.contents
    assert "node_modules/bootstrap/dist/js/bootstrap.bundle.js" in js_login.contents
    assert "node_modules/bootstrap/dist/js/bootstrap.bundle.js" in js_main.contents
    assert "node_modules/admin-lte/dist/js/adminlte.js" in js_main.contents
    assert "node_modules/datatables.net-bs5/js/dataTables.bootstrap5.js" in js_main.contents
    assert "custom/js/adminlte-features.js" in js_main.contents

    dockerfile = (ROOT / "docker" / "Dockerfile").read_text(encoding="utf-8")
    assert "/tmp/static/custom" in dockerfile


def test_no_legacy_bootstrap4_or_adminlte3_markers_in_templates():
    templates_dir = ROOT / "powerdnsadmin" / "templates"
    forbidden_patterns = (
        re.compile(r"\bdata-(?:toggle|dismiss|target|parent|placement|widget|card-widget|backdrop|slide)="),
        re.compile(r"\.iCheck\("),
        re.compile(r"datatables\.net-bs4"),
    )

    offenses = []
    for path in sorted(templates_dir.rglob("*.html")):
        text = path.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            match = pat.search(text)
            if match:
                offenses.append(f"{path.relative_to(ROOT)}: {match.group(0)}")

    assert not offenses, f"Legacy BS4/AdminLTE3 markers found: {offenses}"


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


def test_adminlte4_features_present_in_templates_assets_and_dashboard(app, client, initial_data, test_admin_user):
    custom_js_path = ROOT / "powerdnsadmin" / "static" / "custom" / "js" / "adminlte-features.js"
    assert custom_js_path.exists()
    custom_js = custom_js_path.read_text(encoding="utf-8")
    assert "pdaToast" in custom_js
    assert "data-bs-theme" in custom_js
    assert "sidebar-without-hover" in custom_js
    assert "bootstrap.Toast" in custom_js

    custom_css = (ROOT / "powerdnsadmin" / "static" / "custom" / "css" / "custom.css").read_text(encoding="utf-8")
    assert '[data-bs-theme="dark"]' in custom_css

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
            'class="app-wrapper"',
            'class="app-header navbar navbar-expand bg-body"',
            'class="app-sidebar bg-body-secondary shadow"',
            'data-lte-toggle="sidebar"',
            'data-lte-toggle="treeview"',
            'data-lte-toggle="sidebar-search"',
            "data-lte-search-empty",
            'data-lte-toggle="fullscreen"',
            'data-bs-toggle="offcanvas"',
            'data-bs-target="#pda-customizer-offcanvas"',
            'id="pda-dark-mode-toggle"',
            'id="pda-customizer-offcanvas"',
            'id="pda-customizer-reset"',
            'id="pda-back-to-top"',
            'class="app-footer"',
            'data-bs-toggle="tab"',
            'data-lte-toggle="card-collapse"',
            'data-lte-toggle="card-maximize"',
            'data-bs-dismiss="modal"',
        ):
            assert marker in html, f"Missing AdminLTE 4 feature marker: {marker}"

        with (
            patch.object(Domain, "get_domain_info", return_value={"rrsets": [], "kind": "Native"}),
            patch(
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
            ),
        ):
            dom_res = client.get("/domain/adminlte-zone.example")
        assert dom_res.status_code == 200
        dom_html = dom_res.get_data(as_text=True)
        assert 'data-lte-toggle="card-collapse"' in dom_html
        assert 'data-lte-toggle="card-maximize"' in dom_html

        alt_base = (ROOT / "powerdnsadmin" / "templates" / "1base.html").read_text(encoding="utf-8")
        assert alt_base == (ROOT / "powerdnsadmin" / "templates" / "base.html").read_text(encoding="utf-8")

        hist_res = client.get("/admin/history")
        assert hist_res.status_code == 200
        hist_html = hist_res.get_data(as_text=True)
        assert 'data-lte-toggle="card-collapse"' in hist_html
        assert 'data-bs-target="#modal_clear_history"' in hist_html

        prof_res = client.get("/user/profile")
        assert prof_res.status_code == 200
        assert 'role="switch"' in prof_res.get_data(as_text=True)

        with client.session_transaction() as sess:
            sess.clear()
        err_res = client.get("/this-route-does-not-exist-anywhere")
        assert err_res.status_code == 404
    finally:
        with app.app_context():
            Domain.query.filter_by(name="adminlte-zone.example").delete()
            db.session.commit()
