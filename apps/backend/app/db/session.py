from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.settings import get_settings


def is_transaction_pooler_url(database_url: str) -> bool:
    normalized = database_url.lower()
    return ".pooler.supabase.com:6543" in normalized or "pgbouncer=true" in normalized


def create_db_engine(database_url: str | None = None):
    target_url = database_url or get_settings().runtime_database_url
    engine_kwargs: dict[str, object] = {"pool_pre_ping": True}

    if is_transaction_pooler_url(target_url):
        engine_kwargs["poolclass"] = NullPool

    return create_engine(target_url, **engine_kwargs)


def create_migration_engine(database_url: str | None = None):
    target_url = database_url or get_settings().resolved_migration_database_url
    return create_engine(target_url, pool_pre_ping=True, poolclass=NullPool)


@lru_cache
def get_engine():
    return create_db_engine()


@lru_cache
def get_session_factory():
    return sessionmaker(bind=get_engine(), autoflush=False, autocommit=False)


def get_session() -> Generator[Session, None, None]:
    with get_session_factory()() as session:
        yield session


def check_database_connection() -> bool:
    try:
        with get_engine().connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        return True
    except Exception:
        return False
