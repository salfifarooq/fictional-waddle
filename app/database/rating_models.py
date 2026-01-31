"""SQLAlchemy ORM models for rating agency reports."""

from datetime import datetime, date
from decimal import Decimal
from typing import List
from uuid import UUID

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import TIMESTAMP, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class RatingReport(Base):
    """Rating report core metadata table."""

    __tablename__ = "rating_reports"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("reports.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    # Agency info
    agency: Mapped[str | None] = mapped_column(String(50), nullable=True)
    report_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    publication_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Rated entity
    rated_entity_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    rated_entity_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    domicile: Mapped[str | None] = mapped_column(Text, nullable=True)
    sector: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Rating details
    primary_rating: Mapped[str | None] = mapped_column(String(20), nullable=True)
    primary_rating_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    outlook: Mapped[str | None] = mapped_column(String(20), nullable=True)
    watchlist_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    rating_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    previous_rating: Mapped[str | None] = mapped_column(String(20), nullable=True)
    previous_outlook: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Summary
    summary_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    analyst_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    analyst_phone: Mapped[str | None] = mapped_column(Text, nullable=True)
    analyst_location: Mapped[str | None] = mapped_column(Text, nullable=True)

    # ESG
    esg_cis_score: Mapped[str | None] = mapped_column(String(10), nullable=True)

    # Methodology
    methodology_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    methodology_link: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    report: Mapped["Report"] = relationship("Report", back_populates="rating_report")
    drivers: Mapped[List["RatingDriver"]] = relationship(
        "RatingDriver", back_populates="rating_report", cascade="all, delete-orphan"
    )
    metrics: Mapped[List["RatingMetric"]] = relationship(
        "RatingMetric", back_populates="rating_report", cascade="all, delete-orphan"
    )
    scorecard_factors: Mapped[List["RatingScorecardFactor"]] = relationship(
        "RatingScorecardFactor", back_populates="rating_report", cascade="all, delete-orphan"
    )
    peers: Mapped[List["RatingPeer"]] = relationship(
        "RatingPeer", back_populates="rating_report", cascade="all, delete-orphan"
    )
    liquidity: Mapped["RatingLiquidity | None"] = relationship(
        "RatingLiquidity", back_populates="rating_report", uselist=False, cascade="all, delete-orphan"
    )
    esg_scores: Mapped["RatingESGScores | None"] = relationship(
        "RatingESGScores", back_populates="rating_report", uselist=False, cascade="all, delete-orphan"
    )
    history: Mapped[List["RatingHistory"]] = relationship(
        "RatingHistory", back_populates="rating_report", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<RatingReport(id={self.id}, agency={self.agency}, rating={self.primary_rating})>"


class RatingDriver(Base):
    """Rating drivers (strengths, challenges, triggers)."""

    __tablename__ = "rating_drivers"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
    )

    driver_type: Mapped[str] = mapped_column(String(50), nullable=False)
    ordinal: Mapped[int | None] = mapped_column(Integer, nullable=True)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    text_content: Mapped[str] = mapped_column(Text, nullable=False)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_block_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="drivers")

    __table_args__ = (
        CheckConstraint(
            "driver_type IN ('strength', 'challenge', 'outlook', 'upgrade_trigger', 'downgrade_trigger', 'key_consideration')",
            name="valid_driver_type",
        ),
    )

    def __repr__(self) -> str:
        return f"<RatingDriver(id={self.id}, type={self.driver_type})>"


class RatingMetric(Base):
    """Financial metric definitions."""

    __tablename__ = "rating_metrics"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
    )

    metric_name: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="metrics")
    values: Mapped[List["RatingMetricValue"]] = relationship(
        "RatingMetricValue", back_populates="metric", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<RatingMetric(id={self.id}, name={self.metric_name})>"


class RatingMetricValue(Base):
    """Time-series values for financial metrics."""

    __tablename__ = "rating_metric_values"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_metric_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_metrics.id", ondelete="CASCADE"),
        nullable=False,
    )

    period_label: Mapped[str] = mapped_column(Text, nullable=False)
    period_type: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fiscal_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    value: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_block_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    metric: Mapped["RatingMetric"] = relationship("RatingMetric", back_populates="values")

    def __repr__(self) -> str:
        return f"<RatingMetricValue(id={self.id}, period={self.period_label}, value={self.value})>"


class RatingScorecardFactor(Base):
    """Moody's scorecard factors."""

    __tablename__ = "rating_scorecard_factors"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
    )

    factor_group: Mapped[str | None] = mapped_column(Text, nullable=True)
    factor_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    subfactor_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    weight: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    current_measure: Mapped[str | None] = mapped_column(Text, nullable=True)
    current_score: Mapped[str | None] = mapped_column(String(20), nullable=True)
    forward_measure: Mapped[str | None] = mapped_column(Text, nullable=True)
    forward_score: Mapped[str | None] = mapped_column(String(20), nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_block_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="scorecard_factors")

    def __repr__(self) -> str:
        return f"<RatingScorecardFactor(id={self.id}, factor={self.factor_name})>"


class RatingPeer(Base):
    """Peer companies in comparison."""

    __tablename__ = "rating_peers"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
    )

    peer_name: Mapped[str] = mapped_column(Text, nullable=False)
    peer_rating: Mapped[str | None] = mapped_column(String(20), nullable=True)
    peer_outlook: Mapped[str | None] = mapped_column(String(20), nullable=True)
    is_subject_company: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="peers")
    metrics: Mapped[List["RatingPeerMetric"]] = relationship(
        "RatingPeerMetric", back_populates="peer", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<RatingPeer(id={self.id}, name={self.peer_name})>"


class RatingPeerMetric(Base):
    """Metrics for peer companies."""

    __tablename__ = "rating_peer_metrics"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_peer_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_peers.id", ondelete="CASCADE"),
        nullable=False,
    )

    metric_name: Mapped[str] = mapped_column(Text, nullable=False)
    period_label: Mapped[str | None] = mapped_column(Text, nullable=True)
    value: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    peer: Mapped["RatingPeer"] = relationship("RatingPeer", back_populates="metrics")

    def __repr__(self) -> str:
        return f"<RatingPeerMetric(id={self.id}, metric={self.metric_name})>"


class RatingLiquidity(Base):
    """Liquidity assessment."""

    __tablename__ = "rating_liquidity"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    assessment: Mapped[str | None] = mapped_column(String(50), nullable=True)
    qualitative_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Sources
    cash_and_equivalents: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    undrawn_facilities: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    expected_cfo: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    other_sources: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_sources: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)

    # Uses
    debt_maturities_1y: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    capex_requirements: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    dividend_requirements: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    other_uses: Mapped[str | None] = mapped_column(Text, nullable=True)
    total_uses: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)

    # Coverage
    sources_to_uses_ratio: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    horizon_months: Mapped[int | None] = mapped_column(Integer, nullable=True)

    page_start: Mapped[int | None] = mapped_column(Integer, nullable=True)
    page_end: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="liquidity")

    def __repr__(self) -> str:
        return f"<RatingLiquidity(id={self.id}, assessment={self.assessment})>"


class RatingESGScores(Base):
    """ESG credit impact scores."""

    __tablename__ = "rating_esg_scores"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    cis_score: Mapped[str | None] = mapped_column(String(10), nullable=True)
    cis_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    environmental_score: Mapped[str | None] = mapped_column(String(10), nullable=True)
    social_score: Mapped[str | None] = mapped_column(String(10), nullable=True)
    governance_score: Mapped[str | None] = mapped_column(String(10), nullable=True)
    environmental_risks: Mapped[str | None] = mapped_column(Text, nullable=True)
    social_risks: Mapped[str | None] = mapped_column(Text, nullable=True)
    governance_risks: Mapped[str | None] = mapped_column(Text, nullable=True)
    carbon_transition_risk: Mapped[str | None] = mapped_column(String(50), nullable=True)
    physical_climate_risk: Mapped[str | None] = mapped_column(String(50), nullable=True)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="esg_scores")

    def __repr__(self) -> str:
        return f"<RatingESGScores(id={self.id}, cis_score={self.cis_score})>"


class RatingHistory(Base):
    """Historical rating actions."""

    __tablename__ = "rating_history"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    rating_report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("rating_reports.id", ondelete="CASCADE"),
        nullable=False,
    )

    rating_date: Mapped[date] = mapped_column(Date, nullable=False)
    rating: Mapped[str] = mapped_column(String(20), nullable=False)
    outlook: Mapped[str | None] = mapped_column(String(20), nullable=True)
    action_type: Mapped[str | None] = mapped_column(String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    rating_report: Mapped["RatingReport"] = relationship("RatingReport", back_populates="history")

    def __repr__(self) -> str:
        return f"<RatingHistory(id={self.id}, date={self.rating_date}, rating={self.rating})>"
