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

- A Linux-based operating system. Supported targets in this maintained release (`0.4.5-alsyundawy`):
  - **Debian**: Debian 11 (Bullseye)
  - **Ubuntu**: Ubuntu 22.04 LTS (Jammy Jellyfish)
  - **Docker**: Alpine 3.17 (`alpine:3.17`) base image (`alsyundawy/pda-legacy`)
- Runtime constraints:
  - **Python**: max **3.10** (Python `3.10` recommended; `3.11+` is intentionally excluded in this fork's runtime pins)
  - **Node.js**: **22 LTS** (with `yarn` for asset bundling)
- A dedicated database for PowerDNS-Admin (separate from the PowerDNS authoritative backend database):
  - MySQL / MariaDB
  - PostgreSQL
  - SQLite
- A PowerDNS Authoritative Server managed via the PowerDNS HTTP API.
