"""
Pydantic схемы для API endpoints.

Определяет DTO (Data Transfer Objects) для запросов и ответов API.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from src.domain.enums import IncidentSource, IncidentStatus


class IncidentCreateRequest(BaseModel):
    """Схема запроса на создание инцидента."""

    description: str = Field(
        min_length=1, max_length=5000, description="Описание инцидента"
    )
    source: IncidentSource = Field(description="Источник регистрации инцидента")

    class Config:
        """Конфигурация схемы."""

        json_schema_extra = {
            "example": {
                "description": "Сбой в работе платежной системы",
                "source": "monitoring",
            }
        }


class IncidentStatusUpdateRequest(BaseModel):
    """Схема запроса на обновление статуса инцидента."""

    status: IncidentStatus = Field(description="Новый статус инцидента")

    class Config:
        """Конфигурация схемы."""

        json_schema_extra = {"example": {"status": "in_progress"}}


class IncidentResponse(BaseModel):
    """Схема ответа с данными инцидента."""

    id: UUID = Field(description="Уникальный идентификатор инцидента")
    description: str = Field(description="Описание инцидента")
    status: IncidentStatus = Field(description="Текущий статус")
    source: IncidentSource = Field(description="Источник регистрации")
    created_at: datetime = Field(description="Время создания")
    updated_at: datetime = Field(description="Время последнего обновления")

    class Config:
        """Конфигурация схемы."""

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


class IncidentListResponse(BaseModel):
    """Схема ответа со списком инцидентов."""

    incidents: list[IncidentResponse] = Field(description="Список инцидентов")
    total: int = Field(description="Общее количество инцидентов")

    class Config:
        """Конфигурация схемы."""

        json_schema_extra = {
            "example": {
                "incidents": [
                    {
                        "id": "123e4567-e89b-12d3-a456-426614174000",
                        "description": "Сбой в работе платежной системы",
                        "status": "new",
                        "source": "monitoring",
                        "created_at": "2024-01-15T10:30:00",
                        "updated_at": "2024-01-15T10:30:00",
                    }
                ],
                "total": 1,
            }
        }


class ErrorResponse(BaseModel):
    """Схема ответа с ошибкой."""

    detail: str = Field(description="Описание ошибки")

    class Config:
        """Конфигурация схемы."""

        json_schema_extra = {"example": {"detail": "Инцидент не найден"}}


class HealthCheckResponse(BaseModel):
    """Схема ответа health check endpoint."""

    status: str = Field(description="Статус приложения")
    database: str = Field(description="Статус подключения к БД")

    class Config:
        """Конфигурация схемы."""

        json_schema_extra = {"example": {"status": "healthy", "database": "connected"}}
