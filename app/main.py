"""FastAPI application for annual report parsing."""

import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import ReportRepository, engine, get_db
from app.gemini_client import process_annual_report
from app.models import (
    AnnualReport,
    ErrorResponse,
    ReportUploadResponse,
)
from app.rating_models import AnnualReportExtended
from app.debt_models import DebtPresentationExtended
from app.investor_models import InvestorPresentationExtended
from app.transcript_models import EarningsTranscriptFull
from app.storage import save_pdf

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def regenerate_ids(data: dict[str, Any]) -> dict[str, Any]:
    """
    Regenerate all IDs in the extracted data to ensure global uniqueness.

    Gemini generates simple IDs like 'kpi_1', 'section_1', etc. which will
    collide when multiple reports are uploaded. This function replaces all
    IDs with UUIDs while maintaining referential integrity.

    Args:
        data: Extracted report data dictionary

    Returns:
        Modified data with globally unique IDs
    """
    # Track old_id -> new_id mappings for each entity type
    id_map: dict[str, str] = {}

    # Helper to generate and map a new ID
    def get_new_id(old_id: str | None) -> str:
        if old_id is None:
            return str(uuid4())
        if old_id not in id_map:
            id_map[old_id] = str(uuid4())
        return id_map[old_id]

    # Regenerate IDs for all entities
    for key in ['blocks', 'sections', 'narratives', 'kpis', 'tables', 'charts', 'risks', 'strategies']:
        if key in data and data[key]:
            for item in data[key]:
                if 'id' in item:
                    old_id = item['id']
                    item['id'] = get_new_id(old_id)

    # Regenerate IDs for entities (segments, geographies, partners)
    if 'entities' in data:
        for entity_type in ['segments', 'geographies', 'partners']:
            if entity_type in data['entities'] and data['entities'][entity_type]:
                for entity in data['entities'][entity_type]:
                    if 'id' in entity:
                        old_id = entity['id']
                        entity['id'] = get_new_id(old_id)
                    # If ID is missing, generate one
                    elif 'id' not in entity:
                        entity['id'] = str(uuid4())

    # Regenerate IDs for rating-specific entities
    if 'rating_drivers' in data and data['rating_drivers']:
        for item in data['rating_drivers']:
            if 'id' in item:
                old_id = item['id']
                item['id'] = get_new_id(old_id)

    if 'rating_metrics' in data and data['rating_metrics']:
        for item in data['rating_metrics']:
            if 'id' in item:
                old_id = item['id']
                item['id'] = get_new_id(old_id)

    if 'rating_scorecard_factors' in data and data['rating_scorecard_factors']:
        for item in data['rating_scorecard_factors']:
            if 'id' in item:
                old_id = item['id']
                item['id'] = get_new_id(old_id)

    if 'rating_peers' in data and data['rating_peers']:
        for item in data['rating_peers']:
            if 'id' in item:
                old_id = item['id']
                item['id'] = get_new_id(old_id)

    # Update references in pages.block_ids
    if 'pages' in data and data['pages']:
        for page in data['pages']:
            if 'block_ids' in page and page['block_ids']:
                page['block_ids'] = [get_new_id(bid) for bid in page['block_ids'] if bid in id_map]

    # Update parent_section_id references in sections
    if 'sections' in data and data['sections']:
        for section in data['sections']:
            if 'parent_section_id' in section and section['parent_section_id'] and section['parent_section_id'] in id_map:
                section['parent_section_id'] = id_map[section['parent_section_id']]

    # Update section_id references
    for key in ['narratives', 'kpis', 'tables', 'charts', 'risks', 'strategies']:
        if key in data and data[key]:
            for item in data[key]:
                if 'section_id' in item and item['section_id'] and item['section_id'] in id_map:
                    item['section_id'] = id_map[item['section_id']]

    # Update source_block_id references
    for key in ['narratives', 'kpis', 'tables', 'charts', 'risks', 'strategies', 'rating_drivers']:
        if key in data and data[key]:
            for item in data[key]:
                if 'source_block_id' in item and item['source_block_id'] and item['source_block_id'] in id_map:
                    item['source_block_id'] = id_map[item['source_block_id']]

    # Update block_ids in tables/charts
    for key in ['tables', 'charts']:
        if key in data and data[key]:
            for item in data[key]:
                if 'block_ids' in item and item['block_ids']:
                    item['block_ids'] = [get_new_id(bid) for bid in item['block_ids'] if bid in id_map]

    return data


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    logger.info("Starting Annual Report Parser API")
    logger.info(f"Storage directory: {settings.report_storage_dir}")
    logger.info(f"Gemini model: {settings.gemini_model_id}")
    logger.info(f"Max file size: {settings.max_file_size_mb}MB")
    logger.info(f"Database: {settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}")

    # Verify database connection
    try:
        async with engine.begin() as conn:
            logger.info("Database connection verified")
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        raise

    yield

    logger.info("Shutting down Annual Report Parser API")
    await engine.dispose()


# Initialize FastAPI app
app = FastAPI(
    title="Annual Report Parser API",
    description="Parse annual report PDFs into structured data using Google Gemini and PostgreSQL",
    version="2.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://aldar-api.intellasol.com",
        "https://aldar.intellasol.com"
    ],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Endpoints
# ============================================================================


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)) -> dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Health status including database connectivity
    """
    try:
        # Test database connection
        await db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "disconnected"

    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "annual-report-parser",
        "database": db_status,
    }


@app.post("/reports", response_model=ReportUploadResponse)
async def upload_report(
    file: UploadFile = File(...),
    document_type: str = Query(default="annual_report", regex="^(annual_report|rating_report|debt_presentation|earnings_transcript|financial_statement|investor_presentation)$"),
    db: AsyncSession = Depends(get_db)
) -> ReportUploadResponse:
    """
    Upload and process an annual report PDF.

    Steps:
    1. Validate file is PDF
    2. Generate report_id
    3. Save PDF to storage
    4. Upload to Gemini and extract data
    5. Validate response against Pydantic models
    6. Save to PostgreSQL database
    7. Return summary response

    Args:
        file: Uploaded PDF file
        db: Database session

    Returns:
        Upload response with report ID and summary

    Raises:
        HTTPException: If validation or processing fails
    """
    # Validate file type
    if not file.content_type == "application/pdf":
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.content_type}. Only PDF files are supported.",
        )

    # Generate unique report ID
    report_id = str(uuid4())
    logger.info(f"Processing new report: {report_id}, filename: {file.filename}")

    repo = ReportRepository(db)

    try:
        # Read file content
        file_content = await file.read()

        # Validate file size
        file_size_mb = len(file_content) / (1024 * 1024)
        if file_size_mb > settings.max_file_size_mb:
            raise HTTPException(
                status_code=413,
                detail=f"File too large: {file_size_mb:.2f}MB. Maximum allowed: {settings.max_file_size_mb}MB",
            )

        logger.info(f"File size: {file_size_mb:.2f}MB")

        # Save PDF to storage
        pdf_path = save_pdf(report_id, file_content)

        # Process with Gemini
        logger.info(f"Starting Gemini processing for report {report_id} (type: {document_type})")
        extracted_data = await process_annual_report(pdf_path, report_id, document_type)

        # Log extracted data structure for debugging
        logger.info(f"Gemini extraction complete. Top-level keys: {list(extracted_data.keys()) if isinstance(extracted_data, dict) else 'NOT A DICT'}")
        if isinstance(extracted_data, dict):
            # Log which keys have None values
            none_keys = [k for k, v in extracted_data.items() if v is None]
            if none_keys:
                logger.warning(f"Keys with None values: {none_keys}")
            # Log array field lengths
            for key in ['pages', 'sections', 'kpis', 'tables', 'charts', 'narratives', 'risks', 'strategies', 'entities']:
                if key in extracted_data:
                    val = extracted_data[key]
                    logger.info(f"  {key}: {len(val) if val else 'None or empty'}")

        # Regenerate all IDs to ensure global uniqueness (Gemini uses simple IDs like 'kpi_1')
        logger.info(f"Regenerating IDs to ensure uniqueness for report {report_id}")
        extracted_data = regenerate_ids(extracted_data)

        # Add document metadata
        if "document" not in extracted_data or extracted_data["document"] is None:
            extracted_data["document"] = {}

        extracted_data["document"]["id"] = report_id
        extracted_data["document"]["source_file"] = file.filename or "unknown.pdf"
        extracted_data["document"]["processed_at"] = datetime.utcnow().isoformat()

        # Validate against Pydantic model (use extended models for rating reports, debt presentations, investor presentations, and transcripts)
        try:
            logger.info(f"Starting Pydantic validation for {document_type}")
            if document_type == "rating_report":
                report = AnnualReportExtended.model_validate(extracted_data)
            elif document_type == "debt_presentation":
                report = DebtPresentationExtended.model_validate(extracted_data)
            elif document_type == "investor_presentation":
                investor_data = InvestorPresentationExtended.model_validate(extracted_data)
                # Handle investor presentation separately - it has specific data structure
                from app.database.investor_repository import InvestorPresentationRepository

                # First create the basic report record
                basic_report = await repo.create_basic_report(
                    report_id=report_id,
                    company_name=investor_data.document.company_name,
                    title=investor_data.investor_presentation.presentation_title if investor_data.investor_presentation else None,
                    fiscal_year=investor_data.document.fiscal_year,
                    source_file_path=str(pdf_path),
                    document_type=document_type,
                    raw_extraction=extracted_data
                )

                # Then save investor presentation-specific data
                investor_repo = InvestorPresentationRepository(db)
                await investor_repo.save_investor_presentation_data(report_id, investor_data)

                # Build investor presentation response
                kpi_count = len(investor_data.investor_kpis)
                segment_count = len(investor_data.investor_segments)
                guidance_count = len(investor_data.investor_guidance)
                project_count = len(investor_data.investor_pipeline_projects)
                table_count = len(investor_data.investor_tables)
                highlight_count = len(investor_data.investor_highlights)

                # Check if Gemini returned incomplete data
                has_incomplete_data = kpi_count == 0 or segment_count == 0

                status = "processed"
                if has_incomplete_data:
                    status = "processed_with_warnings"
                    logger.warning(f"⚠️  Gemini extraction incomplete for report {report_id}: "
                                 f"KPIs={kpi_count}, Segments={segment_count}, Tables={table_count}, "
                                 f"Guidance={guidance_count}, Projects={project_count}, Highlights={highlight_count}")

                message = f"Successfully extracted investor presentation with " \
                         f"{kpi_count} KPIs, {segment_count} segments, " \
                         f"{guidance_count} guidance items, {project_count} pipeline projects"

                if has_incomplete_data:
                    message += " ⚠️ WARNING: Gemini returned incomplete data (0 KPIs or segments). The AI may have struggled to extract detailed metrics from this PDF. Try re-uploading or use a different presentation format."

                response = ReportUploadResponse(
                    report_id=report_id,
                    company_name=investor_data.document.company_name,
                    fiscal_year=investor_data.document.fiscal_year,
                    status=status,
                    message=message,
                    sections_count=0,
                    kpis_count=kpi_count,
                    tables_count=table_count,
                )

                return response
            elif document_type == "earnings_transcript":
                # Log the raw extracted data to debug
                logger.info(f"Raw extracted data from Gemini: {json.dumps(extracted_data, indent=2, default=str)}")
                transcript_data = EarningsTranscriptFull.model_validate(extracted_data)
                # Handle transcript separately - it doesn't use the standard report structure
                from app.database.transcript_repository import TranscriptRepository

                # First create the basic report record
                basic_report = await repo.create_basic_report(
                    report_id=report_id,
                    company_name=transcript_data.core.company_name,
                    title=transcript_data.core.event_title,
                    fiscal_year=None,
                    source_file_path=str(pdf_path),
                    document_type=document_type,
                    raw_extraction=extracted_data
                )

                # Then save transcript-specific data
                transcript_repo = TranscriptRepository(db)
                await transcript_repo.save_transcript(report_id, transcript_data)

                # Build transcript response
                response = ReportUploadResponse(
                    report_id=report_id,
                    company_name=transcript_data.core.company_name,
                    fiscal_year=None,
                    status="processed",
                    message=f"Successfully extracted {len(transcript_data.speakers)} speakers, "
                    f"{len(transcript_data.statements)} statements, {len(transcript_data.qa_pairs)} Q&A pairs, "
                    f"{len(transcript_data.topics)} topics, {len(transcript_data.guidance)} guidance items",
                    sections_count=0,
                    kpis_count=len(transcript_data.metrics),
                    tables_count=0,
                )

                return response
            else:
                report = AnnualReport.model_validate(extracted_data)
            logger.info(f"Pydantic validation successful for {document_type}")
        except Exception as e:
            logger.error(f"Validation error for report {report_id}: {type(e).__name__}: {e}")
            # Log detailed validation errors if it's a Pydantic ValidationError
            if hasattr(e, 'errors'):
                logger.error(f"Detailed validation errors: {json.dumps(e.errors(), indent=2, default=str)}")
            raise HTTPException(
                status_code=422,
                detail=f"Failed to validate extracted data: {str(e)}",
            )

        # Save to database (for non-transcript document types)
        source_file_path = str(pdf_path)
        logger.info(f"Starting database save for report {report_id} (type: {document_type})")
        await repo.create_report(report, source_file_path, document_type)
        logger.info(f"Database save complete for report {report_id}")

        # Build response
        response = ReportUploadResponse(
            report_id=report_id,
            company_name=report.document.company_name,
            fiscal_year=report.document.fiscal_year,
            status="processed",
            message=f"Successfully extracted {len(report.sections)} sections, "
            f"{len(report.kpis)} KPIs, {len(report.tables)} tables, "
            f"{len(report.charts)} charts, {len(report.narratives)} narratives, "
            f"{len(report.risks)} risks, {len(report.strategies)} strategies",
            sections_count=len(report.sections),
            kpis_count=len(report.kpis),
            tables_count=len(report.tables),
            charts_count=len(report.charts),
            narratives_count=len(report.narratives),
            risks_count=len(report.risks),
            strategies_count=len(report.strategies),
        )

        logger.info(f"Successfully processed report {report_id}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process report {report_id}: {type(e).__name__}: {e}", exc_info=True)
        logger.error(f"Error occurred at document_type={document_type}")
        # Rollback transaction to prevent partial inserts
        try:
            await db.rollback()
        except Exception as rollback_error:
            logger.error(f"Failed to rollback transaction: {rollback_error}")
        
        # Try to mark report as failed in database (if it was created)
        try:
            await repo.mark_report_failed(UUID(report_id), str(e))
            await db.commit()
        except Exception as mark_error:
            logger.error(f"Failed to mark report as failed: {mark_error}")
            try:
                await db.rollback()
            except Exception:
                pass
        
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process report: {str(e)}",
        )


@app.get("/reports")
async def list_reports(
    company: str | None = Query(None, description="Filter by company name"),
    year: int | None = Query(None, description="Filter by fiscal year"),
    document_type: str | None = Query(None, description="Filter by document type (annual_report, rating_report, etc.)"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    """
    List all reports with optional filters.

    Args:
        company: Filter by company name (partial match)
        year: Filter by fiscal year
        document_type: Filter by document type
        limit: Maximum number of results (1-100)
        offset: Pagination offset
        db: Database session

    Returns:
        List of reports with metadata
    """
    repo = ReportRepository(db)
    reports = await repo.list_reports(
        company_name=company,
        fiscal_year=year,
        document_type=document_type,
        limit=limit,
        offset=offset
    )

    return {
        "count": len(reports),
        "limit": limit,
        "offset": offset,
        "reports": [
            {
                "report_id": str(report.id),
                "title": report.title,
                "company": {"name": report.company.name, "id": str(report.company.id)} if report.company else None,
                "company_name": report.company.name if report.company else None,
                "fiscal_year": report.fiscal_year,
                "report_type": report.report_type,
                "document_type": report.document_type,
                "currency_primary": report.currency_primary,
                "total_pages": report.total_pages,
                "processing_status": report.processing_status,
                "processed_at": report.processed_at.isoformat() if report.processed_at else None,
            }
            for report in reports
        ]
    }


@app.get("/reports/{report_id}")
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    """
    Get full structured data for a report.

    Args:
        report_id: Unique identifier for the report
        db: Database session

    Returns:
        Complete report data from database

    Raises:
        HTTPException: If report not found
    """
    repo = ReportRepository(db)

    try:
        report_uuid = UUID(report_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid report ID format: {report_id}"
        )

    report = await repo.get_report(report_uuid)

    if not report:
        raise HTTPException(
            status_code=404,
            detail=f"Report {report_id} not found",
        )

    # Return the raw_extraction which contains the full AnnualReport data
    return report.raw_extraction


@app.delete("/reports/{report_id}")
async def delete_report(
    report_id: str,
    db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    """
    Delete a report and all associated data.

    Args:
        report_id: Unique identifier for the report
        db: Database session

    Returns:
        Success message

    Raises:
        HTTPException: If report not found or invalid ID
    """
    repo = ReportRepository(db)

    try:
        report_uuid = UUID(report_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid report ID format: {report_id}"
        )

    deleted = await repo.delete_report(report_uuid)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Report {report_id} not found",
        )

    await db.commit()
    logger.info(f"Successfully deleted report {report_id}")

    return {
        "message": "Report deleted successfully",
        "report_id": report_id
    }


@app.get("/kpis/search")
async def search_kpis(
    name: str = Query(..., description="KPI name to search for"),
    min_value: float | None = Query(None, description="Minimum value filter"),
    max_value: float | None = Query(None, description="Maximum value filter"),
    limit: int = Query(100, ge=1, le=500, description="Maximum results"),
    db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    """
    Search KPIs across all reports.

    Args:
        name: KPI name to search for (case-insensitive partial match)
        min_value: Minimum value filter
        max_value: Maximum value filter
        limit: Maximum number of results
        db: Database session

    Returns:
        Matching KPIs with report information
    """
    repo = ReportRepository(db)
    kpis = await repo.search_kpis(
        kpi_name=name,
        min_value=min_value,
        max_value=max_value,
        limit=limit
    )

    return {
        "count": len(kpis),
        "query": {
            "name": name,
            "min_value": min_value,
            "max_value": max_value,
        },
        "kpis": [
            {
                "id": kpi.id,
                "name": kpi.name,
                "original_label": kpi.original_label,
                "value_numeric": kpi.value_numeric,
                "value_text": kpi.value_text,
                "unit": kpi.unit,
                "currency": kpi.currency,
                "fiscal_year": kpi.fiscal_year,
                "period": kpi.period,
                "report_id": str(kpi.report_id),
            }
            for kpi in kpis
        ]
    }


# ============================================================================
# Earnings Transcript Endpoints
# ============================================================================


@app.get("/reports/{report_id}/earnings-transcript")
async def get_earnings_transcript(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get earnings transcript data for a report.

    Returns the earnings transcript record if it exists for this report.

    Args:
        report_id: UUID of the report
        db: Database session (injected)

    Returns:
        Earnings transcript object or 404 if not found

    Raises:
        404: No earnings transcript found for this report
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript

    logger.info(f"GET /reports/{report_id}/earnings-transcript - Looking up transcript")

    try:
        result = await db.execute(
            select(EarningsTranscript).where(
                EarningsTranscript.report_id == report_id
            )
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            logger.warning(f"No transcript found for report {report_id}")
            raise HTTPException(
                status_code=404,
                detail=f"No earnings transcript found for report {report_id}"
            )

        logger.info(f"Found transcript {transcript.id} for report {report_id}")

        return {
            "id": str(transcript.id),
            "report_id": str(transcript.report_id),
            "call_title": transcript.event_title,
            "call_date": transcript.event_date.isoformat() if transcript.event_date else None,
            "fiscal_period": transcript.fiscal_period,
            "call_type": transcript.event_type,
            "duration_minutes": transcript.call_duration_minutes,
            "created_at": transcript.created_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving earnings transcript for report {report_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve earnings transcript: {str(e)}")


@app.get("/reports/{report_id}/transcript-speakers")
async def get_transcript_speakers(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all speakers for an earnings transcript.

    Returns list of speakers with their roles, organizations, and participation stats.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptSpeaker

    try:
        # First get the transcript ID
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get speakers
        result = await db.execute(
            select(TranscriptSpeaker)
            .where(TranscriptSpeaker.transcript_id == transcript.id)
            .order_by(TranscriptSpeaker.statement_count.desc())
        )
        speakers = result.scalars().all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "speakers": [
                {
                    "id": str(speaker.id),
                    "speaker_name": speaker.speaker_name,
                    "speaker_role": speaker.speaker_role,
                    "title": speaker.title,
                    "organization": speaker.organization,
                    "statement_count": speaker.statement_count,
                    "word_count": speaker.word_count,
                }
                for speaker in speakers
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving speakers: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{report_id}/transcript-statements")
async def get_transcript_statements(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all statements/turns in the earnings transcript.

    Returns statements in sequence order with speaker attribution.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptStatement, TranscriptSpeaker

    try:
        # Get transcript
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get statements with speaker info
        result = await db.execute(
            select(TranscriptStatement, TranscriptSpeaker)
            .join(TranscriptSpeaker, TranscriptStatement.speaker_id == TranscriptSpeaker.id)
            .where(TranscriptStatement.transcript_id == transcript.id)
            .order_by(TranscriptStatement.sequence_number)
        )
        rows = result.all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "statements": [
                {
                    "id": str(statement.id),
                    "statement_type": statement.statement_type,
                    "sequence_number": statement.sequence_number,
                    "text_content": statement.text_content,
                    "page_number": statement.page_number,
                    "topics_mentioned": statement.topics_mentioned,
                    "sentiment": statement.sentiment,
                    "speaker": {
                        "id": str(speaker.id),
                        "name": speaker.speaker_name,
                        "role": speaker.speaker_role,
                        "title": speaker.title,
                        "organization": speaker.organization,
                    },
                }
                for statement, speaker in rows
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving statements: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{report_id}/transcript-qa-pairs")
async def get_transcript_qa_pairs(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all Q&A pairs from the earnings transcript.

    Returns matched questions and answers with analyst attribution.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptQAPair

    try:
        # Get transcript
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get Q&A pairs
        result = await db.execute(
            select(TranscriptQAPair)
            .where(TranscriptQAPair.transcript_id == transcript.id)
        )
        qa_pairs = result.scalars().all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "qa_pairs": [
                {
                    "id": str(qa.id),
                    "analyst_name": qa.analyst_name,
                    "analyst_firm": qa.analyst_firm,
                    "topic": qa.topic,
                    "question_summary": qa.question_summary,
                    "answer_summary": qa.answer_summary,
                    "is_follow_up": qa.is_follow_up,
                }
                for qa in qa_pairs
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving Q&A pairs: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{report_id}/transcript-topics")
async def get_transcript_topics(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all topics discussed in the earnings transcript.

    Returns topics with categories and mention counts.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptTopic

    try:
        # Get transcript
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get topics
        result = await db.execute(
            select(TranscriptTopic)
            .where(TranscriptTopic.transcript_id == transcript.id)
            .order_by(TranscriptTopic.mention_count.desc())
        )
        topics = result.scalars().all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "topics": [
                {
                    "id": str(topic.id),
                    "topic_name": topic.topic_name,
                    "topic_category": topic.topic_category,
                    "mention_count": topic.mention_count,
                    "summary_text": topic.summary_text,
                }
                for topic in topics
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving topics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{report_id}/transcript-guidance")
async def get_transcript_guidance(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all guidance statements from the earnings transcript.

    Returns forward-looking guidance with metrics and periods.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptGuidance

    try:
        # Get transcript
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get guidance
        result = await db.execute(
            select(TranscriptGuidance)
            .where(TranscriptGuidance.transcript_id == transcript.id)
        )
        guidance = result.scalars().all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "guidance": [
                {
                    "id": str(g.id),
                    "guidance_type": g.guidance_type,
                    "metric_name": g.metric_name,
                    "period_label": g.period_label,
                    "value_low": g.value_low,
                    "value_high": g.value_high,
                    "value_text": g.value_text,
                    "is_reaffirmed": g.is_reaffirmed,
                    "is_new": g.is_new,
                    "page_number": g.page_number,
                }
                for g in guidance
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving guidance: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{report_id}/transcript-deals")
async def get_transcript_deals(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all deals discussed in the earnings transcript.

    Returns M&A, JVs, and partnerships mentioned.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptDeal

    try:
        # Get transcript
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get deals
        result = await db.execute(
            select(TranscriptDeal)
            .where(TranscriptDeal.transcript_id == transcript.id)
        )
        deals = result.scalars().all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "deals": [
                {
                    "id": str(deal.id),
                    "deal_name": deal.deal_name,
                    "deal_type": deal.deal_type,
                    "counterparty": deal.counterparty,
                    "deal_value": deal.deal_value,
                    "deal_value_text": deal.deal_value_text,
                    "ownership_stake": deal.ownership_stake,
                    "sector": deal.sector,
                    "status": deal.status,
                    "expected_close": deal.expected_close.isoformat() if deal.expected_close else None,
                    "key_terms_summary": deal.key_terms_summary,
                    "page_number": deal.page_number,
                }
                for deal in deals
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving deals: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reports/{report_id}/transcript-metrics")
async def get_transcript_metrics(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get all metrics mentioned in the earnings transcript.

    Returns specific numbers and financial metrics with context.
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsTranscript, TranscriptMetric

    try:
        # Get transcript
        result = await db.execute(
            select(EarningsTranscript).where(EarningsTranscript.report_id == report_id)
        )
        transcript = result.scalar_one_or_none()

        if not transcript:
            raise HTTPException(status_code=404, detail="Transcript not found")

        # Get metrics
        result = await db.execute(
            select(TranscriptMetric)
            .where(TranscriptMetric.transcript_id == transcript.id)
        )
        metrics = result.scalars().all()

        return {
            "report_id": str(report_id),
            "transcript_id": str(transcript.id),
            "metrics": [
                {
                    "id": str(metric.id),
                    "metric_name": metric.metric_name,
                    "metric_value": metric.metric_value,
                    "metric_text": metric.metric_text,
                    "context": metric.context,
                    "page_number": metric.page_number,
                }
                for metric in metrics
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving metrics: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Investor Presentation Endpoints
# ============================================================================

@app.get("/reports/{report_id}/investor-presentation")
async def get_investor_presentation(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get investor presentation core data for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorPresentation

    result = await db.execute(
        select(InvestorPresentation).where(InvestorPresentation.report_id == report_id)
    )
    presentation = result.scalar_one_or_none()

    if not presentation:
        raise HTTPException(status_code=404, detail="Investor presentation not found")

    return {
        "id": str(presentation.id),
        "report_id": str(presentation.report_id),
        "presentation_title": presentation.presentation_title,
        "presentation_date": presentation.presentation_date.isoformat() if presentation.presentation_date else None,
        "fiscal_period": presentation.fiscal_period,
        "company_overview": presentation.company_overview,
        "investment_highlights": presentation.investment_highlights,
        "currency_primary": presentation.currency_primary,
        "revenue_current": float(presentation.revenue_current) if presentation.revenue_current else None,
        "revenue_unit": presentation.revenue_unit,
        "net_income_current": float(presentation.net_income_current) if presentation.net_income_current else None,
        "net_income_unit": presentation.net_income_unit,
        "created_at": presentation.created_at.isoformat() if presentation.created_at else None,
    }


@app.get("/reports/{report_id}/investor-kpis")
async def get_investor_kpis(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get investor KPIs for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorKPI

    result = await db.execute(
        select(InvestorKPI).where(InvestorKPI.report_id == report_id)
    )
    kpis = result.scalars().all()

    return [
        {
            "id": str(kpi.id),
            "kpi_name": kpi.kpi_name,
            "kpi_category": kpi.kpi_category,
            "kpi_value": kpi.kpi_value,
            "kpi_unit": kpi.kpi_unit,
            "previous_value": kpi.previous_value,
            "change_percent": float(kpi.change_percent) if kpi.change_percent else None,
            "trend": kpi.trend,
            "description": kpi.description,
            "time_period": kpi.time_period,
            "page_number": kpi.page_number,
        }
        for kpi in kpis
    ]


@app.get("/reports/{report_id}/investor-segments")
async def get_investor_segments(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get investor segments for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorSegment

    result = await db.execute(
        select(InvestorSegment).where(InvestorSegment.report_id == report_id)
    )
    segments = result.scalars().all()

    return [
        {
            "id": str(seg.id),
            "segment_name": seg.segment_name,
            "segment_description": seg.segment_description,
            "revenue": float(seg.revenue) if seg.revenue else None,
            "revenue_unit": seg.revenue_unit,
            "revenue_growth_percent": float(seg.revenue_growth_percent) if seg.revenue_growth_percent else None,
            "operating_profit": float(seg.operating_profit) if seg.operating_profit else None,
            "operating_profit_unit": seg.operating_profit_unit,
            "operating_margin_percent": float(seg.operating_margin_percent) if seg.operating_margin_percent else None,
            "page_number": seg.page_number,
        }
        for seg in segments
    ]


@app.get("/reports/{report_id}/investor-guidance")
async def get_investor_guidance(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get investor guidance for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorGuidance

    result = await db.execute(
        select(InvestorGuidance).where(InvestorGuidance.report_id == report_id)
    )
    guidance = result.scalars().all()

    return [
        {
            "id": str(g.id),
            "guidance_type": g.guidance_type,
            "metric_name": g.metric_name,
            "guidance_value": g.guidance_value,
            "guidance_range_low": g.guidance_range_low,
            "guidance_range_high": g.guidance_range_high,
            "unit": g.unit,
            "time_period": g.time_period,
            "is_new": g.is_new,
            "is_reaffirmed": g.is_reaffirmed,
            "page_number": g.page_number,
        }
        for g in guidance
    ]


@app.get("/reports/{report_id}/investor-pipeline-projects")
async def get_investor_pipeline_projects(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get investor pipeline projects for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorPipelineProject

    result = await db.execute(
        select(InvestorPipelineProject).where(InvestorPipelineProject.report_id == report_id)
    )
    projects = result.scalars().all()

    return [
        {
            "id": str(p.id),
            "project_name": p.project_name,
            "project_type": p.project_type,
            "segment": p.segment,
            "location": p.location,
            "description": p.description,
            "total_investment": float(p.total_investment) if p.total_investment else None,
            "investment_unit": p.investment_unit,
            "status": p.status,
            "expected_completion": p.expected_completion.isoformat() if p.expected_completion else None,
            "page_number": p.page_number,
        }
        for p in projects
    ]


@app.get("/reports/{report_id}/investor-highlights")
async def get_investor_highlights(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get investor highlights for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorHighlight

    result = await db.execute(
        select(InvestorHighlight).where(InvestorHighlight.report_id == report_id)
    )
    highlights = result.scalars().all()

    return [
        {
            "id": str(h.id),
            "category": h.category,
            "highlight_type": h.highlight_type,
            "title": h.title,
            "description": h.description,
            "metric_value": h.metric_value,
            "metric_unit": h.metric_unit,
            "page_number": h.page_number,
        }
        for h in highlights
    ]


@app.get("/reports/{report_id}/investor-tables")
async def get_investor_tables(report_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get investor tables for a report."""
    from sqlalchemy import select
    from app.database.investor_models import InvestorTable

    result = await db.execute(
        select(InvestorTable).where(InvestorTable.report_id == report_id)
    )
    tables = result.scalars().all()

    return [
        {
            "id": str(t.id),
            "table_title": t.table_title,
            "table_category": t.table_category,
            "headers": t.headers,
            "rows": t.rows,
            "notes": t.notes,
            "page_number": t.page_number,
        }
        for t in tables
    ]


@app.get("/reports/{report_id}/{resource}")
async def get_report_resource(
    report_id: str,
    resource: str,
    db: AsyncSession = Depends(get_db)
) -> dict[str, Any]:
    """
    Get a specific resource from a report.

    Valid resources: sections, kpis, tables, charts, narratives, risks, strategies, entities

    Args:
        report_id: Unique identifier for the report
        resource: Resource type to retrieve
        db: Database session

    Returns:
        Dictionary containing the requested resource

    Raises:
        HTTPException: If report not found or invalid resource
    """
    valid_resources = {
        "sections",
        "kpis",
        "tables",
        "charts",
        "narratives",
        "risks",
        "strategies",
        "entities",
    }

    if resource not in valid_resources:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid resource: {resource}. Valid resources: {', '.join(valid_resources)}",
        )

    repo = ReportRepository(db)

    try:
        report_uuid = UUID(report_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid report ID format: {report_id}"
        )

    # Check if report exists
    if not await repo.report_exists(report_uuid):
        raise HTTPException(
            status_code=404,
            detail=f"Report {report_id} not found",
        )

    # Get specific resource from database
    resource_method = {
        "sections": repo.get_report_sections,
        "kpis": repo.get_report_kpis,
        "tables": repo.get_report_tables,
        "charts": repo.get_report_charts,
        "narratives": repo.get_report_narratives,
        "risks": repo.get_report_risks,
        "strategies": repo.get_report_strategies,
        "entities": repo.get_report_entities,
    }

    try:
        resource_data = await resource_method[resource](report_uuid)

        # Convert SQLAlchemy models to dicts
        if resource == "entities":
            # Group entities by type
            result = {
                "segments": [],
                "geographies": [],
                "partners": []
            }
            for entity in resource_data:
                entity_dict = {
                    "id": entity.id,
                    "name": entity.name
                }
                if entity.entity_type == "segment":
                    result["segments"].append(entity_dict)
                elif entity.entity_type == "geography":
                    result["geographies"].append(entity_dict)
                elif entity.entity_type == "partner":
                    result["partners"].append(entity_dict)
            data = result
        elif resource == "tables":
            data = [
                {
                    "id": item.id,
                    "title": item.title,
                    "section_id": item.section_id,
                    "page_number": item.page_number,
                    **item.table_data
                }
                for item in resource_data
            ]
        elif resource == "charts":
            data = [
                {
                    "id": item.id,
                    "title": item.title,
                    "chart_type": item.chart_type,
                    "section_id": item.section_id,
                    "page_number": item.page_number,
                    "series": item.chart_data.get("series", [])
                }
                for item in resource_data
            ]
        else:
            # For other resources, convert to dict directly
            data = [
                {
                    k: v for k, v in item.__dict__.items()
                    if not k.startswith("_")
                }
                for item in resource_data
            ]

        return {
            "report_id": report_id,
            "resource": resource,
            "data": data,
        }
    except Exception as e:
        logger.error(f"Failed to load resource {resource} for report {report_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load resource: {str(e)}",
        )


# ============================================================================
# Earnings Call Insights Endpoints
# ============================================================================


@app.post("/earnings-transcripts/{transcript_id}/generate-insights")
async def generate_earnings_insights(
    transcript_id: UUID,
    force: bool = Query(False, description="Force regeneration even if insights exist"),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate interpretive insights for an earnings call transcript.

    This endpoint analyzes the parsed transcript data and generates:
    - Call flow summary and overall tone
    - Management and analyst emotional signals
    - Key takeaways for investors
    - Unresolved questions and commitments
    - Pressure points and avoided topics

    Args:
        transcript_id: UUID of the earnings transcript
        force: If True, regenerate insights even if they already exist
        db: Database session (injected)

    Returns:
        Generated insights object

    Raises:
        404: Transcript not found
        500: Gemini API error or validation failure
    """
    from app.services.earnings_insights_service import generate_earnings_call_insights

    try:
        insights = await generate_earnings_call_insights(
            transcript_id=transcript_id,
            db=db,
            force=force
        )
        return insights
    except ValueError as e:
        logger.error(f"Validation error generating insights: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        logger.error(f"Runtime error generating insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error generating insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")


@app.get("/earnings-transcripts/{transcript_id}/insights")
async def get_earnings_insights(
    transcript_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve earnings call insights for a transcript.

    Returns cached insights if available. If insights don't exist,
    returns 404. Use POST endpoint to generate insights.

    Args:
        transcript_id: UUID of the earnings transcript
        db: Database session (injected)

    Returns:
        Cached insights object or 404 if not found

    Raises:
        404: Insights not found for this transcript
    """
    from sqlalchemy import select
    from app.database.transcript_models import EarningsCallInsight
    from app.earnings_insights_models import EarningsCallInsights

    try:
        result = await db.execute(
            select(EarningsCallInsight).where(
                EarningsCallInsight.transcript_id == transcript_id
            )
        )
        insights_db = result.scalar_one_or_none()

        if not insights_db:
            raise HTTPException(
                status_code=404,
                detail=f"No insights found for transcript {transcript_id}. Use POST endpoint to generate."
            )

        # Convert to Pydantic model
        insights = EarningsCallInsights(
            call_flow_summary=insights_db.call_flow_summary,
            overall_tone=insights_db.overall_tone,
            management_emotion=insights_db.management_emotion,
            analyst_emotion=insights_db.analyst_emotion,
            key_takeaways=insights_db.key_takeaways or [],
            unresolved_questions=insights_db.unresolved_questions or [],
            commitments_made=insights_db.commitments_made or [],
            follow_up_items=insights_db.follow_up_items or [],
            pressure_points=insights_db.pressure_points or [],
            avoided_topics=insights_db.avoided_topics or [],
        )

        return insights

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving insights: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retrieve insights: {str(e)}")


# ============================================================================
# Investor Presentation Generation
# ============================================================================


@app.post("/companies/{company_id}/generate-presentation")
async def generate_company_presentation(
    company_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Generate a comprehensive investor presentation for a company.

    This endpoint aggregates data from multiple sources:
    - Investor presentations (KPIs, segments, guidance, pipeline)
    - Debt presentations (instruments, maturity, liquidity)
    - Rating reports (ratings, drivers, ESG)
    - Earnings transcripts (insights, commitments)

    Args:
        company_id: UUID of the company
        db: Database session (injected)

    Returns:
        Markdown-formatted investor presentation

    Raises:
        404: Company not found or no data available
        500: Generation error
    """
    from app.services.presentation_generator import generate_investor_presentation

    logger.info(f"POST /companies/{company_id}/generate-presentation")

    try:
        presentation_markdown = await generate_investor_presentation(
            db=db,
            company_id=company_id,
        )

        return {
            "company_id": str(company_id),
            "presentation": presentation_markdown,
            "format": "markdown",
        }

    except ValueError as e:
        logger.error(f"Validation error generating presentation: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error generating presentation: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate presentation: {str(e)}"
        )


# ============================================================================
# Chat Endpoints (RAG-based Q&A)
# ============================================================================


@app.post("/chat/sessions", tags=["Chat"])
async def create_chat_session(
    company_id: UUID = Query(..., description="Company ID to chat about"),
    title: str | None = Query(None, description="Optional session title"),
    db: AsyncSession = Depends(get_db),
):
    """Create a new chat session for a company."""
    from app.database.chat_repository import ChatRepository

    # Verify company exists
    result = await db.execute(text("SELECT id, name FROM companies WHERE id = :id"), {"id": company_id})
    company = result.fetchone()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    chat_repo = ChatRepository(db)
    session = await chat_repo.create_session(company_id=company_id, title=title)

    return {
        "session_id": str(session.id),
        "company_id": str(company_id),
        "company_name": company.name,
        "title": session.title,
        "created_at": session.created_at.isoformat(),
    }


@app.get("/chat/sessions/{session_id}", tags=["Chat"])
async def get_chat_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get a chat session with its messages."""
    from app.database.chat_repository import ChatRepository

    chat_repo = ChatRepository(db)
    session = await chat_repo.get_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    messages = await chat_repo.get_session_messages(session_id)

    return {
        "session_id": str(session.id),
        "company_id": str(session.company_id),
        "title": session.title,
        "created_at": session.created_at.isoformat(),
        "updated_at": session.updated_at.isoformat(),
        "messages": [
            {
                "id": str(msg.id),
                "role": msg.role,
                "content": msg.content,
                "sources": msg.sources,
                "created_at": msg.created_at.isoformat(),
            }
            for msg in messages
        ],
    }


@app.delete("/chat/sessions/{session_id}", tags=["Chat"])
async def delete_chat_session(
    session_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Delete a chat session and all its messages."""
    from app.database.chat_repository import ChatRepository

    chat_repo = ChatRepository(db)
    deleted = await chat_repo.delete_session(session_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Chat session not found")

    return {"message": "Chat session deleted successfully"}


@app.get("/companies/{company_id}/chat/sessions", tags=["Chat"])
async def list_company_chat_sessions(
    company_id: UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List all chat sessions for a company."""
    from app.database.chat_repository import ChatRepository

    chat_repo = ChatRepository(db)
    sessions = await chat_repo.get_company_sessions(company_id, limit=limit, offset=offset)

    return {
        "company_id": str(company_id),
        "sessions": [
            {
                "session_id": str(s.id),
                "title": s.title,
                "created_at": s.created_at.isoformat(),
                "updated_at": s.updated_at.isoformat(),
            }
            for s in sessions
        ],
        "count": len(sessions),
    }


@app.post("/chat/sessions/{session_id}/query", tags=["Chat"])
async def chat_query(
    session_id: UUID,
    question: str = Query(..., description="Question to ask about the company"),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a question to the chat session and get a response.

    The system will:
    1. Route your query (structured data vs narrative search)
    2. Retrieve relevant context from documents
    3. Generate a response based on the context
    """
    from app.database.chat_repository import ChatRepository
    from app.services.chat_service import ChatService

    chat_repo = ChatRepository(db)
    session = await chat_repo.get_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    chat_service = ChatService(db)
    result = await chat_service.chat(
        session_id=session_id,
        company_id=session.company_id,
        question=question,
    )

    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["response"])

    return {
        "session_id": str(session_id),
        "question": question,
        "response": result["response"],
        "sources": result.get("sources", []),
        "query_category": result.get("query_category"),
    }


@app.post("/companies/{company_id}/chat/quick", tags=["Chat"])
async def quick_chat_query(
    company_id: UUID,
    question: str = Query(..., description="Question to ask about the company"),
    db: AsyncSession = Depends(get_db),
):
    """
    Quick one-off query without session management.

    Use this for simple queries that don't need conversation history.
    """
    from app.services.chat_service import ChatService

    chat_service = ChatService(db)
    result = await chat_service.quick_query(
        company_id=company_id,
        question=question,
    )

    if result.get("error"):
        raise HTTPException(status_code=400, detail=result["response"])

    return {
        "company_id": str(company_id),
        "question": question,
        "response": result["response"],
        "sources": result.get("sources", []),
        "query_category": result.get("query_category"),
    }


# ============================================================================
# Embedding Endpoints
# ============================================================================


@app.post("/reports/{report_id}/embed", tags=["Embeddings"])
async def embed_report(
    report_id: UUID,
    force: bool = Query(False, description="Force re-embedding even if already done"),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate embeddings for a report's content.

    This creates vector embeddings for narratives, risks, strategies, KPIs,
    and other content that can be used for semantic search in chat.
    """
    from app.database.chat_repository import EmbeddingRepository
    from app.services.embedding_service import embed_report as do_embed_report

    # Get report with raw_extraction
    result = await db.execute(
        text("""
            SELECT r.id, r.company_id, r.raw_extraction, r.embedding_status, c.name as company_name
            FROM reports r
            JOIN companies c ON r.company_id = c.id
            WHERE r.id = :report_id
        """),
        {"report_id": report_id}
    )
    row = result.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="Report not found")

    if row.embedding_status == "completed" and not force:
        return {
            "report_id": str(report_id),
            "status": "already_embedded",
            "message": "Report already has embeddings. Use force=true to re-embed.",
        }

    if not row.raw_extraction:
        raise HTTPException(status_code=400, detail="Report has no extracted data to embed")

    embedding_repo = EmbeddingRepository(db)

    try:
        # Update status to processing
        await embedding_repo.update_report_embedding_status(report_id, "processing")

        # Delete existing chunks if re-embedding
        if force:
            await embedding_repo.delete_report_chunks(report_id)

        # Generate embeddings
        chunks = await do_embed_report(
            report_id=report_id,
            company_id=row.company_id,
            company_name=row.company_name,
            report_data=row.raw_extraction,
        )

        # Save chunks to database
        saved_count = await embedding_repo.save_chunks(chunks)

        # Update status to completed
        await embedding_repo.update_report_embedding_status(report_id, "completed")

        return {
            "report_id": str(report_id),
            "status": "completed",
            "chunks_created": saved_count,
            "message": f"Successfully created {saved_count} embeddings",
        }

    except Exception as e:
        logger.error(f"Failed to embed report {report_id}: {e}", exc_info=True)
        await embedding_repo.update_report_embedding_status(report_id, "failed")
        raise HTTPException(status_code=500, detail=f"Embedding failed: {str(e)}")


@app.get("/companies/{company_id}/embeddings/stats", tags=["Embeddings"])
async def get_company_embedding_stats(
    company_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get embedding statistics for a company."""
    from app.database.chat_repository import EmbeddingRepository

    embedding_repo = EmbeddingRepository(db)
    stats = await embedding_repo.get_company_chunk_stats(company_id)

    # Get reports status
    result = await db.execute(
        text("""
            SELECT embedding_status, COUNT(*) as count
            FROM reports
            WHERE company_id = :company_id
            GROUP BY embedding_status
        """),
        {"company_id": company_id}
    )
    report_stats = {row.embedding_status or "pending": row.count for row in result.fetchall()}

    return {
        "company_id": str(company_id),
        "chunks": stats,
        "reports": report_stats,
    }


@app.post("/companies/{company_id}/embed-all", tags=["Embeddings"])
async def embed_all_company_reports(
    company_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Embed all reports for a company that haven't been embedded yet.
    """
    from app.database.chat_repository import EmbeddingRepository
    from app.services.embedding_service import embed_report as do_embed_report

    embedding_repo = EmbeddingRepository(db)

    # Get reports needing embedding
    reports = await embedding_repo.get_reports_needing_embedding(company_id=company_id, limit=50)

    if not reports:
        return {
            "company_id": str(company_id),
            "message": "All reports are already embedded",
            "embedded_count": 0,
        }

    embedded_count = 0
    errors = []

    for report in reports:
        try:
            # Get report data
            result = await db.execute(
                text("SELECT raw_extraction FROM reports WHERE id = :id"),
                {"id": report["id"]}
            )
            row = result.fetchone()

            if not row or not row.raw_extraction:
                continue

            await embedding_repo.update_report_embedding_status(report["id"], "processing")

            chunks = await do_embed_report(
                report_id=report["id"],
                company_id=company_id,
                company_name=report["company_name"],
                report_data=row.raw_extraction,
            )

            await embedding_repo.save_chunks(chunks)
            await embedding_repo.update_report_embedding_status(report["id"], "completed")
            embedded_count += 1

        except Exception as e:
            logger.error(f"Failed to embed report {report['id']}: {e}")
            await embedding_repo.update_report_embedding_status(report["id"], "failed")
            errors.append({"report_id": str(report["id"]), "error": str(e)})

    return {
        "company_id": str(company_id),
        "embedded_count": embedded_count,
        "errors": errors if errors else None,
        "message": f"Successfully embedded {embedded_count} reports",
    }


# ============================================================================
# Error Handlers
# ============================================================================


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    """Handle validation errors with detailed logging."""
    logger.error(f"Validation error on {request.url}: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "error_type": "ValidationError"},
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "error_type": "HTTPException"},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error_type": type(exc).__name__,
        },
    )
