import pandas as pd
import pytest

from mobile_game_analytics.ingestion.validation import DataValidationError, validate_players


@pytest.fixture
def valid_data():
    return pd.DataFrame(
        {
            "userid": [1, 2],
            "version": ["gate_30", "gate_40"],
            "sum_gamerounds": [10, 20],
            "retention_1": [1, 0],
            "retention_7": [True, False],
        }
    )


def test_boolean_normalization(valid_data):
    result = validate_players(valid_data)
    assert result.retention_1.tolist() == [True, False]
    assert result.retention_7.tolist() == [True, False]


def test_duplicate_user_rejected(valid_data):
    data = pd.concat([valid_data, valid_data.iloc[[0]]], ignore_index=True)
    with pytest.raises(DataValidationError, match="unique"):
        validate_players(data)


def test_invalid_group_rejected(valid_data):
    valid_data.loc[0, "version"] = "control"
    with pytest.raises(DataValidationError, match="Unexpected"):
        validate_players(valid_data)


def test_missing_columns_rejected():
    with pytest.raises(DataValidationError, match="Missing"):
        validate_players(pd.DataFrame({"userid": [1]}))
