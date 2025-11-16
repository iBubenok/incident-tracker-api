"""
Сервисный слой для работы с инцидентами.

Содержит бизнес-логику приложения, не зависящую от деталей
инфраструктуры или API.
"""

from typing import Optional
from uuid import UUID

from src.domain.enums import IncidentSource, IncidentStatus
from src.domain.models import Incident
from src.domain.repositories import IncidentRepository


class IncidentService:
    """
    Сервис для управления инцидентами.

    Реализует бизнес-логику работы с инцидентами, используя
    паттерн Service Layer для изоляции от деталей реализации.
    """

    def __init__(self, repository: IncidentRepository) -> None:
        """
        Инициализация сервиса.

        Args:
            repository: Репозиторий для работы с инцидентами
        """
        self._repository = repository

    async def create_incident(
        self, description: str, source: IncidentSource
    ) -> Incident:
        """
        Создать новый инцидент.

        Бизнес-правила:
        - Все новые инциденты создаются со статусом NEW
        - Описание обязательно и не может быть пустым

        Args:
            description: Описание инцидента
            source: Источник регистрации

        Returns:
            Созданный инцидент

        Raises:
            ValueError: Если описание пустое
        """
        if not description or not description.strip():
            raise ValueError("Описание инцидента не может быть пустым")

        incident = Incident(
            description=description.strip(), source=source, status=IncidentStatus.NEW
        )

        return await self._repository.create(incident)

    async def get_incident(self, incident_id: UUID) -> Optional[Incident]:
        """
        Получить инцидент по идентификатору.

        Args:
            incident_id: UUID инцидента

        Returns:
            Инцидент или None если не найден
        """
        return await self._repository.get_by_id(incident_id)

    async def list_incidents(
        self, status: Optional[IncidentStatus] = None
    ) -> list[Incident]:
        """
        Получить список инцидентов с фильтрацией.

        Args:
            status: Опциональный фильтр по статусу

        Returns:
            Список инцидентов
        """
        return await self._repository.list_by_status(status)

    async def update_incident_status(
        self, incident_id: UUID, new_status: IncidentStatus
    ) -> Optional[Incident]:
        """
        Обновить статус инцидента.

        Бизнес-правила:
        - Можно переводить в любой статус (гибкая система)
        - При изменении статуса обновляется updated_at

        Args:
            incident_id: UUID инцидента
            new_status: Новый статус

        Returns:
            Обновленный инцидент или None если не найден
        """
        return await self._repository.update_status(incident_id, new_status)
