# Virellia 1.6 — Sync Reliability Foundation

## Changes
- Added persistent server idempotency ledger keyed by account + `Idempotency-Key`.
- Journal and food POST endpoints accept idempotency key and return the stored response on replay.
- Reusing a key for a different endpoint/method returns HTTP 409.
- Create endpoints explicitly assign records to the authenticated account (correcting default demo-user ownership).
- Added basic auth-gated sync endpoint tests.

## Limitations
- Ledger currently saves successful response after the resource insert in a separate commit. For production, wrap record insert + idempotency row in one transaction and handle concurrent duplicate requests with transaction-level uniqueness/retry.
- Only journal and food POST writes are idempotent. Other resources and PUT/PATCH/DELETE need the same strategy.
- No conflict-resolution policy or version vectors/updated_at revision checks yet.
- Tests verify auth gating only; full integration tests with registered accounts, replay behavior and device-level network interruption are still needed.
- Device test matrix documented; no physical iPhone/Android tests run in this environment.
