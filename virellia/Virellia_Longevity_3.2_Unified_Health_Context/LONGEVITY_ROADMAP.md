# Virellia Longevity — roadmap

Product Blueprint 1.0 is in `docs/VIRELLIA_LONGEVITY_PRODUCT_BLUEPRINT_1.0.md`.

## Next engineering release: V0.6 Product Foundation
1. Replace demo dashboard values with explicit empty/loading states or values retrieved from API.
2. Add profile and onboarding: age range, goals, units, preferences, data consents.
3. Add a unified metric record with timestamp, unit, source, provenance and quality.
4. Add daily check-in (energy, mood, stress, subjective sleep/recovery).
5. Add life timeline entries with categories/tags.
6. Add basic goals and action plan endpoints.
7. Add data export and deletion pathway.
8. Add tests and migration strategy before extending the schema.

## Safety and privacy
- Do not provide diagnoses, medication changes or treatment prescriptions.
- Do not send sensitive health data to advertising systems.
- AI insights must distinguish observed data from hypotheses and must not imply correlation proves causation.
- Medical document extraction must be confirmed by the user before structured values are saved.
- Before public release: real authentication, TLS, database migrations, backup/restore test, access control, monitoring, rate limits, security and privacy review.

## Integrations
Use adapters with explicit source metadata. Garmin Health API access can require partner approval; don't promise live sync until credentials and access are verified. Apple Health and Health Connect need platform-specific mobile permissions and implementation.

\n## Virellia 0.7 — Daily Longevity Core (implementation snapshot)
- Life calendar API: dated events, category, notes and optional impact rating.
- Habit library and dated completion logs.
- Weekly trend API aggregates check-ins by calendar week (energy, mood, stress, subjective sleep and recovery averages).
- Weekly review storage for summary, highlights and focus areas.
- Personal action-plan API with date, category, priority and status.
- Mobile Core tab previews stored weekly trends, habits and plan items.
- API routes are documented in the FastAPI OpenAPI/Swagger UI at `/docs`.
- Weekly trends are descriptive self-reported data, not a medical score or diagnosis.
- This version remains an MVP: demo identity, no production auth, and no migration framework. Existing databases created with `create_all` receive new tables but do not get schema migrations.
