-- Migration: Add earnings_transcript to valid document types
-- Description: Updates the check constraint on reports table to include earnings_transcript

-- Drop the old constraint
ALTER TABLE reports DROP CONSTRAINT IF EXISTS valid_document_type;

-- Add the new constraint with earnings_transcript included
ALTER TABLE reports ADD CONSTRAINT valid_document_type
  CHECK (document_type IN ('annual_report', 'rating_report', 'debt_presentation', 'financial_statement', 'investor_presentation', 'earnings_transcript'));
