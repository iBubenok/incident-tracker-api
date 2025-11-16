"""
Доменные модели приложения.

Содержит бизнес-сущности, независимые от инфраструктуры.
"""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from src.domain.enums import IncidentSource, IncidentStatus


class Incident(BaseModel):
    """
    Доменная модель инцидента.

    Представляет бизнес-сущность инцидента без привязки к конкретному
    способу хранения данных.
    """

    id: UUID = Field(default_factory=uuid4, description="Уникальный идентификатор инцидента")
    description: str = Field(
        min_length=1, max_length=5000, description="Описание инцидента"
    )
    status: IncidentStatus = Field(
        default=IncidentStatus.NEW, description="Текущий статус инцидента"
    )
    source: IncidentSource = Field(description="Источник регистрации инцидента")
    created_at: datetime = Field(
        default_factory=datetime.utcnow, description="Время создания инцидента"
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow, description="Время последнего обновления"
    )

    class Config:
        """Конфигурация Pydantic модели."""

        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "description": "Сбой в работе платежной системы",
                "status": "new",
                "source": "monitoring",
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00",
            }
        }
