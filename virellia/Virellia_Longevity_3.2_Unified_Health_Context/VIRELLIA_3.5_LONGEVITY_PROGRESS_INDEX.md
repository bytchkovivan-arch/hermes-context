# Virellia 3.5 — Longevity Progress Index

## Added
- New module `app/longevity_progress_score.py` calculates a transparent personal progress index from available observations.
- Authenticated API `GET /api/longevity/progress-score?days=28` aggregates check-ins, normalized health measurements and action-plan completion.
- Domains: wellbeing, movement, sleep, nutrition, habit adherence. A domain remains null when it has no supporting data; the total averages only available domains and reports coverage.
- Mobile app adds a Progress tab with score, domain cards, coverage, methodology and caveats.
- Simple illustrative scales for self-reported 0–10 scores, steps, sleep duration, active minutes, strength sessions and protein; calorie values are excluded pending a user-specific target.
- Missing data is not scored as a negative. This is a progress indicator, not clinical scoring or lifespan prediction.

## Validation
- Python compileall passed.
- Scoring-module smoke test passed with synthetic sample data.
- ZIP integrity checked.
- No live API/auth DB integration test, Expo build, native iOS/Android build or real user-data validation performed.

## Interpretation and safety
The current 0–100 scaling is a transparent MVP placeholder and not medical targets. Future versions should calibrate to personal baseline, user goals, measurement provenance, data quality and validated references before presenting as a health score.
