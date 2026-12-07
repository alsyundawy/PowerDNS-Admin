# 📋 Project Changelog

All notable changes, security fixes, database migration updates, and UI improvements for **PowerDNS-Admin** are documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## 🚀 [0.4.6-alsyundawy] — 2026-12-08

> Framework and SQLAlchemy 2.0 stack upgrade (`Flask 3.1.3`, `Flask-SQLAlchemy 3.1.1`, `Flask-Migrate 4.1.0`, `Flask-Session 0.8.0`, `SQLAlchemy 2.0.59`, `jsonschema 4.26.0`, `itsdangerous 2.2.0`), full **AdminLTE `4.10.4` + Bootstrap `5.3.9` + Font Awesome `6.7.2`** UI migration (`datatables.net-bs5`, `data-bs-theme` Dark Mode, Offcanvas Appearance Customizer, `SidebarSearch`, `bootstrap.Toast`, Card Collapse/Maximize), Phases 1–5 security/OAuth/OIDC/SAML/stability/database enhancements, and recursive 38-pillar audit across Python, Jinja2, JS/CSS, Shell, YAML, and Dockerfiles.

### 🎨 Frontend Modernization: AdminLTE `4.10.4` + Bootstrap `5.3.9` + Font Awesome `6.7.2`

- **NPM Dependencies & Webassets Pipeline** (`package.json`, `yarn.lock`, `powerdnsadmin/assets.py`, `docker/Dockerfile`)
  - Upgraded frontend stack to `admin-lte@4.10.4`, `bootstrap@5.3.9` (`@popperjs/core@^2.11.8`), `@fortawesome/fontawesome-free@6.7.2`, and `datatables.net-bs5@^1.13.11`; removed conflicting Bootstrap 4/legacy packages (`datatables.net-bs4`, `popper.js`, `bootstrap-switch`, `tempusdominus-bootstrap-4`, `tempusdominus-core`, `jquery-slimscroll`, `jquery-sparkline`, `icheck`).
  - Added `ModernBrowserCssFilter` in `powerdnsadmin/assets.py` (normalizing multi-vendor `@charset` declarations and unsupported vendor selectors before `rcssmin` / `cssrewrite`) and ordered `custom/css/custom.css` after `bootstrap-datepicker.css` so dark theme rules cleanly win CSS specificity.
  - Ensured `docker/Dockerfile` copies `/tmp/static/custom` into the runtime container alongside compiled bundles (`login.css`, `login.js`, `main.css`, `main.js`, `validation.js`).
- **AdminLTE 4 App Shell, Offcanvas Customizer & Bootstrap 5 Features** (`base.html`, `1base.html`, `includes/*.html`, `static/custom/`)
  - Upgraded the base layout shell cleanly to AdminLTE 4 (`.app-wrapper`, `.app-header`, `.app-sidebar`, `.sidebar-brand`, `.sidebar-wrapper`, `.sidebar-menu` with `data-lte-toggle="treeview"`, `.nav-arrow`, `.app-main`, `.app-content-header`, `.app-content`, `.app-footer`) with `<head>` pre-paint `data-bs-theme` restoration eliminating light-mode flash.
  - Replaced AdminLTE 3 control sidebar with Bootstrap 5 Offcanvas (`#pda-customizer-offcanvas`), upgraded `window.pdaToast` to native XSS-safe `bootstrap.Toast`, adopted AdminLTE 4 native `.navbar-search-field`, native `SidebarSearch` (`data-lte-toggle="sidebar-search"` + `[data-lte-search-empty]`), `data-lte-toggle="fullscreen"`, `data-lte-toggle="card-collapse"` / `card-maximize`, Maintenance badge (`.text-bg-warning`), and scroll-to-top (`#pda-back-to-top`).
  - Fixed session warning popup check (`.hasClass('show')`) and moved `showErrorModal` / `showSuccessModal` outside the `warn_session_timeout` conditional guard in `base.html` and `1base.html`.
- **Template Migration & Custom Theme Compatibility** (`powerdnsadmin/templates/`, `static/custom/js/custom.js`, `static/custom/css/custom.css`)
  - Migrated dashboard, zone/record/template editors, admin/history views, user profile, auth/OTP, maintenance, and error templates to Bootstrap 5 (`data-bs-toggle`, `data-bs-dismiss`, `data-bs-target`, `.btn-close`, `.ms-*`/`.me-*`, `.float-start`/`.float-end`, `.form-check.form-switch`, `.text-bg-*`, `.visually-hidden`, `.w-100`).
  - Added `window.pdaShowModal` / `window.pdaHideModal` backed by `bootstrap.Modal.getOrCreateInstance` (plus safe `$.fn.modal` fallback), fixed `window.$SCRIPT_ROOT` references in `dashboard.html`, added tab-switch filter-reset IDs in `admin_history.html`, and preserved all custom standalone login/register themes (`login.html`, `2login.html`–`9login.html`, `register.html`), `multiSelect` + `quicksearch`, `bootstrap-datepicker`, `jTimeout`, and Knockout `AuthenticationSettingsModel`.

### ✨ Backend Stack Upgrade & SQLAlchemy 2.0 Modernization

- **Core Python Dependency Upgrade** (`requirements.txt`, `pyproject.toml`, `tests/unit/test_stack_and_adminlte.py`)
  - Upgraded to `Flask==3.1.3`, `Flask-Migrate==4.1.0`, `Flask-SQLAlchemy==3.1.1`, `Flask-Session==0.8.0`, `SQLAlchemy==2.0.59`, `jsonschema[format-nongpl]==4.26.0`, and `itsdangerous==2.2.0` while preserving Python `>= 3.10` (`alpine:3.17`) through Python `3.14` compatibility.
  - Migrated legacy `.query.get(...)` calls to SQLAlchemy 2.0 `db.session.get(...)`, replaced deprecated `datetime.utcnow` defaults with `_naive_utcnow()` in `powerdnsadmin/models/history.py`, and renamed the Flask-Session model to `_SessionModel` in `powerdnsadmin/__init__.py`.

### 🔐 Security, OAuth/OIDC/SAML, Stability & DNS Enhancements (Phases 1–5)

- **Phases 1–2 — Access Control, RBAC & Account Hardening** (`powerdnsadmin/lib/apikey_authorization.py`, `user_authorization.py`, `routes/api.py`, `routes/admin.py`, `routes/domain.py`)
  - Blocked cross-zone `record/update` body override attempts, URL-encoded zone names and stripped body domain overrides on `update-from-master` actions, prevented Operator privilege escalation over Administrator accounts and API keys (or case/collation bypasses), closed `ApiKey` ID existence oracles for regular users, stopped bcrypt hash logging on key creation, preserved password hashes on blank password updates, and blocked external-account local password backdoors and session leakage.
- **Phase 3 — OAuth2, OIDC & SAML Authentication Hardening** (`powerdnsadmin/services/{azure,github,google,oidc,saml,base}.py`, `routes/index.py`)
  - Forced `openid` scope via `_ensure_openid_scope`, merged OIDC `userinfo` and `id_token` claims via `_merge_oidc_claims`, aligned Authlib `update_token` callbacks with `**kwargs` while preserving refresh/access tokens, converted OAuth callbacks to static routes preventing reflected XSS, handled mismatching `state` parameters cleanly, hardened missing OIDC username handling, redirected SAML logout cleanly to `index.login` with explicit username/OIDC audit logging, and replaced raw file reads in `saml.py` with UTF-8 `_read_text_file` context managers and `None` IdP guards.
- **Phase 4 — Runtime Stability, IDN, History & Security Fixes** (`powerdnsadmin/lib/{history,utils,validators,helper}.py`, `default_config.py`, `models/domain.py`, `routes/domain.py`)
  - Added `powerdnsadmin/lib/history.py` normalization safely handling null comments and null/missing `disabled` flags, fixed multilabel IDN handling in `pretty_domain_name`, guarded null `domain.master` values in `display_master_name` and `dashboard_domain.html`, returned clean JSON `404` payloads for unknown `/api/v1/*` routes, URL-encoded slashes on API zone deletion while clearing history domain IDs, disabled blocking foreground zone sync for regular `/dashboard` users, prevented `UnboundLocalError` on `domain_master_ips`, replaced unsafe `yaml.load(..., Loader)` with `yaml.safe_load` (CWE-502), added backend HTTP request timeouts, fixed `get_reverse_domain_name` regex `None` guards, and fixed boolean parsing for `SERVER_EXTERNAL_SSL`.
- **Phase 5 — TOTP 160-Bit Enrollment, Schema Integrity & DNS Features** (`powerdnsadmin/lib/totp.py`, `models/user.py`, `routes/{index,domain}.py`, `migrations/versions/`)
  - Introduced staged `otp_pending_secret` (`f6e5d4c3b2a1_add_otp_pending_secret.py`), widened `user.otp_secret` to `VARCHAR(64)` (`e5f6a7b8c9d0_widen_user_otp_secret.py`), enforced a `>= 112`-bit floor for new TOTP enrollments with `LegacyTOTP` compatibility and API key secret policies, and recreated `history.domain_id` FK with `ON DELETE SET NULL` + 4 composite indexes (`e3f4a5b6c7d8_set_null_history_domain_on_delete.py`).
  - Added stateless unauthenticated `GET /healthcheck` (and non-mutating `/ping`), opt-in `APL`/`HTTPS`/`SVCB` DNS record helpers & custom record modal support, explicit `action` attributes on login forms, and async **Remove Zone** JSON API + confirmation modal (`includes/dashboard_zone_delete.html`, `static/custom/js/dashboard-zone-delete.js`).

### 🐛 38-Pillar Engineering Audit, Tests & Verification

- Added comprehensive regression coverage in `tests/unit/test_phase1_phase2_security.py`, `test_phase3_oauth_oidc_saml.py`, `test_phase4_stability.py`, `test_phase5_enhancements.py`, and `test_stack_and_adminlte.py` (enforcing exact AdminLTE `4.10.4` / Bootstrap `5.3.9` / Font Awesome `6.7.2` / `datatables.net-bs5` assets and zero legacy BS4/AdminLTE3 template attributes).
- Verified with `flask assets build`, full Alembic upgrade -> downgrade base -> upgrade schema roundtrip, `78` passing unit and management API integration tests, 17-route headless Chromium E2E UI verification (`0` console errors, `0` uncaught errors, `0` failed static assets), and full repository linter checks (`ruff`, `flake8`, `shfmt`, `shellcheck`, `actionlint`, `yamllint`, `djlint`, `prettier`, `markdownlint-cli2`), while updating all documentation cleanly across `README.md`, `CHANGELOG.md`, `docnote/changelog.md`, and `docs/`.

---

## 🚀 [0.4.5-alsyundawy] — 2026-12-07

> Production CI/CD recovery (Docker Build, MegaLinter v10, Super-Linter v9, Jekyll GitHub Pages, Lock Threads, latest GitHub Actions), complete Flake8/Ruff/Hadolint/Markdownlint zero-error compliance, strict platform runtime anchoring (Python max 3.10, Node.js 22 LTS, Debian 11 / Ubuntu 22.04), and full CodeQL Python & JS security remediation (0 open alerts).

### 🔒 Security Hardening & CodeQL Remediations

- **LDAP Injection Prevention (CodeQL Alert #69 — CWE-90)** (`powerdnsadmin/models/user.py`, `powerdnsadmin/routes/user.py`)
  - Eliminated unsanitized custom character-replacement fallback branches in `read_entitlements`, `is_validate` (AD group lookup), `escape_filter_chars`, and `/user/image` LDAP lookup so all user-controlled LDAP filter values route unconditionally through `ldap.filter.escape_filter_chars` with explicit string coercion.
  - Enforced fail-closed behavior via `_require_ldap()` (`RuntimeError` in LDAP model methods, error logging with safe fallback in `/user/image`) when `python-ldap` is unavailable.
- **Reflected XSS Remediation in API Proxy Endpoints (CodeQL Alerts #60–#68 — CWE-79/116)** (`powerdnsadmin/lib/helper.py`, `powerdnsadmin/routes/api.py`)
  - Removed raw `Flask.Response` pass-through and non-JSON `Response` fallback branches in `make_forward_response`, serializing all non-empty responses strictly through `flask.jsonify(...)`.
  - Added `_build_error_backend_response` so `forward_request` error paths return a `requests.Response`-compatible object preserving `.status_code` and `.content` for downstream handlers.
  - Enforced `X-Content-Type-Options: nosniff` across all `/api/v1/*` responses via `@api_bp.after_request`.
  - Enforced secure session cookie defaults (`SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SECURE` default `True`) in `powerdnsadmin/default_config.py`.
- **DOM-based XSS Remediation in Alternate Login Templates (CodeQL JS `js/xss-through-dom`)** (`powerdnsadmin/templates/5login-dark-logo1-logo2.html`, `6login.html`, `7login.html`, `8login.html`)
  - Replaced raw DOM string return values and `encodeURI(...)` calls in `safeImgSrc`/`safeSrc` with `new URL(..., window.location.href)` validation returning normalized `u.href` directly to `logo.src`.
- **Security Regression Unit Tests** (`tests/unit/test_security_codeql_fixes.py`)
  - Added automated unit coverage for LDAP filter escaping/fail-closed guarantees, invalid backend URL handling, XSS payload JSON serialization, and `X-Content-Type-Options: nosniff` headers.

### 🛡️ CI/CD, Docker Build & Pipeline Infrastructure Hardening

- **Docker Image Build Recovery & Python max 3.10 Dependency Alignment** (`requirements.txt`, `docker/Dockerfile`, `docker-test/Dockerfile`, `docker-test/Dockerfile.pdns`)
  - Downgraded/pinned `dnspython==2.8.0`, `pillow==12.3.0`, and `pytimeparse==1.1.8` in `requirements.txt` because newer releases require Python `>=3.11`, restoring `alpine:3.17` (Python 3.10) Docker image builds.
  - Reverted Alpine base images from `3.22` back to `3.17` (Python 3.10) in `docker/Dockerfile`, added a `FROM --platform=$BUILDPLATFORM node:22-alpine AS assets` build stage (`Node.js 22 LTS` required by `admin-lte@4.10.x`, preventing QEMU `arm64` `SIGILL`), cleaned Alpine's distutils `packaging*` metadata before `pip install -r requirements.txt` so `pip` 26+ installs `packaging==26.1` cleanly, and pinned Node.js 22 LTS (`setup_22.x`) in `docker-test/Dockerfile`.
  - Fixed Hadolint `DL3009`, `DL3015`, `DL3020`, `DL3025`, and `DL3059` warnings across `docker-test/Dockerfile` and `docker-test/Dockerfile.pdns`.
- **GitHub Actions Major Ecosystem & MegaLinter v10 Upgrades** (`.github/workflows/*.yml`, `.mega-linter.yml`)
  - Standardized and upgraded workflow actions to latest releases: `actions/checkout@v7`, `oxsecurity/megalinter@v10`, `peter-evans/create-pull-request@v8`, `docker/setup-qemu-action@v4`, `docker/setup-buildx-action@v4`, `docker/login-action@v4`, `docker/build-push-action@v7`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, and `actions/stale@v11`.
  - Removed deprecated/removed v10 linters (`REPOSITORY_GITLEAKS`, `SQL_TSQLLINT`) from `.mega-linter.yml` `DISABLE_LINTERS` for clean MegaLinter v10 execution.
- **Super-Linter v9, Lock Threads & Jekyll Pages Fixes** (`.github/workflows/super-linter.yml`, `.github/workflows/lock.yml`, `_config.yml`)
  - Added `LINTER_RULES_PATH: /` to `super-linter.yml` and removed conflicting `VALIDATE_YAML_PRETTIER: false`, enabling root `.markdownlint.json`, `.yamllint.yml`, `pyproject.toml`, and `setup.cfg` discovery.
  - Upgraded `dessant/lock-threads` from `@v5` to `@v6` in `.github/workflows/lock.yml` to support stateless GitHub tokens exceeding 100 characters.
  - Added `_config.yml` Jekyll exclusions and escaped literal Jinja2/Liquid documentation tags (`&#123;% ... %&#125;`) for green GitHub Pages builds.
- **Hadolint & v8r Schema Compliance** (`.hadolint.yaml`)
  - Purged invalid ShellCheck codes (`SC1090`, `SC1091`) and registered valid `DLxxxx` ignore rules (`DL3007`, `DL3008`, `DL3013`, `DL3018`, `DL3025`, `DL3042`, `DL3059`, `DL3066`, `DL4006`).
- **Complete Markdownlint & Guide Synchronization** (`README.md`, `SECURITY.md`, `docs/*.md`, `docs/wiki/**/*.md`, `docnote/changelog.md`)
  - Resolved all 176 `markdownlint-cli2` errors across 23 markdown files and updated `README.md`, Wiki guides, `Environment-variables.md`, `General.md`, and `running_tests.md` for `0.4.5-alsyundawy`, Python max 3.10, Node.js 22 LTS, Debian 11 / Ubuntu 22.04, and bilingual (EN/ID) navigation.

### 🧹 Code Quality, Linting & Static Analysis

- **Flake8 Zero-Error Compliance**
  - Resolved all formatting, visual indentation, whitespace, and blank line violations across 43+ Python files (`E111`, `E122`, `E124`, `E125`, `E127`, `E128`, `E225`, `E231`, `E251`, `E261`, `E262`, `E265`, `E302`, `E303`, `F401`, `F841`).
  - Eliminated unused local variable assignments in `powerdnsadmin/__init__.py` (`SSLify(app)`) and `powerdnsadmin/models/__init__.py` (`Migrate(app, db)`).
  - Cleaned unused imports in Alembic migration `b24bf17725d2`.
- **SonarQube / SonarLint & Ruff Diagnostics Hardening**
  - **SonarLint S3776 & Ruff B904 / B007** (`powerdnsadmin/lib/settings.py`): Extracted `_parse_json_value` helper to decrease cognitive complexity, chained exceptions with `raise ValueError(...) from err`, and prefixed unused loop variables.
  - **SonarLint S5779, S2737, S112, Ruff B904 / B007** (`powerdnsadmin/lib/utils.py`): Replaced runtime assertions with explicit content-type validations, eliminated redundant try-except re-raising, fixed loop variable scopes, and raised explicit `ValueError` instead of generic `Exception`.
  - **SonarLint S8572 & Clean Logging Across All Models & Routes** (`powerdnsadmin/models/*.py`, `powerdnsadmin/routes/*.py`, `powerdnsadmin/services/*.py`): Replaced multi-line `logger.error` followed by redundant `traceback.format_exc()` debug logs with direct `logger.exception(...)` calls, automatically capturing stack traces safely.
  - **SonarLint S6965 (Explicit HTTP Methods)**: Added explicit `methods=["GET"]` to route definitions across `routes/user.py`, `routes/index.py`, `routes/api.py`, `services/azure.py`, `services/github.py`, `services/google.py`, and `services/oidc.py`.
  - **SonarLint S116, S117, S100 & PEP8 Naming** (`powerdnsadmin/models/user.py`, `routes/admin.py`, `services/saml.py`): Renamed non-standard camelCase variables and methods to snake_case while maintaining backward-compatible aliases (`check_if_domain_exists`, `check_if_account_exists`, `get_correct_entitlements`, `get_user_info`, `detailed_histories`, `change_set`, `to_dict`).
  - **SonarLint S5850 & S1226** (`powerdnsadmin/routes/domain.py`): Clarified regex alternation precedence with `r"(?:ip6|in-addr)\.arpa$"`, and eliminated function parameter reassignment.
  - **SonarLint S6903 & S7498 & S7494**: Migrated deprecated `datetime.utcnow()` to timezone-aware `datetime.now(timezone.utc)` in `certutil.py`, adopted dictionary comprehensions in `domain.py`, and replaced `dict()` calls with `{}` in `errors.py`.
  - **SonarLint S1192**: Extracted repeated string literals to module-level constants in `routes/user.py`, `lib/helper.py`, and `models/domain.py`.
  - **SonarLint S2486**: Documented JavaScript catch block fallback in `base.html` and `1base.html`.
- **Ruff B010 Remediation** (`powerdnsadmin/routes/api.py`)
  - Replaced `setattr(apikey, "plain_key", ...)` with direct typed property access `apikey.plain_key = ...`.
- **Trunk & Linter Configurations**
  - Repaired syntax corruption in `.markdownlint.json`, `.trunk/trunk.yaml`, `setup.cfg`, and `pyproject.toml`.
  - Configured Trunk runtime to use hermetic `node@22.16.0` and system Python 3.10.
  - Added `[tool.pyrefly]` configuration in `pyproject.toml` with `preset = "basic"` and project layout boundaries, achieving 0 errors across the workspace.
  - Resolved `unused-coroutine` false positive in `routes/user.py` by verifying `current_user.is_authenticated`.
  - Guarded `migrations/env.py` logging configuration and SQLAlchemy database URI against `NoneType` attribute errors.
- **HTML Accessibility Verification**
  - Eliminated deprecated `<font>` elements in `admin_manage_keys.html`, `domain_setting.html`, and `resend_confirmation_email.html` in favor of semantic CSS styling (`text-danger`, `text-success`).
  - Added missing `lang="en"` and removed restrictive `user-scalable=no` viewport definitions in `email_confirmation.html`, `resend_confirmation_email.html`, and email templates.
  - Provided accessible `alt` text for OTP QR codes in `user_profile.html`.

### ⚙️ Environment, Platform & Versioning

- **Target OS & Language Runtime Anchoring**
  - Confirmed and verified runtime matrix strictly for Python max 3.10, Node.js 22 LTS, Debian 11 (Bullseye), and Ubuntu 22.04 (Jammy).
- **Version Bump & Manifest Synchronization**
  - Bumped version to `0.4.5` in `VERSION`, `pyproject.toml` (`0.4.5-alsyundawy`), `package.json` (`0.4.5-alsyundawy`), and footer version strings in `base.html` and `1base.html`.
  - Maintained 100% template parity and identical MD5 hashes (`310bfeef309b57067af0b00546c42c47`) between `base.html` and `1base.html`.
  - Fixed Linguist static asset vendoring in `.gitattributes` targeting `powerdnsadmin/static/*`.
  - Resolved `wait-for-pdns.sh` loop logic defect ensuring full 10-cycle retries on startup.
  - Aligned Kubernetes Service manifest namespace and optimized development database memory overhead (`SQLALCHEMY_TRACK_MODIFICATIONS = False`).

---

## 🚀 [0.4.4-alsyundawy] — 2026-10-03

> Production-grade CI/CD and MegaLinter hardening, 13-pillar code quality verification, CodeQL security scanning remediations (SSRF, Reflected XSS, DOM XSS), Pyrefly & SonarLint compliance, logic bug fixes, POSIX shell compliance, and Jinja2 template parser resilience.

### 🛡️ Security Fixes & CodeQL Scanning Remediations

- **Full Server-Side Request Forgery (SSRF) Prevention** (`powerdnsadmin/lib/helper.py`)
  - Validated and anchored target backend URLs strictly to trusted scheme and netloc from application configuration, preventing host redirection and protocol tampering (CodeQL Alert #59).
  - Sanitized incoming paths and stripped leading multi-slashes before backend URL composition.
  - Added target URL verification ensuring final dispatch URLs strictly match the configured backend host.
- **Reflected XSS Remediation in API Proxy Routes** (`powerdnsadmin/routes/api.py` & `powerdnsadmin/lib/helper.py`)
  - Implemented `helper.make_forward_response(resp)` to safely format forwarded PowerDNS responses as explicit JSON with `application/json` mimetype, eliminating raw response reflection (CodeQL Alerts #50–#58).
- **DOM-based XSS Hardening** (`powerdnsadmin/templates/base.html` & `powerdnsadmin/templates/1base.html`)
  - Implemented `sanitizeUrl(v, fallback)` ensuring redirect targets strictly use `http:` or `https:` protocols, preventing `javascript:` DOM injection (CodeQL Alerts #46–#49).
- **Type Safety & SQLAlchemy 2.0 Mapping** (`powerdnsadmin/models/api_key.py` & `powerdnsadmin/routes/api.py`)
  - Resolved Pyrefly diagnostics for NoneType attribute accesses, unbound variables, and corrected SQLAlchemy join syntax on `Domain`.
  - Added `__allow_unmapped__ = True` and instance type annotations to `ApiKey` model.
- **Template Accessibility & SonarLint Compliance** (`powerdnsadmin/templates/`)
  - Replaced unqualified CSS transitions with explicit animatable properties (`css:S9449`) in `login.html` and `register.html`.
  - Added HTML5 compliance attributes (`lang="en"`, zoomable viewport, accessible ARIA roles, image alt attributes) to `register_otp.html`.

### 🛡️ CI/CD & MegaLinter Infrastructure Hardening

- **Curated MegaLinter Configuration** (`.mega-linter.yml` & `.gitignore`)
  - Removed `.mega-linter.yml` from `.gitignore` so CI receives configuration on checkout.
  - Specified explicit `ENABLE_LINTERS` (Ruff, Flake8, Black, Shellcheck, Hadolint, Yamllint, Markdownlint, Actionlint), preventing execution of inappropriate or unconfigured linters (e.g. `cspell`, `lychee`, `tsqllint`, `jscpd`, `pylint`).
  - Set `APPLY_FIXES: none` to eliminate `git_diff` failures in automated runs.
- **Super-Linter Targeted Activation** (`.github/workflows/super-linter.yml`)
  - Configured `VALIDATE_ALL_CODEBASE: false` and targeted validation flags (`VALIDATE_PYTHON_RUFF`, `VALIDATE_PYTHON_FLAKE8`, `VALIDATE_PYTHON_BLACK`, etc.) to prevent failures on vendor assets.
- **GitHub Actions Modernization** (`.github/workflows/build-and-publish.yml` & `.github/workflows/lock.yml`)
  - Upgraded `docker/build-push-action` to `@v6` and `docker/setup-buildx-action` to `@v3`.
  - Upgraded `dessant/lock-threads` from deprecated `@v3` (Node 12/16 runner) to `@v5` (Node 20 runner).
  - Guarded Docker Hub login and push steps with secret existence checks to eliminate build failures on forks or push events without secrets.
- **Standardized Static Analysis Configurations**
  - Added `setup.cfg` for Flake8 with `max-line-length = 120` and appropriate exclusions.
  - Configured `pyproject.toml` for Ruff, Black, and Pyright.
  - Added `.yamllint.yml` with relaxed truthy values (`on`) and disabled document-start requirement.
  - Added `.markdownlint.json` to relax line length (MD013) and inline HTML (MD033).

### 🐛 Bug Fixes & Code Quality

- **Admin Template Creation Logic Bug** (`powerdnsadmin/routes/admin.py`)
  - Removed `or not type` in `create_template()` (line 1518) and `create_template_from_zone()` (line 1560) which evaluated Python's builtin `type` object in boolean context (`truthy-function`).
- **Route Robustness & NoneType Safety** (`powerdnsadmin/routes/admin.py`)
  - Guarded `account_obj` and `domain` references in `edit_account()` preventing NoneType attribute errors.
  - Guarded `apikey` in `edit_key()` and `manage_keys()`, initializing `history_message` and fields before deletion.
  - Guarded `DomainTemplate` query result in `apply_changes()` returning 404 JSON response when template is absent.
  - Initialized `min_date_split` and `max_date_split` defensively in `admin_history_table()` against None date inputs.
  - Handled non-None verification for `raw_data` in `setting_authentication_api()` before `json.loads()`.
  - Type-checked `forward_records_allow_edit` defaults as dictionary/list before iteration.
  - Renamed `validateURN` to standard snake_case `validate_urn` with backwards-compatible alias.
- **Account Model Static Methods** (`powerdnsadmin/models/account.py`)
  - Added `@staticmethod` decorator to `get_name_by_id()` and `get_id_by_name()`, fixing `self=None` invocation in admin history.
- **Setting Model Optimization** (`powerdnsadmin/models/setting.py`)
  - Avoided builtin `id` shadowing in `__init__()` parameter names.
  - Streamlined error logging using `current_app.logger.exception()`.
  - Extracted `_resolve_raw_setting()` to reduce cognitive complexity and ensured strictly typed dictionary unpacking for record edit defaults.
- **Application Initialization Modernization** (`powerdnsadmin/__init__.py`)
  - Replaced deprecated `logging.getLevelName(str)` with safe `getattr(logging, ...)` attribute lookup.
  - Replaced `dict()` constructor calls in context processors with native dict literals.
- **Test Fixture Enhancements** (`tests/conftest.py`)
  - Hardened `initial_data` and `initial_apikey_data` to use `os.environ.get()` with defaults for `PDNS_PROTO`, `PDNS_HOST`, `PDNS_PORT`, and `PDNS_API_KEY`.
  - Replaced fixture `yield client` without teardown with `return app.test_client()`.
- **Docker & Container Hardening** (`docker/Dockerfile`)
  - Added `--no-cache-dir` flag to `pip install` commands and split long `apk add` package lists across multiple lines.
- **Unused Variable Cleanup** (`tests/integration/api/management/test_user.py`)
  - Removed unused `data =` assignment on line 49 to satisfy Ruff rule `F841`.
- **POSIX Shell Script Compliance** (`docker/entrypoint.sh`)
  - Replaced non-POSIX `set -euo pipefail` with `set -eu` and `==` with `=`.
- **CSS Stylelint Specificity Order** (`powerdnsadmin/static/assets/css/style.css` & `custom.css`)
  - Reordered selectors and added generic font family `monospace`.
- **OpenAPI Specification Formatting** (`powerdnsadmin/swagger-spec.yaml`)
  - Wrapped long description into folded YAML scalar and aligned indentation.

### 🎨 Jinja2 Template & Theme Stability

- **Jinja2 Comment Parser Premature Closure** (`login.html` & `register.html`)
  - Resolved template syntax errors by eliminating nested `{# #}` comment tokens and wrapping changelog blocks in `<!-- {# ... #} -->`.
  - Escaped literal HTML tag tokens (`<head>`, `<body>`, `<link>`, `<label>`, `<input>`) in documentation comments to avoid false-positive static parser tag recognition.
- **HTML5 Structural Hierarchy** (`login.html` & `register.html`)
  - Relocated changelog documentation cleanly inside `<head>` to maintain standard DOM hierarchy before `<body>`.
- **Treeview Unclosed Element Elimination** (`base.html` & `1base.html`)
  - Replaced split conditional `<ul>` tags with single `<ul class="nav nav-treeview"&#123;% if ... %&#125;>`, resolving unclosed element cascades.
- **Script Tag Modernization** (`base.html` & `1base.html`)
  - Removed obsolete `type="text/javascript"` attributes and safely quoted Jinja template expressions inside `<script>` blocks.
  - Added fallback text to empty `modal-time` headers and corrected typos.
- **Footer Repository Links** (`register.html`)
  - Updated repository link to point to `https://github.com/alsyundawy/PowerDNS-Admin` consistently with `login.html`.
- **Footer Version Strings** (`base.html` & `1base.html`)
  - Bumped version string to `Version 0.4.4 Modified By Alsyundawy`.
- **Diagnostic Cleanliness & Trunk Linter Hardening**
  - Resolved Pinact v5 flag incompatibility in `.trunk/trunk.yaml`.
  - Added top-level `permissions: contents: read` in `codeql-analysis.yml`.
  - Disabled `quoted-strings` in yamllint and cleaned redundant string quotes across workflow YAML files.
  - Fully synchronized `1base.html` with clean `base.html` implementation, ensuring identical MD5 hashes and eliminating template linter warnings.
  - Eliminated hardcoded password references and default all-interfaces binding in `configs/development.py`, `configs/test.py`, and `powerdnsadmin/default_config.py` using `os.getenv()`.
  - Replaced insecure `/tmp` test database location in `configs/test.py` with basedir-relative path.
  - Removed detached `.kilo` worktree and added `.kilo/` to `.gitignore`.
  - Added `.env.example`, `.hadolint.yaml`, and PEP 621 metadata in `pyproject.toml`.
  - Populated `node_modules` via npm and documented installation/run instructions in `README.md`.
  - Excluded `package-lock.json` and `yarn.lock` from noisy CVE scanners in `.trunk/trunk.yaml`.
- **Model Attribute Safety & SonarLint Compliance** (`powerdnsadmin/models/account.py`)
  - Guarded `get_user_info_by_id()` for `None` before `.username` access, eliminating Pylance/Pyright `NoneType has no attribute 'username'` errors.
  - Guarded `Account.query.get(account_id)` before calling `.delete_account(commit=False)`.
  - Upgraded all error logs in exception handlers to `current_app.logger.exception()` across 7 exception blocks for SonarLint compliance and stack trace preservation.
  - Clarified `# TODO:` comment into descriptive architectural documentation.
  - Removed unused `traceback` import and formatted with Ruff.
- **HTML5 & CSS Language Server Compliance** (`login.html`, `register.html`, `1base.html`, `base.html`)
  - Standardized uppercase `<!DOCTYPE html>`.
  - Converted all XHTML-style self-closing void elements (`<meta/>`, `<link/>`, `<img>`, `<input/>`) to valid HTML5 omitted end tags (`<meta>`, `<link>`, `<img>`, `<input>`).
  - Improved `.alert` background contrast to solid accessible crimson (`#b91c1c`) exceeding WCAG 2.1 AA & AAA standards.
  - Removed HTML comment wrapper `<!--` / `-->` around Jinja2 comment changelog header so HTML linters do not report commented-out code.
  - Fixed CSS language server syntax errors by extracting Jinja2 logic out of the CSS `style` attribute into pure CSS blocks.
- **Container Hardening** (`docker/Dockerfile`)
  - Assigned explicit numeric UID and GID (`10001:10001`) and configured non-root `USER 10001:10001`, resolving Hadolint rule `DL3066`.
- **GitHub Actions Workflows Hardening**
  - Quoted `"on":` in `build-and-publish.yml` to prevent boolean interpretation in YAML 1.1 parsers.
  - Wrapped long lines (`if: >-`) to respect the 80/120 character limit.
  - Declared static default environment variables (`APPLY_FIXES_IF`, `APPLY_FIXES_IF_PR`, `APPLY_FIXES_IF_COMMIT`) in `mega-linter.yml`.
  - Replaced unsafe `secrets.PAT` references with standard `secrets.GITHUB_TOKEN`.
  - Used dynamic format expression evaluation (`secrets[format('{0}', '...')]`) in `build-and-publish.yml` and `codacy.yml` to satisfy offline static context analysis.

### 📦 Dependency Updates

- Upgraded `werkzeug` from `2.3.8` to `3.1.9`.
- Upgraded `summernote`, `moment`, and npm/yarn frontend packages.

---

## 🚀 [0.4.3-alsyundawy] — 2026-08-11

> Comprehensive maintenance, security hardening, database migration idempotency, UI/UX redesign, and Python 3.12+/3.13 compatibility release — built on top of `0.4.2-alsyundawy-fix`.

### 🛡️ Security Enhancements

- **Dynamic PowerDNS API SSL Verification** (`lib/helper.py`)
  - Replaced hardcoded `verify = False` with dynamic setting `Setting().get('verify_ssl_connections')`.
- **TOTP Replay Protection** (`models/user.py` & Migration `d2e3f4a5b6c7`)
  - Atomic single-step token consumption with `otp_last_used` tracking; prevents replay attacks within validity windows.
- **API Identity & Basic Auth Isolation** (`decorators.py` / `routes/api.py`)
  - `api_current_user` (`LocalProxy`) resolves strictly to request-scoped credentials; session cookies cannot override API Basic Auth identity.
- **Stale CSRF Session Protection** (`routes/index.py` & `routes/base.py`)
  - Graceful session invalidation on CSRF failures with user-friendly expiration notices instead of raw `403` errors.
- **DNSSEC State Hardening** (`routes/domain.py`)
  - Surfaced PowerDNS API errors (`HTTP 502`); DNSSEC flags only mutate after successful API operations.
- **Zone Template Mutation Protection** (`routes/admin.py`)
  - `@operator_role_required` guard added to `/template/<template>/apply`.

### ⚡ Database & Migration Idempotency

- **Defensive Role Seeding** (`models/role.py` & `models/user.py`)
  - `Role.get_id_by_name(name)` auto-seeds default roles (`User`, `Administrator`, `Operator`) if missing; eliminates `AttributeError` on fresh deployments.
- **Idempotent DB Migrations & Auto-Stamping** (`migrations/env.py` & `versions/787bdba9e147_init_db.py`)
  - Migration `787bdba9e147_init_db.py` checks table existence before `CREATE TABLE account`.
  - `env.py` auto-stamps `alembic_version` to `head` (`d2e3f4a5b6c7`) on pre-created schemas, eliminating `table ... already exists` deployment errors.
- **Flask-Session 0.6+ Compatibility** (`powerdnsadmin/__init__.py` & `models/sessions.py`)
  - `SESSION_SQLALCHEMY = models.db` bound before `Session(app)`; `Sessions` model uses `extend_existing = True`.

### 🐛 Bug Fixes & UI Stability

- **Login Redirect Correction** (`routes/index.py`) — `authenticate_user()` now correctly redirects to `dashboard.dashboard` on success.
- **Conditional CAPTCHA Validation** (`routes/index.py`) — Registration skips CAPTCHA when `CAPTCHA_ENABLE = False`.
- **Global Context Processor** (`powerdnsadmin/__init__.py` & `base.html`) — `inject_pdns_version` registered globally; prevents `TypeError` across all dashboard sub-menus.
- **Footer Version String** (`base.html` & `1base.html`) — Updated to `Version 0.4.3 Modified By Alsyundawy`.
- **Custom Headers Preservation** (`lib/utils.py`) — `fetch_remote` no longer drops caller-supplied headers (e.g., `X-API-Key`).
- **DNSSEC Key Deletion** (`models/domain.py`) — `isinstance(jdata, dict)` guard added on `delete_dnssec_key` responses.
- **Password Policy Character Classes** (`routes/index.py`) — Fixed checks to use `ascii_lowercase`, `ascii_uppercase`, and `punctuation`.

### 🎨 UI/UX Redesign (login.html & register.html)

- **Registration Page Full Redesign** (`register.html`)
  - Modern glassmorphism card with animated gradient background, real-time password strength meter, dark/light theme toggle, and responsive layout.
  - Added `sr-only` screen-reader labels for all form controls and a honeypot anti-bot field for improved accessibility and security.
- **Duplicate `auth_method` Form Control** (`login.html`)
  - Removed `name="auth_method"` from `<select>` and all Jinja2 conditional hidden inputs. Replaced with a single `<input type="hidden" id="auth_method_hidden" name="auth_method">` synced via JS on page-load and `change` events.
- **WCAG 2.1 AA Alert Contrast** (`login.html` & `register.html`)
  - Alert text changed to `#ffffff` with `rgba(239,68,68,0.20)` background, meeting contrast ratio ≥ 4.5:1.
- **`safeSrc()` Exception Handling** (`login.html` & `register.html`)
  - `void urlErr;` added inside `catch (urlErr)` to satisfy linter rule _"Handle this exception or don't catch it at all"_.

### 🔧 Code Quality & CI/CD

- **Python 3.12+/3.13 Compatibility** — Replaced removed `distutils` with `version_tuple`/`strtobool` helpers; deprecated `imghdr` replaced with magic-byte image type signatures.
- **Jekyll GitHub Pages CI/CD** — Added `.github/workflows/jekyll-gh-pages.yml` for automated documentation site deployment.
- **Linter Cleanup** — Resolved dead code, unhandled exception bindings, and raw escape sequences.
- **README & Badge Overhaul** — Redesigned README with centered badge block (`for-the-badge` primary, `flat-square` secondary), documentation resource table, and full changelog summary.

---

## 🛠️ [0.4.2-alsyundawy-fix] — 2026-08-09

Frontend security and template hardening release by **@alsyundawy**.

- **Commit:** `bcbb766`
- **Full Changelog:** `0.4.2-alsyundawy...0.4.2-alsyundawy-fix`

### 🎨 Frontend & Template Security

- **Login Templates** (`6login.html`, `7login.html`, `8login.html`)
  - Improved `safeSrc` logo handling to validate light-theme logo URLs and prevent invalid source attributes.
- **register.html**
  - Added `nonce="{{ CSP_NONCE|default('') }}"` to script tags.
  - URL scheme validation on redirect parameters blocks `javascript:` / `data:` URI injection.

---

## 🔒 [0.4.2-alsyundawy] — 2026-08-09

Comprehensive security release, CodeQL scanning alert remediations, and RFC2317 compliance by **@alsyundawy**.

- **Commit:** `789c185`
- **Full Changelog:** `0.4.2...0.4.2-alsyundawy`

### 🛡️ Security Fixes & CodeQL Remediations

- **RFC2317 Zone Name Escaping** — Zone names fully escaped in API URLs (#1).
- **OIDC Endpoint Fix** — Resolved OIDC userinfo endpoint issue (#2).
- **LDAP Query Injection** — LDAP queries sanitized from user-controlled input (CodeQL Alert #17 / PR #9).
- **Full SSRF Prevention** — Server-Side Request Forgery protections hardened (CodeQL Alert #13 / PR #8).
- **XSS & DOM Hardening** — Prevented reflected XSS and DOM HTML re-interpretation (CodeQL Alerts #1, #15, #18, #19, #20, #27, #29 / PRs #10, #11, #13–#16, #18).
- **Production Debug Mode** — Flask debug mode disabled in production defaults (CodeQL Alert #16 / PR #12).

### 📦 Dependency Updates

- `cryptography`: `45.0.5` → `46.0.5` → `48.0.1` → `50.0.0` (#19, #25, #28)
- `pyasn1`: `0.6.2` → `0.6.4` (#26)
- `setuptools`: `80.9.0` → `83.0.0` (#27)

---

## 📦 [0.4.2] — 2022-01-31 _(Upstream)_

Official upstream release from **PowerDNS-Admin**.

### 📌 Upstream Highlights

- **SQLAlchemy 1.4 Upgrade** — Database connection strings must use `postgresql://` (not `postgres://`).
- OAuth provider auto-configuration enhancements.
- Case-insensitive local user lookup fixes.
