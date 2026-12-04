# Virellia 1.4 — Diary Sync & Secure Token Storage

## Included
- Authenticated journal GET/POST remain account-scoped via validated Bearer token.
- Mobile journal load sends auth headers; protected API requests use bearer token.
- Access token storage migrated from AsyncStorage to Expo SecureStore (iOS Keychain / Android Keystore-backed storage).
- Account ID and language remain non-secret local preferences in AsyncStorage.
- Added `/api/sync/status` to report authenticated account and server sync resource availability.
- Nutrition diary and existing profile/goals/check-in/metrics API flows remain account-scoped in the mobile request helper.
- Release notes and regression tests updated.

## Local data migration
The current 1.3 client did not implement a durable offline journal queue; therefore this release cannot safely claim automatic bulk migration of arbitrary offline journal entries. Existing server journal entries are preserved. Future offline-first work should add a versioned local outbox and idempotency keys, then upload pending entries after sign-in.

## Validation
- Python syntax compilation and pytest contract tests are run during packaging.
- Expo / TypeScript build and real-device Keychain/Keystore behavior are not validated here.
- Sync status confirms authenticated server reachability only, not full bidirectional sync.
- Before production: add secure token rotation/revocation, Alembic migrations, rate limiting, robust offline queue/retries/conflict handling, end-to-end account isolation tests, and privacy/security review.
