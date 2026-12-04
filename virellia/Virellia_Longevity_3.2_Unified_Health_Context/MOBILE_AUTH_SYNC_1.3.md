# Virellia 1.3 — Mobile auth and sync client

## Added in this build
- Mobile fetch helper reads the saved bearer token and attaches `Authorization: Bearer ...` to JSON API requests.
- Settings includes a server-session check and visible sync state (checking / verified / unavailable).
- Session check calls `/api/auth/session`, retrieves the account identity and persists account ID.
- Added a lightweight auth/sync contract test file.
- Existing RU / EN / Simplified Chinese settings remain.

## Known limitations
- The sync indicator verifies authenticated backend session, not a complete synchronization of all app data.
- API routes still need full audit for authenticated ownership on update/delete and any legacy endpoints.
- Mobile data loading/saving must be tested against a live backend; network errors, retry logic, pagination, conflict resolution and offline queue are not complete.
- Auth token remains in AsyncStorage for prototype; use Expo SecureStore/Keychain/Keystore for production.
- No Expo TypeScript build or real iPhone/Android E2E test has been run here.
- This is not a public release or a claim of production security.
