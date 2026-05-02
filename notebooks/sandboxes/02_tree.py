"""Tree decomposition sandbox — drilldown ordering and ANOVA Type I/III."""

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
    # Tree sandbox
    Reproduce §8 — same data, different drilldown headlines.
    """)
    return


@app.cell
def _():
    from metric_tree_misunderstanding.dgp import generate_customers
    from metric_tree_misunderstanding.tree import (
        anova_type1_ss,
        anova_type3_ss,
        drilldown,
    )
    df = generate_customers(seed=0)
    return anova_type1_ss, anova_type3_ss, df, drilldown


@app.cell
def _(df, drilldown, mo):
    region_first = drilldown(df, "region", "channel")
    channel_first = drilldown(df, "channel", "region")
    mo.md(
        f"""
    **Region first headline**: {region_first.headline}

    **Channel first headline**: {channel_first.headline}
        """
    )
    return channel_first, region_first


@app.cell
def _(region_first):
    region_first.first_ranking
    return


@app.cell
def _(channel_first):
    channel_first.first_ranking
    return


@app.cell
def _(anova_type1_ss, df, mo):
    type1_region = anova_type1_ss(df, "churned", ["region", "channel", "segment"])
    type1_channel = anova_type1_ss(df, "churned", ["channel", "region", "segment"])
    mo.md("## ANOVA Type I — order matters")
    return type1_channel, type1_region


@app.cell
def _(type1_region):
    type1_region
    return


@app.cell
def _(type1_channel):
    type1_channel
    return


@app.cell
def _(anova_type3_ss, df, mo):
    type3 = anova_type3_ss(df, "churned", ["region", "channel", "segment"])
    mo.md("## ANOVA Type III — order-free")
    return (type3,)


@app.cell
def _(type3):
    type3
    return


if __name__ == "__main__":
    app.run()
