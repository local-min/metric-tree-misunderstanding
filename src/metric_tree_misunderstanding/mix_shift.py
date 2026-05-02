"""Silent mix shift for §4.2 and §12.2.

Even when the underlying per-segment rates and ARPUs are perfectly
constant, a change in segment *composition* moves the aggregate metric.
The metric tree shows the aggregate moving and invites you to look for a
cause that does not exist.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def synthesize_period(
    segment_shares: dict[str, float],
    segment_rates: dict[str, float],
    segment_arpu: dict[str, float],
    n_customers: int = 5000,
    seed: int = 0,
) -> pd.DataFrame:
    """Sample a population from given segment shares, with fixed per-segment
    churn rate and ARPU. Used to construct two periods that differ *only*
    in composition."""
    rng = np.random.default_rng(seed)
    keys = list(segment_shares.keys())
    probs = np.array([segment_shares[k] for k in keys])
    probs /= probs.sum()
    seg = rng.choice(keys, size=n_customers, p=probs)
    rate = np.fromiter((segment_rates[s] for s in seg), dtype=float, count=n_customers)
    arpu_mu = np.fromiter((segment_arpu[s] for s in seg), dtype=float, count=n_customers)
    arpu = np.maximum(rng.normal(arpu_mu, arpu_mu * 0.05), 1.0)
    churned = (rng.random(n_customers) < rate).astype(int)
    return pd.DataFrame(
        {
            "segment": pd.Categorical(seg, categories=keys),
            "arpu": arpu,
            "churned": churned,
            "churned_mrr": arpu * churned,
        }
    )


def aggregate_metric(df: pd.DataFrame) -> dict[str, float]:
    return {
        "churn_rate": float(df["churned"].mean()),
        "churned_mrr": float(df["churned_mrr"].sum()),
        "avg_arpu": float(df["arpu"].mean()),
    }


def composition_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("segment", observed=True)
        .agg(
            share=("churned", "size"),
            churn_rate=("churned", "mean"),
            avg_arpu=("arpu", "mean"),
            churned_mrr=("churned_mrr", "sum"),
        )
        .assign(share=lambda d: d["share"] / d["share"].sum())
    )
