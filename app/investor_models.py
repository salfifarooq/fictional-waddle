"""Pydantic models for investor presentations."""

from datetime import date, datetime
from typing import TYPE_CHECKING, Any
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator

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
# Investor Presentation Core Models
# ============================================================================


class InvestorPresentationCore(BaseModel):
    """Core investor presentation metadata."""

    # Metadata
    presentation_title: str | None = None
    presentation_date: date | None = None
    fiscal_period: str | None = None
    company_overview: str | None = None
    investment_highlights: list[str] | None = None

    @field_validator('investment_highlights', mode='before')
    @classmethod
    def convert_highlights_to_list(cls, v):
        """Convert investment_highlights from string to list if needed."""
        if v is None:
            return None
        if isinstance(v, str):
            # Split by bullet points and clean up
            lines = [line.strip() for line in v.split('\n') if line.strip() and '•' in line]
            # Remove the bullet point prefix
            return [line.replace('•', '').strip() for line in lines]
        return v

    # Financial summary
    currency_primary: str | None = None
    revenue_current: float | None = None
    revenue_unit: str | None = None
    net_income_current: float | None = None
    net_income_unit: str | None = None
    total_assets: float | None = None
    total_assets_unit: str | None = None
    market_cap: float | None = None
    market_cap_unit: str | None = None

    # Strategic info
    strategic_priorities: str | None = None
    growth_drivers: str | None = None
    competitive_advantages: str | None = None
    esg_highlights: str | None = None

    @field_validator('strategic_priorities', 'growth_drivers', 'competitive_advantages', 'esg_highlights', mode='before')
    @classmethod
    def convert_list_to_string(cls, v):
        """Convert list fields to newline-separated strings if needed."""
        if v is None:
            return None
        if isinstance(v, list):
            # Join list items with newline and bullet points
            return '\n'.join(f"• {item}" for item in v if item)
        return v


class InvestorKPI(BaseModel):
    """KPI and metric from investor presentation."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # KPI details
    kpi_name: str
    kpi_category: str | None = None
    kpi_value: str | None = None
    kpi_unit: str | None = None
    previous_value: str | None = None
    change_percent: float | None = None
    trend: str | None = None
    description: str | None = None

    # Context
    time_period: str | None = None
    comparison_period: str | None = None

    # Evidence tracking
    page_number: int | None = None
    source_block_id: str | None = None

    @field_validator('previous_value', 'kpi_value', mode='before')
    @classmethod
    def convert_to_string(cls, v):
        """Convert numeric values to strings."""
        if v is None:
            return None
        return str(v)


class InvestorTable(BaseModel):
    """Structured table from investor presentation."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # Table metadata
    table_title: str | None = None
    table_category: str | None = None
    table_type: str | None = None

    # Table structure (stored as lists for flexibility)
    headers: list[str] = Field(default_factory=list)
    rows: list[list[Any]] = Field(default_factory=list)

    # Additional context
    notes: str | None = None
    units: str | None = None
    time_period: str | None = None

    # Evidence tracking
    page_number: int | None = None
    source_block_id: str | None = None


class InvestorSegment(BaseModel):
    """Business segment information."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # Segment details
    segment_name: str
    segment_description: str | None = None

    # Financial metrics
    revenue: float | None = None
    revenue_unit: str | None = None
    revenue_growth_percent: float | None = None
    operating_profit: float | None = None
    operating_profit_unit: str | None = None
    operating_margin_percent: float | None = None

    # Additional metrics
    assets: float | None = None
    assets_unit: str | None = None
    employees: int | None = None

    # Strategic info
    key_projects: str | None = None
    strategic_focus: str | None = None

    # Context
    time_period: str | None = None

    # Evidence tracking
    page_number: int | None = None
    source_block_id: str | None = None


class InvestorGuidance(BaseModel):
    """Forward-looking guidance."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # Guidance details
    guidance_type: str | None = None
    metric_name: str
    guidance_value: str | None = None
    guidance_range_low: str | None = None
    guidance_range_high: str | None = None
    unit: str | None = None

    # Context
    time_period: str | None = None
    assumptions: str | None = None
    confidence_level: str | None = None

    # Status
    is_new: bool = False
    is_reaffirmed: bool = False
    is_revised: bool = False
    previous_guidance: str | None = None

    # Evidence tracking
    page_number: int | None = None
    source_block_id: str | None = None

    @field_validator('guidance_range_low', 'guidance_range_high', 'guidance_value', mode='before')
    @classmethod
    def convert_guidance_to_string(cls, v):
        """Convert numeric guidance values to strings."""
        if v is None:
            return None
        return str(v)

    @field_validator('is_new', 'is_reaffirmed', 'is_revised', mode='before')
    @classmethod
    def convert_none_to_false(cls, v):
        """Convert None to False for boolean fields."""
        if v is None:
            return False
        return v


class InvestorPipelineProject(BaseModel):
    """Pipeline project information."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # Project details
    project_name: str
    project_type: str | None = None
    segment: str | None = None
    location: str | None = None
    description: str | None = None

    # Financial details
    total_investment: float | None = None
    investment_unit: str | None = None
    investment_to_date: float | None = None
    expected_revenue: float | None = None
    expected_revenue_unit: str | None = None
    expected_return_percent: float | None = None

    # Timeline
    status: str | None = None
    start_date: date | None = None
    expected_completion: date | None = None
    completion_percent: float | None = None

    # Strategic context
    strategic_importance: str | None = None
    key_milestones: str | None = None

    # Evidence tracking
    page_number: int | None = None
    source_block_id: str | None = None

    @field_validator('expected_completion', 'start_date', mode='before')
    @classmethod
    def parse_date_or_none(cls, v):
        """Parse date or return None if invalid (e.g., 'Phased', 'TBD')."""
        if v is None or v == '':
            return None
        if isinstance(v, date):
            return v
        if isinstance(v, str):
            # If it's a descriptive string like "Phased", "TBD", etc., return None
            if any(word in v.lower() for word in ['phased', 'tbd', 'ongoing', 'rolling', 'continuous']):
                return None
            # Try to parse as date
            try:
                from datetime import datetime
                return datetime.fromisoformat(v).date()
            except (ValueError, AttributeError):
                return None
        return v


class InvestorHighlight(BaseModel):
    """Key highlight from investor presentation."""

    id: str = Field(default_factory=lambda: str(uuid4()))

    # Highlight details
    category: str | None = None
    highlight_type: str | None = None
    title: str | None = None
    description: str | None = None

    # Associated metrics
    metric_value: str | None = None
    metric_unit: str | None = None

    # Context
    time_period: str | None = None
    significance: str | None = None

    # Evidence tracking
    page_number: int | None = None
    source_block_id: str | None = None

    @field_validator('metric_value', mode='before')
    @classmethod
    def convert_metric_to_string(cls, v):
        """Convert numeric metric values to strings."""
        if v is None:
            return None
        return str(v)


# ============================================================================
# Extended Annual Report Model for Investor Presentations
# ============================================================================


class InvestorPresentationExtended(BaseModel):
    """
    Extended annual report model that includes investor presentation data.
    This extends the base AnnualReport model with investor-specific fields.
    """

    # Base document and structure (reused from annual reports)
    document: "DocumentMetadata"  # type: ignore
    pages: list["Page"] = Field(default_factory=list)  # type: ignore
    blocks: list["Block"] = Field(default_factory=list)  # type: ignore
    sections: list["Section"] = Field(default_factory=list)  # type: ignore

    # Annual report semantic data (can be used by investor presentations too)
    kpis: list["KPI"] = Field(default_factory=list)  # type: ignore
    tables: list["ReportTable"] = Field(default_factory=list)  # type: ignore
    charts: list["ReportChart"] = Field(default_factory=list)  # type: ignore
    narratives: list["Narrative"] = Field(default_factory=list)  # type: ignore
    risks: list["RiskItem"] = Field(default_factory=list)  # type: ignore
    strategies: list["StrategyItem"] = Field(default_factory=list)  # type: ignore
    entities: "Entities" = Field(default_factory=lambda: None)  # type: ignore

    # Investor presentation specific data (only populated for investor presentations)
    investor_presentation: InvestorPresentationCore | None = None
    investor_kpis: list[InvestorKPI] = Field(default_factory=list)
    investor_tables: list[InvestorTable] = Field(default_factory=list)
    investor_segments: list[InvestorSegment] = Field(default_factory=list)
    investor_guidance: list[InvestorGuidance] = Field(default_factory=list)
    investor_pipeline_projects: list[InvestorPipelineProject] = Field(default_factory=list)
    investor_highlights: list[InvestorHighlight] = Field(default_factory=list)

    @field_validator('pages', 'blocks', 'sections', 'kpis', 'tables', 'charts', 'narratives', 'risks', 'strategies', 'investor_kpis', 'investor_tables', 'investor_segments', 'investor_guidance', 'investor_pipeline_projects', 'investor_highlights', mode='before')
    @classmethod
    def convert_none_to_empty_list(cls, v):
        """Convert None values to empty lists."""
        return v if v is not None else []


# ============================================================================
# Model Rebuilding
# ============================================================================


def _rebuild_extended_model():
    """
    Rebuild InvestorPresentationExtended after all models are imported.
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
    InvestorPresentationExtended.model_rebuild()


# Call rebuild when this module is imported
_rebuild_extended_model()
