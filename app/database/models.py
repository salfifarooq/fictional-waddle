"""SQLAlchemy ORM models for annual report database."""

from datetime import datetime
from typing import List
from uuid import UUID

from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base

# Import rating report models to ensure they're registered with SQLAlchemy
from app.database.rating_models import (  # noqa: F401
    RatingReport,
    RatingDriver,
    RatingMetric,
    RatingMetricValue,
    RatingScorecardFactor,
    RatingPeer,
    RatingPeerMetric,
    RatingLiquidity,
    RatingESGScores,
    RatingHistory,
)

# Import debt presentation models to ensure they're registered with SQLAlchemy
from app.database.debt_models import (  # noqa: F401
    DebtPresentation,
    DebtInstrument,
    DebtUseOfProceeds,
    DebtCapitalStructure,
    DebtMaturityBucket,
    DebtLiquidityPosition,
    DebtInvestorHighlight,
)

# Import earnings transcript models to ensure they're registered with SQLAlchemy
from app.database.transcript_models import (  # noqa: F401
    EarningsTranscript,
    TranscriptSpeaker,
    TranscriptStatement,
    TranscriptQAPair,
    TranscriptTopic,
    TranscriptGuidance,
    TranscriptMetric,
    TranscriptDeal,
    EarningsCallInsight,
)


class Company(Base):
    """Company table - stores unique companies."""

    __tablename__ = "companies"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=text("NOW()"),
        onupdate=datetime.utcnow,
    )

    # Relationships
    reports: Mapped[List["Report"]] = relationship(
        "Report", back_populates="company", cascade="all, delete-orphan"
    )
    chat_sessions: Mapped[List["ChatSession"]] = relationship(
        "ChatSession", back_populates="company", cascade="all, delete-orphan"
    )
    document_chunks: Mapped[List["DocumentChunk"]] = relationship(
        "DocumentChunk", back_populates="company", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Company(id={self.id}, name={self.name})>"


class Report(Base):
    """Report table - core metadata for annual reports and rating reports."""

    __tablename__ = "reports"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    company_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("companies.id"), nullable=True
    )
    title: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    report_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default="annual_report"
    )
    document_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default="annual_report"
    )
    fiscal_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    currency_primary: Mapped[str | None] = mapped_column(String(10), nullable=True)
    total_pages: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_file_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    processing_status: Mapped[str] = mapped_column(
        String(50), nullable=False, default="pending"
    )
    processing_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )
    processed_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True), nullable=True
    )

    # Full extracted data as JSONB
    raw_extraction: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    # Embedding status for RAG
    embedding_status: Mapped[str | None] = mapped_column(
        String(50), nullable=True, default="pending"
    )
    embedded_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(timezone=True), nullable=True
    )

    # Relationships
    company: Mapped["Company"] = relationship("Company", back_populates="reports")
    document_chunks: Mapped[List["DocumentChunk"]] = relationship(
        "DocumentChunk", back_populates="report", cascade="all, delete-orphan"
    )
    sections: Mapped[List["Section"]] = relationship(
        "Section", back_populates="report", cascade="all, delete-orphan"
    )
    kpis: Mapped[List["KPI"]] = relationship(
        "KPI", back_populates="report", cascade="all, delete-orphan"
    )
    tables: Mapped[List["ReportTable"]] = relationship(
        "ReportTable", back_populates="report", cascade="all, delete-orphan"
    )
    charts: Mapped[List["Chart"]] = relationship(
        "Chart", back_populates="report", cascade="all, delete-orphan"
    )
    narratives: Mapped[List["Narrative"]] = relationship(
        "Narrative", back_populates="report", cascade="all, delete-orphan"
    )
    risks: Mapped[List["Risk"]] = relationship(
        "Risk", back_populates="report", cascade="all, delete-orphan"
    )
    strategies: Mapped[List["Strategy"]] = relationship(
        "Strategy", back_populates="report", cascade="all, delete-orphan"
    )
    entities: Mapped[List["Entity"]] = relationship(
        "Entity", back_populates="report", cascade="all, delete-orphan"
    )
    rating_report: Mapped["RatingReport | None"] = relationship(
        "RatingReport", back_populates="report", uselist=False, cascade="all, delete-orphan"
    )

    __table_args__ = (
        CheckConstraint(
            "processing_status IN ('pending', 'processing', 'completed', 'failed')",
            name="valid_status",
        ),
        CheckConstraint(
            "document_type IN ('annual_report', 'rating_report', 'financial_statement', 'investor_presentation')",
            name="valid_document_type",
        ),
    )

    def __repr__(self) -> str:
        return f"<Report(id={self.id}, title={self.title}, status={self.processing_status})>"


class Section(Base):
    """Section table - hierarchical sections of the report."""

    __tablename__ = "sections"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    level: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    section_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    page_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    page_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    parent_section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="sections")
    parent: Mapped["Section | None"] = relationship(
        "Section", remote_side=[id], back_populates="children"
    )
    children: Mapped[List["Section"]] = relationship(
        "Section", back_populates="parent"
    )

    def __repr__(self) -> str:
        return f"<Section(id={self.id}, title={self.title}, type={self.section_type})>"


class KPI(Base):
    """KPI table - key performance indicators."""

    __tablename__ = "kpis"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    original_label: Mapped[str | None] = mapped_column(String(500), nullable=True)
    value_numeric: Mapped[float | None] = mapped_column(
        nullable=True
    )  # DECIMAL(20, 4) handled by SQLAlchemy as float
    value_text: Mapped[str | None] = mapped_column(String(500), nullable=True)
    unit: Mapped[str | None] = mapped_column(String(50), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    fiscal_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    period: Mapped[str] = mapped_column(String(50), nullable=False, default="full_year")
    section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    source_block_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="kpis")

    def __repr__(self) -> str:
        return f"<KPI(id={self.id}, name={self.name}, value_numeric={self.value_numeric})>"


class ReportTable(Base):
    """Report table - tables from the report stored as JSONB."""

    __tablename__ = "report_tables"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    table_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="tables")

    def __repr__(self) -> str:
        return f"<ReportTable(id={self.id}, title={self.title})>"


class Chart(Base):
    """Chart table - charts from the report stored as JSONB."""

    __tablename__ = "charts"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    chart_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    chart_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="charts")

    def __repr__(self) -> str:
        return f"<Chart(id={self.id}, title={self.title}, type={self.chart_type})>"


class Narrative(Base):
    """Narrative table - narrative sections with summaries."""

    __tablename__ = "narratives"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    page_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    page_end: Mapped[int | None] = mapped_column(Integer, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    themes: Mapped[list[str] | None] = mapped_column(ARRAY(String(100)), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="narratives")

    def __repr__(self) -> str:
        return f"<Narrative(id={self.id}, title={self.title})>"


class Risk(Base):
    """Risk table - risk items from risk management sections."""

    __tablename__ = "risks"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    mitigation: Mapped[str | None] = mapped_column(Text, nullable=True)
    risk_category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    likelihood: Mapped[str | None] = mapped_column(String(100), nullable=True)
    impact: Mapped[str | None] = mapped_column(String(100), nullable=True)
    section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    page_numbers: Mapped[list[int] | None] = mapped_column(
        ARRAY(Integer), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="risks")

    def __repr__(self) -> str:
        return f"<Risk(id={self.id}, name={self.name}, category={self.risk_category})>"


class Strategy(Base):
    """Strategy table - strategic initiatives and pillars."""

    __tablename__ = "strategies"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    pillars: Mapped[list[str] | None] = mapped_column(
        ARRAY(String(500)), nullable=True
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    time_horizon: Mapped[str | None] = mapped_column(String(100), nullable=True)
    section_id: Mapped[str | None] = mapped_column(
        String(100), ForeignKey("sections.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="strategies")

    def __repr__(self) -> str:
        return f"<Strategy(id={self.id}, name={self.name})>"


class Entity(Base):
    """Entity table - business segments, geographies, and partners."""

    __tablename__ = "entities"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="entities")

    __table_args__ = (
        CheckConstraint(
            "entity_type IN ('segment', 'geography', 'partner')",
            name="valid_entity_type",
        ),
    )

    def __repr__(self) -> str:
        return f"<Entity(id={self.id}, type={self.entity_type}, name={self.name})>"


# ============================================================================
# Chat and RAG Models
# ============================================================================


class DocumentChunk(Base):
    """Document chunks for RAG - stores text chunks with embeddings."""

    __tablename__ = "document_chunks"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )
    company_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    chunk_type: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list | None] = mapped_column(ARRAY(Float), nullable=True)  # Stored as float array
    chunk_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="document_chunks")
    company: Mapped["Company"] = relationship("Company", back_populates="document_chunks")

    def __repr__(self) -> str:
        return f"<DocumentChunk(id={self.id}, type={self.chunk_type}, tokens={self.token_count})>"


class ChatSession(Base):
    """Chat session for a company."""

    __tablename__ = "chat_sessions"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    company_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True),
        server_default=text("NOW()"),
        onupdate=datetime.utcnow,
    )

    # Relationships
    company: Mapped["Company"] = relationship("Company", back_populates="chat_sessions")
    messages: Mapped[List["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="session", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<ChatSession(id={self.id}, company_id={self.company_id})>"


class ChatMessage(Base):
    """Individual chat message within a session."""

    __tablename__ = "chat_messages"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    session_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user, assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    sources: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    message_metadata: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    session: Mapped["ChatSession"] = relationship("ChatSession", back_populates="messages")

    def __repr__(self) -> str:
        return f"<ChatMessage(id={self.id}, role={self.role})>"
