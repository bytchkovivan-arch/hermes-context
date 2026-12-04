# Virellia 2.5 — Personal Health Intelligence

## Implemented
- `GET /api/longevity/personal-baselines?days=28`: per-account rolling descriptive baseline from daily check-ins; mean, median, standard deviation, latest value, difference from median, sample count and minimum-data readiness.
- `GET /api/longevity/health-intelligence?days=28`: compares recent window with preceding equal-length window for energy, mood, stress, subjective sleep and recovery.
- Window is clamped to 7–90 days; missing data is omitted, never treated as zero.
- Account identity comes from bearer authentication; no user_id query override.
- Baseline requires at least 14 observations; output labels it descriptive, not a medical reference range.
- Change comparisons show counts and are cautious; no causal claims or diagnosis.

## Data limitations
Only subjective daily check-in metrics are currently calculated. Garmin/device metrics and nutrition are not yet included in baseline calculations. This requires actual imported records, metric-specific units and quality validation before extending the intelligence layer.

## API examples
- `GET /api/longevity/personal-baselines?days=28`
- `GET /api/longevity/health-intelligence?days=28`

## Production notes
The MVP still needs database migrations, test coverage, TLS, secure secret management, monitoring, rate limits, backup/restore validation and mobile build/device testing before public launch.

## Mobile UI
Added a Health Intelligence tab with a manual refresh action, baseline summary cards and recent-vs-prior comparison cards. UI calls both authenticated endpoints and handles API errors.
