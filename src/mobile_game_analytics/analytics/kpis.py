"""Product KPIs for player engagement and retention."""

import pandas as pd


def calculate_kpis(dataframe: pd.DataFrame) -> dict[str, float | int]:
    """Calculate overall player, engagement, and retention KPIs."""
    if dataframe.empty:
        raise ValueError("Cannot calculate KPIs from an empty dataset.")
    return {
        "players": int(dataframe["userid"].nunique()),
        "avg_game_rounds": float(dataframe["sum_gamerounds"].mean()),
        "median_game_rounds": float(dataframe["sum_gamerounds"].median()),
        "retention_d1": float(dataframe["retention_1"].mean()),
        "retention_d7": float(dataframe["retention_7"].mean()),
    }


def calculate_group_kpis(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Calculate KPIs grouped by experiment version."""
    return (
        dataframe.groupby("version", observed=True)
        .agg(
            players=("userid", "nunique"),
            avg_game_rounds=("sum_gamerounds", "mean"),
            retention_d1=("retention_1", "mean"),
            retention_d7=("retention_7", "mean"),
        )
        .reset_index()
    )
