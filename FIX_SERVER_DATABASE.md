# Fix Server Database - Missing Tables Issue

## Problem
The alembic_version table shows migration 006 is applied, but NO tables actually exist in the database.

## Solution

Run these commands on your deployed server:

### Step 1: Connect to your server
```bash
ssh your-user@143.110.253.10
cd /path/to/Aldar-Backend
```

### Step 2: Pull latest code
```bash
git pull origin main
```

### Step 3: Reset database and run migrations
```bash
# Stop the containers
docker-compose down

# Remove the database volume (this will delete all data)
docker volume rm aldar-backend_postgres_data

# Start fresh with migrations
docker-compose up -d
make migrate

# Restart to ensure everything is loaded
docker-compose restart
```

### Alternative: Keep existing data and force migrations

If you have important data in the database:

```bash
# Connect to database container
docker exec -it annual_reports_db psql -U postgres -d annual_reports

# Inside psql:
# Drop and recreate alembic_version table
DROP TABLE alembic_version;

# Exit psql
\q

# Now run migrations from scratch
make migrate
```

## What Will Happen

After running these steps, all tables will be created:

**Base tables (Migration 001-002):**
- reports
- companies
- pages
- text_blocks
- rating_reports
- rating_entities
- rating_actions

**Investor presentations (Migration 003):**
- investor_presentations
- investor_kpis
- investor_segments
- investor_guidance
- investor_pipeline_projects
- investor_highlights
- investor_tables

**Debt presentations (Migration 005):**
- debt_presentations
- debt_instruments
- debt_use_of_proceeds
- debt_capital_structure
- debt_maturity_buckets
- debt_liquidity_positions
- debt_investor_highlights

**Earnings transcripts (Migration 006):**
- earnings_transcripts
- transcript_speakers
- transcript_statements
- transcript_topics
- transcript_guidance
- transcript_deals
- transcript_metrics
- transcript_qa_pairs

## After Migrations Complete

You'll need to re-upload any documents because the old uploads failed to save to the missing tables.

## Verify It Worked

Run this to check:
```bash
docker exec annual_reports_db psql -U postgres -d annual_reports -c "\dt"
```

You should see 30+ tables listed.
