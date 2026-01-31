"""Repository for earnings transcript database operations."""

import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.transcript_models import (
    EarningsTranscript,
    TranscriptSpeaker,
    TranscriptStatement,
    TranscriptQAPair,
    TranscriptTopic,
    TranscriptGuidance,
    TranscriptMetric,
    TranscriptDeal,
)
from app.transcript_models import EarningsTranscriptFull

logger = logging.getLogger(__name__)


class TranscriptRepository:
    """Repository for earnings transcript operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_transcript(
        self,
        report_id: UUID,
        transcript_data: EarningsTranscriptFull,
    ) -> EarningsTranscript:
        """
        Save earnings transcript and all related data to database.

        Args:
            report_id: UUID of the parent report
            transcript_data: Validated EarningsTranscriptFull Pydantic model

        Returns:
            Saved EarningsTranscript instance
        """
        logger.info(f"Saving earnings transcript for report {report_id}")

        # Create main transcript record
        transcript = EarningsTranscript(
            report_id=report_id,
            event_title=transcript_data.core.event_title,
            event_date=transcript_data.core.event_date,
            fiscal_period=transcript_data.core.fiscal_period,
            event_type=transcript_data.core.event_type,
            call_duration_minutes=transcript_data.core.call_duration_minutes,
            company_name=transcript_data.core.company_name,
            participants=transcript_data.core.participants,
            executives=[exec.model_dump() for exec in (transcript_data.core.executives or [])],
            analysts=[analyst.model_dump() for analyst in (transcript_data.core.analysts or [])],
            prepared_remarks_summary=transcript_data.core.prepared_remarks_summary,
            qa_summary=transcript_data.core.qa_summary,
        )
        self.session.add(transcript)
        await self.session.flush()  # Get transcript ID

        transcript_id = transcript.id
        logger.info(f"Created transcript {transcript_id}")

        # Save speakers
        speaker_map = {}  # Map speaker name to DB ID
        for speaker_data in transcript_data.speakers:
            speaker = TranscriptSpeaker(
                transcript_id=transcript_id,
                speaker_name=speaker_data.speaker_name,
                speaker_role=speaker_data.speaker_role,
                title=speaker_data.title,
                organization=speaker_data.organization,
                statement_count=speaker_data.statement_count,
                word_count=speaker_data.word_count,
            )
            self.session.add(speaker)
            await self.session.flush()
            speaker_map[speaker_data.speaker_name] = speaker.id

        logger.info(f"Saved {len(speaker_map)} speakers")

        # Save statements
        for statement_data in transcript_data.statements:
            # Try to match speaker by name from the statement data (this is a simplified approach)
            # In a real implementation, you'd need proper speaker tracking in the Pydantic model
            speaker_id = None

            statement = TranscriptStatement(
                transcript_id=transcript_id,
                speaker_id=speaker_id,
                statement_type=statement_data.statement_type,
                sequence_number=statement_data.sequence_number,
                text_content=statement_data.text_content,
                page_number=statement_data.page_number,
                topics_mentioned=statement_data.topics_mentioned,
                sentiment=statement_data.sentiment,
            )
            self.session.add(statement)

        logger.info(f"Saved {len(transcript_data.statements)} statements")

        # Save Q&A pairs
        for qa_data in transcript_data.qa_pairs:
            qa_pair = TranscriptQAPair(
                transcript_id=transcript_id,
                analyst_name=qa_data.analyst_name,
                analyst_firm=qa_data.analyst_firm,
                topic=qa_data.topic,
                question_summary=qa_data.question_summary,
                answer_summary=qa_data.answer_summary,
                is_follow_up=qa_data.is_follow_up,
            )
            self.session.add(qa_pair)

        logger.info(f"Saved {len(transcript_data.qa_pairs)} Q&A pairs")

        # Save topics
        for topic_data in transcript_data.topics:
            topic = TranscriptTopic(
                transcript_id=transcript_id,
                topic_name=topic_data.topic_name,
                topic_category=topic_data.topic_category,
                mention_count=topic_data.mention_count,
                summary_text=topic_data.summary_text,
            )
            self.session.add(topic)

        logger.info(f"Saved {len(transcript_data.topics)} topics")

        # Save guidance
        for guidance_data in transcript_data.guidance:
            guidance = TranscriptGuidance(
                transcript_id=transcript_id,
                guidance_type=guidance_data.guidance_type,
                metric_name=guidance_data.metric_name,
                period_label=guidance_data.period_label,
                value_low=guidance_data.value_low,
                value_high=guidance_data.value_high,
                value_text=guidance_data.value_text,
                is_reaffirmed=guidance_data.is_reaffirmed,
                is_new=guidance_data.is_new,
                page_number=guidance_data.page_number,
            )
            self.session.add(guidance)

        logger.info(f"Saved {len(transcript_data.guidance)} guidance items")

        # Save metrics
        for metric_data in transcript_data.metrics:
            metric = TranscriptMetric(
                transcript_id=transcript_id,
                metric_name=metric_data.metric_name,
                metric_value=metric_data.metric_value,
                metric_text=metric_data.metric_text,
                context=metric_data.context,
                page_number=metric_data.page_number,
            )
            self.session.add(metric)

        logger.info(f"Saved {len(transcript_data.metrics)} metrics")

        # Save deals
        for deal_data in transcript_data.deals:
            deal = TranscriptDeal(
                transcript_id=transcript_id,
                deal_name=deal_data.deal_name,
                deal_type=deal_data.deal_type,
                counterparty=deal_data.counterparty,
                deal_value=deal_data.deal_value,
                deal_value_text=deal_data.deal_value_text,
                ownership_stake=deal_data.ownership_stake,
                sector=deal_data.sector,
                status=deal_data.status,
                expected_close=deal_data.expected_close,
                key_terms_summary=deal_data.key_terms_summary,
                page_number=deal_data.page_number,
            )
            self.session.add(deal)

        logger.info(f"Saved {len(transcript_data.deals)} deals")

        # Commit all changes
        await self.session.commit()
        logger.info(f"Successfully saved transcript {transcript_id} with all related data")

        return transcript
