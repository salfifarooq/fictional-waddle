"""Create prompts table

Revision ID: 007
Revises: 006
Create Date: 2026-01-10 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '007'
down_revision: Union[str, None] = '006'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create prompts table
    op.create_table(
        'prompts',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('company_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('document_type', sa.String(length=50), nullable=False),
        sa.Column('prompt_name', sa.String(length=100), nullable=False),
        sa.Column('prompt_content', sa.Text(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.Column('updated_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('NOW()'), nullable=False),
        sa.CheckConstraint(
            "document_type IN ('annual_report', 'rating_report', 'debt_presentation', 'investor_presentation', 'earnings_transcript')",
            name='valid_prompt_document_type'
        ),
        sa.CheckConstraint(
            "prompt_name IN ('extraction_prompt', 'json_fix_prompt')",
            name='valid_prompt_name'
        ),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create index for efficient querying
    op.create_index('idx_prompts_company_doc_type', 'prompts', ['company_id', 'document_type', 'prompt_name', 'is_active'])


def downgrade() -> None:
    op.drop_index('idx_prompts_company_doc_type', table_name='prompts')
    op.drop_table('prompts')
