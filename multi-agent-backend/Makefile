.PHONY: up down logs test lint

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f api-gateway orchestrator

build:
	docker compose build

worker:
	celery -A shared.celery_app worker --loglevel=info -Q default,workflow,agents,rag

gateway:
	uvicorn services.api_gateway.main:app --host 0.0.0.0 --port 8080 --reload

orch:
	uvicorn services.orchestrator.main:app --host 0.0.0.0 --port 8081 --reload
