"""Service for generating earnings call insights using Gemini AI."""

import json
import logging
from uuid import UUID

import google.generativeai as genai
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database.transcript_models import (
    EarningsTranscript,
    TranscriptStatement,
    TranscriptSpeaker,
    TranscriptQAPair,
    TranscriptTopic,
    TranscriptGuidance,
    TranscriptMetric,
    TranscriptDeal,
    EarningsCallInsight,
)
from app.earnings_insights_models import EarningsCallInsights, EarningsCallInsightsDB
from app.prompts_earnings_insights import EARNINGS_CALL_INSIGHTS_PROMPT

logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)


async def generate_earnings_call_insights(
    transcript_id: UUID,
    db: AsyncSession,
    force: bool = False
) -> EarningsCallInsights:
    """
    Generate interpretive insights from an earnings call transcript.

    Args:
        transcript_id: UUID of the earnings transcript
        db: Database session
        force: If True, regenerate insights even if they exist

    Returns:
        EarningsCallInsights object with interpretive intelligence

    Raises:
        ValueError: If transcript not found or data is invalid
        RuntimeError: If Gemini API fails
    """
    # Check if insights already exist
    if not force:
        existing = await db.execute(
            select(EarningsCallInsightsDB).where(
                EarningsCallInsightsDB.transcript_id == transcript_id
            )
        )
        existing_insights = existing.scalar_one_or_none()
        if existing_insights:
            logger.info(f"Returning cached insights for transcript {transcript_id}")
            return EarningsCallInsights(
                call_flow_summary=existing_insights.call_flow_summary,
                overall_tone=existing_insights.overall_tone,
                management_emotion=existing_insights.management_emotion,
                analyst_emotion=existing_insights.analyst_emotion,
                key_takeaways=existing_insights.key_takeaways or [],
                unresolved_questions=existing_insights.unresolved_questions or [],
                commitments_made=existing_insights.commitments_made or [],
                follow_up_items=existing_insights.follow_up_items or [],
                pressure_points=existing_insights.pressure_points or [],
                avoided_topics=existing_insights.avoided_topics or [],
            )

    # Load transcript data
    logger.info(f"Loading transcript data for {transcript_id}")
    transcript_data = await _load_transcript_data(db, transcript_id)

    if not transcript_data:
        raise ValueError(f"Transcript {transcript_id} not found or has no data")

    # Generate insights using Gemini
    logger.info(f"Generating insights for transcript {transcript_id}")
    insights_json = await _call_gemini_for_insights(transcript_data)

    # Validate and parse response
    try:
        insights = EarningsCallInsights.model_validate_json(insights_json)
    except Exception as e:
        logger.error(f"Failed to validate Gemini response: {e}")
        logger.error(f"Response was: {insights_json[:500]}...")
        raise ValueError(f"Invalid insights format from Gemini: {e}")

    # Store insights in database
    await _store_insights(db, transcript_id, insights, force=force)

    logger.info(f"Successfully generated and stored insights for transcript {transcript_id}")
    return insights


async def _load_transcript_data(db: AsyncSession, transcript_id: UUID) -> dict | None:
    """Load all parsed transcript data from database tables."""

    # Load base transcript
    result = await db.execute(
        select(EarningsTranscript).where(EarningsTranscript.id == transcript_id)
    )
    transcript = result.scalar_one_or_none()

    if not transcript:
        return None

    # Load speakers
    speakers_result = await db.execute(
        select(TranscriptSpeaker).where(TranscriptSpeaker.transcript_id == transcript_id)
    )
    speakers = speakers_result.scalars().all()

    # Load statements
    statements_result = await db.execute(
        select(TranscriptStatement)
        .where(TranscriptStatement.transcript_id == transcript_id)
        .order_by(TranscriptStatement.sequence_number)
    )
    statements = statements_result.scalars().all()

    # Load Q&A pairs
    qa_result = await db.execute(
        select(TranscriptQAPair)
        .where(TranscriptQAPair.transcript_id == transcript_id)
        .order_by(TranscriptQAPair.sequence_number)
    )
    qa_pairs = qa_result.scalars().all()

    # Load topics
    topics_result = await db.execute(
        select(TranscriptTopic).where(TranscriptTopic.transcript_id == transcript_id)
    )
    topics = topics_result.scalars().all()

    # Load guidance
    guidance_result = await db.execute(
        select(TranscriptGuidance).where(TranscriptGuidance.transcript_id == transcript_id)
    )
    guidance = guidance_result.scalars().all()

    # Load metrics
    metrics_result = await db.execute(
        select(TranscriptMetric).where(TranscriptMetric.transcript_id == transcript_id)
    )
    metrics = metrics_result.scalars().all()

    # Load deals
    deals_result = await db.execute(
        select(TranscriptDeal).where(TranscriptDeal.transcript_id == transcript_id)
    )
    deals = deals_result.scalars().all()

    # Format data for Gemini
    return {
        "transcript_info": {
            "call_title": transcript.call_title,
            "call_date": transcript.call_date.isoformat() if transcript.call_date else None,
            "fiscal_period": transcript.fiscal_period,
            "call_type": transcript.call_type,
        },
        "speakers": [
            {
                "name": s.speaker_name,
                "role": s.speaker_role,
                "affiliation": s.affiliation,
            }
            for s in speakers
        ],
        "statements": [
            {
                "sequence": stmt.sequence_number,
                "speaker": stmt.speaker_name,
                "role": stmt.speaker_role,
                "text": stmt.statement_text,
                "timestamp": stmt.timestamp,
                "segment": stmt.call_segment,
                "sentiment": stmt.sentiment,
            }
            for stmt in statements
        ],
        "qa_pairs": [
            {
                "question_id": str(qa.id),
                "sequence": qa.sequence_number,
                "analyst_name": qa.analyst_name,
                "analyst_firm": qa.analyst_firm,
                "question": qa.question_text,
                "answer": qa.answer_text,
                "answering_executive": qa.answering_executive,
                "question_category": qa.question_category,
                "timestamp": qa.timestamp,
            }
            for qa in qa_pairs
        ],
        "topics": [
            {
                "topic": t.topic_name,
                "category": t.topic_category,
                "importance": t.importance_score,
                "sentiment": t.sentiment,
            }
            for t in topics
        ],
        "guidance": [
            {
                "metric": g.metric_name,
                "value": g.guidance_value,
                "range_low": g.guidance_range_low,
                "range_high": g.guidance_range_high,
                "period": g.time_period,
                "confidence": g.confidence_level,
                "is_new": g.is_new,
                "is_revised": g.is_revised,
            }
            for g in guidance
        ],
        "metrics": [
            {
                "name": m.metric_name,
                "value": m.metric_value,
                "unit": m.metric_unit,
                "period": m.time_period,
                "previous_value": m.previous_period_value,
                "change_percent": m.change_percent,
            }
            for m in metrics
        ],
        "deals": [
            {
                "name": d.deal_name,
                "type": d.deal_type,
                "value": d.deal_value,
                "status": d.deal_status,
                "expected_completion": d.expected_completion_date.isoformat() if d.expected_completion_date else None,
            }
            for d in deals
        ],
    }


async def _call_gemini_for_insights(transcript_data: dict) -> str:
    """Call Gemini API to generate insights from transcript data."""

    # Format the user message with transcript data
    user_message = f"""Here is the parsed earnings call transcript data:

```json
{json.dumps(transcript_data, indent=2)}
```

Analyze this data and return ONLY the JSON output as specified in the prompt. No markdown formatting, no explanations."""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")

        response = model.generate_content(
            [EARNINGS_CALL_INSIGHTS_PROMPT, user_message],
            generation_config=genai.GenerationConfig(
                temperature=0.1,  # Low temperature for consistent, deterministic output
                max_output_tokens=8192,
            ),
        )

        # Extract text from response
        result_text = response.text.strip()

        # Remove markdown code blocks if present
        if result_text.startswith("```json"):
            result_text = result_text[7:]  # Remove ```json
        elif result_text.startswith("```"):
            result_text = result_text[3:]  # Remove ```

        if result_text.endswith("```"):
            result_text = result_text[:-3]  # Remove trailing ```

        result_text = result_text.strip()

        # Validate it's valid JSON
        json.loads(result_text)  # This will raise if invalid

        return result_text

    except Exception as e:
        logger.error(f"Gemini API call failed: {e}")
        raise RuntimeError(f"Failed to generate insights: {e}")


async def _store_insights(
    db: AsyncSession,
    transcript_id: UUID,
    insights: EarningsCallInsights,
    force: bool = False
) -> None:
    """Store insights in database."""

    from sqlalchemy import insert, update
    from app.database.models import EarningsCallInsight

    # Convert Pydantic models to dicts
    insights_dict = {
        "transcript_id": transcript_id,
        "call_flow_summary": insights.call_flow_summary,
        "overall_tone": insights.overall_tone,
        "management_emotion": insights.management_emotion.model_dump(),
        "analyst_emotion": insights.analyst_emotion.model_dump(),
        "key_takeaways": [t.model_dump() for t in insights.key_takeaways],
        "unresolved_questions": [q.model_dump() for q in insights.unresolved_questions],
        "commitments_made": [c.model_dump() for c in insights.commitments_made],
        "follow_up_items": [f.model_dump() for f in insights.follow_up_items],
        "pressure_points": [p.model_dump() for p in insights.pressure_points],
        "avoided_topics": insights.avoided_topics,
    }

    if force:
        # Update existing or insert new
        stmt = (
            update(EarningsCallInsight)
            .where(EarningsCallInsight.transcript_id == transcript_id)
            .values(**insights_dict)
        )
        result = await db.execute(stmt)

        if result.rowcount == 0:
            # No existing record, insert new
            stmt = insert(EarningsCallInsight).values(**insights_dict)
            await db.execute(stmt)
    else:
        # Insert new only
        stmt = insert(EarningsCallInsight).values(**insights_dict)
        await db.execute(stmt)

    await db.commit()
