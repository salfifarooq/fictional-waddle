-- Migration: Create debt presentation tables
-- Description: Adds tables for debt/sukuk investor presentations (third semantic module)

-- ============================================================================
-- Debt Presentations (Header for the module)
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_presentations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,

    -- Issuer information
    issuer_name TEXT,
    group_name TEXT,
    presentation_title TEXT,
    presentation_date DATE,
    currency_primary TEXT,
    jurisdiction TEXT,
    format TEXT, -- "Eurobond", "Sukuk", "Hybrid", "Syndicated Loan"

    -- Ratings
    rating_agencies TEXT[],
    issuer_ratings TEXT[],
    instrument_ratings TEXT[],
    outlook_summary TEXT,

    -- Key narratives
    key_credit_highlights TEXT,
    funding_strategy_summary TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_presentations_report_id ON debt_presentations(report_id);

-- ============================================================================
-- Debt Instruments (Bonds, Sukuk, Loans)
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_instruments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    debt_presentation_id UUID NOT NULL REFERENCES debt_presentations(id) ON DELETE CASCADE,

    -- Basic info
    name TEXT,
    instrument_type TEXT, -- "Sukuk", "Senior Unsecured Bond", "Hybrid", "RCF"
    sub_type TEXT, -- "Green Sukuk", "Subordinated Hybrid", etc.
    isin TEXT,
    issue_date DATE,
    maturity_date DATE,
    currency TEXT,
    issue_size NUMERIC,
    issue_size_text TEXT,

    -- Pricing
    coupon_type TEXT, -- "Fixed", "Floating", "Profit Rate"
    coupon_rate NUMERIC,
    benchmark TEXT, -- "UST 5Y", "SOFR", etc.
    spread_bps NUMERIC,
    day_count TEXT,

    -- Structure
    ranking TEXT, -- "Senior Unsecured", "Subordinated"
    guarantee_type TEXT,
    governing_law TEXT,
    listing TEXT, -- "ADX", "LSE", "Nasdaq Dubai"

    -- Green/Sustainable
    green_or_sustainable BOOLEAN DEFAULT FALSE,
    framework_name TEXT,

    -- Additional details
    use_of_proceeds_summary TEXT,
    covenants_summary TEXT,
    call_structure_text TEXT,

    page_start INTEGER,
    page_end INTEGER,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_instruments_presentation_id ON debt_instruments(debt_presentation_id);
CREATE INDEX idx_debt_instruments_maturity_date ON debt_instruments(maturity_date);
CREATE INDEX idx_debt_instruments_instrument_type ON debt_instruments(instrument_type);
CREATE INDEX idx_debt_instruments_green ON debt_instruments(green_or_sustainable) WHERE green_or_sustainable = TRUE;

-- ============================================================================
-- Use of Proceeds (Structured allocation)
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_use_of_proceeds (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    debt_instrument_id UUID NOT NULL REFERENCES debt_instruments(id) ON DELETE CASCADE,

    category TEXT, -- "Refinance existing debt", "Growth capex", "Green projects"
    description TEXT,
    allocation_pct NUMERIC,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_use_of_proceeds_instrument_id ON debt_use_of_proceeds(debt_instrument_id);

-- ============================================================================
-- Capital Structure & Leverage Snapshot
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_capital_structure (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    debt_presentation_id UUID NOT NULL REFERENCES debt_presentations(id) ON DELETE CASCADE,

    snapshot_date DATE,

    -- Balance sheet
    total_debt NUMERIC,
    cash_and_equivalents NUMERIC,
    net_debt NUMERIC,
    total_assets NUMERIC,
    total_equity NUMERIC,

    -- Leverage ratios
    gross_debt_to_assets NUMERIC,
    net_debt_to_ebitda NUMERIC,
    ebitda_to_interest NUMERIC,
    secured_debt_to_assets NUMERIC,
    ltv_pct NUMERIC,

    -- Debt composition
    fixed_pct NUMERIC,
    floating_pct NUMERIC,
    avg_maturity_years NUMERIC,
    cost_of_debt_pct NUMERIC,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_capital_structure_presentation_id ON debt_capital_structure(debt_presentation_id);
CREATE INDEX idx_debt_capital_structure_snapshot_date ON debt_capital_structure(snapshot_date);

-- ============================================================================
-- Maturity Profile (Maturity wall bars by year)
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_maturity_buckets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    debt_presentation_id UUID NOT NULL REFERENCES debt_presentations(id) ON DELETE CASCADE,

    year_label TEXT, -- "2025", "2026", ">2031"
    amount NUMERIC,
    amount_unit TEXT, -- "USD mn"
    instrument_group TEXT, -- "Sukuk", "Bank Debt", "Hybrid", "RCF"

    source_block_id VARCHAR(100),
    page_number INTEGER,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_maturity_buckets_presentation_id ON debt_maturity_buckets(debt_presentation_id);
CREATE INDEX idx_debt_maturity_buckets_year ON debt_maturity_buckets(year_label);

-- ============================================================================
-- Liquidity Positions
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_liquidity_positions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    debt_presentation_id UUID NOT NULL REFERENCES debt_presentations(id) ON DELETE CASCADE,

    snapshot_date DATE,
    total_liquidity NUMERIC,
    cash_unrestricted NUMERIC,
    undrawn_facilities NUMERIC,
    rcf_available NUMERIC,
    notes TEXT,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_liquidity_positions_presentation_id ON debt_liquidity_positions(debt_presentation_id);
CREATE INDEX idx_debt_liquidity_positions_snapshot_date ON debt_liquidity_positions(snapshot_date);

-- ============================================================================
-- Debt Investor Highlights (Key messages)
-- ============================================================================

CREATE TABLE IF NOT EXISTS debt_investor_highlights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    debt_presentation_id UUID NOT NULL REFERENCES debt_presentations(id) ON DELETE CASCADE,

    category TEXT, -- "credit_strength", "funding_strategy", "liquidity", "leverage_policy"
    ordinal INTEGER,
    text_body TEXT,

    source_block_id VARCHAR(100),
    page_number INTEGER,

    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_debt_investor_highlights_presentation_id ON debt_investor_highlights(debt_presentation_id);
CREATE INDEX idx_debt_investor_highlights_category ON debt_investor_highlights(category);
