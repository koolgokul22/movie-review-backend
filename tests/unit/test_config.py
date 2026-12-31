"""Tests for the settings that depend on the environment."""

import pytest

from core.config import Settings


@pytest.mark.parametrize(
    ("service_env", "expected"),
    [("development", True), ("production", False), ("ci", False), ("", False)],
)
def test_sql_echo_is_on_only_in_development(service_env, expected):
    settings = Settings(
        _env_file=None,
        DB_URL="sqlite://",
        SERVICE_ENV=service_env,
        SERVICE_NAME="Test",
    )

    assert settings.sql_echo is expected
