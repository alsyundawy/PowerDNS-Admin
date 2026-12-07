# General installation

## PowerDNS-Admin Architecture

![PowerDNS-Admin Component Layout](Architecture.png)

A PowerDNS-Admin installation includes four main components:

- PowerDNS-Admin Database
- PowerDNS-Admin Application Server
- PowerDNS-Admin Frontend Web Server
- Authoritative PowerDNS Server

All components can be installed on one server or, for larger deployments or security isolation, split across multiple servers.

## Requirements for PowerDNS-Admin

- A Linux-based operating system. Supported targets in this maintained release (`0.4.6-alsyundawy`):
  - **Debian**: Debian 11 (Bullseye) / Debian 12 (Bookworm)
  - **Ubuntu**: Ubuntu 22.04 LTS (Jammy Jellyfish) / Ubuntu 24.04 LTS (Noble Numbat)
  - **Docker**: Alpine 3.17 (`alpine:3.17`) base image (`alsyundawy/pda-legacy`)
- Runtime constraints:
  - **Python**: **`>= 3.10`** (`3.10` in Docker `alpine:3.17` and Ubuntu 22.04; verified compatible through Python `3.14` with Flask `3.1.3`, Flask-SQLAlchemy `3.1.1`, Flask-Migrate `4.1.0`, Flask-Session `0.8.0`, and SQLAlchemy `2.0.59`)
  - **Node.js**: **22 LTS** (with `yarn` for AdminLTE `4.10.4` / Bootstrap `5.3.9` / Font Awesome `6.7.2` asset bundling)
- A dedicated database for PowerDNS-Admin (separate from the PowerDNS authoritative backend database):
  - MySQL / MariaDB
  - PostgreSQL
  - SQLite
- A PowerDNS Authoritative Server managed via the PowerDNS HTTP API.
