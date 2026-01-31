"""Storage operations for reports and processed data."""

import json
import logging
from pathlib import Path

from app.config import settings
from app.models import AnnualReport

logger = logging.getLogger(__name__)


def get_report_dir(report_id: str) -> Path:
    """
    Get the directory path for a specific report.

    Creates the directory if it doesn't exist.

    Args:
        report_id: Unique identifier for the report

    Returns:
        Path to the report directory
    """
    report_dir = settings.report_storage_dir / report_id
    report_dir.mkdir(parents=True, exist_ok=True)
    return report_dir


def save_pdf(report_id: str, file_content: bytes) -> Path:
    """
    Save uploaded PDF file to storage.

    Args:
        report_id: Unique identifier for the report
        file_content: Raw PDF file bytes

    Returns:
        Path to the saved PDF file

    Raises:
        IOError: If file cannot be written
    """
    report_dir = get_report_dir(report_id)
    pdf_path = report_dir / "source.pdf"

    try:
        pdf_path.write_bytes(file_content)
        logger.info(f"Saved PDF to {pdf_path} ({len(file_content)} bytes)")
        return pdf_path
    except Exception as e:
        logger.error(f"Failed to save PDF for report {report_id}: {e}")
        raise IOError(f"Failed to save PDF file: {e}") from e


def save_report_json(report_id: str, report: AnnualReport) -> Path:
    """
    Save processed report data as JSON.

    Args:
        report_id: Unique identifier for the report
        report: Validated AnnualReport model instance

    Returns:
        Path to the saved JSON file

    Raises:
        IOError: If file cannot be written
    """
    report_dir = get_report_dir(report_id)
    json_path = report_dir / "annual_report.json"

    try:
        # Convert Pydantic model to dict, then to JSON
        report_dict = report.model_dump(mode="json")
        json_content = json.dumps(report_dict, indent=2, ensure_ascii=False)

        json_path.write_text(json_content, encoding="utf-8")
        logger.info(f"Saved report JSON to {json_path}")
        return json_path
    except Exception as e:
        logger.error(f"Failed to save JSON for report {report_id}: {e}")
        raise IOError(f"Failed to save report JSON: {e}") from e


def load_report_json(report_id: str) -> AnnualReport:
    """
    Load and validate report JSON data.

    Args:
        report_id: Unique identifier for the report

    Returns:
        Validated AnnualReport model instance

    Raises:
        FileNotFoundError: If report doesn't exist
        ValueError: If JSON is invalid or doesn't match schema
    """
    report_dir = get_report_dir(report_id)
    json_path = report_dir / "annual_report.json"

    if not json_path.exists():
        logger.error(f"Report {report_id} not found at {json_path}")
        raise FileNotFoundError(f"Report {report_id} not found")

    try:
        json_content = json_path.read_text(encoding="utf-8")
        report_dict = json.loads(json_content)

        # Validate against Pydantic model
        report = AnnualReport.model_validate(report_dict)
        logger.info(f"Loaded report {report_id} from {json_path}")
        return report
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in report {report_id}: {e}")
        raise ValueError(f"Invalid JSON format: {e}") from e
    except Exception as e:
        logger.error(f"Failed to load report {report_id}: {e}")
        raise ValueError(f"Failed to validate report data: {e}") from e


def report_exists(report_id: str) -> bool:
    """
    Check if a report exists in storage.

    Args:
        report_id: Unique identifier for the report

    Returns:
        True if both PDF and JSON exist, False otherwise
    """
    report_dir = settings.report_storage_dir / report_id

    if not report_dir.exists():
        return False

    pdf_path = report_dir / "source.pdf"
    json_path = report_dir / "annual_report.json"

    return pdf_path.exists() and json_path.exists()


def get_pdf_path(report_id: str) -> Path:
    """
    Get the path to a report's PDF file.

    Args:
        report_id: Unique identifier for the report

    Returns:
        Path to the PDF file

    Raises:
        FileNotFoundError: If PDF doesn't exist
    """
    report_dir = settings.report_storage_dir / report_id
    pdf_path = report_dir / "source.pdf"

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF for report {report_id} not found")

    return pdf_path


def delete_report(report_id: str) -> None:
    """
    Delete a report and all its associated files.

    Args:
        report_id: Unique identifier for the report

    Raises:
        FileNotFoundError: If report doesn't exist
    """
    report_dir = settings.report_storage_dir / report_id

    if not report_dir.exists():
        raise FileNotFoundError(f"Report {report_id} not found")

    try:
        # Delete all files in the report directory
        for file_path in report_dir.iterdir():
            file_path.unlink()

        # Delete the directory
        report_dir.rmdir()
        logger.info(f"Deleted report {report_id}")
    except Exception as e:
        logger.error(f"Failed to delete report {report_id}: {e}")
        raise IOError(f"Failed to delete report: {e}") from e
