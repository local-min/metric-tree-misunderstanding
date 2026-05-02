"""IV/WOE module sandbox — confirm the binary and continuous engines."""

import marimo

__generated_with = "0.23.4"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    mo.md("""
    # IV/WOE sandbox
    Binary form (§9.2) and continuous form (§10.2 / §11).
    """)
    return


@app.cell
def _():
    from metric_tree_misunderstanding.dgp import generate_customers
    from metric_tree_misunderstanding.iv_woe import (
        compute_woe_iv_binary,
        compute_woe_iv_continuous,
        rank_dimensions_binary,
        rank_dimensions_continuous,
    )
    df = generate_customers(seed=0).copy()
    df["active_mrr"] = df["arpu"] * (1 - df["churned"])
    return (
        compute_woe_iv_binary,
        compute_woe_iv_continuous,
        df,
        rank_dimensions_binary,
        rank_dimensions_continuous,
    )


@app.cell
def _(df, mo, rank_dimensions_binary):
    binary_ranking = rank_dimensions_binary(
        df, ["region", "channel", "segment"], "churned"
    )
    mo.md("## Binary IV ranking (target = churned)")
    return (binary_ranking,)


@app.cell
def _(binary_ranking):
    binary_ranking
    return


@app.cell
def _(compute_woe_iv_binary, df, mo):
    channel_table, channel_iv = compute_woe_iv_binary(df, "channel", "churned")
    mo.md(f"### Channel WOE — IV = {channel_iv:.4f}")
    return (channel_table,)


@app.cell
def _(channel_table):
    channel_table
    return


@app.cell
def _(df, mo, rank_dimensions_continuous):
    dollar_ranking = rank_dimensions_continuous(
        df, ["region", "channel", "segment"], "churned_mrr"
    )
    mo.md("## Continuous IV ranking (value = churned MRR, weight = customer count)")
    return (dollar_ranking,)


@app.cell
def _(dollar_ranking):
    dollar_ranking
    return


@app.cell
def _(compute_woe_iv_continuous, df, mo):
    seg_table, seg_iv = compute_woe_iv_continuous(df, "segment", "churned_mrr")
    mo.md(f"### Segment WOE (dollar) — IV = {seg_iv:.4f}")
    return (seg_table,)


@app.cell
def _(seg_table):
    seg_table
    return


@app.cell
def _(df, mo, rank_dimensions_continuous):
    active_mrr_ranking = rank_dimensions_continuous(
        df,
        ["region", "channel", "segment"],
        "churned_mrr",
        weight_col="active_mrr",
    )
    mo.md("## Denominator swap: weight = active MRR (§11.2)")
    return (active_mrr_ranking,)


@app.cell
def _(active_mrr_ranking):
    active_mrr_ranking
    return


if __name__ == "__main__":
    app.run()
