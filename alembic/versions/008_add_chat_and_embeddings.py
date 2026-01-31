"""Add chat and embeddings tables with pgvector support.

Revision ID: 008_add_chat_and_embeddings
Revises: 007_create_prompts_table
Create Date: 2026-01-27
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = '008'
down_revision = '007'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Note: pgvector extension not available in this setup
    # Using array-based cosine similarity instead

    # Create document_chunks table for RAG
    op.create_table(
        'document_chunks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('reports.id', ondelete='CASCADE'), nullable=False),
        sa.Column('company_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('chunk_type', sa.String(50), nullable=False),  # narrative, risk, strategy, section, kpi_context, table_summary
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('embedding', postgresql.ARRAY(sa.Float), nullable=True),  # Will store as array, convert to vector for search
        sa.Column('chunk_metadata', postgresql.JSONB, nullable=True),  # {section_id, page_numbers, source_type}
        sa.Column('token_count', sa.Integer, nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now()),
    )

    # Create indexes for document_chunks
    op.create_index('ix_document_chunks_report_id', 'document_chunks', ['report_id'])
    op.create_index('ix_document_chunks_company_id', 'document_chunks', ['company_id'])
    op.create_index('ix_document_chunks_chunk_type', 'document_chunks', ['chunk_type'])

    # Create chat_sessions table
    op.create_table(
        'chat_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('company_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(500), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    op.create_index('ix_chat_sessions_company_id', 'chat_sessions', ['company_id'])

    # Create chat_messages table
    op.create_table(
        'chat_messages',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('chat_sessions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),  # user, assistant
        sa.Column('content', sa.Text, nullable=False),
        sa.Column('sources', postgresql.JSONB, nullable=True),  # [{report_id, chunk_id, relevance_score}]
        sa.Column('message_metadata', postgresql.JSONB, nullable=True),  # {model, tokens_used, latency_ms}
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.func.now()),
    )

    op.create_index('ix_chat_messages_session_id', 'chat_messages', ['session_id'])
    op.create_index('ix_chat_messages_created_at', 'chat_messages', ['created_at'])

    # Add embedding_status to reports table to track embedding progress
    op.add_column('reports', sa.Column('embedding_status', sa.String(50), nullable=True, server_default='pending'))
    op.add_column('reports', sa.Column('embedded_at', sa.TIMESTAMP(timezone=True), nullable=True))


def downgrade() -> None:
    # Remove columns from reports
    op.drop_column('reports', 'embedded_at')
    op.drop_column('reports', 'embedding_status')

    # Drop chat tables
    op.drop_index('ix_chat_messages_created_at', table_name='chat_messages')
    op.drop_index('ix_chat_messages_session_id', table_name='chat_messages')
    op.drop_table('chat_messages')

    op.drop_index('ix_chat_sessions_company_id', table_name='chat_sessions')
    op.drop_table('chat_sessions')

    # Drop document_chunks
    op.drop_index('ix_document_chunks_chunk_type', table_name='document_chunks')
    op.drop_index('ix_document_chunks_company_id', table_name='document_chunks')
    op.drop_index('ix_document_chunks_report_id', table_name='document_chunks')
    op.drop_table('document_chunks')

    # Note: We don't drop the vector extension as other things might use it
