"""Database engine, per-request sessions, and table creation."""

import logging

from sqlmodel import Session, SQLModel, create_engine

from core.config import get_config

logger = logging.getLogger(__name__)

config = get_config()
# hide_parameters keeps row values (comments, emails) out of SQL logs and error messages
engine = create_engine(config.DB_URL.get_secret_value(), hide_parameters=True)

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
