# Virellia 3.4 — AI Plan Review & Adaptation

## Added
- Authenticated `POST /api/coach/plan-review` reviews recent action-plan items for the signed-in account (3–14 days).
- Calculates planned/completed/skipped counts and completion rate when plan items exist.
- Sends plan status plus the existing personal health context to the configured AI Gateway.
- AI returns supportive review: summary, wins, barriers/patterns, gentle next-week adjustments, focus and caveats.
- Mobile Coach screen includes a review button and renders results and completion counts.
- Prompt safeguards: no shaming, diagnosis, prescriptions, lifespan estimates, causal claims, medicine changes or aggressive diet/training.

## Privacy and safety
The endpoint sends the plan and the existing 28-day health context to the configured AI provider. Review provider region, retention, privacy notice and user consent before production. A review is wellbeing habit support, not medical advice. Users can change or skip recommendations.

## Validation
- Python `compileall` passed.
- Endpoint and mobile UI presence checked in source.
- No live AI provider call, full pytest suite, Expo build, iOS/Android build or end-to-end account test performed.
- Requires configured server-side AI Gateway. Existing DB migration/security/deployment prerequisites remain.
