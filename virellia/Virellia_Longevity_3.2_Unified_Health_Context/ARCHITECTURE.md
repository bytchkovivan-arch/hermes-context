# LifeLog architecture decisions

- App is independent from ChatGPT and any single AI provider.
- Backend exposes REST API; mobile app does not connect directly to PostgreSQL.
- PostgreSQL is the primary server database.
- Wearable data uses connector adapters and a normalized metric model.
- MVP is free; future paid candidates: photo food recognition and ad-free mode.
- Auth methods planned: phone/SMS, Google, Apple. Account linking must avoid duplicate user profiles.
- Ads are server-controlled and health-sensitive data must not be sent to ad systems or used for sensitive targeting.
- Export and portability: user data export (JSON/CSV), database dump, Docker deployment.
- Production requirements still pending: proper authentication, authorization, Alembic migrations, HTTPS, secrets management, rate limits, tests, audit logging, backups, consent/privacy flows.


## Goals & Nutrition AI (MVP)

The `backend/app/goals_nutrition.py` and `backend/app/goals_models.py` files define initial schemas and persistence models for goals, nutrition profile, restrictions, and future meal-plan requests. The module is free in the MVP; AI menu generation and photo recognition are not yet wired to a provider. See `docs/GOALS_NUTRITION_MVP.md`.
