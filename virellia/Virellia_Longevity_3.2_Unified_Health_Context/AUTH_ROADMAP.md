# LifeLog Auth — следующий этап

## Требуемые способы входа
- Телефон + одноразовый SMS-код.
- Google OAuth / OpenID Connect.
- Sign in with Apple.
- Привязка нескольких способов входа к одному внутреннему `user_id`.
- Восстановление доступа, выход, refresh tokens, удаление аккаунта и экспорт данных.

## Рекомендуемый подход для MVP
Подключить managed identity provider (например Firebase Authentication или Supabase Auth) и хранить в LifeLog только стабильный внутренний user ID и профиль. Провайдер проверяет пароль/OTP/OAuth; backend проверяет JWT и связывает записи с authenticated user ID.

Не следует самостоятельно хранить SMS-коды, пароли или OAuth client secrets в мобильном приложении.

## Критические изменения backend перед публичным тестом
1. Убрать `user_id=demo-user` из query-параметров и брать user ID только из проверенного JWT.
2. Добавить JWT validation dependency для всех пользовательских API.
3. Проверять ownership каждой записи.
4. Добавить миграции Alembic и автоматические тесты.
5. Настроить HTTPS, секреты через environment variables, rate limiting, backup и privacy-safe logs.
6. Настроить account linking так, чтобы подтверждённые Google/Apple/телефонные идентификаторы могли быть привязаны к одному аккаунту без риска захвата чужого аккаунта.
