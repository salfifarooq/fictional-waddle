"""Pydantic models for debt/sukuk investor presentations."""

from datetime import date, datetime
from typing import TYPE_CHECKING, Literal
from uuid import uuid4

from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from app.models import (
        Block,
        DocumentMetadata,
        Entities,
        KPI,
        Narrative,
        Page,
        ReportChart,
        ReportTable,
        RiskItem,
        Section,
        StrategyItem,
    )


# ============================================================================
# Debt Presentation Core Models
# ============================================================================


class DebtPresentationCore(BaseModel):
    """Core debt presentation metadata."""

    # Issuer information
    issuer_name: str | None = None
    group_name: str | None = None
    presentation_title: str | None = None
    presentation_date: date | None = None
    currency_primary: str | None = None
    jurisdiction: str | None = None
    format: str | None = None  # "Eurobond", "Sukuk", "Hybrid", "Syndicated Loan"

    # Ratings
    rating_agencies: list[str] = Field(default_factory=list)
    issuer_ratings: list[str] = Field(default_factory=list)
    instrument_ratings: list[str] = Field(default_factory=list)
    outlook_summary: str | None = None

    # Key narratives
    key_credit_highlights: str | None = None
    funding_strategy_summary: str | None = None


class DebtUseOfProceedsItem(BaseModel):
    """Use of proceeds allocation."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    category: str | None = None  # "Refinance existing debt", "Growth capex", "Green projects"
    description: str | None = None
    allocation_pct: float | None = None


class DebtInstrument(BaseModel):
    """Individual debt instrument (bond, sukuk, loan)."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # Basic info
    name: str | None = None
    instrument_type: str | None = None  # "Sukuk", "Senior Unsecured Bond", "Hybrid", "RCF"
    sub_type: str | None = None  # "Green Sukuk", "Subordinated Hybrid", etc.
    isin: str | None = None
    issue_date: date | None = None
    maturity_date: date | None = None
    currency: str | None = None
    issue_size: float | None = None
    issue_size_text: str | None = None

    # Pricing
    coupon_type: str | None = None  # "Fixed", "Floating", "Profit Rate"
    coupon_rate: float | None = None
    benchmark: str | None = None  # "UST 5Y", "SOFR", etc.
    spread_bps: float | None = None
    day_count: str | None = None

    # Structure
    ranking: str | None = None  # "Senior Unsecured", "Subordinated"
    guarantee_type: str | None = None
    governing_law: str | None = None
    listing: str | None = None  # "ADX", "LSE", "Nasdaq Dubai"

    # Green/Sustainable
    green_or_sustainable: bool = False
    framework_name: str | None = None

    # Additional details
    use_of_proceeds_summary: str | None = None
    covenants_summary: str | None = None
    call_structure_text: str | None = None

    page_start: int | None = None
    page_end: int | None = None

    # Structured use of proceeds
    use_of_proceeds: list[DebtUseOfProceedsItem] = Field(default_factory=list)


class DebtCapitalStructure(BaseModel):
    """Capital structure and leverage snapshot."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    snapshot_date: date | None = None

    # Balance sheet
    total_debt: float | None = None
    cash_and_equivalents: float | None = None
    net_debt: float | None = None
    total_assets: float | None = None
    total_equity: float | None = None

    # Leverage ratios
    gross_debt_to_assets: float | None = None
    net_debt_to_ebitda: float | None = None
    ebitda_to_interest: float | None = None
    secured_debt_to_assets: float | None = None
    ltv_pct: float | None = None

    # Debt composition
    fixed_pct: float | None = None
    floating_pct: float | None = None
    avg_maturity_years: float | None = None
    cost_of_debt_pct: float | None = None


class DebtMaturityBucket(BaseModel):
    """Maturity profile bucket (maturity wall bar)."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    year_label: str | None = None  # "2025", "2026", ">2031"
    amount: float | None = None
    amount_unit: str | None = None  # "USD mn"
    instrument_group: str | None = None  # "Sukuk", "Bank Debt", "Hybrid", "RCF"

    source_block_id: str | None = None
    page_number: int | None = None


class DebtLiquidityPosition(BaseModel):
    """Liquidity snapshot."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    snapshot_date: date | None = None
    total_liquidity: float | None = None
    cash_unrestricted: float | None = None
    undrawn_facilities: float | None = None
    rcf_available: float | None = None
    notes: str | None = None


class DebtInvestorHighlight(BaseModel):
    """Debt investor highlight/key message."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    category: str | None = None  # "credit_strength", "funding_strategy", "liquidity", "leverage_policy"
    ordinal: int | None = None
    text_body: str | None = None

    source_block_id: str | None = None
    page_number: int | None = None


# ============================================================================
# Extended Annual Report Model for Debt Presentations
# ============================================================================


class DebtPresentationExtended(BaseModel):
    """
    Extended annual report model that includes debt presentation data.
    This extends the base AnnualReport model with debt-specific fields.
    """

    # Base document and structure (reused from annual reports)
    document: "DocumentMetadata"  # type: ignore
    pages: list["Page"] = Field(default_factory=list)  # type: ignore
    blocks: list["Block"] = Field(default_factory=list)  # type: ignore
    sections: list["Section"] = Field(default_factory=list)  # type: ignore

    # Annual report semantic data (can be used by debt presentations too)
    kpis: list["KPI"] = Field(default_factory=list)  # type: ignore
    tables: list["ReportTable"] = Field(default_factory=list)  # type: ignore
    charts: list["ReportChart"] = Field(default_factory=list)  # type: ignore
    narratives: list["Narrative"] = Field(default_factory=list)  # type: ignore
    risks: list["RiskItem"] = Field(default_factory=list)  # type: ignore
    strategies: list["StrategyItem"] = Field(default_factory=list)  # type: ignore
    entities: "Entities" = Field(default_factory=lambda: None)  # type: ignore

    # Debt presentation specific data (only populated for debt presentations)
    debt_presentation: DebtPresentationCore | None = None
    debt_instruments: list[DebtInstrument] = Field(default_factory=list)
    debt_capital_structure: list[DebtCapitalStructure] = Field(default_factory=list)
    debt_maturity_buckets: list[DebtMaturityBucket] = Field(default_factory=list)
    debt_liquidity_positions: list[DebtLiquidityPosition] = Field(default_factory=list)
    debt_investor_highlights: list[DebtInvestorHighlight] = Field(default_factory=list)


# ============================================================================
# Model Rebuilding
# ============================================================================


def _rebuild_extended_model():
    """
    Rebuild DebtPresentationExtended after all models are imported.
    This resolves forward references to models from app.models.
    """
    # Import actual models at runtime
    from app.models import (
        Block,
        DocumentMetadata,
        Entities,
        KPI,
        Narrative,
        Page,
        ReportChart,
        ReportTable,
        RiskItem,
        Section,
        StrategyItem,
    )

    # Rebuild the model with resolved types
    DebtPresentationExtended.model_rebuild()


# Call rebuild when this module is imported
_rebuild_extended_model()
