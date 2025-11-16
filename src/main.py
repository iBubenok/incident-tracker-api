"""
Главный модуль приложения.

Создает и настраивает FastAPI приложение, регистрирует роутеры и middleware.
"""

import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from src.api.routes import router as incidents_router
from src.api.schemas import HealthCheckResponse
from src.config import settings
from src.infrastructure.database import check_database_connection, engine


# Настройка структурированного логирования
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(
        getattr(structlog.stdlib, settings.log_level)
    ),
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=False,
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Управление жизненным циклом приложения.

    Выполняется при старте и остановке приложения.
    """
    # Startup
    logger.info("application_starting", database_url=settings.database_url.split("@")[-1])

    # Проверка подключения к БД при старте
    db_available = await check_database_connection()
    if db_available:
        logger.info("database_connection_successful")
    else:
        logger.warning("database_connection_failed")

    yield

    # Shutdown
    logger.info("application_shutting_down")
    await engine.dispose()
    logger.info("database_connections_closed")


# Создание FastAPI приложения
app = FastAPI(
    title="Incident Tracker API",
    description="API-сервис для учёта инцидентов",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["health"],
    summary="Health Check",
    description="Проверка состояния приложения и подключения к базе данных",
)
async def health_check() -> HealthCheckResponse:
    """
    Эндпоинт для проверки состояния сервиса.

    Используется для мониторинга и оркестрации (Kubernetes, Docker Compose).

    Returns:
        Статус приложения и базы данных
    """
    db_status = "connected" if await check_database_connection() else "disconnected"

    if db_status == "connected":
        return HealthCheckResponse(status="healthy", database=db_status)
    else:
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": db_status},
        )


# Регистрация роутеров
app.include_router(incidents_router, prefix=settings.api_v1_prefix)


# Глобальный обработчик исключений
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    Глобальный обработчик необработанных исключений.

    Args:
        request: HTTP запрос
        exc: Исключение

    Returns:
        JSON ответ с ошибкой
    """
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутренняя ошибка сервера"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
