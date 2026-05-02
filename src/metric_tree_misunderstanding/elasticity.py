"""Elasticity, hidden trade-offs, and ROI for §3 and §5.1.

Toy model used throughout: Sales = α · Visits^β1 · RPV^β2 · ε, where ε is
multiplicative log-normal noise. The model lets us:

- Generate samples where Visits and RPV have a controlled correlation
  (positive or negative), so we can demonstrate §3.3's hidden trade-off.
- Recover the elasticities β1, β2 by log-log regression.
- Compute ROI for unit-percent improvement campaigns at different costs,
  reproducing the §5.1 RPV-vs-Visits flip.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MultiplicativeModel:
    """Sales = α · Visits^β_visits · RPV^β_rpv · ε."""

    alpha: float = 1.0
    beta_visits: float = 0.4
    beta_rpv: float = 0.8
    noise_sd: float = 0.05  # standard deviation of log-noise


def simulate(
    n: int,
    model: MultiplicativeModel,
    rho: float = 0.0,
    seed: int = 0,
) -> pd.DataFrame:
    """Simulate Visits and RPV with correlation ``rho`` (in log-space) and
    derive Sales from the multiplicative model.

    Setting ``rho < 0`` is the §3.3 hidden trade-off scenario (push Visits
    via discounts → RPV drops).
    """
    rng = np.random.default_rng(seed)
    cov = np.array([[1.0, rho], [rho, 1.0]])
    z = rng.multivariate_normal(mean=[0.0, 0.0], cov=cov, size=n)
    log_visits = 8.0 + 0.3 * z[:, 0]
    log_rpv = 1.5 + 0.2 * z[:, 1]
    visits = np.exp(log_visits)
    rpv = np.exp(log_rpv)
    eps = rng.normal(0.0, model.noise_sd, size=n)
    log_sales = (
        np.log(model.alpha)
        + model.beta_visits * log_visits
        + model.beta_rpv * log_rpv
        + eps
    )
    sales = np.exp(log_sales)
    return pd.DataFrame({"visits": visits, "rpv": rpv, "sales": sales})


def fit_loglog_elasticities(df: pd.DataFrame) -> dict[str, float]:
    """Recover (β_visits, β_rpv) by log-log linear regression.

    The model is well-specified, so the fitted slopes match the true
    elasticities up to noise.
    """
    y = np.log(df["sales"].to_numpy())
    X = np.column_stack(
        [
            np.ones(len(df)),
            np.log(df["visits"].to_numpy()),
            np.log(df["rpv"].to_numpy()),
        ]
    )
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return {"intercept": float(beta[0]), "visits": float(beta[1]), "rpv": float(beta[2])}


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation of (sales, visits, rpv).

    The §3.1 trick: ``corr(sales, visits)`` and ``corr(sales, rpv)`` are
    *both* high because of the multiplicative identity, even when Visits
    and RPV themselves are independent.
    """
    return df[["sales", "visits", "rpv"]].corr()


def roi_table(
    elasticities: dict[str, float],
    baseline_revenue: float,
    cost_by_lever: dict[str, float],
) -> pd.DataFrame:
    """ROI of a 1% improvement in each lever.

    Rows: lever names. Columns: elasticity, impact_dollars (= ε × 1% ×
    baseline_revenue), cost_dollars, roi (= impact / cost). Reproduces the
    §5.1 worked example.
    """
    rows = []
    for lever, eps in elasticities.items():
        impact = eps * 0.01 * baseline_revenue
        cost = cost_by_lever[lever]
        rows.append(
            {
                "lever": lever,
                "elasticity": eps,
                "impact_dollars": impact,
                "cost_dollars": cost,
                "roi": impact / cost,
            }
        )
    return pd.DataFrame(rows).set_index("lever")
