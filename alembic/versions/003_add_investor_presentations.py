"""Add investor presentation tables

Revision ID: 003
Revises: 002
Create Date: 2025-12-16 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # A) Core investor presentation metadata
    op.create_table(
        'investor_presentations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('presentation_title', sa.String(length=500), nullable=True),
        sa.Column('presentation_date', sa.Date(), nullable=True),
        sa.Column('fiscal_period', sa.String(length=100), nullable=True),
        sa.Column('company_overview', sa.Text(), nullable=True),
        sa.Column('investment_highlights', sa.Text(), nullable=True),
        sa.Column('currency_primary', sa.String(length=10), nullable=True),
        sa.Column('revenue_current', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('revenue_unit', sa.String(length=20), nullable=True),
        sa.Column('net_income_current', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('net_income_unit', sa.String(length=20), nullable=True),
        sa.Column('total_assets', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('total_assets_unit', sa.String(length=20), nullable=True),
        sa.Column('market_cap', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('market_cap_unit', sa.String(length=20), nullable=True),
        sa.Column('strategic_priorities', sa.Text(), nullable=True),
        sa.Column('growth_drivers', sa.Text(), nullable=True),
        sa.Column('competitive_advantages', sa.Text(), nullable=True),
        sa.Column('esg_highlights', sa.Text(), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('report_id')
    )
    op.create_index('idx_investor_presentations_report_id', 'investor_presentations', ['report_id'])

    # B) KPIs and metrics
    op.create_table(
        'investor_kpis',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('kpi_name', sa.String(length=255), nullable=False),
        sa.Column('kpi_category', sa.String(length=100), nullable=True),
        sa.Column('kpi_value', sa.String(length=255), nullable=True),
        sa.Column('kpi_unit', sa.String(length=50), nullable=True),
        sa.Column('previous_value', sa.String(length=255), nullable=True),
        sa.Column('change_percent', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('trend', sa.String(length=50), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('time_period', sa.String(length=100), nullable=True),
        sa.Column('comparison_period', sa.String(length=100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_investor_kpis_report_id', 'investor_kpis', ['report_id'])
    op.create_index('idx_investor_kpis_category', 'investor_kpis', ['kpi_category'])

    # C) Structured tables from presentation
    op.create_table(
        'investor_tables',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('table_title', sa.String(length=500), nullable=True),
        sa.Column('table_category', sa.String(length=100), nullable=True),
        sa.Column('table_type', sa.String(length=100), nullable=True),
        sa.Column('headers', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('rows', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('units', sa.String(length=100), nullable=True),
        sa.Column('time_period', sa.String(length=100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_investor_tables_report_id', 'investor_tables', ['report_id'])
    op.create_index('idx_investor_tables_category', 'investor_tables', ['table_category'])

    # D) Business segments
    op.create_table(
        'investor_segments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('segment_name', sa.String(length=255), nullable=False),
        sa.Column('segment_description', sa.Text(), nullable=True),
        sa.Column('revenue', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('revenue_unit', sa.String(length=20), nullable=True),
        sa.Column('revenue_growth_percent', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('operating_profit', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('operating_profit_unit', sa.String(length=20), nullable=True),
        sa.Column('operating_margin_percent', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('assets', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('assets_unit', sa.String(length=20), nullable=True),
        sa.Column('employees', sa.Integer(), nullable=True),
        sa.Column('key_projects', sa.Text(), nullable=True),
        sa.Column('strategic_focus', sa.Text(), nullable=True),
        sa.Column('time_period', sa.String(length=100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_investor_segments_report_id', 'investor_segments', ['report_id'])
    op.create_index('idx_investor_segments_name', 'investor_segments', ['segment_name'])

    # E) Forward-looking guidance
    op.create_table(
        'investor_guidance',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('guidance_type', sa.String(length=100), nullable=True),
        sa.Column('metric_name', sa.String(length=255), nullable=False),
        sa.Column('guidance_value', sa.String(length=255), nullable=True),
        sa.Column('guidance_range_low', sa.String(length=255), nullable=True),
        sa.Column('guidance_range_high', sa.String(length=255), nullable=True),
        sa.Column('unit', sa.String(length=50), nullable=True),
        sa.Column('time_period', sa.String(length=100), nullable=True),
        sa.Column('assumptions', sa.Text(), nullable=True),
        sa.Column('confidence_level', sa.String(length=50), nullable=True),
        sa.Column('is_new', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('is_reaffirmed', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('is_revised', sa.Boolean(), server_default='false', nullable=True),
        sa.Column('previous_guidance', sa.String(length=255), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_investor_guidance_report_id', 'investor_guidance', ['report_id'])
    op.create_index('idx_investor_guidance_type', 'investor_guidance', ['guidance_type'])

    # F) Pipeline projects
    op.create_table(
        'investor_pipeline_projects',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('project_name', sa.String(length=500), nullable=False),
        sa.Column('project_type', sa.String(length=100), nullable=True),
        sa.Column('segment', sa.String(length=100), nullable=True),
        sa.Column('location', sa.String(length=255), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('total_investment', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('investment_unit', sa.String(length=20), nullable=True),
        sa.Column('investment_to_date', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('expected_revenue', sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column('expected_revenue_unit', sa.String(length=20), nullable=True),
        sa.Column('expected_return_percent', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('status', sa.String(length=100), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('expected_completion', sa.Date(), nullable=True),
        sa.Column('completion_percent', sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column('strategic_importance', sa.Text(), nullable=True),
        sa.Column('key_milestones', sa.Text(), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_investor_pipeline_projects_report_id', 'investor_pipeline_projects', ['report_id'])
    op.create_index('idx_investor_pipeline_projects_status', 'investor_pipeline_projects', ['status'])
    op.create_index('idx_investor_pipeline_projects_segment', 'investor_pipeline_projects', ['segment'])

    # G) Key highlights
    op.create_table(
        'investor_highlights',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('highlight_type', sa.String(length=100), nullable=True),
        sa.Column('title', sa.String(length=500), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('metric_value', sa.String(length=255), nullable=True),
        sa.Column('metric_unit', sa.String(length=50), nullable=True),
        sa.Column('time_period', sa.String(length=100), nullable=True),
        sa.Column('significance', sa.Text(), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_investor_highlights_report_id', 'investor_highlights', ['report_id'])
    op.create_index('idx_investor_highlights_category', 'investor_highlights', ['category'])


def downgrade() -> None:
    op.drop_index('idx_investor_highlights_category', 'investor_highlights')
    op.drop_index('idx_investor_highlights_report_id', 'investor_highlights')
    op.drop_table('investor_highlights')

    op.drop_index('idx_investor_pipeline_projects_segment', 'investor_pipeline_projects')
    op.drop_index('idx_investor_pipeline_projects_status', 'investor_pipeline_projects')
    op.drop_index('idx_investor_pipeline_projects_report_id', 'investor_pipeline_projects')
    op.drop_table('investor_pipeline_projects')

    op.drop_index('idx_investor_guidance_type', 'investor_guidance')
    op.drop_index('idx_investor_guidance_report_id', 'investor_guidance')
    op.drop_table('investor_guidance')

    op.drop_index('idx_investor_segments_name', 'investor_segments')
    op.drop_index('idx_investor_segments_report_id', 'investor_segments')
    op.drop_table('investor_segments')

    op.drop_index('idx_investor_tables_category', 'investor_tables')
    op.drop_index('idx_investor_tables_report_id', 'investor_tables')
    op.drop_table('investor_tables')

    op.drop_index('idx_investor_kpis_category', 'investor_kpis')
    op.drop_index('idx_investor_kpis_report_id', 'investor_kpis')
    op.drop_table('investor_kpis')

    op.drop_index('idx_investor_presentations_report_id', 'investor_presentations')
    op.drop_table('investor_presentations')
