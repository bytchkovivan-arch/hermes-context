# Virellia 1.2 — Security, account data scope, sync readiness & localization

## Changes in this branch
- Bearer token is read from the standard `Authorization` header.
- Shared token validator resolves active account identity and expiry/signature.
- Account language update now operates on the signed-in account (no account ID parameter).
- Legacy API routes that accepted `user_id=demo-user` have been changed to require bearer auth and derive owner ID from the token.
- Legacy journal and food list/create endpoints now require bearer auth and scope list/create to the authenticated account.
- Added starter localization dictionaries for RU / EN / Simplified Chinese for core navigation, settings, wellbeing and nutrition terms.
- Client retains account token locally and can send it as bearer token; full secure-storage implementation is still needed for production.
- Account identity is intended as the owner key for sync across devices: signing in on another device retrieves same server-side records. Client-side full sync orchestration and conflict handling are not yet completed.

## Security / release checklist
- Do not deploy with the development default secret. Configure `VIRELLIA_AUTH_SECRET` using a cryptographically random secret.
- Add TLS/HTTPS, secret manager, DB migrations and encrypted backups.
- Add rate limits, email verification, password reset, token revocation/rotation, brute-force protection and audit logs.
- Migrate local demo data with explicit ownership mapping; avoid silent cross-account migration.
- Move mobile token to iOS Keychain / Android Keystore (SecureStore), not AsyncStorage.
- Review every endpoint and ORM query for tenant scoping, including delete/update ownership checks.
- Add tests: missing/invalid/expired token, cross-account read/write/delete, language preference, data export/delete, concurrent sync and migrations.
- Add iOS/Android build, API integration, end-to-end and security testing before beta.
- Translation dictionaries are starter coverage; extract all remaining visible strings from every screen, notification and validation message, then QA native Chinese/Russian/English wording.

## Sync behavior
- Server-side account ID is the stable identity shared across devices.
- Current backend APIs persist data by account ID, enabling account-scoped retrieval when a client authenticates.
- This build does not yet include a complete offline queue, change cursor, conflict resolution or last-write metadata; those are next engineering tasks.
