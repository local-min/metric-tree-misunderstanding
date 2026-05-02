"""§8 — same data, different drilldown orders, different headlines."""

from __future__ import annotations

import pytest

from metric_tree_misunderstanding.dgp import generate_customers
from metric_tree_misunderstanding.tree import (
    anova_type1_ss,
    anova_type3_ss,
    drilldown,
)


@pytest.fixture(scope="module")
def df():
    return generate_customers(seed=0)


def test_region_first_picks_emea(df):
    result = drilldown(df, "region", "channel")
    assert result.top_first_category == "EMEA"


def test_channel_first_picks_partner(df):
    result = drilldown(df, "channel", "region")
    assert result.top_first_category == "Partner"


def test_drilldown_headlines_disagree(df):
    region_first = drilldown(df, "region", "channel").headline
    channel_first = drilldown(df, "channel", "region").headline
    assert region_first != channel_first
    assert "EMEA" in region_first
    assert "Partner" in channel_first


def test_anova_type1_first_variable_absorbs_more(df):
    """§8.4 — Type I SS gives the first-entered variable an inflated
    contribution. Region's incremental SS should be much larger when it
    enters first than when it enters second."""
    region_first = anova_type1_ss(
        df, "churned", ["region", "channel", "segment"]
    ).set_index("dimension")
    channel_first = anova_type1_ss(
        df, "churned", ["channel", "region", "segment"]
    ).set_index("dimension")

    region_when_first = float(region_first.loc["region", "incremental_ss"])
    region_when_second = float(channel_first.loc["region", "incremental_ss"])
    # When EMEA over-represents Partner, region carries genuine residual
    # signal even after controlling for channel — but its incremental SS
    # still drops by an order of magnitude when entered second instead of
    # first. That's the §8.4 order-dependence claim.
    assert region_when_first > 10 * region_when_second + 1e-6


def test_anova_type3_is_order_invariant(df):
    """Type III SS does not depend on the order of dims."""
    a = anova_type3_ss(df, "churned", ["region", "channel", "segment"]).set_index(
        "dimension"
    )["partial_ss"]
    b = anova_type3_ss(df, "churned", ["channel", "segment", "region"]).set_index(
        "dimension"
    )["partial_ss"]
    for dim in ["region", "channel", "segment"]:
        assert float(a[dim]) == pytest.approx(float(b[dim]), rel=1e-6, abs=1e-6)
