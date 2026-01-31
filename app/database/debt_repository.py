"""Repository for debt presentation data."""

import logging
from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import debt_models as DebtModels
from app.debt_models import DebtPresentationExtended

logger = logging.getLogger(__name__)


class DebtPresentationRepository:
    """Repository for saving debt presentation data."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_debt_presentation_data(
        self,
        report_id: UUID,
        report_data: DebtPresentationExtended,
    ) -> None:
        """
        Save debt presentation specific data to the database.

        Args:
            report_id: The report ID from the reports table
            report_data: Validated DebtPresentationExtended Pydantic model
        """
        if not report_data.debt_presentation:
            logger.warning(f"No debt_presentation data found for report {report_id}")
            return

        # 1. Save main debt presentation record
        debt_pres = DebtModels.DebtPresentation(
            report_id=report_id,
            issuer_name=report_data.debt_presentation.issuer_name,
            group_name=report_data.debt_presentation.group_name,
            presentation_title=report_data.debt_presentation.presentation_title,
            presentation_date=report_data.debt_presentation.presentation_date,
            currency_primary=report_data.debt_presentation.currency_primary,
            jurisdiction=report_data.debt_presentation.jurisdiction,
            format=report_data.debt_presentation.format,
            rating_agencies=report_data.debt_presentation.rating_agencies,
            issuer_ratings=report_data.debt_presentation.issuer_ratings,
            instrument_ratings=report_data.debt_presentation.instrument_ratings,
            outlook_summary=report_data.debt_presentation.outlook_summary,
            key_credit_highlights=report_data.debt_presentation.key_credit_highlights,
            funding_strategy_summary=report_data.debt_presentation.funding_strategy_summary,
        )
        self.session.add(debt_pres)
        await self.session.flush()  # Get the ID

        logger.info(f"Saved debt presentation header for report {report_id}")

        # 2. Save debt instruments
        for instrument in report_data.debt_instruments:
            db_instrument = DebtModels.DebtInstrument(
                debt_presentation_id=debt_pres.id,
                name=instrument.name,
                instrument_type=instrument.instrument_type,
                sub_type=instrument.sub_type,
                isin=instrument.isin,
                issue_date=instrument.issue_date,
                maturity_date=instrument.maturity_date,
                currency=instrument.currency,
                issue_size=Decimal(str(instrument.issue_size)) if instrument.issue_size is not None else None,
                issue_size_text=instrument.issue_size_text,
                coupon_type=instrument.coupon_type,
                coupon_rate=Decimal(str(instrument.coupon_rate)) if instrument.coupon_rate is not None else None,
                benchmark=instrument.benchmark,
                spread_bps=Decimal(str(instrument.spread_bps)) if instrument.spread_bps is not None else None,
                day_count=instrument.day_count,
                ranking=instrument.ranking,
                guarantee_type=instrument.guarantee_type,
                governing_law=instrument.governing_law,
                listing=instrument.listing,
                green_or_sustainable=instrument.green_or_sustainable,
                framework_name=instrument.framework_name,
                use_of_proceeds_summary=instrument.use_of_proceeds_summary,
                covenants_summary=instrument.covenants_summary,
                call_structure_text=instrument.call_structure_text,
                page_start=instrument.page_start,
                page_end=instrument.page_end,
            )
            self.session.add(db_instrument)
            await self.session.flush()  # Get the instrument ID

            # Save use of proceeds for this instrument
            for uop in instrument.use_of_proceeds:
                db_uop = DebtModels.DebtUseOfProceeds(
                    debt_instrument_id=db_instrument.id,
                    category=uop.category,
                    description=uop.description,
                    allocation_pct=Decimal(str(uop.allocation_pct)) if uop.allocation_pct is not None else None,
                )
                self.session.add(db_uop)

        logger.info(f"Saved {len(report_data.debt_instruments)} debt instruments for report {report_id}")

        # 3. Save capital structure snapshots
        for cap_struct in report_data.debt_capital_structure:
            db_cap_struct = DebtModels.DebtCapitalStructure(
                debt_presentation_id=debt_pres.id,
                snapshot_date=cap_struct.snapshot_date,
                total_debt=Decimal(str(cap_struct.total_debt)) if cap_struct.total_debt is not None else None,
                cash_and_equivalents=Decimal(str(cap_struct.cash_and_equivalents)) if cap_struct.cash_and_equivalents is not None else None,
                net_debt=Decimal(str(cap_struct.net_debt)) if cap_struct.net_debt is not None else None,
                total_assets=Decimal(str(cap_struct.total_assets)) if cap_struct.total_assets is not None else None,
                total_equity=Decimal(str(cap_struct.total_equity)) if cap_struct.total_equity is not None else None,
                gross_debt_to_assets=Decimal(str(cap_struct.gross_debt_to_assets)) if cap_struct.gross_debt_to_assets is not None else None,
                net_debt_to_ebitda=Decimal(str(cap_struct.net_debt_to_ebitda)) if cap_struct.net_debt_to_ebitda is not None else None,
                ebitda_to_interest=Decimal(str(cap_struct.ebitda_to_interest)) if cap_struct.ebitda_to_interest is not None else None,
                secured_debt_to_assets=Decimal(str(cap_struct.secured_debt_to_assets)) if cap_struct.secured_debt_to_assets is not None else None,
                ltv_pct=Decimal(str(cap_struct.ltv_pct)) if cap_struct.ltv_pct is not None else None,
                fixed_pct=Decimal(str(cap_struct.fixed_pct)) if cap_struct.fixed_pct is not None else None,
                floating_pct=Decimal(str(cap_struct.floating_pct)) if cap_struct.floating_pct is not None else None,
                avg_maturity_years=Decimal(str(cap_struct.avg_maturity_years)) if cap_struct.avg_maturity_years is not None else None,
                cost_of_debt_pct=Decimal(str(cap_struct.cost_of_debt_pct)) if cap_struct.cost_of_debt_pct is not None else None,
            )
            self.session.add(db_cap_struct)

        logger.info(f"Saved {len(report_data.debt_capital_structure)} capital structure snapshots for report {report_id}")

        # 4. Save maturity buckets
        for bucket in report_data.debt_maturity_buckets:
            db_bucket = DebtModels.DebtMaturityBucket(
                debt_presentation_id=debt_pres.id,
                year_label=bucket.year_label,
                amount=Decimal(str(bucket.amount)) if bucket.amount is not None else None,
                amount_unit=bucket.amount_unit,
                instrument_group=bucket.instrument_group,
                source_block_id=bucket.source_block_id,
                page_number=bucket.page_number,
            )
            self.session.add(db_bucket)

        logger.info(f"Saved {len(report_data.debt_maturity_buckets)} maturity buckets for report {report_id}")

        # 5. Save liquidity positions
        for liq in report_data.debt_liquidity_positions:
            db_liq = DebtModels.DebtLiquidityPosition(
                debt_presentation_id=debt_pres.id,
                snapshot_date=liq.snapshot_date,
                total_liquidity=Decimal(str(liq.total_liquidity)) if liq.total_liquidity is not None else None,
                cash_unrestricted=Decimal(str(liq.cash_unrestricted)) if liq.cash_unrestricted is not None else None,
                undrawn_facilities=Decimal(str(liq.undrawn_facilities)) if liq.undrawn_facilities is not None else None,
                rcf_available=Decimal(str(liq.rcf_available)) if liq.rcf_available is not None else None,
                notes=liq.notes,
            )
            self.session.add(db_liq)

        logger.info(f"Saved {len(report_data.debt_liquidity_positions)} liquidity positions for report {report_id}")

        # 6. Save investor highlights
        for highlight in report_data.debt_investor_highlights:
            db_highlight = DebtModels.DebtInvestorHighlight(
                debt_presentation_id=debt_pres.id,
                category=highlight.category,
                ordinal=highlight.ordinal,
                text_body=highlight.text_body,
                source_block_id=highlight.source_block_id,
                page_number=highlight.page_number,
            )
            self.session.add(db_highlight)

        logger.info(f"Saved {len(report_data.debt_investor_highlights)} investor highlights for report {report_id}")

        logger.info(f"Successfully saved all debt presentation data for report {report_id}")
