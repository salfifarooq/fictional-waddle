-- Migration: Create earnings transcript tables
-- Description: Adds tables for handling earnings calls and investor briefing transcripts

-- 1. Main earnings transcripts table
CREATE TABLE IF NOT EXISTS earnings_transcripts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_id UUID NOT NULL REFERENCES reports(id) ON DELETE CASCADE,
    company_name TEXT,
    event_type TEXT CHECK (event_type IN ('earnings_call', 'investor_briefing', 'analyst_day', 'capital_markets_day')),
    event_title TEXT,
    event_date DATE,
    fiscal_period TEXT,
    participants TEXT[],
    executives JSONB,
    analysts JSONB,
    call_duration_minutes INTEGER,
    prepared_remarks_summary TEXT,
    qa_summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_transcript_per_report UNIQUE(report_id)
);

-- 2. Transcript speakers table
CREATE TABLE IF NOT EXISTS transcript_speakers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    speaker_name TEXT NOT NULL,
    speaker_role TEXT CHECK (speaker_role IN ('executive', 'analyst', 'operator', 'unknown')),
    title TEXT,
    organization TEXT,
    statement_count INTEGER DEFAULT 0,
    word_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_speaker_per_transcript UNIQUE(transcript_id, speaker_name)
);

-- 3. Transcript statements table
CREATE TABLE IF NOT EXISTS transcript_statements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    speaker_id UUID REFERENCES transcript_speakers(id) ON DELETE SET NULL,
    statement_type TEXT CHECK (statement_type IN ('prepared_remarks', 'question', 'answer', 'follow_up', 'operator')),
    sequence_number INTEGER NOT NULL,
    text_content TEXT NOT NULL,
    page_number INTEGER,
    source_block_id UUID,
    topics_mentioned TEXT[],
    sentiment TEXT CHECK (sentiment IN ('positive', 'neutral', 'negative', 'mixed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_statement_sequence UNIQUE(transcript_id, sequence_number)
);

-- 4. Transcript topics table
CREATE TABLE IF NOT EXISTS transcript_topics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    topic_name TEXT NOT NULL,
    topic_category TEXT CHECK (topic_category IN ('deal', 'segment', 'guidance', 'strategy', 'risk', 'capital')),
    mention_count INTEGER DEFAULT 0,
    first_mentioned_by UUID REFERENCES transcript_speakers(id) ON DELETE SET NULL,
    summary_text TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. Transcript guidance table
CREATE TABLE IF NOT EXISTS transcript_guidance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    guidance_type TEXT CHECK (guidance_type IN ('ebitda', 'revenue', 'margin', 'capex', 'leverage', 'dividend', 'other')),
    metric_name TEXT NOT NULL,
    period_label TEXT,
    value_low NUMERIC,
    value_high NUMERIC,
    value_text TEXT,
    is_reaffirmed BOOLEAN DEFAULT FALSE,
    is_new BOOLEAN DEFAULT TRUE,
    speaker_id UUID REFERENCES transcript_speakers(id) ON DELETE SET NULL,
    page_number INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 6. Transcript deals table
CREATE TABLE IF NOT EXISTS transcript_deals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    deal_name TEXT NOT NULL,
    deal_type TEXT CHECK (deal_type IN ('acquisition', 'jv', 'disposal', 'partnership')),
    counterparty TEXT,
    deal_value NUMERIC,
    deal_value_text TEXT,
    ownership_stake NUMERIC,
    sector TEXT,
    status TEXT CHECK (status IN ('announced', 'completed', 'pending', 'expected')),
    expected_close DATE,
    key_terms_summary TEXT,
    page_number INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 7. Transcript metrics table
CREATE TABLE IF NOT EXISTS transcript_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    metric_name TEXT NOT NULL,
    metric_value NUMERIC,
    metric_text TEXT,
    context TEXT,
    speaker_id UUID REFERENCES transcript_speakers(id) ON DELETE SET NULL,
    page_number INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 8. Transcript Q&A pairs table
CREATE TABLE IF NOT EXISTS transcript_qa_pairs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,
    question_statement_id UUID REFERENCES transcript_statements(id) ON DELETE CASCADE,
    answer_statement_ids UUID[],
    analyst_name TEXT,
    analyst_firm TEXT,
    topic TEXT,
    question_summary TEXT,
    answer_summary TEXT,
    is_follow_up BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_earnings_transcripts_report ON earnings_transcripts(report_id);
CREATE INDEX idx_earnings_transcripts_event_date ON earnings_transcripts(event_date);
CREATE INDEX idx_earnings_transcripts_event_type ON earnings_transcripts(event_type);

CREATE INDEX idx_transcript_speakers_transcript ON transcript_speakers(transcript_id);
CREATE INDEX idx_transcript_speakers_role ON transcript_speakers(speaker_role);

CREATE INDEX idx_transcript_statements_transcript ON transcript_statements(transcript_id);
CREATE INDEX idx_transcript_statements_speaker ON transcript_statements(speaker_id);
CREATE INDEX idx_transcript_statements_type ON transcript_statements(statement_type);
CREATE INDEX idx_transcript_statements_sequence ON transcript_statements(transcript_id, sequence_number);

CREATE INDEX idx_transcript_topics_transcript ON transcript_topics(transcript_id);
CREATE INDEX idx_transcript_topics_category ON transcript_topics(topic_category);

CREATE INDEX idx_transcript_guidance_transcript ON transcript_guidance(transcript_id);
CREATE INDEX idx_transcript_guidance_type ON transcript_guidance(guidance_type);

CREATE INDEX idx_transcript_deals_transcript ON transcript_deals(transcript_id);
CREATE INDEX idx_transcript_deals_type ON transcript_deals(deal_type);

CREATE INDEX idx_transcript_metrics_transcript ON transcript_metrics(transcript_id);

CREATE INDEX idx_transcript_qa_pairs_transcript ON transcript_qa_pairs(transcript_id);
CREATE INDEX idx_transcript_qa_pairs_question ON transcript_qa_pairs(question_statement_id);
