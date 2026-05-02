"""Natural variation, control bands, and bootstrap CIs for §4.1.

Most metrics carry seasonality plus noise. The metric tree shows a single
snapshot and cannot tell you whether an apparent dip falls inside the
historical fluctuation band. This module provides the missing pieces.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class TimeSeriesParams:
    n_periods: int = 36
    baseline: float = 1_000_000.0
    seasonal_amplitude: float = 0.10
    noise_sd: float = 0.04
    drop_at: int | None = None  # period index of an injected anomaly
    drop_size: float = 0.05


def simulate_metric(params: TimeSeriesParams | None = None, seed: int = 0) -> pd.DataFrame:
    p = params or TimeSeriesParams()
    rng = np.random.default_rng(seed)
    t = np.arange(p.n_periods)
    seasonal = p.seasonal_amplitude * np.sin(2 * np.pi * t / 12)
    noise = rng.normal(0.0, p.noise_sd, size=p.n_periods)
    multiplier = 1.0 + seasonal + noise
    if p.drop_at is not None and 0 <= p.drop_at < p.n_periods:
        multiplier[p.drop_at] *= 1.0 - p.drop_size
    value = p.baseline * multiplier
    return pd.DataFrame({"period": t, "value": value, "trend": p.baseline * (1.0 + seasonal)})


def control_band(df: pd.DataFrame, k: float = 2.0) -> dict[str, float]:
    """Mean ± k·sd band. With ``k = 2`` this approximates a 95% control
    chart limit assuming roughly Gaussian residuals."""
    mu = float(df["value"].mean())
    sd = float(df["value"].std(ddof=1))
    return {"mean": mu, "lower": mu - k * sd, "upper": mu + k * sd, "sd": sd}


def is_anomaly(observed: float, band: dict[str, float]) -> bool:
    return not (band["lower"] <= observed <= band["upper"])


def bootstrap_ci(
    values: np.ndarray, n_resamples: int = 2000, alpha: float = 0.05, seed: int = 0
) -> tuple[float, float]:
    """Percentile bootstrap CI of the mean of ``values``."""
    rng = np.random.default_rng(seed)
    n = len(values)
    means = np.empty(n_resamples)
    for i in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        means[i] = values[idx].mean()
    lo = float(np.quantile(means, alpha / 2))
    hi = float(np.quantile(means, 1 - alpha / 2))
    return lo, hi
