"""Pydantic models for earnings call insights (interpretive layer)."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class Evidence(BaseModel):
    """Evidence reference for insights."""
    speaker: str | None = None
    timestamp: str | None = None
    question_id: str | None = None


class EmotionLevel(BaseModel):
    """Emotion level assessment."""
    confidence: Literal["low", "medium", "high"] | None = None
    conviction: Literal["low", "medium", "high"] | None = None
    caution: Literal["low", "medium", "high"] | None = None
    defensiveness: Literal["low", "medium", "high"] | None = None


class AnalystEmotion(BaseModel):
    """Analyst emotion assessment."""
    pressure: Literal["low", "medium", "high"] | None = None
    skepticism: Literal["low", "medium", "high"] | None = None
    persistence: Literal["low", "medium", "high"] | None = None


class Takeaway(BaseModel):
    """Key takeaway from the call."""
    point: str
    evidence: Evidence


class UnresolvedQuestion(BaseModel):
    """Question that was not fully answered."""
    question: str
    asked_by: str
    status: Literal["deferred", "partially answered", "avoided"]
    evidence: Evidence


class Commitment(BaseModel):
    """Commitment made by management."""
    commitment: str
    owner: str  # CEO | CFO | Management
    timing: Literal["immediate", "next quarter", "unspecified"]
    evidence: Evidence


class FollowUpItem(BaseModel):
    """Follow-up item promised by management."""
    item: str
    expected_update: Literal["next earnings", "investor update", "unclear"]
    evidence: Evidence


class PressurePoint(BaseModel):
    """Topic that triggered pressure or repeated questioning."""
    topic: str
    description: str
    evidence: Evidence


class EarningsCallInsights(BaseModel):
    """
    Interpretive intelligence derived from earnings call transcript.

    This model represents the MEANING of the call, not just what was said.
    It analyzes conversation dynamics, emotional signals, and strategic implications.
    """

    # Flow and tone
    call_flow_summary: str = Field(
        description="Narrative of how the call progressed from start to end"
    )
    overall_tone: Literal["confident", "cautious", "defensive", "mixed"] = Field(
        description="Overall tone of management during the call"
    )

    # Emotional signals
    management_emotion: EmotionLevel = Field(
        description="Emotional signals from management team"
    )
    analyst_emotion: AnalystEmotion = Field(
        description="Emotional signals from analyst questions"
    )

    # Key insights
    key_takeaways: list[Takeaway] = Field(
        default_factory=list,
        description="What the market should understand after this call"
    )
    unresolved_questions: list[UnresolvedQuestion] = Field(
        default_factory=list,
        description="Questions that were asked but not fully answered"
    )
    commitments_made: list[Commitment] = Field(
        default_factory=list,
        description="Explicit or implicit promises made by management"
    )
    follow_up_items: list[FollowUpItem] = Field(
        default_factory=list,
        description="Items management said they will come back with"
    )

    # Pressure and avoidance
    pressure_points: list[PressurePoint] = Field(
        default_factory=list,
        description="Topics that triggered repeated questioning or defensive language"
    )
    avoided_topics: list[str] = Field(
        default_factory=list,
        description="Important topics not addressed in the call"
    )


class EarningsCallInsightsDB(BaseModel):
    """Database representation of earnings call insights."""

    id: UUID
    transcript_id: UUID

    call_flow_summary: str | None = None
    overall_tone: Literal["confident", "cautious", "defensive", "mixed"] | None = None

    management_emotion: dict | None = None
    analyst_emotion: dict | None = None

    key_takeaways: list[dict] | None = None
    unresolved_questions: list[dict] | None = None
    commitments_made: list[dict] | None = None
    follow_up_items: list[dict] | None = None

    pressure_points: list[dict] | None = None
    avoided_topics: list[str] | None = None

    created_at: datetime
    updated_at: datetime
