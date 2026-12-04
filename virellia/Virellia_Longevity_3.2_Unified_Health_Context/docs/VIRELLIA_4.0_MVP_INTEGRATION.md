# Virellia 4.0 MVP Integration

## Delivered in this increment
- Progress screen now includes a user-triggered comparison with personal baseline.
- Mobile client calls authenticated `GET /api/longevity/adaptive-baseline?recent_days=14&baseline_days=28`.
- Shows recent mean, preceding baseline mean, change, sample counts and conservative trend language.
- UI handles API errors with an alert and displays data insufficiency rather than manufacturing a score.

## Device and build test gates
This package has not been installed on physical iOS/Android devices or deployed to a public VPS in this run.
Before calling it a tested MVP:
1. Set `EXPO_PUBLIC_API_URL` to the reachable HTTPS API URL; refactor current fixed `API_URL` to read it.
2. Build an Expo development client and test login/session on physical devices.
3. Exercise all screens with empty and partial account data.
4. Test baseline API with account-scoped check-in and measurement records, including unit consistency.
5. Check backend database schema for `HealthMeasurement.metric`, `.value`, `.unit`, `.observed_at` and user_id; verify integration test against current SQLAlchemy models.
6. Run the entire backend test suite, API contract tests, mobile lint/typecheck and native build.
7. Deploy behind HTTPS and validate backup/restore and account deletion.

## Important implementation caveat
Baseline aggregation currently groups measurements by metric string and uses arithmetic means. It does not normalize mixed units or interpret metric-specific optimal ranges. Ensure upstream data normalization or add metric/unit canonicalization before using this for user-facing health guidance. This feature is descriptive, not medical.
