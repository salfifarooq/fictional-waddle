"""Service for generating investor presentations from structured data."""

import json
import logging
from pathlib import Path
from typing import Any
from uuid import UUID

import google.generativeai as genai
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database.models import Report, Company
from app.database.investor_models import (
    InvestorPresentation,
    InvestorKPI,
    InvestorSegment,
    InvestorGuidance,
    InvestorPipelineProject,
    InvestorHighlight,
    InvestorTable,
)
from app.database.debt_models import (
    DebtPresentation,
    DebtInstrument,
    DebtCapitalStructure,
    DebtMaturityBucket,
    DebtLiquidityPosition,
)
from app.database.rating_models import (
    RatingReport,
    RatingDriver,
    RatingMetric,
    RatingESGScores,
)
from app.database.transcript_models import (
    EarningsTranscript,
    EarningsCallInsight,
    TranscriptMetric,
)

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=settings.google_api_key)


def load_presentation_prompt() -> str:
    """Load the investor presentation prompt template."""
    prompt_path = Path(__file__).parent.parent / "prompts" / "investor_presentation.txt"
    return prompt_path.read_text()


async def gather_company_data(
    db: AsyncSession,
    company_id: UUID,
) -> dict[str, Any]:
    """
    Gather all available data for a company from various sources.

    Args:
        db: Database session
        company_id: Company UUID

    Returns:
        Dictionary containing all structured data
    """
    data: dict[str, Any] = {}

    # Get company info
    result = await db.execute(
        select(Company).where(Company.id == company_id)
    )
    company = result.scalar_one_or_none()
    if not company:
        raise ValueError(f"Company {company_id} not found")

    data["company_name"] = company.name

    # Get all reports for this company
    result = await db.execute(
        select(Report).where(Report.company_id == company_id)
    )
    reports = result.scalars().all()
    report_ids = [r.id for r in reports]

    if not report_ids:
        raise ValueError(f"No reports found for company {company_id}")

    # Gather investor presentation data
    investor_data = await gather_investor_data(db, report_ids)
    if investor_data:
        data["investor_presentation"] = investor_data

    # Gather debt data
    debt_data = await gather_debt_data(db, report_ids)
    if debt_data:
        data["debt_presentation"] = debt_data

    # Gather rating data
    rating_data = await gather_rating_data(db, report_ids)
    if rating_data:
        data["rating_reports"] = rating_data

    # Gather earnings transcript data
    transcript_data = await gather_transcript_data(db, report_ids)
    if transcript_data:
        data["earnings_transcripts"] = transcript_data

    return data


async def gather_investor_data(
    db: AsyncSession,
    report_ids: list[UUID],
) -> dict[str, Any] | None:
    """Gather investor presentation data."""
    data = {}

    # Get investor presentation
    result = await db.execute(
        select(InvestorPresentation).where(
            InvestorPresentation.report_id.in_(report_ids)
        )
    )
    presentations = result.scalars().all()
    if presentations:
        data["presentations"] = [
            {
                "title": p.presentation_title,
                "date": p.presentation_date.isoformat() if p.presentation_date else None,
                "fiscal_period": p.fiscal_period,
                "company_overview": p.company_overview,
                "investment_highlights": p.investment_highlights,
                "currency": p.currency_primary,
                "revenue_current": float(p.revenue_current) if p.revenue_current else None,
                "revenue_unit": p.revenue_unit,
                "net_income_current": float(p.net_income_current) if p.net_income_current else None,
                "net_income_unit": p.net_income_unit,
            }
            for p in presentations
        ]

    # Get KPIs
    result = await db.execute(
        select(InvestorKPI).where(InvestorKPI.report_id.in_(report_ids))
    )
    kpis = result.scalars().all()
    if kpis:
        data["kpis"] = [
            {
                "name": k.kpi_name,
                "category": k.kpi_category,
                "value": k.kpi_value,
                "unit": k.kpi_unit,
                "previous_value": k.previous_value,
                "change_percent": float(k.change_percent) if k.change_percent else None,
                "trend": k.trend,
                "description": k.description,
                "time_period": k.time_period,
            }
            for k in kpis
        ]

    # Get segments
    result = await db.execute(
        select(InvestorSegment).where(InvestorSegment.report_id.in_(report_ids))
    )
    segments = result.scalars().all()
    if segments:
        data["segments"] = [
            {
                "name": s.segment_name,
                "description": s.segment_description,
                "revenue": float(s.revenue) if s.revenue else None,
                "revenue_unit": s.revenue_unit,
                "revenue_growth_percent": float(s.revenue_growth_percent) if s.revenue_growth_percent else None,
                "operating_profit": float(s.operating_profit) if s.operating_profit else None,
                "operating_margin_percent": float(s.operating_margin_percent) if s.operating_margin_percent else None,
            }
            for s in segments
        ]

    # Get guidance
    result = await db.execute(
        select(InvestorGuidance).where(InvestorGuidance.report_id.in_(report_ids))
    )
    guidance = result.scalars().all()
    if guidance:
        data["guidance"] = [
            {
                "type": g.guidance_type,
                "metric_name": g.metric_name,
                "value": g.guidance_value,
                "range_low": g.guidance_range_low,
                "range_high": g.guidance_range_high,
                "unit": g.unit,
                "time_period": g.time_period,
                "is_new": g.is_new,
                "is_reaffirmed": g.is_reaffirmed,
            }
            for g in guidance
        ]

    # Get pipeline projects
    result = await db.execute(
        select(InvestorPipelineProject).where(
            InvestorPipelineProject.report_id.in_(report_ids)
        )
    )
    projects = result.scalars().all()
    if projects:
        data["pipeline_projects"] = [
            {
                "name": p.project_name,
                "type": p.project_type,
                "segment": p.segment,
                "location": p.location,
                "description": p.description,
                "investment": float(p.total_investment) if p.total_investment else None,
                "investment_unit": p.investment_unit,
                "status": p.status,
                "expected_completion": p.expected_completion.isoformat() if p.expected_completion else None,
            }
            for p in projects
        ]

    # Get highlights
    result = await db.execute(
        select(InvestorHighlight).where(
            InvestorHighlight.report_id.in_(report_ids)
        )
    )
    highlights = result.scalars().all()
    if highlights:
        data["highlights"] = [
            {
                "category": h.category,
                "type": h.highlight_type,
                "title": h.title,
                "description": h.description,
                "metric_value": h.metric_value,
                "metric_unit": h.metric_unit,
            }
            for h in highlights
        ]

    return data if data else None


async def gather_debt_data(
    db: AsyncSession,
    report_ids: list[UUID],
) -> dict[str, Any] | None:
    """Gather debt presentation data."""
    data = {}

    # Get debt presentations
    result = await db.execute(
        select(DebtPresentation).where(
            DebtPresentation.report_id.in_(report_ids)
        )
    )
    presentations = result.scalars().all()

    if not presentations:
        return None

    # Get presentation IDs for querying related tables
    presentation_ids = [p.id for p in presentations]

    if presentations:
        data["presentations"] = [
            {
                "title": p.presentation_title,
                "date": p.presentation_date.isoformat() if p.presentation_date else None,
                "issuer": p.issuer_name,
                "highlights": p.key_credit_highlights,
            }
            for p in presentations
        ]

    # Get instruments using debt_presentation_id
    result = await db.execute(
        select(DebtInstrument).where(
            DebtInstrument.debt_presentation_id.in_(presentation_ids)
        )
    )
    instruments = result.scalars().all()
    if instruments:
        data["instruments"] = [
            {
                "name": i.name,
                "type": i.instrument_type,
                "currency": i.currency,
                "amount": float(i.amount_outstanding) if i.amount_outstanding else None,
                "maturity_date": i.maturity_date.isoformat() if i.maturity_date else None,
                "coupon_rate": float(i.coupon_rate) if i.coupon_rate else None,
                "is_sustainable": i.is_sustainable_instrument,
            }
            for i in instruments
        ]

    # Get capital structure using debt_presentation_id
    result = await db.execute(
        select(DebtCapitalStructure).where(
            DebtCapitalStructure.debt_presentation_id.in_(presentation_ids)
        )
    )
    structures = result.scalars().all()
    if structures:
        data["capital_structure"] = [
            {
                "total_debt": float(s.total_debt) if s.total_debt else None,
                "net_debt": float(s.net_debt) if s.net_debt else None,
                "cash": float(s.cash_and_equivalents) if s.cash_and_equivalents else None,
                "fixed_rate_percent": float(s.fixed_rate_percent) if s.fixed_rate_percent else None,
                "floating_rate_percent": float(s.floating_rate_percent) if s.floating_rate_percent else None,
                "avg_maturity_years": float(s.avg_maturity_years) if s.avg_maturity_years else None,
            }
            for s in structures
        ]

    # Get maturity buckets using debt_presentation_id
    result = await db.execute(
        select(DebtMaturityBucket).where(
            DebtMaturityBucket.debt_presentation_id.in_(presentation_ids)
        )
    )
    buckets = result.scalars().all()
    if buckets:
        data["maturity_profile"] = [
            {
                "period": b.period_label,
                "amount": float(b.amount) if b.amount else None,
                "unit": b.amount_unit,
            }
            for b in buckets
        ]

    # Get liquidity using debt_presentation_id
    result = await db.execute(
        select(DebtLiquidityPosition).where(
            DebtLiquidityPosition.debt_presentation_id.in_(presentation_ids)
        )
    )
    liquidity = result.scalars().all()
    if liquidity:
        data["liquidity"] = [
            {
                "cash": float(l.cash_and_equivalents) if l.cash_and_equivalents else None,
                "undrawn_facilities": float(l.undrawn_facilities) if l.undrawn_facilities else None,
                "total_liquidity": float(l.total_liquidity) if l.total_liquidity else None,
                "unit": l.liquidity_unit,
            }
            for l in liquidity
        ]

    return data if data else None


async def gather_rating_data(
    db: AsyncSession,
    report_ids: list[UUID],
) -> dict[str, Any] | None:
    """Gather rating agency data."""
    data = {}

    # Get rating reports
    result = await db.execute(
        select(RatingReport).where(
            RatingReport.report_id.in_(report_ids)
        )
    )
    reports = result.scalars().all()

    if not reports:
        return None

    for report in reports:
        rating_data = {
            "agency": report.agency,
            "rating": report.primary_rating,
            "outlook": report.outlook,
            "rated_entity": report.rated_entity_name,
            "sector": report.sector,
            "publication_date": report.publication_date.isoformat() if report.publication_date else None,
        }

        # Get drivers
        result = await db.execute(
            select(RatingDriver).where(
                RatingDriver.rating_report_id == report.id
            )
        )
        drivers = result.scalars().all()
        if drivers:
            rating_data["drivers"] = [
                {
                    "type": d.driver_type,
                    "title": d.title,
                    "content": d.text_content,
                }
                for d in drivers
            ]

        # Get ESG scores
        result = await db.execute(
            select(RatingESGScores).where(
                RatingESGScores.rating_report_id == report.id
            )
        )
        esg = result.scalar_one_or_none()
        if esg:
            rating_data["esg"] = {
                "cis_score": esg.cis_score,
                "environmental_score": esg.environmental_score,
                "social_score": esg.social_score,
                "governance_score": esg.governance_score,
            }

        data[report.agency or "unknown"] = rating_data

    return data if data else None


async def gather_transcript_data(
    db: AsyncSession,
    report_ids: list[UUID],
) -> dict[str, Any] | None:
    """Gather earnings transcript data."""
    data = {}

    # Get transcripts
    result = await db.execute(
        select(EarningsTranscript).where(
            EarningsTranscript.report_id.in_(report_ids)
        )
    )
    transcripts = result.scalars().all()

    if not transcripts:
        return None

    for transcript in transcripts:
        transcript_data = {
            "title": transcript.event_title,
            "date": transcript.event_date.isoformat() if transcript.event_date else None,
            "fiscal_period": transcript.fiscal_period,
        }

        # Get insights
        result = await db.execute(
            select(EarningsCallInsight).where(
                EarningsCallInsight.transcript_id == transcript.id
            )
        )
        insights = result.scalar_one_or_none()
        if insights:
            transcript_data["insights"] = {
                "overall_tone": insights.overall_tone,
                "key_takeaways": insights.key_takeaways or [],
                "commitments": insights.commitments_made or [],
                "unresolved_questions": insights.unresolved_questions or [],
                "pressure_points": insights.pressure_points or [],
                "follow_ups": insights.follow_up_items or [],
            }

        # Get metrics
        result = await db.execute(
            select(TranscriptMetric).where(
                TranscriptMetric.transcript_id == transcript.id
            )
        )
        metrics = result.scalars().all()
        if metrics:
            transcript_data["metrics"] = [
                {
                    "name": m.metric_name,
                    "value": m.metric_value,
                    "text": m.metric_text,
                    "context": m.context,
                }
                for m in metrics
            ]

        data[transcript.event_title or "transcript"] = transcript_data

    return data if data else None


async def generate_investor_presentation(
    db: AsyncSession,
    company_id: UUID,
) -> str:
    """
    Generate an investor presentation for a company.

    Args:
        db: Database session
        company_id: Company UUID

    Returns:
        Markdown presentation content
    """
    logger.info(f"Generating investor presentation for company {company_id}")

    # Gather all data
    structured_data = await gather_company_data(db, company_id)

    # Load prompt template
    prompt_template = load_presentation_prompt()

    # Format the data as JSON
    data_json = json.dumps(structured_data, indent=2, default=str)

    # Construct full prompt
    full_prompt = f"{prompt_template}\n\n========================\nSTRUCTURED DATA\n========================\n\n{data_json}\n\n========================\nGENERATE PRESENTATION NOW\n========================"

    # Call Gemini
    logger.info(f"Calling Gemini to generate presentation (data size: {len(data_json)} chars)")

    model = genai.GenerativeModel(settings.gemini_model_id)
    response = model.generate_content(
        full_prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.3,  # Lower temperature for more factual output
            max_output_tokens=8192,
        ),
    )

    presentation_markdown = response.text

    logger.info(f"Generated presentation ({len(presentation_markdown)} chars)")

    return presentation_markdown
