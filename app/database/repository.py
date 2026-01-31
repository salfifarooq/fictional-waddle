"""Repository layer for database CRUD operations."""

import logging
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import models as db_models
from app.models import AnnualReport
from app.rating_models import AnnualReportExtended
from app.debt_models import DebtPresentationExtended
from app.database.rating_repository import RatingReportRepository
from app.database.debt_repository import DebtPresentationRepository

logger = logging.getLogger(__name__)


class CompanyRepository:
    """Repository for company operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_or_create(self, name: str) -> db_models.Company:
        """
        Get existing company or create new one.

        Args:
            name: Company name

        Returns:
            Company instance
        """
        # Try to find existing company
        result = await self.session.execute(
            select(db_models.Company).where(db_models.Company.name == name)
        )
        company = result.scalar_one_or_none()

        if company:
            logger.info(f"Found existing company: {name} (id={company.id})")
            return company

        # Create new company
        company = db_models.Company(name=name)
        self.session.add(company)
        await self.session.flush()  # Get the ID without committing
        logger.info(f"Created new company: {name} (id={company.id})")

        return company


class ReportRepository:
    """Repository for report operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def report_exists(self, report_id: UUID) -> bool:
        """
        Check if a report already exists in the database.

        Args:
            report_id: Report UUID

        Returns:
            True if report exists, False otherwise
        """
        result = await self.session.execute(
            select(db_models.Report).where(db_models.Report.id == report_id)
        )
        return result.scalar_one_or_none() is not None

    async def create_basic_report(
        self,
        report_id: UUID,
        company_name: str | None,
        title: str | None,
        fiscal_year: int | None,
        source_file_path: str,
        document_type: str,
        raw_extraction: dict
    ) -> db_models.Report:
        """
        Create a basic report record without all the detailed extraction data.
        Used for document types like transcripts that have their own data structure.

        Args:
            report_id: UUID for the report
            company_name: Company name
            title: Report title
            fiscal_year: Fiscal year
            source_file_path: Path to source file
            document_type: Type of document
            raw_extraction: Raw extracted data dict

        Returns:
            Created Report instance
        """
        logger.info(f"Creating basic report {report_id} (type: {document_type})")

        # Get or create company
        company = None
        if company_name:
            company_repo = CompanyRepository(self.session)
            company = await company_repo.get_or_create(company_name)

        # Create report
        report = db_models.Report(
            id=report_id,
            company_id=company.id if company else None,
            title=title,
            report_type=document_type,
            document_type=document_type,
            fiscal_year=fiscal_year,
            currency_primary=None,
            total_pages=None,
            source_file_path=source_file_path,
            processing_status="completed",
            processed_at=datetime.utcnow(),
            raw_extraction=raw_extraction,
        )
        self.session.add(report)
        await self.session.flush()

        logger.info(f"Created basic report {report_id}")
        return report

    async def create_report(
        self, report_data: AnnualReport | AnnualReportExtended, source_file_path: str, document_type: str = "annual_report"
    ) -> db_models.Report:
        """
        Save complete annual report or rating report to database.

        Args:
            report_data: Validated AnnualReport or AnnualReportExtended Pydantic model
            source_file_path: Path to the source PDF file
            document_type: Type of document (annual_report, rating_report, etc.)

        Returns:
            Saved Report instance
        """
        logger.info(f"Saving report {report_data.document.id} to database (type: {document_type})")

        report_id = UUID(report_data.document.id)
        
        # Check if report already exists
        if await self.report_exists(report_id):
            logger.warning(f"Report {report_id} already exists in database, skipping creation")
            existing_report = await self.get_report(report_id)
            if existing_report:
                return existing_report

        # Get or create company
        company = None
        if report_data.document.company_name:
            company_repo = CompanyRepository(self.session)
            company = await company_repo.get_or_create(
                report_data.document.company_name
            )

        # Create report
        report = db_models.Report(
            id=report_id,
            company_id=company.id if company else None,
            title=report_data.document.title,
            report_type=report_data.document.report_type,
            document_type=document_type,
            fiscal_year=report_data.document.fiscal_year,
            currency_primary=report_data.document.currency_primary,
            total_pages=report_data.document.total_pages,
            source_file_path=source_file_path,
            processing_status="completed",
            processed_at=datetime.utcnow(),
            raw_extraction=report_data.model_dump(mode="json"),
        )
        self.session.add(report)

        # Create sections
        for section in report_data.sections:
            # Generate unique section ID by combining report ID with section ID
            unique_section_id = f"{report.id}_{section.id}"

            # Check if section already exists
            existing_section = None
            try:
                result = await self.session.execute(
                    select(db_models.Section).where(db_models.Section.id == unique_section_id)
                )
                existing_section = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if section {unique_section_id} exists: {e}")

            # Skip if section already exists
            if existing_section:
                logger.debug(f"Section {unique_section_id} already exists, skipping")
                continue

            page_start, page_end = None, None
            if section.page_range:
                page_start, page_end = section.page_range

            # Generate unique parent section ID if present
            parent_section_id = None
            if section.parent_section_id:
                parent_section_id = f"{report.id}_{section.parent_section_id}"

            db_section = db_models.Section(
                id=unique_section_id,
                report_id=report.id,
                title=section.title,
                level=section.level,
                section_type=section.section_type,
                page_start=page_start,
                page_end=page_end,
                parent_section_id=parent_section_id,
            )
            self.session.add(db_section)

        # Create KPIs
        for kpi in report_data.kpis:
            # Generate unique KPI ID by combining report ID with KPI ID
            unique_kpi_id = f"{report.id}_{kpi.id}"

            # Check if KPI already exists
            existing_kpi = None
            try:
                result = await self.session.execute(
                    select(db_models.KPI).where(db_models.KPI.id == unique_kpi_id)
                )
                existing_kpi = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if KPI {unique_kpi_id} exists: {e}")

            # Skip if KPI already exists
            if existing_kpi:
                logger.debug(f"KPI {unique_kpi_id} already exists, skipping")
                continue

            # Determine if value is numeric or text
            value_numeric = None
            value_text = None

            if isinstance(kpi.value, (int, float)):
                value_numeric = float(kpi.value)
            elif kpi.value is not None:
                value_text = str(kpi.value)

            # Generate unique section ID if present
            section_id = None
            if kpi.section_id:
                section_id = f"{report.id}_{kpi.section_id}"

            db_kpi = db_models.KPI(
                id=unique_kpi_id,
                report_id=report.id,
                name=kpi.name,
                original_label=kpi.original_label,
                value_numeric=value_numeric,
                value_text=value_text,
                unit=kpi.unit,
                currency=kpi.currency,
                fiscal_year=kpi.fiscal_year,
                period=kpi.period,
                section_id=section_id,
                source_block_id=kpi.source_block_id,
            )
            self.session.add(db_kpi)

        # Create tables
        for table in report_data.tables:
            # Generate unique table ID by combining report ID with table ID
            unique_table_id = f"{report.id}_{table.id}"

            # Check if table already exists (in case of retry)
            existing_table = None
            try:
                result = await self.session.execute(
                    select(db_models.ReportTable).where(db_models.ReportTable.id == unique_table_id)
                )
                existing_table = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if table {unique_table_id} exists: {e}")

            # Skip if table already exists
            if existing_table:
                logger.debug(f"Table {unique_table_id} already exists, skipping")
                continue

            table_data = {
                "headers": table.headers,
                "rows": [row.model_dump() for row in table.rows],
                "units": table.units,
            }

            # Generate unique section ID if present
            section_id = None
            if table.section_id:
                section_id = f"{report.id}_{table.section_id}"

            db_table = db_models.ReportTable(
                id=unique_table_id,
                report_id=report.id,
                title=table.title,
                section_id=section_id,
                page_number=table.page_number,
                table_data=table_data,
            )
            self.session.add(db_table)

        # Create charts
        for chart in report_data.charts:
            # Generate unique chart ID by combining report ID with chart ID
            unique_chart_id = f"{report.id}_{chart.id}"

            # Check if chart already exists (in case of retry)
            existing_chart = None
            try:
                result = await self.session.execute(
                    select(db_models.Chart).where(db_models.Chart.id == unique_chart_id)
                )
                existing_chart = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if chart {unique_chart_id} exists: {e}")

            # Skip if chart already exists
            if existing_chart:
                logger.debug(f"Chart {unique_chart_id} already exists, skipping")
                continue

            chart_data = {
                "series": [point.model_dump() for point in chart.series]
            }

            # Generate unique section ID if present
            section_id = None
            if chart.section_id:
                section_id = f"{report.id}_{chart.section_id}"

            db_chart = db_models.Chart(
                id=unique_chart_id,
                report_id=report.id,
                title=chart.title,
                chart_type=chart.chart_type,
                section_id=section_id,
                page_number=chart.page_number,
                chart_data=chart_data,
            )
            self.session.add(db_chart)

        # Create narratives
        for narrative in report_data.narratives:
            # Generate unique narrative ID by combining report ID with narrative ID
            unique_narrative_id = f"{report.id}_{narrative.id}"

            # Check if narrative already exists
            existing_narrative = None
            try:
                result = await self.session.execute(
                    select(db_models.Narrative).where(db_models.Narrative.id == unique_narrative_id)
                )
                existing_narrative = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if narrative {unique_narrative_id} exists: {e}")

            # Skip if narrative already exists
            if existing_narrative:
                logger.debug(f"Narrative {unique_narrative_id} already exists, skipping")
                continue

            page_start, page_end = None, None
            if narrative.page_range:
                page_start, page_end = narrative.page_range

            # Generate unique section ID if present
            section_id = None
            if narrative.section_id:
                section_id = f"{report.id}_{narrative.section_id}"

            db_narrative = db_models.Narrative(
                id=unique_narrative_id,
                report_id=report.id,
                title=narrative.title,
                section_id=section_id,
                page_start=page_start,
                page_end=page_end,
                summary=narrative.summary,
                themes=narrative.themes if narrative.themes else None,
            )
            self.session.add(db_narrative)

        # Create risks
        for risk in report_data.risks:
            # Generate unique risk ID by combining report ID with risk ID
            unique_risk_id = f"{report.id}_{risk.id}"

            # Check if risk already exists
            existing_risk = None
            try:
                result = await self.session.execute(
                    select(db_models.Risk).where(db_models.Risk.id == unique_risk_id)
                )
                existing_risk = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if risk {unique_risk_id} exists: {e}")

            # Skip if risk already exists
            if existing_risk:
                logger.debug(f"Risk {unique_risk_id} already exists, skipping")
                continue

            # Generate unique section ID if present
            section_id = None
            if risk.section_id:
                section_id = f"{report.id}_{risk.section_id}"

            db_risk = db_models.Risk(
                id=unique_risk_id,
                report_id=report.id,
                name=risk.name,
                description=risk.description,
                mitigation=risk.mitigation,
                risk_category=risk.risk_category,
                likelihood=risk.likelihood,
                impact=risk.impact,
                section_id=section_id,
                page_numbers=risk.page_numbers if risk.page_numbers else None,
            )
            self.session.add(db_risk)

        # Create strategies
        for strategy in report_data.strategies:
            # Generate unique strategy ID by combining report ID with strategy ID
            unique_strategy_id = f"{report.id}_{strategy.id}"

            # Check if strategy already exists
            existing_strategy = None
            try:
                result = await self.session.execute(
                    select(db_models.Strategy).where(db_models.Strategy.id == unique_strategy_id)
                )
                existing_strategy = result.scalar_one_or_none()
            except Exception as e:
                logger.warning(f"Error checking if strategy {unique_strategy_id} exists: {e}")

            # Skip if strategy already exists
            if existing_strategy:
                logger.debug(f"Strategy {unique_strategy_id} already exists, skipping")
                continue

            # Generate unique section ID if present
            section_id = None
            if strategy.section_id:
                section_id = f"{report.id}_{strategy.section_id}"

            db_strategy = db_models.Strategy(
                id=unique_strategy_id,
                report_id=report.id,
                name=strategy.name,
                pillars=strategy.pillars if strategy.pillars else None,
                description=strategy.description,
                time_horizon=strategy.time_horizon,
                section_id=section_id,
            )
            self.session.add(db_strategy)

        # Create entities
        if report_data.entities:
            for segment in report_data.entities.segments:
                unique_entity_id = f"{report.id}_{segment.id}"
                db_entity = db_models.Entity(
                    id=unique_entity_id,
                    report_id=report.id,
                    entity_type="segment",
                    name=segment.name,
                )
                self.session.add(db_entity)

            for geography in report_data.entities.geographies:
                unique_entity_id = f"{report.id}_{geography.id}"
                db_entity = db_models.Entity(
                    id=unique_entity_id,
                    report_id=report.id,
                    entity_type="geography",
                    name=geography.name,
                )
                self.session.add(db_entity)

            for partner in report_data.entities.partners:
                unique_entity_id = f"{report.id}_{partner.id}"
                db_entity = db_models.Entity(
                    id=unique_entity_id,
                    report_id=report.id,
                    entity_type="partner",
                    name=partner.name,
                )
                self.session.add(db_entity)

        await self.session.flush()

        # Save rating report data if this is a rating report
        if document_type == "rating_report" and isinstance(report_data, AnnualReportExtended):
            rating_repo = RatingReportRepository(self.session)
            await rating_repo.save_rating_report_data(report_id, report_data)
            logger.info(f"Saved rating report data for {report_id}")

        # Save debt presentation data if this is a debt presentation
        if document_type == "debt_presentation" and isinstance(report_data, DebtPresentationExtended):
            debt_repo = DebtPresentationRepository(self.session)
            await debt_repo.save_debt_presentation_data(report_id, report_data)
            logger.info(f"Saved debt presentation data for {report_id}")

        logger.info(f"Successfully saved report {report.id} with all related data")

        return report
    
    async def get_report(self, report_id: UUID) -> db_models.Report | None:
        """
        Get report with all related data.

        Args:
            report_id: Report UUID

        Returns:
            Report instance or None if not found
        """
        result = await self.session.execute(
            select(db_models.Report)
            .where(db_models.Report.id == report_id)
            .options(
                selectinload(db_models.Report.company),
                selectinload(db_models.Report.sections),
                selectinload(db_models.Report.kpis),
                selectinload(db_models.Report.tables),
                selectinload(db_models.Report.charts),
                selectinload(db_models.Report.narratives),
                selectinload(db_models.Report.risks),
                selectinload(db_models.Report.strategies),
                selectinload(db_models.Report.entities),
            )
        )
        return result.scalar_one_or_none()

    async def get_report_kpis(self, report_id: UUID) -> list[db_models.KPI]:
        """Get KPIs for a report."""
        result = await self.session.execute(
            select(db_models.KPI).where(db_models.KPI.report_id == report_id)
        )
        return list(result.scalars().all())

    async def get_report_tables(
        self, report_id: UUID
    ) -> list[db_models.ReportTable]:
        """Get tables for a report."""
        result = await self.session.execute(
            select(db_models.ReportTable).where(
                db_models.ReportTable.report_id == report_id
            )
        )
        return list(result.scalars().all())

    async def get_report_charts(self, report_id: UUID) -> list[db_models.Chart]:
        """Get charts for a report."""
        result = await self.session.execute(
            select(db_models.Chart).where(db_models.Chart.report_id == report_id)
        )
        return list(result.scalars().all())

    async def get_report_narratives(
        self, report_id: UUID
    ) -> list[db_models.Narrative]:
        """Get narratives for a report."""
        result = await self.session.execute(
            select(db_models.Narrative).where(
                db_models.Narrative.report_id == report_id
            )
        )
        return list(result.scalars().all())

    async def get_report_risks(self, report_id: UUID) -> list[db_models.Risk]:
        """Get risks for a report."""
        result = await self.session.execute(
            select(db_models.Risk).where(db_models.Risk.report_id == report_id)
        )
        return list(result.scalars().all())

    async def get_report_strategies(
        self, report_id: UUID
    ) -> list[db_models.Strategy]:
        """Get strategies for a report."""
        result = await self.session.execute(
            select(db_models.Strategy).where(
                db_models.Strategy.report_id == report_id
            )
        )
        return list(result.scalars().all())

    async def get_report_sections(self, report_id: UUID) -> list[db_models.Section]:
        """Get sections for a report."""
        result = await self.session.execute(
            select(db_models.Section).where(db_models.Section.report_id == report_id)
        )
        return list(result.scalars().all())

    async def get_report_entities(self, report_id: UUID) -> list[db_models.Entity]:
        """Get entities for a report."""
        result = await self.session.execute(
            select(db_models.Entity).where(db_models.Entity.report_id == report_id)
        )
        return list(result.scalars().all())

    async def list_reports(
        self,
        company_name: str | None = None,
        fiscal_year: int | None = None,
        document_type: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[db_models.Report]:
        """
        List reports with optional filters.

        Args:
            company_name: Filter by company name (optional)
            fiscal_year: Filter by fiscal year (optional)
            document_type: Filter by document type (optional)
            limit: Maximum number of results
            offset: Pagination offset

        Returns:
            List of Report instances
        """
        query = select(db_models.Report).options(
            selectinload(db_models.Report.company)
        )

        # Apply filters
        if company_name:
            query = query.join(db_models.Company).where(
                db_models.Company.name.ilike(f"%{company_name}%")
            )

        if fiscal_year:
            query = query.where(db_models.Report.fiscal_year == fiscal_year)

        if document_type:
            query = query.where(db_models.Report.document_type == document_type)

        # Order by processed_at descending (most recent first)
        query = query.order_by(db_models.Report.processed_at.desc())

        # Apply pagination
        query = query.limit(limit).offset(offset)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def search_kpis(
        self,
        kpi_name: str,
        min_value: float | None = None,
        max_value: float | None = None,
        limit: int = 100,
    ) -> list[db_models.KPI]:
        """
        Search KPIs across all reports.

        Args:
            kpi_name: KPI name to search for (case-insensitive partial match)
            min_value: Minimum value filter (optional)
            max_value: Maximum value filter (optional)
            limit: Maximum number of results

        Returns:
            List of matching KPIs
        """
        query = select(db_models.KPI).where(
            db_models.KPI.name.ilike(f"%{kpi_name}%")
        )

        # Apply value filters
        if min_value is not None:
            query = query.where(db_models.KPI.value_numeric >= min_value)

        if max_value is not None:
            query = query.where(db_models.KPI.value_numeric <= max_value)

        query = query.order_by(db_models.KPI.fiscal_year.desc()).limit(limit)

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def report_exists(self, report_id: UUID) -> bool:
        """Check if report exists."""
        result = await self.session.execute(
            select(db_models.Report.id).where(db_models.Report.id == report_id)
        )
        return result.scalar_one_or_none() is not None

    async def mark_report_failed(
        self, report_id: UUID, error_message: str
    ) -> None:
        """
        Mark report as failed.

        Args:
            report_id: Report UUID
            error_message: Error description
        """
        result = await self.session.execute(
            select(db_models.Report).where(db_models.Report.id == report_id)
        )
        report = result.scalar_one_or_none()

        if report:
            report.processing_status = "failed"
            report.processing_error = error_message
            await self.session.flush()
            logger.error(f"Marked report {report_id} as failed: {error_message}")

    async def delete_report(self, report_id: UUID) -> bool:
        """
        Delete a report and all associated data.

        Args:
            report_id: Report UUID to delete

        Returns:
            True if deleted, False if not found
        """
        result = await self.session.execute(
            select(db_models.Report).where(db_models.Report.id == report_id)
        )
        report = result.scalar_one_or_none()

        if not report:
            logger.warning(f"Report {report_id} not found for deletion")
            return False

        # Delete the report (CASCADE will handle related records)
        await self.session.delete(report)
        await self.session.flush()
        logger.info(f"Deleted report {report_id}")
        return True
