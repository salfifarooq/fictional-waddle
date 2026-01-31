-- Migration: Create earnings call insights table
-- Description: Stores derived intelligence and interpretation from earnings call transcripts

CREATE TABLE IF NOT EXISTS earnings_call_insights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    transcript_id UUID NOT NULL REFERENCES earnings_transcripts(id) ON DELETE CASCADE,

    -- Flow and tone
    call_flow_summary TEXT,
    overall_tone VARCHAR(20) CHECK (overall_tone IN ('confident', 'cautious', 'defensive', 'mixed')),

    -- Emotional signals
    management_emotion JSONB,  -- { confidence, conviction, caution, defensiveness }
    analyst_emotion JSONB,     -- { pressure, skepticism, persistence }

    -- Key insights
    key_takeaways JSONB,       -- [ { point, evidence } ]
    unresolved_questions JSONB, -- [ { question, asked_by, status, evidence } ]
    commitments_made JSONB,    -- [ { commitment, owner, timing, evidence } ]
    follow_up_items JSONB,     -- [ { item, expected_update, evidence } ]

    -- Pressure and avoidance
    pressure_points JSONB,     -- [ { topic, description, evidence } ]
    avoided_topics JSONB,      -- [ "topic" ]

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),

    -- Ensure one insights record per transcript
    UNIQUE(transcript_id)
);

-- Index for fast lookup
CREATE INDEX idx_earnings_call_insights_transcript
ON earnings_call_insights(transcript_id);

-- Index for querying by tone
CREATE INDEX idx_earnings_call_insights_tone
ON earnings_call_insights(overall_tone);
