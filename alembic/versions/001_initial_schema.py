"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-15 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create companies table
    op.create_table(
        'companies',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('name', sa.String(length=500), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    # Create reports table
    op.create_table(
        'reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('company_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('title', sa.String(length=1000), nullable=True),
        sa.Column('report_type', sa.String(length=50), nullable=False, server_default='annual_report'),
        sa.Column('fiscal_year', sa.Integer(), nullable=True),
        sa.Column('currency_primary', sa.String(length=10), nullable=True),
        sa.Column('total_pages', sa.Integer(), nullable=True),
        sa.Column('source_file_path', sa.String(length=1000), nullable=False),
        sa.Column('processing_status', sa.String(length=50), nullable=False, server_default='pending'),
        sa.Column('processing_error', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('processed_at', postgresql.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('raw_extraction', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.CheckConstraint("processing_status IN ('pending', 'processing', 'completed', 'failed')", name='valid_status'),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_reports_company', 'reports', ['company_id'])
    op.create_index('idx_reports_fiscal_year', 'reports', ['fiscal_year'])
    op.create_index('idx_reports_status', 'reports', ['processing_status'])

    # Create sections table
    op.create_table(
        'sections',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=1000), nullable=True),
        sa.Column('level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('section_type', sa.String(length=100), nullable=True),
        sa.Column('page_start', sa.Integer(), nullable=True),
        sa.Column('page_end', sa.Integer(), nullable=True),
        sa.Column('parent_section_id', sa.String(length=100), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['parent_section_id'], ['sections.id'], ),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_sections_report', 'sections', ['report_id'])
    op.create_index('idx_sections_type', 'sections', ['section_type'])

    # Create kpis table
    op.create_table(
        'kpis',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=500), nullable=False),
        sa.Column('original_label', sa.String(length=500), nullable=True),
        sa.Column('value_numeric', sa.Float(), nullable=True),
        sa.Column('value_text', sa.String(length=500), nullable=True),
        sa.Column('unit', sa.String(length=50), nullable=True),
        sa.Column('currency', sa.String(length=10), nullable=True),
        sa.Column('fiscal_year', sa.Integer(), nullable=True),
        sa.Column('period', sa.String(length=50), nullable=False, server_default='full_year'),
        sa.Column('section_id', sa.String(length=100), nullable=True),
        sa.Column('source_block_id', sa.String(length=100), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['section_id'], ['sections.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_kpis_fiscal_year', 'kpis', ['fiscal_year'])
    op.create_index('idx_kpis_name', 'kpis', ['name'])
    op.create_index('idx_kpis_report', 'kpis', ['report_id'])

    # Create report_tables table
    op.create_table(
        'report_tables',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=1000), nullable=True),
        sa.Column('section_id', sa.String(length=100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('table_data', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['section_id'], ['sections.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_report_tables_report', 'report_tables', ['report_id'])

    # Create charts table
    op.create_table(
        'charts',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=1000), nullable=True),
        sa.Column('chart_type', sa.String(length=100), nullable=True),
        sa.Column('section_id', sa.String(length=100), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('chart_data', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['section_id'], ['sections.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_charts_report', 'charts', ['report_id'])

    # Create narratives table
    op.create_table(
        'narratives',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=1000), nullable=True),
        sa.Column('section_id', sa.String(length=100), nullable=True),
        sa.Column('page_start', sa.Integer(), nullable=True),
        sa.Column('page_end', sa.Integer(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('themes', postgresql.ARRAY(sa.String(length=100)), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['section_id'], ['sections.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_narratives_report', 'narratives', ['report_id'])

    # Create risks table
    op.create_table(
        'risks',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=500), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('mitigation', sa.Text(), nullable=True),
        sa.Column('risk_category', sa.String(length=100), nullable=True),
        sa.Column('likelihood', sa.String(length=100), nullable=True),
        sa.Column('impact', sa.String(length=100), nullable=True),
        sa.Column('section_id', sa.String(length=100), nullable=True),
        sa.Column('page_numbers', postgresql.ARRAY(sa.Integer()), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['section_id'], ['sections.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_risks_category', 'risks', ['risk_category'])
    op.create_index('idx_risks_report', 'risks', ['report_id'])

    # Create strategies table
    op.create_table(
        'strategies',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(length=500), nullable=False),
        sa.Column('pillars', postgresql.ARRAY(sa.String(length=500)), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('time_horizon', sa.String(length=100), nullable=True),
        sa.Column('section_id', sa.String(length=100), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['section_id'], ['sections.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_strategies_report', 'strategies', ['report_id'])

    # Create entities table
    op.create_table(
        'entities',
        sa.Column('id', sa.String(length=100), nullable=False),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('entity_type', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=500), nullable=False),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.CheckConstraint("entity_type IN ('segment', 'geography', 'partner')", name='valid_entity_type'),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_entities_report', 'entities', ['report_id'])
    op.create_index('idx_entities_type', 'entities', ['entity_type'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('idx_entities_type', table_name='entities')
    op.drop_index('idx_entities_report', table_name='entities')
    op.drop_table('entities')

    op.drop_index('idx_strategies_report', table_name='strategies')
    op.drop_table('strategies')

    op.drop_index('idx_risks_report', table_name='risks')
    op.drop_index('idx_risks_category', table_name='risks')
    op.drop_table('risks')

    op.drop_index('idx_narratives_report', table_name='narratives')
    op.drop_table('narratives')

    op.drop_index('idx_charts_report', table_name='charts')
    op.drop_table('charts')

    op.drop_index('idx_report_tables_report', table_name='report_tables')
    op.drop_table('report_tables')

    op.drop_index('idx_kpis_report', table_name='kpis')
    op.drop_index('idx_kpis_name', table_name='kpis')
    op.drop_index('idx_kpis_fiscal_year', table_name='kpis')
    op.drop_table('kpis')

    op.drop_index('idx_sections_type', table_name='sections')
    op.drop_index('idx_sections_report', table_name='sections')
    op.drop_table('sections')

    op.drop_index('idx_reports_status', table_name='reports')
    op.drop_index('idx_reports_fiscal_year', table_name='reports')
    op.drop_index('idx_reports_company', table_name='reports')
    op.drop_table('reports')

    op.drop_table('companies')
