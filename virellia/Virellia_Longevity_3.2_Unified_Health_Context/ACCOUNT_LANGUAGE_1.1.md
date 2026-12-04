# Virellia 1.1 — Accounts & Languages

## Included
- Account registration and email/password login API (`/api/auth/register`, `/api/auth/login`).
- PBKDF2-HMAC-SHA256 password hashing with per-account random salt (240,000 iterations).
- Signed, expiring HMAC bearer token and session validation endpoint.
- Account row stores preferred language: `ru`, `en`, `zh` (Simplified Chinese).
- Mobile registration/login panel and local token/account-ID persistence.
- Settings screen for Russian, English and Simplified Chinese language selection; preference persisted with AsyncStorage.
- Basic localized brand/welcome, tabs, settings and authentication messages.

## Important MVP / security limitations
- This is an authentication foundation, NOT production-ready security. Legacy data endpoints still accept `user_id` query parameters and have not yet been uniformly converted to authenticated account ownership. The journal and older routes also retain demo behavior.
- `/api/auth/session` currently receives Authorization as a plain parameter; it should be converted to FastAPI `Header()` before release.
- The language update endpoint is not yet bound to the authenticated account.
- Email verification, password reset, rate limiting, account linking (Apple/Google/SMS), refresh/revocation, migration strategy, TLS and security review are not implemented.
- Default `VIRELLIA_AUTH_SECRET` is development-only. Set a long random secret in environment before any shared deployment.
- Client token is stored in AsyncStorage for this prototype; production should use platform secure storage (iOS Keychain / Android Keystore).
- Translation coverage is currently starter-level; many existing field labels and diary content remain Russian. Continue centralizing all strings into localization dictionaries.
- No app build/device/E2E run has been performed in this environment.
