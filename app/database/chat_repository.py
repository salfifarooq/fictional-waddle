"""Repository for chat and embedding database operations."""

import json
import logging
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import func, select, text, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database.models import (
    ChatMessage,
    ChatSession,
    Company,
    DocumentChunk,
    Report,
)

logger = logging.getLogger(__name__)


class ChatRepository:
    """Repository for chat session and message operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # =========================================================================
    # Chat Session Operations
    # =========================================================================

    async def create_session(
        self,
        company_id: UUID,
        title: str | None = None,
    ) -> ChatSession:
        """Create a new chat session for a company."""
        session = ChatSession(
            id=uuid4(),
            company_id=company_id,
            title=title,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_session(self, session_id: UUID) -> ChatSession | None:
        """Get a chat session by ID."""
        result = await self.db.execute(
            select(ChatSession)
            .where(ChatSession.id == session_id)
            .options(selectinload(ChatSession.messages))
        )
        return result.scalar_one_or_none()

    async def get_company_sessions(
        self,
        company_id: UUID,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ChatSession]:
        """Get all chat sessions for a company."""
        result = await self.db.execute(
            select(ChatSession)
            .where(ChatSession.company_id == company_id)
            .order_by(ChatSession.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def update_session_title(
        self,
        session_id: UUID,
        title: str,
    ) -> ChatSession | None:
        """Update the title of a chat session."""
        session = await self.get_session(session_id)
        if session:
            session.title = title
            session.updated_at = datetime.utcnow()
            await self.db.flush()
        return session

    async def delete_session(self, session_id: UUID) -> bool:
        """Delete a chat session and all its messages."""
        result = await self.db.execute(
            delete(ChatSession).where(ChatSession.id == session_id)
        )
        return result.rowcount > 0

    # =========================================================================
    # Chat Message Operations
    # =========================================================================

    async def add_message(
        self,
        session_id: UUID,
        role: str,
        content: str,
        sources: list[dict] | None = None,
        metadata: dict | None = None,
    ) -> ChatMessage:
        """Add a message to a chat session."""
        message = ChatMessage(
            id=uuid4(),
            session_id=session_id,
            role=role,
            content=content,
            sources=sources,
            message_metadata=metadata,
        )
        self.db.add(message)

        # Update session timestamp
        await self.db.execute(
            text("""
                UPDATE chat_sessions
                SET updated_at = NOW()
                WHERE id = :session_id
            """),
            {"session_id": session_id}
        )

        await self.db.flush()
        return message

    async def get_session_messages(
        self,
        session_id: UUID,
        limit: int = 50,
    ) -> list[ChatMessage]:
        """Get messages for a chat session."""
        result = await self.db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_recent_messages(
        self,
        session_id: UUID,
        limit: int = 10,
    ) -> list[ChatMessage]:
        """Get the most recent messages for context."""
        result = await self.db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
        )
        messages = list(result.scalars().all())
        # Return in chronological order
        return list(reversed(messages))


class EmbeddingRepository:
    """Repository for document chunk and embedding operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # =========================================================================
    # Document Chunk Operations
    # =========================================================================

    async def save_chunks(
        self,
        chunks: list[dict],
    ) -> int:
        """
        Save multiple document chunks with embeddings.

        Args:
            chunks: List of chunk dicts with report_id, company_id, content, embedding, etc.

        Returns:
            Number of chunks saved
        """
        if not chunks:
            return 0

        # Use raw SQL with explicit type casting for embedding array
        # This avoids asyncpg type inference issues with ARRAY types
        for chunk_data in chunks:
            chunk_id = uuid4()
            embedding = chunk_data.get("embedding")

            # Convert embedding list to PostgreSQL array literal
            if embedding:
                embedding_str = "{" + ",".join(str(x) for x in embedding) + "}"
            else:
                embedding_str = None

            # Serialize metadata to JSON string for PostgreSQL
            metadata = chunk_data.get("metadata")
            metadata_str = json.dumps(metadata) if metadata else None

            await self.db.execute(
                text("""
                    INSERT INTO document_chunks
                    (id, report_id, company_id, chunk_type, content, embedding, chunk_metadata, token_count)
                    VALUES
                    (:id, :report_id, :company_id, :chunk_type, :content, :embedding::float[], :metadata::jsonb, :token_count)
                """),
                {
                    "id": chunk_id,
                    "report_id": chunk_data["report_id"],
                    "company_id": chunk_data["company_id"],
                    "chunk_type": chunk_data["chunk_type"],
                    "content": chunk_data["content"],
                    "embedding": embedding_str,
                    "metadata": metadata_str,
                    "token_count": chunk_data.get("token_count"),
                }
            )

        await self.db.flush()
        return len(chunks)

    async def delete_report_chunks(self, report_id: UUID) -> int:
        """Delete all chunks for a report."""
        result = await self.db.execute(
            delete(DocumentChunk).where(DocumentChunk.report_id == report_id)
        )
        return result.rowcount

    async def get_report_chunks(
        self,
        report_id: UUID,
        chunk_type: str | None = None,
    ) -> list[DocumentChunk]:
        """Get all chunks for a report."""
        query = select(DocumentChunk).where(DocumentChunk.report_id == report_id)

        if chunk_type:
            query = query.where(DocumentChunk.chunk_type == chunk_type)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def search_similar_chunks(
        self,
        company_id: UUID,
        query_embedding: list[float],
        limit: int = 10,
        chunk_types: list[str] | None = None,
    ) -> list[dict]:
        """
        Search for similar chunks using cosine similarity.

        Since we're storing embeddings as ARRAY(Float) and not using pgvector's
        native vector type, we'll compute cosine similarity manually.

        Args:
            company_id: Filter by company
            query_embedding: The embedding vector to search against
            limit: Maximum results to return
            chunk_types: Optional filter by chunk types

        Returns:
            List of chunks with similarity scores
        """
        # Build the query with cosine similarity calculation
        # Using PostgreSQL array operations
        embedding_str = "{" + ",".join(str(x) for x in query_embedding) + "}"

        # SQL for cosine similarity with arrays
        # cos_sim = (a · b) / (||a|| * ||b||)
        sql = """
            WITH query_embedding AS (
                SELECT :embedding::float[] as vec
            ),
            similarities AS (
                SELECT
                    dc.id,
                    dc.report_id,
                    dc.chunk_type,
                    dc.content,
                    dc.chunk_metadata,
                    dc.token_count,
                    r.title as report_title,
                    r.fiscal_year,
                    r.document_type,
                    -- Cosine similarity calculation
                    (
                        SELECT SUM(a * b)
                        FROM unnest(dc.embedding, (SELECT vec FROM query_embedding)) AS t(a, b)
                    ) / (
                        SQRT((SELECT SUM(a * a) FROM unnest(dc.embedding) AS t(a))) *
                        SQRT((SELECT SUM(b * b) FROM unnest((SELECT vec FROM query_embedding)) AS t(b)))
                    ) as similarity
                FROM document_chunks dc
                JOIN reports r ON dc.report_id = r.id
                WHERE dc.company_id = :company_id
                AND dc.embedding IS NOT NULL
        """

        if chunk_types:
            types_str = ",".join(f"'{t}'" for t in chunk_types)
            sql += f" AND dc.chunk_type IN ({types_str})"

        sql += """
            )
            SELECT * FROM similarities
            WHERE similarity IS NOT NULL
            ORDER BY similarity DESC
            LIMIT :limit
        """

        result = await self.db.execute(
            text(sql),
            {
                "company_id": company_id,
                "embedding": embedding_str,
                "limit": limit,
            }
        )

        rows = result.fetchall()
        return [
            {
                "id": str(row.id),
                "report_id": str(row.report_id),
                "chunk_type": row.chunk_type,
                "content": row.content,
                "metadata": row.chunk_metadata,
                "token_count": row.token_count,
                "report_title": row.report_title,
                "fiscal_year": row.fiscal_year,
                "document_type": row.document_type,
                "similarity": float(row.similarity) if row.similarity else 0.0,
            }
            for row in rows
        ]

    async def get_company_chunk_stats(self, company_id: UUID) -> dict:
        """Get statistics about chunks for a company."""
        result = await self.db.execute(
            text("""
                SELECT
                    chunk_type,
                    COUNT(*) as count,
                    SUM(token_count) as total_tokens
                FROM document_chunks
                WHERE company_id = :company_id
                GROUP BY chunk_type
            """),
            {"company_id": company_id}
        )

        rows = result.fetchall()
        stats = {
            "total_chunks": 0,
            "total_tokens": 0,
            "by_type": {}
        }

        for row in rows:
            stats["by_type"][row.chunk_type] = {
                "count": row.count,
                "tokens": row.total_tokens or 0,
            }
            stats["total_chunks"] += row.count
            stats["total_tokens"] += row.total_tokens or 0

        return stats

    async def update_report_embedding_status(
        self,
        report_id: UUID,
        status: str,
    ) -> None:
        """Update the embedding status of a report."""
        # Use two separate parameters to avoid asyncpg type inference issues
        # (asyncpg gets confused when same param is used for varchar and text comparison)
        await self.db.execute(
            text("""
                UPDATE reports
                SET embedding_status = :status,
                    embedded_at = CASE WHEN :status_check = 'completed' THEN NOW() ELSE embedded_at END
                WHERE id = :report_id
            """),
            {"report_id": report_id, "status": status, "status_check": status}
        )

    async def get_reports_needing_embedding(
        self,
        company_id: UUID | None = None,
        limit: int = 10,
    ) -> list[dict]:
        """Get reports that need embedding."""
        sql = """
            SELECT r.id, r.title, r.company_id, r.document_type, c.name as company_name
            FROM reports r
            JOIN companies c ON r.company_id = c.id
            WHERE r.processing_status = 'completed'
            AND (r.embedding_status IS NULL OR r.embedding_status = 'pending')
        """

        if company_id:
            sql += " AND r.company_id = :company_id"

        sql += " ORDER BY r.created_at DESC LIMIT :limit"

        params = {"limit": limit}
        if company_id:
            params["company_id"] = company_id

        result = await self.db.execute(text(sql), params)
        rows = result.fetchall()

        return [
            {
                "id": row.id,
                "title": row.title,
                "company_id": row.company_id,
                "company_name": row.company_name,
                "document_type": row.document_type,
            }
            for row in rows
        ]
