"""Reproduce the dollar-weighted IV/WOE numbers from §10.3:

- The winning dimension flips from Channel to Segment.
- Enterprise WOE ≈ +1.48.

And verify the §11.2 claim: swapping the denominator from customer count
to active MRR collapses Enterprise's apparent risk.
"""

from __future__ import annotations

import pytest

from metric_tree_misunderstanding.dgp import generate_customers
from metric_tree_misunderstanding.iv_woe import (
    compute_woe_iv_continuous,
    rank_dimensions_continuous,
)


@pytest.fixture(scope="module")
def df():
    df = generate_customers(seed=0).copy()
    df["active_mrr"] = df["arpu"] * (1 - df["churned"])
    return df


def test_segment_dimension_wins_on_dollar_iv(df):
    ranking = rank_dimensions_continuous(
        df, ["region", "channel", "segment"], "churned_mrr"
    )
    assert ranking.iloc[0]["dimension"] == "segment"


def test_enterprise_woe_close_to_148(df):
    table, _ = compute_woe_iv_continuous(df, "segment", "churned_mrr")
    woe_ent = float(table.loc["Enterprise", "woe"])
    assert woe_ent == pytest.approx(1.48, abs=0.15)


def test_enterprise_is_most_positive_woe(df):
    table, _ = compute_woe_iv_continuous(df, "segment", "churned_mrr")
    assert table["woe"].idxmax() == "Enterprise"


def test_segment_iv_dominates_channel_iv(df):
    """The flip from binary to dollar form: Segment becomes the winner."""
    ranking = rank_dimensions_continuous(
        df, ["region", "channel", "segment"], "churned_mrr"
    )
    iv = ranking.set_index("dimension")["iv"]
    assert iv["segment"] > 2 * iv["channel"]


def test_enterprise_woe_collapses_when_denominator_is_active_mrr(df):
    """§11.2 — swap denominator from customer count to active MRR; the
    'Enterprise problem' disappears because Enterprise's churn is roughly
    proportional to its revenue base."""
    table_count, _ = compute_woe_iv_continuous(df, "segment", "churned_mrr")
    table_active, _ = compute_woe_iv_continuous(
        df, "segment", "churned_mrr", weight_col="active_mrr"
    )
    woe_count = float(table_count.loc["Enterprise", "woe"])
    woe_active = float(table_active.loc["Enterprise", "woe"])
    assert woe_count > 1.0
    assert abs(woe_active) < 0.20
