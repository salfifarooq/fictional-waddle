"""Create earnings transcript tables

Revision ID: 006
Revises: 005
Create Date: 2025-12-21 09:20:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '006'
down_revision: Union[str, None] = '005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create earnings_transcripts table
    op.create_table(
        'earnings_transcripts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('report_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('company_name', sa.Text(), nullable=True),
        sa.Column('event_type', sa.Text(), nullable=True),
        sa.Column('event_title', sa.Text(), nullable=True),
        sa.Column('event_date', sa.Date(), nullable=True),
        sa.Column('fiscal_period', sa.Text(), nullable=True),
        sa.Column('participants', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('executives', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('analysts', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('call_duration_minutes', sa.Integer(), nullable=True),
        sa.Column('prepared_remarks_summary', sa.Text(), nullable=True),
        sa.Column('qa_summary', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('report_id', name='unique_transcript_per_report')
    )
    op.create_check_constraint(
        'earnings_transcripts_event_type_check',
        'earnings_transcripts',
        "event_type IN ('earnings_call', 'investor_briefing', 'analyst_day', 'capital_markets_day')"
    )
    op.create_index('idx_earnings_transcripts_report', 'earnings_transcripts', ['report_id'])
    op.create_index('idx_earnings_transcripts_event_date', 'earnings_transcripts', ['event_date'])
    op.create_index('idx_earnings_transcripts_event_type', 'earnings_transcripts', ['event_type'])

    # Create transcript_speakers table
    op.create_table(
        'transcript_speakers',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('speaker_name', sa.Text(), nullable=False),
        sa.Column('speaker_role', sa.Text(), nullable=True),
        sa.Column('title', sa.Text(), nullable=True),
        sa.Column('organization', sa.Text(), nullable=True),
        sa.Column('statement_count', sa.Integer(), server_default='0'),
        sa.Column('word_count', sa.Integer(), server_default='0'),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('transcript_id', 'speaker_name', name='unique_speaker_per_transcript')
    )
    op.create_check_constraint(
        'transcript_speakers_speaker_role_check',
        'transcript_speakers',
        "speaker_role IN ('executive', 'analyst', 'operator', 'unknown')"
    )
    op.create_index('idx_transcript_speakers_transcript', 'transcript_speakers', ['transcript_id'])
    op.create_index('idx_transcript_speakers_role', 'transcript_speakers', ['speaker_role'])

    # Create transcript_statements table
    op.create_table(
        'transcript_statements',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('speaker_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('statement_type', sa.Text(), nullable=True),
        sa.Column('sequence_number', sa.Integer(), nullable=False),
        sa.Column('text_content', sa.Text(), nullable=False),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('source_block_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('topics_mentioned', postgresql.ARRAY(sa.Text()), nullable=True),
        sa.Column('sentiment', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['speaker_id'], ['transcript_speakers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('transcript_id', 'sequence_number', name='unique_statement_sequence')
    )
    op.create_check_constraint(
        'transcript_statements_statement_type_check',
        'transcript_statements',
        "statement_type IN ('prepared_remarks', 'question', 'answer', 'follow_up', 'operator')"
    )
    op.create_check_constraint(
        'transcript_statements_sentiment_check',
        'transcript_statements',
        "sentiment IN ('positive', 'neutral', 'negative', 'mixed')"
    )
    op.create_index('idx_transcript_statements_transcript', 'transcript_statements', ['transcript_id'])
    op.create_index('idx_transcript_statements_speaker', 'transcript_statements', ['speaker_id'])
    op.create_index('idx_transcript_statements_type', 'transcript_statements', ['statement_type'])
    op.create_index('idx_transcript_statements_sequence', 'transcript_statements', ['transcript_id', 'sequence_number'])

    # Create transcript_topics table
    op.create_table(
        'transcript_topics',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('topic_name', sa.Text(), nullable=False),
        sa.Column('topic_category', sa.Text(), nullable=True),
        sa.Column('mention_count', sa.Integer(), server_default='0'),
        sa.Column('first_mentioned_by', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('summary_text', sa.Text(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['first_mentioned_by'], ['transcript_speakers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_check_constraint(
        'transcript_topics_topic_category_check',
        'transcript_topics',
        "topic_category IN ('deal', 'segment', 'guidance', 'strategy', 'risk', 'capital')"
    )
    op.create_index('idx_transcript_topics_transcript', 'transcript_topics', ['transcript_id'])
    op.create_index('idx_transcript_topics_category', 'transcript_topics', ['topic_category'])

    # Create transcript_guidance table
    op.create_table(
        'transcript_guidance',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('guidance_type', sa.Text(), nullable=True),
        sa.Column('metric_name', sa.Text(), nullable=False),
        sa.Column('period_label', sa.Text(), nullable=True),
        sa.Column('value_low', sa.Numeric(), nullable=True),
        sa.Column('value_high', sa.Numeric(), nullable=True),
        sa.Column('value_text', sa.Text(), nullable=True),
        sa.Column('is_reaffirmed', sa.Boolean(), server_default='false'),
        sa.Column('is_new', sa.Boolean(), server_default='true'),
        sa.Column('speaker_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['speaker_id'], ['transcript_speakers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_check_constraint(
        'transcript_guidance_guidance_type_check',
        'transcript_guidance',
        "guidance_type IN ('ebitda', 'revenue', 'margin', 'capex', 'leverage', 'dividend', 'other')"
    )
    op.create_index('idx_transcript_guidance_transcript', 'transcript_guidance', ['transcript_id'])
    op.create_index('idx_transcript_guidance_type', 'transcript_guidance', ['guidance_type'])

    # Create transcript_deals table
    op.create_table(
        'transcript_deals',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('deal_name', sa.Text(), nullable=False),
        sa.Column('deal_type', sa.Text(), nullable=True),
        sa.Column('counterparty', sa.Text(), nullable=True),
        sa.Column('deal_value', sa.Numeric(), nullable=True),
        sa.Column('deal_value_text', sa.Text(), nullable=True),
        sa.Column('ownership_stake', sa.Numeric(), nullable=True),
        sa.Column('sector', sa.Text(), nullable=True),
        sa.Column('status', sa.Text(), nullable=True),
        sa.Column('expected_close', sa.Date(), nullable=True),
        sa.Column('key_terms_summary', sa.Text(), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_check_constraint(
        'transcript_deals_deal_type_check',
        'transcript_deals',
        "deal_type IN ('acquisition', 'jv', 'disposal', 'partnership')"
    )
    op.create_check_constraint(
        'transcript_deals_status_check',
        'transcript_deals',
        "status IN ('announced', 'completed', 'pending', 'expected')"
    )
    op.create_index('idx_transcript_deals_transcript', 'transcript_deals', ['transcript_id'])
    op.create_index('idx_transcript_deals_type', 'transcript_deals', ['deal_type'])

    # Create transcript_metrics table
    op.create_table(
        'transcript_metrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('metric_name', sa.Text(), nullable=False),
        sa.Column('metric_value', sa.Numeric(), nullable=True),
        sa.Column('metric_text', sa.Text(), nullable=True),
        sa.Column('context', sa.Text(), nullable=True),
        sa.Column('speaker_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('page_number', sa.Integer(), nullable=True),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['speaker_id'], ['transcript_speakers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_transcript_metrics_transcript', 'transcript_metrics', ['transcript_id'])

    # Create transcript_qa_pairs table
    op.create_table(
        'transcript_qa_pairs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('transcript_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('question_statement_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('answer_statement_ids', postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=True),
        sa.Column('analyst_name', sa.Text(), nullable=True),
        sa.Column('analyst_firm', sa.Text(), nullable=True),
        sa.Column('topic', sa.Text(), nullable=True),
        sa.Column('question_summary', sa.Text(), nullable=True),
        sa.Column('answer_summary', sa.Text(), nullable=True),
        sa.Column('is_follow_up', sa.Boolean(), server_default='false'),
        sa.Column('created_at', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.ForeignKeyConstraint(['transcript_id'], ['earnings_transcripts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['question_statement_id'], ['transcript_statements.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_transcript_qa_pairs_transcript', 'transcript_qa_pairs', ['transcript_id'])
    op.create_index('idx_transcript_qa_pairs_question', 'transcript_qa_pairs', ['question_statement_id'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('idx_transcript_qa_pairs_question', 'transcript_qa_pairs')
    op.drop_index('idx_transcript_qa_pairs_transcript', 'transcript_qa_pairs')
    op.drop_table('transcript_qa_pairs')

    op.drop_index('idx_transcript_metrics_transcript', 'transcript_metrics')
    op.drop_table('transcript_metrics')

    op.drop_index('idx_transcript_deals_type', 'transcript_deals')
    op.drop_index('idx_transcript_deals_transcript', 'transcript_deals')
    op.drop_constraint('transcript_deals_status_check', 'transcript_deals', type_='check')
    op.drop_constraint('transcript_deals_deal_type_check', 'transcript_deals', type_='check')
    op.drop_table('transcript_deals')

    op.drop_index('idx_transcript_guidance_type', 'transcript_guidance')
    op.drop_index('idx_transcript_guidance_transcript', 'transcript_guidance')
    op.drop_constraint('transcript_guidance_guidance_type_check', 'transcript_guidance', type_='check')
    op.drop_table('transcript_guidance')

    op.drop_index('idx_transcript_topics_category', 'transcript_topics')
    op.drop_index('idx_transcript_topics_transcript', 'transcript_topics')
    op.drop_constraint('transcript_topics_topic_category_check', 'transcript_topics', type_='check')
    op.drop_table('transcript_topics')

    op.drop_index('idx_transcript_statements_sequence', 'transcript_statements')
    op.drop_index('idx_transcript_statements_type', 'transcript_statements')
    op.drop_index('idx_transcript_statements_speaker', 'transcript_statements')
    op.drop_index('idx_transcript_statements_transcript', 'transcript_statements')
    op.drop_constraint('transcript_statements_sentiment_check', 'transcript_statements', type_='check')
    op.drop_constraint('transcript_statements_statement_type_check', 'transcript_statements', type_='check')
    op.drop_table('transcript_statements')

    op.drop_index('idx_transcript_speakers_role', 'transcript_speakers')
    op.drop_index('idx_transcript_speakers_transcript', 'transcript_speakers')
    op.drop_constraint('transcript_speakers_speaker_role_check', 'transcript_speakers', type_='check')
    op.drop_table('transcript_speakers')

    op.drop_index('idx_earnings_transcripts_event_type', 'earnings_transcripts')
    op.drop_index('idx_earnings_transcripts_event_date', 'earnings_transcripts')
    op.drop_index('idx_earnings_transcripts_report', 'earnings_transcripts')
    op.drop_constraint('earnings_transcripts_event_type_check', 'earnings_transcripts', type_='check')
    op.drop_table('earnings_transcripts')
