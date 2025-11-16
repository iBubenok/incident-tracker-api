"""
Конфигурация и управление подключением к базе данных.

Обеспечивает создание асинхронной сессии SQLAlchemy и управление
жизненным циклом подключений.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from src.config import settings

# Базовый класс для ORM моделей
Base = declarative_base()

# Создание асинхронного engine
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Фабрика асинхронных сессий
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency для получения сессии базы данных.

    Используется в FastAPI endpoints для injection сессии.
    Автоматически закрывает сессию после завершения запроса.

    Yields:
        AsyncSession: Асинхронная сессия SQLAlchemy
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Context manager для ручного управления сессией.

    Используется в тестах и в случаях, когда нужен больший контроль
    над транзакциями.

    Yields:
        AsyncSession: Асинхронная сессия SQLAlchemy
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def check_database_connection() -> bool:
    """
    Проверить доступность базы данных.

    Используется в health check endpoint.

    Returns:
        bool: True если подключение успешно, False в противном случае
    """
    try:
        async with async_session_maker() as session:
            await session.execute("SELECT 1")
            return True
    except Exception:
        return False
