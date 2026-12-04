# Virellia backend & personal data on your Ubuntu 24.04 VPS

## Decision
The VPS is the always-on host for API and database. Windows PC is for development/builds and can be shut down. Mobile apps run on user phones. Use Docker Compose so the stack can be migrated to another provider/region later.

## Important status
This is deployment scaffolding, not a completed remote deployment. No VPS login, domain, firewall access, TLS certificate or server health verification has been performed. Before production, audit app auth, database migrations, privacy/retention, rate limits, logs, backup restore, and test builds. This MVP currently uses SQLAlchemy models; confirm schema migrations and data import before first live user.

## First deployment outline
1. SSH to Ubuntu VPS; update packages and install Docker Engine + Compose plugin.
2. Create a DNS record `api.YOUR_DOMAIN` pointing to VPS IPv4 (and IPv6 only if correctly firewalled).
3. Create a Docker network for reverse proxy: `docker network create virellia_proxy`.
4. Copy project to VPS (Git private repository or secure archive transfer). Do not upload `.env` or user data to public Git.
5. Copy `.env.vps.example` to `.env`; set a long random database password and optional AI provider credentials.
6. Configure host firewall: allow SSH from trusted IP where possible, allow 80/443; do not expose PostgreSQL 5432 or API 8000 publicly.
7. Deploy API + PostgreSQL with `docker compose -f docker-compose.vps.yml up -d --build`.
8. Put a TLS reverse proxy (Nginx/Caddy/Traefik) on the `virellia_proxy` Docker network; configure domain and obtain TLS certificate with Let's Encrypt/Certbot. The example Nginx file is a template and needs a real domain and proxy container name.
9. Verify HTTPS, `/docs` access policy, login/token handling, data writes, restart behavior and logs. Consider restricting or disabling public Swagger docs in production.
10. Schedule `deploy/backup-postgres.sh` via cron, and copy encrypted backups off VPS. Test restore regularly.

## Port and data rules
- Database is on private Docker network and not published to host ports.
- API is not published directly to the Internet; reverse proxy provides TLS.
- PostgreSQL volume persists across container restarts. It is not a backup.
- Keep provider API keys server-side, never in the mobile bundle.
- Use an external encrypted backup, retention policy, and tested restore.
- Add monitoring, resource alerts, log rotation, OS security updates and an incident recovery plan.

## Windows development
Use the original local `docker-compose.yml` for development if desired. Deploy to VPS only after testing. `docker-compose.vps.yml` is a separate production-oriented starting point.
