"""
Перечисления для доменной модели.

Содержит все enum-типы, используемые в бизнес-логике приложения.
"""

from enum import Enum


class IncidentStatus(str, Enum):
    """
    Статус инцидента в системе.

    Возможные переходы:
    - new -> in_progress -> resolved -> closed
    - new -> closed (в случае ложного срабатывания)
    """

    NEW = "new"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class IncidentSource(str, Enum):
    """
    Источник создания инцидента.

    Определяет, каким образом инцидент был зарегистрирован в системе.
    """

    OPERATOR = "operator"
    MONITORING = "monitoring"
    PARTNER = "partner"
