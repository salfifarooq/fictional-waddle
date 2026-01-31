# Financial Document Intelligence Platform

A comprehensive Python backend service that processes financial documents (annual reports, rating reports, earnings transcripts, investor presentations, debt offerings) using Google Gemini AI for structured extraction, stores data in PostgreSQL, and exposes REST endpoints for analysis and retrieval.

## Supported Document Types

- 📊 **[Annual Reports](ARCHITECTURE.md)**: Comprehensive financial statements, KPIs, sections, narratives, risks, and strategies
- 📈 **[Rating Reports](RATING_AGENCY_IMPLEMENTATION_SUMMARY.md)**: Credit ratings, scorecard factors, metrics, peer comparisons, and liquidity analysis
- 🎤 **[Earnings Transcripts](EARNINGS_TRANSCRIPTS.md)**: Earnings calls with Q&A, speaker analysis, topics, guidance, metrics, and AI-generated insights
- 💼 **[Investor Presentations](INVESTOR_PRESENTATIONS.md)**: Corporate decks with KPIs, segments, forward guidance, pipeline projects, and highlights
- 💰 **[Debt Presentations](DEBT_PRESENTATIONS.md)**: Bond prospectuses, sukuk documentation with instruments, capital structure, and maturity profiles

## Core Features

- **Universal PDF Processing**: Handles ANY financial document, regardless of layout or structure
- **Multi-Document Intelligence**: Specialized extraction for 5+ document types
- **Gemini AI Integration**: Leverages Google Gemini 2.5 Pro for intelligent document analysis
- **PostgreSQL Database**: Relational + JSONB storage for queryability and flexibility
- **REST API**: FastAPI-based endpoints for upload, retrieval, search, and analytics
- **AI Insights**: Auto-generate investment insights from earnings transcripts
- **Presentation Generator**: Create investor presentations from company data
- **Docker Support**: Full containerization with Docker Compose
- **Data Validation**: Pydantic v2 models ensure data integrity and type safety
- **Database Migrations**: Alembic for schema versioning

## Prerequisites

- **Docker & Docker Compose** (recommended) OR
- Python 3.11+, PostgreSQL 16+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

---

## Quick Start with Docker (Recommended)

### 1. Clone and Configure

```bash
git clone <repository-url>
cd Aldar-Backend

# Copy environment file
cp .env.example .env
```

### 2. Edit Environment Variables

Edit `.env` and set **required** values:

```env
# REQUIRED
GOOGLE_API_KEY=your-gemini-api-key-here
POSTGRES_PASSWORD=your-secure-password-here

# Optional (defaults provided)
GEMINI_MODEL_ID=gemini-2.5-pro
POSTGRES_DB=annual_reports
POSTGRES_USER=postgres
MAX_FILE_SIZE_MB=100
```

### 3. Start Services

```bash
cd docker
docker-compose up -d
```

This will start:
- PostgreSQL database (port 55432)
- FastAPI application (port 8001)
- Automatic database migrations

### 4. Verify

```bash
# Check services
docker-compose ps

# Check logs
docker-compose logs -f api

# Test API
curl http://localhost:8000/health
```

### 5. Stop Services

```bash
docker-compose down

# To also remove volumes (data will be lost):
docker-compose down -v
```

---

## Development with Docker

For development with hot-reload and pgAdmin:

```bash
cd docker
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```

This adds:
- **Hot reload**: Code changes auto-restart the server
- **pgAdmin**: Database GUI at http://localhost:5050
  - Email: `admin@admin.com`
  - Password: `admin`

---

## Local Development (Without Docker)

### 1. Install PostgreSQL

```bash
# macOS
brew install postgresql@16
brew services start postgresql@16

# Ubuntu
sudo apt-get install postgresql-16

# Verify
psql --version
```

### 2. Create Database

```bash
psql postgres
CREATE DATABASE annual_reports;
CREATE USER postgres WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE annual_reports TO postgres;
\q
```

### 3. Setup Python Environment

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your values
```

### 5. Run Migrations

```bash
alembic upgrade head
```

### 6. Start Server

```bash
uvicorn app.main:app --reload
```

Server runs at http://localhost:8000

---

## API Documentation

Interactive API docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Core Endpoints

#### Health Check
```bash
GET /health
```

Returns health status including database connectivity.

#### Upload Report
```bash
POST /reports

curl -X POST "http://localhost:8000/reports" \
  -F "file=@annual_report.pdf"
```

**Response:**
```json
{
  "report_id": "550e8400-e29b-41d4-a716-446655440000",
  "company_name": "Example Corp",
  "fiscal_year": 2024,
  "status": "processed",
  "message": "Successfully extracted 15 sections, 42 KPIs...",
  "sections_count": 15,
  "kpis_count": 42,
  "tables_count": 12
}
```

#### List Reports
```bash
GET /reports?company=Apple&year=2024&limit=10

curl "http://localhost:8000/reports?company=Apple&year=2024"
```

Query parameters:
- `company`: Filter by company name (partial match)
- `year`: Filter by fiscal year
- `limit`: Max results (1-100, default 20)
- `offset`: Pagination offset

#### Get Full Report
```bash
GET /reports/{report_id}

curl "http://localhost:8000/reports/550e8400-e29b-41d4-a716-446655440000"
```

#### Get Specific Resource
```bash
GET /reports/{report_id}/{resource}

# Valid resources: sections, kpis, tables, charts, narratives, risks, strategies, entities

curl "http://localhost:8000/reports/550e8400-e29b-41d4-a716-446655440000/kpis"
```

#### Search KPIs
```bash
GET /kpis/search?name=Revenue&min_value=1000000000

curl "http://localhost:8000/kpis/search?name=Revenue&min_value=1000000000"
```

Query parameters:
- `name`: KPI name to search (required, partial match)
- `min_value`: Minimum numeric value filter
- `max_value`: Maximum numeric value filter
- `limit`: Max results (1-500, default 100)

---

## Database Schema

### Hybrid Approach

- **Relational tables**: For queryable data (companies, reports, KPIs, sections, etc.)
- **JSONB columns**: For nested structures (tables, charts, full extraction)

### Key Tables

- `companies`: Unique companies
- `reports`: Report metadata + full extraction as JSONB
- `sections`: Hierarchical document structure
- `kpis`: Key performance indicators (queryable values)
- `report_tables`: Financial tables (JSONB)
- `charts`: Chart data (JSONB)
- `narratives`: Text summaries with themes
- `risks`: Risk items with categories
- `strategies`: Strategic initiatives
- `entities`: Business segments, geographies, partners

---

## Database Migrations

### Create Migration

```bash
alembic revision --autogenerate -m "Add new column"
```

### Apply Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade to specific version
alembic upgrade <revision_id>

# Rollback one version
alembic downgrade -1
```

### View Migration History

```bash
alembic history
alembic current
```

---

## Project Structure

```
annual-report-parser/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI routes
│   ├── config.py                # Settings
│   ├── models.py                # Pydantic models
│   ├── gemini_client.py         # Gemini integration
│   ├── storage.py               # PDF storage
│   ├── prompts.py               # Extraction prompts
│   └── database/
│       ├── connection.py        # Database engine & session
│       ├── models.py            # SQLAlchemy ORM models
│       └── repository.py        # CRUD operations
├── alembic/
│   ├── versions/                # Migration scripts
│   └── env.py                   # Alembic config
├── docker/
│   ├── Dockerfile
│   ├── docker-compose.yml       # Production setup
│   └── docker-compose.dev.yml   # Development overrides
├── reports/                     # PDF storage (auto-created)
├── requirements.txt
├── alembic.ini
├── .env.example
├── .dockerignore
└── README.md
```

---

## Environment Variables

See [.env.example](.env.example) for all options.

### Required

| Variable | Description |
|----------|-------------|
| `GOOGLE_API_KEY` | Gemini API key |
| `POSTGRES_PASSWORD` | Database password |

### Optional (with defaults)

| Variable | Default | Description |
|----------|---------|-------------|
| `GEMINI_MODEL_ID` | `gemini-2.5-pro` | Gemini model |
| `POSTGRES_HOST` | `localhost` | Database host |
| `POSTGRES_PORT` | `5432` | Database port |
| `POSTGRES_DB` | `annual_reports` | Database name |
| `POSTGRES_USER` | `postgres` | Database user |
| `REPORT_STORAGE_DIR` | `./reports` | PDF storage path |
| `MAX_FILE_SIZE_MB` | `100` | Max upload size |
| `DEBUG` | `false` | Debug mode |

---

## Docker Commands Reference

```bash
# Build images
docker-compose build

# Start in foreground
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f
docker-compose logs -f api  # Specific service

# Restart services
docker-compose restart

# Stop services
docker-compose stop

# Remove containers
docker-compose down

# Remove containers + volumes (data loss!)
docker-compose down -v

# Run migrations manually
docker-compose run --rm api alembic upgrade head

# Access database
docker-compose exec db psql -U postgres -d annual_reports

# Access API shell
docker-compose exec api python
```

---

## Troubleshooting

### Database Connection Failed

```bash
# Check database is running
docker-compose ps

# Check database logs
docker-compose logs db

# Verify credentials in .env
cat .env | grep POSTGRES
```

### Migrations Not Applied

```bash
# Run migrations manually
docker-compose run --rm api alembic upgrade head

# Check migration status
docker-compose run --rm api alembic current
```

### API Not Starting

```bash
# Check logs
docker-compose logs api

# Verify environment variables
docker-compose exec api env | grep -E 'GOOGLE|POSTGRES'

# Rebuild container
docker-compose up -d --build api
```

### Port Already in Use

```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Instead of 8000:8000
```

---

## Performance Optimization

### Database

- Indexes on frequently queried columns (fiscal_year, company_id, etc.)
- Connection pooling (configured in [app/database/connection.py](app/database/connection.py))
- JSONB for flexible nested data

### Application

- Async I/O throughout
- Multi-stage Docker build for smaller images
- Non-root user in containers

---

## Security Notes

- **Never commit `.env` file**: Contains secrets
- **Change default passwords**: Especially `POSTGRES_PASSWORD`
- **Use HTTPS in production**: Behind reverse proxy (nginx, traefik)
- **Validate file uploads**: Only PDFs, size limits enforced
- **Database backups**: Setup regular backups in production

---

## License

MIT License

## Support

For issues and questions, open an issue on the GitHub repository.
