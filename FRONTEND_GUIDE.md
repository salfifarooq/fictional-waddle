# Annual Reports Analyzer - Frontend UI Guide

## Quick Start

The frontend UI is now running and accessible at:

**🌐 http://localhost:3000**

## What You Can Do

### 1. View Reports List
- Navigate to http://localhost:3000
- See all uploaded annual reports in a grid view
- Each card shows:
  - Report title
  - Company name
  - Fiscal year
  - Currency
  - Number of pages
  - Processing status

### 2. Upload New Report
- Click "Upload" in the navigation bar
- Drag and drop a PDF file or click to browse
- Maximum file size: 100MB
- The system will:
  - Upload the PDF
  - Extract data using AI (Gemini)
  - Process KPIs, charts, tables, narratives, risks, and strategies
  - Redirect you to the report details page

### 3. View Report Details
- Click on any report card
- See comprehensive analysis including:
  - **KPIs**: Key performance indicators with values and units
  - **Charts**: Interactive line charts showing trends over time
  - **Narratives**: Summaries with themes
  - **Risks**: Risk analysis with likelihood and impact
  - **Strategies**: Strategic initiatives with pillars
  - **Tables**: Financial tables with structured data

## Architecture

```
Frontend (React)  →  Backend API (FastAPI)  →  Database (PostgreSQL)
http://localhost:3000   http://localhost:8001     localhost:5433
```

## Container Status

Check all services:
```bash
cd docker
docker compose ps
```

Expected output:
- `annual_reports_frontend` - Running on port 3000
- `annual_reports_api` - Running on port 8001
- `annual_reports_db` - Running on port 5433

## Stopping/Starting Services

Stop all services:
```bash
cd docker
docker compose down
```

Start all services:
```bash
cd docker
docker compose up -d
```

Start only frontend:
```bash
cd docker
docker compose up -d frontend
```

View logs:
```bash
# All services
docker compose logs -f

# Frontend only
docker compose logs -f frontend

# API only
docker compose logs -f api
```

## Development Mode (Optional)

For frontend development with hot reload:

```bash
cd frontend
npm install
npm run dev
```

This will start the dev server at http://localhost:5173

## Troubleshooting

### Frontend not loading?
1. Check container is running: `docker compose ps`
2. Check logs: `docker compose logs frontend`
3. Verify port 3000 is not in use: `lsof -i :3000`

### API errors?
1. Check backend is running: `docker compose ps api`
2. Check backend logs: `docker compose logs api`
3. Verify API is accessible: `curl http://localhost:8001/health`

### No data showing?
1. Upload a report first via the Upload page
2. Check database has data: `docker compose exec db psql -U postgres -d annual_reports -c "SELECT COUNT(*) FROM reports;"`

## Features Breakdown

### Reports List Page
- Grid layout with report cards
- Status badges (completed, processing, failed)
- Company and fiscal year filtering
- Responsive design

### Report Detail Page
- **KPI Cards**: Display up to 8 key metrics with values and units
- **Interactive Charts**: Line charts with Recharts library showing time series data
- **Narratives Section**: CEO statements and strategic narratives with theme tags
- **Risk Analysis**: Categorized risks with mitigation strategies
- **Strategic Initiatives**: Company strategies with pillars and time horizons
- **Financial Tables**: Structured data tables with headers and rows

### Upload Page
- Drag-and-drop interface
- File validation (PDF only)
- Real-time upload progress
- Processing status indicators
- Automatic redirect on success

## Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **React Router** - Navigation
- **TanStack Query** - Data fetching
- **Recharts** - Data visualization
- **Axios** - HTTP client
- **Lucide React** - Icons
- **Nginx** - Production web server

## Next Steps

1. **Upload a report**: Go to http://localhost:3000/upload
2. **View the analysis**: Click on the processed report
3. **Explore the data**: Navigate through KPIs, charts, and tables

Enjoy analyzing your annual reports! 📊
