"""Database engine and session utilities."""

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from mobile_game_analytics.config import get_settings


def get_engine() -> Engine:
    """Create a SQLAlchemy engine from application settings."""
    settings = get_settings()
    return create_engine(
        settings.database_url,
        echo=settings.db_echo,
        pool_pre_ping=True,
        connect_args={"options": f"-csearch_path={settings.db_schema}"},
    )


def check_database_connection() -> None:
    """Raise an exception when PostgreSQL is unreachable."""
    engine = get_engine()
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    finally:
        engine.dispose()
