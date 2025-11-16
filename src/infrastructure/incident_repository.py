"""
Реализация репозитория для работы с инцидентами.

Конкретная имплементация IncidentRepository для PostgreSQL через SQLAlchemy.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.enums import IncidentStatus
from src.domain.models import Incident
from src.domain.repositories import IncidentRepository
from src.infrastructure.orm_models import IncidentORM


class PostgresIncidentRepository(IncidentRepository):
    """
    Репозиторий для работы с инцидентами через PostgreSQL.

    Реализует паттерн Repository, инкапсулируя логику работы с базой данных.
    """

    def __init__(self, session: AsyncSession) -> None:
        """
        Инициализация репозитория.

        Args:
            session: Асинхронная сессия SQLAlchemy
        """
        self._session = session

    async def create(self, incident: Incident) -> Incident:
        """
        Создать новый инцидент в базе данных.

        Args:
            incident: Доменная модель инцидента

        Returns:
            Созданный инцидент с актуальными данными из БД
        """
        orm_incident = IncidentORM(
            id=incident.id,
            description=incident.description,
            status=incident.status,
            source=incident.source,
            created_at=incident.created_at,
            updated_at=incident.updated_at,
        )

        self._session.add(orm_incident)
        await self._session.flush()
        await self._session.refresh(orm_incident)

        return self._orm_to_domain(orm_incident)

    async def get_by_id(self, incident_id: UUID) -> Optional[Incident]:
        """
        Получить инцидент по его идентификатору.

        Args:
            incident_id: UUID инцидента

        Returns:
            Доменная модель инцидента или None
        """
        stmt = select(IncidentORM).where(IncidentORM.id == incident_id)
        result = await self._session.execute(stmt)
        orm_incident = result.scalar_one_or_none()

        if orm_incident is None:
            return None

        return self._orm_to_domain(orm_incident)

    async def list_by_status(
        self, status: Optional[IncidentStatus] = None
    ) -> list[Incident]:
        """
        Получить список инцидентов с опциональной фильтрацией по статусу.

        Args:
            status: Статус для фильтрации (если None, возвращаются все)

        Returns:
            Список доменных моделей инцидентов
        """
        stmt = select(IncidentORM).order_by(IncidentORM.created_at.desc())

        if status is not None:
            stmt = stmt.where(IncidentORM.status == status)

        result = await self._session.execute(stmt)
        orm_incidents = result.scalars().all()

        return [self._orm_to_domain(orm_incident) for orm_incident in orm_incidents]

    async def update_status(
        self, incident_id: UUID, new_status: IncidentStatus
    ) -> Optional[Incident]:
        """
        Обновить статус инцидента.

        Args:
            incident_id: UUID инцидента
            new_status: Новый статус

        Returns:
            Обновленная доменная модель или None если не найден
        """
        stmt = select(IncidentORM).where(IncidentORM.id == incident_id)
        result = await self._session.execute(stmt)
        orm_incident = result.scalar_one_or_none()

        if orm_incident is None:
            return None

        orm_incident.status = new_status
        orm_incident.updated_at = datetime.utcnow()

        await self._session.flush()
        await self._session.refresh(orm_incident)

        return self._orm_to_domain(orm_incident)

    @staticmethod
    def _orm_to_domain(orm_incident: IncidentORM) -> Incident:
        """
        Преобразовать ORM модель в доменную модель.

        Args:
            orm_incident: ORM модель из базы данных

        Returns:
            Доменная модель инцидента
        """
        return Incident(
            id=orm_incident.id,
            description=orm_incident.description,
            status=orm_incident.status,
            source=orm_incident.source,
            created_at=orm_incident.created_at,
            updated_at=orm_incident.updated_at,
        )
