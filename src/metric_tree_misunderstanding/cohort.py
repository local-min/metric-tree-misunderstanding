"""Cohort-blindness simulation for §3.4.

Aggregate metrics computed over a calendar period collapse customers from
different lifecycle stages into a single average. This module generates a
small panel where each customer belongs to one of three cohorts (new,
mature, at-risk) with very different true behaviors, then exposes the
aggregate-vs-cohort gap.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

COHORTS: tuple[str, ...] = ("new", "mature", "at_risk")


@dataclass(frozen=True)
class CohortParams:
    n_customers: int = 6000
    cohort_weights: dict[str, float] = field(
        default_factory=lambda: {"new": 0.30, "mature": 0.55, "at_risk": 0.15}
    )
    churn_rate_by_cohort: dict[str, float] = field(
        default_factory=lambda: {"new": 0.04, "mature": 0.05, "at_risk": 0.40}
    )
    arpu_by_cohort: dict[str, float] = field(
        default_factory=lambda: {"new": 60.0, "mature": 120.0, "at_risk": 90.0}
    )


def generate_cohort_panel(params: CohortParams | None = None, seed: int = 0) -> pd.DataFrame:
    p = params or CohortParams()
    rng = np.random.default_rng(seed)
    keys = list(p.cohort_weights.keys())
    probs = np.array([p.cohort_weights[k] for k in keys])
    probs /= probs.sum()
    cohort = rng.choice(keys, size=p.n_customers, p=probs)
    churn_p = np.fromiter(
        (p.churn_rate_by_cohort[c] for c in cohort), dtype=float, count=p.n_customers
    )
    churned = (rng.random(p.n_customers) < churn_p).astype(int)
    arpu_mu = np.fromiter(
        (p.arpu_by_cohort[c] for c in cohort), dtype=float, count=p.n_customers
    )
    arpu = np.maximum(rng.normal(arpu_mu, arpu_mu * 0.10), 1.0)
    return pd.DataFrame(
        {
            "customer_id": np.arange(p.n_customers),
            "cohort": pd.Categorical(cohort, categories=list(COHORTS)),
            "arpu": arpu,
            "churned": churned,
        }
    )


def aggregate_view(df: pd.DataFrame) -> pd.Series:
    """Period-aggregate metrics — what the metric-tree dashboard would show."""
    return pd.Series(
        {
            "n_customers": len(df),
            "churn_rate": df["churned"].mean(),
            "avg_arpu": df["arpu"].mean(),
        }
    )


def cohort_view(df: pd.DataFrame) -> pd.DataFrame:
    """Per-cohort breakdown — what a cohort analysis would show."""
    return (
        df.groupby("cohort", observed=True)
        .agg(
            n=("customer_id", "size"),
            churn_rate=("churned", "mean"),
            avg_arpu=("arpu", "mean"),
        )
        .assign(share=lambda d: d["n"] / d["n"].sum())
    )
