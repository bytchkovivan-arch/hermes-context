# Virellia 1.5 — Offline & Multi-device Sync Foundation

## Implemented in this snapshot
- Mobile JSON GET responses are cached in AsyncStorage for read fallback during network outages.
- Failed non-GET API requests are preserved in a durable local outbox and replayed after authenticated session validation.
- Outbox records have client-generated IDs and timestamps; replay sends `Idempotency-Key` header.
- Existing account-scoped server retrieval means signed-in devices can retrieve shared server-side records.
- Added this release's sync behavior and limitations to the README.

## Important limits / not production-ready
- The backend currently does **not** enforce idempotency keys; replaying a write after an uncertain network response can create duplicates. Backend deduplication must be added before real-world offline use.
- No conflict resolution, tombstones, update/delete queue, cursor-based incremental sync, encrypted local database, or automatic data migration is implemented.
- The app still has legacy `user_id` query parameters in some calls; security ownership audit is required.
- Local cached health data is not encrypted at application level. Treat this as a development prototype and avoid real sensitive data.
- The Expo/TypeScript build and iOS/Android end-to-end testing were not run in this environment.

## Suggested acceptance tests
1. Sign in, load journal and nutrition, disconnect network, verify cached screens remain accessible.
2. Add a journal or food record offline; confirm it remains in outbox after app restart.
3. Reconnect; confirm pending requests replay and queue clears only on successful responses.
4. Sign in on a second device; verify account data appears, and verify another account cannot access it.
5. Simulate timeout after server commit; once backend idempotency is implemented, verify exactly-once effect.
