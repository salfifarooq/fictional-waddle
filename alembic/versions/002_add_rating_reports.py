"""Add rating agency report support

Revision ID: 002
Revises: 001
Create Date: 2025-12-09 18:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add document_type to reports table
    op.add_column('reports',
        sa.Column('document_type', sa.String(50), server_default='annual_report', nullable=False)
    )
    op.create_check_constraint(
        'valid_document_type',
        'reports',
        "document_type IN ('annual_report', 'rating_report', 'financial_statement', 'investor_presentation')"
    )
    op.create_index('idx_reports_document_type', 'reports', ['document_type'])

    # Create rating_reports table
    op.create_table(
        'rating_reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('agency', sa.String(50), nullable=True),
        sa.Column('report_type', sa.String(100), nullable=True),
        sa.Column('publication_date', sa.Date(), nullable=True),
        sa.Column('rated_entity_name', sa.Text(), nullable=True),
        sa.Column('rated_entity_type', sa.String(50), nullable=True),
        sa.Column('domicile', sa.Text(), nullable=True),
        sa.Column('sector', sa.Text(), nullable=True),
        sa.Column('primary_rating', sa.String(20), nullable=True),
        sa.Column('primary_rating_type', sa.String(100), nullable=True),
        sa.Column('outlook', sa.String(20), nullable=True),
        sa.Column('watchlist_status', sa.String(50), nullable=True),
        sa.Column('rating_date', sa.Date(), nullable=True),
        sa.Column('previous_rating', sa.String(20), nullable=True),
        sa.Column('previous_outlook', sa.String(20), nullable=True),
        sa.Column('summary_text', sa.Text(), nullable=True),
        sa.Column('analyst_name', sa.Text(), nullable=True),
        sa.Column('analyst_phone', sa.Text(), nullable=True),
        sa.Column('analyst_location', sa.Text(), nullable=True),
        sa.Column('esg_cis_score', sa.String(10), nullable=True),
        sa.Column('methodology_name', sa.Text(), nullable=True),
        sa.Column('methodology_link', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('report_id')
    )
    op.create_index('idx_rating_reports_report', 'rating_reports', ['report_id'])
    op.create_index('idx_rating_reports_agency', 'rating_reports', ['agency'])
    op.create_index('idx_rating_reports_entity', 'rating_reports', ['rated_entity_name'])
    op.create_index('idx_rating_reports_rating', 'rating_reports', ['primary_rating'])

    # Create rating_drivers table
    op.create_table(
        'rating_drivers',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('driver_type', sa.String(50), nullable=False),
        sa.Column('ordinal', sa.Integer(), nullable=True),
        sa.Column('title', sa.Text(), nullable=True),
        sa.Column('text_content', sa.Text(), nullable=False),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.String(100), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_check_constraint(
        'valid_driver_type',
        'rating_drivers',
        "driver_type IN ('strength', 'challenge', 'outlook', 'upgrade_trigger', 'downgrade_trigger', 'key_consideration')"
    )
    op.create_index('idx_rating_drivers_report', 'rating_drivers', ['rating_report_id'])
    op.create_index('idx_rating_drivers_type', 'rating_drivers', ['driver_type'])

    # Create rating_metrics table
    op.create_table(
        'rating_metrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('metric_name', sa.Text(), nullable=False),
        sa.Column('display_name', sa.Text(), nullable=True),
        sa.Column('category', sa.String(50), nullable=True),
        sa.Column('unit', sa.String(20), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_rating_metrics_report', 'rating_metrics', ['rating_report_id'])
    op.create_index('idx_rating_metrics_name', 'rating_metrics', ['metric_name'])

    # Create rating_metric_values table
    op.create_table(
        'rating_metric_values',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_metric_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('period_label', sa.Text(), nullable=False),
        sa.Column('period_type', sa.String(20), nullable=True),
        sa.Column('fiscal_year', sa.Integer(), nullable=True),
        sa.Column('value', sa.Numeric(), nullable=True),
        sa.Column('raw_text', sa.Text(), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.String(100), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_metric_id'], ['rating_metrics.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_rating_metric_values_metric', 'rating_metric_values', ['rating_metric_id'])
    op.create_index('idx_rating_metric_values_period', 'rating_metric_values', ['period_label'])

    # Create rating_scorecard_factors table
    op.create_table(
        'rating_scorecard_factors',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('factor_group', sa.Text(), nullable=True),
        sa.Column('factor_name', sa.Text(), nullable=True),
        sa.Column('subfactor_name', sa.Text(), nullable=True),
        sa.Column('weight', sa.Numeric(), nullable=True),
        sa.Column('current_measure', sa.Text(), nullable=True),
        sa.Column('current_score', sa.String(20), nullable=True),
        sa.Column('forward_measure', sa.Text(), nullable=True),
        sa.Column('forward_score', sa.String(20), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.String(100), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_scorecard_report', 'rating_scorecard_factors', ['rating_report_id'])
    op.create_index('idx_scorecard_group', 'rating_scorecard_factors', ['factor_group'])

    # Create rating_peers table
    op.create_table(
        'rating_peers',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('peer_name', sa.Text(), nullable=False),
        sa.Column('peer_rating', sa.String(20), nullable=True),
        sa.Column('peer_outlook', sa.String(20), nullable=True),
        sa.Column('is_subject_company', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_rating_peers_report', 'rating_peers', ['rating_report_id'])

    # Create rating_peer_metrics table
    op.create_table(
        'rating_peer_metrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_peer_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('metric_name', sa.Text(), nullable=False),
        sa.Column('period_label', sa.Text(), nullable=True),
        sa.Column('value', sa.Numeric(), nullable=True),
        sa.Column('raw_text', sa.Text(), nullable=True),
        sa.Column('unit', sa.String(20), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_peer_id'], ['rating_peers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_peer_metrics_peer', 'rating_peer_metrics', ['rating_peer_id'])

    # Create rating_liquidity table
    op.create_table(
        'rating_liquidity',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('assessment', sa.String(50), nullable=True),
        sa.Column('qualitative_summary', sa.Text(), nullable=True),
        sa.Column('cash_and_equivalents', sa.Numeric(), nullable=True),
        sa.Column('undrawn_facilities', sa.Numeric(), nullable=True),
        sa.Column('expected_cfo', sa.Numeric(), nullable=True),
        sa.Column('other_sources', sa.Text(), nullable=True),
        sa.Column('total_sources', sa.Numeric(), nullable=True),
        sa.Column('debt_maturities_1y', sa.Numeric(), nullable=True),
        sa.Column('capex_requirements', sa.Numeric(), nullable=True),
        sa.Column('dividend_requirements', sa.Numeric(), nullable=True),
        sa.Column('other_uses', sa.Text(), nullable=True),
        sa.Column('total_uses', sa.Numeric(), nullable=True),
        sa.Column('sources_to_uses_ratio', sa.Numeric(), nullable=True),
        sa.Column('horizon_months', sa.Integer(), nullable=True),
        sa.Column('page_start', sa.Integer(), nullable=True),
        sa.Column('page_end', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('rating_report_id')
    )

    # Create rating_esg_scores table
    op.create_table(
        'rating_esg_scores',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('cis_score', sa.String(10), nullable=True),
        sa.Column('cis_description', sa.Text(), nullable=True),
        sa.Column('environmental_score', sa.String(10), nullable=True),
        sa.Column('social_score', sa.String(10), nullable=True),
        sa.Column('governance_score', sa.String(10), nullable=True),
        sa.Column('environmental_risks', sa.Text(), nullable=True),
        sa.Column('social_risks', sa.Text(), nullable=True),
        sa.Column('governance_risks', sa.Text(), nullable=True),
        sa.Column('carbon_transition_risk', sa.String(50), nullable=True),
        sa.Column('physical_climate_risk', sa.String(50), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('rating_report_id')
    )

    # Create rating_history table
    op.create_table(
        'rating_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('rating_report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('rating_date', sa.Date(), nullable=False),
        sa.Column('rating', sa.String(20), nullable=False),
        sa.Column('outlook', sa.String(20), nullable=True),
        sa.Column('action_type', sa.String(50), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['rating_report_id'], ['rating_reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_rating_history_report', 'rating_history', ['rating_report_id'])
    op.create_index('idx_rating_history_date', 'rating_history', ['rating_date'])


def downgrade() -> None:
    op.drop_index('idx_rating_history_date', 'rating_history')
    op.drop_index('idx_rating_history_report', 'rating_history')
    op.drop_table('rating_history')
    op.drop_table('rating_esg_scores')
    op.drop_table('rating_liquidity')
    op.drop_index('idx_peer_metrics_peer', 'rating_peer_metrics')
    op.drop_table('rating_peer_metrics')
    op.drop_index('idx_rating_peers_report', 'rating_peers')
    op.drop_table('rating_peers')
    op.drop_index('idx_scorecard_group', 'rating_scorecard_factors')
    op.drop_index('idx_scorecard_report', 'rating_scorecard_factors')
    op.drop_table('rating_scorecard_factors')
    op.drop_index('idx_rating_metric_values_period', 'rating_metric_values')
    op.drop_index('idx_rating_metric_values_metric', 'rating_metric_values')
    op.drop_table('rating_metric_values')
    op.drop_index('idx_rating_metrics_name', 'rating_metrics')
    op.drop_index('idx_rating_metrics_report', 'rating_metrics')
    op.drop_table('rating_metrics')
    op.drop_index('idx_rating_drivers_type', 'rating_drivers')
    op.drop_index('idx_rating_drivers_report', 'rating_drivers')
    op.drop_table('rating_drivers')
    op.drop_index('idx_rating_reports_rating', 'rating_reports')
    op.drop_index('idx_rating_reports_entity', 'rating_reports')
    op.drop_index('idx_rating_reports_agency', 'rating_reports')
    op.drop_index('idx_rating_reports_report', 'rating_reports')
    op.drop_table('rating_reports')
    op.drop_index('idx_reports_document_type', 'reports')
    op.drop_constraint('valid_document_type', 'reports')
    op.drop_column('reports', 'document_type')
