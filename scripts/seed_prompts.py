"""Seed database with default prompts for all document types."""

import asyncio
import logging
from pathlib import Path
import sys

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_factory
from app.database.repository import PromptRepository

# Import all prompt strings
from app.prompts import EXTRACTION_PROMPT, JSON_FIX_PROMPT
from app.prompts_rating import RATING_REPORT_EXTRACTION_PROMPT
from app.prompts_debt import DEBT_PRESENTATION_EXTRACTION_PROMPT
from app.prompts_investor import INVESTOR_PRESENTATION_EXTRACTION_PROMPT
from app.prompts_transcript import TRANSCRIPT_EXTRACTION_PROMPT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Map of document types to their prompts
PROMPT_MAPPINGS = {
    "annual_report": {
        "extraction_prompt": EXTRACTION_PROMPT,
        "json_fix_prompt": JSON_FIX_PROMPT,
    },
    "rating_report": {
        "extraction_prompt": RATING_REPORT_EXTRACTION_PROMPT,
        "json_fix_prompt": JSON_FIX_PROMPT,  # Shared across all doc types
    },
    "debt_presentation": {
        "extraction_prompt": DEBT_PRESENTATION_EXTRACTION_PROMPT,
        "json_fix_prompt": JSON_FIX_PROMPT,  # Shared across all doc types
    },
    "investor_presentation": {
        "extraction_prompt": INVESTOR_PRESENTATION_EXTRACTION_PROMPT,
        "json_fix_prompt": JSON_FIX_PROMPT,  # Shared across all doc types
    },
    "earnings_transcript": {
        "extraction_prompt": TRANSCRIPT_EXTRACTION_PROMPT,
        "json_fix_prompt": JSON_FIX_PROMPT,  # Shared across all doc types
    },
}


async def seed_prompts():
    """Seed the database with default global prompts."""
    async with async_session_factory() as session:
        prompt_repo = PromptRepository(session)

        for document_type, prompts in PROMPT_MAPPINGS.items():
            for prompt_name, prompt_content in prompts.items():
                try:
                    # Check if prompt already exists
                    existing = await prompt_repo.get_active_prompt(
                        company_id=None,  # Global prompt
                        document_type=document_type,
                        prompt_name=prompt_name,
                    )

                    if existing:
                        logger.info(
                            f"Prompt already exists: {document_type}/{prompt_name} (v{existing.version})"
                        )
                        continue

                    # Create new global prompt
                    await prompt_repo.create_prompt(
                        company_id=None,  # Global prompt
                        document_type=document_type,
                        prompt_name=prompt_name,
                        prompt_content=prompt_content,
                    )

                    logger.info(f"Created prompt: {document_type}/{prompt_name}")

                except Exception as e:
                    logger.error(
                        f"Error seeding prompt {document_type}/{prompt_name}: {e}",
                        exc_info=True,
                    )
                    await session.rollback()
                    raise

        await session.commit()
        logger.info("Successfully seeded all prompts!")


if __name__ == "__main__":
    asyncio.run(seed_prompts())
