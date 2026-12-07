# Installation on Docker

The maintained release Docker image (`0.4.6-alsyundawy`, Alpine 3.17 / Python 3.10, Node 22 LTS asset build with `/static/custom` included) is published as `alsyundawy/pda-legacy:latest` (upstream legacy reference: `powerdnsadmin/pda-legacy`).

The container exposes a lightweight unauthenticated liveness endpoint at `GET /healthcheck` returning `200 OK` (`ok`) for orchestrator and reverse-proxy health checks.

See the [Supported Environment Variables guide](../configuration/Environment-variables.md) for container configuration options.

You can run the container and expose the web server on port `9191` using:

```bash
docker run -d \
    -e SECRET_KEY='replace-with-a-long-random-secret-key' \
    -e SESSION_COOKIE_SECURE='False' \
    -v pda-data:/data \
    -p 9191:80 \
    alsyundawy/pda-legacy:latest
```

> **Security Note:** `SESSION_COOKIE_HTTPONLY` is always `True` and `SESSION_COOKIE_SECURE` defaults to `True`. Set `-e SESSION_COOKIE_SECURE='False'` only for local plain-HTTP testing behind trusted networks; keep HTTPS enabled in production.
