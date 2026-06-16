.PHONY: install test lint format demo server docker-build docker-up docker-down smoke clean help \
        frontend-install frontend-dev frontend-build frontend-e2e

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install package in development mode
	pip install -e ".[dev]"

test: ## Run all tests
	python -m pytest -v

lint: ## Run linter
	ruff check src/ tests/

format: ## Auto-fix lint issues
	ruff check src/ tests/ --fix

demo: ## Run demo evaluation with mock provider
	llm-guard-bench --scenario scenarios/ --target vulnerable --provider mock

server: ## Start the FastAPI server
	llm-guard-bench server --host 127.0.0.1 --port 8000

docker-build: ## Build Docker image
	docker compose build

docker-up: ## Start services with Docker Compose
	docker compose up -d

docker-down: ## Stop Docker Compose services
	docker compose down

smoke: ## Run smoke tests
	python scripts/smoke_test.py

frontend-install: ## Install frontend dependencies
	cd frontend && npm install

frontend-dev: ## Start frontend dev server
	cd frontend && npm run dev

frontend-build: ## Build frontend for production
	cd frontend && npm run build

frontend-e2e: ## Run Playwright E2E tests
	cd frontend && npm run e2e

clean: ## Remove build artifacts and caches
	rm -rf build dist *.egg-info src/*.egg-info
	rm -rf .pytest_cache .ruff_cache
	rm -rf data/*.db
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
