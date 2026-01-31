"""Configuration settings loaded from environment variables."""

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Gemini API Configuration
    google_api_key: str = Field(
        default="",
        description="Google API key for Gemini",
        validation_alias="GOOGLE_API_KEY",
    )
    gemini_model_id: str = Field(
        default="gemini-2.5-pro",
        description="Gemini model ID to use",
        validation_alias="GEMINI_MODEL_ID",
    )

    # OpenAI API Configuration
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key",
        validation_alias="OPENAI_API_KEY",
    )
    openai_base_url: str | None = Field(
        default=None,
        description="OpenAI API base URL (for custom endpoints)",
        validation_alias="OPENAI_BASE_URL",
    )
    openai_model: str = Field(
        default="gpt-4o",
        description="OpenAI model for chat completions",
        validation_alias="OPENAI_MODEL",
    )
    openai_embedding_model: str = Field(
        default="text-embedding-3-small",
        description="OpenAI model for embeddings",
        validation_alias="OPENAI_EMBEDDING_MODEL",
    )

    # LLM Settings (shared)
    llm_temperature: float = Field(
        default=0.1,
        description="Temperature for LLM responses",
        validation_alias="LLM_TEMPERATURE",
    )
    llm_max_tokens: int = Field(
        default=16000,
        description="Max tokens for LLM responses",
        validation_alias="LLM_MAX_TOKENS",
    )
    llm_max_doc_chars: int = Field(
        default=100000,
        description="Max document characters to send to LLM",
        validation_alias="LLM_MAX_DOC_CHARS",
    )

    # Storage Configuration
    report_storage_dir: Path = Field(
        default=Path("./reports"),
        description="Directory to store uploaded reports and processed data",
        validation_alias="REPORT_STORAGE_DIR",
    )

    # Upload Limits
    max_file_size_mb: int = Field(
        default=100,
        description="Maximum file size in MB for uploads",
        validation_alias="MAX_FILE_SIZE_MB",
        gt=0,
        le=200,
    )

    # Database Configuration
    postgres_host: str = Field(
        default="localhost",
        description="PostgreSQL host",
        validation_alias="POSTGRES_HOST",
    )
    postgres_port: int = Field(
        default=5432,
        description="PostgreSQL port",
        validation_alias="POSTGRES_PORT",
    )
    postgres_db: str = Field(
        default="annual_reports",
        description="PostgreSQL database name",
        validation_alias="POSTGRES_DB",
    )
    postgres_user: str = Field(
        default="postgres",
        description="PostgreSQL user",
        validation_alias="POSTGRES_USER",
    )
    postgres_password: str = Field(
        ...,
        description="PostgreSQL password",
        validation_alias="POSTGRES_PASSWORD",
    )

    # Application Settings
    debug: bool = Field(
        default=False,
        description="Debug mode",
        validation_alias="DEBUG",
    )

    @field_validator("google_api_key", "openai_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Strip whitespace from API keys."""
        return v.strip() if v else ""

    @field_validator("report_storage_dir")
    @classmethod
    def validate_storage_dir(cls, v: Path) -> Path:
        """Ensure storage directory exists."""
        v = Path(v)
        v.mkdir(parents=True, exist_ok=True)
        return v

    @property
    def max_file_size_bytes(self) -> int:
        """Return max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024

    @property
    def database_url(self) -> str:
        """Return async PostgreSQL connection URL."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def database_url_sync(self) -> str:
        """Return sync PostgreSQL connection URL (for Alembic)."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    class Config:
        """Pydantic config."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings singleton."""
    try:
        return Settings()
    except Exception as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease ensure:")
        print("1. You have created a .env file in the project root")
        print("2. GOOGLE_API_KEY is set in the .env file")
        print("3. All required environment variables are properly configured")
        raise SystemExit(1)


# Global settings instance
settings = get_settings()
