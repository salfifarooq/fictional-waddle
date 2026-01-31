"""Repository layer for rating report database operations."""

import logging
from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.rating_models import (
    RatingReport as RatingReportModel,
    RatingDriver as RatingDriverModel,
    RatingMetric as RatingMetricModel,
    RatingMetricValue as RatingMetricValueModel,
    RatingScorecardFactor as RatingScorecardFactorModel,
    RatingPeer as RatingPeerModel,
    RatingPeerMetric as RatingPeerMetricModel,
    RatingLiquidity as RatingLiquidityModel,
    RatingESGScores as RatingESGScoresModel,
    RatingHistory as RatingHistoryModel,
)
from app.rating_models import AnnualReportExtended

logger = logging.getLogger(__name__)


class RatingReportRepository:
    """Repository for rating report operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_rating_report_data(
        self, report_id: UUID, report_data: AnnualReportExtended
    ) -> RatingReportModel | None:
        """
        Save rating-specific data to database.

        Args:
            report_id: The report UUID
            report_data: Complete report data with rating information

        Returns:
            RatingReportModel instance or None if not a rating report
        """
        if not report_data.rating_report:
            logger.debug(f"Report {report_id} is not a rating report, skipping rating data save")
            return None

        logger.info(f"Saving rating report data for {report_id}")

        # Create main rating report record
        rating_report = RatingReportModel(
            report_id=report_id,
            agency=report_data.rating_report.agency,
            report_type=report_data.rating_report.report_type,
            publication_date=report_data.rating_report.publication_date,
            rated_entity_name=report_data.rating_report.rated_entity_name,
            rated_entity_type=report_data.rating_report.rated_entity_type,
            domicile=report_data.rating_report.domicile,
            sector=report_data.rating_report.sector,
            primary_rating=report_data.rating_report.primary_rating,
            primary_rating_type=report_data.rating_report.primary_rating_type,
            outlook=report_data.rating_report.outlook,
            watchlist_status=report_data.rating_report.watchlist_status,
            rating_date=report_data.rating_report.rating_date,
            previous_rating=report_data.rating_report.previous_rating,
            previous_outlook=report_data.rating_report.previous_outlook,
            summary_text=report_data.rating_report.summary_text,
            analyst_name=report_data.rating_report.analyst_name,
            analyst_phone=report_data.rating_report.analyst_phone,
            analyst_location=report_data.rating_report.analyst_location,
            esg_cis_score=report_data.rating_report.esg_cis_score,
            methodology_name=report_data.rating_report.methodology_name,
            methodology_link=report_data.rating_report.methodology_link,
        )
        self.session.add(rating_report)
        await self.session.flush()  # Get the ID

        logger.info(f"Created rating report record: {rating_report.id}")

        # Save drivers
        for driver in report_data.rating_drivers:
            db_driver = RatingDriverModel(
                rating_report_id=rating_report.id,
                driver_type=driver.driver_type,
                ordinal=driver.ordinal,
                title=driver.title,
                text_content=driver.text_content,
                page_number=driver.page_number,
                source_block_id=driver.source_block_id,
            )
            self.session.add(db_driver)

        logger.info(f"Saved {len(report_data.rating_drivers)} rating drivers")

        # Save metrics with values
        for metric in report_data.rating_metrics:
            db_metric = RatingMetricModel(
                rating_report_id=rating_report.id,
                metric_name=metric.metric_name,
                display_name=metric.display_name,
                category=metric.category,
                unit=metric.unit,
            )
            self.session.add(db_metric)
            await self.session.flush()  # Get the metric ID

            for value in metric.values:
                db_value = RatingMetricValueModel(
                    rating_metric_id=db_metric.id,
                    period_label=value.period_label,
                    period_type=value.period_type,
                    fiscal_year=value.fiscal_year,
                    value=Decimal(str(value.value)) if value.value is not None else None,
                    raw_text=value.raw_text,
                    page_number=value.page_number,
                    source_block_id=value.source_block_id,
                )
                self.session.add(db_value)

        logger.info(f"Saved {len(report_data.rating_metrics)} rating metrics")

        # Save scorecard factors
        for factor in report_data.rating_scorecard_factors:
            db_factor = RatingScorecardFactorModel(
                rating_report_id=rating_report.id,
                factor_group=factor.factor_group,
                factor_name=factor.factor_name,
                subfactor_name=factor.subfactor_name,
                weight=Decimal(str(factor.weight)) if factor.weight is not None else None,
                current_measure=factor.current_measure,
                current_score=factor.current_score,
                forward_measure=factor.forward_measure,
                forward_score=factor.forward_score,
                page_number=factor.page_number,
                source_block_id=factor.source_block_id,
            )
            self.session.add(db_factor)

        logger.info(f"Saved {len(report_data.rating_scorecard_factors)} scorecard factors")

        # Save peers with metrics
        for peer in report_data.rating_peers:
            db_peer = RatingPeerModel(
                rating_report_id=rating_report.id,
                peer_name=peer.peer_name,
                peer_rating=peer.peer_rating,
                peer_outlook=peer.peer_outlook,
                is_subject_company=peer.is_subject_company,
            )
            self.session.add(db_peer)
            await self.session.flush()  # Get the peer ID

            for metric in peer.metrics:
                db_peer_metric = RatingPeerMetricModel(
                    rating_peer_id=db_peer.id,
                    metric_name=metric.metric_name,
                    period_label=metric.period_label,
                    value=Decimal(str(metric.value)) if metric.value is not None else None,
                    raw_text=metric.raw_text,
                    unit=metric.unit,
                )
                self.session.add(db_peer_metric)

        logger.info(f"Saved {len(report_data.rating_peers)} rating peers")

        # Save liquidity
        if report_data.rating_liquidity:
            liq = report_data.rating_liquidity
            db_liquidity = RatingLiquidityModel(
                rating_report_id=rating_report.id,
                assessment=liq.assessment,
                qualitative_summary=liq.qualitative_summary,
                cash_and_equivalents=Decimal(str(liq.cash_and_equivalents)) if liq.cash_and_equivalents else None,
                undrawn_facilities=Decimal(str(liq.undrawn_facilities)) if liq.undrawn_facilities else None,
                expected_cfo=Decimal(str(liq.expected_cfo)) if liq.expected_cfo else None,
                other_sources=liq.other_sources,
                total_sources=Decimal(str(liq.total_sources)) if liq.total_sources else None,
                debt_maturities_1y=Decimal(str(liq.debt_maturities_1y)) if liq.debt_maturities_1y else None,
                capex_requirements=Decimal(str(liq.capex_requirements)) if liq.capex_requirements else None,
                dividend_requirements=Decimal(str(liq.dividend_requirements)) if liq.dividend_requirements else None,
                other_uses=liq.other_uses,
                total_uses=Decimal(str(liq.total_uses)) if liq.total_uses else None,
                sources_to_uses_ratio=Decimal(str(liq.sources_to_uses_ratio)) if liq.sources_to_uses_ratio else None,
                horizon_months=liq.horizon_months,
                page_start=liq.page_start,
                page_end=liq.page_end,
            )
            self.session.add(db_liquidity)
            logger.info("Saved liquidity assessment")

        # Save ESG scores
        if report_data.rating_esg_scores:
            esg = report_data.rating_esg_scores
            db_esg = RatingESGScoresModel(
                rating_report_id=rating_report.id,
                cis_score=esg.cis_score,
                cis_description=esg.cis_description,
                environmental_score=esg.environmental_score,
                social_score=esg.social_score,
                governance_score=esg.governance_score,
                environmental_risks=esg.environmental_risks,
                social_risks=esg.social_risks,
                governance_risks=esg.governance_risks,
                carbon_transition_risk=esg.carbon_transition_risk,
                physical_climate_risk=esg.physical_climate_risk,
                page_number=esg.page_number,
            )
            self.session.add(db_esg)
            logger.info("Saved ESG scores")

        # Save rating history
        for history_item in report_data.rating_history:
            db_history = RatingHistoryModel(
                rating_report_id=rating_report.id,
                rating_date=history_item.rating_date,
                rating=history_item.rating,
                outlook=history_item.outlook,
                action_type=history_item.action_type,
            )
            self.session.add(db_history)

        logger.info(f"Saved {len(report_data.rating_history)} rating history items")

        return rating_report
