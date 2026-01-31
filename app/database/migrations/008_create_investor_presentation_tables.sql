-- Migration: Create investor presentation tables
-- Description: Tables for investor presentation documents with KPIs, segments, guidance, pipeline projects

-- A) Core investor presentation metadata
CREATE TABLE IF NOT EXISTS investor_presentations (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Metadata
    presentation_title VARCHAR(500),
    presentation_date DATE,
    fiscal_period VARCHAR(100),
    company_overview TEXT,
    investment_highlights TEXT,

    -- Financial summary
    currency_primary VARCHAR(10),
    revenue_current NUMERIC(20, 2),
    revenue_unit VARCHAR(20),
    net_income_current NUMERIC(20, 2),
    net_income_unit VARCHAR(20),
    total_assets NUMERIC(20, 2),
    total_assets_unit VARCHAR(20),
    market_cap NUMERIC(20, 2),
    market_cap_unit VARCHAR(20),

    -- Strategic info
    strategic_priorities TEXT,
    growth_drivers TEXT,
    competitive_advantages TEXT,
    esg_highlights TEXT,

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(report_id)
);

CREATE INDEX idx_investor_presentations_report_id ON investor_presentations(report_id);

-- B) KPIs and metrics
CREATE TABLE IF NOT EXISTS investor_kpis (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- KPI details
    kpi_name VARCHAR(255) NOT NULL,
    kpi_category VARCHAR(100),
    kpi_value VARCHAR(255),
    kpi_unit VARCHAR(50),
    previous_value VARCHAR(255),
    change_percent NUMERIC(10, 2),
    trend VARCHAR(50),
    description TEXT,

    -- Context
    time_period VARCHAR(100),
    comparison_period VARCHAR(100),

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_investor_kpis_report_id ON investor_kpis(report_id);
CREATE INDEX idx_investor_kpis_category ON investor_kpis(kpi_category);

-- C) Structured tables from presentation
CREATE TABLE IF NOT EXISTS investor_tables (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Table metadata
    table_title VARCHAR(500),
    table_category VARCHAR(100),
    table_type VARCHAR(100),

    -- Table structure (stored as JSONB for flexibility)
    headers JSONB,
    rows JSONB,

    -- Additional context
    notes TEXT,
    units VARCHAR(100),
    time_period VARCHAR(100),

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_investor_tables_report_id ON investor_tables(report_id);
CREATE INDEX idx_investor_tables_category ON investor_tables(table_category);

-- D) Business segments
CREATE TABLE IF NOT EXISTS investor_segments (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Segment details
    segment_name VARCHAR(255) NOT NULL,
    segment_description TEXT,

    -- Financial metrics
    revenue NUMERIC(20, 2),
    revenue_unit VARCHAR(20),
    revenue_growth_percent NUMERIC(10, 2),
    operating_profit NUMERIC(20, 2),
    operating_profit_unit VARCHAR(20),
    operating_margin_percent NUMERIC(10, 2),

    -- Additional metrics
    assets NUMERIC(20, 2),
    assets_unit VARCHAR(20),
    employees INTEGER,

    -- Strategic info
    key_projects TEXT,
    strategic_focus TEXT,

    -- Context
    time_period VARCHAR(100),

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_investor_segments_report_id ON investor_segments(report_id);
CREATE INDEX idx_investor_segments_name ON investor_segments(segment_name);

-- E) Forward-looking guidance
CREATE TABLE IF NOT EXISTS investor_guidance (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Guidance details
    guidance_type VARCHAR(100),
    metric_name VARCHAR(255) NOT NULL,
    guidance_value VARCHAR(255),
    guidance_range_low VARCHAR(255),
    guidance_range_high VARCHAR(255),
    unit VARCHAR(50),

    -- Context
    time_period VARCHAR(100),
    assumptions TEXT,
    confidence_level VARCHAR(50),

    -- Status
    is_new BOOLEAN DEFAULT false,
    is_reaffirmed BOOLEAN DEFAULT false,
    is_revised BOOLEAN DEFAULT false,
    previous_guidance VARCHAR(255),

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_investor_guidance_report_id ON investor_guidance(report_id);
CREATE INDEX idx_investor_guidance_type ON investor_guidance(guidance_type);

-- F) Pipeline projects
CREATE TABLE IF NOT EXISTS investor_pipeline_projects (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Project details
    project_name VARCHAR(500) NOT NULL,
    project_type VARCHAR(100),
    segment VARCHAR(100),
    location VARCHAR(255),
    description TEXT,

    -- Financial details
    total_investment NUMERIC(20, 2),
    investment_unit VARCHAR(20),
    investment_to_date NUMERIC(20, 2),
    expected_revenue NUMERIC(20, 2),
    expected_revenue_unit VARCHAR(20),
    expected_return_percent NUMERIC(10, 2),

    -- Timeline
    status VARCHAR(100),
    start_date DATE,
    expected_completion DATE,
    completion_percent NUMERIC(5, 2),

    -- Strategic context
    strategic_importance TEXT,
    key_milestones TEXT,

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_investor_pipeline_projects_report_id ON investor_pipeline_projects(report_id);
CREATE INDEX idx_investor_pipeline_projects_status ON investor_pipeline_projects(status);
CREATE INDEX idx_investor_pipeline_projects_segment ON investor_pipeline_projects(segment);

-- G) Key highlights
CREATE TABLE IF NOT EXISTS investor_highlights (
    id SERIAL PRIMARY KEY,
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Highlight details
    category VARCHAR(100),
    highlight_type VARCHAR(100),
    title VARCHAR(500),
    description TEXT,

    -- Associated metrics
    metric_value VARCHAR(255),
    metric_unit VARCHAR(50),

    -- Context
    time_period VARCHAR(100),
    significance TEXT,

    -- Evidence tracking
    page_number INTEGER,
    source_block_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_investor_highlights_report_id ON investor_highlights(report_id);
CREATE INDEX idx_investor_highlights_category ON investor_highlights(category);
