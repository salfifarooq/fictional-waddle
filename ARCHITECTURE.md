# Architecture Overview

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Docker Network                          │
│                    (annual_reports_network)                     │
│                                                                 │
│  ┌──────────────────┐      ┌──────────────────┐               │
│  │   PostgreSQL     │      │   FastAPI App    │               │
│  │   Database       │◄─────┤   (Port 8000)    │               │
│  │   (Port 5432)    │      │                  │               │
│  │                  │      │  ┌────────────┐  │               │
│  │  ┌───────────┐   │      │  │  main.py   │  │               │
│  │  │Companies  │   │      │  └────────────┘  │               │
│  │  │Reports    │   │      │  ┌────────────┐  │               │
│  │  │Sections   │   │      │  │ database/  │  │               │
│  │  │KPIs       │   │      │  │ - models   │  │               │
│  │  │Tables     │   │      │  │ - repo     │  │               │
│  │  │Charts     │   │      │  └────────────┘  │               │
│  │  │Narratives │   │      │  ┌────────────┐  │               │
│  │  │Risks      │   │      │  │  Gemini    │  │               │
│  │  │Strategies │   │      │  │  Client    │  │               │
│  │  │Entities   │   │      │  └────────────┘  │               │
│  │  └───────────┘   │      │                  │               │
│  │                  │      └──────────────────┘               │
│  │  Volume:         │       Volume:                           │
│  │  postgres_data   │       reports_storage                   │
│  └──────────────────┘       (PDF files)                       │
│                                                                 │
│  ┌──────────────────┐                                         │
│  │    Migrations    │       (Dev Only)                        │
│  │   (Run Once)     │      ┌──────────────────┐              │
│  │                  │      │    pgAdmin       │              │
│  │  alembic         │      │   (Port 5050)    │              │
│  │  upgrade head    │      │                  │              │
│  └──────────────────┘      └──────────────────┘              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                              ▲
                              │
                    ┌─────────┴─────────┐
                    │   External APIs   │
                    │                   │
                    │  Google Gemini    │
                    │  (Document AI)    │
                    └───────────────────┘
```

---

## 📊 Data Flow

### Upload & Processing Flow

```
1. User uploads PDF
   │
   ├─► [POST /reports]
   │
   ├─► FastAPI validates file (PDF, size)
   │
   ├─► Save PDF to volume (reports_storage)
   │
   ├─► Upload PDF to Google Gemini
   │   └─► Gemini processes document (2-10 min)
   │       └─► Returns structured JSON
   │
   ├─► Validate with Pydantic models
   │
   ├─► Save to PostgreSQL
   │   ├─► Create/find company
   │   ├─► Insert report metadata
   │   ├─► Insert sections
   │   ├─► Insert KPIs
   │   ├─► Insert tables (JSONB)
   │   ├─► Insert charts (JSONB)
   │   ├─► Insert narratives
   │   ├─► Insert risks
   │   ├─► Insert strategies
   │   └─► Insert entities
   │
   └─► Return report_id to user
```

### Query Flow

```
1. User requests data
   │
   ├─► [GET /reports?company=X&year=Y]
   │
   ├─► FastAPI receives request
   │
   ├─► Repository builds SQL query
   │   └─► Filters by company, year, etc.
   │
   ├─► PostgreSQL executes query
   │   └─► Returns results with joins
   │
   ├─► Convert ORM models to dicts
   │
   └─► Return JSON to user
```

---

## 🗄️ Database Schema

### Entity Relationship Diagram

```
┌─────────────┐
│  Companies  │
│─────────────│
│ id (PK)     │◄──┐
│ name        │   │
│ created_at  │   │
└─────────────┘   │
                  │ 1:N
                  │
┌─────────────────┴──────┐
│       Reports          │
│────────────────────────│
│ id (PK)                │◄──────┬──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ company_id (FK)        │       │      │      │      │      │      │      │      │
│ title                  │       │      │      │      │      │      │      │      │
│ fiscal_year            │       │      │      │      │      │      │      │      │
│ processing_status      │       │      │      │      │      │      │      │      │
│ raw_extraction (JSONB) │       │      │      │      │      │      │      │      │
└────────────────────────┘       │      │      │      │      │      │      │      │
                          1:N    │ 1:N  │ 1:N  │ 1:N  │ 1:N  │ 1:N  │ 1:N  │ 1:N  │
                          ┌──────┴──┐   │      │      │      │      │      │      │
                          │Sections │   │      │      │      │      │      │      │
                          │─────────│   │      │      │      │      │      │      │
                          │id (PK)  │   │      │      │      │      │      │      │
                          │title    │   │      │      │      │      │      │      │
                          │level    │   │      │      │      │      │      │      │
                          │type     │   │      │      │      │      │      │      │
                          └─────────┘   │      │      │      │      │      │      │
                                   ┌────┴───┐  │      │      │      │      │      │
                                   │  KPIs  │  │      │      │      │      │      │
                                   │────────│  │      │      │      │      │      │
                                   │id (PK) │  │      │      │      │      │      │
                                   │name    │  │      │      │      │      │      │
                                   │value   │  │      │      │      │      │      │
                                   │year    │  │      │      │      │      │      │
                                   └────────┘  │      │      │      │      │      │
                                        ┌──────┴─────┐│      │      │      │      │
                                        │   Tables   ││      │      │      │      │
                                        │────────────││      │      │      │      │
                                        │id (PK)     ││      │      │      │      │
                                        │table_data  ││      │      │      │      │
                                        │  (JSONB)   ││      │      │      │      │
                                        └────────────┘│      │      │      │      │
                                             ┌────────┴────┐ │      │      │      │
                                             │   Charts    │ │      │      │      │
                                             │─────────────│ │      │      │      │
                                             │id (PK)      │ │      │      │      │
                                             │chart_data   │ │      │      │      │
                                             │  (JSONB)    │ │      │      │      │
                                             └─────────────┘ │      │      │      │
                                                  ┌──────────┴────┐ │      │      │
                                                  │  Narratives   │ │      │      │
                                                  │───────────────│ │      │      │
                                                  │id (PK)        │ │      │      │
                                                  │summary        │ │      │      │
                                                  │themes (ARRAY) │ │      │      │
                                                  └───────────────┘ │      │      │
                                                       ┌────────────┴────┐ │      │
                                                       │     Risks       │ │      │
                                                       │─────────────────│ │      │
                                                       │id (PK)          │ │      │
                                                       │name             │ │      │
                                                       │category         │ │      │
                                                       │pages (ARRAY)    │ │      │
                                                       └─────────────────┘ │      │
                                                            ┌──────────────┴────┐ │
                                                            │   Strategies      │ │
                                                            │───────────────────│ │
                                                            │id (PK)            │ │
                                                            │name               │ │
                                                            │pillars (ARRAY)    │ │
                                                            └───────────────────┘ │
                                                                 ┌────────────────┴────┐
                                                                 │     Entities        │
                                                                 │─────────────────────│
                                                                 │id (PK)              │
                                                                 │entity_type          │
                                                                 │name                 │
                                                                 └─────────────────────┘
```

### Hybrid Storage Strategy

| Entity | Storage Type | Reason |
|--------|--------------|--------|
| Companies | Relational | Unique, queryable |
| Reports (metadata) | Relational | Filterable, searchable |
| Reports (full data) | JSONB | Complete extraction backup |
| Sections | Relational | Hierarchical queries |
| KPIs | Relational | **Highly queryable** (filters, aggregations) |
| Tables | JSONB | Complex nested structure |
| Charts | JSONB | Flexible series data |
| Narratives | Relational + Array | Searchable with theme tags |
| Risks | Relational + Array | Filterable by category |
| Strategies | Relational + Array | Queryable with pillars |
| Entities | Relational | Groupable by type |

---

## 🔄 Request/Response Cycle

### Example: Upload Report

```
┌──────┐                ┌──────────┐              ┌──────────┐              ┌──────────┐
│Client│                │ FastAPI  │              │ Gemini   │              │PostgreSQL│
└──┬───┘                └────┬─────┘              └────┬─────┘              └────┬─────┘
   │                         │                         │                         │
   │ POST /reports           │                         │                         │
   │ (PDF file)              │                         │                         │
   ├────────────────────────►│                         │                         │
   │                         │                         │                         │
   │                         │ Validate file           │                         │
   │                         │ (type, size)            │                         │
   │                         │                         │                         │
   │                         │ Save PDF to disk        │                         │
   │                         │ /app/reports/{id}/      │                         │
   │                         │                         │                         │
   │                         │ Upload PDF              │                         │
   │                         ├────────────────────────►│                         │
   │                         │                         │                         │
   │                         │                         │ Process document        │
   │                         │                         │ (2-10 minutes)          │
   │                         │                         │                         │
   │                         │ Structured JSON         │                         │
   │                         │◄────────────────────────┤                         │
   │                         │                         │                         │
   │                         │ Validate with Pydantic  │                         │
   │                         │                         │                         │
   │                         │ Start transaction       │                         │
   │                         ├────────────────────────────────────────────────────►
   │                         │                         │ INSERT company          │
   │                         │                         │ INSERT report           │
   │                         │                         │ INSERT sections         │
   │                         │                         │ INSERT kpis             │
   │                         │                         │ INSERT tables           │
   │                         │                         │ ... (all entities)      │
   │                         │ Commit transaction      │                         │
   │                         │◄────────────────────────────────────────────────────┤
   │                         │                         │                         │
   │ 200 OK                  │                         │                         │
   │ {report_id, ...}        │                         │                         │
   │◄────────────────────────┤                         │                         │
   │                         │                         │                         │
```

---

## 🚀 Deployment Architecture

### Development
```
Developer Machine
├── Docker Desktop
│   ├── PostgreSQL (db)
│   ├── FastAPI (api) - Hot reload enabled
│   └── pgAdmin (pgadmin) - Database GUI
└── IDE (VS Code, etc.)
    └── Edit app/ files → Auto-reload
```

### Production
```
Server (Cloud VM / Kubernetes)
├── Docker Compose / K8s
│   ├── PostgreSQL (with persistent volume)
│   ├── FastAPI (multiple replicas)
│   └── Nginx/Traefik (reverse proxy, SSL)
├── Backups
│   └── Automated pg_dump
└── Monitoring
    ├── Logs (CloudWatch, ELK)
    └── Metrics (Prometheus, Grafana)
```

---

## 📦 Container Details

### FastAPI Container
- **Base**: python:3.11-slim
- **Build**: Multi-stage (builder + runtime)
- **User**: Non-root (appuser)
- **Ports**: 8000
- **Volumes**: `/app/reports`
- **Health Check**: HTTP GET /health every 30s
- **Restart**: unless-stopped

### PostgreSQL Container
- **Image**: postgres:16-alpine
- **Ports**: 5432
- **Volumes**: `postgres_data` (persistent)
- **Health Check**: pg_isready every 10s
- **Restart**: unless-stopped

### Migrations Container
- **Same as**: FastAPI
- **Command**: `alembic upgrade head`
- **Runs**: Once on startup
- **Restart**: no

---

## 🔒 Security Layers

```
┌─────────────────────────────────────────┐
│         Security Measures               │
├─────────────────────────────────────────┤
│ 1. Environment Variables (secrets)      │
│    ├─ GOOGLE_API_KEY                    │
│    └─ POSTGRES_PASSWORD                 │
│                                         │
│ 2. Network Isolation                    │
│    └─ Bridge network (containers only) │
│                                         │
│ 3. File Validation                      │
│    ├─ PDF type check                    │
│    └─ Size limits (100MB default)       │
│                                         │
│ 4. Non-root User                        │
│    └─ appuser (UID != 0)                │
│                                         │
│ 5. Input Validation                     │
│    └─ Pydantic models                   │
│                                         │
│ 6. SQL Injection Protection             │
│    └─ SQLAlchemy ORM (parameterized)    │
│                                         │
│ 7. Health Checks                        │
│    └─ Automatic restart on failure      │
└─────────────────────────────────────────┘
```

---

## 📈 Scalability Considerations

### Horizontal Scaling
```bash
# Scale API to 3 instances
docker-compose up -d --scale api=3

# Add load balancer (nginx)
# Distribute requests across instances
```

### Database Optimization
- Indexes on frequently queried columns
- Connection pooling (5 connections, 10 overflow)
- Read replicas for query-heavy workloads

### Storage
- Persistent volumes for database
- Object storage (S3) for PDFs at scale
- CDN for static assets

---

## 🎯 Performance Metrics

| Component | Metric | Target |
|-----------|--------|--------|
| API Response | Median | < 200ms |
| PDF Upload | Time | < 5s (for 100MB) |
| Gemini Processing | Time | 2-10 min (depends on size) |
| Database Query | Median | < 50ms |
| Health Check | Interval | 30s |
| Container Startup | Time | < 10s |

---

**Last Updated**: December 2024
