# Immigration Tracker Makefile
# Convenience commands for common operations

.PHONY: help build up down logs test clean demo

help:
	@echo "Immigration Tracker - Available Commands:"
	@echo ""
	@echo "  make build    - Build Docker images"
	@echo "  make up       - Start all services"
	@echo "  make down     - Stop all services"
	@echo "  make logs     - View logs (all services)"
	@echo "  make test     - Run all tests"
	@echo "  make clean    - Remove containers and volumes"
	@echo "  make demo     - Run full demo script"
	@echo "  make shell    - Open backend shell"
	@echo "  make db       - Connect to PostgreSQL"
	@echo "  make ingest   - Manually trigger data ingestion"
	@echo ""

build:
	@echo "Building Docker images..."
	docker-compose build

up:
	@echo "Starting services..."
	docker-compose up -d
	@echo "Waiting for services to be ready..."
	@sleep 10
	@echo "✓ Services started"
	@echo "  Frontend: http://localhost:3000"
	@echo "  API Docs: http://localhost:8000/docs"

down:
	@echo "Stopping services..."
	docker-compose down

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-scheduler:
	docker-compose logs -f scheduler

test:
	@echo "Running tests..."
	docker-compose exec backend pytest tests/ -v

test-coverage:
	@echo "Running tests with coverage..."
	docker-compose exec backend pytest tests/ --cov=app --cov-report=html
	@echo "Coverage report generated in backend/htmlcov/index.html"

clean:
	@echo "Removing containers and volumes..."
	docker-compose down -v
	@echo "✓ Cleanup complete"

demo:
	@echo "Running demo script..."
	./demo.sh

shell:
	@echo "Opening backend shell..."
	docker-compose exec backend bash

db:
	@echo "Connecting to PostgreSQL..."
	docker-compose exec postgres psql -U immiuser -d immitracker

ingest:
	@echo "Triggering data ingestion..."
	docker-compose exec backend python -m data_pipeline.orchestrator

status:
	@echo "Checking system status..."
	@curl -s http://localhost:8000/api/status | python3 -m json.tool

install-local:
	@echo "Installing local development dependencies..."
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

dev-backend:
	@echo "Starting backend in dev mode (local)..."
	cd backend && uvicorn app.main:app --reload

dev-frontend:
	@echo "Starting frontend in dev mode (local)..."
	cd frontend && npm run dev

format:
	@echo "Formatting Python code..."
	docker-compose exec backend black app/ data_pipeline/ tests/

lint:
	@echo "Linting Python code..."
	docker-compose exec backend flake8 app/ data_pipeline/ tests/

reset:
	@echo "Resetting database and reloading data..."
	$(MAKE) down
	$(MAKE) up
	@sleep 5
	$(MAKE) ingest
	@echo "✓ Reset complete"
