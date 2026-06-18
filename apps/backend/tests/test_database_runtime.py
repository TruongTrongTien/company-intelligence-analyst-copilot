from __future__ import annotations

import pytest
from pydantic import ValidationError
from sqlalchemy.pool import NullPool

from app.core.settings import Settings
from app.db.session import create_db_engine


def test_settings_require_database_url_when_no_env_is_loaded(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("DIRECT_DATABASE_URL", raising=False)
    monkeypatch.delenv("MIGRATION_DATABASE_URL", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_runtime_database_url_prefers_direct_connection() -> None:
    settings = Settings(
        database_url="postgresql+psycopg://runtime-user:secret@aws-0-us-east-1.pooler.supabase.com:5432/postgres",
        direct_database_url="postgresql+psycopg://postgres:secret@db.project-ref.supabase.co:5432/postgres",
        _env_file=None,
    )

    assert settings.runtime_database_url == settings.direct_database_url


def test_settings_migration_database_url_prefers_explicit_transaction_pooler() -> None:
    settings = Settings(
        database_url="postgresql+psycopg://runtime-user:secret@aws-0-us-east-1.pooler.supabase.com:5432/postgres",
        migration_database_url="postgresql+psycopg://runtime-user:secret@aws-0-us-east-1.pooler.supabase.com:6543/postgres?pgbouncer=true&connection_limit=1",
        _env_file=None,
    )

    assert settings.resolved_migration_database_url == settings.migration_database_url


def test_transaction_pooler_engine_uses_null_pool() -> None:
    engine = create_db_engine(
        "postgresql+psycopg://runtime-user:secret@aws-0-us-east-1.pooler.supabase.com:6543/postgres?pgbouncer=true&connection_limit=1"
    )

    assert isinstance(engine.pool, NullPool)


def test_session_pooler_engine_keeps_standard_pooling() -> None:
    engine = create_db_engine(
        "postgresql+psycopg://runtime-user:secret@aws-0-us-east-1.pooler.supabase.com:5432/postgres"
    )

    assert not isinstance(engine.pool, NullPool)
