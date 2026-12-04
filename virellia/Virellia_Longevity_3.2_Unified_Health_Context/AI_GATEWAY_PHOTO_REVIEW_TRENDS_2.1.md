# Virellia 2.1 — AI Gateway, Photo Nutrition Review & Trends

## AI gateway
- Provider/model are configured on backend via `VIRELLIA_AI_BASE_URL`, `VIRELLIA_AI_API_KEY`, `VIRELLIA_AI_MODEL`, optional `VIRELLIA_AI_PROVIDER`.
- Uses OpenAI-compatible `/chat/completions` vision payload.
- API key remains on server, not mobile.
- Status endpoint: `GET /api/nutrition/photo-analysis/status`.
- Analysis endpoint: `POST /api/nutrition/photo-analysis`; bearer-authenticated, base64 image, image size limit.
- Returns foods, estimated grams, kcal, protein/fat/carbs, confidence, caveats, provider/model and `review_required=true`.
- No auto-save after inference. User edits values and explicitly saves.
- Reviewed save endpoint: `POST /api/nutrition/photo-analysis/save`, source `ai_photo_reviewed`.

## Mobile
- Food photo selection through Expo ImagePicker.
- Calls configured backend AI endpoint.
- Fills editable food/portion/KЖБУ form with candidate estimate.
- Shows confidence, model/provider and caveats.
- Requires user tap to save reviewed candidate.
- Today screen loads weekly-trends endpoint and displays summary with correlation/causality disclaimer.

## Setup
Add environment variables to backend deployment (never commit API keys):
- `VIRELLIA_AI_BASE_URL=https://your-compatible-provider/v1`
- `VIRELLIA_AI_API_KEY=...`
- `VIRELLIA_AI_MODEL=vision-capable-model`
- `VIRELLIA_AI_PROVIDER=provider-name`

The endpoint expects `/chat/completions` and image_url support. Verify provider supports this format. Use a provider permitted for your region and health/privacy requirements.

## Risks / production requirements
- Image uploads may contain sensitive personal data. Add consent, retention/deletion policy, secure transport, upload rate limits and data processing review.
- Model outputs are approximate and must be user-reviewed. This is not medical advice.
- API currently does not persist image bytes; provider receives image payload during inference.
- Provider timeout/error responses surfaced as generic failures; production needs retries, logging without image/personal data, quotas and circuit breaker.
- Backend syntax and Expo build/device tests have not been run successfully in this environment.
