"""Stats sandbox — natural variation, control bands, bootstrap CIs."""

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
    # Stats sandbox
    §4.1 — distinguish noise from signal.
    """)
    return


@app.cell
def _():
    import matplotlib.pyplot as plt
    import numpy as np
    from metric_tree_misunderstanding.stats import (
        TimeSeriesParams,
        bootstrap_ci,
        control_band,
        is_anomaly,
        simulate_metric,
    )
    from metric_tree_misunderstanding.plots import control_chart

    return (
        TimeSeriesParams,
        bootstrap_ci,
        control_band,
        control_chart,
        is_anomaly,
        plt,
        simulate_metric,
    )


@app.cell
def _(TimeSeriesParams, control_band, simulate_metric):
    ts = simulate_metric(TimeSeriesParams(drop_at=24, drop_size=0.04), seed=0)
    band = control_band(ts.iloc[:18])
    return band, ts


@app.cell
def _(band):
    band
    return


@app.cell
def _(band, control_chart, plt, ts):
    fig, ax = plt.subplots(figsize=(8, 3))
    control_chart(ts, band, highlight_period=24, title="Injected 4% drop at t=24", ax=ax)
    fig
    return


@app.cell
def _(band, is_anomaly, mo, ts):
    flagged = is_anomaly(float(ts.iloc[24]["value"]), band)
    mo.md(f"Is the t=24 dip outside ±2σ? **{flagged}**")
    return


@app.cell
def _(bootstrap_ci, mo, ts):
    sample = ts["value"].to_numpy()
    lo, hi = bootstrap_ci(sample, n_resamples=2000, seed=0)
    mo.md(f"95% bootstrap CI for the mean: **[{lo:,.0f}, {hi:,.0f}]**")
    return


if __name__ == "__main__":
    app.run()
