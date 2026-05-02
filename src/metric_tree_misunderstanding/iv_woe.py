"""IV (Information Value) and WOE (Weight of Evidence) computation.

Two forms appear in the article:

1. Binary target form (§9.2): the classical credit-scoring formula
   ``WOE = ln(non-event share / event share)``,
   ``IV = Σ (NE_share − E_share) × WOE``.

2. Continuous / arbitrary-denominator form (§10.2 and §11):
   ``WOE = ln(value share / weight share)``,
   ``IV = Σ (V_share − W_share) × WOE``,
   where ``value`` and ``weight`` are any non-negative columns. Setting the
   weight to customer count reproduces the dollar version of §10.4; setting it
   to active MRR or CAC reproduces the variants in §11.

Both forms reduce to the same engine (:func:`compute_woe_iv`) — only the
choice of numerator/denominator differs.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd


def compute_woe_iv(
    df: pd.DataFrame,
    dim_col: str,
    numerator_col: str,
    denominator_col: str,
    smoothing: float = 0.0,
) -> tuple[pd.DataFrame, float]:
    """Generic engine.

    For each category of ``dim_col``, computes the share of ``numerator_col``
    and ``denominator_col``, then ``WOE = ln(num_share / den_share)`` and
    ``iv_contrib = (num_share − den_share) × WOE``. Returns a per-category
    table and the total IV.

    ``smoothing`` adds a small constant to each cell of numerator and
    denominator before normalization to keep the log finite when an empty
    category appears. Use ``0.0`` for the article's exact formula.
    """
    grouped = df.groupby(dim_col, observed=True)[[numerator_col, denominator_col]].sum()
    num = grouped[numerator_col].astype(float) + smoothing
    den = grouped[denominator_col].astype(float) + smoothing
    num_share = num / num.sum()
    den_share = den / den.sum()
    woe = np.log(num_share / den_share)
    iv_contrib = (num_share - den_share) * woe
    table = pd.DataFrame(
        {
            "n_numerator": grouped[numerator_col].astype(float),
            "n_denominator": grouped[denominator_col].astype(float),
            "num_share": num_share,
            "den_share": den_share,
            "woe": woe,
            "iv_contrib": iv_contrib,
        }
    )
    return table, float(iv_contrib.sum())


def compute_woe_iv_binary(
    df: pd.DataFrame,
    dim_col: str,
    event_col: str,
    smoothing: float = 0.0,
) -> tuple[pd.DataFrame, float]:
    """Binary form, matching §9.2.

    ``event_col`` must be 0/1. Categories where the event is *over*-represented
    receive negative WOE; under-represented categories receive positive WOE.
    """
    work = df[[dim_col, event_col]].copy()
    work["_non_event"] = 1 - work[event_col].astype(int)
    table, iv = compute_woe_iv(
        work,
        dim_col=dim_col,
        numerator_col="_non_event",
        denominator_col=event_col,
        smoothing=smoothing,
    )
    return (
        table.rename(
            columns={
                "n_numerator": "n_non_event",
                "n_denominator": "n_event",
                "num_share": "non_event_share",
                "den_share": "event_share",
            }
        ),
        iv,
    )


def compute_woe_iv_continuous(
    df: pd.DataFrame,
    dim_col: str,
    value_col: str,
    weight_col: str | None = None,
    smoothing: float = 0.0,
) -> tuple[pd.DataFrame, float]:
    """Continuous form, matching §10.2 and §11.

    ``value_col`` is what you care about losing (e.g. churned MRR).
    ``weight_col`` is the fairness denominator (customer count by default;
    can be set to active MRR, CAC, etc.). Categories that concentrate value
    relative to weight receive positive WOE.
    """
    cols = [dim_col, value_col]
    work = df[cols].copy()
    if weight_col is None:
        work["_count"] = 1.0
        weight_col = "_count"
    else:
        work[weight_col] = df[weight_col]
    table, iv = compute_woe_iv(
        work,
        dim_col=dim_col,
        numerator_col=value_col,
        denominator_col=weight_col,
        smoothing=smoothing,
    )
    return (
        table.rename(
            columns={
                "n_numerator": "value",
                "n_denominator": "weight",
                "num_share": "value_share",
                "den_share": "weight_share",
            }
        ),
        iv,
    )


def rank_dimensions_binary(
    df: pd.DataFrame,
    dim_cols: Iterable[str],
    event_col: str,
    smoothing: float = 0.0,
) -> pd.DataFrame:
    """Compute IV for each dimension under the binary target and return a
    table sorted by IV descending. Useful for §9.3 and §13."""
    rows = []
    for col in dim_cols:
        _, iv = compute_woe_iv_binary(df, col, event_col, smoothing=smoothing)
        rows.append({"dimension": col, "iv": iv})
    return pd.DataFrame(rows).sort_values("iv", ascending=False).reset_index(drop=True)


def rank_dimensions_continuous(
    df: pd.DataFrame,
    dim_cols: Iterable[str],
    value_col: str,
    weight_col: str | None = None,
    smoothing: float = 0.0,
) -> pd.DataFrame:
    """Compute IV for each dimension under a continuous (value/weight)
    target and return a table sorted by IV descending. Used to reproduce the
    dollar-flip in §10.3 and the denominator-swap demos in §11."""
    rows = []
    for col in dim_cols:
        _, iv = compute_woe_iv_continuous(
            df, col, value_col=value_col, weight_col=weight_col, smoothing=smoothing
        )
        rows.append({"dimension": col, "iv": iv})
    return pd.DataFrame(rows).sort_values("iv", ascending=False).reset_index(drop=True)
