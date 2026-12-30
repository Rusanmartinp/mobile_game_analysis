"""Reusable database queries."""

import pandas as pd
from sqlalchemy import select
from sqlalchemy.engine import Engine

from mobile_game_analytics.models import Player


def fetch_players(engine: Engine) -> pd.DataFrame:
    """Fetch all player records from PostgreSQL."""
    statement = select(
        Player.userid, Player.version, Player.sum_gamerounds, Player.retention_1, Player.retention_7
    )
    with engine.connect() as connection:
        return pd.read_sql(statement, connection)
