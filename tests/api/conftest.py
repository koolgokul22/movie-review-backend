"""Fixtures for the API tests: an HTTP client backed by a temporary database."""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

from core.database import enable_sqlite_foreign_keys, get_session
from core.startup import ensure_default_user
from main import app


@pytest.fixture
def client(tmp_path):
    """Give a test a client that sends requests to the app.

    Requests use a new temporary SQLite file instead of reviews.db. The
    client is created without a `with` block, so the startup code that
    writes to the real database does not run. The override is removed
    after the test.
    """
    engine = create_engine(f"sqlite:///{(tmp_path / 'api.db').as_posix()}")
    enable_sqlite_foreign_keys(engine)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db:
        ensure_default_user(db)

    def override_get_session():
        """Replace the app's database session with one on the temporary file."""
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_session] = override_get_session
    yield TestClient(app)
    app.dependency_overrides.clear()
