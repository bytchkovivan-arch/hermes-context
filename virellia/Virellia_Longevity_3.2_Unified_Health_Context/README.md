# LifeLog 0.1

Персональный дневник жизни, питания и здоровья. MVP scaffold.

## Стек
- Mobile: Expo + React Native + TypeScript
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL
- Infrastructure: Docker Compose
- Auth: предусмотрены точки расширения для телефона/SMS, Google и Apple (пока mock/заготовка)
- Integrations: единый интерфейс источников данных; реальные API подключаются отдельными этапами
- Monetization: сейчас всё бесплатно; будущие платные опции фото-распознавания еды и режима без рекламы предусмотрены архитектурно

## Запуск backend + PostgreSQL
1. Установите Docker и Docker Compose.
2. В корне проекта выполните:
   ```bash
   docker compose up --build
   ```
3. API: http://localhost:8000
4. Swagger: http://localhost:8000/docs

## Запуск мобильного приложения
1. Установите Node.js LTS.
2. Перейдите в `mobile/`:
   ```bash
   npm install
   npx expo start
   ```
3. Откройте QR-код в Expo Go или запустите эмулятор.

## Статус
Это стартовый каркас LifeLog 0.1, не production-ready. Перед публикацией нужны полноценная авторизация, миграции БД, безопасность, тесты, интеграции с устройствами, согласия пользователя и резервное копирование.

## Virellia Longevity Product Blueprint 1.0
See `docs/VIRELLIA_LONGEVITY_PRODUCT_BLUEPRINT_1.0.md` for the 12-module product map, 90-function catalog, user journeys, app navigation, AI/data architecture, roadmap and priorities. See `docs/LONGEVITY_ROADMAP.md` for implementation steps and safety/privacy boundaries.
\n\n## Virellia 0.7 Daily Longevity Core\nNew API modules include calendar events, habit tracking/logs, weekly self-report trends, saved weekly reviews and action-plan items. Run backend and open `/docs` to explore endpoints. Mobile UI includes a Core overview tab. See `docs/LONGEVITY_ROADMAP.md`.\n

## Virellia 0.8 — Reminders
- User reminder records stored in the backend (`/api/longevity/reminders` CRUD).
- Mobile reminders screen lets users create a title, message and daily HH:MM schedule.
- Expo local notification permission and daily scheduling on the device.
- Reminder definitions sync through API; notification delivery is currently local-device only.
- Test/demo identity remains `demo-user`; this is not production authentication.


## Virellia 0.9 — Personal Reminder System
- Reminder categories: habit, training, nutrition, checkup, general.
- User-defined time, selected weekdays (Mon=0 ... Sun=6), message and snooze interval.
- Backend CRUD and enabled/disabled controls.
- Expo local notification scheduling for chosen weekdays, plus permission request.
- Reminder list in app with enable/disable and delete controls.
- Snooze interval is saved as metadata; the current UI does not yet expose an actionable notification "Snooze" button or reschedule from notification tap.
- Reminders currently schedule locally on the device; server-side push delivery and multi-device schedule reconciliation are future work.


## Virellia 1.0 — Working MVP foundation
Implemented in this package:
- Nutrition diary CRUD, date-based food entries and daily calorie/macronutrient summary.
- Manual meal entry UI in mobile app with kcal, protein, fat, carbs, portion size and meal type.
- Delete food diary entries from the mobile UI.
- Reminder list with daily/weekly schedules, enable/disable, delete and in-app "Snooze" action that schedules a one-off local notification after configured minutes.
- Garmin integration status endpoint and metric-ingest endpoint as a safe integration foundation.
- Backend data remains separated by demo user ID in the current MVP.

Important MVP limitations:
- Authentication is still demo-user and must be replaced with production identity, secure password/OAuth/SMS flows and access-token authorization before real personal data use.
- Garmin official OAuth/Health API is not active; official API access approval/configuration is required. Endpoint currently accepts explicitly submitted/imported metrics and labels their source.
- Photo-based food recognition is not yet implemented; nutrient values are manual estimates.
- Notification snooze is currently initiated inside the app reminder list, not from OS notification action buttons.
- Full Expo TypeScript build, runtime integration and device notification tests have not been performed.
- Do not use for sensitive production health data until security, privacy, auth, migrations, backup and deployment reviews are complete.
\n## Version 1.1\nAccount registration/login foundation and selectable Russian, English, Simplified Chinese UI are added. Read `docs/ACCOUNT_LANGUAGE_1.1.md` for implemented scope and security limitations.\n
## Version 1.2\nAPI bearer authentication and account-scoped user routes are being introduced; starter RU/EN/zh localization dictionaries added. Review `docs/SECURITY_SYNC_LOCALIZATION_1.2.md` carefully: still an MVP, not production security or complete multi-device sync.\n\n## Version 1.3\nMobile API requests now attach bearer token and settings can verify server session. Sync status means session connectivity only, not full data sync. See `docs/MOBILE_AUTH_SYNC_1.3.md`.\n

## Virellia 1.5 — Offline sync foundation

This version adds a local response cache and durable pending-write outbox in the mobile client. Pending requests are replayed after a verified session. See `docs/MOBILE_OFFLINE_SYNC_1.5.md`. This is a prototype: server idempotency, conflict resolution, encrypted local storage, and full end-to-end sync are still required.
\n\n## Virellia 1.6 — Sync reliability\nJournal and food POST endpoints now support account-scoped `Idempotency-Key` replay protection; create records are assigned to authenticated accounts. See `docs/SYNC_RELIABILITY_1.6.md`. Production transaction handling and broader resource coverage remain pending.\n\n\n## Virellia 1.7 — Journal & Nutrition CRUD\nAdded account-scoped update/delete API routes for journal and food diary records, plus optimistic version conflict checks. See `docs/JOURNAL_NUTRITION_CRUD_1.7.md`. Existing databases need schema migrations before use; mobile UI wiring and full integration/device tests remain pending.\n\n\n## Virellia 1.8 — Mobile Journal & Nutrition Editing\nThe app now has inline edit/delete controls for journal events and nutrition diary items. Nutrition diary updates use authenticated account-scoped API routes. See `docs/MOBILE_JOURNAL_NUTRITION_EDITING_1.8.md`. Food diary does not yet have optimistic version conflict protection; Expo/device tests remain pending.\n\n\n## Virellia 1.9 — Longevity Dashboard & Integration Foundation\nDashboard now requests the authenticated `/api/longevity/today` summary and shows energy/sleep/stress/recovery and a conservative daily focus. Settings show Garmin integration status and imported metrics. Photo food recognition is explicitly marked as not yet active; manual food logging remains available. See `docs/LONGEVITY_DASHBOARD_GARMIN_PHOTO_NUTRITION_1.9.md`.\n\n\n## Virellia 2.0\nPhoto picker foundation added to nutrition diary and backend photo-analysis contract returns a clear not-configured response until an AI provider is wired. No fake food recognition or invented KЖБУ. Manual nutrition logging remains. See `docs/PHOTO_NUTRITION_AI_HEALTH_TRENDS_2.0.md`.\n\n\n## Virellia 2.1\nConfigurable server-side vision AI gateway (OpenAI-compatible), photo food estimation with confidence/caveats, editable candidate review before save, and weekly trends summary on Today. Provider secrets stay in backend env. See `docs/AI_GATEWAY_PHOTO_REVIEW_TRENDS_2.1.md`.\n

## Version 2.2 Health History
Added health-history aggregation API and mobile History tab: weekly 90-day, monthly 365-day, and quarterly 10-year summaries. See `docs/HEALTH_HISTORY_CHARTS_2.2.md`.


## Version 2.3 additions
See `docs/PERSONAL_BASELINES_TRENDS_2.3.md` for personal baseline, trend and relationship-analysis requirements, plus deployment guidance for an always-on VPS.


## Version 2.5 — Personal Health Intelligence
See `PERSONAL_HEALTH_INTELLIGENCE_2.5.md` for baseline and period-comparison API endpoints.


## Version 2.6 — Garmin Health Intelligence
Analysis contract and normalized metric summary module are in `app/garmin_intelligence.py`; scope and integration limitations are in `GARMIN_HEALTH_INTELLIGENCE_2.6.md`.


## Version 2.7 — Smart Health Journal
Exploratory relationship analysis module: `app/health_relationships.py`. See `SMART_HEALTH_JOURNAL_2.7.md` for supported pairs, data format and limitations.


## Version 2.8 — Unified Health Data
Normalized health measurements model and authenticated API are documented in `UNIFIED_HEALTH_DATA_2.8.md`.
