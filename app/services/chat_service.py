"""Chat service for RAG-based document Q&A."""

import json
import logging
from typing import Any
from uuid import UUID

from openai import OpenAI
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database.chat_repository import ChatRepository, EmbeddingRepository
from app.database.models import Company, Report
from app.services.embedding_service import generate_embedding

logger = logging.getLogger(__name__)


def _get_openai_client() -> OpenAI:
    """Get configured OpenAI client."""
    if settings.openai_base_url:
        return OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    return OpenAI(api_key=settings.openai_api_key)


# Query routing prompt
ROUTER_PROMPT = """You are a query router for a financial document Q&A system.
Analyze the user's question and determine the best approach to answer it.

Classify the query into one of these categories:
1. "structured" - Questions about specific numbers, KPIs, metrics that can be answered from structured data
   Examples: "What was revenue in 2023?", "Show me the profit margin", "List all KPIs"

2. "narrative" - Questions about strategies, risks, management statements, qualitative information
   Examples: "What did the CEO say about growth?", "What are the main risks?", "Describe the strategy"

3. "hybrid" - Questions that need both structured data AND contextual narrative
   Examples: "Why did revenue increase?", "Explain the financial performance", "Compare with last year"

Respond with ONLY a JSON object:
{"category": "structured|narrative|hybrid", "reasoning": "brief explanation"}
"""

# RAG response prompt
RAG_SYSTEM_PROMPT = """You are a financial analyst assistant helping answer questions about a company's financial documents.

You have access to:
1. Relevant excerpts from financial documents (annual reports, presentations, earnings calls)
2. Structured financial data (KPIs, metrics, tables)

Guidelines:
- Answer questions accurately based ONLY on the provided context
- If information is not in the context, say "I don't have that information in the available documents"
- Cite specific document types or years when mentioning facts
- For numerical data, be precise and include units/currency
- Be concise but comprehensive
- Use bullet points for lists
- If asked about trends, compare data points from different years

Company: {company_name}
"""

# Structured query prompt
STRUCTURED_QUERY_PROMPT = """Based on the user's question, I need to find relevant structured data.

Available data types:
- KPIs: Revenue, Profit, EBITDA, margins, ratios, etc.
- Financial tables: Income statement, balance sheet, cash flow
- Risks: Identified business risks and mitigations
- Strategies: Strategic initiatives and plans

Question: {question}

Based on this question, what structured data should I look for?
Respond with a JSON object:
{
  "data_types": ["kpis", "tables", "risks", "strategies"],
  "keywords": ["revenue", "profit"],
  "fiscal_years": [2023, 2022]
}
"""


class ChatService:
    """Service for handling chat queries with RAG."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.chat_repo = ChatRepository(db)
        self.embedding_repo = EmbeddingRepository(db)
        self.client = _get_openai_client()

    async def get_company_by_id(self, company_id: UUID) -> Company | None:
        """Get company by ID."""
        result = await self.db.execute(
            select(Company).where(Company.id == company_id)
        )
        return result.scalar_one_or_none()

    async def route_query(self, question: str) -> dict:
        """
        Route a query to determine the best approach.

        Returns:
            dict with "category" and "reasoning"
        """
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # Fast model for routing
                messages=[
                    {"role": "system", "content": ROUTER_PROMPT},
                    {"role": "user", "content": question}
                ],
                temperature=0.0,
                max_tokens=200,
                response_format={"type": "json_object"},
            )

            result = json.loads(response.choices[0].message.content)
            logger.info(f"Query routed as: {result['category']}")
            return result

        except Exception as e:
            logger.error(f"Query routing failed: {e}")
            # Default to hybrid for safety
            return {"category": "hybrid", "reasoning": "Routing failed, using hybrid approach"}

    async def get_structured_data(
        self,
        company_id: UUID,
        question: str,
    ) -> dict:
        """
        Retrieve structured data relevant to the question.

        Returns:
            dict with KPIs, tables, and other structured data
        """
        # Get all KPIs for the company
        kpis_result = await self.db.execute(
            text("""
                SELECT k.name, k.value_numeric, k.value_text, k.unit, k.currency, k.fiscal_year
                FROM kpis k
                JOIN reports r ON k.report_id = r.id
                WHERE r.company_id = :company_id
                ORDER BY k.fiscal_year DESC, k.name
                LIMIT 100
            """),
            {"company_id": company_id}
        )
        kpis = [
            {
                "name": row.name,
                "value": row.value_numeric or row.value_text,
                "unit": row.unit,
                "currency": row.currency,
                "fiscal_year": row.fiscal_year,
            }
            for row in kpis_result.fetchall()
        ]

        # Get risks
        risks_result = await self.db.execute(
            text("""
                SELECT ri.name, ri.description, ri.mitigation, ri.risk_category, r.fiscal_year
                FROM risks ri
                JOIN reports r ON ri.report_id = r.id
                WHERE r.company_id = :company_id
                ORDER BY r.fiscal_year DESC
                LIMIT 20
            """),
            {"company_id": company_id}
        )
        risks = [
            {
                "name": row.name,
                "description": row.description,
                "mitigation": row.mitigation,
                "category": row.risk_category,
                "fiscal_year": row.fiscal_year,
            }
            for row in risks_result.fetchall()
        ]

        # Get strategies
        strategies_result = await self.db.execute(
            text("""
                SELECT s.name, s.description, s.pillars, s.time_horizon, r.fiscal_year
                FROM strategies s
                JOIN reports r ON s.report_id = r.id
                WHERE r.company_id = :company_id
                ORDER BY r.fiscal_year DESC
                LIMIT 10
            """),
            {"company_id": company_id}
        )
        strategies = [
            {
                "name": row.name,
                "description": row.description,
                "pillars": row.pillars,
                "time_horizon": row.time_horizon,
                "fiscal_year": row.fiscal_year,
            }
            for row in strategies_result.fetchall()
        ]

        return {
            "kpis": kpis,
            "risks": risks,
            "strategies": strategies,
        }

    async def get_relevant_chunks(
        self,
        company_id: UUID,
        question: str,
        limit: int = 8,
    ) -> list[dict]:
        """
        Find relevant document chunks using semantic search.

        Args:
            company_id: Company to search within
            question: User's question
            limit: Max chunks to return

        Returns:
            List of relevant chunks with similarity scores
        """
        try:
            # Generate embedding for the question
            query_embedding = generate_embedding(question)

            # Search for similar chunks
            chunks = await self.embedding_repo.search_similar_chunks(
                company_id=company_id,
                query_embedding=query_embedding,
                limit=limit,
            )

            return chunks

        except Exception as e:
            logger.error(f"Chunk retrieval failed: {e}")
            return []

    def format_context(
        self,
        structured_data: dict | None,
        chunks: list[dict] | None,
    ) -> str:
        """Format retrieved data as context for the LLM."""
        context_parts = []

        # Format structured data
        if structured_data:
            if structured_data.get("kpis"):
                context_parts.append("## Key Performance Indicators\n")
                for kpi in structured_data["kpis"][:20]:
                    value_str = str(kpi["value"])
                    if kpi.get("currency"):
                        value_str = f"{kpi['currency']} {value_str}"
                    if kpi.get("unit"):
                        value_str = f"{value_str} {kpi['unit']}"
                    context_parts.append(f"- {kpi['name']} ({kpi['fiscal_year']}): {value_str}")
                context_parts.append("")

            if structured_data.get("risks"):
                context_parts.append("## Key Risks\n")
                for risk in structured_data["risks"][:10]:
                    context_parts.append(f"- **{risk['name']}** ({risk['category']}): {risk['description'][:200]}")
                context_parts.append("")

            if structured_data.get("strategies"):
                context_parts.append("## Strategic Initiatives\n")
                for strategy in structured_data["strategies"][:5]:
                    context_parts.append(f"- **{strategy['name']}**: {strategy['description'][:200] if strategy['description'] else 'N/A'}")
                context_parts.append("")

        # Format RAG chunks
        if chunks:
            context_parts.append("## Document Excerpts\n")
            for i, chunk in enumerate(chunks, 1):
                similarity = chunk.get("similarity", 0)
                if similarity > 0.5:  # Only include reasonably relevant chunks
                    context_parts.append(f"### Source {i} ({chunk['document_type']} - {chunk['fiscal_year']})")
                    context_parts.append(f"Relevance: {similarity:.1%}")
                    context_parts.append(chunk["content"][:1500])  # Truncate long chunks
                    context_parts.append("")

        return "\n".join(context_parts)

    async def generate_response(
        self,
        company_name: str,
        question: str,
        context: str,
        chat_history: list[dict] | None = None,
    ) -> str:
        """
        Generate a response using the LLM.

        Args:
            company_name: Name of the company
            question: User's question
            context: Formatted context from structured data and RAG
            chat_history: Previous messages in the conversation

        Returns:
            Generated response text
        """
        messages = [
            {
                "role": "system",
                "content": RAG_SYSTEM_PROMPT.format(company_name=company_name)
            }
        ]

        # Add chat history (last 5 exchanges)
        if chat_history:
            for msg in chat_history[-10:]:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        # Add context and question
        user_message = f"""Context from financial documents:
{context}

---

Question: {question}

Please answer based on the context provided above."""

        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                temperature=0.3,
                max_tokens=2000,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return f"I apologize, but I encountered an error generating a response: {str(e)}"

    async def chat(
        self,
        session_id: UUID,
        company_id: UUID,
        question: str,
    ) -> dict:
        """
        Process a chat message and generate a response.

        Args:
            session_id: Chat session ID
            company_id: Company ID to query about
            question: User's question

        Returns:
            dict with response, sources, and metadata
        """
        # Get company info
        company = await self.get_company_by_id(company_id)
        if not company:
            return {
                "response": "Company not found.",
                "sources": [],
                "error": True,
            }

        # Save user message
        await self.chat_repo.add_message(
            session_id=session_id,
            role="user",
            content=question,
        )

        # Get recent chat history
        recent_messages = await self.chat_repo.get_recent_messages(session_id, limit=6)
        chat_history = [
            {"role": msg.role, "content": msg.content}
            for msg in recent_messages[:-1]  # Exclude the message we just added
        ]

        # Route the query
        route_result = await self.route_query(question)
        category = route_result.get("category", "hybrid")

        # Gather context based on routing
        structured_data = None
        chunks = []
        sources = []

        if category in ["structured", "hybrid"]:
            structured_data = await self.get_structured_data(company_id, question)

        if category in ["narrative", "hybrid"]:
            chunks = await self.get_relevant_chunks(company_id, question, limit=8)
            sources = [
                {
                    "report_id": chunk["report_id"],
                    "chunk_type": chunk["chunk_type"],
                    "document_type": chunk["document_type"],
                    "fiscal_year": chunk["fiscal_year"],
                    "relevance": chunk["similarity"],
                }
                for chunk in chunks
                if chunk.get("similarity", 0) > 0.5
            ]

        # Format context
        context = self.format_context(structured_data, chunks)

        # Generate response
        response_text = await self.generate_response(
            company_name=company.name,
            question=question,
            context=context,
            chat_history=chat_history,
        )

        # Save assistant response
        await self.chat_repo.add_message(
            session_id=session_id,
            role="assistant",
            content=response_text,
            sources=sources,
            metadata={
                "query_category": category,
                "chunks_retrieved": len(chunks),
                "model": settings.openai_model,
            }
        )

        return {
            "response": response_text,
            "sources": sources,
            "query_category": category,
        }

    async def quick_query(
        self,
        company_id: UUID,
        question: str,
    ) -> dict:
        """
        Process a one-off query without session management.

        Args:
            company_id: Company ID to query about
            question: User's question

        Returns:
            dict with response and sources
        """
        # Get company info
        company = await self.get_company_by_id(company_id)
        if not company:
            return {
                "response": "Company not found.",
                "sources": [],
                "error": True,
            }

        # Route the query
        route_result = await self.route_query(question)
        category = route_result.get("category", "hybrid")

        # Gather context
        structured_data = None
        chunks = []

        if category in ["structured", "hybrid"]:
            structured_data = await self.get_structured_data(company_id, question)

        if category in ["narrative", "hybrid"]:
            chunks = await self.get_relevant_chunks(company_id, question, limit=8)

        sources = [
            {
                "report_id": chunk["report_id"],
                "document_type": chunk["document_type"],
                "fiscal_year": chunk["fiscal_year"],
                "relevance": chunk["similarity"],
            }
            for chunk in chunks
            if chunk.get("similarity", 0) > 0.5
        ]

        # Format context and generate response
        context = self.format_context(structured_data, chunks)
        response_text = await self.generate_response(
            company_name=company.name,
            question=question,
            context=context,
        )

        return {
            "response": response_text,
            "sources": sources,
            "query_category": category,
        }
