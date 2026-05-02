"""Mix shift sandbox — same rates, different composition."""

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
    # Mix shift sandbox
    §4.2 / §12.2 — composition shift moves the aggregate.
    """)
    return


@app.cell
def _():
    from metric_tree_misunderstanding.mix_shift import (
        aggregate_metric,
        composition_breakdown,
        synthesize_period,
    )
    rates = {"SMB": 0.06, "Mid-Market": 0.06, "Enterprise": 0.06}
    arpu = {"SMB": 40.0, "Mid-Market": 180.0, "Enterprise": 450.0}
    shares_t0 = {"SMB": 0.70, "Mid-Market": 0.25, "Enterprise": 0.05}
    shares_t1 = {"SMB": 0.55, "Mid-Market": 0.30, "Enterprise": 0.15}
    period_t0 = synthesize_period(shares_t0, rates, arpu, seed=0)
    period_t1 = synthesize_period(shares_t1, rates, arpu, seed=1)
    return aggregate_metric, composition_breakdown, period_t0, period_t1


@app.cell
def _(aggregate_metric, period_t0, period_t1):
    {"t0": aggregate_metric(period_t0), "t1": aggregate_metric(period_t1)}
    return


@app.cell
def _(composition_breakdown, period_t0):
    composition_breakdown(period_t0)
    return


@app.cell
def _(composition_breakdown, period_t1):
    composition_breakdown(period_t1)
    return


if __name__ == "__main__":
    app.run()
