"""OpenAI API client for document processing."""

import json
import logging
from pathlib import Path
from typing import Any
from uuid import UUID

from openai import OpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database.repository import PromptRepository

# Import prompts as fallback defaults (used only if database prompts not available)
from app.prompts import EXTRACTION_PROMPT, JSON_FIX_PROMPT
from app.prompts_rating import RATING_REPORT_EXTRACTION_PROMPT
from app.prompts_debt import DEBT_PRESENTATION_EXTRACTION_PROMPT
from app.prompts_investor import INVESTOR_PRESENTATION_EXTRACTION_PROMPT
from app.prompts_transcript import TRANSCRIPT_EXTRACTION_PROMPT

logger = logging.getLogger(__name__)


def _get_openai_client() -> OpenAI:
    """Get configured OpenAI client."""
    if settings.openai_base_url:
        return OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    return OpenAI(api_key=settings.openai_api_key)


async def upload_pdf_to_openai(file_path: Path) -> str:
    """
    Read PDF file content for OpenAI processing.

    Note: OpenAI doesn't have a direct PDF upload API like Gemini.
    We'll need to extract text from PDF first using a library like PyPDF2 or pdfplumber.
    For now, we'll read the file and return the path for later processing.

    Args:
        file_path: Path to the PDF file

    Returns:
        File path as string

    Raises:
        Exception: If file access fails
    """
    logger.info(f"Preparing PDF for OpenAI: {file_path}")

    try:
        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")

        logger.info(f"PDF ready for processing: {file_path}")
        return str(file_path)

    except Exception as e:
        logger.error(f"Failed to prepare PDF: {e}")
        raise Exception(f"Failed to prepare PDF: {e}") from e


async def extract_annual_report_data(
    file_path: str,
    report_id: str,
    db: AsyncSession,
    company_id: UUID | None = None,
    document_type: str = "annual_report"
) -> dict:
    """
    Extract structured data from PDF using OpenAI.

    Args:
        file_path: Path to the PDF file
        report_id: Unique identifier for the report
        db: Database session for fetching prompts
        company_id: Company UUID (for company-specific prompts)
        document_type: Type of document (annual_report, rating_report, etc.)

    Returns:
        Parsed JSON data as a dictionary

    Raises:
        Exception: If extraction or parsing fails
    """
    logger.info(f"Starting extraction for report {report_id} (type: {document_type})")

    # Fetch prompt from database (with fallback to hardcoded defaults)
    prompt_repo = PromptRepository(db)
    db_prompt = await prompt_repo.get_active_prompt(
        company_id=company_id,
        document_type=document_type,
        prompt_name="extraction_prompt"
    )

    if db_prompt:
        system_prompt = db_prompt.prompt_content
        logger.info(f"Using database prompt v{db_prompt.version} for {document_type}")
    else:
        # Fallback to hardcoded prompts
        logger.warning(f"No database prompt found for {document_type}, using hardcoded fallback")
        if document_type == "rating_report":
            system_prompt = RATING_REPORT_EXTRACTION_PROMPT
        elif document_type == "debt_presentation":
            system_prompt = DEBT_PRESENTATION_EXTRACTION_PROMPT
        elif document_type == "investor_presentation":
            system_prompt = INVESTOR_PRESENTATION_EXTRACTION_PROMPT
        elif document_type == "earnings_transcript":
            system_prompt = TRANSCRIPT_EXTRACTION_PROMPT
        else:
            system_prompt = EXTRACTION_PROMPT

    try:
        # Read PDF content (in a real implementation, use pdfplumber or PyPDF2)
        # For now, we'll use a placeholder that reads the file as bytes
        with open(file_path, 'rb') as f:
            pdf_content = f.read()

        # NOTE: OpenAI's GPT models don't natively support PDF input like Gemini does.
        # You'll need to:
        # 1. Extract text from PDF using pdfplumber, PyPDF2, or similar
        # 2. Send the extracted text to GPT
        #
        # For this implementation, I'll show the API structure, but PDF text extraction
        # should be added based on your specific needs.

        logger.warning("PDF text extraction not implemented - using placeholder")
        pdf_text = f"[PDF content from {file_path} - text extraction needed]"

        # Truncate if too long
        max_chars = settings.llm_max_doc_chars
        if len(pdf_text) > max_chars:
            logger.warning(f"PDF text truncated from {len(pdf_text)} to {max_chars} chars")
            pdf_text = pdf_text[:max_chars] + "\n\n[... content truncated ...]"

        # Initialize OpenAI client
        client = _get_openai_client()

        # Prepare messages
        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": f"Please extract structured data from the following document:\n\n{pdf_text}"
            }
        ]

        # Generate content with OpenAI
        logger.info(f"Calling OpenAI model: {settings.openai_model}")
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            response_format={"type": "json_object"} if "gpt-4" in settings.openai_model or "gpt-3.5" in settings.openai_model else None
        )

        # Extract text from response
        if not response.choices or not response.choices[0].message.content:
            raise Exception("Empty response from OpenAI")

        response_text = response.choices[0].message.content.strip()
        logger.info(f"Received response ({len(response_text)} chars)")

        # Try to parse JSON
        try:
            data = _parse_json_response(response_text)

            # Log what OpenAI actually returned for investor presentations
            if isinstance(data, dict) and document_type == "investor_presentation":
                logger.info("=== OPENAI RAW JSON RESPONSE ===")
                logger.info(json.dumps(data, indent=2, default=str))
                logger.info("=== END OPENAI RAW JSON ===")

                logger.info("=== OPENAI EXTRACTION RESULTS ===")
                for key in ['investor_kpis', 'investor_segments', 'investor_tables',
                           'investor_guidance', 'investor_pipeline_projects', 'investor_highlights']:
                    if key in data:
                        count = len(data[key]) if data[key] else 0
                        logger.info(f"  {key}: {count} items")
                        if count == 0:
                            logger.warning(f"  ⚠️  {key} is EMPTY - OpenAI didn't extract any data for this field")

            logger.info("Successfully parsed JSON response")
            return data

        except json.JSONDecodeError as e:
            logger.warning(f"JSON parsing failed: {e}. Attempting to fix...")

            # Retry with JSON fix prompt
            try:
                fixed_data = await _retry_json_fix(
                    client, file_path, response_text, db, company_id, document_type
                )
                logger.info("Successfully fixed and parsed JSON")
                return fixed_data
            except Exception as retry_error:
                logger.error(f"JSON fix retry failed: {retry_error}")
                raise Exception(
                    f"Failed to parse JSON response: {e}"
                ) from retry_error

    except Exception as e:
        logger.error(f"Extraction failed for report {report_id}: {e}")
        raise Exception(f"Failed to extract data: {e}") from e


def _parse_json_response(response_text: str) -> dict:
    """
    Parse JSON from response text, handling markdown code blocks.

    Args:
        response_text: Raw response text from OpenAI

    Returns:
        Parsed JSON dictionary

    Raises:
        json.JSONDecodeError: If JSON is invalid
    """
    # Remove markdown code blocks if present
    if response_text.startswith("```"):
        lines = response_text.split("\n")
        # Remove first line (```json or ```)
        lines = lines[1:]
        # Remove last line (```)
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        response_text = "\n".join(lines)

    return json.loads(response_text)


async def _retry_json_fix(
    client: OpenAI,
    file_path: str,
    broken_response: str,
    db: AsyncSession,
    company_id: UUID | None,
    document_type: str
) -> dict:
    """
    Retry extraction with a JSON fix prompt.

    Args:
        client: OpenAI client instance
        file_path: Path to PDF file
        broken_response: The invalid JSON response
        db: Database session for fetching prompts
        company_id: Company UUID (for company-specific prompts)
        document_type: Type of document

    Returns:
        Parsed JSON dictionary

    Raises:
        Exception: If retry fails
    """
    # Truncate broken response if too long
    max_length = 10000
    truncated_response = (
        broken_response[:max_length] + "..."
        if len(broken_response) > max_length
        else broken_response
    )

    # Fetch JSON fix prompt from database (with fallback to hardcoded default)
    prompt_repo = PromptRepository(db)
    db_prompt = await prompt_repo.get_active_prompt(
        company_id=company_id,
        document_type=document_type,
        prompt_name="json_fix_prompt"
    )

    if db_prompt:
        json_fix_template = db_prompt.prompt_content
        logger.info(f"Using database JSON fix prompt v{db_prompt.version}")
    else:
        logger.warning("No database JSON fix prompt found, using hardcoded fallback")
        json_fix_template = JSON_FIX_PROMPT

    fix_prompt = json_fix_template.format(response=truncated_response)

    logger.info("Retrying with JSON fix prompt")
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You are a JSON repair expert. Fix the broken JSON and return only valid JSON."},
            {"role": "user", "content": fix_prompt}
        ],
        temperature=0.0,
        max_tokens=settings.llm_max_tokens,
    )

    if not response.choices or not response.choices[0].message.content:
        raise Exception("Empty response from JSON fix retry")

    return _parse_json_response(response.choices[0].message.content.strip())


async def process_annual_report(
    pdf_path: Path,
    report_id: str,
    db: AsyncSession,
    company_id: UUID | None = None,
    document_type: str = "annual_report"
) -> dict:
    """
    Complete pipeline: prepare PDF, extract data.

    Args:
        pdf_path: Path to the PDF file
        report_id: Unique identifier for the report
        db: Database session for fetching prompts
        company_id: Company UUID (for company-specific prompts)
        document_type: Type of document (annual_report, rating_report, etc.)

    Returns:
        Extracted data as dictionary

    Raises:
        Exception: If any step fails
    """
    try:
        # Prepare PDF
        file_path = await upload_pdf_to_openai(pdf_path)

        # Extract data
        data = await extract_annual_report_data(
            file_path, report_id, db, company_id, document_type
        )

        return data

    except Exception as e:
        logger.error(f"Processing failed: {e}")
        raise
