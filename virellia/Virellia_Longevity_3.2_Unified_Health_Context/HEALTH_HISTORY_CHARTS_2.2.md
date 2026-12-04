# Virellia 2.2 — Health History & Trends

## Time scales
- 90 days: weekly buckets (Monday-start weeks; up to 13 points).
- 365 days: monthly buckets (up to 12 points).
- 10 years: quarterly buckets (up to 40 points).

## Metrics
Average daily check-in scores for energy, mood, stress, subjective sleep and recovery; also check-in count and per-metric observation counts. Missing data remains null and is never treated as zero.

## API
`GET /api/longevity/health-history?period=90d|365d|10y` requires account bearer auth. Aggregation is account-scoped and uses daily check-in data.

## Mobile
New History tab with period selectors and compact period cards. These are aggregate summaries; line/bar chart rendering and broader Garmin/metric timeline joins are follow-up enhancements.

## Limitations
This MVP displays check-in-derived trend values, not clinical interpretations. Historical periods with no data are omitted.
