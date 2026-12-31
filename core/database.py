"""Database engine, per-request sessions, and table creation."""

import logging

from sqlalchemy import Engine, event
from sqlmodel import Session, SQLModel, create_engine

from core.config import get_config

logger = logging.getLogger(__name__)

config = get_config()
# hide_parameters keeps row values (comments, emails) out of SQL logs and error messages
engine = create_engine(config.DB_URL.get_secret_value(), hide_parameters=True)


def enable_sqlite_foreign_keys(target: Engine) -> None:
    """Make SQLite enforce foreign keys, which it leaves off on every new connection.

    Does nothing for other databases, which enforce them already.
    """
    if target.dialect.name != "sqlite":
        return

    @event.listens_for(target, "connect")
    def set_pragma(dbapi_connection, connection_record):
        dbapi_connection.execute("PRAGMA foreign_keys=ON")


enable_sqlite_foreign_keys(engine)

# Set the log level instead of using echo=True, which prints every statement twice
if config.sql_echo:
    logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)


def get_session():
    """Yield a database session for one request, closing it when the request ends."""
    with Session(engine) as session:
        yield session


def create_tables():
    """Create any tables that do not exist yet. Existing tables are not changed."""
    logger.info("Creating any missing tables")
    SQLModel.metadata.create_all(engine)
    logger.info("Tables are ready")
