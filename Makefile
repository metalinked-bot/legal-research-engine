.DEFAULT_GOAL := help
SHELL := /bin/bash

.PHONY: help install install-web lint typecheck test fmt api mcp web worker up down logs seed clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}'

install: ## Install all Python workspace members (uv)
	uv sync --all-packages

install-web: ## Install web app deps
	cd apps/web && npm install

lint: ## Ruff lint (Python)
	uv run ruff check .

fmt: ## Ruff format (Python)
	uv run ruff format .
	uv run ruff check --fix .

typecheck: ## mypy (Python) + tsc (web)
	uv run mypy -p legal_schema -p citation_parser -p retrieval -p reranker \
		-p source_registry -p legal_connectors -p legal_pipelines -p legal_api -p legal_mcp
	cd apps/web && npm run typecheck

test: ## Run pytest across the workspace
	uv run pytest

api: ## Run the FastAPI dev server
	uv run uvicorn legal_api.main:app --reload --host 0.0.0.0 --port 8000

mcp: ## Run the MCP server (stdio)
	uv run python -m legal_mcp.server

web: ## Run the Next.js dev server
	cd apps/web && npm run dev

worker: ## Run the Celery pipeline worker
	uv run celery -A legal_pipelines.app worker -l info

up: ## Start the full stack with Docker Compose
	docker compose up --build

down: ## Stop the stack
	docker compose down

logs: ## Tail Docker Compose logs
	docker compose logs -f

seed: ## Load fixture documents into the local index (stub)
	uv run python -m legal_pipelines.seed

clean: ## Remove caches and build artifacts
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .ruff_cache .mypy_cache .pytest_cache
