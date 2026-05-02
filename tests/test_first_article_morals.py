"""Verify the structural claims of the first article (§3–§5)."""

from __future__ import annotations

import pytest

from metric_tree_misunderstanding.experiments import (
    run_exp01_spurious_correlation,
    run_exp02_hidden_tradeoff,
    run_exp03_elasticity_roi,
    run_exp06_mix_shift,
)


def test_exp01_independent_levers_still_correlate_with_product():
    """A = B × C drives high marginal corr(A,B), corr(A,C) even when
    corr(B,C) ≈ 0. This is the §3.1 trick."""
    out = run_exp01_spurious_correlation(seed=0)
    assert abs(out["corr_visits_rpv"]) < 0.10
    assert out["corr_sales_visits"] > 0.40
    assert out["corr_sales_rpv"] > 0.40


def test_exp02_hidden_tradeoff_under_negative_rho():
    """When B and C are *negatively* correlated, the multiplicative tree
    still shows positive child→parent links — the trade-off is hidden."""
    out = run_exp02_hidden_tradeoff(seed=0)
    assert out["neg_corr_visits_rpv"] < -0.5
    # sales↔rpv stays positive (or at worst near zero) even with strong
    # negative sibling correlation
    assert out["neg_corr_sales_rpv"] > 0.0


def test_exp03_roi_flips_against_elasticity():
    """RPV has higher elasticity, but the cheaper Visits campaign wins on
    ROI. §5.1's worked example."""
    out = run_exp03_elasticity_roi()
    assert out["leader_by_elasticity"] == "rpv"
    assert out["leader_by_roi"] == "visits"


def test_exp06_mix_shift_moves_aggregate_with_fixed_rates():
    """Holding per-segment rates identical, just shifting Enterprise's
    composition share moves the aggregate Churn MRR substantially. §4.2 /
    §12.2."""
    out = run_exp06_mix_shift(seed=0)
    rates = out["rates_unchanged"]
    assert len(set(rates.values())) == 1, "per-segment rates should all be equal"
    # composition shift drives a >20% change in churned MRR
    assert abs(out["delta_churned_mrr_pct"]) > 0.20
