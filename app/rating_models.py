"""Pydantic models for rating agency reports."""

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
# Rating Report Core Models
# ============================================================================


class RatingReportCore(BaseModel):
    """Core rating report metadata."""

    agency: str | None = None  # Moody's, S&P, Fitch
    report_type: str | None = None  # Credit Opinion, Rating Action
    publication_date: date | None = None

    # Rated entity
    rated_entity_name: str | None = None
    rated_entity_type: str | None = None  # Corporate, Sovereign
    domicile: str | None = None
    sector: str | None = None

    # Rating details
    primary_rating: str | None = None  # Aa3, BBB+
    primary_rating_type: str | None = None  # Long-term Issuer Rating
    outlook: str | None = None  # Stable, Positive, Negative
    watchlist_status: str | None = None
    rating_date: date | None = None
    previous_rating: str | None = None
    previous_outlook: str | None = None

    # Summary
    summary_text: str | None = None
    analyst_name: str | None = None
    analyst_phone: str | None = None
    analyst_location: str | None = None

    # ESG & Methodology
    esg_cis_score: str | None = None
    methodology_name: str | None = None
    methodology_link: str | None = None


class RatingDriver(BaseModel):
    """Credit strength, challenge, or trigger."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    driver_type: Literal[
        "strength",
        "challenge",
        "outlook",
        "upgrade_trigger",
        "downgrade_trigger",
        "key_consideration",
    ]
    ordinal: int | None = None
    title: str | None = None
    text_content: str
    page_number: int | None = None
    source_block_id: str | None = None


class RatingMetricValue(BaseModel):
    """Single metric value for a period."""

    period_label: str  # 2019, 2020, LTM Sep-24, 2025F
    period_type: Literal["historical", "forecast", "ltm"] | None = None
    fiscal_year: int | None = None
    value: float | None = None
    raw_text: str | None = None
    page_number: int | None = None
    source_block_id: str | None = None


class RatingMetric(BaseModel):
    """Financial metric with historical values."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    metric_name: str  # debt_to_ebitda
    display_name: str | None = None  # Debt / EBITDA
    category: Literal["leverage", "coverage", "profitability", "liquidity", "other"] | None = None
    unit: str | None = None  # x, %, USD millions
    values: list[RatingMetricValue] = Field(default_factory=list)


class RatingScorecardFactor(BaseModel):
    """Moody's scorecard factor."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    factor_group: str | None = None  # Scale, Business Profile
    factor_name: str | None = None
    subfactor_name: str | None = None
    weight: float | None = None

    current_measure: str | None = None
    current_score: str | None = None  # Aaa, Aa, A, Baa, Ba, B

    forward_measure: str | None = None
    forward_score: str | None = None

    page_number: int | None = None
    source_block_id: str | None = None


class RatingPeerMetric(BaseModel):
    """Single metric for a peer company."""

    metric_name: str
    period_label: str | None = None
    value: float | None = None
    raw_text: str | None = None
    unit: str | None = None


class RatingPeer(BaseModel):
    """Peer company in comparison table."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    peer_name: str
    peer_rating: str | None = None
    peer_outlook: str | None = None
    is_subject_company: bool = False
    metrics: list[RatingPeerMetric] = Field(default_factory=list)


class RatingLiquidity(BaseModel):
    """Liquidity assessment."""

    assessment: str | None = None  # Excellent, Good, Adequate, Weak
    qualitative_summary: str | None = None

    # Sources
    cash_and_equivalents: float | None = None
    undrawn_facilities: float | None = None
    expected_cfo: float | None = None
    other_sources: str | None = None
    total_sources: float | None = None

    # Uses
    debt_maturities_1y: float | None = None
    capex_requirements: float | None = None
    dividend_requirements: float | None = None
    other_uses: str | None = None
    total_uses: float | None = None

    # Coverage
    sources_to_uses_ratio: float | None = None
    horizon_months: int | None = None

    page_start: int | None = None
    page_end: int | None = None


class RatingESGScores(BaseModel):
    """ESG credit impact scores."""

    cis_score: str | None = None  # CIS-1 to CIS-5
    cis_description: str | None = None

    environmental_score: str | None = None  # E-1 to E-5
    social_score: str | None = None  # S-1 to S-5
    governance_score: str | None = None  # G-1 to G-5

    environmental_risks: str | None = None
    social_risks: str | None = None
    governance_risks: str | None = None

    carbon_transition_risk: str | None = None
    physical_climate_risk: str | None = None

    page_number: int | None = None


class RatingHistoryItem(BaseModel):
    """Historical rating action."""

    rating_date: date
    rating: str
    outlook: str | None = None
    action_type: str | None = None  # Assigned, Upgraded, Downgraded


# ============================================================================
# Extended Annual Report Model
# ============================================================================


class AnnualReportExtended(BaseModel):
    """
    Extended annual report model that includes rating report data.
    This extends the base AnnualReport model with rating-specific fields.
    """

    # Base document and structure (reused from annual reports)
    document: "DocumentMetadata"  # type: ignore
    pages: list["Page"] = Field(default_factory=list)  # type: ignore
    blocks: list["Block"] = Field(default_factory=list)  # type: ignore
    sections: list["Section"] = Field(default_factory=list)  # type: ignore

    # Annual report semantic data (can be used by rating reports too)
    kpis: list["KPI"] = Field(default_factory=list)  # type: ignore
    tables: list["ReportTable"] = Field(default_factory=list)  # type: ignore
    charts: list["ReportChart"] = Field(default_factory=list)  # type: ignore
    narratives: list["Narrative"] = Field(default_factory=list)  # type: ignore
    risks: list["RiskItem"] = Field(default_factory=list)  # type: ignore
    strategies: list["StrategyItem"] = Field(default_factory=list)  # type: ignore
    entities: "Entities" = Field(default_factory=lambda: None)  # type: ignore

    # Rating report specific data (only populated for rating reports)
    rating_report: RatingReportCore | None = None
    rating_drivers: list[RatingDriver] = Field(default_factory=list)
    rating_metrics: list[RatingMetric] = Field(default_factory=list)
    rating_scorecard_factors: list[RatingScorecardFactor] = Field(default_factory=list)
    rating_peers: list[RatingPeer] = Field(default_factory=list)
    rating_liquidity: RatingLiquidity | None = None
    rating_esg_scores: RatingESGScores | None = None
    rating_history: list[RatingHistoryItem] = Field(default_factory=list)


# ============================================================================
# Model Rebuilding
# ============================================================================


def _rebuild_extended_model():
    """
    Rebuild AnnualReportExtended after all models are imported.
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
    AnnualReportExtended.model_rebuild()


# Call rebuild when this module is imported
_rebuild_extended_model()
