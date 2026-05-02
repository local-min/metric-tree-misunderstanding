"""Plot helpers — matplotlib-only, no styling beyond defaults."""

from __future__ import annotations

from collections.abc import Iterable

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def woe_bar(table: pd.DataFrame, title: str, ax=None):
    """Bar chart of WOE values per category, signed coloring."""
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 3))
    woe = table["woe"]
    colors = ["#cc4444" if v < 0 else "#3a7a3a" for v in woe]
    ax.barh(woe.index.astype(str), woe.values, color=colors)
    ax.axvline(0, color="black", linewidth=0.5)
    ax.set_xlabel("WOE")
    ax.set_title(title)
    ax.invert_yaxis()
    return ax


def iv_bar(rank_table: pd.DataFrame, title: str, ax=None):
    """Bar chart of IV by dimension."""
    if ax is None:
        _, ax = plt.subplots(figsize=(5, 3))
    ax.barh(rank_table["dimension"].astype(str), rank_table["iv"], color="#3060a0")
    ax.set_xlabel("Information Value")
    ax.set_title(title)
    ax.invert_yaxis()
    return ax


def control_chart(
    df: pd.DataFrame,
    band: dict[str, float],
    highlight_period: int | None = None,
    title: str = "",
    ax=None,
):
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 3))
    ax.plot(df["period"], df["value"], marker="o", linewidth=1, color="#1f4e8c")
    ax.axhline(band["mean"], color="black", linestyle="--", linewidth=0.7)
    ax.axhline(band["upper"], color="grey", linestyle=":", linewidth=0.7)
    ax.axhline(band["lower"], color="grey", linestyle=":", linewidth=0.7)
    ax.fill_between(df["period"], band["lower"], band["upper"], alpha=0.08, color="grey")
    if highlight_period is not None:
        v = df.loc[df["period"] == highlight_period, "value"].iloc[0]
        ax.scatter([highlight_period], [v], color="red", zorder=5)
    ax.set_xlabel("period")
    ax.set_ylabel("value")
    ax.set_title(title)
    return ax


def scatter_with_corr(x, y, xlabel: str, ylabel: str, title: str = "", ax=None):
    if ax is None:
        _, ax = plt.subplots(figsize=(4, 4))
    ax.scatter(x, y, s=8, alpha=0.4)
    rho = float(np.corrcoef(x, y)[0, 1])
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(f"{title}\nρ = {rho:+.3f}")
    return ax


def grouped_bars(
    df: pd.DataFrame,
    value_col: str,
    group_cols: Iterable[str],
    title: str = "",
    ax=None,
):
    """Stacked / side-by-side bars for multi-dimensional aggregates."""
    if ax is None:
        _, ax = plt.subplots(figsize=(6, 3))
    df.plot(kind="bar", y=value_col, ax=ax)
    ax.set_title(title)
    ax.set_xlabel("/".join(group_cols))
    return ax
