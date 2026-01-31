"""Repository for investor presentation data."""

import logging
from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import investor_models as InvestorModels
from app.investor_models import InvestorPresentationExtended

logger = logging.getLogger(__name__)


class InvestorPresentationRepository:
    """Repository for saving investor presentation data."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_investor_presentation_data(
        self,
        report_id: UUID,
        report_data: InvestorPresentationExtended,
    ) -> None:
        """
        Save investor presentation specific data to the database.

        Args:
            report_id: The report ID from the reports table
            report_data: Validated InvestorPresentationExtended Pydantic model
        """
        if not report_data.investor_presentation:
            logger.warning(f"No investor_presentation data found for report {report_id}")
            return

        # 1. Save main investor presentation record
        # Convert investment_highlights list to newline-separated string
        highlights_str = None
        if report_data.investor_presentation.investment_highlights:
            highlights_str = '\n'.join(f"• {h}" for h in report_data.investor_presentation.investment_highlights)

        investor_pres = InvestorModels.InvestorPresentation(
            report_id=report_id,
            presentation_title=report_data.investor_presentation.presentation_title,
            presentation_date=report_data.investor_presentation.presentation_date,
            fiscal_period=report_data.investor_presentation.fiscal_period,
            company_overview=report_data.investor_presentation.company_overview,
            investment_highlights=highlights_str,
            currency_primary=report_data.investor_presentation.currency_primary,
            revenue_current=Decimal(str(report_data.investor_presentation.revenue_current)) if report_data.investor_presentation.revenue_current is not None else None,
            revenue_unit=report_data.investor_presentation.revenue_unit,
            net_income_current=Decimal(str(report_data.investor_presentation.net_income_current)) if report_data.investor_presentation.net_income_current is not None else None,
            net_income_unit=report_data.investor_presentation.net_income_unit,
            total_assets=Decimal(str(report_data.investor_presentation.total_assets)) if report_data.investor_presentation.total_assets is not None else None,
            total_assets_unit=report_data.investor_presentation.total_assets_unit,
            market_cap=Decimal(str(report_data.investor_presentation.market_cap)) if report_data.investor_presentation.market_cap is not None else None,
            market_cap_unit=report_data.investor_presentation.market_cap_unit,
            strategic_priorities=report_data.investor_presentation.strategic_priorities,
            growth_drivers=report_data.investor_presentation.growth_drivers,
            competitive_advantages=report_data.investor_presentation.competitive_advantages,
            esg_highlights=report_data.investor_presentation.esg_highlights,
        )
        self.session.add(investor_pres)
        await self.session.flush()  # Get the ID

        logger.info(f"Saved investor presentation header for report {report_id}")

        # 2. Save investor KPIs
        for kpi in report_data.investor_kpis:
            db_kpi = InvestorModels.InvestorKPI(
                report_id=report_id,
                kpi_name=kpi.kpi_name,
                kpi_category=kpi.kpi_category,
                kpi_value=kpi.kpi_value,
                kpi_unit=kpi.kpi_unit,
                previous_value=kpi.previous_value,
                change_percent=Decimal(str(kpi.change_percent)) if kpi.change_percent is not None else None,
                trend=kpi.trend,
                description=kpi.description,
                time_period=kpi.time_period,
                comparison_period=kpi.comparison_period,
                page_number=kpi.page_number,
                source_block_id=kpi.source_block_id,
            )
            self.session.add(db_kpi)

        logger.info(f"Saved {len(report_data.investor_kpis)} investor KPIs for report {report_id}")

        # 3. Save investor tables
        for table in report_data.investor_tables:
            db_table = InvestorModels.InvestorTable(
                report_id=report_id,
                table_title=table.table_title,
                table_category=table.table_category,
                table_type=table.table_type,
                headers=table.headers if table.headers else None,
                rows=table.rows if table.rows else None,
                notes=table.notes,
                units=table.units,
                time_period=table.time_period,
                page_number=table.page_number,
                source_block_id=table.source_block_id,
            )
            self.session.add(db_table)

        logger.info(f"Saved {len(report_data.investor_tables)} investor tables for report {report_id}")

        # 4. Save investor segments
        for segment in report_data.investor_segments:
            db_segment = InvestorModels.InvestorSegment(
                report_id=report_id,
                segment_name=segment.segment_name,
                segment_description=segment.segment_description,
                revenue=Decimal(str(segment.revenue)) if segment.revenue is not None else None,
                revenue_unit=segment.revenue_unit,
                revenue_growth_percent=Decimal(str(segment.revenue_growth_percent)) if segment.revenue_growth_percent is not None else None,
                operating_profit=Decimal(str(segment.operating_profit)) if segment.operating_profit is not None else None,
                operating_profit_unit=segment.operating_profit_unit,
                operating_margin_percent=Decimal(str(segment.operating_margin_percent)) if segment.operating_margin_percent is not None else None,
                assets=Decimal(str(segment.assets)) if segment.assets is not None else None,
                assets_unit=segment.assets_unit,
                employees=segment.employees,
                key_projects=segment.key_projects,
                strategic_focus=segment.strategic_focus,
                time_period=segment.time_period,
                page_number=segment.page_number,
                source_block_id=segment.source_block_id,
            )
            self.session.add(db_segment)

        logger.info(f"Saved {len(report_data.investor_segments)} investor segments for report {report_id}")

        # 5. Save investor guidance
        for guidance in report_data.investor_guidance:
            db_guidance = InvestorModels.InvestorGuidance(
                report_id=report_id,
                guidance_type=guidance.guidance_type,
                metric_name=guidance.metric_name,
                guidance_value=guidance.guidance_value,
                guidance_range_low=guidance.guidance_range_low,
                guidance_range_high=guidance.guidance_range_high,
                unit=guidance.unit,
                time_period=guidance.time_period,
                assumptions=guidance.assumptions,
                confidence_level=guidance.confidence_level,
                is_new=guidance.is_new,
                is_reaffirmed=guidance.is_reaffirmed,
                is_revised=guidance.is_revised,
                previous_guidance=guidance.previous_guidance,
                page_number=guidance.page_number,
                source_block_id=guidance.source_block_id,
            )
            self.session.add(db_guidance)

        logger.info(f"Saved {len(report_data.investor_guidance)} investor guidance items for report {report_id}")

        # 6. Save investor pipeline projects
        for project in report_data.investor_pipeline_projects:
            db_project = InvestorModels.InvestorPipelineProject(
                report_id=report_id,
                project_name=project.project_name,
                project_type=project.project_type,
                segment=project.segment,
                location=project.location,
                description=project.description,
                total_investment=Decimal(str(project.total_investment)) if project.total_investment is not None else None,
                investment_unit=project.investment_unit,
                investment_to_date=Decimal(str(project.investment_to_date)) if project.investment_to_date is not None else None,
                expected_revenue=Decimal(str(project.expected_revenue)) if project.expected_revenue is not None else None,
                expected_revenue_unit=project.expected_revenue_unit,
                expected_return_percent=Decimal(str(project.expected_return_percent)) if project.expected_return_percent is not None else None,
                status=project.status,
                start_date=project.start_date,
                expected_completion=project.expected_completion,
                completion_percent=Decimal(str(project.completion_percent)) if project.completion_percent is not None else None,
                strategic_importance=project.strategic_importance,
                key_milestones=project.key_milestones,
                page_number=project.page_number,
                source_block_id=project.source_block_id,
            )
            self.session.add(db_project)

        logger.info(f"Saved {len(report_data.investor_pipeline_projects)} investor pipeline projects for report {report_id}")

        # 7. Save investor highlights
        for highlight in report_data.investor_highlights:
            db_highlight = InvestorModels.InvestorHighlight(
                report_id=report_id,
                category=highlight.category,
                highlight_type=highlight.highlight_type,
                title=highlight.title,
                description=highlight.description,
                metric_value=highlight.metric_value,
                metric_unit=highlight.metric_unit,
                time_period=highlight.time_period,
                significance=highlight.significance,
                page_number=highlight.page_number,
                source_block_id=highlight.source_block_id,
            )
            self.session.add(db_highlight)

        logger.info(f"Saved {len(report_data.investor_highlights)} investor highlights for report {report_id}")

        logger.info(f"Successfully saved all investor presentation data for report {report_id}")
