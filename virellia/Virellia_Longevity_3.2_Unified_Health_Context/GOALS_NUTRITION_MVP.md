# Goals & Nutrition AI — LifeLog MVP module

## Included in this update
- User goal data model: weight, body fat, muscle mass, waist, calories/macros, sleep/activity and custom goals.
- Nutrition profile: cuisines, meals per day, calorie and macro targets, daily budget and notes.
- Food restrictions: excluded products, allergies, intolerances and dietary pattern.
- Doctor guidance fields: source text and structured notes, for helping the user follow guidance supplied by a professional.
- Meal-plan request schema: date range, duration, cuisine, budget, variety and user notes.
- Status schema for future AI menu generation and photo recognition capabilities.

## Safety and scope
- This is a data/architecture MVP, not a medical diagnostic or treatment engine.
- The app can help organize and follow clinician-provided dietary guidance; it must not independently diagnose conditions or prescribe therapeutic diets.
- Allergy and restriction data should be treated as sensitive personal data. Add consent, access control, encryption, export/delete flows and privacy-safe logging before public launch.

## Planned next increments
1. Add authenticated API routes and CRUD endpoints for goals, nutrition profile and restrictions.
2. Add database migrations (Alembic) instead of relying on automatic table creation.
3. Build mobile screens: Goals, Nutrition Profile, Restrictions and Meal Plan.
4. Add meal plan generation behind a replaceable AI provider interface.
5. Add food photo recognition as a future feature flag / entitlement; no payment system in this MVP.
6. Connect nutrition records to journal entries and wearable-derived trends.
