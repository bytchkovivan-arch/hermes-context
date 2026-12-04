# API и мобильные экраны: Goals & Nutrition

## API endpoints
- `GET /api/goals?user_id=demo-user` — список целей
- `POST /api/goals?user_id=demo-user` — добавить цель
- `DELETE /api/goals/{id}?user_id=demo-user` — удалить цель
- `GET /api/nutrition/profile?user_id=demo-user` — получить профиль питания
- `PUT /api/nutrition/profile?user_id=demo-user` — сохранить профиль питания
- `GET /api/nutrition/restrictions?user_id=demo-user` — получить ограничения
- `PUT /api/nutrition/restrictions?user_id=demo-user` — сохранить ограничения

## Запуск локально
1. Установить Docker Desktop (Windows/macOS) или Docker Engine на сервере.
2. В корне проекта выполнить `docker compose up --build`.
3. Backend по умолчанию доступен на `http://localhost:8000`.
4. Открыть Swagger UI: `http://localhost:8000/docs`.
5. Для запуска мобильного клиента из `mobile`: `npm install`, затем `npx expo start`.
6. На физическом телефоне заменить `API_URL` в `mobile/App.tsx` на IP/домен компьютера или сервера, доступный телефону. `localhost` на телефоне указывает на сам телефон, а не на компьютер.

## MVP ограничения
- `demo-user` — временный ID, не безопасная авторизация.
- Не публиковать backend с таким режимом доступа в интернет.
- Для production нужны SMS/OAuth/Apple login, ownership через токен, HTTPS, миграции Alembic, тесты, шифрование/контроль доступа и процедуры удаления/экспорта данных.
