"""Pydantic schemas for prompt management API."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class PromptResponse(BaseModel):
    """Response model for a single prompt."""

    id: UUID
    company_id: UUID | None
    document_type: str
    prompt_name: str
    prompt_content: str
    version: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PromptUpdateRequest(BaseModel):
    """Request model for updating a prompt."""

    prompt_content: str = Field(..., min_length=1, description="New prompt content")


class PromptListResponse(BaseModel):
    """Response model for listing prompts."""

    prompts: list[PromptResponse]
    total: int


class PromptVersionsResponse(BaseModel):
    """Response model for prompt version history."""

    document_type: str
    prompt_name: str
    versions: list[PromptResponse]
    total_versions: int


class PromptRevertRequest(BaseModel):
    """Request model for reverting to a specific version."""

    version: int = Field(..., ge=1, description="Version number to revert to")
