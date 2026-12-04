# Virellia 2.9 — Health Insights Dashboard

## Added
- Authenticated `GET /api/insights/dashboard?days=30` (7–180 days).
- Returns chart-ready daily time series, sample counts, average/latest/min/max, coverage days, and disclaimer.
- Account-scoped HealthMeasurement rows grouped by metric + unit and averaged per calendar day.
- Daily subjective check-ins exposed as separate journal series (energy, mood, stress, subjective sleep, recovery).
- Mobile `insights` tab with refresh action, small bar visualizations for 0–10 journal scores, measurement summary cards and data coverage.

## API response shape
`window_days`, `from`, `to`, `measurement_days`, `journal_days`, `measurement_series[]`, `journal_series[]`, `disclaimer`.
Each series includes `metric`, `unit`, `points[{date,value,samples?}]`, `samples`, `average`, `latest`, `min`, `max`.

## Honest limitations
- Charts are simple in-app bars, not a sophisticated interactive chart library.
- Measurement trends only show measurements already stored in the unified table; no live Garmin or other wearable pull is added.
- No automatic causal analysis, medical interpretation, or AI-generated weekly report in this version.
- API and mobile source syntax are checked, but Expo native build and end-to-end authenticated integration are not verified here.
- Existing database schema migration still needs a reviewed migration plan for deployments.
- `API_URL` remains a development placeholder and must be configured for a reachable HTTPS backend before phone use.
