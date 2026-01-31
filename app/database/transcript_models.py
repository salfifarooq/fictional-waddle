"""SQLAlchemy ORM models for earnings transcripts."""

from datetime import datetime
from typing import List
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
    ARRAY,
)
from sqlalchemy.dialects.postgresql import DATE, JSONB, TIMESTAMP, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class EarningsTranscript(Base):
    """Earnings transcript table - core metadata."""

    __tablename__ = "earnings_transcripts"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
    )
    company_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    event_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    event_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    event_date: Mapped[datetime | None] = mapped_column(DATE, nullable=True)
    fiscal_period: Mapped[str | None] = mapped_column(Text, nullable=True)
    participants: Mapped[list | None] = mapped_column(ARRAY(Text), nullable=True)
    executives: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    analysts: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    call_duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prepared_remarks_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    qa_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    speakers: Mapped[List["TranscriptSpeaker"]] = relationship(
        "TranscriptSpeaker", back_populates="transcript", cascade="all, delete-orphan"
    )
    statements: Mapped[List["TranscriptStatement"]] = relationship(
        "TranscriptStatement", back_populates="transcript", cascade="all, delete-orphan"
    )
    qa_pairs: Mapped[List["TranscriptQAPair"]] = relationship(
        "TranscriptQAPair", back_populates="transcript", cascade="all, delete-orphan"
    )
    topics: Mapped[List["TranscriptTopic"]] = relationship(
        "TranscriptTopic", back_populates="transcript", cascade="all, delete-orphan"
    )
    guidance: Mapped[List["TranscriptGuidance"]] = relationship(
        "TranscriptGuidance", back_populates="transcript", cascade="all, delete-orphan"
    )
    metrics: Mapped[List["TranscriptMetric"]] = relationship(
        "TranscriptMetric", back_populates="transcript", cascade="all, delete-orphan"
    )
    deals: Mapped[List["TranscriptDeal"]] = relationship(
        "TranscriptDeal", back_populates="transcript", cascade="all, delete-orphan"
    )
    insights: Mapped["EarningsCallInsight"] = relationship(
        "EarningsCallInsight", back_populates="transcript", uselist=False
    )

    def __repr__(self) -> str:
        return f"<EarningsTranscript(id={self.id}, event_title={self.event_title})>"


class TranscriptSpeaker(Base):
    """Transcript speakers table - participants in the call."""

    __tablename__ = "transcript_speakers"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    speaker_name: Mapped[str] = mapped_column(Text, nullable=False)
    speaker_role: Mapped[str | None] = mapped_column(Text, nullable=True)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    organization: Mapped[str | None] = mapped_column(Text, nullable=True)
    statement_count: Mapped[int] = mapped_column(Integer, server_default=text("0"), nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, server_default=text("0"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="speakers"
    )

    __table_args__ = (
        CheckConstraint(
            "speaker_role IN ('executive', 'analyst', 'operator', 'unknown')",
            name="valid_speaker_role",
        ),
    )

    def __repr__(self) -> str:
        return f"<TranscriptSpeaker(id={self.id}, name={self.speaker_name})>"


class TranscriptStatement(Base):
    """Transcript statements table - individual statements during call."""

    __tablename__ = "transcript_statements"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    speaker_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("transcript_speakers.id", ondelete="SET NULL"),
        nullable=True,
    )
    statement_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    text_content: Mapped[str] = mapped_column(Text, nullable=False)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_block_id: Mapped[UUID | None] = mapped_column(PG_UUID(as_uuid=True), nullable=True)
    topics_mentioned: Mapped[list | None] = mapped_column(ARRAY(Text), nullable=True)
    sentiment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="statements"
    )

    __table_args__ = (
        CheckConstraint(
            "statement_type IN ('prepared_remarks', 'question', 'answer', 'follow_up', 'operator')",
            name="valid_statement_type",
        ),
        CheckConstraint(
            "sentiment IN ('positive', 'neutral', 'negative', 'mixed')",
            name="valid_sentiment",
        ),
    )

    def __repr__(self) -> str:
        return f"<TranscriptStatement(id={self.id}, sequence={self.sequence_number})>"


class TranscriptQAPair(Base):
    """Transcript Q&A pairs table - analyst questions and management answers."""

    __tablename__ = "transcript_qa_pairs"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    question_statement_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("transcript_statements.id", ondelete="CASCADE"),
        nullable=True,
    )
    answer_statement_ids: Mapped[list | None] = mapped_column(ARRAY(PG_UUID(as_uuid=True)), nullable=True)
    analyst_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    analyst_firm: Mapped[str | None] = mapped_column(Text, nullable=True)
    topic: Mapped[str | None] = mapped_column(Text, nullable=True)
    question_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_follow_up: Mapped[bool] = mapped_column(server_default=text("false"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="qa_pairs"
    )

    def __repr__(self) -> str:
        return f"<TranscriptQAPair(id={self.id}, analyst={self.analyst_name})>"


class TranscriptTopic(Base):
    """Transcript topics table - main topics discussed."""

    __tablename__ = "transcript_topics"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    topic_name: Mapped[str] = mapped_column(Text, nullable=False)
    topic_category: Mapped[str | None] = mapped_column(Text, nullable=True)
    mention_count: Mapped[int] = mapped_column(Integer, server_default=text("0"), nullable=False)
    first_mentioned_by: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("transcript_speakers.id", ondelete="SET NULL"),
        nullable=True,
    )
    summary_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="topics"
    )

    __table_args__ = (
        CheckConstraint(
            "topic_category IN ('deal', 'segment', 'guidance', 'strategy', 'risk', 'capital')",
            name="valid_topic_category",
        ),
    )

    def __repr__(self) -> str:
        return f"<TranscriptTopic(id={self.id}, topic={self.topic_name})>"


class TranscriptGuidance(Base):
    """Transcript guidance table - forward-looking statements."""

    __tablename__ = "transcript_guidance"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    guidance_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    metric_name: Mapped[str] = mapped_column(Text, nullable=False)
    period_label: Mapped[str | None] = mapped_column(Text, nullable=True)
    value_low: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    value_high: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    value_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_reaffirmed: Mapped[bool] = mapped_column(server_default=text("false"), nullable=False)
    is_new: Mapped[bool] = mapped_column(server_default=text("true"), nullable=False)
    speaker_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("transcript_speakers.id", ondelete="SET NULL"),
        nullable=True,
    )
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="guidance"
    )

    __table_args__ = (
        CheckConstraint(
            "guidance_type IN ('ebitda', 'revenue', 'margin', 'capex', 'leverage', 'dividend', 'other')",
            name="valid_guidance_type",
        ),
    )

    def __repr__(self) -> str:
        return f"<TranscriptGuidance(id={self.id}, metric={self.metric_name})>"


class TranscriptMetric(Base):
    """Transcript metrics table - financial and operational metrics mentioned."""

    __tablename__ = "transcript_metrics"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    metric_name: Mapped[str] = mapped_column(Text, nullable=False)
    metric_value: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    metric_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    context: Mapped[str | None] = mapped_column(Text, nullable=True)
    speaker_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("transcript_speakers.id", ondelete="SET NULL"),
        nullable=True,
    )
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="metrics"
    )

    def __repr__(self) -> str:
        return f"<TranscriptMetric(id={self.id}, metric={self.metric_name})>"


class TranscriptDeal(Base):
    """Transcript deals table - M&A, partnerships, and other deals mentioned."""

    __tablename__ = "transcript_deals"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
    )
    deal_name: Mapped[str] = mapped_column(Text, nullable=False)
    deal_type: Mapped[str | None] = mapped_column(Text, nullable=True)
    counterparty: Mapped[str | None] = mapped_column(Text, nullable=True)
    deal_value: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    deal_value_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    ownership_stake: Mapped[float | None] = mapped_column(Numeric, nullable=True)
    sector: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_close: Mapped[datetime | None] = mapped_column(DATE, nullable=True)
    key_terms_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="deals"
    )

    __table_args__ = (
        CheckConstraint(
            "deal_type IN ('acquisition', 'jv', 'disposal', 'partnership')",
            name="valid_deal_type",
        ),
        CheckConstraint(
            "status IN ('announced', 'completed', 'pending', 'expected')",
            name="valid_deal_status",
        ),
    )

    def __repr__(self) -> str:
        return f"<TranscriptDeal(id={self.id}, deal={self.deal_name})>"


class EarningsCallInsight(Base):
    """Earnings call insights table - interpretive intelligence layer."""

    __tablename__ = "earnings_call_insights"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    transcript_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("earnings_transcripts.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    call_flow_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    overall_tone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    management_emotion: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    analyst_emotion: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    key_takeaways: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    unresolved_questions: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    commitments_made: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    follow_up_items: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    pressure_points: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    avoided_topics: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=text("NOW()"),
        onupdate=datetime.utcnow,
    )

    # Relationships
    transcript: Mapped["EarningsTranscript"] = relationship(
        "EarningsTranscript", back_populates="insights"
    )

    __table_args__ = (
        CheckConstraint(
            "overall_tone IN ('confident', 'cautious', 'defensive', 'mixed')",
            name="valid_overall_tone",
        ),
    )

    def __repr__(self) -> str:
        return f"<EarningsCallInsight(id={self.id}, transcript_id={self.transcript_id})>"
