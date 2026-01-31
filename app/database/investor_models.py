"""SQLAlchemy ORM models for investor presentation data."""

from datetime import date, datetime
from typing import List
from uuid import UUID

from sqlalchemy import (
    Boolean,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class InvestorPresentation(Base):
    """Investor presentation header - one per investor deck."""

    __tablename__ = "investor_presentations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, unique=True
    )

    # Metadata
    presentation_title: Mapped[str | None] = mapped_column(String(500))
    presentation_date: Mapped[date | None] = mapped_column(Date)
    fiscal_period: Mapped[str | None] = mapped_column(String(100))
    company_overview: Mapped[str | None] = mapped_column(Text)
    investment_highlights: Mapped[str | None] = mapped_column(Text)

    # Financial summary
    currency_primary: Mapped[str | None] = mapped_column(String(10))
    revenue_current: Mapped[float | None] = mapped_column(Numeric(20, 2))
    revenue_unit: Mapped[str | None] = mapped_column(String(20))
    net_income_current: Mapped[float | None] = mapped_column(Numeric(20, 2))
    net_income_unit: Mapped[str | None] = mapped_column(String(20))
    total_assets: Mapped[float | None] = mapped_column(Numeric(20, 2))
    total_assets_unit: Mapped[str | None] = mapped_column(String(20))
    market_cap: Mapped[float | None] = mapped_column(Numeric(20, 2))
    market_cap_unit: Mapped[str | None] = mapped_column(String(20))

    # Strategic info
    strategic_priorities: Mapped[str | None] = mapped_column(Text)
    growth_drivers: Mapped[str | None] = mapped_column(Text)
    competitive_advantages: Mapped[str | None] = mapped_column(Text)
    esg_highlights: Mapped[str | None] = mapped_column(Text)

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )


class InvestorKPI(Base):
    """KPIs and metrics from investor presentation."""

    __tablename__ = "investor_kpis"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # KPI details
    kpi_name: Mapped[str] = mapped_column(String(255), nullable=False)
    kpi_category: Mapped[str | None] = mapped_column(String(100))
    kpi_value: Mapped[str | None] = mapped_column(String(255))
    kpi_unit: Mapped[str | None] = mapped_column(String(50))
    previous_value: Mapped[str | None] = mapped_column(String(255))
    change_percent: Mapped[float | None] = mapped_column(Numeric(10, 2))
    trend: Mapped[str | None] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(Text)

    # Context
    time_period: Mapped[str | None] = mapped_column(String(100))
    comparison_period: Mapped[str | None] = mapped_column(String(100))

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )


class InvestorTable(Base):
    """Structured tables from investor presentation."""

    __tablename__ = "investor_tables"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # Table metadata
    table_title: Mapped[str | None] = mapped_column(String(500))
    table_category: Mapped[str | None] = mapped_column(String(100))
    table_type: Mapped[str | None] = mapped_column(String(100))

    # Table structure (stored as JSONB for flexibility)
    headers: Mapped[dict | None] = mapped_column(JSONB)
    rows: Mapped[dict | None] = mapped_column(JSONB)

    # Additional context
    notes: Mapped[str | None] = mapped_column(Text)
    units: Mapped[str | None] = mapped_column(String(100))
    time_period: Mapped[str | None] = mapped_column(String(100))

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )


class InvestorSegment(Base):
    """Business segments."""

    __tablename__ = "investor_segments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # Segment details
    segment_name: Mapped[str] = mapped_column(String(255), nullable=False)
    segment_description: Mapped[str | None] = mapped_column(Text)

    # Financial metrics
    revenue: Mapped[float | None] = mapped_column(Numeric(20, 2))
    revenue_unit: Mapped[str | None] = mapped_column(String(20))
    revenue_growth_percent: Mapped[float | None] = mapped_column(Numeric(10, 2))
    operating_profit: Mapped[float | None] = mapped_column(Numeric(20, 2))
    operating_profit_unit: Mapped[str | None] = mapped_column(String(20))
    operating_margin_percent: Mapped[float | None] = mapped_column(Numeric(10, 2))

    # Additional metrics
    assets: Mapped[float | None] = mapped_column(Numeric(20, 2))
    assets_unit: Mapped[str | None] = mapped_column(String(20))
    employees: Mapped[int | None] = mapped_column(Integer)

    # Strategic info
    key_projects: Mapped[str | None] = mapped_column(Text)
    strategic_focus: Mapped[str | None] = mapped_column(Text)

    # Context
    time_period: Mapped[str | None] = mapped_column(String(100))

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )


class InvestorGuidance(Base):
    """Forward-looking guidance."""

    __tablename__ = "investor_guidance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # Guidance details
    guidance_type: Mapped[str | None] = mapped_column(String(100))
    metric_name: Mapped[str] = mapped_column(String(255), nullable=False)
    guidance_value: Mapped[str | None] = mapped_column(String(255))
    guidance_range_low: Mapped[str | None] = mapped_column(String(255))
    guidance_range_high: Mapped[str | None] = mapped_column(String(255))
    unit: Mapped[str | None] = mapped_column(String(50))

    # Context
    time_period: Mapped[str | None] = mapped_column(String(100))
    assumptions: Mapped[str | None] = mapped_column(Text)
    confidence_level: Mapped[str | None] = mapped_column(String(50))

    # Status
    is_new: Mapped[bool] = mapped_column(Boolean, default=False)
    is_reaffirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_revised: Mapped[bool] = mapped_column(Boolean, default=False)
    previous_guidance: Mapped[str | None] = mapped_column(String(255))

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )


class InvestorPipelineProject(Base):
    """Pipeline projects."""

    __tablename__ = "investor_pipeline_projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # Project details
    project_name: Mapped[str] = mapped_column(String(500), nullable=False)
    project_type: Mapped[str | None] = mapped_column(String(100))
    segment: Mapped[str | None] = mapped_column(String(100))
    location: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)

    # Financial details
    total_investment: Mapped[float | None] = mapped_column(Numeric(20, 2))
    investment_unit: Mapped[str | None] = mapped_column(String(100))
    investment_to_date: Mapped[float | None] = mapped_column(Numeric(20, 2))
    expected_revenue: Mapped[float | None] = mapped_column(Numeric(20, 2))
    expected_revenue_unit: Mapped[str | None] = mapped_column(String(100))
    expected_return_percent: Mapped[float | None] = mapped_column(Numeric(10, 2))

    # Timeline
    status: Mapped[str | None] = mapped_column(String(100))
    start_date: Mapped[date | None] = mapped_column(Date)
    expected_completion: Mapped[date | None] = mapped_column(Date)
    completion_percent: Mapped[float | None] = mapped_column(Numeric(5, 2))

    # Strategic context
    strategic_importance: Mapped[str | None] = mapped_column(Text)
    key_milestones: Mapped[str | None] = mapped_column(Text)

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )


class InvestorHighlight(Base):
    """Key highlights."""

    __tablename__ = "investor_highlights"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # Highlight details
    category: Mapped[str | None] = mapped_column(String(100))
    highlight_type: Mapped[str | None] = mapped_column(String(100))
    title: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)

    # Associated metrics
    metric_value: Mapped[str | None] = mapped_column(String(255))
    metric_unit: Mapped[str | None] = mapped_column(String(50))

    # Context
    time_period: Mapped[str | None] = mapped_column(String(100))
    significance: Mapped[str | None] = mapped_column(Text)

    # Evidence tracking
    page_number: Mapped[int | None] = mapped_column(Integer)
    source_block_id: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=False), server_default=text("CURRENT_TIMESTAMP")
    )
