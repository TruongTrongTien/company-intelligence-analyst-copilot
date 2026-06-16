from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core.settings import get_settings


def create_db_engine(database_url: str | None = None):
    settings = get_settings()
    db_engine = create_engine(database_url or settings.database_url, pool_pre_ping=True)

    if db_engine.url.get_backend_name() == "sqlite":
        @event.listens_for(db_engine, "connect")
        def enable_foreign_keys(dbapi_connection, connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return db_engine


engine = create_db_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session
