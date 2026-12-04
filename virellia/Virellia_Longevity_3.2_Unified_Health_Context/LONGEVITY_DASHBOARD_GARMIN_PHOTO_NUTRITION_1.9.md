# Virellia 1.9 — Longevity Dashboard & Garmin / Photo Nutrition Foundation

## Mobile improvements
- Dashboard loads actual `/api/longevity/today` data from the authenticated backend.
- Displays latest check-in energy, subjective sleep, stress, recovery and a simple non-medical daily focus message.
- Dashboard continues to display stored health metrics and their source/quality.
- Settings now display Garmin integration status and imported metric count from `/api/integrations/garmin/status`.
- Nutrition screen explains photo-based food recognition status and makes clear that manual KЖБУ entry is currently active.

## Garmin status
Backend status endpoint and metric import foundation are present. This release does not claim automatic Garmin OAuth/API sync: real access requires Garmin Health API approval, credentials, consent flow and provider-specific data mapping.

## Photo nutrition
Photo recognition is not implemented as an AI pipeline in this release. The UI communicates current limitations; a future stage needs image picker/camera, secure upload, replaceable AI gateway, food/portion estimate, KЖБУ calculation, user confirmation and consent/privacy handling.

## Validation / limitations
- Python backend compile check can validate syntax only.
- Expo TypeScript build and iOS/Android tests not run here.
- Dashboard values are summaries of user-entered/sourced data, not medical scores or life expectancy.
- Production auth, data ownership audit, TLS, secure storage, migrations, backup and privacy review remain prerequisites.
