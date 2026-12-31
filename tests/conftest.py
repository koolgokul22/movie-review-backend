"""Fixtures shared by every test in the tests folder."""

import pytest
from sqlmodel import Session, SQLModel, create_engine

from core.database import enable_sqlite_foreign_keys
from core.startup import ensure_default_user
from models.review import Review  # noqa: F401
from models.user import User  # noqa: F401


@pytest.fixture
def session(tmp_path):
    """Give a test a database session on a new, temporary SQLite file.

    The file lives in pytest's per-test temporary folder, so the real
    reviews.db is never touched and each test starts with empty tables.
    """
    engine = create_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    enable_sqlite_foreign_keys(engine)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db:
        ensure_default_user(db)
        yield db
