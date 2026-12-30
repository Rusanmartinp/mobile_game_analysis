"""Experiment health checks, bootstrap, power and engagement segments."""

import numpy as np
import pandas as pd
from scipy.stats import chisquare
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_confint, proportion_effectsize


def sample_ratio_mismatch(df: pd.DataFrame) -> tuple[pd.Series, float]:
    """Chi-square test of the observed split against an expected 50/50."""
    counts = df["version"].value_counts().sort_index()
    return counts, float(chisquare(counts).pvalue)


def bootstrap_lift(df: pd.DataFrame, metric: str, n_boot: int = 10_000) -> np.ndarray:
    """Bootstrap distribution of gate_40 - gate_30 retention."""
    rng = np.random.default_rng(42)
    samples = {}
    for version in ("gate_30", "gate_40"):
        values = df.loc[df.version == version, metric]
        samples[version] = rng.binomial(len(values), values.mean(), n_boot) / len(values)
    return samples["gate_40"] - samples["gate_30"]


def minimum_detectable_effect(df: pd.DataFrame, metric: str) -> float:
    """Approximate absolute MDE (80% power, alpha 5%) for the current sample."""
    sizes = df["version"].value_counts()
    base = df.loc[df.version == "gate_30", metric].mean()
    h = NormalIndPower().solve_power(
        nobs1=sizes["gate_30"],
        ratio=sizes["gate_40"] / sizes["gate_30"],
        alpha=0.05,
        power=0.8,
    )
    upper = np.sin(np.arcsin(np.sqrt(base)) + h / 2) ** 2
    assert np.isclose(proportion_effectsize(upper, base), h)
    return float(upper - base)


def retention_by_segment(df: pd.DataFrame) -> pd.DataFrame:
    """Retention with Wilson 95% CI by rounds played (descriptive only)."""
    labels = ["0", "1-10", "11-29", "30-39", "40-99", "100-499", "500+"]
    segment = pd.cut(df["sum_gamerounds"], [-1, 0, 10, 29, 39, 99, 499, np.inf], labels=labels)
    rows = []
    for name, group in df.groupby(segment, observed=True):
        for metric, label in (("retention_1", "D1"), ("retention_7", "D7")):
            hits, n = int(group[metric].sum()), len(group)
            low, high = proportion_confint(hits, n, method="wilson")
            rows.append((str(name), label, n, hits / n, low, high))
    columns = ["segment", "metric", "players", "retention", "ci_low", "ci_high"]
    return pd.DataFrame(rows, columns=columns)
