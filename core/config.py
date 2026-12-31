"""Application settings, read from environment variables and the .env file."""

from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# The project root is the folder above core/, so this works from any working directory
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """Settings the app needs: the database URL, names, and demo data switch."""

    DB_URL: SecretStr
    SERVICE_ENV: str
    SERVICE_NAME: str
    SEED_DEMO_DATA: bool = False

    model_config = SettingsConfigDict(env_file=ENV_FILE)

    @property
    def sql_echo(self) -> bool:
        """Log SQL statements only in the DEV environment."""
        return self.SERVICE_ENV == "DEV"


@lru_cache
def get_config() -> Settings:
    """Return the settings, reading them once and reusing the result."""
    return Settings()
