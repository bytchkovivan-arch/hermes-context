# Virellia 2.8 — Unified Health Data

## Implemented foundation
- SQLAlchemy normalized `HealthMeasurement` entity with account-scoped user_id, metric, value, unit, timestamp, source, source record ID, quality and metadata.
- Authenticated `POST /api/health-measurements` creates a record; source+source_record_id are idempotent within an account.
- Authenticated `GET /api/health-measurements` supports metric/source filters and bounded pagination.
- Authenticated `GET /api/health-measurements/relationships?days=90` sends stored observations to the 2.7 exploratory relationship analyzer.
- Measurements are account-scoped using bearer session, not a user_id supplied by caller.

## Sources
Expected future sources include Garmin/device adapter, manual measurements, daily check-ins and nutrition. Current endpoints accept normalized observations; provider-specific ingestion and transformations must map units and timestamps correctly.

## Data contract
`metric`, `value`, `unit`, `observed_at` (ISO timestamp), `source`, optional `source_record_id`, `quality`, `metadata_json`.

## Important limitations
- No database migration framework has been added; existing startup schema creation may not alter a pre-existing deployed database automatically. Use a reviewed migration before deployment.
- No live Garmin authorization or import.
- No automatic conversion from existing journal/nutrition tables into measurement records.
- No mobile UI for the unified measurements yet.
- Relationship analysis is exploratory and not causal or diagnostic.
- Add retention/export/deletion workflows, provenance, consent, validation and tests before production.
