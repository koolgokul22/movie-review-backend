"""Tests that stored values stay out of database logs and error messages."""

from core.database import engine


def test_engine_hides_sql_parameters():
    assert engine.hide_parameters is True
