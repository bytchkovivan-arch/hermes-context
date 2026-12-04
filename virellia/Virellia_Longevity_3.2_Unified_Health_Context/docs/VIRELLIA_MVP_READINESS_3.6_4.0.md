# Virellia 3.6–4.0: MVP implementation and launch readiness

## Included in this development package
- 3.6 Personal Baseline & Adaptive Trend API (`GET /api/longevity/adaptive-baseline`).
- Compares recent observations to the immediately preceding personal window.
- Uses conservative directional interpretation only for selected subjective and activity metrics.
- Unknown-direction metrics (weight, calories, HRV, resting heart rate unless separately calibrated) are reported as descriptive change, not labeled good/bad.
- Minimum sample threshold and explicit data coverage; missing data is not treated as failure.
- Tests for improvement, descriptive-only metrics, and insufficient data.
- MVP readiness checklist and deployment runbook below.

## Remaining MVP work / honest status
This codebase is a feature-rich prototype, not yet a production-ready public app. The checklist is a gate, not a claim that every gate has passed.

### P0 — Required before a private real-device MVP
- [ ] Configure API base URL per environment; replace localhost for phone testing.
- [ ] Deploy backend to VPS behind HTTPS; configure domain, TLS renewal and firewall.
- [ ] Verify database migrations and startup/upgrade/rollback behavior (currently MVP convenience uses `create_all`).
- [ ] Run backend test suite and add endpoint integration tests using isolated test database.
- [ ] Build Expo development app for iOS and Android and test on physical devices.
- [ ] Test signup/login, token expiry, account isolation, password reset and identity recovery.
- [ ] Test offline queue, retry, duplicate submission, conflict resolution and multi-device sync.
- [ ] Test all screens with empty, partial, malformed and large datasets; add loading/error/empty states.
- [ ] Verify exports, account deletion and recovery from backup.
- [ ] Validate personal-baseline calculations with synthetic and real opt-in sample records.
- [ ] Add monitoring, structured logs, alerting, rate limits and secrets management.

### P1 — Required before public launch
- [ ] Independent security/privacy review; data inventory and retention policy.
- [ ] Encrypt transport and sensitive backups; assess database encryption and key handling.
- [ ] Complete privacy policy, terms, consent, data export/deletion and support process.
- [ ] Confirm legal/regulatory posture for each launch market; avoid medical-device claims.
- [ ] App Store / Google Play listing, screenshots, icons, age rating and review compliance.
- [ ] Accessibility, localization QA, crash reporting and analytics privacy review.
- [ ] Performance/load testing, dependency scanning and restore drill.
- [ ] Human review of health-related AI prompt, output boundaries, citations/data provenance and safe escalation.
- [ ] Provider-specific device integration validation and user permission flows.

## VPS deployment outline (Ubuntu 24.04)
1. Use a domain and DNS A/AAAA record pointing to VPS; do not expose app/database ports publicly.
2. Install Docker Engine + Compose plugin and configure non-root deploy user.
3. Put `.env` secrets outside source control; use long random auth/AI/database secrets.
4. Configure Compose services: API, PostgreSQL, reverse proxy with automatic TLS, optional worker.
5. Bind PostgreSQL to internal network only; allow inbound 80/443 and controlled SSH only.
6. Run DB migrations, health check, smoke test, create initial backup.
7. Configure daily encrypted backups with off-server copy and test restore.
8. Add logs/metrics, disk alerts, uptime checks and documented rollback.
9. Set mobile API URL to HTTPS endpoint and test fresh install + account sync.
10. Keep AI provider key server-side; never embed in mobile bundle.

## Scope of first MVP
- Account and profile; daily check-in; journal; nutrition entry; health measurements and imports.
- Dashboard, personal trend and explainable progress indicators.
- AI summaries/coaching via backend gateway with provider-independent configuration.
- One validated health-data pathway first; additional watch vendors are adapter-based roadmap.
- Free initial product; no billing or ad targeting. Future paid capabilities remain feature-flagged only.

## Known technical limitations to resolve
- `Base.metadata.create_all` is still present in main API; replace with Alembic migrations for deployment.
- `API_URL` in Expo app currently defaults to `http://localhost:8000`; must be environment-configured and HTTPS in production.
- Current auth/session and protected-route patterns require full security review and integration tests.
- Provider integrations and photo-food recognition are not certified/live merely because adapter or gateway scaffolding exists.
- No claim of successful VPS deployment, native release build, app store approval or production user-data validation.
