# Virellia 2.6 — Garmin Health Intelligence

## Scope
This version adds a normalization/analysis module for Garmin-style health and activity metrics. It calculates personal descriptive trends from normalized records, not clinical reference ranges.

## Metrics supported by the analysis contract
- Resting heart rate (`resting_hr`, bpm)
- HRV (`hrv_ms`, ms)
- Sleep duration (`sleep_minutes`, min)
- Steps (`steps`)
- Active minutes (`active_minutes`, min)
- Training load (`training_load`, provider-specific units)
- Body weight (`body_weight_kg`, kg)
- Garmin sleep score (`sleep_score`, provider score)
- Garmin stress score (`stress_score`, provider score)

## Output
For a selected 7–90 day window: daily sample count, mean, median, standard deviation, latest value, delta from personal median and baseline readiness (14 daily samples minimum).

## Data contract
A normalized record has:
```json
{"date":"2026-12-01","metric":"hrv_ms","value":42.0,"source":"garmin","source_record_id":"optional"}
```
The adapter should preserve provider identifiers, timestamp/timezone, units, quality flags and consent/source metadata before aggregation.

## Not yet implemented
- No live Garmin API connection or data pull.
- No OAuth flow or Garmin partner/API approval.
- No ingestion endpoint/database schema for device metrics in this release.
- No causal inference or medical interpretation.
- Mobile screen is not yet wired to these Garmin summaries.

## Next implementation step
Build provider adapter/import endpoint, persist normalized measurements account-scoped with idempotent source IDs, add data provenance and consent, then expose authenticated API and mobile visualizations. Confirm Garmin access route and terms before connecting a real account.
