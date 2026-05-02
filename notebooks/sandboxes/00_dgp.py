"""DGP module sandbox — sanity-check the synthetic SaaS population."""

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
    # DGP sandbox
    Verify the synthetic SaaS population matches §7.2.
    """)
    return


@app.cell
def _():
    from metric_tree_misunderstanding.dgp import generate_customers, summarize_population
    df = generate_customers(seed=0)
    return df, summarize_population


@app.cell
def _(df):
    df.head()
    return


@app.cell
def _(df, summarize_population):
    summaries = summarize_population(df)
    return (summaries,)


@app.cell
def _(summaries):
    summaries["by_channel"]
    return


@app.cell
def _(summaries):
    summaries["by_region"]
    return


@app.cell
def _(summaries):
    summaries["by_segment"]
    return


@app.cell
def _(df, mo):
    overall = df["churned"].mean()
    partner = df.loc[df["channel"] == "Partner", "churned"].mean()
    emea_partner_share = (df.loc[df["region"] == "EMEA", "channel"] == "Partner").mean()
    global_partner_share = (df["channel"] == "Partner").mean()
    mo.md(
        f"""
    **Population checks**

    - Overall churn rate: **{overall:.2%}**
    - Partner channel churn rate: **{partner:.2%}** (target ≈ 22%)
    - Partner share globally: **{global_partner_share:.2%}**
    - Partner share within EMEA: **{emea_partner_share:.2%}** ← compositional trap
        """
    )
    return


if __name__ == "__main__":
    app.run()
