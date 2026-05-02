"""Data Generating Process for the SaaS churn scenario in
``doc/metric_tree_complete_guide.md`` §7.2.

The construction is intentional:

- The TRUE cause of churn is the acquisition channel (Partner ≈ 22%,
  Organic/Paid ≈ 5–10%).
- The Region dimension carries spurious signal because EMEA over-represents
  Partner customers — this is the "compositional trap" that misleads tree
  decompositions starting from Region.
- The Segment dimension is irrelevant in the COUNT sense (churn rate is
  channel-driven, not segment-driven) but dominates in the DOLLAR sense
  because Enterprise ARPU is ~10× SMB. This reproduces the article's
  count-vs-dollar flip.

Default parameters are tuned so that for the default seed and population
size the binary WOE for Partner is close to −0.86 and the dollar-weighted
WOE for Enterprise is close to +1.48.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

REGIONS: tuple[str, ...] = ("NA", "EMEA", "APAC")
SEGMENTS: tuple[str, ...] = ("SMB", "Mid-Market", "Enterprise")
CHANNELS: tuple[str, ...] = ("Organic", "Paid", "Partner")


@dataclass(frozen=True)
class DGPParams:
    """Parameters of the DGP. All distributions are sampled independently
    except for ``channel``, which is conditioned on ``region`` to inject the
    EMEA/Partner correlation."""

    n_customers: int = 5900

    region_weights: dict[str, float] = field(
        default_factory=lambda: {"NA": 0.40, "EMEA": 0.38, "APAC": 0.22}
    )
    segment_weights: dict[str, float] = field(
        default_factory=lambda: {"SMB": 0.70, "Mid-Market": 0.24, "Enterprise": 0.06}
    )
    channel_weights_by_region: dict[str, dict[str, float]] = field(
        default_factory=lambda: {
            "NA":   {"Organic": 0.55, "Paid": 0.30, "Partner": 0.15},
            "EMEA": {"Organic": 0.40, "Paid": 0.30, "Partner": 0.30},
            "APAC": {"Organic": 0.55, "Paid": 0.40, "Partner": 0.05},
        }
    )
    churn_rate_by_channel: dict[str, float] = field(
        default_factory=lambda: {"Organic": 0.078, "Paid": 0.090, "Partner": 0.22}
    )
    arpu_mean_by_segment: dict[str, float] = field(
        default_factory=lambda: {"SMB": 40.0, "Mid-Market": 180.0, "Enterprise": 450.0}
    )
    arpu_sd_by_segment: dict[str, float] = field(
        default_factory=lambda: {"SMB": 5.0, "Mid-Market": 15.0, "Enterprise": 40.0}
    )


def _normalized(weights: dict[str, float]) -> tuple[list[str], np.ndarray]:
    keys = list(weights.keys())
    probs = np.array([weights[k] for k in keys], dtype=float)
    return keys, probs / probs.sum()


def generate_customers(
    params: DGPParams | None = None,
    seed: int = 0,
) -> pd.DataFrame:
    """Generate a synthetic customer table.

    Returns a DataFrame with columns:
    ``customer_id, region, segment, channel, arpu, churned, churned_mrr``.
    Categorical columns use the canonical orderings in :data:`REGIONS`,
    :data:`SEGMENTS`, :data:`CHANNELS`.
    """
    p = params or DGPParams()
    rng = np.random.default_rng(seed)
    n = p.n_customers

    region_keys, region_probs = _normalized(p.region_weights)
    region = rng.choice(region_keys, size=n, p=region_probs)

    segment_keys, segment_probs = _normalized(p.segment_weights)
    segment = rng.choice(segment_keys, size=n, p=segment_probs)

    channel = np.empty(n, dtype=object)
    for r in region_keys:
        mask = region == r
        if not mask.any():
            continue
        ch_keys, ch_probs = _normalized(p.channel_weights_by_region[r])
        channel[mask] = rng.choice(ch_keys, size=int(mask.sum()), p=ch_probs)

    arpu = np.zeros(n, dtype=float)
    for s in segment_keys:
        mask = segment == s
        if not mask.any():
            continue
        mu = p.arpu_mean_by_segment[s]
        sigma = p.arpu_sd_by_segment[s]
        draws = rng.normal(mu, sigma, size=int(mask.sum()))
        arpu[mask] = np.maximum(draws, 1.0)

    churn_p = np.fromiter(
        (p.churn_rate_by_channel[c] for c in channel), dtype=float, count=n
    )
    churned = (rng.random(n) < churn_p).astype(int)

    df = pd.DataFrame(
        {
            "customer_id": np.arange(n),
            "region": pd.Categorical(region, categories=list(REGIONS)),
            "segment": pd.Categorical(segment, categories=list(SEGMENTS)),
            "channel": pd.Categorical(channel, categories=list(CHANNELS)),
            "arpu": arpu,
            "churned": churned,
        }
    )
    df["churned_mrr"] = df["arpu"] * df["churned"]
    return df


def summarize_population(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Return a dict of small summary tables, useful for sanity checks."""
    summaries: dict[str, pd.DataFrame] = {}

    summaries["by_channel"] = (
        df.groupby("channel", observed=True)
        .agg(
            n=("customer_id", "size"),
            churn_rate=("churned", "mean"),
            churned_mrr=("churned_mrr", "sum"),
        )
        .assign(share=lambda d: d["n"] / d["n"].sum())
    )
    summaries["by_region"] = (
        df.groupby("region", observed=True)
        .agg(
            n=("customer_id", "size"),
            churn_rate=("churned", "mean"),
            churned_mrr=("churned_mrr", "sum"),
        )
        .assign(share=lambda d: d["n"] / d["n"].sum())
    )
    summaries["by_segment"] = (
        df.groupby("segment", observed=True)
        .agg(
            n=("customer_id", "size"),
            churn_rate=("churned", "mean"),
            churned_mrr=("churned_mrr", "sum"),
            arpu_mean=("arpu", "mean"),
        )
        .assign(share=lambda d: d["n"] / d["n"].sum())
    )
    return summaries
