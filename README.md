# Incident Tracker API

Современный асинхронный API-сервис для учёта инцидентов, построенный на FastAPI и PostgreSQL с применением принципов чистой архитектуры.

## Возможности

- **Создание инцидентов** - регистрация новых инцидентов из различных источников
- **Отслеживание статусов** - управление жизненным циклом инцидента
- **Фильтрация и поиск** - гибкие возможности фильтрации списка инцидентов
- **REST API** - стандартный RESTful интерфейс с полной документацией
- **Асинхронность** - высокая производительность благодаря async/await
- **Типизация** - полная type safety с помощью Pydantic и mypy

## Технологический стек

- **Python 3.11+** - современный Python с типизацией
- **FastAPI** - async веб-фреймворк с автодокументацией
- **PostgreSQL 15** - надежная реляционная БД
- **SQLAlchemy 2.0** - async ORM
- **Alembic** - миграции базы данных
- **Pydantic** - валидация данных
- **Pytest** - тестирование
- **Docker** - контейнеризация

## Быстрый старт

### Требования

- Docker и Docker Compose
- Python 3.11+ (для локальной разработки)
- Make (опционально, для удобства)

### Запуск через Docker Compose

```bash
# Клонировать репозиторий
git clone <repository-url>
cd incident-tracker

# Скопировать пример конфигурации
cp .env.example .env

# Запустить сервисы
docker-compose up --build

# Приложение доступно на http://localhost:8000
# Swagger UI: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

### Локальная разработка

```bash
# Создать виртуальное окружение
python3.11 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установить зависимости
pip install -r requirements.txt

# Запустить PostgreSQL (через Docker)
docker-compose up -d postgres

# Применить миграции
alembic upgrade head

# Запустить приложение
uvicorn src.main:app --reload

# Или использовать Makefile
make run
```

## API Endpoints

### Health Check

```bash
GET /health
```

Проверка состояния сервиса и подключения к БД.

**Пример ответа:**
```json
{
  "status": "healthy",
  "database": "connected"
}
```

### Создать инцидент

```bash
POST /api/v1/incidents
```

**Тело запроса:**
```json
{
  "description": "Сбой в работе платежной системы",
  "source": "monitoring"
}
```

**Ответ (201 Created):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "description": "Сбой в работе платежной системы",
  "status": "new",
  "source": "monitoring",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Получить список инцидентов

```bash
GET /api/v1/incidents
GET /api/v1/incidents?status=new
```

**Параметры:**
- `status` (optional) - фильтр по статусу: `new`, `in_progress`, `resolved`, `closed`

**Ответ (200 OK):**
```json
{
  "incidents": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "description": "Сбой в работе платежной системы",
      "status": "new",
      "source": "monitoring",
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T10:30:00"
    }
  ],
  "total": 1
}
```

### Получить инцидент по ID

```bash
GET /api/v1/incidents/{incident_id}
```

**Ответ (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "description": "Сбой в работе платежной системы",
  "status": "new",
  "source": "monitoring",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Обновить статус инцидента

```bash
PATCH /api/v1/incidents/{incident_id}/status
```

**Тело запроса:**
```json
{
  "status": "in_progress"
}
```

**Ответ (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "description": "Сбой в работе платежной системы",
  "status": "in_progress",
  "source": "monitoring",
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:35:00"
}
```

## Примеры использования

### cURL

```bash
# Создать инцидент
curl -X POST http://localhost:8000/api/v1/incidents \
  -H "Content-Type: application/json" \
  -d '{"description": "Проблема с БД", "source": "monitoring"}'

# Получить список
curl http://localhost:8000/api/v1/incidents

# Фильтрация по статусу
curl http://localhost:8000/api/v1/incidents?status=new

# Обновить статус
curl -X PATCH http://localhost:8000/api/v1/incidents/{id}/status \
  -H "Content-Type: application/json" \
  -d '{"status": "resolved"}'
```

### Python

```python
import httpx

async def create_incident():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/incidents",
            json={
                "description": "Проблема с сервером",
                "source": "operator"
            }
        )
        return response.json()
```

### HTTPie

```bash
# Создать инцидент
http POST localhost:8000/api/v1/incidents \
  description="Проблема с API" source=monitoring

# Получить список
http GET localhost:8000/api/v1/incidents status==new

# Обновить статус
http PATCH localhost:8000/api/v1/incidents/{id}/status status=closed
```

## Разработка

### Тестирование

```bash
# Все тесты
make test

# Unit тесты
make test-unit

# Integration тесты
make test-integration

# Покрытие
make coverage
```

### Качество кода

```bash
# Линтинг
make lint

# Форматирование
make format

# Или вручную
ruff check src tests
mypy src
black src tests
isort src tests
```

### Миграции

```bash
# Применить миграции
make migrate
# или
alembic upgrade head

# Создать новую миграцию
alembic revision --autogenerate -m "description"

# Откатить миграцию
alembic downgrade -1
```

## Структура проекта

```
repo/
├── src/                      # Исходный код приложения
│   ├── api/                  # API layer (endpoints, schemas)
│   ├── domain/               # Domain layer (models, services)
│   │   └── services/         # Бизнес-логика
│   ├── infrastructure/       # Infrastructure layer (database, repositories)
│   ├── config.py             # Конфигурация
│   └── main.py               # Точка входа
├── tests/                    # Тесты
│   ├── unit/                 # Unit тесты
│   └── integration/          # Integration тесты
├── alembic/                  # Миграции БД
├── docker-compose.yml        # Docker конфигурация
├── Dockerfile                # Multi-stage build
├── pyproject.toml            # Конфигурация проекта
├── requirements.txt          # Зависимости
└── Makefile                  # Команды для разработки
```

## Конфигурация

Приложение настраивается через переменные окружения (файл `.env`):

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/db
DATABASE_URL_SYNC=postgresql://user:pass@localhost:5432/db

# Application
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=false
LOG_LEVEL=INFO
```

## Производительность

- Асинхронная обработка запросов
- Connection pooling для БД
- Индексы на критичных полях
- Graceful shutdown
- Health checks для мониторинга

## Безопасность

- Валидация всех входных данных
- Защита от SQL injection (через ORM)
- Non-root пользователь в Docker
- Структурированное логирование
- Обработка ошибок

## Лицензия

MIT License

## Автор

**Yan Bubenok**
- Email: yan@bubenok.com
- Telegram: @iBubenok
- GitHub: iBubenok
