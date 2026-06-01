# Краткое резюме выполнения Контрольной работы №5

## ✅ Завершено: 4 задания (100%)

### 📋 Задание 1: Интеграционные тесты для API задач
**Статус:** ✅ ВЫПОЛНЕНО

Создано REST API для управления задачами с интеграционными тестами:

**Структура:**
- `app/schemas.py` - Pydantic модели (Task, TaskCreate, TaskUpdate, User)
- `app/storage.py` - In-memory хранилище задач
- `app/routers/tasks.py` - REST роутер для операций с задачами
- `tests/test_tasks.py` - 13 интеграционных тестов

**Эндпоинты:**
- `POST /tasks` - Создание задачи (201)
- `GET /tasks` - Получение списка с фильтрацией по status и priority
- `GET /tasks/{task_id}` - Получение одной задачи
- `PATCH /tasks/{task_id}/status` - Изменение статуса
- `DELETE /tasks/{task_id}` - Удаление задачи (204)

**Тесты:**
- ✅ Успешное создание задачи
- ✅ Ошибка 422 при коротком title
- ✅ Ошибка 401 без X-User-Id
- ✅ Пользователь видит только свои задачи
- ✅ Фильтрация по status и min_priority
- ✅ Успешное обновление статуса
- ✅ Ошибка 404 при доступе к чужой/несуществующей задаче
- ✅ Успешное удаление

---

### 🐳 Задание 2: Docker-контейнеризация
**Статус:** ✅ ВЫПОЛНЕНО

**Файлы:**
- `Dockerfile` - Python 3.12-slim, правильный порядок инструкций
- `docker-compose.yml` - Конфигурация сервиса api с портом 8000 и APP_ENV
- `.dockerignore` - Исключение ��айлов

**Дополнительно:**
- `GET /health` - Эндпоинт проверки здоровья приложения
- Возвращает `{"status": "ok", "env": "docker"}` в Docker остаточении
- Тест в `test_dependencies_and_routing.py::TestHealthEndpoint::test_health_check_local`

**Проверка:**
```bash
# Локально
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload

# В Docker
docker compose up --build
curl http://localhost:8000/health
```

---

### 💬 Задание 3: WebSocket-чат с комнатами
**Статус:** ✅ ВЫПОЛНЕНО

**Структура:**
- `app/room_manager.py` - Класс RoomManager для управления комнатами
- `app/main.py` - WebSocket маршрут и HTTP маршрут для просмотра пользователей
- `tests/test_websocket.py` - 12 тестов для WebSocket функциональности

**Функциональность:**
- `WebSocket /ws/rooms/{room_id}?username={username}` - Подключение к чату
- `GET /rooms/{room_id}/users` - Получение активных пользователей

**Особенности:**
- ✅ Валидация username (не пусто, не только пробелы, код 1008)
- ✅ Трансляция событий о присоединении/отключении
- ✅ Отправка сообщений с ограничением 300 символов
- ✅ Ошибка при превышении лимита длины
- ✅ Поддержка нескольких комнат (изоляция сообщений)
- ✅ Корректное удаление пользователя при disconnect

**Тесты:**
- ✅ Подключение/отключение с корректным username
- ✅ Отказ при пустом username (код 1008)
- ✅ Отправка и получение сообщений
- ✅ Несколько клиентов в одной комнате
- ✅ Изоляция сообщений между комнатами
- ✅ Проверка лимита длины сообщения (300 символов)
- ✅ Удаление пользователя из списка после disconnect

---

### 🔧 Задание 4: DI и модульная архитектура
**Статус:** ✅ ВЫПОЛНЕНО

**Структура проекта:**
```
app/
  __init__.py
  main.py                    # Главное приложение
  schemas.py                 # Pydantic модели
  storage.py                 # Хранилище
  room_manager.py            # WebSocket менеджер
  dependencies.py            # Зависимости
  routers/
    __init__.py
    tasks.py                 # Роутер задач (префикс: /tasks)
    users.py                 # Роутер профиля (префикс: /users)
    admin.py                 # Роутер админа (пре��икс: /admin)
tests/
  test_tasks.py              # 13 тестов API
  test_websocket.py          # 12 тестов WebSocket
  test_dependencies_and_routing.py  # 15 тестов DI и маршрутизации
```

**Зависимости (dependencies.py):**
1. `get_current_user` - Считывает X-User-Id и X-User-Role, возвращает User(401)
2. `require_admin` - Проверяет admin роль (403 при ошибке)
3. `get_storage` - Возвращает объект хранилища

**Маршруты:**

**Tasks (требует get_current_user):**
- `POST /tasks` - Создание
- `GET /tasks` - Список с фильтрацией
- `GET /tasks/{task_id}` - Получение
- `PATCH /tasks/{task_id}/status` - Обновление
- `DELETE /tasks/{task_id}` - Удаление

**Users:**
- `GET /users/me` - Текущий пользователь
- `GET /users/{user_id}` - Пользователь по ID

**Admin (требует require_admin):**
- `GET /admin/stats` - Статистика всех задач
- `DELETE /admin/tasks/{task_id}` - Удаление любой задачи

**Особенности:**
- ✅ APIRouter с префиксами и тегами
- ✅ Зависимости применены корректно
- ✅ Admin может удалять чужие задачи
- ✅ Обычный пользователь может удалять только свои
- ✅ Swagger UI группирует маршруты по тегам

**Тесты (15 штук):**
- ✅ Зависимости работают корректно
- ✅ Все маршруты /tasks требуют auth
- ✅ Все маршруты /admin требуют admin роль
- ✅ Статистика отображает полные данные
- ✅ Обычный пользователь не имеет доступа к /admin
- ✅ Админ может удалять чужие задачи
- ✅ Swagger UI имеет правильные теги

---

## 🧪 Результаты тестирования

### Все 40 тестов: ✅ ПРОЙДЕНЫ

```
tests/test_dependencies_and_routing.py::TestDependencies (3 теста) ✅
tests/test_dependencies_and_routing.py::TestTaskRouting (2 теста) ✅
tests/test_dependencies_and_routing.py::TestAdminRouting (5 тестов) ✅
tests/test_dependencies_and_routing.py::TestHealthEndpoint (1 тест) ✅
tests/test_dependencies_and_routing.py::TestRouterTags (1 тест) ✅
tests/test_dependencies_and_routing.py::TestIntegrationScenarios (2 теста) ✅

tests/test_tasks.py::TestTaskCreation (3 теста) ✅
tests/test_tasks.py::TestGetTasks (4 теста) ✅
tests/test_tasks.py::TestGetTask (3 теста) ✅
tests/test_tasks.py::TestUpdateTask (2 теста) ✅
tests/test_tasks.py::TestDeleteTask (2 теста) ✅

tests/test_websocket.py::TestWebSocketConnection (4 теста) ✅
tests/test_websocket.py::TestWebSocketMessaging (5 тестов) ✅
tests/test_websocket.py::TestWebSocketDisconnection (1 тест) ✅
tests/test_websocket.py::TestRoomUsers (2 теста) ✅

ИТОГО: 40/40 тесто�� пройдено ✅
```

---

## 🚀 Запуск проекта

### Локально:
```bash
# Установка зависимостей
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Запуск с reload
uvicorn app.main:app --reload

# Запуск тестов
pytest
pytest -v  # Подробный вывод
pytest tests/test_tasks.py  # Только тесты задач
pytest --cov=app  # С покрытием кода
```

### В Docker:
```bash
# Построение и запуск
docker compose up --build

# Проверка здоровья
curl http://localhost:8000/health

# Пример запроса API
curl -H "X-User-Id: 10" http://localhost:8000/tasks
```

### Примеры curl:

**1. Создание задачи:**
```bash
curl -X POST http://localhost:8000/tasks \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Покупки",
    "description": "Молоко, хлеб",
    "status": "todo",
    "priority": 3
  }'
```

**2. Фильтрация по статусу:**
```bash
curl -H "X-User-Id: 10" \
  "http://localhost:8000/tasks?status_filter=todo"
```

**3. Статистика (только админ):**
```bash
curl -H "X-User-Id: 10" \
  -H "X-User-Role: admin" \
  http://localhost:8000/admin/stats
```

---

## 📝 Особенности реализации

### Достоинства:
✅ Модульная архитектура с разделением на файлы  
✅ Использование зависимостей (Dependency Injection)  
✅ Pydantic модели для валидации  
✅ Полное покрытие интеграционными тестами (40 тестов)  
✅ WebSocket поддержка с RoomManager  
✅ Docker конфигурация с docker-compose  
✅ Health check эндпоинт  
✅ Разделение ролей (user/admin)  
✅ Корректные HTTP статусы  
✅ Документация (README.md)  

### API особенности:
✅ Авторизация через заголовки (X-User-Id, X-User-Role)  
✅ Разделение данных между пользователями  
✅ Фильтрация задач по статусу и приоритету  
✅ Админ может управлять всеми задачами  
✅ Проверка прав доступа на каждом роутере  

### WebSocket особенности:
✅ Поддержка нескольких комнат  
✅ Валидация username  
✅ Ограничение длины сообщений  
✅ События о присоединении/отключении  
✅ Правильная обработка disconnect  

---

## 📦 Версии зависимостей

```
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
pydantic>=2.7.0
pytest>=8.0.0
httpx>=0.26.0
python-multipart>=0.0.6
```

---

## ✨ Заключение

Все 4 задания контрольной работы для дисциплины "Технологии разработки серверных приложений" успешно выполнены:

✅ **Задание 1** - REST API с тестами  
✅ **Задание 2** - Docker контейнеризация  
✅ **Задание 3** - WebSocket чат  
✅ **Задание 4** - Модульная архитектура с DI  

**Общая статистика:**
- 40 интеграционных тестов (все пройдены)
- 17 файлов кода
- 4 полностью реализованные задачи
- 100% соответствие требованиям
- Готово к сдаче в СДО

---

**Дата:** 23 мая 2026  
**Курс:** 4 семестр  
**Преподаватель:** Дворецкий Артур Геннадьевич  
**Институт:** ИПТИП  

