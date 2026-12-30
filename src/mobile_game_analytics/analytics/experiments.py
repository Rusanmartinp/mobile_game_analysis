"""Statistical analysis for binary A/B test outcomes."""

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest


@dataclass(frozen=True)
class ExperimentResult:
    """Summary of a two-sided two-proportion test."""

    metric: str
    control_group: str
    treatment_group: str
    control_n: int
    treatment_n: int
    control_rate: float
    treatment_rate: float
    absolute_lift: float
    relative_lift: float | None
    z_statistic: float
    p_value: float
    ci_lower: float
    ci_upper: float
    significant_at_5pct: bool

    def to_dict(self) -> dict:
        """Return result fields as a dictionary."""
        return asdict(self)


def analyze_binary_experiment(
    dataframe: pd.DataFrame,
    metric: str,
    control_group: str = "gate_30",
    treatment_group: str = "gate_40",
    alpha: float = 0.05,
) -> ExperimentResult:
    """Compare a binary outcome between independent control and treatment groups."""
    if metric not in dataframe.columns:
        raise ValueError(f"Unknown metric: {metric}")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1.")
    control = dataframe.loc[dataframe.version == control_group, metric].astype(int)
    treatment = dataframe.loc[dataframe.version == treatment_group, metric].astype(int)
    if control.empty or treatment.empty:
        raise ValueError("Both experiment groups must contain players.")
    if not control.isin([0, 1]).all() or not treatment.isin([0, 1]).all():
        raise ValueError(f"Metric '{metric}' must be binary.")

    n_control, n_treatment = len(control), len(treatment)
    success_control, success_treatment = int(control.sum()), int(treatment.sum())
    rate_control = success_control / n_control
    rate_treatment = success_treatment / n_treatment
    lift = rate_treatment - rate_control
    relative_lift = lift / rate_control if rate_control else None
    z_stat, p_value = proportions_ztest(
        count=np.array([success_treatment, success_control]),
        nobs=np.array([n_treatment, n_control]),
        alternative="two-sided",
    )
    standard_error = np.sqrt(
        rate_treatment * (1 - rate_treatment) / n_treatment
        + rate_control * (1 - rate_control) / n_control
    )
    margin = 1.959963984540054 * standard_error
    return ExperimentResult(
        metric=metric,
        control_group=control_group,
        treatment_group=treatment_group,
        control_n=n_control,
        treatment_n=n_treatment,
        control_rate=rate_control,
        treatment_rate=rate_treatment,
        absolute_lift=lift,
        relative_lift=relative_lift,
        z_statistic=float(z_stat),
        p_value=float(p_value),
        ci_lower=lift - margin,
        ci_upper=lift + margin,
        significant_at_5pct=bool(p_value < alpha),
    )
