# 🎉 Docker Compose Setup Complete!

## ✅ Services Running Successfully

All services are up and healthy! Here's what's running:

| Service | Status | Port | URL |
|---------|--------|------|-----|
| **PostgreSQL** | ✅ Healthy | 5433 | localhost:5433 |
| **FastAPI API** | ✅ Healthy | 8001 | http://localhost:8001 |
| **API Docs** | ✅ Running | 8001 | http://localhost:8001/docs |

> **Note:** Ports were changed to avoid conflicts with your other services:
> - PostgreSQL: 5433 (instead of 5432)
> - API: 8001 (instead of 8000)

---

## 🚀 Quick Test

### 1. Health Check
```bash
curl http://localhost:8001/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-08T16:24:16.319479",
  "database": "connected",
  "service": "annual-report-parser"
}
```

### 2. Interactive API Docs
Open in your browser:
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

### 3. Upload a Test PDF
```bash
curl -X POST "http://localhost:8001/reports" \
  -F "file=@/path/to/your/annual_report.pdf"
```

---

## 📋 Service Details

### PostgreSQL Database
- **Container**: `annual_reports_db`
- **Image**: `postgres:16-alpine`
- **Port**: `5433:5432` (host:container)
- **Database**: `annual_reports`
- **User**: `postgres`
- **Password**: (from `.env` file)

**Connect from host:**
```bash
psql -h localhost -p 5433 -U postgres -d annual_reports
```

**Connect from Docker:**
```bash
make db
# or
docker compose --env-file ../.env exec db psql -U postgres -d annual_reports
```

### FastAPI Application
- **Container**: `annual_reports_api`
- **Image**: `docker-api` (custom built)
- **Port**: `8001:8000` (host:container)
- **Python**: 3.11
- **Framework**: FastAPI
- **Server**: Uvicorn

---

## 🎯 Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check with database status |
| GET | `/docs` | Interactive API documentation (Swagger) |
| GET | `/redoc` | Alternative API documentation (ReDoc) |
| POST | `/reports` | Upload and process annual report PDF |
| GET | `/reports` | List all reports (with filters) |
| GET | `/reports/{id}` | Get specific report data |
| GET | `/reports/{id}/{resource}` | Get specific resource (kpis, tables, etc.) |
| GET | `/kpis/search` | Search KPIs across all reports |

---

## 🛠️ Common Commands

### Using Makefile (Recommended)
```bash
# View logs
make logs
make logs-api
make logs-db

# Check status
make status

# Restart
make restart

# Stop
make stop

# Database
make db          # Connect to database
make migrate     # Run migrations
```

### Using Docker Compose Directly
```bash
# View logs
docker compose --env-file ../.env logs -f

# Check status
docker compose --env-file ../.env ps

# Restart
docker compose --env-file ../.env restart

# Stop
docker compose --env-file ../.env down
```

---

## 📊 Database Schema

The database has been created with these tables:

- ✅ `companies` - Company master data
- ✅ `reports` - Report metadata + full JSON
- ✅ `sections` - Document sections (hierarchical)
- ✅ `kpis` - Key performance indicators (queryable)
- ✅ `report_tables` - Financial tables (JSONB)
- ✅ `charts` - Chart data (JSONB)
- ✅ `narratives` - Text summaries with themes
- ✅ `risks` - Risk items by category
- ✅ `strategies` - Strategic initiatives
- ✅ `entities` - Segments, geographies, partners

**Verify tables:**
```bash
make db
# Inside PostgreSQL:
\dt
```

---

## 🔍 Troubleshooting

### If API shows "degraded"
```bash
# Check database connection
docker compose --env-file ../.env logs db

# Restart both services
docker compose --env-file ../.env restart
```

### If port conflicts
The docker-compose.yml has been updated to use:
- PostgreSQL: port 5433
- API: port 8001

To change ports, edit `docker/docker-compose.yml`:
```yaml
ports:
  - "YOUR_PORT:5432"  # PostgreSQL
  - "YOUR_PORT:8000"  # API
```

### View detailed logs
```bash
# All services
docker compose --env-file ../.env logs -f

# Specific service
docker compose --env-file ../.env logs -f api
docker compose --env-file ../.env logs -f db
```

---

## 🎓 Next Steps

1. **Test the API**:
   - Visit http://localhost:8001/docs
   - Try the health endpoint
   - Upload a test PDF

2. **Connect to Database**:
   - Use `make db` or pgAdmin
   - Explore the schema
   - Run sample queries

3. **Upload Your First Report**:
   ```bash
   curl -X POST "http://localhost:8001/reports" \
     -F "file=@annual_report.pdf"
   ```

4. **Query the Data**:
   ```bash
   # List reports
   curl "http://localhost:8001/reports"

   # Search KPIs
   curl "http://localhost:8001/kpis/search?name=Revenue"
   ```

5. **Explore Documentation**:
   - [QUICKSTART.md](QUICKSTART.md) - Quick reference
   - [DOCKER_GUIDE.md](DOCKER_GUIDE.md) - Comprehensive guide
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
   - [README.md](README.md) - Full documentation

---

## 📝 Configuration Files

Your `.env` file is configured with:
- ✅ `GOOGLE_API_KEY` - Gemini API key (set)
- ✅ `POSTGRES_PASSWORD` - Secure password (set)
- ✅ All other defaults

To view or edit:
```bash
cat .env
nano .env  # or your preferred editor
```

---

## 🔒 Security Notes

- ✅ Database password is secure (auto-generated)
- ✅ Services run on non-standard ports
- ✅ Containers use non-root users
- ✅ Environment variables are not committed to git
- ✅ Health checks monitor service status

---

## 💡 Tips

1. **Stop all services when not in use**:
   ```bash
   make stop
   ```

2. **Check resource usage**:
   ```bash
   make stats
   # or
   docker stats
   ```

3. **Backup database**:
   ```bash
   make db-backup
   ```

4. **View API logs in real-time**:
   ```bash
   make logs-api
   ```

5. **For development** (with hot-reload + pgAdmin):
   ```bash
   make dev
   # Access pgAdmin at http://localhost:5050
   ```

---

## 🎉 You're All Set!

Your Annual Report Parser is ready to use!

**Quick Start:**
1. Open http://localhost:8001/docs
2. Try the `/health` endpoint
3. Upload a PDF using `/reports` endpoint
4. Query your data with the search endpoints

**Need Help?**
- Run `make help` for all commands
- Check [DOCKER_GUIDE.md](DOCKER_GUIDE.md) for detailed troubleshooting
- View [QUICKSTART.md](QUICKSTART.md) for quick reference

---

**Happy parsing!** 🚀📄✨
