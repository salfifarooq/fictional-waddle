"""Database module for PostgreSQL integration."""

from app.database.connection import Base, async_session_factory, engine, get_db
from app.database.models import (
    Chart,
    Company,
    Entity,
    KPI,
    Narrative,
    Report,
    ReportTable,
    Risk,
    Section,
    Strategy,
)
from app.database.repository import CompanyRepository, ReportRepository

__all__ = [
    # Connection
    "Base",
    "engine",
    "async_session_factory",
    "get_db",
    # Models
    "Company",
    "Report",
    "Section",
    "KPI",
    "ReportTable",
    "Chart",
    "Narrative",
    "Risk",
    "Strategy",
    "Entity",
    # Repositories
    "ReportRepository",
    "CompanyRepository",
]
