"""Typed application configuration."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    app_name: str = "Mobile Game Analytics"
    app_env: str = "development"
    log_level: str = "INFO"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "mobile_game_analytics"
    db_user: str = "game_analytics"
    db_password: str = "change_me"
    db_schema: str = "public"
    db_echo: bool = False

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    @property
    def database_url(self) -> URL:
        """Return a safely escaped SQLAlchemy URL."""
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
