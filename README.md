# Task Manager API

## Быстрый запуск через Docker:

docker compose up --build

## Локальный запуск:

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

## API Эндпоинты:

POST /tasks - создать задачу
GET /tasks - список задач
GET /tasks/{id} - получить задачу
PATCH /tasks/{id}/status - изменить статус
DELETE /tasks/{id} - удалить задачу
GET /users/me - текущий пользователь
GET /admin/stats - статистика (требует роль admin)
DELETE /admin/tasks/{id} - удалить любую задачу (требует роль admin)
GET /health - проверка здоровья

## WebSocket:

ws://localhost:8000/ws/rooms/{room_id}?username={name}

Авторизация (заголовки):

X-User-Id: 10 - обязательный для всех запросов
X-User-Role: admin - для доступа к /admin

## Тестирование:

pytest -v

### или в Docker:

docker compose exec api pytest -v

### Примеры запросов:

#### Создать задачу:
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -H "X-User-Id: 10" -d "{\"title\":\"Моя задача\",\"status\":\"todo\",\"priority\":3}"

#### Получить список задач:
curl "http://localhost:8000/tasks" -H "X-User-Id: 10"

#### Админ статистика:
curl "http://localhost:8000/admin/stats" -H "X-User-Id: 99" -H "X-User-Role: admin"

#### Документация:

http://localhost:8000/docs

Результаты тестов: 14 из 14 пройдено

## Структура проекта:

app/main.py
app/dependencies.py
app/schemas.py
app/storage.py
app/room_manager.py
app/routers/tasks.py
app/routers/users.py
app/routers/admin.py
tests/test_tasks.py
tests/test_websocket.py
tests/test_dependencies_and_routing.py
Dockerfile
docker-compose.yml
requirements.txt
