"""increase_investment_unit_length

Revision ID: 4fffb1542d71
Revises: 002
Create Date: 2025-12-16 14:17:00.489830

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4fffb1542d71'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Increase investment_unit and expected_revenue_unit columns from 20 to 100 chars
    op.alter_column('investor_pipeline_projects', 'investment_unit',
                    type_=sa.String(100),
                    existing_type=sa.String(20),
                    existing_nullable=True)

    op.alter_column('investor_pipeline_projects', 'expected_revenue_unit',
                    type_=sa.String(100),
                    existing_type=sa.String(20),
                    existing_nullable=True)


def downgrade() -> None:
    # Revert back to 20 chars
    op.alter_column('investor_pipeline_projects', 'investment_unit',
                    type_=sa.String(20),
                    existing_type=sa.String(100),
                    existing_nullable=True)

    op.alter_column('investor_pipeline_projects', 'expected_revenue_unit',
                    type_=sa.String(20),
                    existing_type=sa.String(100),
                    existing_nullable=True)
