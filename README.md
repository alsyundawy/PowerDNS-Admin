# ⚡ PowerDNS-Admin — Modified by Alsyundawy

[![Version](https://img.shields.io/badge/version-0.4.6--alsyundawy-brightgreen?style=for-the-badge)](https://github.com/alsyundawy/PowerDNS-Admin/releases)
[![Python](https://img.shields.io/badge/python-%3E%3D3.10-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/node.js-22%20LTS-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Platform](https://img.shields.io/badge/OS-Debian%2011%20%7C%20Ubuntu%2022.04-e95420?style=for-the-badge&logo=linux&logoColor=white)](docs/wiki/install/Running-PowerDNS-Admin-on-Ubuntu-or-Debian.md)
[![Latest Release](https://img.shields.io/github/v/release/alsyundawy/PowerDNS-Admin?style=for-the-badge&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/releases)
[![License](https://img.shields.io/github/license/alsyundawy/PowerDNS-Admin?style=for-the-badge)](LICENSE)
[![Maintenance](https://img.shields.io/maintenance/yes/9999?style=for-the-badge)](https://github.com/alsyundawy/PowerDNS-Admin/)

[![GitHub Issues](https://img.shields.io/github/issues/alsyundawy/PowerDNS-Admin?style=flat-square&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/issues)
[![GitHub Pull Requests](https://img.shields.io/github/issues-pr/alsyundawy/PowerDNS-Admin?style=flat-square&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/pulls)
[![GitHub Stars](https://img.shields.io/github/stars/alsyundawy/PowerDNS-Admin?style=flat-square&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/alsyundawy/PowerDNS-Admin?style=flat-square&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/network/members)
[![Contributors](https://img.shields.io/github/contributors/alsyundawy/PowerDNS-Admin?style=flat-square&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/graphs/contributors)

[![Donate PayPal](https://img.shields.io/badge/Donate-PayPal-003087?style=flat-square&logo=paypal&logoColor=white)](https://www.paypal.me/alsyundawy)
[![Donate Ko-fi](https://img.shields.io/badge/Donate-Ko--fi-ff5e5b?style=flat-square&logo=ko-fi&logoColor=white)](https://ko-fi.com/alsyundawy)
[![GitHub Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?style=flat-square&logo=github-sponsors&logoColor=white)](https://github.com/sponsors/alsyundawy)

---

> **Languages / Bahasa:** English Documentation (`README.md`, [Wiki](docs/wiki/README.md), [CHANGELOG.md](CHANGELOG.md)) | [Catatan Teknis & Changelog Bahasa Indonesia (`docnote/changelog.md`)](docnote/changelog.md)

A **modern, secure, and feature-rich** Web Management Interface for [PowerDNS](https://www.powerdns.com/), enhanced with advanced security hardening (CodeQL zero-alert compliance), Role-Based Access Control (RBAC), multi-backend authentication, dynamic zone templating, AdminLTE `4.10.4` + Bootstrap `5.3.9` + Font Awesome `6.7.2` dark mode & appearance customizer, modern runtime support (Python >= 3.10 through 3.14, Node.js 22 LTS, Debian 11/12 / Ubuntu 22.04/24.04), and automated database migration idempotency — maintained by **[@alsyundawy](https://github.com/alsyundawy)**.

---

## 🌟 Key Features

| Category               | Features                                                                                                                                                                                                  |
| :--------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 🌐 **Zone Management** | Forward & Reverse DNS (IPv4/IPv6 PTR), Zone Templating, IDN/Punycode, DNSSEC Management                                                                                                                   |
| 🔐 **Authentication**  | Local, SAML 2.0, LDAP (OpenLDAP/Active Directory), OAuth2 (Google, GitHub, Azure, OpenID)                                                                                                                 |
| 🛡️ **Security**        | TOTP 2FA with Replay Protection, RBAC, API Key Isolation, CSRF Protection, SSRF/XSS/LDAP Injection Hardening, `nosniff` API Headers, HttpOnly/Secure Session Cookie Defaults                              |
| 📊 **Monitoring**      | Real-time PowerDNS Stats, Activity Logging, Audit Trail, Zone Change History                                                                                                                              |
| ⚡ **Automation**      | RESTful API for Zone/Record Automation, DynDNS2 Protocol, Docker & Compose Ready                                                                                                                          |
| 🐍 **Compatibility**   | Python >= 3.10 (`alpine:3.17` 3.10–3.14), Node.js 22 LTS, Debian 11/12 & Ubuntu 22.04/24.04, Flask 3.1.3, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.59, AdminLTE 4.10.4, Bootstrap 5.3.9, Font Awesome 6.7.2 |

---

## 📦 Installation & Setup Instructions

### Option 1 — Docker _(Recommended)_

Pull and run the official Docker container:

```bash
docker run -d \
  --name powerdns-admin \
  -e SECRET_KEY='replace-with-a-long-secure-random-key' \
  -v pda-data:/data \
  -p 9191:80 \
  alsyundawy/pda-legacy:latest
```

### Option 2 — Docker Compose

Clone the repository and spin up with Docker Compose:

```bash
git clone https://github.com/alsyundawy/PowerDNS-Admin.git
cd PowerDNS-Admin
docker-compose up -d
```

### Option 3 — Manual Setup (Python >= 3.10 & Node.js 22 LTS)

```bash
git clone https://github.com/alsyundawy/PowerDNS-Admin.git
cd PowerDNS-Admin
python3.10 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
yarn install --pure-lockfile
export FLASK_APP=powerdnsadmin/__init__.py
flask db upgrade
flask assets build
```

---

## 🏃 Run & Usage Instructions

Once installed, start the PowerDNS-Admin web application:

```bash
# Development mode
flask run --host=0.0.0.0 --port=9191

# Production mode with Gunicorn
./docker/entrypoint.sh gunicorn
```

Access the interface in your browser at `http://localhost:9191`.
Default credentials on first boot will prompt for administrator account creation.

---

## ⚙️ Configuration & Environment Variables

PowerDNS-Admin supports configuration via environment variables or custom config files (`docker_config.py` / `config.py`):

| Variable                  | Description                                                | Default                   |
| :------------------------ | :--------------------------------------------------------- | :------------------------ |
| `SECRET_KEY`              | Secret key for session encryption                          | _(Required)_              |
| `SQLALCHEMY_DATABASE_URI` | Database connection URI                                    | `sqlite:////data/pdns.db` |
| `PDNS_STATS_URL`          | PowerDNS API endpoint URL                                  | `http://127.0.0.1:8081`   |
| `PDNS_API_KEY`            | PowerDNS API Key                                           | `""`                      |
| `CAPTCHA_ENABLE`          | Enable CAPTCHA on registration page                        | `True`                    |
| `SESSION_COOKIE_HTTPONLY` | Enforce `HttpOnly` flag on session cookie                  | `True`                    |
| `SESSION_COOKIE_SECURE`   | Enforce `Secure` flag on session cookie (env-configurable) | `True`                    |
| `PDNS_ADMIN_LOG_LEVEL`    | Application log verbosity (`WARNING`, `INFO`, `DEBUG`)     | `WARNING`                 |

---

## 📸 Interface Preview

![Dashboard Preview](docs/screenshots/dashboard.png)

---

## 📋 Changelog Summary

### 🚀 [0.4.6-alsyundawy] — 2026-12-08

> Core stack upgrade (`Flask 3.1.3`, `Flask-SQLAlchemy 3.1.1`, `Flask-Migrate 4.1.0`, `Flask-Session 0.8.0`, `SQLAlchemy 2.0.59`, `jsonschema 4.26.0`, `itsdangerous 2.2.0`), full **AdminLTE `4.10.4` + Bootstrap `5.3.9` + Font Awesome `6.7.2`** UI migration (`datatables.net-bs5`, `data-bs-theme` Dark Mode, Offcanvas Appearance Customizer, `SidebarSearch`, `bootstrap.Toast`, Card Collapse/Maximize), Phases 1–5 security/OAuth/OIDC/SAML/stability/database enhancements, and recursive 38-pillar audit across Python, templates, JS/CSS, Shell, and Dockerfiles.

- **AdminLTE `4.10.4` + Bootstrap `5.3.9` + Font Awesome `6.7.2` UI Migration** — Upgraded frontend dependencies (`admin-lte@4.10.4`, `bootstrap@5.3.9`, `@fortawesome/fontawesome-free@6.7.2`, `datatables.net-bs5`), added `ModernBrowserCssFilter` in `powerdnsadmin/assets.py`, migrated all App Shell/Dashboard/Zone/Admin/History/Profile/Auth/Error templates to BS5 (`data-bs-*`, `.btn-close`, `.form-check.form-switch`), upgraded customizer to Bootstrap 5 **Offcanvas** (`#pda-customizer-offcanvas`) and `window.pdaToast` to `bootstrap.Toast`, fixed null `domain.master` in `display_master_name` / `dashboard_domain.html`, and preserved all custom login/register themes (`login.html`, `2login.html`–`9login.html`, `register.html`), `multiSelect`, `bootstrap-datepicker`, and `jTimeout`.
- **Stack Upgrade & SQLAlchemy 2.0 Modernization** — Upgraded `Flask==3.1.3`, `Flask-Migrate==4.1.0`, `Flask-SQLAlchemy==3.1.1`, `Flask-Session==0.8.0`, `SQLAlchemy==2.0.59`, `jsonschema[format-nongpl]==4.26.0`, and `itsdangerous==2.2.0`; replaced `.query.get()` with `db.session.get()`, updated model timestamps, and kept full Python `>= 3.10` (`alpine:3.17`) through Python `3.14` compatibility.
- **Security, OAuth/OIDC/SAML, Stability & Schema Hardening (Phases 1–5)** — Enforced cross-zone/RBAC/API-key/password isolation guards, hardened OIDC/OAuth2/SAML discovery/claims/tokens/logout and UTF-8 resource handling, added `lib/history.py` normalization & multilabel IDN/API error/timeout hardening, staged 160-bit `otp_pending_secret` + widened 64-char `otp_secret` (`>=112`-bit floor + `LegacyTOTP`), `history.domain_id` `ON DELETE SET NULL` + 4 composite indexes, `APL`/`HTTPS`/`SVCB` records, `/healthcheck`, and async **Remove Zone** modal.

### 🚀 [0.4.5-alsyundawy] — 2026-12-07

> Security hardening closing all CodeQL Python & JS scanning findings, Python max 3.10 & Node.js 22 LTS dependency alignment, Docker & CI/CD pipeline recovery (MegaLinter v10, Super-Linter v9, Jekyll Pages, Lock Threads, latest GitHub Actions), zero-error Flake8/Ruff/Markdownlint/Hadolint compliance, and full documentation synchronization.

#### 🔒 Security & CodeQL Remediations

- **LDAP Injection Prevention (CodeQL #69, CWE-90)** — Removed unsanitized fallback escaping in `models/user.py` and `routes/user.py`, enforcing unconditional `ldap.filter.escape_filter_chars` sanitization and fail-closed `RuntimeError` guards when `python-ldap` is absent.
- **Reflected XSS Prevention in API Proxy Routes (CodeQL #60–#68, CWE-79/116)** — Eliminated raw `Response` pass-through and non-JSON fallbacks in `lib/helper.py`, enforced `flask.jsonify(...)` serialization across all proxy endpoints, preserved `.status_code` error contracts via `_build_error_backend_response`, and added `X-Content-Type-Options: nosniff` via `@api_bp.after_request` in `routes/api.py`.
- **DOM XSS & Cookie Security** — Aligned legacy login templates (`5login-dark-logo1-logo2.html`, `6login.html`, `7login.html`, `8login.html`) with URL-normalized `safeSrc` sanitization returning `u.href`; enforced `SESSION_COOKIE_HTTPONLY = True` and env-configurable `SESSION_COOKIE_SECURE = True` default in `default_config.py`.

#### 🛠️ Runtime, Build & CI/CD Recovery

- **Python max 3.10 & Node.js 22 LTS Compatibility** — Pinned `dnspython==2.8.0`, `pillow==12.3.0`, and `pytimeparse==1.1.8` in `requirements.txt` (fixing Docker `alpine:3.17` builds), pinned `setup_22.x` in `docker-test/Dockerfile`, and resolved Hadolint warnings in `docker/Dockerfile`, `docker-test/Dockerfile`, and `docker-test/Dockerfile.pdns`.
- **CI Workflows, Latest GitHub Actions & Full Linter Compliance** — Added `LINTER_RULES_PATH: /` to `super-linter.yml`, upgraded GitHub Actions across all workflows (`actions/checkout@v7`, `oxsecurity/megalinter@v10`, `peter-evans/create-pull-request@v8`, `docker/build-push-action@v7`, `docker/setup-buildx-action@v4`, `docker/setup-qemu-action@v4`, `docker/login-action@v4`, `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5`, `actions/stale@v11`, `dessant/lock-threads@v6`), added `_config.yml` Jekyll exclusions, and achieved 0 errors across Flake8, Ruff, Yamllint, Actionlint, Hadolint, ShellCheck, and Markdownlint-cli2.

### 🚀 [0.4.4-alsyundawy] — 2026-10-03

> Production-grade CI/CD and MegaLinter hardening, 13-pillar code quality verification, logic bug fixes, POSIX shell compliance, and Jinja2 template parser resilience.

#### 🛡️ CI/CD & MegaLinter Infrastructure Hardening

- **Curated MegaLinter Configuration** — Removed `.mega-linter.yml` from `.gitignore` and configured valid MegaLinter v9 syntax with explicit `ENABLE_LINTERS`, cutting CI runtime by over 80%.
- **Super-Linter & Action Upgrades** — Upgraded GitHub Actions to Node 20 runners (`docker/build-push-action@v6`, `dessant/lock-threads@v5`) and guarded Docker Hub auth against missing fork secrets.
- **Unified Linting System** — Standardized Flake8 (`setup.cfg`), Ruff & Black (`pyproject.toml`), Yamllint (`.yamllint.yml`), and Markdownlint (`.markdownlint.json`).

#### 🐛 Code & Logic Defect Remediation

- **Admin Template Creation Logic** — Resolved `truthy-function` logic bug in `powerdnsadmin/routes/admin.py` where builtin `type` was checked in boolean context.
- **Test Fixture Environment Defaults** — Hardened `tests/conftest.py` with `os.environ.get()` defaults to eliminate `KeyError` crashes in standalone environments.
- **POSIX Shell Script Hardening** — Fixed `docker/entrypoint.sh` for strict POSIX compliance (`set -eu`, `[ "$1" = "gunicorn" ]`) and resolved Hadolint warnings.
- **Package Metadata Specification** — Added standard npm package metadata (`name`, `version`, `private`) to `package.json`.

#### 🎨 Jinja2 Template & Theme Stability

- **Jinja2 Comment Parser Bug Fix** — Fixed premature comment closures in `login.html` and `register.html` that caused template parser syntax errors.
- **HTML5 Structural Compliance** — Relocated Jinja2 comment blocks cleanly inside `<head>` to maintain standard DOM hierarchy.
- **Footer Repository Links** — Synchronized footer repository links and version display across all base and authentication templates.

### 🚀 [0.4.3-alsyundawy] — 2026-08-11

> Comprehensive maintenance, security hardening, database migration idempotency, UI/UX redesign, and Python 3.12+/3.13 compatibility — built on top of `0.4.2-alsyundawy-fix`.

#### 🛡️ Security Enhancements

- **Dynamic SSL Verification** — Replaced hardcoded `verify = False` with `Setting().get('verify_ssl_connections')` in `lib/helper.py`.
- **TOTP Replay Protection** — Atomic token consumption via `otp_last_used`; prevents replay attacks.
- **API Identity Isolation** — `api_current_user` (`LocalProxy`) ensures session cookies cannot override API Basic Auth.
- **Stale CSRF Handling** — Graceful session invalidation on CSRF failures with user-friendly notices (no raw `403`).
- **DNSSEC State Hardening** — DNSSEC flags only mutate after confirmed API success (`HTTP 502` surfaced).
- **Zone Template Authorization** — `@operator_role_required` guard on `/template/<template>/apply`.

#### ⚡ Database & Migration Idempotency

- **Defensive Role Seeding** — `Role.get_id_by_name(name)` auto-seeds default roles on empty databases.
- **Idempotent Migrations** — `787bdba9e147_init_db.py` checks table existence before `CREATE TABLE`; `env.py` auto-stamps `alembic_version` to `head`.
- **Flask-Session 0.6+ Compatibility** — `SESSION_SQLALCHEMY = models.db` bound before `Session(app)`; `Sessions` uses `extend_existing = True`.

#### 🐛 Bug Fixes & UI Stability

- **Login Redirect** — Fixed `authenticate_user()` to redirect to `dashboard.dashboard` on success.
- **CAPTCHA Toggle** — Registration skips CAPTCHA validation when `CAPTCHA_ENABLE = False`.
- **Context Processor** — `inject_pdns_version` registered globally; prevents `TypeError` on dashboard sub-menus.
- **Footer Version String** — Updated to `Version 0.4.3 Modified By Alsyundawy`.
- **Custom Headers** — `fetch_remote` no longer drops caller-supplied headers (e.g., `X-API-Key`).
- **DNSSEC Key Deletion** — `isinstance(jdata, dict)` guard added in `models/domain.py`.
- **Password Policy** — Fixed character class checks to use `ascii_lowercase`, `ascii_uppercase`, and `punctuation`.

#### 🎨 UI/UX Redesign (login.html & register.html)

- **Registration Page** — Fully redesigned with modern glassmorphism card, animated gradient background, real-time password strength meter, and dark/light theme toggle.
- **Duplicate Form Control** — Single `<input type="hidden" id="auth_method_hidden">` replaces duplicate controls; JS syncs the dropdown.
- **WCAG 2.1 AA Alert Contrast** — Alert text `#ffffff` with `rgba(239,68,68,0.20)` background (contrast ≥ 4.5:1).
- **`safeSrc()` Linter Compliance** — `void urlErr;` added in `catch` block; screen-reader labels and honeypot field included.

#### 🔧 Code Quality & CI/CD

- **Python 3.12+/3.13** — Replaced `distutils` and deprecated `imghdr` with modern alternatives.
- **Jekyll CI/CD** — Added `.github/workflows/jekyll-gh-pages.yml` for automated GitHub Pages deployment.
- **Linter Cleanup** — Resolved dead code, unhandled exception bindings, and raw escape sequences.

---

### 🛠️ [0.4.2-alsyundawy-fix] — 2026-08-09

Frontend security and template hardening. Commit: `bcbb766`.

- `safeSrc` logo URL validation improvements; CSP nonce on `register.html`; redirect URL scheme validation.

---

### 🔒 [0.4.2-alsyundawy] — 2026-08-09

Comprehensive security & CodeQL remediation release. Commit: `789c185`.

- RFC2317, OIDC, LDAP injection, SSRF, XSS/DOM hardening, production debug mode disabled.
- Dependencies: `cryptography` → `50.0.0`, `pyasn1` → `0.6.4`, `setuptools` → `83.0.0`.

---

### 📦 [0.4.2] — 2022-01-31 _(Upstream)_

SQLAlchemy 1.4 upgrade (`postgresql://` URI required), OAuth auto-config, case-insensitive user lookup.

---

## 📖 Documentation & Resources

| Resource               | Link                                           |
| :--------------------- | :--------------------------------------------- |
| 📄 API Reference       | [docs/API.md](docs/API.md)                     |
| 🔑 OAuth Setup Guide   | [docs/oauth.md](docs/oauth.md)                 |
| 📚 User & Admin Wiki   | [docs/wiki/README.md](docs/wiki/README.md)     |
| 🧪 Testing Guide       | [docs/running_tests.md](docs/running_tests.md) |
| 🔒 Security Policy     | [SECURITY.md](SECURITY.md)                     |
| 📋 Full Changelog (EN) | [CHANGELOG.md](CHANGELOG.md)                   |
| 📝 Catatan Teknis (ID) | [docnote/changelog.md](docnote/changelog.md)   |
| 🤝 Contribution Guide  | [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)   |

---

## 📜 License

This project is licensed under the [MIT License](LICENSE).
Maintained with ❤️ by **[@alsyundawy](https://github.com/alsyundawy)**.
