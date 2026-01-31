"""Add missing document types to valid_document_type constraint

Revision ID: 004
Revises: 4fffb1542d71
Create Date: 2025-12-21 09:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '4fffb1542d71'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop the old constraint
    op.drop_constraint('valid_document_type', 'reports', type_='check')

    # Create new constraint with all document types
    op.create_check_constraint(
        'valid_document_type',
        'reports',
        "document_type IN ('annual_report', 'rating_report', 'financial_statement', 'investor_presentation', 'debt_presentation', 'earnings_transcript')"
    )


def downgrade() -> None:
    # Drop the new constraint
    op.drop_constraint('valid_document_type', 'reports', type_='check')

    # Restore old constraint (warning: this will fail if debt_presentation or earnings_transcript records exist)
    op.create_check_constraint(
        'valid_document_type',
        'reports',
        "document_type IN ('annual_report', 'rating_report', 'financial_statement', 'investor_presentation')"
    )
