"""
ORM модели для SQLAlchemy.

Определяет схему базы данных и маппинг на таблицы PostgreSQL.
"""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import Column, DateTime, Enum, String, Text
from sqlalchemy.dialects.postgresql import UUID

from src.domain.enums import IncidentSource, IncidentStatus
from src.infrastructure.database import Base


class IncidentORM(Base):
    """
    ORM модель инцидента для SQLAlchemy.

    Таблица хранит информацию об инцидентах в PostgreSQL.
    """

    __tablename__ = "incidents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(
        Enum(IncidentStatus, name="incident_status"),
        nullable=False,
        default=IncidentStatus.NEW,
    )
    source = Column(Enum(IncidentSource, name="incident_source"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    def __repr__(self) -> str:
        """Строковое представление для отладки."""
        return f"<Incident(id={self.id}, status={self.status}, source={self.source})>"
