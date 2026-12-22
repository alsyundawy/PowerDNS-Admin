# ⚡ PowerDNS-Admin — Modified by Alsyundawy

[![Version](https://img.shields.io/badge/version-2026.12--alsyundawy-brightgreen?style=for-the-badge)](https://github.com/alsyundawy/PowerDNS-Admin/releases)
[![Python](https://img.shields.io/badge/python-3.12--3.14-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/node.js-24%20LTS%20%7C%20Yarn%204.19-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Platform](https://img.shields.io/badge/OS-Debian%20%3E%3D12%20%7C%20Ubuntu%20%3E%3D24.04-e95420?style=for-the-badge&logo=linux&logoColor=white)](docs/wiki/install/Running-PowerDNS-Admin-on-Ubuntu-or-Debian.md)
[![Latest Release](https://img.shields.io/github/v/release/alsyundawy/PowerDNS-Admin?style=for-the-badge&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/releases)
[![License](https://img.shields.io/github/license/alsyundawy/PowerDNS-Admin?style=for-the-badge)](LICENSE)
[![Maintenance](https://img.shields.io/maintenance/yes/9999?style=for-the-badge)](https://github.com/alsyundawy/PowerDNS-Admin/)

[![Python tests](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/tests.yml)
[![Super-Linter](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/super-linter.yml/badge.svg?branch=main)](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/super-linter.yml)
[![Codacy](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/codacy.yml/badge.svg?branch=main)](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/codacy.yml)
[![CodeQL](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/codeql-analysis.yml/badge.svg?branch=main)](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/codeql-analysis.yml)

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

A **modern, secure, and feature-rich** Web Management Interface for [PowerDNS Authoritative Server (`5.0` / `5.1`)](https://www.powerdns.com/), built on upstream `PowerDNS-Admin` `dev` (`DEV-2026.11.4` / `89bb5a1c`) with updated Python (`3.12`–`3.14`) and Yarn `4.19.0` dependencies, `jQuery 4.1.0` & `bcrypt 5.1.0` compatibility hardening, **AdminLTE `4.10.5` + Bootstrap `5.3.9` + Font Awesome `7.3.1` + DataTables `3.1.8`** dark/light UI, and custom **Alsyundawy** authentication themes — specifically targeting **minimum Ubuntu `24.04 LTS` and Debian `12`** (and Debian `13.7` containers), maintained by **[@alsyundawy](https://github.com/alsyundawy)**.

---

## 🌟 Key Features

| Category               | Features                                                                                                                                                                                                                       |
| :--------------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 🌐 **Zone Management** | Forward & Reverse DNS (IPv4/IPv6 PTR helper), Record Helper (`APL`, `CAA`, `HTTPS`, `PTR`, `SVCB`, `SOA`, `SRV`, `TLSA`, `TXT`, `LUA`), Zone Templating, BIND Import/Export, IDN/Punycode, DNSSEC Management & Rollover UI     |
| 🔐 **Authentication**  | Local (with shared DB/IP throttling & brute-force concurrency budget), SAML 2.0, LDAP (OpenLDAP/Active Directory), OAuth2 / OIDC (Google, GitHub, Microsoft Entra ID, OpenID Connect)                                        |
| 🛡️ **Security**        | Staged 160-bit TOTP Enrollment (`otp_pending_secret`) & Replay Protection, Role-Based Access Control (`Administrator`, `Operator`, `User`), API Key Isolation, Fail-Closed `SECRET_KEY` / `SALT` Checks, CodeQL/Codacy Clean   |
| 📊 **Monitoring**      | Classic & Parallel Client-Rendered Dashboard v2 (`DataTables 3.1.8`), Activity History, System Activity History, API Audit History, Zone Change Logs, Stateless `/healthcheck` Readiness                                       |
| ⚡ **Automation**      | RESTful API (`/api/v1/*`) with Swagger Spec, DynDNS 2 Protocol (`/nic/update`), Multi-Stage Debian Docker & Compose Stack (`MySQL 8.4` / `PostgreSQL` / `SQLite`)                                                               |
| 🐧 **Platform Target** | **Minimum Ubuntu `24.04 LTS` / Debian `12`** (containerized on Debian `13.7`), Python `3.12`–`3.14`, Node.js `24 LTS` (`yarn@4.19.0`), `Flask 3.1.3`, `SQLAlchemy 2.1.10`, `AdminLTE 4.10.5`, `Bootstrap 5.3.9`, `jQuery 4.1.0` |

---

## 🌿 Branch Topology

| Branch                  | Target Base & Purpose                                                                                                                                   |
| :---------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **`main`** _(Default)_  | Identical to `202612-alsyundawy`: latest upstream `dev` (`89bb5a1c`) + upgraded stack + Alsyundawy login/register themes, branding, CI workflows & docs |
| **`202612-alsyundawy`** | Active `2026.12-alsyundawy` feature/customization branch (`Python 3.12–3.14`, **min. Ubuntu 24.04 / Debian 12**, `AdminLTE 4.10.5`, `jQuery 4.1.0`)      |
| **`202612-dev`**        | Clean mirror of `upstream/dev` (`89bb5a1c`) + updated Python/npm manifests & `jQuery 4.1.0` / `bcrypt 5.1.0` compatibility fixes                         |
| **`master`**            | Preserved legacy maintenance line anchored to **`0.4.6-alsyundawy`** (Python `>= 3.10`, `SQLAlchemy 2.0.59`, `AdminLTE 4.10.4`)                         |
| **`release/*`**         | Immutable release branch snapshots matching GitHub releases (`release/0.4.2-alsyundawy` through `release/0.4.6-alsyundawy`)                            |

---

## 📦 Installation & Setup Instructions

> **Minimum Host Requirements (`main` / `2026.12-alsyundawy`):** **Ubuntu `24.04 LTS` (Noble)** or **Debian `12` (Bookworm)** and newer, **Python `3.12`–`3.14`** (`>=3.12,<3.15`), **Node.js `24 LTS`** with Corepack (`yarn@4.19.0`), and **PowerDNS Authoritative Server `5.0` / `5.1`**. See [`app-support.json`](app-support.json) and [`browser-support.json`](browser-support.json).

### Option 1 — Docker _(Recommended)_

Generate a `SECRET_KEY` (minimum `32` characters) and a valid bcrypt `SALT` (`bcrypt.gensalt()`). Startup refuses missing, short, or published insecure `SECRET_KEY` / `SALT` defaults:

```bash
docker pull alsyundawy/pda-legacy:latest
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export SALT="$(docker run --rm --entrypoint python alsyundawy/pda-legacy:latest -c 'import bcrypt; print(bcrypt.gensalt().decode())')"
docker run -d \
  --name powerdns-admin \
  -e SECRET_KEY \
  -e SALT \
  -e SQLALCHEMY_DATABASE_URI='sqlite:////data/powerdns-admin.db' \
  -v pda-data:/data \
  -p 9191:80 \
  alsyundawy/pda-legacy:latest
```

### Option 2 — Docker Compose

Clone the repository and spin up the production stack (Debian `13.7-slim` + MySQL `8.4`) after exporting `SECRET_KEY` and `SALT`:

```bash
git clone https://github.com/alsyundawy/PowerDNS-Admin.git
cd PowerDNS-Admin
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export SALT="$(python3 -c 'import bcrypt; print(bcrypt.gensalt().decode())')"
docker compose -f docker/docker-compose.yml up --build -d
```

### Option 3 — Manual Setup (**Ubuntu >= 24.04 / Debian >= 12**, Python `>= 3.12`, Node.js `24`)

```bash
# 1. Install OS packages (Debian >= 12 / Ubuntu >= 24.04)
sudo apt update && sudo apt install -y \
  python3-dev python3-venv git build-essential pkg-config curl \
  libffi-dev libldap2-dev libmariadb-dev libpq-dev libsasl2-dev \
  libssl-dev libxml2-dev libxmlsec1-dev libxslt1-dev

# 2. Install Node.js 24 LTS & enable Corepack for Yarn 4.19.0
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo bash -
sudo apt install -y nodejs
sudo corepack enable

# 3. Clone & build Python virtualenv + Yarn 4 assets
git clone https://github.com/alsyundawy/PowerDNS-Admin.git /opt/web/powerdns-admin
cd /opt/web/powerdns-admin
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
yarn install --immutable --inline-builds
ln -s ../../node_modules powerdnsadmin/static/node_modules

export FLASK_APP=powerdnsadmin/__init__.py
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export SALT="$(python3 -c 'import bcrypt; print(bcrypt.gensalt().decode())')"
flask db upgrade
flask assets build
```

---

## 🏃 Run & Usage Instructions

Once configured, start PowerDNS-Admin:

```bash
# Development mode
./run.py

# Production mode with Gunicorn
gunicorn powerdnsadmin:create_app() --bind 0.0.0.0:9191
```

Access the web interface at `http://localhost:9191`.

---

## ⚙️ Configuration & Environment Variables

PowerDNS-Admin supports configuration via environment variables, `_FILE` secrets, or config files (`configs/development.py` / `configs/production.py`). See [`AppSettings.defaults`](powerdnsadmin/lib/settings.py) and [Environment Variables](docs/wiki/configuration/Environment-variables.md):

| Variable                  | Description                                                            | Default / Requirement             |
| :------------------------ | :--------------------------------------------------------------------- | :-------------------------------- |
| `SECRET_KEY`              | Secret key (`>= 32` chars) for signing sessions and tokens             | _(Required, validated at startup)_ |
| `SALT`                    | Valid bcrypt salt (`bcrypt.gensalt()`) for API key hashing             | _(Required, validated at startup)_ |
| `SQLALCHEMY_DATABASE_URI` | Database connection URI (or split `DATABASE_*` + `DATABASE_EXTRA_PARAMS`) | _(Explicit database required)_    |
| `PDNS_STATS_URL`          | PowerDNS Authoritative API URL (`http://127.0.0.1:8081`)               | Configurable env / DB setting     |
| `PDNS_API_KEY`            | PowerDNS Authoritative API key                                         | Configurable env / DB setting     |
| `CAPTCHA_ENABLE`          | Enable CAPTCHA verification on user registration                       | `True`                            |
| `SESSION_COOKIE_HTTPONLY` | Enforce `HttpOnly` flag on session cookie                              | `True`                            |
| `SESSION_COOKIE_SECURE`   | Enforce `Secure` flag on session cookie                                | Configurable env / DB setting     |

---

## 📸 Interface Preview

![Dashboard Preview](docs/screenshots/dashboard.png)

---

## 📋 Changelog Summary

### 🚀 [2026.12-alsyundawy] — 2026-12-22

> Synced with upstream `PowerDNS-Admin/PowerDNS-Admin` `dev` (`DEV-2026.11.4` / `89bb5a1c`) as default branch `main` (`202612-alsyundawy`), targeting **minimum Ubuntu `24.04 LTS` and Debian `12`** (`Python 3.12–3.14`, `Node.js 24 LTS`, `Yarn 4.19.0`), updated Python/frontend dependencies, `jQuery 4.1.0` & `bcrypt 5.1.0` compatibility fixes, ported custom auth themes, and synced GitHub Actions CI/CD.

- **Platform & Stack Upgrade (`requirements.txt`, `package.json`)** — Upgraded `Authlib==1.9.12`, `PyYAML==6.0.5`, `SQLAlchemy==2.1.10`, `bcrypt==5.1.0`, `cryptography==51.0.1`, `packageManager: yarn@4.19.0`, `admin-lte@4.10.5`, `bootstrap@5.3.9`, `@fortawesome/fontawesome-free@7.3.1`, `datatables.net@3.1.8`, `datatables.net-bs5@3.1.8`, `datatables.net-plugins@3.1.5`, `jquery@4.1.0`, `jquery-validation@1.22.1`, `jtimeout@3.2.0`, and `knockout@3.5.3` targeting **Ubuntu `>= 24.04` / Debian `>= 12`**.
- **jQuery `4.1.0` & bcrypt `5.1.0` Compatibility Fixes** — Replaced removed `jQuery.parseJSON(...)` with `_parseErrorMessage(jqXHR)` using native `JSON.parse` / `jqXHR.responseJSON`, migrated `.bind()` / `.unbind()` calls to `.on()` / `.off()`, and bounded bcrypt UTF-8 inputs in `models/user.py` & `models/api_key.py` to `[:72]` bytes so passwords up to 256 characters do not raise `ValueError`.
- **Custom Auth Themes & GitHub Actions Sync** — Ported glassmorphism `login.html`, `register.html`, `1login-asli.html`, `1register.html`, and `2login.html`–`9login.html` with `includes/theme_bootstrap.html`, `oauth.*` / `saml.saml_login` routes, two-step `otp_required` verification, and branding assets; updated `tests.yml`, `build-and-publish.yml` (`alsyundawy/pda-legacy`), `mega-linter.yml`, `codeql-analysis.yml`, `codacy.yml`, `jekyll-gh-pages.yml`, `super-linter.yml`, `dependabot.yml`, and `dependabot-cve-label.yml` for `main`.

### 🚀 [0.4.6-alsyundawy] — 2026-12-08 _(Legacy `master` Branch)_

- Preserved on `master` for Python `>= 3.10` (`alpine:3.17` 3.10–3.14), `Flask 3.1.3`, `SQLAlchemy 2.0.59`, `AdminLTE 4.10.4` + `Bootstrap 5.3.9` + `Font Awesome 6.7.2`, Offcanvas Customizer, and Phases 1–5 security/stability hardening.

---

## 📖 Documentation & Resources

| Resource               | Link                                           |
| :--------------------- | :--------------------------------------------- |
| 📄 API Reference       | [docs/API.md](docs/API.md)                     |
| 🔑 OAuth Setup Guide   | [docs/oauth.md](docs/oauth.md)                 |
| 📤 Zone Export Guide   | [docs/zone-export.md](docs/zone-export.md)     |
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
