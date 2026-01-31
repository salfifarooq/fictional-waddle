"""Embedding service for document chunking and vector generation."""

import logging
from typing import Any
from uuid import UUID

from openai import OpenAI

from app.config import settings

logger = logging.getLogger(__name__)

# Chunk types for different content
CHUNK_TYPES = {
    "narrative": "Executive narratives and statements",
    "risk": "Risk descriptions and mitigations",
    "strategy": "Strategic initiatives and plans",
    "section": "Document section content",
    "kpi_context": "KPI contextual descriptions",
    "table_summary": "Table summaries",
}


def _get_openai_client() -> OpenAI:
    """Get configured OpenAI client."""
    if settings.openai_base_url:
        return OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    return OpenAI(api_key=settings.openai_api_key)


def generate_embedding(text: str) -> list[float]:
    """
    Generate embedding for a text chunk using OpenAI.

    Args:
        text: Text to embed

    Returns:
        List of floats representing the embedding vector
    """
    if not text or not text.strip():
        raise ValueError("Cannot generate embedding for empty text")

    client = _get_openai_client()

    # Truncate if too long (max 8191 tokens for ada-002, ~32k chars)
    max_chars = 30000
    if len(text) > max_chars:
        text = text[:max_chars]
        logger.warning(f"Text truncated to {max_chars} chars for embedding")

    response = client.embeddings.create(
        model=settings.openai_embedding_model,
        input=text,
    )

    return response.data[0].embedding


def generate_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for multiple texts in a batch.

    Args:
        texts: List of texts to embed

    Returns:
        List of embedding vectors
    """
    if not texts:
        return []

    client = _get_openai_client()

    # Filter and truncate texts
    max_chars = 30000
    processed_texts = []
    for text in texts:
        if text and text.strip():
            if len(text) > max_chars:
                text = text[:max_chars]
            processed_texts.append(text)

    if not processed_texts:
        return []

    response = client.embeddings.create(
        model=settings.openai_embedding_model,
        input=processed_texts,
    )

    return [item.embedding for item in response.data]


def chunk_report_data(report_data: dict, company_name: str) -> list[dict]:
    """
    Extract chunks from a parsed report for embedding.

    Args:
        report_data: The raw_extraction data from the report
        company_name: Name of the company for context

    Returns:
        List of chunk dictionaries with content, type, and metadata
    """
    chunks = []

    # Document metadata context
    doc = report_data.get("document", {})
    fiscal_year = doc.get("fiscal_year")
    doc_title = doc.get("title", "")

    # 1. Chunk narratives (CEO statements, etc.)
    narratives = report_data.get("narratives", [])
    for narrative in narratives:
        title = narrative.get("title", "Narrative")
        summary = narrative.get("summary", "")
        themes = narrative.get("themes", [])

        if summary:
            content = f"[{company_name} - {fiscal_year}] {title}\n\n{summary}"
            if themes:
                content += f"\n\nKey themes: {', '.join(themes)}"

            chunks.append({
                "chunk_type": "narrative",
                "content": content,
                "metadata": {
                    "narrative_id": narrative.get("id"),
                    "title": title,
                    "themes": themes,
                    "page_range": narrative.get("page_range"),
                    "fiscal_year": fiscal_year,
                }
            })

    # 2. Chunk risks
    risks = report_data.get("risks", [])
    for risk in risks:
        name = risk.get("name", "")
        description = risk.get("description", "")
        mitigation = risk.get("mitigation", "")
        category = risk.get("risk_category", "")

        if name and description:
            content = f"[{company_name} - {fiscal_year}] Risk: {name}\n\n"
            content += f"Category: {category}\n" if category else ""
            content += f"Description: {description}\n"
            if mitigation:
                content += f"Mitigation: {mitigation}"

            chunks.append({
                "chunk_type": "risk",
                "content": content,
                "metadata": {
                    "risk_id": risk.get("id"),
                    "name": name,
                    "category": category,
                    "fiscal_year": fiscal_year,
                }
            })

    # 3. Chunk strategies
    strategies = report_data.get("strategies", [])
    for strategy in strategies:
        name = strategy.get("name", "")
        description = strategy.get("description", "")
        pillars = strategy.get("pillars", [])
        time_horizon = strategy.get("time_horizon", "")

        if name:
            content = f"[{company_name} - {fiscal_year}] Strategy: {name}\n\n"
            if pillars:
                content += f"Pillars: {', '.join(pillars)}\n"
            if description:
                content += f"Description: {description}\n"
            if time_horizon:
                content += f"Time horizon: {time_horizon}"

            chunks.append({
                "chunk_type": "strategy",
                "content": content,
                "metadata": {
                    "strategy_id": strategy.get("id"),
                    "name": name,
                    "pillars": pillars,
                    "fiscal_year": fiscal_year,
                }
            })

    # 4. Chunk KPIs with context
    kpis = report_data.get("kpis", [])
    kpi_groups = {}  # Group by category

    for kpi in kpis:
        name = kpi.get("name", "")
        value = kpi.get("value")
        unit = kpi.get("unit", "")
        currency = kpi.get("currency", "")
        year = kpi.get("fiscal_year", fiscal_year)

        if name and value is not None:
            # Create a descriptive sentence
            value_str = f"{currency} " if currency else ""
            value_str += str(value)
            if unit:
                value_str += f" {unit}"

            kpi_text = f"{name}: {value_str} ({year})"

            # Group by first letter or category
            group_key = name[0].upper() if name else "Other"
            if group_key not in kpi_groups:
                kpi_groups[group_key] = []
            kpi_groups[group_key].append(kpi_text)

    # Create KPI context chunks (grouped)
    if kpis:
        # Create one comprehensive KPI chunk
        all_kpis = []
        for kpi in kpis:
            name = kpi.get("name", "")
            value = kpi.get("value")
            unit = kpi.get("unit", "")
            currency = kpi.get("currency", "")
            year = kpi.get("fiscal_year", fiscal_year)

            if name and value is not None:
                value_str = f"{currency} " if currency else ""
                value_str += str(value)
                if unit:
                    value_str += f" {unit}"
                all_kpis.append(f"- {name}: {value_str} ({year})")

        if all_kpis:
            content = f"[{company_name} - {fiscal_year}] Key Performance Indicators:\n\n"
            content += "\n".join(all_kpis[:50])  # Limit to 50 KPIs per chunk

            chunks.append({
                "chunk_type": "kpi_context",
                "content": content,
                "metadata": {
                    "kpi_count": len(all_kpis),
                    "fiscal_year": fiscal_year,
                }
            })

    # 5. Chunk table summaries
    tables = report_data.get("tables", [])
    for table in tables:
        title = table.get("title", "Table")
        headers = table.get("headers", [[]])
        rows = table.get("rows", [])

        if title and rows:
            content = f"[{company_name} - {fiscal_year}] Table: {title}\n\n"

            # Add headers
            if headers and headers[0]:
                content += "Columns: " + ", ".join(str(h) for h in headers[0]) + "\n\n"

            # Add row summaries (first 10 rows)
            for row in rows[:10]:
                label = row.get("label", "")
                values = row.get("values", [])
                if label:
                    content += f"- {label}: {', '.join(str(v) for v in values)}\n"

            if len(rows) > 10:
                content += f"\n... and {len(rows) - 10} more rows"

            chunks.append({
                "chunk_type": "table_summary",
                "content": content,
                "metadata": {
                    "table_id": table.get("id"),
                    "title": title,
                    "row_count": len(rows),
                    "fiscal_year": fiscal_year,
                }
            })

    # 6. Chunk sections with content
    sections = report_data.get("sections", [])
    for section in sections:
        title = section.get("title", "")
        section_type = section.get("section_type", "")

        if title:
            content = f"[{company_name} - {fiscal_year}] Section: {title}\n"
            content += f"Type: {section_type}\n" if section_type else ""

            # Only create section chunks for important sections
            if section_type in ["highlights", "overview", "strategy", "risk", "sustainability"]:
                chunks.append({
                    "chunk_type": "section",
                    "content": content,
                    "metadata": {
                        "section_id": section.get("id"),
                        "title": title,
                        "section_type": section_type,
                        "page_range": section.get("page_range"),
                        "fiscal_year": fiscal_year,
                    }
                })

    logger.info(f"Created {len(chunks)} chunks from report data")
    return chunks


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for a text (rough approximation).
    OpenAI uses ~4 chars per token on average.
    """
    return len(text) // 4


async def embed_report(
    report_id: UUID,
    company_id: UUID,
    company_name: str,
    report_data: dict,
) -> list[dict]:
    """
    Process a report and generate embeddings for all chunks.

    Args:
        report_id: UUID of the report
        company_id: UUID of the company
        company_name: Name of the company
        report_data: The raw_extraction data

    Returns:
        List of chunk dictionaries with embeddings ready for database insertion
    """
    # 1. Extract chunks from report
    chunks = chunk_report_data(report_data, company_name)

    if not chunks:
        logger.warning(f"No chunks generated for report {report_id}")
        return []

    # 2. Generate embeddings in batches
    batch_size = 100  # OpenAI allows up to 2048 inputs per request
    embedded_chunks = []

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        texts = [chunk["content"] for chunk in batch]

        try:
            embeddings = generate_embeddings_batch(texts)

            for chunk, embedding in zip(batch, embeddings):
                embedded_chunks.append({
                    "report_id": report_id,
                    "company_id": company_id,
                    "chunk_type": chunk["chunk_type"],
                    "content": chunk["content"],
                    "embedding": embedding,
                    "metadata": chunk["metadata"],
                    "token_count": estimate_tokens(chunk["content"]),
                })
        except Exception as e:
            logger.error(f"Failed to generate embeddings for batch {i}: {e}")
            # Continue with next batch
            continue

    logger.info(f"Generated {len(embedded_chunks)} embeddings for report {report_id}")
    return embedded_chunks
