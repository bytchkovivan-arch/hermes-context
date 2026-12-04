# Virellia 2.7 — Smart Health Journal

## Purpose
Bring daily subjective check-ins, activity, sleep, nutrition and journal context into one exploratory relationship analysis. It looks for co-movement and selected next-day associations, not causes.

## Analysis module
`app/health_relationships.py` accepts normalized daily records:
```json
{"date":"2026-12-01","metric":"sleep_minutes","value":435,"source":"garmin"}
```
The module supports:
- Same-day associations: sleep duration ↔ energy, stress ↔ subjective sleep, protein ↔ recovery, calories ↔ energy, steps ↔ mood.
- Selected lagged associations: previous-day sleep ↔ next-day energy, previous-day training load ↔ next-day recovery/resting HR, previous-day alcohol journal ↔ next-day subjective sleep.
- Pearson r is reported only when at least 5 paired daily observations exist and the values vary.
- Daily multiple observations are averaged per metric/date before pairing.
- Window is clamped to 14–365 days.

## Safety / interpretation
- Correlation is not causation. The result can be affected by confounders such as illness, travel, medication, work stress, measurement gaps, and changes in routine.
- A correlation value is not a health risk score.
- This module does not diagnose, recommend medication changes, or predict lifespan.
- The UI/API should show paired-day count, source, units, missingness and the disclaimer with every result.

## Not yet integrated
This release adds the analysis module and data contract only. It does not yet include a new persisted normalized health-measurement table, data ingestion endpoints, AI narrative, or mobile UI wiring. The existing journal and check-in data remain in their current storage model. The next step is account-scoped data ingestion, source provenance and visualization.
