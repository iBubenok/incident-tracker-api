"""
Абстрактные интерфейсы репозиториев.

Определяет контракты для работы с хранилищем данных,
независимые от конкретной реализации (PostgreSQL, MongoDB и т.д.).
"""

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from src.domain.enums import IncidentStatus
from src.domain.models import Incident


class IncidentRepository(ABC):
    """
    Абстрактный репозиторий для работы с инцидентами.

    Реализует паттерн Repository для изоляции доменной логики
    от деталей персистентности данных.
    """

    @abstractmethod
    async def create(self, incident: Incident) -> Incident:
        """
        Создать новый инцидент.

        Args:
            incident: Данные нового инцидента

        Returns:
            Созданный инцидент с заполненными системными полями
        """
        pass

    @abstractmethod
    async def get_by_id(self, incident_id: UUID) -> Optional[Incident]:
        """
        Получить инцидент по идентификатору.

        Args:
            incident_id: UUID инцидента

        Returns:
            Инцидент или None, если не найден
        """
        pass

    @abstractmethod
    async def list_by_status(
        self, status: Optional[IncidentStatus] = None
    ) -> list[Incident]:
        """
        Получить список инцидентов с фильтрацией по статусу.

        Args:
            status: Статус для фильтрации (если None, возвращаются все инциденты)

        Returns:
            Список инцидентов
        """
        pass

    @abstractmethod
    async def update_status(
        self, incident_id: UUID, new_status: IncidentStatus
    ) -> Optional[Incident]:
        """
        Обновить статус инцидента.

        Args:
            incident_id: UUID инцидента
            new_status: Новый статус

        Returns:
            Обновленный инцидент или None, если не найден
        """
        pass
