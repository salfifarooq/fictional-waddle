"""
Pydantic models for earnings call/investor briefing transcripts.
"""

from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


# ============================================================================
# Earnings Transcript Core Models
# ============================================================================


class ExecutiveInfo(BaseModel):
    """Executive participant information."""

    name: str
    title: str | None = None


class AnalystInfo(BaseModel):
    """Analyst participant information."""

    name: str
    firm: str | None = None


class EarningsTranscriptCore(BaseModel):
    """Core earnings transcript metadata."""

    company_name: str | None = None
    event_type: Literal[
        "earnings_call", "investor_briefing", "analyst_day", "capital_markets_day"
    ] | None = None
    event_title: str | None = None
    event_date: date | None = None
    fiscal_period: str | None = None
    participants: list[str] | None = None
    executives: list[ExecutiveInfo] | None = None
    analysts: list[AnalystInfo] | None = None
    call_duration_minutes: int | None = None
    prepared_remarks_summary: str | None = None
    qa_summary: str | None = None


# ============================================================================
# Transcript Speaker Models
# ============================================================================


class TranscriptSpeaker(BaseModel):
    """Individual speaker in a transcript."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    speaker_name: str
    speaker_role: Literal["executive", "analyst", "operator", "unknown"] | None = None
    title: str | None = None
    organization: str | None = None
    statement_count: int = 0
    word_count: int = 0
    created_at: datetime | None = None


# ============================================================================
# Transcript Statement Models
# ============================================================================


class TranscriptStatement(BaseModel):
    """Individual statement/turn in a transcript."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    speaker_id: UUID | None = None
    statement_type: Literal[
        "prepared_remarks", "question", "answer", "follow_up", "operator"
    ] | None = None
    sequence_number: int
    text_content: str
    page_number: int | None = None
    source_block_id: UUID | None = None
    topics_mentioned: list[str] | None = None
    sentiment: Literal["positive", "neutral", "negative", "mixed"] | None = None
    created_at: datetime | None = None


# ============================================================================
# Transcript Topic Models
# ============================================================================


class TranscriptTopic(BaseModel):
    """Key topic discussed in transcript."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    topic_name: str
    topic_category: Literal[
        "deal", "segment", "guidance", "strategy", "risk", "capital"
    ] | None = None
    mention_count: int = 0
    first_mentioned_by: UUID | None = None
    summary_text: str | None = None
    created_at: datetime | None = None


# ============================================================================
# Transcript Guidance Models
# ============================================================================


class TranscriptGuidance(BaseModel):
    """Forward-looking guidance statement."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    guidance_type: Literal[
        "ebitda", "revenue", "margin", "capex", "leverage", "dividend", "other"
    ] | None = None
    metric_name: str
    period_label: str | None = None
    value_low: float | None = None
    value_high: float | None = None
    value_text: str | None = None
    is_reaffirmed: bool = False
    is_new: bool = True
    speaker_id: UUID | None = None
    page_number: int | None = None
    created_at: datetime | None = None


# ============================================================================
# Transcript Deal Models
# ============================================================================


class TranscriptDeal(BaseModel):
    """M&A, JV, or transaction discussed in transcript."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    deal_name: str
    deal_type: Literal["acquisition", "jv", "disposal", "partnership"] | None = None
    counterparty: str | None = None
    deal_value: float | None = None
    deal_value_text: str | None = None
    ownership_stake: float | None = None
    sector: str | None = None
    status: Literal["announced", "completed", "pending", "expected"] | None = None
    expected_close: date | None = None
    key_terms_summary: str | None = None
    page_number: int | None = None
    created_at: datetime | None = None


# ============================================================================
# Transcript Metric Models
# ============================================================================


class TranscriptMetric(BaseModel):
    """Specific metric/number mentioned in transcript."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    metric_name: str
    metric_value: float | None = None
    metric_text: str | None = None
    context: str | None = None
    speaker_id: UUID | None = None
    page_number: int | None = None
    created_at: datetime | None = None


# ============================================================================
# Transcript Q&A Pair Models
# ============================================================================


class TranscriptQAPair(BaseModel):
    """Matched question and answer pair."""

    id: UUID | None = None
    transcript_id: UUID | None = None
    question_statement_id: UUID | None = None
    answer_statement_ids: list[UUID] | None = None
    analyst_name: str | None = None
    analyst_firm: str | None = None
    topic: str | None = None
    question_summary: str | None = None
    answer_summary: str | None = None
    is_follow_up: bool = False
    created_at: datetime | None = None


# ============================================================================
# Combined Response Models
# ============================================================================


class EarningsTranscriptFull(BaseModel):
    """Full earnings transcript with all related data."""

    core: EarningsTranscriptCore
    speakers: list[TranscriptSpeaker] = []
    statements: list[TranscriptStatement] = []
    topics: list[TranscriptTopic] = []
    guidance: list[TranscriptGuidance] = []
    deals: list[TranscriptDeal] = []
    metrics: list[TranscriptMetric] = []
    qa_pairs: list[TranscriptQAPair] = []

    @field_validator('speakers', 'statements', 'topics', 'guidance', 'deals', 'metrics', 'qa_pairs', mode='before')
    @classmethod
    def convert_none_to_empty_list(cls, v):
        """Convert None values to empty lists."""
        return v if v is not None else []
