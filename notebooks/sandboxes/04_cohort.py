"""Cohort sandbox — aggregate vs cohort-disaggregated views."""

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
    # Cohort sandbox
    §3.4 — period aggregates collapse cohort heterogeneity.
    """)
    return


@app.cell
def _():
    from metric_tree_misunderstanding.cohort import (
        aggregate_view,
        cohort_view,
        generate_cohort_panel,
    )
    df = generate_cohort_panel(seed=0)
    return aggregate_view, cohort_view, df


@app.cell
def _(aggregate_view, df, mo):
    agg = aggregate_view(df)
    mo.md(
        f"""
    **Aggregate (what the dashboard shows)**

    - n = {int(agg['n_customers'])}
    - churn rate = {agg['churn_rate']:.2%}
    - avg ARPU = {agg['avg_arpu']:.1f}
        """
    )
    return


@app.cell
def _(cohort_view, df, mo):
    breakdown = cohort_view(df)
    mo.md("**Cohort breakdown (what the dashboard hides)**")
    return (breakdown,)


@app.cell
def _(breakdown):
    breakdown
    return


if __name__ == "__main__":
    app.run()
