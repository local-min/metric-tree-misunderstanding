"""Sequential metric-tree decomposition (the §8 procedure).

This module implements the two operations the article calls out:

- :func:`drilldown` — ranks categories of a first dimension, picks the
  worst, then ranks categories of a second dimension *within* that subset.
  Swapping the dimension order produces the §8.1 vs §8.2 contrast (EMEA
  story vs Partner story from the same data).

- :func:`anova_type1_ss` / :func:`anova_type3_ss` — sequential vs
  controlled sums of squares on a binary or numeric outcome regressed on
  one-hot encoded dimensions. The Type I result is order-dependent (§8.4),
  the Type III result is not.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class DrilldownResult:
    first_dim: str
    second_dim: str
    first_ranking: pd.DataFrame
    top_first_category: str
    second_ranking_in_top: pd.DataFrame
    headline: str


def drilldown(
    df: pd.DataFrame,
    first_dim: str,
    second_dim: str,
    event_col: str = "churned",
    value_col: str | None = None,
) -> DrilldownResult:
    """Two-step sequential drilldown.

    For each category of ``first_dim`` compute the count and rate of
    ``event_col`` (or the sum and mean of ``value_col`` if given). The top
    category by count/value is then drilled into along ``second_dim``.

    The resulting "headline" string is the kind of one-line takeaway a
    metric-tree presentation would produce — the article's whole point is
    that swapping ``first_dim`` ↔ ``second_dim`` produces a *different*
    headline from the same data.
    """
    if value_col is None:
        first_ranking = (
            df.groupby(first_dim, observed=True)
            .agg(n=(event_col, "size"), n_event=(event_col, "sum"))
            .assign(rate=lambda d: d["n_event"] / d["n"])
            .assign(share_of_event=lambda d: d["n_event"] / d["n_event"].sum())
            .sort_values("n_event", ascending=False)
        )
        top = str(first_ranking.index[0])
        sub = df[df[first_dim] == top]
        second_ranking = (
            sub.groupby(second_dim, observed=True)
            .agg(n=(event_col, "size"), n_event=(event_col, "sum"))
            .assign(rate=lambda d: d["n_event"] / d["n"])
            .assign(share_of_event=lambda d: d["n_event"] / d["n_event"].sum())
            .sort_values("n_event", ascending=False)
        )
        headline = (
            f"{top} accounts for "
            f"{first_ranking.loc[top, 'share_of_event']:.1%} of all events "
            f"(rate {first_ranking.loc[top, 'rate']:.1%}); "
            f"within {top} the leading {second_dim} is "
            f"{second_ranking.index[0]}."
        )
    else:
        first_ranking = (
            df.groupby(first_dim, observed=True)
            .agg(value=(value_col, "sum"), n=(value_col, "size"))
            .assign(share_of_value=lambda d: d["value"] / d["value"].sum())
            .sort_values("value", ascending=False)
        )
        top = str(first_ranking.index[0])
        sub = df[df[first_dim] == top]
        second_ranking = (
            sub.groupby(second_dim, observed=True)
            .agg(value=(value_col, "sum"), n=(value_col, "size"))
            .assign(share_of_value=lambda d: d["value"] / d["value"].sum())
            .sort_values("value", ascending=False)
        )
        headline = (
            f"{top} captures "
            f"{first_ranking.loc[top, 'share_of_value']:.1%} of total {value_col}; "
            f"within {top} the leading {second_dim} is "
            f"{second_ranking.index[0]}."
        )

    return DrilldownResult(
        first_dim=first_dim,
        second_dim=second_dim,
        first_ranking=first_ranking,
        top_first_category=top,
        second_ranking_in_top=second_ranking,
        headline=headline,
    )


def _ss_total(y: np.ndarray) -> float:
    return float(np.sum((y - y.mean()) ** 2))


def _ss_residual(y: np.ndarray, X: np.ndarray) -> float:
    """Residual SS after regressing y on X (with intercept)."""
    X1 = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    return float(np.sum(resid**2))


def _onehot(df: pd.DataFrame, col: str) -> np.ndarray:
    """One-hot encode dropping the first level (reference)."""
    dummies = pd.get_dummies(df[col].astype("category"), drop_first=True, dtype=float)
    return dummies.to_numpy()


def anova_type1_ss(
    df: pd.DataFrame, target: str, dims: Sequence[str]
) -> pd.DataFrame:
    """Sequential (Type I) sum of squares.

    Returns the incremental reduction in residual SS as each dimension in
    ``dims`` is added. The result is *order-dependent*: swapping the order
    in ``dims`` redistributes the variance among the variables. This is the
    statistical mirror of the §8.1 vs §8.2 contrast.
    """
    y = df[target].to_numpy(dtype=float)
    ss_total = _ss_total(y)
    ss_prev = ss_total

    rows = []
    X_blocks: list[np.ndarray] = []
    for dim in dims:
        X_blocks.append(_onehot(df, dim))
        X = np.concatenate(X_blocks, axis=1) if X_blocks else np.zeros((len(y), 0))
        ss_current = _ss_residual(y, X)
        delta = ss_prev - ss_current
        rows.append(
            {
                "dimension": dim,
                "incremental_ss": delta,
                "incremental_share": delta / ss_total if ss_total else 0.0,
                "remaining_residual_ss": ss_current,
            }
        )
        ss_prev = ss_current
    return pd.DataFrame(rows)


def anova_type3_ss(
    df: pd.DataFrame, target: str, dims: Sequence[str]
) -> pd.DataFrame:
    """Partial (Type III) sum of squares.

    For each dimension, measures the increase in residual SS when that
    single dimension is *removed* from the full model (keeping all others).
    Order-independent.
    """
    y = df[target].to_numpy(dtype=float)
    ss_total = _ss_total(y)
    full_blocks = [_onehot(df, d) for d in dims]
    X_full = np.concatenate(full_blocks, axis=1) if full_blocks else np.zeros((len(y), 0))
    ss_full = _ss_residual(y, X_full)

    rows = []
    for i, dim in enumerate(dims):
        without = [b for j, b in enumerate(full_blocks) if j != i]
        X_without = (
            np.concatenate(without, axis=1) if without else np.zeros((len(y), 0))
        )
        ss_without = _ss_residual(y, X_without)
        delta = ss_without - ss_full
        rows.append(
            {
                "dimension": dim,
                "partial_ss": delta,
                "partial_share": delta / ss_total if ss_total else 0.0,
            }
        )
    return pd.DataFrame(rows)
