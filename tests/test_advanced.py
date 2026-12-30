import pandas as pd

from mobile_game_analytics.analytics import advanced


def make_data():
    return pd.DataFrame(
        {
            "version": ["gate_30"] * 100 + ["gate_40"] * 100,
            "sum_gamerounds": list(range(100)) * 2,
            "retention_1": [True, False] * 100,
            "retention_7": [True] * 20 + [False] * 80 + [True] * 10 + [False] * 90,
        }
    )


def test_balanced_split():
    assert advanced.sample_ratio_mismatch(make_data())[1] == 1.0


def test_bootstrap_direction():
    assert advanced.bootstrap_lift(make_data(), "retention_7").mean() < 0


def test_mde_is_positive():
    assert advanced.minimum_detectable_effect(make_data(), "retention_7") > 0


def test_segments_cover_all_players():
    result = advanced.retention_by_segment(make_data())
    assert result.groupby("metric").players.sum().tolist() == [200, 200]
