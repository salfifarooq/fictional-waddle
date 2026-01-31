# Quick Start - Annual Report Parser

## ⚡ 3-Step Setup

### 1️⃣ Configure Environment
```bash
make setup  # Creates .env file
# Edit .env and set:
# - GOOGLE_API_KEY=your-key-here
# - POSTGRES_PASSWORD=secure-password
```

### 2️⃣ Start Services
```bash
make start  # Production mode
# OR
make dev    # Development mode (with pgAdmin)
```

### 3️⃣ Test API
```bash
curl http://localhost:8000/health
```

---

## 🎯 Common Commands

| Task | Command |
|------|---------|
| **Start production** | `make start` or `make prod` |
| **Start development** | `make dev` |
| **Stop services** | `make stop` |
| **Restart** | `make restart` |
| **View logs** | `make logs` |
| **Check status** | `make status` |
| **Run migrations** | `make migrate` |
| **Access database** | `make db` |
| **Access API shell** | `make shell` |
| **Clean up** | `make clean` |

---

## 📡 API Endpoints

Base URL: `http://localhost:8000`

### Upload Report
```bash
curl -X POST "http://localhost:8000/reports" \
  -F "file=@report.pdf"
```

### List Reports
```bash
# All reports
curl "http://localhost:8000/reports"

# Filter by company
curl "http://localhost:8000/reports?company=Apple"

# Filter by year
curl "http://localhost:8000/reports?year=2024"
```

### Get Report
```bash
curl "http://localhost:8000/reports/{report_id}"
```

### Get Specific Data
```bash
# KPIs
curl "http://localhost:8000/reports/{report_id}/kpis"

# Tables
curl "http://localhost:8000/reports/{report_id}/tables"

# Charts
curl "http://localhost:8000/reports/{report_id}/charts"

# Risks
curl "http://localhost:8000/reports/{report_id}/risks"

# Strategies
curl "http://localhost:8000/reports/{report_id}/strategies"
```

### Search KPIs
```bash
curl "http://localhost:8000/kpis/search?name=Revenue&min_value=1000000"
```

---

## 🔍 Access Services

| Service | URL | Credentials |
|---------|-----|-------------|
| API | http://localhost:8000 | - |
| Interactive Docs | http://localhost:8000/docs | - |
| Alternative Docs | http://localhost:8000/redoc | - |
| pgAdmin (dev) | http://localhost:5050 | admin@admin.com / admin |
| PostgreSQL | localhost:5432 | postgres / (from .env) |

---

## 🗄️ Database Commands

```bash
# Connect to database
make db

# Backup database
make db-backup

# Restore database
make db-restore

# Run migrations
make migrate

# Create new migration
make migrate-create MSG="add new field"
```

### SQL Quick Reference

```sql
-- Inside database (run: make db)

-- Count reports
SELECT COUNT(*) FROM reports;

-- List companies
SELECT * FROM companies;

-- Recent reports
SELECT title, fiscal_year, processed_at
FROM reports
ORDER BY processed_at DESC
LIMIT 10;

-- Search KPIs
SELECT name, value_numeric, unit, fiscal_year
FROM kpis
WHERE name ILIKE '%revenue%';

-- Count KPIs per report
SELECT r.title, COUNT(k.id) as kpi_count
FROM reports r
LEFT JOIN kpis k ON r.id = k.report_id
GROUP BY r.title;
```

---

## 🐛 Troubleshooting

### Services won't start
```bash
make logs          # Check what's wrong
make clean         # Clean up
make build         # Rebuild
make start         # Start again
```

### Database connection error
```bash
make test-db       # Test database
make logs-db       # Check database logs
cat .env | grep POSTGRES  # Verify credentials
```

### API not responding
```bash
make test-api      # Test API health
make logs-api      # Check API logs
make restart       # Restart services
```

### Reset everything
```bash
make clean-all     # ⚠️ Deletes all data!
make setup         # Setup .env again
make start         # Start fresh
```

---

## 📊 Monitoring

```bash
# View logs in real-time
make logs

# API logs only
make logs-api

# Database logs only
make logs-db

# Check service status
make status

# Resource usage
make stats
```

---

## 🔧 Development Workflow

### 1. Start development environment
```bash
make dev
```

### 2. Make code changes
Edit files in `app/` directory - changes auto-reload

### 3. Test changes
```bash
curl http://localhost:8000/health
```

### 4. Create database migration (if schema changed)
```bash
make migrate-create MSG="add new column"
```

### 5. Apply migration
```bash
make migrate
```

### 6. View logs
```bash
make logs-api
```

---

## 🚀 Production Deployment

### Option 1: Local Production Mode
```bash
make prod
```

### Option 2: Manual Docker Compose
```bash
cd docker
docker-compose up -d
```

### Option 3: Custom Environment
```bash
cd docker
docker-compose --env-file ../.env.production up -d
```

---

## 📝 Environment Variables

**Required:**
- `GOOGLE_API_KEY` - Your Gemini API key
- `POSTGRES_PASSWORD` - Secure database password

**Optional (with defaults):**
- `GEMINI_MODEL_ID` - Gemini model (default: gemini-2.5-pro)
- `POSTGRES_DB` - Database name (default: annual_reports)
- `POSTGRES_USER` - Database user (default: postgres)
- `MAX_FILE_SIZE_MB` - Max upload size (default: 100)
- `DEBUG` - Debug mode (default: false)

---

## 🎓 Next Steps

1. **Upload your first PDF**: Use the `/reports` endpoint
2. **Explore the data**: Use `/docs` for interactive API exploration
3. **Query reports**: Filter by company, year, or search KPIs
4. **Customize extraction**: Edit `app/prompts.py` to adjust AI behavior
5. **View in pgAdmin**: Connect to database GUI at http://localhost:5050

---

## 📚 Full Documentation

- [Docker Guide](DOCKER_GUIDE.md) - Comprehensive Docker documentation
- [README](README.md) - Complete project documentation
- [API Docs](http://localhost:8000/docs) - Interactive API documentation

---

**Need help?** Run `make help` for all available commands.
