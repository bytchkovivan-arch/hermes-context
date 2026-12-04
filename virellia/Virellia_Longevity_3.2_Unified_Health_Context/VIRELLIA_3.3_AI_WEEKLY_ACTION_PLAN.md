# Virellia 3.3 — AI Weekly Action Plan

## What was added
- `POST /api/coach/weekly-plan` — authenticated endpoint creates a 3–7 day plan (mobile currently requests 7 days) using the existing 28-day personal health context: check-ins, normalized measurements, nutrition diary, active goals, nutrition targets and life events.
- AI output is constrained to 3–6 small habit actions and validated before persistence.
- Actions are stored in the existing `longevity_action_plans` table with `source=ai_coach`, date, title, description, category, priority and `planned` status.
- `PATCH /api/longevity/action-plan/{item_id}/status` — authenticated, owner-scoped status update (`planned`, `completed`, `skipped`).
- Mobile Coach tab adds a button to generate the 7-day plan, renders saved action cards and lets the user mark an action completed.
- Prompt safeguards: no diagnosis, prescription, lifespan estimates, causal claims or medication changes; avoid aggressive dieting/training escalation; sparse-data caveat.

## API
Request:
```json
{"locale":"ru","days":7}
```
Response includes plan title/summary, action items with database IDs and dates, caveats, data coverage, provider/model and disclaimer.
Status update:
```json
{"status":"completed"}
```

## Validation performed
- `python -m compileall -q app` passed.
- ZIP integrity checked after packaging.
- Existing pytest suite: 1 test passed; next test fails because legacy test expects `../mobile/App.tsx`, while current app source is at project root `App.tsx`. This is a stale test path, not a feature assertion. Full suite was not green.
- No Expo native build, mobile end-to-end test or live AI provider test was run.

## Important limitations
- Requires configured server-side AI gateway (`VIRELLIA_AI_BASE_URL`, `VIRELLIA_AI_API_KEY`, `VIRELLIA_AI_MODEL`).
- AI request transmits the user's 28-day health context to the configured provider; privacy/region/retention consent and review are needed before production use.
- Plan items are persisted in the existing table; no new DB schema migration is required, but the prior project still needs its reviewed migration and production hardening.
- User should review and adapt the plan; this is habit support, not medical advice.
