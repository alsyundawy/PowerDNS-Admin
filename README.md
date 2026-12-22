# ⚡ PowerDNS-Admin — Modified by Alsyundawy (`2026.12-alsyundawy`)

[![Version](https://img.shields.io/badge/version-2026.12--alsyundawy-brightgreen?style=for-the-badge)](https://github.com/alsyundawy/PowerDNS-Admin/releases)
[![Latest Release](https://img.shields.io/github/v/release/alsyundawy/PowerDNS-Admin?style=for-the-badge&logo=github)](https://github.com/alsyundawy/PowerDNS-Admin/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12--3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

[![Python tests](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/tests.yml)
[![CodeQL](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/codeql-analysis.yml/badge.svg?branch=main)](https://github.com/alsyundawy/PowerDNS-Admin/actions/workflows/codeql-analysis.yml)

> **Languages / Documentation:** English Documentation (`README.md`, [Wiki](docs/wiki/), [CHANGELOG.md](CHANGELOG.md)) | [Catatan Teknis & Changelog Bahasa Indonesia (`docnote/changelog.md`)](docnote/changelog.md)

A **modern, security-hardened** Web Management Interface for [PowerDNS](https://www.powerdns.com/), tracking upstream `PowerDNS-Admin` `dev` (`DEV-2026.11.4` / commit `89bb5a1c`) with updated Python & Yarn 4 dependencies, `jQuery 4.1.0` & `bcrypt 5.1.0` compatibility guards, and custom **Alsyundawy** authentication themes — maintained by **[@alsyundawy](https://github.com/alsyundawy)**.

---

## Branch Topology

| Branch | Purpose |
| :--- | :--- |
| `main` / `202612-alsyundawy` | Modern upstream base + dependency updates (`SQLAlchemy 2.1.10`, `Authlib 1.9.12`, `bcrypt 5.1.0`, `AdminLTE 4.10.5`, `jQuery 4.1.0`, `DataTables 3.1.8`) + custom themes & docs |
| `202612-dev` | Upstream `dev` (`89bb5a1c`) + updated dependencies and `jQuery 4.1.0` / `bcrypt 5.1.0` compatibility fixes |
| `master` | Legacy-compatible **`0.4.6-alsyundawy`** maintenance branch (Python `>= 3.10`, `SQLAlchemy 2.0.59`, `AdminLTE 4.10.4`) |
| `release/*` | Snapshots matching published `*-alsyundawy` GitHub releases (`0.4.2-alsyundawy` through `0.4.6-alsyundawy`) |

---

## Features

- Forward and reverse zone management (`APL`, `CAA`, `HTTPS`, `PTR`, `SVCB`, `SOA`, `SRV`, `TLSA`, `TXT`, `LUA` helpers + BIND import/export)
- Classic Dashboard & parallel client-rendered Dashboard v2 (`DataTables 3.1.8` + Bootstrap 5)
- Zone templating and bulk editing
- User management with role-based access control (`Administrator`, `Operator`, `User`)
- Zone-specific access control & API key account scoping
- Activity, system, and API audit history logging
- Authentication:
  - Local users & database/IP throttling
  - SAML 2.0
  - LDAP (OpenLDAP / Active Directory)
  - OAuth / OIDC (Google / GitHub / Microsoft Entra ID / OpenID Connect)
- Staged Two-Factor Authentication (160-bit TOTP enrollment & replay protection)
- Custom standalone glassmorphism login/register themes + AdminLTE `4.10.5` & Bootstrap `5.3.9` Light/Dark mode
- DynDNS 2 protocol support & REST API (`/api/v1/*`)
- Full IDN/Punycode support

---

## Compatibility

PowerDNS-Admin is built and tested against the current stable release of the PowerDNS Authoritative Server (`5.0` / `5.1`), Python `>= 3.12,<3.15` (`3.12`–`3.14`), Node.js `24`, Yarn `4.19.0`, PostgreSQL (`psycopg 3.3.9`), and MySQL/MariaDB. See [`app-support.json`](app-support.json) and [`browser-support.json`](browser-support.json) for full runtime and browser support matrices.

---

## Running PowerDNS-Admin

For detailed manual installation instructions (including Python virtualenvs and Yarn 4 asset building), refer to our [installation documentation](docs/wiki/).

### Option 1: Docker

Generate a `SECRET_KEY` (minimum 32 characters) and a valid bcrypt `SALT` (`bcrypt.gensalt()`):

```bash
docker pull powerdnsadmin/pda-legacy:latest
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
export SALT="$(docker run --rm --entrypoint python powerdnsadmin/pda-legacy:latest -c 'import bcrypt; print(bcrypt.gensalt().decode())')"
docker run -d \
    -e SECRET_KEY \
    -e SALT \
    -e SQLALCHEMY_DATABASE_URI='sqlite:////data/powerdns-admin.db' \
    -v pda-data:/data \
    -p 9191:80 \
    powerdnsadmin/pda-legacy:latest
```

### Option 2: Docker Compose

See [`docker/docker-compose.yml`](docker/docker-compose.yml) and [`AppSettings.defaults`](powerdnsadmin/lib/settings.py) for environment variable configuration (`SQLALCHEMY_DATABASE_URI` or split `DATABASE_*` variables and `_FILE` secrets). Export `SECRET_KEY` and `SALT` before running:

```bash
docker compose -f docker/docker-compose.yml up --build
```

Access PowerDNS-Admin in your browser at `http://localhost:9191`.

---

## Screenshots

![dashboard](docs/screenshots/dashboard.png)

## Support, Security & Contributing

- [Support Guide](.github/SUPPORT.md)
- [Security Policy](SECURITY.md)
- [Contribution Guide](docs/CONTRIBUTING.md)
- [Code of Conduct](docs/CODE_OF_CONDUCT.md)
- [Changelog (EN)](CHANGELOG.md) | [Catatan Teknis (ID)](docnote/changelog.md)

## License

PowerDNS-Admin is released under the MIT License. See [`LICENSE`](LICENSE).
