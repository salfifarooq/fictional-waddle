.PHONY: help setup start stop restart logs build clean migrate test shell db dev prod

# Default target
help:
	@echo "Annual Report Parser - Docker Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make setup          - Copy .env.example to .env (first time setup)"
	@echo ""
	@echo "Production:"
	@echo "  make prod           - Start production environment"
	@echo "  make start          - Start all services (production)"
	@echo "  make stop           - Stop all services"
	@echo "  make restart        - Restart all services"
	@echo "  make build          - Rebuild Docker images"
	@echo ""
	@echo "Development:"
	@echo "  make dev            - Start development environment (hot reload + pgAdmin)"
	@echo ""
	@echo "Database:"
	@echo "  make migrate        - Run database migrations"
	@echo "  make migrate-create - Create new migration (MSG='description')"
	@echo "  make db             - Connect to PostgreSQL database"
	@echo "  make db-backup      - Backup database to backup.sql"
	@echo "  make db-restore     - Restore database from backup.sql"
	@echo ""
	@echo "Monitoring:"
	@echo "  make logs           - View all service logs"
	@echo "  make logs-api       - View API logs only"
	@echo "  make logs-db        - View database logs only"
	@echo "  make status         - Show service status"
	@echo "  make stats          - Show resource usage"
	@echo ""
	@echo "Debugging:"
	@echo "  make shell          - Access API container shell"
	@echo "  make shell-db       - Access database container shell"
	@echo "  make test-api       - Test API health endpoint"
	@echo "  make test-db        - Test database connection"
	@echo ""
	@echo "Cleanup:"
	@echo "  make clean          - Stop and remove containers (keeps data)"
	@echo "  make clean-all      - Remove everything including volumes (⚠️ DATA LOSS)"
	@echo ""

# Setup
setup:
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✅ Created .env file"; \
		echo "⚠️  IMPORTANT: Edit .env and set GOOGLE_API_KEY and POSTGRES_PASSWORD"; \
	else \
		echo "⚠️  .env already exists"; \
	fi

# Production
prod: start

start:
	@echo "🚀 Starting production environment..."
	cd docker && docker compose up -d
	@echo "✅ Services started"
	@make status

stop:
	@echo "🛑 Stopping services..."
	cd docker && docker compose stop
	@echo "✅ Services stopped"

restart:
	@echo "🔄 Restarting services..."
	cd docker && docker compose restart
	@echo "✅ Services restarted"

build:
	@echo "🔨 Building Docker images..."
	cd docker && docker compose build
	@echo "✅ Build complete"

# Development
dev:
	@echo "🔧 Starting development environment..."
	cd docker && docker compose -f docker-compose.yml -f devcompose.dev.yml up
	@echo "✅ Development environment started"
	@echo ""
	@echo "📍 Services:"
	@echo "   API:     http://localhost:8000"
	@echo "   Docs:    http://localhost:8000/docs"
	@echo "   pgAdmin: http://localhost:5050 (admin@admin.com / admin)"
	@echo ""

# Database
migrate:
	@echo "🗄️  Running database migrations..."
	cd docker && docker compose run --rm api alembic upgrade head
	@echo "✅ Migrations complete"

migrate-create:
	@if [ -z "$(MSG)" ]; then \
		echo "❌ Error: MSG is required"; \
		echo "Usage: make migrate-create MSG='description'"; \
		exit 1; \
	fi
	@echo "📝 Creating migration: $(MSG)"
	cd docker && docker compose run --rm api alembic revision --autogenerate -m "$(MSG)"
	@echo "✅ Migration created in alembic/versions/"

db:
	@echo "🗄️  Connecting to database..."
	cd docker && docker compose exec db psql -U postgres -d annual_reports

db-backup:
	@echo "💾 Backing up database..."
	cd docker && docker compose exec db pg_dump -U postgres annual_reports > ../backup.sql
	@echo "✅ Database backed up to backup.sql"

db-restore:
	@if [ ! -f backup.sql ]; then \
		echo "❌ Error: backup.sql not found"; \
		exit 1; \
	fi
	@echo "⚠️  Restoring database from backup.sql..."
	@read -p "This will overwrite current data. Continue? [y/N] " confirm && [ "$$confirm" = "y" ]
	cat backup.sql | cd docker && docker compose exec -T db psql -U postgres -d annual_reports
	@echo "✅ Database restored"

# Monitoring
logs:
	cd docker && docker compose logs -f

logs-api:
	cd docker && docker compose logs -f api

logs-db:
	cd docker && docker compose logs -f db

status:
	@echo "📊 Service Status:"
	@cd docker && docker compose ps

stats:
	@echo "📈 Resource Usage:"
	@docker stats --no-stream

# Debugging
shell:
	@echo "🐚 Accessing API container..."
	cd docker && docker compose exec api bash

shell-db:
	@echo "🐚 Accessing database container..."
	cd docker && docker compose exec db bash

test-api:
	@echo "🧪 Testing API..."
	@curl -s http://localhost:8000/health | python -m json.tool || echo "❌ API not responding"

test-db:
	@echo "🧪 Testing database connection..."
	@cd docker && docker compose exec db pg_isready -U postgres -d annual_reports

# Cleanup
clean:
	@echo "🧹 Cleaning up containers..."
	cd docker && docker compose down
	@echo "✅ Containers removed (data preserved)"

clean-all:
	@echo "⚠️  WARNING: This will delete ALL data!"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ]
	cd docker && docker compose down -v --rmi all
	@echo "✅ Everything removed"

# Shortcuts
up: start
down: stop
ps: status
