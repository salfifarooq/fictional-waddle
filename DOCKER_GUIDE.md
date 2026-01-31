# Docker Compose Quick Start Guide

## 📋 Prerequisites

- Docker Desktop installed and running
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

---

## 🚀 Quick Start (Production Mode)

### Step 1: Setup Environment

```bash
# Navigate to project root
cd /Users/swallow/Aldar-Backend

# Copy environment template
cp .env.example .env

# Edit .env file and set REQUIRED values:
# - GOOGLE_API_KEY=your-actual-gemini-api-key
# - POSTGRES_PASSWORD=your-secure-password
nano .env  # or use your preferred editor
```

### Step 2: Start All Services

```bash
cd docker
docker-compose up -d
```

This command will:
1. ✅ Pull PostgreSQL 16 Alpine image
2. ✅ Build the FastAPI application image
3. ✅ Start PostgreSQL database
4. ✅ Run database migrations automatically
5. ✅ Start the API server

### Step 3: Verify Everything is Running

```bash
# Check service status
docker-compose ps

# Expected output:
# NAME                          STATUS              PORTS
# annual_reports_api            Up (healthy)        0.0.0.0:8000->8000/tcp
# annual_reports_db             Up (healthy)        0.0.0.0:5432->5432/tcp
# annual_reports_migrations     Exited (0)

# View API logs
docker-compose logs -f api

# Test the API
curl http://localhost:8000/health
```

### Step 4: Test with a PDF Upload

```bash
# Upload a test PDF (replace with your actual PDF path)
curl -X POST "http://localhost:8000/reports" \
  -F "file=@/path/to/your/annual_report.pdf"

# You should get a response like:
# {
#   "report_id": "550e8400-e29b-41d4-a716-446655440000",
#   "company_name": "Example Corp",
#   "fiscal_year": 2024,
#   "status": "processed",
#   ...
# }
```

### Step 5: Query Your Data

```bash
# List all reports
curl "http://localhost:8000/reports"

# Get specific report
curl "http://localhost:8000/reports/{report_id}"

# Get KPIs from a report
curl "http://localhost:8000/reports/{report_id}/kpis"

# Search KPIs across all reports
curl "http://localhost:8000/kpis/search?name=Revenue"
```

---

## 🔧 Development Mode (with Hot Reload + pgAdmin)

### Start Development Environment

```bash
cd docker
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

This adds:
- **Hot Reload**: Code changes automatically restart the server
- **pgAdmin**: Database management UI

### Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| API | http://localhost:8000 | N/A |
| API Docs | http://localhost:8000/docs | N/A |
| pgAdmin | http://localhost:5050 | Email: admin@admin.com<br>Password: admin |
| PostgreSQL | localhost:5432 | User: postgres<br>Password: (from .env) |

### Connect to Database in pgAdmin

1. Open http://localhost:5050
2. Login with credentials above
3. Right-click "Servers" → "Register" → "Server"
4. **General tab**: Name = `Annual Reports DB`
5. **Connection tab**:
   - Host: `db` (when inside Docker) or `host.docker.internal` (from pgAdmin)
   - Port: `5432`
   - Database: `annual_reports`
   - Username: `postgres`
   - Password: (from your .env file)
6. Click "Save"

---

## 📦 Docker Compose Commands Reference

### Starting Services

```bash
# Start in background (detached mode)
docker-compose up -d

# Start in foreground (see logs directly)
docker-compose up

# Start specific service
docker-compose up -d api

# Rebuild and start (after code changes to Dockerfile)
docker-compose up -d --build
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f db

# Last 100 lines
docker-compose logs --tail=100 api

# No follow (just dump and exit)
docker-compose logs api
```

### Stopping Services

```bash
# Stop all services (containers still exist)
docker-compose stop

# Stop specific service
docker-compose stop api

# Stop and remove containers
docker-compose down

# Stop and remove containers + volumes (⚠️ DATA LOSS!)
docker-compose down -v
```

### Restarting Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart api

# Restart with rebuild
docker-compose up -d --build --force-recreate
```

### Executing Commands Inside Containers

```bash
# Access API container shell
docker-compose exec api bash

# Access database
docker-compose exec db psql -U postgres -d annual_reports

# Run Python inside API container
docker-compose exec api python

# Run migrations manually
docker-compose run --rm api alembic upgrade head

# Check migration status
docker-compose run --rm api alembic current

# View migration history
docker-compose run --rm api alembic history
```

### Checking Service Status

```bash
# List all containers
docker-compose ps

# Show resource usage
docker stats

# Inspect a service
docker-compose exec api env
```

---

## 🗄️ Database Management

### Accessing PostgreSQL Directly

```bash
# From host machine (if port 5432 is exposed)
psql -h localhost -U postgres -d annual_reports

# From inside Docker
docker-compose exec db psql -U postgres -d annual_reports
```

### Common SQL Queries

```sql
-- List all tables
\dt

-- Count reports
SELECT COUNT(*) FROM reports;

-- View companies
SELECT id, name FROM companies;

-- View recent reports
SELECT id, title, fiscal_year, processing_status, processed_at
FROM reports
ORDER BY processed_at DESC
LIMIT 10;

-- Count KPIs by report
SELECT r.title, COUNT(k.id) as kpi_count
FROM reports r
LEFT JOIN kpis k ON r.id = k.report_id
GROUP BY r.title;

-- Search for specific KPI
SELECT name, value_numeric, unit, currency, fiscal_year
FROM kpis
WHERE name ILIKE '%revenue%'
ORDER BY fiscal_year DESC;
```

### Database Backup & Restore

```bash
# Backup database
docker-compose exec db pg_dump -U postgres annual_reports > backup.sql

# Restore database
cat backup.sql | docker-compose exec -T db psql -U postgres -d annual_reports

# Backup with custom format (compressed)
docker-compose exec db pg_dump -U postgres -Fc annual_reports > backup.dump
```

---

## 🔍 Troubleshooting

### Problem: Containers won't start

```bash
# Check what's wrong
docker-compose logs

# Remove everything and start fresh
docker-compose down -v
docker-compose up -d --build
```

### Problem: "Database password required" error

```bash
# Check if .env file exists
ls -la .env

# Check if POSTGRES_PASSWORD is set
grep POSTGRES_PASSWORD .env

# If missing, add it:
echo "POSTGRES_PASSWORD=your-secure-password" >> .env
```

### Problem: "Port already in use"

```bash
# Find what's using port 8000
lsof -i :8000

# Option 1: Stop the process using the port
kill -9 <PID>

# Option 2: Change port in docker-compose.yml
# Edit docker-compose.yml:
ports:
  - "8001:8000"  # Use different external port
```

### Problem: Migrations not applied

```bash
# Check migration status
docker-compose run --rm api alembic current

# Apply migrations manually
docker-compose run --rm api alembic upgrade head

# If migrations container failed, check logs
docker-compose logs migrations
```

### Problem: API can't connect to database

```bash
# Verify database is healthy
docker-compose ps

# Check database logs
docker-compose logs db

# Test database connection from API container
docker-compose exec api python -c "from app.config import settings; print(settings.database_url)"

# Try connecting directly
docker-compose exec api python -c "
from sqlalchemy import create_engine
from app.config import settings
engine = create_engine(settings.database_url_sync)
with engine.connect() as conn:
    result = conn.execute('SELECT 1')
    print('Connection successful!')
"
```

### Problem: Out of disk space

```bash
# Check Docker disk usage
docker system df

# Clean up unused images, containers, volumes
docker system prune -a --volumes

# Remove only stopped containers
docker container prune

# Remove unused volumes
docker volume prune
```

---

## 🔒 Security Best Practices

### For Production

1. **Change default passwords**:
   ```bash
   # Generate secure password
   openssl rand -base64 32

   # Add to .env
   POSTGRES_PASSWORD=<generated-password>
   ```

2. **Don't expose database port publicly**:
   ```yaml
   # In docker-compose.yml, comment out:
   # ports:
   #   - "5432:5432"
   ```

3. **Use environment-specific .env files**:
   ```bash
   # Production
   cp .env.example .env.production

   # Staging
   cp .env.example .env.staging

   # Load specific environment
   docker-compose --env-file .env.production up -d
   ```

4. **Enable SSL for database** (recommended for production)

5. **Limit resource usage**:
   ```yaml
   services:
     api:
       deploy:
         resources:
           limits:
             cpus: '2'
             memory: 2G
           reservations:
             cpus: '1'
             memory: 1G
   ```

---

## 📊 Monitoring

### View Real-time Logs

```bash
# All services with timestamps
docker-compose logs -f --timestamps

# Filter for errors
docker-compose logs | grep ERROR

# Watch health checks
watch -n 2 'docker-compose ps'
```

### Check Resource Usage

```bash
# CPU and memory usage
docker stats

# Disk usage
docker system df -v
```

### Health Check Status

```bash
# Check health status
docker inspect annual_reports_api | grep -A 5 Health

# View health check logs
docker inspect annual_reports_api --format='{{json .State.Health}}' | jq
```

---

## 🎯 Common Workflows

### Workflow: Deploy New Code

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
cd docker
docker-compose up -d --build

# Check logs
docker-compose logs -f api
```

### Workflow: Database Schema Update

```bash
# Create migration
docker-compose run --rm api alembic revision --autogenerate -m "Add new field"

# Review migration in alembic/versions/

# Apply migration
docker-compose run --rm api alembic upgrade head

# Restart API
docker-compose restart api
```

### Workflow: Debugging

```bash
# Access API container shell
docker-compose exec api bash

# Run Python REPL
docker-compose exec api python

# Check environment variables
docker-compose exec api env | grep -E 'POSTGRES|GOOGLE'

# Test database connection
docker-compose exec api python -c "
from app.database import engine
import asyncio

async def test():
    async with engine.begin() as conn:
        print('Database connected!')

asyncio.run(test())
"
```

### Workflow: Reset Everything

```bash
# ⚠️ WARNING: This deletes ALL data!

# Stop and remove all containers and volumes
docker-compose down -v

# Remove images
docker-compose down --rmi all

# Start fresh
docker-compose up -d --build

# Migrations will run automatically
```

---

## 📝 Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_API_KEY` | ✅ Yes | - | Gemini API key |
| `POSTGRES_PASSWORD` | ✅ Yes | - | Database password |
| `GEMINI_MODEL_ID` | No | gemini-2.5-pro | Gemini model |
| `POSTGRES_HOST` | No | localhost | DB host (use `db` in Docker) |
| `POSTGRES_PORT` | No | 5432 | Database port |
| `POSTGRES_DB` | No | annual_reports | Database name |
| `POSTGRES_USER` | No | postgres | Database user |
| `REPORT_STORAGE_DIR` | No | ./reports | PDF storage directory |
| `MAX_FILE_SIZE_MB` | No | 100 | Max upload size (MB) |
| `DEBUG` | No | false | Debug mode |
| `PGADMIN_EMAIL` | No | admin@admin.com | pgAdmin email (dev only) |
| `PGADMIN_PASSWORD` | No | admin | pgAdmin password (dev only) |

---

## 🎓 Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs for interactive documentation
2. **Upload Reports**: Test with your annual report PDFs
3. **Query Data**: Use the search and filter endpoints
4. **Customize**: Modify [prompts.py](app/prompts.py) to adjust extraction behavior
5. **Scale**: Add more API instances with `docker-compose up -d --scale api=3`

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [Google Gemini API](https://ai.google.dev/docs)

---

**Happy parsing!** 🎉
