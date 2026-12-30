import pandas as pd
import pytest

from mobile_game_analytics.analytics.experiments import analyze_binary_experiment
from mobile_game_analytics.analytics.kpis import calculate_kpis


@pytest.fixture
def experiment_data():
    return pd.DataFrame(
        {
            "userid": range(1, 9),
            "version": ["gate_30"] * 4 + ["gate_40"] * 4,
            "sum_gamerounds": [10, 20, 30, 40, 10, 20, 30, 40],
            "retention_1": [1, 1, 0, 0, 1, 1, 1, 0],
            "retention_7": [1, 0, 0, 0, 1, 1, 0, 0],
        }
    )


def test_kpis(experiment_data):
    result = calculate_kpis(experiment_data)
    assert result["players"] == 8
    assert result["avg_game_rounds"] == pytest.approx(25.0)
    assert result["retention_d1"] == pytest.approx(0.625)


def test_ab_test_rates(experiment_data):
    result = analyze_binary_experiment(experiment_data, "retention_7")
    assert result.control_rate == pytest.approx(0.25)
    assert result.treatment_rate == pytest.approx(0.5)
    assert result.absolute_lift == pytest.approx(0.25)
    assert 0 <= result.p_value <= 1


def test_unknown_metric_rejected(experiment_data):
    with pytest.raises(ValueError, match="Unknown metric"):
        analyze_binary_experiment(experiment_data, "revenue")
