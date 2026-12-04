# Virellia 3.1 — Personal AI Longevity Coach

## Added
- Authenticated `POST /api/coach/ask` with a user question (3–2000 chars) and locale.
- Builds a compact context from the signed-in user's last 28 days of daily check-ins and normalized health measurements (up to 500).
- Calls the configurable OpenAI-compatible AI Gateway using server-side credentials only.
- Requests structured JSON: answer, caveats, data coverage.
- Mobile Coach tab: ask a personal question, show response, indicate data coverage, provider/model and caveats.
- Prompt instructs the assistant to use only supplied personal data for user-specific claims; state uncertainty; avoid diagnosis, prescriptions, lifespan estimates, causal claims, or medication changes.

## AI provider setup
Use backend environment variables:
- `VIRELLIA_AI_BASE_URL`
- `VIRELLIA_AI_API_KEY`
- `VIRELLIA_AI_MODEL`
- optional `VIRELLIA_AI_PROVIDER`

The key remains server-side. If gateway is not configured, API returns 503 and mobile shows a clear error. No provider is selected or paid for by this code.

## Privacy and limitations
- Question and recent personal health context are sent to the configured AI provider. Choose provider, region, retention and terms carefully; disclose this clearly to users and obtain consent before public launch.
- No diagnosis, prescription, exact lifespan prediction or clinical risk score.
- Context currently includes check-in scores and stored measurements only. It does not yet include full food diary, photo analysis, journal event timeline, profile goals or clinician documents.
- No conversation history, saved coach threads, feedback/rating, prompt-injection isolation beyond structured context, per-user rate limit, or token/cost controls in this MVP.
- Provider output is parsed as JSON; no robust schema/clinical safety validation yet.
- Expo native build and end-to-end API/AI provider test were not run.
- Existing DB migration, TLS, backups, monitoring and security review still required before public launch.
