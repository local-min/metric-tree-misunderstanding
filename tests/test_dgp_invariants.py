"""Sanity checks on the DGP itself: the parameters we set up should yield
the population properties claimed in ``doc/metric_tree_complete_guide.md``
§7.2 — most importantly, Partner churn ~22% and EMEA over-represents
Partner customers."""

from __future__ import annotations

import pytest

from metric_tree_misunderstanding.dgp import generate_customers


@pytest.fixture(scope="module")
def df():
    return generate_customers(seed=0)


def test_population_size(df):
    assert len(df) == 5900


def test_partner_churn_rate_near_22_percent(df):
    rate = df.loc[df["channel"] == "Partner", "churned"].mean()
    assert 0.18 <= rate <= 0.26


def test_organic_and_paid_churn_in_low_band(df):
    organic = df.loc[df["channel"] == "Organic", "churned"].mean()
    paid = df.loc[df["channel"] == "Paid", "churned"].mean()
    assert 0.04 <= organic <= 0.10
    assert 0.04 <= paid <= 0.12


def test_emea_overrepresents_partner(df):
    """The compositional trap: EMEA should have a Partner share noticeably
    higher than the global Partner share."""
    global_partner_share = (df["channel"] == "Partner").mean()
    emea = df[df["region"] == "EMEA"]
    emea_partner_share = (emea["channel"] == "Partner").mean()
    assert emea_partner_share > global_partner_share + 0.05


def test_enterprise_arpu_roughly_10x_smb(df):
    smb = df.loc[df["segment"] == "SMB", "arpu"].mean()
    ent = df.loc[df["segment"] == "Enterprise", "arpu"].mean()
    assert 8.0 <= ent / smb <= 13.0


def test_partner_is_largest_share_of_churn_count(df):
    """The §8.2 setup: Partner should be the biggest channel by churn count."""
    churned = df[df["churned"] == 1]
    counts = churned["channel"].value_counts()
    assert counts.idxmax() == "Partner"


def test_emea_is_largest_share_of_churn_count(df):
    """The §8.1 setup: EMEA should be the biggest region by churn count."""
    churned = df[df["churned"] == 1]
    counts = churned["region"].value_counts()
    assert counts.idxmax() == "EMEA"
