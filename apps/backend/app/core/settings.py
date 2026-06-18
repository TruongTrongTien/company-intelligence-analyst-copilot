from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = Field(
        ...,
        description="Supabase runtime database URL, typically the session pooler on the free tier.",
    )
    direct_database_url: str | None = Field(
        default=None,
        description="Optional direct Supabase Postgres URL for long-lived runtimes that support it.",
    )
    migration_database_url: str | None = Field(
        default=None,
        description="Optional Supabase transaction-pooler URL for Alembic migrations and bootstrap work.",
    )
    sec_user_agent: str = Field(
        default="Company Intelligence Analyst Copilot local demo contact@example.com",
        description="User-Agent sent to SEC EDGAR APIs.",
    )
    llm_base_url: str = "http://localhost:8001/v1"
    llm_api_key: str = "replace-me"
    chat_model: str = "mock-chat"
    embedding_model: str = "mock-embedding"
    use_mock_providers: bool = True
    next_public_api_url: str = "http://localhost:8000"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def runtime_database_url(self) -> str:
        return self.direct_database_url or self.database_url

    @property
    def resolved_migration_database_url(self) -> str:
        return self.migration_database_url or self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
