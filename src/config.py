"""
Конфигурация приложения.

Загружает настройки из переменных окружения с использованием pydantic-settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Настройки приложения из переменных окружения.

    Использует .env файл для локальной разработки.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    database_url: str = (
        "postgresql+asyncpg://incidents_user:incidents_pass@localhost:5432/incidents_db"
    )
    database_url_sync: str = (
        "postgresql://incidents_user:incidents_pass@localhost:5432/incidents_db"
    )

    # Application
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = False
    log_level: str = "INFO"

    # API
    api_v1_prefix: str = "/api/v1"


# Глобальный экземпляр настроек
settings = Settings()
