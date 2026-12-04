# Virellia 1.8 — Mobile Journal & Nutrition Editing

## Mobile interface
- Recent journal cards now include Edit and Delete actions.
- Journal editor updates title/body/mood through account-scoped `PUT /journal/{id}` with expected version; deletion sends expected version.
- Food diary cards now include Edit and Delete actions with inline form for name and KЖБУ.
- Food editor uses existing nutrition diary record IDs and `/api/nutrition/diary/{id}` API rather than the separate generic `/food` table.

## Backend
- Added authenticated account-scoped `PUT /api/nutrition/diary/{id}` to update food diary record fields.
- Existing authenticated DELETE endpoint is used by mobile food diary.

## Limitations
- Journal optimistic version conflict response is supported. Nutrition diary model has no version column yet; food edits are last-write-wins.
- Offline queue replay has no UI for pending state per individual record.
- API update/delete actions are not yet all protected by idempotency ledger; DELETEs may be duplicated safely in normal behavior, but a full sync protocol is still needed.
- Expo TypeScript build and iOS/Android device tests not run here. Database migration still required where schema changed in prior versions.
