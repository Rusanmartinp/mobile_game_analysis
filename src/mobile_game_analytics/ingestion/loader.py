"""CSV ingestion and transactional database loading."""

from pathlib import Path

import pandas as pd
from sqlalchemy import delete
from sqlalchemy.engine import Engine

from mobile_game_analytics.ingestion.validation import validate_players
from mobile_game_analytics.models import Base, Player


def load_csv(file_path: str | Path) -> pd.DataFrame:
    """Read and validate the source CSV."""
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return validate_players(pd.read_csv(path))


def replace_players(dataframe: pd.DataFrame, engine: Engine) -> int:
    """Atomically replace all player records and return the inserted count."""
    Base.metadata.create_all(engine)
    records = dataframe.to_dict(orient="records")
    with engine.begin() as connection:
        connection.execute(delete(Player.__table__))
        if records:
            connection.execute(Player.__table__.insert(), records)
    return len(records)


def ingest_csv(file_path: str | Path, engine: Engine) -> int:
    """Validate a CSV and replace the database player table."""
    return replace_players(load_csv(file_path), engine)
