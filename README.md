# Task Management API

Полнофункциональное FastAPI приложение для управления задачами с поддержкой WebSocket-чата, интеграционными тестами и Docker-контейнеризацией.

## 📋 Описание функциональности

### Задание 1: REST API для управления задачами
- ✅ Создание задач (POST /tasks)
- ✅ Получение списка задач (GET /tasks) с фильтрацией по статусу и приоритету
- ✅ Получение одной задачи (GET /tasks/{task_id})
- ✅ Изменение статуса задачи (PATCH /tasks/{task_id}/status)
- ✅ Удаление задачи (DELETE /tasks/{task_id})
- ✅ Авторизация через заголовок X-User-Id

### Задание 2: Docker-контейнеризация
- ✅ Dockerfile с python:3.12-slim
- ✅ docker-compose.yml для удобного запуска
- ✅ .dockerignore для исключения ненужных файлов
- ✅ Endpoint /health для проверки состояния

### Задание 3: WebSocket-чат с комнатами
- ✅ WebSocket маршрут /ws/rooms/{room_id}?username={username}
- ✅ Класс RoomManager для управления комнатами
- ✅ HTTP endpoint GET /rooms/{room_id}/users для просмотра активных пользователей
- ✅ Поддержка сообщений с проверкой длины (макс. 300 символов)

### Задание 4: Модульная архитектура с зависимостями
- ✅ APIRouter для разделения маршрутов на группы
- ✅ Зависимости: get_current_user, require_admin, get_storage
- ✅ Роутеры: tasks.py, users.py, admin.py
- ✅ Проверка прав доступа и управления ролями

## 🚀 Запуск приложения локально

### Требования
- Python 3.12+
- pip

### Установка и запуск

1. **Создание виртуального окружения**
```bash
python -m venv .venv
source .venv/bin/activate  # На Windows: .venv\Scripts\activate
```

2. **Установка зависимостей**
```bash
pip install -r requirements.txt
```

3. **Запуск сервера в режиме разработки**
```bash
uvicorn app.main:app --reload
```

Приложение будет доступно по адресу: http://localhost:8000

### Использование API

#### Пример создания задачи
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -H "X-User-Id: 10" \
  -d '{
    "title": "Подготовить тесты",
    "description": "Написать интеграционные тесты",
    "status": "todo",
    "priority": 4
  }'
```

#### Пример получения списка задач
```bash
curl -H "X-User-Id: 10" http://localhost:8000/tasks

# С фильтрацией
curl -H "X-User-Id: 10" "http://localhost:8000/tasks?status=todo&min_priority=3"
```

#### Проверка здоровья приложения
```bash
curl http://localhost:8000/health
```

## 🐳 Запуск в Docker

### Первый способ: Docker Compose (рекомендуется)

```bash
docker compose up --build
```

Приложение будет доступно по адресу: http://localhost:8000

### Второй способ: Docker вручную

```bash
# Построение образа
docker build -t task-api .

# Запуск контейнера
docker run -p 8000:8000 -e APP_ENV=docker task-api
```

### Проверка работы в Docker

```bash
docker compose up --build
curl http://localhost:8000/health
curl -H "X-User-Id: 10" http://localhost:8000/tasks
```

## 🧪 Запуск тестов

### Локально

```bash
# Запуск всех тестов
pytest

# Запуск с подробным выводом
pytest -v

# Запуск конкретного файла тестов
pytest tests/test_tasks.py
pytest tests/test_websocket.py
pytest tests/test_dependencies_and_routing.py

# Запуск конкретного теста
pytest tests/test_tasks.py::TestTaskCreation::test_create_task_success

# С покрытием кода (требует: pip install pytest-cov)
pytest --cov=app tests/
```

### В Docker контейнере

```bash
docker compose exec api pytest
```

## 📦 Структура проекта

```
WORK5/
├── app/
│   ├── __init__.py
│   ├── main.py                      # Главное FastAPI приложение
│   ├── schemas.py                   # Pydantic модели
│   ├── storage.py                   # Хранилище задач в памяти
│   ├── dependencies.py              # Зависимости для DI
│   ├── room_manager.py              # Менеджер WebSocket комнат
│   └── routers/
│       ├── __init__.py
│       ├── tasks.py                 # Роутер для управления задачами
│       ├── users.py                 # Роутер для профиля пользователя
│       └── admin.py                 # Роутер административных функций
├── tests/
│   ├── test_tasks.py                # Тесты API задач
│   ├── test_websocket.py            # Тесты WebSocket функциональности
│   └── test_dependencies_and_routing.py  # Тесты модульной архитектуры
├── Dockerfile                       # Docker конфигурация
├── docker-compose.yml               # Docker Compose конфигурация
├── .dockerignore                    # Исключения для Docker
├── requirements.txt                 # Зависимости Python
├── README.md                        # Этот файл
└── index.js                         # Файл проекта
```

## 📚 API Документация

### Интерактивная документация
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Основные эндпоинты

#### Tasks (требует X-User-Id)
- `POST /tasks` - Создать задачу
- `GET /tasks` - Получить список задач текущего пользователя
- `GET /tasks/{task_id}` - Получить задачу по ID
- `PATCH /tasks/{task_id}/status` - Изменить статус задачи
- `DELETE /tasks/{task_id}` - Удалить задачу

#### Users (требует X-User-Id)
- `GET /users/me` - Получить информацию о текущем пользователе
- `GET /users/{user_id}` - Получить информацию о пользователе

#### Admin (требует X-User-Id + X-User-Role: admin)
- `GET /admin/stats` - Получить статистику по всем задачам
- `DELETE /admin/tasks/{task_id}` - Удалить любую задачу (только админ)

#### Other
- `GET /health` - Проверка здоровья приложения
- `GET /rooms/{room_id}/users` - Получить активных пользователей комнаты
- `WebSocket /ws/rooms/{room_id}?username={username}` - WebSocket подключение к чату

## 🧑‍💻 Особенности реализации

### Авторизация и аутентификация
- Используется заголовок `X-User-Id` для идентификации пользователя
- Заголовок `X-User-Role` определяет роль (user/admin)
- Отсутствие заголовка возвращает ошибку 401

### Управление данными
- Хранилище в памяти (Storage class)
- Каждый пользователь видит только свои задачи
- Администраторы имеют доступ ко всем задачам

### WebSocket чат
- Поддержка нескольких комнат
- Проверка валидности имплементации (не пусто, не только пробелы)
- Ограничение на длину сообщений (макс. 300 символов)
- Автоматическое уведомление о присоединении/отключении пользователя

### Тестирование
- Более 30 интеграционных тестов
- Покрытие всех основных сценариев
- Использование pytest и TestClient
- WebSocket тесты с использованием websocket_connect()

## ✅ Проверочные сценарии для тестирования

### Задание 1
```bash
# Создание задачи
curl -X POST http://localhost:8000/tasks \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "status": "todo", "priority": 1}'

# Получение задач
curl -H "X-User-Id: 10" http://localhost:8000/tasks

# Без авторизации (ошибка 401)
curl http://localhost:8000/tasks
```

### Задание 2
```bash
# В Docker
docker compose up --build
curl http://localhost:8000/health

# Результат: {"status": "ok", "env": "docker"}
```

### Задание 3
```bash
# WebSocket подключение можно протестировать через Postman
# ws://localhost:8000/ws/rooms/python?username=alice

# HTTP запрос для просмотра пользователей
curl http://localhost:8000/rooms/python/users
```

### Задание 4
```bash
# Обычный пользователь
curl -H "X-User-Id: 10" http://localhost:8000/admin/stats
# Результат: 403 Forbidden

# Администратор
curl -H "X-User-Id: 20" -H "X-User-Role: admin" http://localhost:8000/admin/stats
# Результат: {"total_tasks": X, "by_status": {...}}
```

## 📝 Примеры использования

### Работа с задачами

```bash
# 1. Создать задачу
RESPONSE=$(curl -s -X POST http://localhost:8000/tasks \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Купить продукты",
    "description": "Молоко, хлеб, масло",
    "status": "todo",
    "priority": 3
  }')

TASK_ID=$(echo $RESPONSE | grep -o '"id":[0-9]*' | head -1 | cut -d: -f2)
echo "Created task with ID: $TASK_ID"

# 2. Получить задачу
curl -H "X-User-Id: 10" http://localhost:8000/tasks/$TASK_ID | json_pp

# 3. Обновить статус
curl -X PATCH http://localhost:8000/tasks/$TASK_ID/status \
  -H "X-User-Id: 10" \
  -H "Content-Type: application/json" \
  -d '{"status": "done"}' | json_pp

# 4. Удалить задачу
curl -X DELETE http://localhost:8000/tasks/$TASK_ID \
  -H "X-User-Id: 10"
```

## 🐛 Решение проблем

### Порт 8000 уже занят
```bash
# На macOS/Linux: найти процесс на порту
lsof -i :8000

# Убить процесс
kill -9 <PID>

# Или использовать другой порт
uvicorn app.main:app --port 8001
```

### Импорты не работают
```bash
# Убедитесь, что находитесь в корне проекта
cd /Users/ilgizkazakbaev/Desktop/ВУЗ/Технологии\ разработки\ серверных\ приложений/WORK5

# Проверьте, что PYTHONPATH содержит текущую директорию
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Тесты не запускаются
```bash
# Переустановите зависимости
rm -rf .venv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 🔧 Требуемые версии

- Python: 3.12+
- FastAPI: 0.104.1+
- Uvicorn: 0.24.0+
- Pydantic: 2.5.0+
- pytest: 7.4.3+
- httpx: 0.25.2+

## 📄 Лицензия

Учебный проект для дисциплины "Технологии разработки серверных приложений"

## 👤 Автор

Студент, IPTIP Institute

## 📞 Контактная информация

Преподаватель: Дворецкий Артур Геннадьевич

