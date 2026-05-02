"""Orchestration of the 12 numerical experiments.

Each ``run_expNN_*`` function:

- Takes a small set of parameters (almost always just ``seed``).
- Returns a plain ``dict`` whose keys are tables, scalars, or short strings.
- Performs *no* plotting and *no* printing; the showcase notebooks layer
  matplotlib on top.

The mapping to the article is documented in the docstrings: experiments
01–06 are from the first article (the metric-tree critique), 07–12 are
from the second article (the IV/WOE alternative).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .cohort import aggregate_view, cohort_view, generate_cohort_panel
from .dgp import DGPParams, generate_customers
from .elasticity import (
    MultiplicativeModel,
    correlation_matrix,
    fit_loglog_elasticities,
    roi_table,
    simulate,
)
from .iv_woe import (
    compute_woe_iv_binary,
    compute_woe_iv_continuous,
    rank_dimensions_binary,
    rank_dimensions_continuous,
)
from .mix_shift import aggregate_metric, composition_breakdown, synthesize_period
from .stats import (
    TimeSeriesParams,
    bootstrap_ci,
    control_band,
    is_anomaly,
    simulate_metric,
)
from .tree import anova_type1_ss, anova_type3_ss, drilldown


# ---------------------------------------------------------------------------
# Article 1: the metric-tree critique
# ---------------------------------------------------------------------------


def run_exp01_spurious_correlation(n: int = 4000, seed: int = 0) -> dict[str, Any]:
    """§3.1 — ``A = B × C`` forces high corr(A,B) and corr(A,C) even when
    B and C are independent. The high correlations do *not* validate the
    decomposition; they only confirm multiplication is multiplication."""
    independent = simulate(
        n, MultiplicativeModel(beta_visits=1.0, beta_rpv=1.0, noise_sd=0.0),
        rho=0.0, seed=seed,
    )
    corr = correlation_matrix(independent)
    return {
        "description": "Visits ⊥ RPV by construction; sales = visits × rpv.",
        "corr_matrix": corr,
        "corr_visits_rpv": float(corr.loc["visits", "rpv"]),
        "corr_sales_visits": float(corr.loc["sales", "visits"]),
        "corr_sales_rpv": float(corr.loc["sales", "rpv"]),
        "moral": (
            "corr(sales, visits) and corr(sales, rpv) are both ~0.5–0.8 "
            "while corr(visits, rpv) ≈ 0. The high marginal correlations "
            "are an artifact of the multiplicative identity."
        ),
    }


def run_exp02_hidden_tradeoff(n: int = 4000, seed: int = 0) -> dict[str, Any]:
    """§3.3 — When sibling levers are negatively correlated (a discount
    drives visits up but RPV down), the multiplicative tree shows two
    independently-moving children and hides the trade-off."""
    rho_neg = -0.7
    neg = simulate(n, MultiplicativeModel(), rho=rho_neg, seed=seed)
    zero = simulate(n, MultiplicativeModel(), rho=0.0, seed=seed)
    return {
        "rho_neg_input": rho_neg,
        "neg_corr_matrix": correlation_matrix(neg),
        "zero_corr_matrix": correlation_matrix(zero),
        "neg_corr_visits_rpv": float(neg[["visits", "rpv"]].corr().iloc[0, 1]),
        "zero_corr_visits_rpv": float(zero[["visits", "rpv"]].corr().iloc[0, 1]),
        "neg_corr_sales_visits": float(neg[["sales", "visits"]].corr().iloc[0, 1]),
        "neg_corr_sales_rpv": float(neg[["sales", "rpv"]].corr().iloc[0, 1]),
        "moral": (
            "Strong negative corr(visits, rpv) coexists with positive "
            "corr(sales, visits) and corr(sales, rpv) — the tree shows "
            "the child→parent links but never surfaces the sibling link."
        ),
    }


def run_exp03_elasticity_roi() -> dict[str, Any]:
    """§3.2 and §5.1 — Equal-looking branches can have very different
    elasticities, and ROI flips ranks once cost is layered in."""
    elasticities = {"visits": 0.4, "rpv": 0.8}
    table = roi_table(
        elasticities=elasticities,
        baseline_revenue=10_000_000.0,
        cost_by_lever={"visits": 25_000.0, "rpv": 500_000.0},
    )
    return {
        "elasticities": elasticities,
        "roi_table": table,
        "leader_by_elasticity": str(table["elasticity"].idxmax()),
        "leader_by_roi": str(table["roi"].idxmax()),
        "moral": (
            "RPV has 2× the elasticity of Visits but 20× the cost — the "
            "ROI ranking inverts. The tree visualization does not contain "
            "the cost dimension that makes this decision."
        ),
    }


def run_exp04_cohort_blindness(seed: int = 0) -> dict[str, Any]:
    """§3.4 — Period-level aggregates collapse very different cohorts
    (new / mature / at-risk) into a single average, hiding which segment
    drives the headline."""
    df = generate_cohort_panel(seed=seed)
    return {
        "aggregate": aggregate_view(df),
        "cohort_breakdown": cohort_view(df),
        "moral": (
            "The period aggregate (~10% churn) is a weighted average of "
            "very different cohort behaviors (4–5% for new/mature, ~40% "
            "for at-risk). A metric tree presents only the average."
        ),
    }


def run_exp05_natural_variation(seed: int = 0) -> dict[str, Any]:
    """§4.1 — A snapshot dip needs to be tested against the natural
    variation band before it is treated as a signal."""
    inject = TimeSeriesParams(drop_at=24, drop_size=0.04)
    benign = TimeSeriesParams(drop_at=None)
    ts_inject = simulate_metric(inject, seed=seed)
    ts_benign = simulate_metric(benign, seed=seed)
    band_inject = control_band(ts_inject.iloc[:18])
    band_benign = control_band(ts_benign.iloc[:18])
    return {
        "ts_with_injected_dip": ts_inject,
        "ts_pure_noise": ts_benign,
        "band_history_inject": band_inject,
        "band_history_benign": band_benign,
        "injected_drop_is_anomalous": is_anomaly(
            float(ts_inject.iloc[24]["value"]), band_inject
        ),
        "comparable_pure_noise_anomalous": is_anomaly(
            float(ts_benign.iloc[24]["value"]), band_benign
        ),
        "moral": (
            "A 4% drop falls inside the ±2σ band of natural fluctuation. "
            "Without that test the tree triggers an RCA on noise."
        ),
    }


def run_exp06_mix_shift(seed: int = 0) -> dict[str, Any]:
    """§4.2 / §12.2 — Holding all per-segment rates *fixed* and only
    changing segment composition moves the aggregate metric. The tree
    cannot tell that nothing operationally changed."""
    rates = {"SMB": 0.06, "Mid-Market": 0.06, "Enterprise": 0.06}
    arpu = {"SMB": 40.0, "Mid-Market": 180.0, "Enterprise": 450.0}
    shares_t0 = {"SMB": 0.70, "Mid-Market": 0.25, "Enterprise": 0.05}
    shares_t1 = {"SMB": 0.55, "Mid-Market": 0.30, "Enterprise": 0.15}
    period_t0 = synthesize_period(shares_t0, rates, arpu, n_customers=6000, seed=seed)
    period_t1 = synthesize_period(shares_t1, rates, arpu, n_customers=6000, seed=seed + 1)
    agg_t0 = aggregate_metric(period_t0)
    agg_t1 = aggregate_metric(period_t1)
    return {
        "shares_t0": shares_t0,
        "shares_t1": shares_t1,
        "rates_unchanged": rates,
        "aggregate_t0": agg_t0,
        "aggregate_t1": agg_t1,
        "delta_churned_mrr_pct": (agg_t1["churned_mrr"] / agg_t0["churned_mrr"] - 1.0),
        "composition_t0": composition_breakdown(period_t0),
        "composition_t1": composition_breakdown(period_t1),
        "moral": (
            "Per-segment churn rates are identical across periods. The "
            "aggregate Churn MRR moves substantially because Enterprise "
            "share grew from 5% to 15%. Nothing operational changed."
        ),
    }


# ---------------------------------------------------------------------------
# Article 2: the IV/WOE alternative
# ---------------------------------------------------------------------------


def run_exp07_order_dependence(seed: int = 0) -> dict[str, Any]:
    """§8 — Same data, two drilldown orders, two different headlines.
    The Type I sums of squares confirm the structural order-dependence;
    Type III sums show the order-free attribution."""
    df = generate_customers(seed=seed)
    region_first = drilldown(df, "region", "channel")
    channel_first = drilldown(df, "channel", "region")
    return {
        "region_first_headline": region_first.headline,
        "channel_first_headline": channel_first.headline,
        "region_first_first_ranking": region_first.first_ranking,
        "channel_first_first_ranking": channel_first.first_ranking,
        "anova_type1_region_first": anova_type1_ss(
            df, "churned", ["region", "channel", "segment"]
        ),
        "anova_type1_channel_first": anova_type1_ss(
            df, "churned", ["channel", "region", "segment"]
        ),
        "anova_type3": anova_type3_ss(df, "churned", ["region", "channel", "segment"]),
        "moral": (
            "Region-first vs Channel-first produce two different "
            "diagnoses ('EMEA problem' vs 'Partner problem') from the "
            "same data. Type I SS shows the same order-dependence; "
            "Type III SS produces a single, order-free attribution."
        ),
    }


def run_exp08_iv_woe_binary(seed: int = 0) -> dict[str, Any]:
    """§9 — Binary-target IV/WOE. Channel wins decisively; the worst
    category is Partner with WOE ≈ −0.86. Order-free."""
    df = generate_customers(seed=seed)
    iv_ranking = rank_dimensions_binary(df, ["region", "channel", "segment"], "churned")
    channel_table, channel_iv = compute_woe_iv_binary(df, "channel", "churned")
    region_table, _ = compute_woe_iv_binary(df, "region", "churned")
    segment_table, _ = compute_woe_iv_binary(df, "segment", "churned")
    return {
        "iv_ranking": iv_ranking,
        "channel_woe_table": channel_table,
        "region_woe_table": region_table,
        "segment_woe_table": segment_table,
        "channel_iv": channel_iv,
        "partner_woe": float(channel_table.loc["Partner", "woe"]),
        "moral": (
            f"Channel IV ({channel_iv:.3f}) dominates Region and Segment. "
            f"Partner WOE = {float(channel_table.loc['Partner', 'woe']):+.3f} "
            "marks Partner as over-represented in churn — order-free."
        ),
    }


def run_exp09_iv_woe_continuous(seed: int = 0) -> dict[str, Any]:
    """§10 — Switch the target from churn count to churned MRR. The
    winning dimension flips to Segment with Enterprise WOE ≈ +1.48."""
    df = generate_customers(seed=seed)
    iv_ranking = rank_dimensions_continuous(
        df, ["region", "channel", "segment"], "churned_mrr"
    )
    segment_table, segment_iv = compute_woe_iv_continuous(df, "segment", "churned_mrr")
    channel_table, _ = compute_woe_iv_continuous(df, "channel", "churned_mrr")
    region_table, _ = compute_woe_iv_continuous(df, "region", "churned_mrr")
    return {
        "iv_ranking": iv_ranking,
        "segment_woe_table": segment_table,
        "channel_woe_table": channel_table,
        "region_woe_table": region_table,
        "segment_iv": segment_iv,
        "enterprise_woe": float(segment_table.loc["Enterprise", "woe"]),
        "moral": (
            "On dollar-weighted IV/WOE the leading dimension flips from "
            "Channel to Segment; Enterprise WOE is the highest positive "
            "value. Same data, different question, different answer."
        ),
    }


def run_exp10_hotspot_intersection(seed: int = 0) -> dict[str, Any]:
    """§10.4 — Intersect the binary winner (Partner) with the dollar
    winner (Enterprise). The cell is small but disproportionately costly."""
    df = generate_customers(seed=seed)
    total_customers = len(df)
    total_churned_mrr = float(df["churned_mrr"].sum())
    hot = df[(df["channel"] == "Partner") & (df["segment"] == "Enterprise")]
    return {
        "n_total_customers": total_customers,
        "n_hotspot_customers": int(len(hot)),
        "hotspot_share_of_customers": float(len(hot) / total_customers),
        "hotspot_churn_rate": float(hot["churned"].mean()) if len(hot) else 0.0,
        "hotspot_share_of_churn_count": float(
            hot["churned"].sum() / df["churned"].sum()
        ),
        "hotspot_share_of_churned_mrr": float(
            hot["churned_mrr"].sum() / total_churned_mrr
        ),
        "moral": (
            "Partner × Enterprise is a tiny share of the customer base "
            "but absorbs a disproportionate slice of churned MRR. "
            "Tree-style sequential drilldown cannot surface this "
            "intersection from a single decomposition path."
        ),
    }


def run_exp11_denominator_swap(seed: int = 0) -> dict[str, Any]:
    """§11 — Hold the value column fixed and swap the denominator.
    Customer count → active MRR → CAC produces three different rankings;
    the same Enterprise category looks anomalous, average, or efficient
    depending on the question."""
    df = generate_customers(seed=seed).copy()
    df["active_mrr"] = df["arpu"] * (1 - df["churned"])
    df["cac_proxy"] = df["arpu"] * 6.0  # toy CAC ≈ 6 months ARPU

    by_count = rank_dimensions_continuous(
        df, ["region", "channel", "segment"], "churned_mrr"
    )
    by_active = rank_dimensions_continuous(
        df,
        ["region", "channel", "segment"],
        "churned_mrr",
        weight_col="active_mrr",
    )
    by_cac = rank_dimensions_continuous(
        df,
        ["region", "channel", "segment"],
        "churned_mrr",
        weight_col="cac_proxy",
    )

    seg_count, _ = compute_woe_iv_continuous(df, "segment", "churned_mrr")
    seg_active, _ = compute_woe_iv_continuous(
        df, "segment", "churned_mrr", weight_col="active_mrr"
    )
    seg_cac, _ = compute_woe_iv_continuous(
        df, "segment", "churned_mrr", weight_col="cac_proxy"
    )

    enterprise_woes = {
        "denominator=customer_count": float(seg_count.loc["Enterprise", "woe"]),
        "denominator=active_mrr": float(seg_active.loc["Enterprise", "woe"]),
        "denominator=cac_proxy": float(seg_cac.loc["Enterprise", "woe"]),
    }

    return {
        "ranking_by_count": by_count,
        "ranking_by_active_mrr": by_active,
        "ranking_by_cac": by_cac,
        "segment_woe_by_count": seg_count,
        "segment_woe_by_active_mrr": seg_active,
        "segment_woe_by_cac": seg_cac,
        "enterprise_woe_by_denominator": enterprise_woes,
        "moral": (
            "Enterprise's apparent risk shrinks dramatically when the "
            "denominator is active MRR (it's only proportional to its "
            "revenue base). 'Correct decomposition' does not exist; "
            "different denominators answer different questions."
        ),
    }


def _params_with_uniform_partner_rate() -> DGPParams:
    """A counter-factual ``t = 0`` world in which the Partner reseller
    has *not* yet collapsed."""
    return DGPParams(
        churn_rate_by_channel={"Organic": 0.074, "Paid": 0.09, "Partner": 0.085}
    )


def run_exp12_time_inversion(seed: int = 0) -> dict[str, Any]:
    """§12.2 — At time t=0 (Partner reseller healthy) Channel does not
    dominate; at time t=1 (collapse) Channel jumps to the top of the IV
    ranking. Freezing a tree in a semantic layer encodes today's answer
    as a permanent truth."""
    df_t0 = generate_customers(params=_params_with_uniform_partner_rate(), seed=seed)
    df_t1 = generate_customers(seed=seed)
    iv_t0 = rank_dimensions_binary(
        df_t0, ["region", "channel", "segment"], "churned"
    )
    iv_t1 = rank_dimensions_binary(
        df_t1, ["region", "channel", "segment"], "churned"
    )
    return {
        "iv_t0_partner_healthy": iv_t0,
        "iv_t1_partner_collapsed": iv_t1,
        "winner_t0": str(iv_t0.iloc[0]["dimension"]),
        "winner_t1": str(iv_t1.iloc[0]["dimension"]),
        "moral": (
            "The leading dimension is data-dependent and time-dependent. "
            "A tree carved into a semantic layer in quarter Q has no "
            "claim on quarter Q+1."
        ),
    }
