# Virellia 1.7 — Journal & Nutrition CRUD / Conflict Handling

## API capabilities added
- Journal update: `PUT /journal/{entry_id}`.
- Journal delete: `DELETE /journal/{entry_id}?expected_version=N`.
- Food diary update: `PUT /food/{entry_id}`.
- Food diary delete: `DELETE /food/{entry_id}?expected_version=N`.
- Ownership is enforced by filtering each record on authenticated account ID.
- Records have `version` and `updated_at` fields. Updates/deletes require matching `expected_version`; stale writes return HTTP 409 with `version_conflict` and current version.
- Existing create endpoints and idempotency support retained.

## Conflict model
Optimistic concurrency: client reads version N, submits a mutation with expected_version N. If another device has already changed the record to N+1, the API rejects the stale write with 409. Client can reload, compare and ask user to keep server copy or reapply their changes.

## Known migration / production risks
- `Base.metadata.create_all()` does not alter existing SQLite tables to add version/updated_at columns. Existing DBs require a proper migration (Alembic) before running this version against retained data.
- Delete currently hard-deletes; production multi-device offline sync should use tombstones and retention to prevent deleted records from resurrecting.
- Journal/Food create and update transaction patterns should be further tested under concurrent requests.
- Mobile UI has not yet been wired to these PUT/DELETE endpoints in this release.
- Test file checks route authentication contracts; full account-fixture integration and real network/device tests remain necessary.
