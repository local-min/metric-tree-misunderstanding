"""Elasticity sandbox — spurious correlation, hidden tradeoff, ROI flip."""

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
    # Elasticity sandbox
    §3.1, §3.3, §5.1 — multiplicative model under different setups.
    """)
    return


@app.cell
def _():
    from metric_tree_misunderstanding.elasticity import (
        MultiplicativeModel,
        correlation_matrix,
        fit_loglog_elasticities,
        roi_table,
        simulate,
    )

    return (
        MultiplicativeModel,
        correlation_matrix,
        fit_loglog_elasticities,
        roi_table,
        simulate,
    )


@app.cell
def _(MultiplicativeModel, mo, simulate):
    sim_indep = simulate(2000, MultiplicativeModel(beta_visits=1.0, beta_rpv=1.0, noise_sd=0.0), rho=0.0, seed=0)
    mo.md("## Independent levers, A = B × C identity (§3.1)")
    return (sim_indep,)


@app.cell
def _(correlation_matrix, sim_indep):
    correlation_matrix(sim_indep)
    return


@app.cell
def _(MultiplicativeModel, mo, simulate):
    sim_neg = simulate(2000, MultiplicativeModel(), rho=-0.7, seed=0)
    mo.md("## Negatively correlated siblings (§3.3)")
    return (sim_neg,)


@app.cell
def _(correlation_matrix, sim_neg):
    correlation_matrix(sim_neg)
    return


@app.cell
def _(fit_loglog_elasticities, sim_neg):
    fit_loglog_elasticities(sim_neg)
    return


@app.cell
def _(mo, roi_table):
    table = roi_table(
        elasticities={"visits": 0.4, "rpv": 0.8},
        baseline_revenue=10_000_000.0,
        cost_by_lever={"visits": 25_000.0, "rpv": 500_000.0},
    )
    mo.md("## ROI flip (§5.1)")
    return (table,)


@app.cell
def _(table):
    table
    return


if __name__ == "__main__":
    app.run()
