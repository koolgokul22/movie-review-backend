"""Database engine, per-request sessions, and table creation."""

from sqlmodel import Session, SQLModel, create_engine

from core.config import get_config

config = get_config()
engine = create_engine(config.DB_URL.get_secret_value(), echo=config.sql_echo)


def get_session():
    """Yield a database session for one request, closing it when the request ends."""
    with Session(engine) as session:
        yield session


def create_tables():
    """Create any tables that do not exist yet. Existing tables are not changed."""
    print("Creating all Tables...")
    SQLModel.metadata.create_all(engine)
    print("All tables created successfully...")
