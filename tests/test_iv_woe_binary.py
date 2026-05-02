"""Reproduce the binary IV/WOE numbers from §9.3:

- Channel dimension wins on IV.
- Partner WOE ≈ −0.858.
- Segment IV is essentially zero.
"""

from __future__ import annotations

import pytest

from metric_tree_misunderstanding.dgp import generate_customers
from metric_tree_misunderstanding.iv_woe import (
    compute_woe_iv_binary,
    rank_dimensions_binary,
)


@pytest.fixture(scope="module")
def df():
    return generate_customers(seed=0)


def test_channel_dimension_wins_on_iv(df):
    ranking = rank_dimensions_binary(
        df, ["region", "channel", "segment"], "churned"
    )
    assert ranking.iloc[0]["dimension"] == "channel"


def test_partner_woe_close_to_minus_086(df):
    table, _ = compute_woe_iv_binary(df, "channel", "churned")
    woe_partner = float(table.loc["Partner", "woe"])
    assert woe_partner == pytest.approx(-0.86, abs=0.10)


def test_segment_iv_is_near_zero(df):
    _, iv_segment = compute_woe_iv_binary(df, "segment", "churned")
    assert iv_segment < 0.01


def test_partner_woe_is_most_negative(df):
    table, _ = compute_woe_iv_binary(df, "channel", "churned")
    assert table["woe"].idxmin() == "Partner"


def test_iv_value_above_region(df):
    """Channel IV should clearly dominate Region IV (the compositional
    trap is real but small after independent-dimension evaluation)."""
    ranking = rank_dimensions_binary(
        df, ["region", "channel", "segment"], "churned"
    )
    iv_channel = float(ranking.set_index("dimension").loc["channel", "iv"])
    iv_region = float(ranking.set_index("dimension").loc["region", "iv"])
    assert iv_channel > 5 * iv_region
