"""
Dependency Injection для FastAPI endpoints.

Предоставляет зависимости для инъекции в API handlers.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.repositories import IncidentRepository
from src.domain.services.incident_service import IncidentService
from src.infrastructure.database import get_db_session
from src.infrastructure.incident_repository import PostgresIncidentRepository


async def get_incident_repository(
    session: AsyncSession = ...,
) -> AsyncGenerator[IncidentRepository, None]:
    """
    Dependency для получения репозитория инцидентов.

    Args:
        session: Сессия БД (инжектится FastAPI)

    Yields:
        Репозиторий инцидентов
    """
    # Используем FastAPI Depends для инъекции сессии
    async for db_session in get_db_session():
        yield PostgresIncidentRepository(db_session)


async def get_incident_service(
    repository: IncidentRepository = ...,
) -> IncidentService:
    """
    Dependency для получения сервиса инцидентов.

    Args:
        repository: Репозиторий инцидентов (инжектится FastAPI)

    Returns:
        Сервис для работы с инцидентами
    """
    # Репозиторий будет инжектиться через Depends в routes
    return IncidentService(repository)
