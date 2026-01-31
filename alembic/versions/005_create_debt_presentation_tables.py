"""Create debt presentation tables

Revision ID: 005
Revises: 004
Create Date: 2025-12-21 09:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '005'
down_revision: Union[str, None] = '004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create debt_presentations table
    op.create_table(
        'debt_presentations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('issuer_name', sa.Text(), nullable=True),
        sa.Column('group_name', sa.Text(), nullable=True),
        sa.Column('presentation_title', sa.Text(), nullable=True),
        sa.Column('presentation_date', sa.Date(), nullable=True),
        sa.Column('currency_primary', sa.Text(), nullable=True),
        sa.Column('jurisdiction', sa.Text(), nullable=True),
        sa.Column('format', sa.Text(), nullable=True),
        sa.Column('rating_agencies', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('issuer_ratings', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('instrument_ratings', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('outlook_summary', sa.Text(), nullable=True),
        sa.Column('key_credit_highlights', sa.Text(), nullable=True),
        sa.Column('funding_strategy_summary', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_presentations_report_id', 'debt_presentations', ['report_id'])

    # Create debt_instruments table
    op.create_table(
        'debt_instruments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('debt_presentation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.Text(), nullable=True),
        sa.Column('instrument_type', sa.Text(), nullable=True),
        sa.Column('sub_type', sa.Text(), nullable=True),
        sa.Column('isin', sa.Text(), nullable=True),
        sa.Column('issue_date', sa.Date(), nullable=True),
        sa.Column('maturity_date', sa.Date(), nullable=True),
        sa.Column('currency', sa.Text(), nullable=True),
        sa.Column('issue_size', sa.Numeric(), nullable=True),
        sa.Column('issue_size_text', sa.Text(), nullable=True),
        sa.Column('coupon_type', sa.Text(), nullable=True),
        sa.Column('coupon_rate', sa.Numeric(), nullable=True),
        sa.Column('benchmark', sa.Text(), nullable=True),
        sa.Column('spread_bps', sa.Numeric(), nullable=True),
        sa.Column('day_count', sa.Text(), nullable=True),
        sa.Column('ranking', sa.Text(), nullable=True),
        sa.Column('guarantee_type', sa.Text(), nullable=True),
        sa.Column('governing_law', sa.Text(), nullable=True),
        sa.Column('listing', sa.Text(), nullable=True),
        sa.Column('green_or_sustainable', sa.Boolean(), server_default='false'),
        sa.Column('framework_name', sa.Text(), nullable=True),
        sa.Column('use_of_proceeds_summary', sa.Text(), nullable=True),
        sa.Column('covenants_summary', sa.Text(), nullable=True),
        sa.Column('call_structure_text', sa.Text(), nullable=True),
        sa.Column('page_start', sa.Integer(), nullable=True),
        sa.Column('page_end', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['debt_presentation_id'], ['debt_presentations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_instruments_presentation_id', 'debt_instruments', ['debt_presentation_id'])
    op.create_index('idx_debt_instruments_maturity_date', 'debt_instruments', ['maturity_date'])
    op.create_index('idx_debt_instruments_instrument_type', 'debt_instruments', ['instrument_type'])
    # Partial index for green instruments
    op.execute('CREATE INDEX idx_debt_instruments_green ON debt_instruments(green_or_sustainable) WHERE green_or_sustainable = TRUE')

    # Create debt_use_of_proceeds table
    op.create_table(
        'debt_use_of_proceeds',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('debt_instrument_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('category', sa.Text(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('allocation_pct', sa.Numeric(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['debt_instrument_id'], ['debt_instruments.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_use_of_proceeds_instrument_id', 'debt_use_of_proceeds', ['debt_instrument_id'])

    # Create debt_capital_structure table
    op.create_table(
        'debt_capital_structure',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('debt_presentation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('snapshot_date', sa.Date(), nullable=True),
        sa.Column('total_debt', sa.Numeric(), nullable=True),
        sa.Column('cash_and_equivalents', sa.Numeric(), nullable=True),
        sa.Column('net_debt', sa.Numeric(), nullable=True),
        sa.Column('total_assets', sa.Numeric(), nullable=True),
        sa.Column('total_equity', sa.Numeric(), nullable=True),
        sa.Column('gross_debt_to_assets', sa.Numeric(), nullable=True),
        sa.Column('net_debt_to_ebitda', sa.Numeric(), nullable=True),
        sa.Column('ebitda_to_interest', sa.Numeric(), nullable=True),
        sa.Column('secured_debt_to_assets', sa.Numeric(), nullable=True),
        sa.Column('ltv_pct', sa.Numeric(), nullable=True),
        sa.Column('fixed_pct', sa.Numeric(), nullable=True),
        sa.Column('floating_pct', sa.Numeric(), nullable=True),
        sa.Column('avg_maturity_years', sa.Numeric(), nullable=True),
        sa.Column('cost_of_debt_pct', sa.Numeric(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['debt_presentation_id'], ['debt_presentations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_capital_structure_presentation_id', 'debt_capital_structure', ['debt_presentation_id'])
    op.create_index('idx_debt_capital_structure_snapshot_date', 'debt_capital_structure', ['snapshot_date'])

    # Create debt_maturity_buckets table
    op.create_table(
        'debt_maturity_buckets',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('debt_presentation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('year_label', sa.Text(), nullable=True),
        sa.Column('amount', sa.Numeric(), nullable=True),
        sa.Column('amount_unit', sa.Text(), nullable=True),
        sa.Column('instrument_group', sa.Text(), nullable=True),
        sa.Column('source_block_id', sa.String(100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['debt_presentation_id'], ['debt_presentations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_maturity_buckets_presentation_id', 'debt_maturity_buckets', ['debt_presentation_id'])
    op.create_index('idx_debt_maturity_buckets_year', 'debt_maturity_buckets', ['year_label'])

    # Create debt_liquidity_positions table
    op.create_table(
        'debt_liquidity_positions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('debt_presentation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('snapshot_date', sa.Date(), nullable=True),
        sa.Column('total_liquidity', sa.Numeric(), nullable=True),
        sa.Column('cash_unrestricted', sa.Numeric(), nullable=True),
        sa.Column('undrawn_facilities', sa.Numeric(), nullable=True),
        sa.Column('rcf_available', sa.Numeric(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['debt_presentation_id'], ['debt_presentations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_liquidity_positions_presentation_id', 'debt_liquidity_positions', ['debt_presentation_id'])
    op.create_index('idx_debt_liquidity_positions_snapshot_date', 'debt_liquidity_positions', ['snapshot_date'])

    # Create debt_investor_highlights table
    op.create_table(
        'debt_investor_highlights',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('debt_presentation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('category', sa.Text(), nullable=True),
        sa.Column('ordinal', sa.Integer(), nullable=True),
        sa.Column('text_body', sa.Text(), nullable=True),
        sa.Column('source_block_id', sa.String(100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()')),
        sa.ForeignKeyConstraint(['debt_presentation_id'], ['debt_presentations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_debt_investor_highlights_presentation_id', 'debt_investor_highlights', ['debt_presentation_id'])
    op.create_index('idx_debt_investor_highlights_category', 'debt_investor_highlights', ['category'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('idx_debt_investor_highlights_category', 'debt_investor_highlights')
    op.drop_index('idx_debt_investor_highlights_presentation_id', 'debt_investor_highlights')
    op.drop_table('debt_investor_highlights')

    op.drop_index('idx_debt_liquidity_positions_snapshot_date', 'debt_liquidity_positions')
    op.drop_index('idx_debt_liquidity_positions_presentation_id', 'debt_liquidity_positions')
    op.drop_table('debt_liquidity_positions')

    op.drop_index('idx_debt_maturity_buckets_year', 'debt_maturity_buckets')
    op.drop_index('idx_debt_maturity_buckets_presentation_id', 'debt_maturity_buckets')
    op.drop_table('debt_maturity_buckets')

    op.drop_index('idx_debt_capital_structure_snapshot_date', 'debt_capital_structure')
    op.drop_index('idx_debt_capital_structure_presentation_id', 'debt_capital_structure')
    op.drop_table('debt_capital_structure')

    op.drop_index('idx_debt_use_of_proceeds_instrument_id', 'debt_use_of_proceeds')
    op.drop_table('debt_use_of_proceeds')

    op.execute('DROP INDEX IF EXISTS idx_debt_instruments_green')
    op.drop_index('idx_debt_instruments_instrument_type', 'debt_instruments')
    op.drop_index('idx_debt_instruments_maturity_date', 'debt_instruments')
    op.drop_index('idx_debt_instruments_presentation_id', 'debt_instruments')
    op.drop_table('debt_instruments')

    op.drop_index('idx_debt_presentations_report_id', 'debt_presentations')
    op.drop_table('debt_presentations')
