from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = Field(
        default="sqlite+pysqlite:///./company_intelligence.db",
        description="SQLAlchemy database URL.",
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


@lru_cache
def get_settings() -> Settings:
    return Settings()
