"""
Integration тесты для API endpoints.

Проверяет работу API endpoints с реальной базой данных (SQLite in-memory).
"""

import pytest
from httpx import AsyncClient


class TestHealthCheck:
    """Тесты health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        """Тест health check endpoint."""
        # Act
        response = await client.get("/health")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "database" in data


class TestCreateIncident:
    """Тесты создания инцидента."""

    @pytest.mark.asyncio
    async def test_create_incident_success(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест успешного создания инцидента."""
        # Act
        response = await client.post("/api/v1/incidents", json=sample_incident_data)

        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["description"] == sample_incident_data["description"]
        assert data["source"] == sample_incident_data["source"]
        assert data["status"] == "new"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    @pytest.mark.asyncio
    async def test_create_incident_empty_description(self, client: AsyncClient):
        """Тест создания инцидента с пустым описанием."""
        # Arrange
        invalid_data = {"description": "", "source": "monitoring"}

        # Act
        response = await client.post("/api/v1/incidents", json=invalid_data)

        # Assert
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_incident_invalid_source(self, client: AsyncClient):
        """Тест создания инцидента с неверным источником."""
        # Arrange
        invalid_data = {"description": "Тест", "source": "invalid_source"}

        # Act
        response = await client.post("/api/v1/incidents", json=invalid_data)

        # Assert
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_create_incident_missing_fields(self, client: AsyncClient):
        """Тест создания инцидента без обязательных полей."""
        # Arrange
        invalid_data = {"description": "Только описание"}

        # Act
        response = await client.post("/api/v1/incidents", json=invalid_data)

        # Assert
        assert response.status_code == 422


class TestListIncidents:
    """Тесты получения списка инцидентов."""

    @pytest.mark.asyncio
    async def test_list_incidents_empty(self, client: AsyncClient):
        """Тест получения пустого списка инцидентов."""
        # Act
        response = await client.get("/api/v1/incidents")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["incidents"] == []
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_list_incidents_with_data(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест получения списка инцидентов с данными."""
        # Arrange - создаем несколько инцидентов
        await client.post("/api/v1/incidents", json=sample_incident_data)
        await client.post(
            "/api/v1/incidents",
            json={"description": "Второй инцидент", "source": "operator"},
        )

        # Act
        response = await client.get("/api/v1/incidents")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert len(data["incidents"]) == 2
        assert data["total"] == 2

    @pytest.mark.asyncio
    async def test_list_incidents_filter_by_status(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест фильтрации инцидентов по статусу."""
        # Arrange - создаем инцидент
        create_response = await client.post("/api/v1/incidents", json=sample_incident_data)
        incident_id = create_response.json()["id"]

        # Обновляем статус
        await client.patch(
            f"/api/v1/incidents/{incident_id}/status", json={"status": "in_progress"}
        )

        # Act - получаем только инциденты со статусом in_progress
        response = await client.get("/api/v1/incidents?status=in_progress")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert len(data["incidents"]) == 1
        assert data["incidents"][0]["status"] == "in_progress"

    @pytest.mark.asyncio
    async def test_list_incidents_invalid_status_filter(self, client: AsyncClient):
        """Тест фильтрации по невалидному статусу."""
        # Act
        response = await client.get("/api/v1/incidents?status=invalid_status")

        # Assert
        assert response.status_code == 422


class TestGetIncidentById:
    """Тесты получения инцидента по ID."""

    @pytest.mark.asyncio
    async def test_get_incident_success(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест успешного получения инцидента по ID."""
        # Arrange - создаем инцидент
        create_response = await client.post("/api/v1/incidents", json=sample_incident_data)
        incident_id = create_response.json()["id"]

        # Act
        response = await client.get(f"/api/v1/incidents/{incident_id}")

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == incident_id
        assert data["description"] == sample_incident_data["description"]

    @pytest.mark.asyncio
    async def test_get_incident_not_found(self, client: AsyncClient, sample_incident_id):
        """Тест получения несуществующего инцидента."""
        # Act
        response = await client.get(f"/api/v1/incidents/{sample_incident_id}")

        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "не найден" in data["detail"]

    @pytest.mark.asyncio
    async def test_get_incident_invalid_uuid(self, client: AsyncClient):
        """Тест получения инцидента с невалидным UUID."""
        # Act
        response = await client.get("/api/v1/incidents/invalid-uuid")

        # Assert
        assert response.status_code == 422


class TestUpdateIncidentStatus:
    """Тесты обновления статуса инцидента."""

    @pytest.mark.asyncio
    async def test_update_status_success(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест успешного обновления статуса."""
        # Arrange - создаем инцидент
        create_response = await client.post("/api/v1/incidents", json=sample_incident_data)
        incident_id = create_response.json()["id"]

        # Act
        response = await client.patch(
            f"/api/v1/incidents/{incident_id}/status", json={"status": "resolved"}
        )

        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "resolved"
        assert data["id"] == incident_id

    @pytest.mark.asyncio
    async def test_update_status_not_found(self, client: AsyncClient, sample_incident_id):
        """Тест обновления статуса несуществующего инцидента."""
        # Act
        response = await client.patch(
            f"/api/v1/incidents/{sample_incident_id}/status",
            json={"status": "closed"},
        )

        # Assert
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_status_invalid_status(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест обновления на невалидный статус."""
        # Arrange - создаем инцидент
        create_response = await client.post("/api/v1/incidents", json=sample_incident_data)
        incident_id = create_response.json()["id"]

        # Act
        response = await client.patch(
            f"/api/v1/incidents/{incident_id}/status",
            json={"status": "invalid_status"},
        )

        # Assert
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_status_all_transitions(
        self, client: AsyncClient, sample_incident_data
    ):
        """Тест всех возможных переходов статуса."""
        # Arrange - создаем инцидент
        create_response = await client.post("/api/v1/incidents", json=sample_incident_data)
        incident_id = create_response.json()["id"]

        statuses = ["in_progress", "resolved", "closed"]

        # Act & Assert - проверяем каждый переход
        for status in statuses:
            response = await client.patch(
                f"/api/v1/incidents/{incident_id}/status", json={"status": status}
            )
            assert response.status_code == 200
            assert response.json()["status"] == status
