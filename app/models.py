"""Pydantic models for annual report structured data."""

from datetime import datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field, model_validator


# ============================================================================
# Layer 1: Document Metadata
# ============================================================================


class DocumentMetadata(BaseModel):
    """Metadata about the annual report document."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str | None = None
    company_name: str | None = None
    report_type: Literal["annual_report", "quarterly_report", "other"] = "annual_report"
    fiscal_year: int | None = None
    currency_primary: str | None = None
    source_file: str
    total_pages: int | None = None
    processed_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# Layer 2: Physical Structure
# ============================================================================


class BoundingBox(BaseModel):
    """Bounding box coordinates for a block on a page."""

    x1: float
    y1: float
    x2: float
    y2: float


class Block(BaseModel):
    """A physical block of content on a page."""

    id: str
    page_number: int
    type: Literal["text", "table", "image", "chart", "header", "footer", "unknown"]
    bbox: BoundingBox | None = None
    text: str | None = None
    reading_order: int | None = None


class Page(BaseModel):
    """A page in the document."""

    page_number: int
    width: int | None = None
    height: int | None = None
    block_ids: list[str] = Field(default_factory=list)


# ============================================================================
# Layer 3: Logical Structure
# ============================================================================


class Section(BaseModel):
    """A logical section of the report."""

    id: str
    title: str
    level: int = 1
    section_type: Literal[
        "highlights",
        "overview",
        "business_model",
        "operational_review",
        "strategy",
        "risk",
        "sustainability",
        "governance",
        "financial_statements",
        "notes",
        "other",
    ] = "other"
    page_range: tuple[int, int] | None = None
    block_ids: list[str] = Field(default_factory=list)
    parent_section_id: str | None = None
    child_section_ids: list[str] = Field(default_factory=list)


# ============================================================================
# Layer 4: Semantic Entities
# ============================================================================


class KPI(BaseModel):
    """A key performance indicator."""

    id: str
    name: str
    original_label: str | None = None
    value: float | str | None = None
    unit: str | None = None
    currency: str | None = None
    fiscal_year: int | None = None
    period: Literal["full_year", "q1", "q2", "q3", "q4", "h1", "h2", "other"] = (
        "full_year"
    )
    source_block_id: str | None = None
    section_id: str | None = None


class TableRow(BaseModel):
    """A row in a table."""

    label: str
    values: list[float | str | None]


class ReportTable(BaseModel):
    """A table from the report."""

    id: str
    title: str | None = None
    section_id: str | None = None
    page_number: int | None = None
    headers: list[list[str]] = Field(default_factory=list)
    rows: list[TableRow] = Field(default_factory=list)
    units: str | None = None
    source_block_id: str | None = None


class ChartDataPoint(BaseModel):
    """A data point in a chart series."""

    dimension: dict[str, Any]
    value: float | None = None


class ReportChart(BaseModel):
    """A chart from the report."""

    id: str
    title: str | None = None
    chart_type: str | None = None
    section_id: str | None = None
    page_number: int | None = None
    series: list[ChartDataPoint] = Field(default_factory=list)
    source_block_id: str | None = None


class Narrative(BaseModel):
    """A narrative section (e.g., CEO statement)."""

    id: str
    title: str | None = None
    section_id: str | None = None
    page_range: tuple[int, int] | None = None
    summary: str | None = None  # Summarized, not full text
    themes: list[str] = Field(default_factory=list)


class RiskItem(BaseModel):
    """A risk item from the risk management section."""

    id: str
    name: str
    description: str | None = None
    mitigation: str | None = None
    risk_category: Literal[
        "financial", "operational", "strategic", "regulatory", "other"
    ] = "other"
    likelihood: str | None = None
    impact: str | None = None
    section_id: str | None = None
    page_numbers: list[int] = Field(default_factory=list)


class StrategyItem(BaseModel):
    """A strategic initiative or pillar."""

    id: str
    name: str
    pillars: list[str] = Field(default_factory=list)
    description: str | None = None
    time_horizon: str | None = None
    section_id: str | None = None


class Segment(BaseModel):
    """A business segment."""

    id: str
    name: str


class Geography(BaseModel):
    """A geographic region."""

    id: str
    name: str | None = None
    country: str | None = None
    region: str | None = None
    details: str | None = None

    @model_validator(mode="before")
    @classmethod
    def compute_name(cls, data: dict) -> dict:
        """Compute name from country/region if not provided."""
        if isinstance(data, dict) and not data.get("name"):
            country = data.get("country")
            region = data.get("region")
            if country and region:
                data["name"] = f"{country}, {region}"
            elif country:
                data["name"] = country
            elif region:
                data["name"] = region
        return data


class Partner(BaseModel):
    """A business partner."""

    id: str
    name: str | None = None
    partner_name: str | None = None
    relationship_type: str | None = None

    @model_validator(mode="before")
    @classmethod
    def compute_name(cls, data: dict) -> dict:
        """Compute name from partner_name if not provided."""
        if isinstance(data, dict) and not data.get("name"):
            if data.get("partner_name"):
                data["name"] = data["partner_name"]
        return data


class Entities(BaseModel):
    """Collection of business entities mentioned in the report."""

    segments: list[Segment] = Field(default_factory=list)
    geographies: list[Geography] = Field(default_factory=list)
    partners: list[Partner] = Field(default_factory=list)


# ============================================================================
# Root Model
# ============================================================================


class AnnualReport(BaseModel):
    """Complete structured representation of an annual report."""

    document: DocumentMetadata
    pages: list[Page] = Field(default_factory=list)
    blocks: list[Block] = Field(default_factory=list)
    sections: list[Section] = Field(default_factory=list)
    kpis: list[KPI] = Field(default_factory=list)
    tables: list[ReportTable] = Field(default_factory=list)
    charts: list[ReportChart] = Field(default_factory=list)
    narratives: list[Narrative] = Field(default_factory=list)
    risks: list[RiskItem] = Field(default_factory=list)
    strategies: list[StrategyItem] = Field(default_factory=list)
    entities: Entities = Field(default_factory=Entities)


# ============================================================================
# API Response Models
# ============================================================================


class ReportUploadResponse(BaseModel):
    """Response model for report upload endpoint."""

    report_id: str
    company_name: str | None = None
    fiscal_year: int | None = None
    status: Literal["processed", "failed"] = "processed"
    message: str
    sections_count: int = 0
    kpis_count: int = 0
    tables_count: int = 0
    charts_count: int = 0
    narratives_count: int = 0
    risks_count: int = 0
    strategies_count: int = 0


class ErrorResponse(BaseModel):
    """Error response model."""

    detail: str
    error_type: str | None = None
