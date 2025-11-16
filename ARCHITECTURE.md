# Архитектура проекта

## Обзор

Incident Tracker API построен с применением принципов **Clean Architecture** (Чистая Архитектура) и паттернов проектирования уровня Enterprise. Проект демонстрирует современные подходы к разработке на Python с акцентом на поддерживаемость, тестируемость и масштабируемость.

## Принципы проектирования

### 1. Разделение ответственности (Separation of Concerns)

Приложение разделено на три независимых слоя:

```
┌─────────────────────────────────────────┐
│         API Layer (Presentation)         │
│  ├─ FastAPI routes                      │
│  ├─ Pydantic schemas (DTO)              │
│  └─ Dependencies                         │
└─────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────┐
│          Domain Layer (Business)         │
│  ├─ Domain models                        │
│  ├─ Business services                    │
│  ├─ Repository interfaces                │
│  └─ Domain enums                         │
└─────────────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────┐
│    Infrastructure Layer (Technical)      │
│  ├─ Database connections                 │
│  ├─ Repository implementations           │
│  ├─ ORM models                           │
│  └─ External integrations                │
└─────────────────────────────────────────┘
```

### 2. Dependency Inversion Principle

Domain layer определяет интерфейсы (абстракции), а Infrastructure layer предоставляет конкретные реализации. Это позволяет легко менять технологии без изменения бизнес-логики.

### 3. Asynchronous Programming

Полная поддержка async/await на всех уровнях:
- Асинхронные HTTP handlers (FastAPI)
- Асинхронные сервисы
- Асинхронная работа с БД (SQLAlchemy 2.0 async)

## Структура слоев

### API Layer (`src/api/`)

**Ответственность:** Обработка HTTP запросов и формирование ответов

**Компоненты:**
- `routes.py` - HTTP endpoints и обработчики
- `schemas.py` - Pydantic модели для валидации запросов/ответов (DTO)
- `dependencies.py` - FastAPI dependencies для DI

**Особенности:**
- Использует FastAPI для автогенерации OpenAPI документации
- Валидация данных через Pydantic
- Dependency Injection для получения сервисов
- Обработка HTTP кодов и ошибок

### Domain Layer (`src/domain/`)

**Ответственность:** Бизнес-логика, независимая от технических деталей

**Компоненты:**
- `models.py` - Доменные модели (Pydantic)
- `enums.py` - Перечисления бизнес-сущностей
- `repositories.py` - Абстрактные интерфейсы репозиториев
- `services/` - Бизнес-сервисы

**Особенности:**
- Не зависит от внешних библиотек (кроме Pydantic)
- Содержит только бизнес-правила
- Определяет интерфейсы для инфраструктуры
- Легко тестируется (unit tests с моками)

### Infrastructure Layer (`src/infrastructure/`)

**Ответственность:** Технические детали реализации

**Компоненты:**
- `database.py` - Настройка подключения к БД
- `orm_models.py` - SQLAlchemy ORM модели
- `incident_repository.py` - Реализация репозитория

**Особенности:**
- Реализует интерфейсы из Domain layer
- Содержит технические детали (SQL, HTTP клиенты и т.д.)
- Легко заменяется (можно переключиться с PostgreSQL на MongoDB)

## Ключевые паттерны

### 1. Repository Pattern

Абстрагирует логику доступа к данным от бизнес-логики.

```python
# Интерфейс (domain/repositories.py)
class IncidentRepository(ABC):
    async def create(self, incident: Incident) -> Incident:
        pass

# Реализация (infrastructure/incident_repository.py)
class PostgresIncidentRepository(IncidentRepository):
    async def create(self, incident: Incident) -> Incident:
        # Реальная работа с БД
        ...
```

**Преимущества:**
- Бизнес-логика не зависит от БД
- Легко тестировать с моками
- Можно менять БД без изменения сервисов

### 2. Service Layer Pattern

Инкапсулирует бизнес-логику в сервисы.

```python
class IncidentService:
    def __init__(self, repository: IncidentRepository):
        self._repository = repository

    async def create_incident(self, description: str, source: IncidentSource):
        # Бизнес-правила
        if not description.strip():
            raise ValueError("Описание не может быть пустым")
        # Создание через репозиторий
        return await self._repository.create(...)
```

**Преимущества:**
- Централизованная бизнес-логика
- Переиспользуемый код
- Проще тестировать

### 3. Dependency Injection

FastAPI автоматически инжектит зависимости.

```python
def get_incident_service(
    session: AsyncSession = Depends(get_db_session)
) -> IncidentService:
    repository = PostgresIncidentRepository(session)
    return IncidentService(repository)

@router.post("/incidents")
async def create_incident(
    service: IncidentService = Depends(get_incident_service)
):
    ...
```

**Преимущества:**
- Слабая связанность компонентов
- Легко подменять зависимости в тестах
- Удобное управление жизненным циклом

## Выбор технологий

### FastAPI
**Почему выбран:**
- Нативная поддержка async/await
- Автогенерация OpenAPI документации
- Встроенная валидация через Pydantic
- Высокая производительность (Starlette + Uvicorn)
- Type hints everywhere

### SQLAlchemy 2.0 Async
**Почему выбран:**
- Полноценная async поддержка
- Мощный ORM с type hints
- Гибкость в написании запросов
- Поддержка миграций через Alembic

### PostgreSQL
**Почему выбран:**
- Надежность и ACID транзакции
- Поддержка ENUM типов
- Отличная производительность
- Богатая экосистема

### Pydantic
**Почему выбран:**
- Строгая валидация данных
- Type safety
- Автогенерация JSON Schema
- Сериализация/десериализация

### Pytest + AsyncIO
**Почему выбран:**
- Поддержка async тестов
- Fixtures для переиспользования
- Мощные assertion
- Coverage reporting

## База данных

### Схема

```sql
CREATE TYPE incident_status AS ENUM (
    'new', 'in_progress', 'resolved', 'closed'
);

CREATE TYPE incident_source AS ENUM (
    'operator', 'monitoring', 'partner'
);

CREATE TABLE incidents (
    id UUID PRIMARY KEY,
    description TEXT NOT NULL,
    status incident_status NOT NULL DEFAULT 'new',
    source incident_source NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_incidents_status ON incidents(status);
CREATE INDEX ix_incidents_created_at ON incidents(created_at);
CREATE INDEX ix_incidents_source ON incidents(source);
```

### Индексы

1. **status** - для фильтрации по статусу (частый запрос)
2. **created_at** - для сортировки по времени
3. **source** - для аналитики по источникам

### Миграции

Используется Alembic для версионирования схемы:
- Автоматическая генерация миграций из ORM моделей
- Поддержка upgrade/downgrade
- История изменений схемы

## Тестирование

### Стратегия тестирования

```
┌─────────────────────────────────────────┐
│          Integration Tests               │
│  (API endpoints + DB)                    │
│  Покрытие: ~40%                         │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│            Unit Tests                    │
│  (Business logic with mocks)             │
│  Покрытие: ~60%                         │
└─────────────────────────────────────────┘
```

### Unit Tests
- Тестируют бизнес-логику изолированно
- Используют моки для репозиториев
- Быстрые (нет обращений к БД)
- Фокус на граничных случаях

### Integration Tests
- Тестируют API endpoints с реальной БД (SQLite in-memory)
- Проверяют полный flow от HTTP до БД
- Валидация корректности HTTP кодов
- Тестирование сериализации

## Обработка ошибок

### Уровни обработки

1. **Валидация данных** - Pydantic (422 Unprocessable Entity)
2. **Бизнес-логика** - Сервисы выбрасывают ValueError
3. **Отсутствие данных** - 404 Not Found
4. **Внутренние ошибки** - 500 Internal Server Error + логирование

### Логирование

Используется structlog для структурированного логирования:
```python
logger.info("incident_created", incident_id=str(id), source=source)
```

**Преимущества:**
- Легко парсить логи
- Удобно для мониторинга
- Содержит контекст

## Конфигурация

### Environment Variables

Все настройки через переменные окружения (12-factor app):
- `DATABASE_URL` - подключение к БД
- `LOG_LEVEL` - уровень логирования
- `DEBUG` - режим отладки

### Pydantic Settings

```python
class Settings(BaseSettings):
    database_url: str
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
```

**Преимущества:**
- Валидация конфигурации при старте
- Type safety
- Документирование настроек

## Docker & Production

### Multi-stage Build

```dockerfile
# Stage 1: Builder
FROM python:3.11-slim as builder
# Установка зависимостей

# Stage 2: Runtime
FROM python:3.11-slim
# Только runtime зависимости
# Non-root user
```

**Преимущества:**
- Меньший размер образа
- Безопасность (non-root user)
- Оптимизация слоев

### Docker Compose

Оркестрация нескольких сервисов:
- PostgreSQL с health check
- Application с автоматическими миграциями
- Volumes для персистентности данных

### Production Checklist

- [x] Graceful shutdown
- [x] Health check endpoint
- [x] Structured logging
- [x] Connection pooling
- [x] Индексы в БД
- [x] Input validation
- [x] Error handling
- [x] Type hints
- [x] Tests (>80% coverage)

## Масштабируемость

### Горизонтальное масштабирование

Приложение stateless, можно запустить несколько инстансов:
- Load balancer перед приложением
- Shared PostgreSQL
- Connection pooling в каждом инстансе

### Вертикальное масштабирование

- Connection pool size можно увеличить
- Async позволяет обрабатывать больше запросов
- Индексы оптимизируют запросы

### Потенциальные узкие места

1. **База данных** - при росте можно добавить:
   - Read replicas
   - Партиционирование таблиц
   - Кэширование (Redis)

2. **API** - можно добавить:
   - Rate limiting
   - Request caching
   - CDN для статики

## Потенциальные улучшения

### Краткосрочные
- [ ] Добавить пагинацию для списка инцидентов
- [ ] Реализовать soft delete вместо hard delete
- [ ] Добавить поиск по описанию (full-text search)
- [ ] Метрики (Prometheus)

### Среднесрочные
- [ ] Аутентификация и авторизация (JWT)
- [ ] WebSocket для real-time уведомлений
- [ ] Audit log для отслеживания изменений
- [ ] Интеграция с внешними системами мониторинга

### Долгосрочные
- [ ] Event sourcing для истории изменений
- [ ] CQRS для разделения чтения и записи
- [ ] Микросервисная архитектура
- [ ] Kubernetes deployment

## Заключение

Архитектура проекта обеспечивает:
- **Поддерживаемость** - чистое разделение на слои
- **Тестируемость** - легко писать unit и integration тесты
- **Масштабируемость** - stateless design, async
- **Расширяемость** - новые фичи добавляются без переписывания кода
- **Производительность** - async/await, connection pooling, индексы

Проект демонстрирует enterprise-уровень разработки с применением лучших практик и паттернов проектирования.
