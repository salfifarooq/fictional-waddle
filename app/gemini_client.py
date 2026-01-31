"""Google Gemini API client for document processing."""

import json
import logging
import time
from pathlib import Path
from typing import Any

import google.generativeai as genai

from app.config import settings
from app.prompts import EXTRACTION_PROMPT, JSON_FIX_PROMPT
from app.prompts_rating import RATING_REPORT_EXTRACTION_PROMPT
from app.prompts_debt import DEBT_PRESENTATION_EXTRACTION_PROMPT
from app.prompts_investor import INVESTOR_PRESENTATION_EXTRACTION_PROMPT
from app.prompts_transcript import TRANSCRIPT_EXTRACTION_PROMPT

logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key=settings.google_api_key)


async def upload_pdf_to_gemini(file_path: Path) -> Any:
    """
    Upload PDF file to Gemini and wait for processing.

    Args:
        file_path: Path to the PDF file

    Returns:
        Gemini File object

    Raises:
        Exception: If upload or processing fails
    """
    logger.info(f"Uploading PDF to Gemini: {file_path}")

    try:
        # Upload the file with retry logic for timeout issues
        max_retries = 3
        retry_delay = 5  # seconds

        for attempt in range(max_retries):
            try:
                gemini_file = genai.upload_file(
                    path=str(file_path),
                    display_name=file_path.name,
                )
                break  # Success, exit retry loop
            except Exception as upload_error:
                if attempt < max_retries - 1:
                    logger.warning(
                        f"Upload attempt {attempt + 1} failed: {upload_error}. "
                        f"Retrying in {retry_delay}s..."
                    )
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    raise  # Re-raise on final attempt

        logger.info(f"File uploaded: {gemini_file.name}, state: {gemini_file.state.name}")

        # Wait for file to be processed
        max_wait_time = 300  # 5 minutes
        wait_interval = 2  # Check every 2 seconds
        elapsed = 0

        while gemini_file.state.name == "PROCESSING":
            if elapsed >= max_wait_time:
                raise TimeoutError(
                    f"File processing timeout after {max_wait_time} seconds"
                )

            time.sleep(wait_interval)
            elapsed += wait_interval
            gemini_file = genai.get_file(gemini_file.name)
            logger.debug(
                f"File state: {gemini_file.state.name} (waited {elapsed}s)"
            )

        if gemini_file.state.name == "FAILED":
            raise Exception(f"File processing failed: {gemini_file.state.name}")

        logger.info(f"File ready: {gemini_file.name} (took {elapsed}s)")
        return gemini_file

    except Exception as e:
        logger.error(f"Failed to upload PDF to Gemini: {e}")
        raise Exception(f"Failed to upload PDF: {e}") from e


async def extract_annual_report_data(
    gemini_file: Any, report_id: str, document_type: str = "annual_report"
) -> dict:
    """
    Extract structured data from the uploaded PDF using Gemini.

    Args:
        gemini_file: Gemini File object
        report_id: Unique identifier for the report
        document_type: Type of document (annual_report, rating_report, etc.)

    Returns:
        Parsed JSON data as a dictionary

    Raises:
        Exception: If extraction or parsing fails
    """
    logger.info(f"Starting extraction for report {report_id} (type: {document_type})")

    # Select prompt based on document type
    if document_type == "rating_report":
        prompt = RATING_REPORT_EXTRACTION_PROMPT
    elif document_type == "debt_presentation":
        prompt = DEBT_PRESENTATION_EXTRACTION_PROMPT
    elif document_type == "investor_presentation":
        prompt = INVESTOR_PRESENTATION_EXTRACTION_PROMPT
    elif document_type == "earnings_transcript":
        prompt = TRANSCRIPT_EXTRACTION_PROMPT
    else:
        prompt = EXTRACTION_PROMPT

    try:
        # Initialize the model
        model = genai.GenerativeModel(model_name=settings.gemini_model_id)

        # Generate content with the file and prompt
        logger.info(f"Calling Gemini model: {settings.gemini_model_id}")
        response = model.generate_content(
            [gemini_file, prompt],
            request_options={"timeout": 600},  # 10 minute timeout
        )

        # Extract text from response
        if not response.text:
            raise Exception("Empty response from Gemini")

        response_text = response.text.strip()
        logger.info(f"Received response ({len(response_text)} chars)")

        # Try to parse JSON
        try:
            data = _parse_json_response(response_text)

            # Log what Gemini actually returned for investor presentations
            if isinstance(data, dict) and document_type == "investor_presentation":
                logger.info("=== GEMINI RAW JSON RESPONSE ===")
                logger.info(json.dumps(data, indent=2, default=str))
                logger.info("=== END GEMINI RAW JSON ===")

                logger.info("=== GEMINI EXTRACTION RESULTS ===")
                for key in ['investor_kpis', 'investor_segments', 'investor_tables',
                           'investor_guidance', 'investor_pipeline_projects', 'investor_highlights']:
                    if key in data:
                        count = len(data[key]) if data[key] else 0
                        logger.info(f"  {key}: {count} items")
                        if count == 0:
                            logger.warning(f"  ⚠️  {key} is EMPTY - Gemini didn't extract any data for this field")

            logger.info("Successfully parsed JSON response")
            return data

        except json.JSONDecodeError as e:
            logger.warning(f"JSON parsing failed: {e}. Attempting to fix...")

            # Retry with JSON fix prompt
            try:
                fixed_data = await _retry_json_fix(model, gemini_file, response_text)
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
        response_text: Raw response text from Gemini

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
    model: Any, gemini_file: Any, broken_response: str
) -> dict:
    """
    Retry extraction with a JSON fix prompt.

    Args:
        model: Gemini model instance
        gemini_file: Gemini File object
        broken_response: The invalid JSON response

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

    fix_prompt = JSON_FIX_PROMPT.format(response=truncated_response)

    logger.info("Retrying with JSON fix prompt")
    response = model.generate_content(
        [gemini_file, fix_prompt], request_options={"timeout": 300}
    )

    if not response.text:
        raise Exception("Empty response from JSON fix retry")

    return _parse_json_response(response.text.strip())


def cleanup_gemini_file(gemini_file: Any) -> None:
    """
    Delete file from Gemini storage.

    Args:
        gemini_file: Gemini File object to delete
    """
    try:
        genai.delete_file(gemini_file.name)
        logger.info(f"Deleted Gemini file: {gemini_file.name}")
    except Exception as e:
        logger.warning(f"Failed to delete Gemini file {gemini_file.name}: {e}")


async def process_annual_report(pdf_path: Path, report_id: str, document_type: str = "annual_report") -> dict:
    """
    Complete pipeline: upload PDF, extract data, cleanup.

    Args:
        pdf_path: Path to the PDF file
        report_id: Unique identifier for the report
        document_type: Type of document (annual_report, rating_report, etc.)

    Returns:
        Extracted data as dictionary

    Raises:
        Exception: If any step fails
    """
    gemini_file = None

    try:
        # Upload PDF
        gemini_file = await upload_pdf_to_gemini(pdf_path)

        # Extract data
        data = await extract_annual_report_data(gemini_file, report_id, document_type)

        return data

    finally:
        # Always cleanup, even if extraction fails
        if gemini_file:
            cleanup_gemini_file(gemini_file)
