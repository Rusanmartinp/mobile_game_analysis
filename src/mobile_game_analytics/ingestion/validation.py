"""Validation rules for the Cookie Cats source dataset."""

import pandas as pd

REQUIRED_COLUMNS = {"userid", "version", "sum_gamerounds", "retention_1", "retention_7"}
VALID_VERSIONS = {"gate_30", "gate_40"}


class DataValidationError(ValueError):
    """Raised when source data violates the dataset contract."""


def validate_players(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Normalize and validate player-level records."""
    result = dataframe.copy()
    result.columns = [str(column).strip().lower() for column in result.columns]
    missing = REQUIRED_COLUMNS.difference(result.columns)
    if missing:
        raise DataValidationError(f"Missing required columns: {sorted(missing)}")
    result = result[list(sorted(REQUIRED_COLUMNS))].copy()
    if result.isna().any().any():
        raise DataValidationError("Required columns contain missing values.")

    try:
        result["userid"] = pd.to_numeric(result["userid"], errors="raise").astype("int64")
        result["sum_gamerounds"] = pd.to_numeric(result["sum_gamerounds"], errors="raise").astype(
            "int64"
        )
    except (ValueError, TypeError) as error:
        raise DataValidationError("Player IDs and game rounds must be integers.") from error

    for column in ("retention_1", "retention_7"):
        mapping = {
            True: True,
            False: False,  # also matches 1 and 0
            "1": True,
            "0": False,
            "true": True,
            "false": False,
        }
        values = result[column].map(
            lambda value: value.strip().lower() if isinstance(value, str) else value
        )
        converted = values.map(mapping)
        if converted.isna().any():
            raise DataValidationError(f"Column '{column}' must contain boolean values.")
        result[column] = converted.astype(bool)

    result["version"] = result["version"].astype(str).str.strip().str.lower()
    if not result["version"].isin(VALID_VERSIONS).all():
        invalid = sorted(set(result["version"]) - VALID_VERSIONS)
        raise DataValidationError(f"Unexpected experiment versions: {invalid}")
    if (result["sum_gamerounds"] < 0).any():
        raise DataValidationError("sum_gamerounds cannot be negative.")
    if result["userid"].duplicated().any():
        raise DataValidationError("userid must be unique; duplicate players found.")
    return result.sort_values("userid").reset_index(drop=True)
