"""
Конфигурация pytest и общие фикстуры для тестов.

Содержит fixtures, которые используются в unit и integration тестах.
"""

import asyncio
from typing import AsyncGenerator, Generator
from uuid import uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from src.infrastructure.database import Base, get_db_session
from src.main import app

# Тестовая база данных (в памяти SQLite для unit тестов)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """
    Фикстура для создания event loop на уровне сессии тестирования.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def async_engine():
    """
    Фикстура для создания тестового асинхронного engine.
    """
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture
async def async_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Фикстура для создания тестовой асинхронной сессии.
    """
    async_session_maker = sessionmaker(
        async_engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session_maker() as session:
        yield session


@pytest.fixture
async def client(async_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Фикстура для создания тестового HTTP клиента.

    Args:
        async_session: Тестовая сессия БД

    Yields:
        Асинхронный HTTP клиент для тестирования API
    """

    async def override_get_db():
        yield async_session

    app.dependency_overrides[get_db_session] = override_get_db

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sample_incident_data() -> dict:
    """
    Фикстура с примером данных для создания инцидента.

    Returns:
        Словарь с данными инцидента
    """
    return {"description": "Тестовый инцидент", "source": "monitoring"}


@pytest.fixture
def sample_incident_id() -> str:
    """
    Фикстура с примером UUID инцидента.

    Returns:
        Строковое представление UUID
    """
    return str(uuid4())
