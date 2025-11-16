"""
Unit тесты для сервиса управления инцидентами.

Проверяет бизнес-логику без обращения к реальной базе данных.
"""

from typing import Optional
from unittest.mock import AsyncMock, MagicMock
from uuid import UUID, uuid4

import pytest

from src.domain.enums import IncidentSource, IncidentStatus
from src.domain.models import Incident
from src.domain.services.incident_service import IncidentService


@pytest.fixture
def mock_repository():
    """Мок репозитория для тестирования сервиса."""
    return AsyncMock()


@pytest.fixture
def incident_service(mock_repository):
    """Фикстура сервиса с мок-репозиторием."""
    return IncidentService(mock_repository)


class TestIncidentServiceCreate:
    """Тесты создания инцидента."""

    @pytest.mark.asyncio
    async def test_create_incident_success(self, incident_service, mock_repository):
        """Тест успешного создания инцидента."""
        # Arrange
        description = "Проблема с базой данных"
        source = IncidentSource.MONITORING
        expected_incident = Incident(
            description=description, source=source, status=IncidentStatus.NEW
        )
        mock_repository.create.return_value = expected_incident

        # Act
        result = await incident_service.create_incident(description, source)

        # Assert
        assert result.description == description
        assert result.source == source
        assert result.status == IncidentStatus.NEW
        mock_repository.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_incident_empty_description(self, incident_service):
        """Тест создания инцидента с пустым описанием."""
        # Arrange
        description = ""
        source = IncidentSource.OPERATOR

        # Act & Assert
        with pytest.raises(ValueError, match="Описание инцидента не может быть пустым"):
            await incident_service.create_incident(description, source)

    @pytest.mark.asyncio
    async def test_create_incident_whitespace_description(self, incident_service):
        """Тест создания инцидента с описанием из пробелов."""
        # Arrange
        description = "   "
        source = IncidentSource.OPERATOR

        # Act & Assert
        with pytest.raises(ValueError, match="Описание инцидента не может быть пустым"):
            await incident_service.create_incident(description, source)

    @pytest.mark.asyncio
    async def test_create_incident_strips_whitespace(
        self, incident_service, mock_repository
    ):
        """Тест что описание очищается от пробелов по краям."""
        # Arrange
        description = "  Проблема с сервером  "
        source = IncidentSource.PARTNER
        mock_repository.create.return_value = Incident(
            description=description.strip(), source=source
        )

        # Act
        result = await incident_service.create_incident(description, source)

        # Assert
        call_args = mock_repository.create.call_args[0][0]
        assert call_args.description == "Проблема с сервером"


class TestIncidentServiceGet:
    """Тесты получения инцидента."""

    @pytest.mark.asyncio
    async def test_get_incident_found(self, incident_service, mock_repository):
        """Тест получения существующего инцидента."""
        # Arrange
        incident_id = uuid4()
        expected_incident = Incident(
            id=incident_id,
            description="Тестовый инцидент",
            source=IncidentSource.MONITORING,
        )
        mock_repository.get_by_id.return_value = expected_incident

        # Act
        result = await incident_service.get_incident(incident_id)

        # Assert
        assert result is not None
        assert result.id == incident_id
        mock_repository.get_by_id.assert_called_once_with(incident_id)

    @pytest.mark.asyncio
    async def test_get_incident_not_found(self, incident_service, mock_repository):
        """Тест получения несуществующего инцидента."""
        # Arrange
        incident_id = uuid4()
        mock_repository.get_by_id.return_value = None

        # Act
        result = await incident_service.get_incident(incident_id)

        # Assert
        assert result is None
        mock_repository.get_by_id.assert_called_once_with(incident_id)


class TestIncidentServiceList:
    """Тесты получения списка инцидентов."""

    @pytest.mark.asyncio
    async def test_list_incidents_without_filter(self, incident_service, mock_repository):
        """Тест получения всех инцидентов без фильтра."""
        # Arrange
        expected_incidents = [
            Incident(description="Инцидент 1", source=IncidentSource.MONITORING),
            Incident(description="Инцидент 2", source=IncidentSource.OPERATOR),
        ]
        mock_repository.list_by_status.return_value = expected_incidents

        # Act
        result = await incident_service.list_incidents()

        # Assert
        assert len(result) == 2
        mock_repository.list_by_status.assert_called_once_with(None)

    @pytest.mark.asyncio
    async def test_list_incidents_with_status_filter(
        self, incident_service, mock_repository
    ):
        """Тест получения инцидентов с фильтром по статусу."""
        # Arrange
        status = IncidentStatus.IN_PROGRESS
        expected_incidents = [
            Incident(
                description="Инцидент в работе",
                source=IncidentSource.MONITORING,
                status=status,
            )
        ]
        mock_repository.list_by_status.return_value = expected_incidents

        # Act
        result = await incident_service.list_incidents(status=status)

        # Assert
        assert len(result) == 1
        assert result[0].status == status
        mock_repository.list_by_status.assert_called_once_with(status)


class TestIncidentServiceUpdateStatus:
    """Тесты обновления статуса инцидента."""

    @pytest.mark.asyncio
    async def test_update_status_success(self, incident_service, mock_repository):
        """Тест успешного обновления статуса."""
        # Arrange
        incident_id = uuid4()
        new_status = IncidentStatus.RESOLVED
        updated_incident = Incident(
            id=incident_id,
            description="Инцидент",
            source=IncidentSource.MONITORING,
            status=new_status,
        )
        mock_repository.update_status.return_value = updated_incident

        # Act
        result = await incident_service.update_incident_status(incident_id, new_status)

        # Assert
        assert result is not None
        assert result.status == new_status
        mock_repository.update_status.assert_called_once_with(incident_id, new_status)

    @pytest.mark.asyncio
    async def test_update_status_incident_not_found(
        self, incident_service, mock_repository
    ):
        """Тест обновления статуса несуществующего инцидента."""
        # Arrange
        incident_id = uuid4()
        new_status = IncidentStatus.CLOSED
        mock_repository.update_status.return_value = None

        # Act
        result = await incident_service.update_incident_status(incident_id, new_status)

        # Assert
        assert result is None
        mock_repository.update_status.assert_called_once_with(incident_id, new_status)
