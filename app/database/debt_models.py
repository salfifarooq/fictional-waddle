"""SQLAlchemy ORM models for debt presentation data."""

from datetime import date, datetime
from typing import List
from uuid import UUID

from sqlalchemy import (
    ARRAY,
    Boolean,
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


class DebtPresentation(Base):
    """Debt presentation header - one per debt investor deck."""

    __tablename__ = "debt_presentations"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    report_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False
    )

    # Issuer information
    issuer_name: Mapped[str | None] = mapped_column(Text)
    group_name: Mapped[str | None] = mapped_column(Text)
    presentation_title: Mapped[str | None] = mapped_column(Text)
    presentation_date: Mapped[date | None] = mapped_column(Date)
    currency_primary: Mapped[str | None] = mapped_column(Text)
    jurisdiction: Mapped[str | None] = mapped_column(Text)
    format: Mapped[str | None] = mapped_column(Text)

    # Ratings
    rating_agencies: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    issuer_ratings: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    instrument_ratings: Mapped[list[str] | None] = mapped_column(ARRAY(Text))
    outlook_summary: Mapped[str | None] = mapped_column(Text)

    # Key narratives
    key_credit_highlights: Mapped[str | None] = mapped_column(Text)
    funding_strategy_summary: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    instruments: Mapped[List["DebtInstrument"]] = relationship(
        back_populates="presentation", cascade="all, delete-orphan"
    )
    capital_structures: Mapped[List["DebtCapitalStructure"]] = relationship(
        back_populates="presentation", cascade="all, delete-orphan"
    )
    maturity_buckets: Mapped[List["DebtMaturityBucket"]] = relationship(
        back_populates="presentation", cascade="all, delete-orphan"
    )
    liquidity_positions: Mapped[List["DebtLiquidityPosition"]] = relationship(
        back_populates="presentation", cascade="all, delete-orphan"
    )
    investor_highlights: Mapped[List["DebtInvestorHighlight"]] = relationship(
        back_populates="presentation", cascade="all, delete-orphan"
    )


class DebtInstrument(Base):
    """Individual debt instruments (bonds, sukuk, loans)."""

    __tablename__ = "debt_instruments"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    debt_presentation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("debt_presentations.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Basic info
    name: Mapped[str | None] = mapped_column(Text)
    instrument_type: Mapped[str | None] = mapped_column(Text)
    sub_type: Mapped[str | None] = mapped_column(Text)
    isin: Mapped[str | None] = mapped_column(Text)
    issue_date: Mapped[date | None] = mapped_column(Date)
    maturity_date: Mapped[date | None] = mapped_column(Date)
    currency: Mapped[str | None] = mapped_column(Text)
    issue_size: Mapped[float | None] = mapped_column(Numeric)
    issue_size_text: Mapped[str | None] = mapped_column(Text)

    # Pricing
    coupon_type: Mapped[str | None] = mapped_column(Text)
    coupon_rate: Mapped[float | None] = mapped_column(Numeric)
    benchmark: Mapped[str | None] = mapped_column(Text)
    spread_bps: Mapped[float | None] = mapped_column(Numeric)
    day_count: Mapped[str | None] = mapped_column(Text)

    # Structure
    ranking: Mapped[str | None] = mapped_column(Text)
    guarantee_type: Mapped[str | None] = mapped_column(Text)
    governing_law: Mapped[str | None] = mapped_column(Text)
    listing: Mapped[str | None] = mapped_column(Text)

    # Green/Sustainable
    green_or_sustainable: Mapped[bool | None] = mapped_column(Boolean, default=False)
    framework_name: Mapped[str | None] = mapped_column(Text)

    # Additional details
    use_of_proceeds_summary: Mapped[str | None] = mapped_column(Text)
    covenants_summary: Mapped[str | None] = mapped_column(Text)
    call_structure_text: Mapped[str | None] = mapped_column(Text)

    page_start: Mapped[int | None] = mapped_column(Integer)
    page_end: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    presentation: Mapped["DebtPresentation"] = relationship(back_populates="instruments")
    use_of_proceeds: Mapped[List["DebtUseOfProceeds"]] = relationship(
        back_populates="instrument", cascade="all, delete-orphan"
    )


class DebtUseOfProceeds(Base):
    """Structured use of proceeds allocation."""

    __tablename__ = "debt_use_of_proceeds"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    debt_instrument_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("debt_instruments.id", ondelete="CASCADE"),
        nullable=False,
    )

    category: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    allocation_pct: Mapped[float | None] = mapped_column(Numeric)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    instrument: Mapped["DebtInstrument"] = relationship(back_populates="use_of_proceeds")


class DebtCapitalStructure(Base):
    """Capital structure and leverage snapshot."""

    __tablename__ = "debt_capital_structure"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    debt_presentation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("debt_presentations.id", ondelete="CASCADE"),
        nullable=False,
    )

    snapshot_date: Mapped[date | None] = mapped_column(Date)

    # Balance sheet
    total_debt: Mapped[float | None] = mapped_column(Numeric)
    cash_and_equivalents: Mapped[float | None] = mapped_column(Numeric)
    net_debt: Mapped[float | None] = mapped_column(Numeric)
    total_assets: Mapped[float | None] = mapped_column(Numeric)
    total_equity: Mapped[float | None] = mapped_column(Numeric)

    # Leverage ratios
    gross_debt_to_assets: Mapped[float | None] = mapped_column(Numeric)
    net_debt_to_ebitda: Mapped[float | None] = mapped_column(Numeric)
    ebitda_to_interest: Mapped[float | None] = mapped_column(Numeric)
    secured_debt_to_assets: Mapped[float | None] = mapped_column(Numeric)
    ltv_pct: Mapped[float | None] = mapped_column(Numeric)

    # Debt composition
    fixed_pct: Mapped[float | None] = mapped_column(Numeric)
    floating_pct: Mapped[float | None] = mapped_column(Numeric)
    avg_maturity_years: Mapped[float | None] = mapped_column(Numeric)
    cost_of_debt_pct: Mapped[float | None] = mapped_column(Numeric)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    presentation: Mapped["DebtPresentation"] = relationship(back_populates="capital_structures")


class DebtMaturityBucket(Base):
    """Maturity profile buckets (maturity wall bars by year)."""

    __tablename__ = "debt_maturity_buckets"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    debt_presentation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("debt_presentations.id", ondelete="CASCADE"),
        nullable=False,
    )

    year_label: Mapped[str | None] = mapped_column(Text)
    amount: Mapped[float | None] = mapped_column(Numeric)
    amount_unit: Mapped[str | None] = mapped_column(Text)
    instrument_group: Mapped[str | None] = mapped_column(Text)

    source_block_id: Mapped[str | None] = mapped_column(String(100))
    page_number: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    presentation: Mapped["DebtPresentation"] = relationship(back_populates="maturity_buckets")


class DebtLiquidityPosition(Base):
    """Liquidity snapshot with sources and uses."""

    __tablename__ = "debt_liquidity_positions"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    debt_presentation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("debt_presentations.id", ondelete="CASCADE"),
        nullable=False,
    )

    snapshot_date: Mapped[date | None] = mapped_column(Date)
    total_liquidity: Mapped[float | None] = mapped_column(Numeric)
    cash_unrestricted: Mapped[float | None] = mapped_column(Numeric)
    undrawn_facilities: Mapped[float | None] = mapped_column(Numeric)
    rcf_available: Mapped[float | None] = mapped_column(Numeric)
    notes: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    presentation: Mapped["DebtPresentation"] = relationship(back_populates="liquidity_positions")


class DebtInvestorHighlight(Base):
    """Debt investor highlights and key messages."""

    __tablename__ = "debt_investor_highlights"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
    )
    debt_presentation_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("debt_presentations.id", ondelete="CASCADE"),
        nullable=False,
    )

    category: Mapped[str | None] = mapped_column(Text)
    ordinal: Mapped[int | None] = mapped_column(Integer)
    text_body: Mapped[str | None] = mapped_column(Text)

    source_block_id: Mapped[str | None] = mapped_column(String(100))
    page_number: Mapped[int | None] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(timezone=True), server_default=text("NOW()")
    )

    # Relationships
    presentation: Mapped["DebtPresentation"] = relationship(back_populates="investor_highlights")
