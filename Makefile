.PHONY: help install lint format test test-unit test-integration coverage clean run docker-up docker-down docker-logs migrate

help:
	@echo "Доступные команды:"
	@echo "  make install          - Установить зависимости"
	@echo "  make lint             - Запустить линтеры"
	@echo "  make format           - Отформатировать код"
	@echo "  make test             - Запустить все тесты"
	@echo "  make test-unit        - Запустить unit тесты"
	@echo "  make test-integration - Запустить integration тесты"
	@echo "  make coverage         - Отчёт по покрытию тестами"
	@echo "  make run              - Запустить приложение локально"
	@echo "  make docker-up        - Запустить Docker Compose"
	@echo "  make docker-down      - Остановить Docker Compose"
	@echo "  make docker-logs      - Показать логи Docker"
	@echo "  make migrate          - Применить миграции БД"
	@echo "  make clean            - Очистить временные файлы"

install:
	pip install -r requirements.txt

lint:
	ruff check src tests
	mypy src

format:
	isort src tests
	black src tests
	ruff check --fix src tests

test:
	pytest tests/ -v

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

coverage:
	pytest tests/ --cov=src --cov-report=html --cov-report=term-missing
	@echo "Откройте htmlcov/index.html для просмотра детального отчета"

run:
	uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

docker-up:
	docker-compose up --build

docker-down:
	docker-compose down -v

docker-logs:
	docker-compose logs -f app

migrate:
	alembic upgrade head

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".coverage" -delete
