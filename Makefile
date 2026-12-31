.PHONY: help dev api worker test lint format docker

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "} {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Start development environment (frontend + backend)
	@make api-dev ## Start backend
	@make web-dev ## Start frontend

api-dev: ## Start FastAPI backend in development
	@cd apps/api && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

web-dev: ## Start Next.js development server
	@cd apps/web && npm run dev

test: ## Run all tests
	@make api-test ## Run API tests
	@make web-test ## Run web tests

api-test: ## Run FastAPI unit/integration tests
	@cd apps/api && pytest

web-test: ## Run web Vitest tests
	@cd apps/web && npm run test

lint: ## Run linting
	@make api-lint ## Lint API
	@make web-lint ## Lint web

api-lint: ## Lint FastAPI backend
	@cd apps/api && ruff check .

web-lint: ## Lint Next.js frontend
	@cd apps/web && npm run lint

format: ## Format code
	@make api-format ## Format API
	@make web-format ## Format web

api-format: ## Format FastAPI backend
	@cd apps/api && ruff format .

web-format: ## Format Next.js frontend
	@cd apps/web && npx prettier --write .

docker: ## Build docker images
	@docker-compose build

docker-up: ## Start docker services
	@docker-compose up -d

docker-down: ## Stop docker services
	@docker-compose down