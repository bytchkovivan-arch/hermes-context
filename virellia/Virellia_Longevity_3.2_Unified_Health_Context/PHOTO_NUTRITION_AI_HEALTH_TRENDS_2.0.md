# Virellia 2.0 — Photo Nutrition AI & Health Trends Foundation

## Included
- Nutrition screen has a photo selection action via Expo ImagePicker (library, crop/edit, reduced image quality).
- UI clearly states that no AI recognition or macro calculation is run yet; does not fabricate a result.
- Backend contract `POST /api/nutrition/photo-analysis` accepts an authenticated image payload and returns an explicit 501 `FOOD_PHOTO_AI_NOT_CONFIGURED` until a provider is configured.
- Existing nutrition diary supports manual food entry, serving grams and user-entered kcal/protein/fat/carbs.
- Existing authenticated longevity dashboard displays check-in and available stored metric trends/summary.

## Not yet implemented
- Actual vision model / AI gateway call.
- Food detection, mixed dish decomposition, portion estimation, nutrition database lookup and confidence scores.
- User-confirmation/review screen that converts verified analysis into diary entry.
- Detailed chart-based trend UI and statistical correlation analysis.

## Recommended next technical slice
1. Add provider-agnostic `AI gateway` interface (OpenAI-compatible / local vision provider adapter selected by env).
2. Send compressed image through secure backend, not third-party API directly from mobile.
3. Return structured foods, estimated grams, kcal, protein, fat, carbs, confidence, uncertainties and provider/model metadata.
4. Require user to review/edit every estimate before saving.
5. Add trends by date and metric, personal baselines, weekly comparison and careful correlation caveats.
6. Add rate limit, retention policy, user consent, image deletion and tests.

## Validation
Backend syntax check and mobile build/device tests have not been completed in this environment. This remains a development prototype, not a production health product.
