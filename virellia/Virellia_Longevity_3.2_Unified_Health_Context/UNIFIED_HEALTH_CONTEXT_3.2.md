# Virellia 3.2 — Unified Health Context

## Purpose
Extend the Personal AI Longevity Coach context beyond subjective check-ins and device-style measurements to include the user's logged nutrition, nutrition targets, active goals, and dated life events.

## Coach context (last 28 days)
- Daily subjective check-ins: energy, mood, stress, subjective sleep, recovery.
- Health measurements: metric/value/unit/date/source (maximum 500 rows in existing query).
- Nutrition diary: meal, food, estimated portion, kcal, protein, fat, carbs, source, notes.
- Life timeline: date, title, category, details, impact rating (up to 100 events).
- Active goals and target dates.
- Nutrition profile targets/preferences if present.
- Coverage object indicates how many records were available; no logs are treated as proof that an event did not occur.

## Privacy and safety
Coach request sends this expanded context together with the user's question to the AI provider configured by the operator. Obtain informed consent, verify provider region/retention, minimize data, and provide deletion/export controls before public launch. No diagnosis, prescription, lifespan estimate, or causal claims.

## Status / limitations
Backend context assembly implemented. Existing `/api/coach/ask` now includes expanded fields. This is not a live Garmin integration; measurements are only those already stored. Does not yet include uploaded medical documents, photo originals, full habit completion logs, or automatic context summarization. Requires full API tests, migrations, privacy/security review, provider integration test, and Expo native build/end-to-end validation before production.
