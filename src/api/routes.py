"""
API endpoints для работы с инцидентами.

Определяет HTTP маршруты и обработчики запросов.
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas import (
    ErrorResponse,
    IncidentCreateRequest,
    IncidentListResponse,
    IncidentResponse,
    IncidentStatusUpdateRequest,
)
from src.domain.enums import IncidentStatus
from src.domain.services.incident_service import IncidentService
from src.infrastructure.database import get_db_session
from src.infrastructure.incident_repository import PostgresIncidentRepository

router = APIRouter(prefix="/incidents", tags=["incidents"])


def get_incident_service(session: AsyncSession = Depends(get_db_session)) -> IncidentService:
    """
    Dependency для получения сервиса инцидентов.

    Args:
        session: Сессия БД из dependency

    Returns:
        Настроенный сервис для работы с инцидентами
    """
    repository = PostgresIncidentRepository(session)
    return IncidentService(repository)


@router.post(
    "",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать инцидент",
    description="Создает новый инцидент в системе",
    responses={
        201: {"description": "Инцидент успешно создан"},
        422: {"model": ErrorResponse, "description": "Ошибка валидации данных"},
    },
)
async def create_incident(
    request: IncidentCreateRequest,
    service: IncidentService = Depends(get_incident_service),
) -> IncidentResponse:
    """
    Создать новый инцидент.

    Args:
        request: Данные для создания инцидента
        service: Сервис инцидентов (инжектится)

    Returns:
        Созданный инцидент

    Raises:
        HTTPException: При ошибке валидации
    """
    try:
        incident = await service.create_incident(
            description=request.description, source=request.source
        )
        return IncidentResponse.model_validate(incident)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.get(
    "",
    response_model=IncidentListResponse,
    summary="Получить список инцидентов",
    description="Возвращает список инцидентов с опциональной фильтрацией по статусу",
    responses={
        200: {"description": "Список инцидентов"},
    },
)
async def list_incidents(
    status_filter: Optional[IncidentStatus] = Query(
        None, alias="status", description="Фильтр по статусу"
    ),
    service: IncidentService = Depends(get_incident_service),
) -> IncidentListResponse:
    """
    Получить список инцидентов.

    Args:
        status_filter: Опциональный фильтр по статусу
        service: Сервис инцидентов (инжектится)

    Returns:
        Список инцидентов с метаданными
    """
    incidents = await service.list_incidents(status=status_filter)
    return IncidentListResponse(
        incidents=[IncidentResponse.model_validate(inc) for inc in incidents],
        total=len(incidents),
    )


@router.get(
    "/{incident_id}",
    response_model=IncidentResponse,
    summary="Получить инцидент по ID",
    description="Возвращает конкретный инцидент по его идентификатору",
    responses={
        200: {"description": "Данные инцидента"},
        404: {"model": ErrorResponse, "description": "Инцидент не найден"},
    },
)
async def get_incident(
    incident_id: UUID,
    service: IncidentService = Depends(get_incident_service),
) -> IncidentResponse:
    """
    Получить инцидент по идентификатору.

    Args:
        incident_id: UUID инцидента
        service: Сервис инцидентов (инжектится)

    Returns:
        Данные инцидента

    Raises:
        HTTPException: Если инцидент не найден
    """
    incident = await service.get_incident(incident_id)
    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Инцидент с ID {incident_id} не найден",
        )
    return IncidentResponse.model_validate(incident)


@router.patch(
    "/{incident_id}/status",
    response_model=IncidentResponse,
    summary="Обновить статус инцидента",
    description="Обновляет статус существующего инцидента",
    responses={
        200: {"description": "Статус успешно обновлен"},
        404: {"model": ErrorResponse, "description": "Инцидент не найден"},
        422: {"model": ErrorResponse, "description": "Ошибка валидации данных"},
    },
)
async def update_incident_status(
    incident_id: UUID,
    request: IncidentStatusUpdateRequest,
    service: IncidentService = Depends(get_incident_service),
) -> IncidentResponse:
    """
    Обновить статус инцидента.

    Args:
        incident_id: UUID инцидента
        request: Новый статус
        service: Сервис инцидентов (инжектится)

    Returns:
        Обновленный инцидент

    Raises:
        HTTPException: Если инцидент не найден
    """
    incident = await service.update_incident_status(incident_id, request.status)
    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Инцидент с ID {incident_id} не найден",
        )
    return IncidentResponse.model_validate(incident)
