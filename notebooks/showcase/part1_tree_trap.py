"""Part 1: The Metric Tree Trap (article 1 / §1–§5).

Six numerical experiments that reproduce the structural failures of
metric trees argued by Paul Levchuk.
"""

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
    # Part 1 — メトリックツリーの罠

    Paul Levchuk による第1回記事 *"The Metric Tree Trap"* の主要な批判点を
    数値実験で順番に再現する。各実験は同じ構造で、

    1. 主張（マークダウン）
    2. 数値実験の実行（`metric_tree_misunderstanding.experiments`）
    3. 結果の表とプロット
    4. 何が学べたか（マークダウン）

    を追っていく。
    """)
    return


@app.cell
def _():
    import matplotlib.pyplot as plt
    from metric_tree_misunderstanding import experiments as E
    from metric_tree_misunderstanding import plots as P

    return E, P, plt


@app.cell
def _(mo):
    mo.md("""
    ## 実験1：恒等式から生じる人為的相関 — §3.1

    **主張**: `Sales = Visits × RPV` という恒等式が成立しているなら、
    Sales は Visits とも RPV とも数値的に強く相関する。これは分解の妥当性の
    証明ではなく、ただ「掛け算が掛け算として動いている」ことの確認に過ぎない。
    """)
    return


@app.cell
def _(E):
    exp01 = E.run_exp01_spurious_correlation(seed=0)
    return (exp01,)


@app.cell
def _(exp01):
    exp01["corr_matrix"]
    return


@app.cell
def _(exp01, mo):
    mo.md(
        f"""
        - corr(Visits, RPV) = **{exp01['corr_visits_rpv']:+.3f}**（独立に生成）
        - corr(Sales, Visits) = **{exp01['corr_sales_visits']:+.3f}**
        - corr(Sales, RPV) = **{exp01['corr_sales_rpv']:+.3f}**

        **学び**: {exp01['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験2：兄弟ノード間の隠れたトレードオフ — §3.3

    **主張**: 値引きキャンペーンを打てば訪問数は伸びるが顧客あたり単価は下がる、
    という運用上のトレードオフは、乗算分解では子→親の正相関しか視覚化されず、
    兄弟ノード間の負の相関は**完全に隠れる**。
    """)
    return


@app.cell
def _(E):
    exp02 = E.run_exp02_hidden_tradeoff(seed=0)
    return (exp02,)


@app.cell
def _(exp02, mo):
    mo.md(
        f"""
        | ペア | rho（負相関設定） | rho（独立設定） |
        |------|-------------------|-----------------|
        | corr(Visits, RPV) | {exp02['neg_corr_visits_rpv']:+.3f} | {exp02['zero_corr_visits_rpv']:+.3f} |
        | corr(Sales, Visits) | {exp02['neg_corr_sales_visits']:+.3f} | — |
        | corr(Sales, RPV) | {exp02['neg_corr_sales_rpv']:+.3f} | — |

        強い負の corr(Visits, RPV) があっても、Sales↔子ノードの相関は依然として
        正のまま。ツリーを見ているマネージャは「両方上げればよい」と素朴に
        誤認してしまう。

        **学び**: {exp02['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験3：弾力性 ≠ 優先度 — §5.1

    **主張**: 弾力性だけで判断すると RPV（ε=0.8）が Visits（ε=0.4）の2倍
    効くので RPV 投資が正しく見える。しかし施策コストを加えると ROI が
    反転する。
    """)
    return


@app.cell
def _(E):
    exp03 = E.run_exp03_elasticity_roi()
    return (exp03,)


@app.cell
def _(exp03):
    exp03["roi_table"]
    return


@app.cell
def _(exp03, mo):
    mo.md(
        f"""
        - 弾力性で勝つレバー: **{exp03['leader_by_elasticity']}**
        - ROI で勝つレバー: **{exp03['leader_by_roi']}** ← 反転

        **学び**: {exp03['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験4：コホート盲点 — §3.4

    **主張**: 期間集計は新規・成熟・離脱目前のような異なるライフサイクル
    段階のユーザーを混ぜ合わせて平均化する。集計後の数字は、各コホートの
    真の挙動を見えなくする。
    """)
    return


@app.cell
def _(E):
    exp04 = E.run_exp04_cohort_blindness(seed=0)
    return (exp04,)


@app.cell
def _(exp04):
    exp04["aggregate"]
    return


@app.cell
def _(exp04):
    exp04["cohort_breakdown"]
    return


@app.cell
def _(exp04, mo):
    mo.md(f"**学び**: {exp04['moral']}")
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験5：自然変動の中で「下落」を見つけられるか — §4.1

    **主張**: メトリクスは季節性とノイズを内包する。スナップショット型の
    ツリーは「これは普段の変動範囲内か、それとも本当に異常か」という
    最初の問いを構造的にスキップする。
    """)
    return


@app.cell
def _(E):
    exp05 = E.run_exp05_natural_variation(seed=0)
    return (exp05,)


@app.cell
def _(P, exp05, plt):
    fig5, axes5 = plt.subplots(1, 2, figsize=(11, 3))
    P.control_chart(
        exp05["ts_with_injected_dip"],
        exp05["band_history_inject"],
        highlight_period=24,
        title="4% drop injected at t=24",
        ax=axes5[0],
    )
    P.control_chart(
        exp05["ts_pure_noise"],
        exp05["band_history_benign"],
        highlight_period=24,
        title="Noise only at t=24",
        ax=axes5[1],
    )
    fig5.tight_layout()
    fig5
    return


@app.cell
def _(exp05, mo):
    mo.md(
        f"""
        - 注入された4%下落は ±2σ 帯の外側か → **{exp05['injected_drop_is_anomalous']}**
        - 同期間のノイズだけのケースが ±2σ の外側か → **{exp05['comparable_pure_noise_anomalous']}**

        **学び**: {exp05['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験6：サイレントなミックスシフト — §4.2 / §12.2

    **主張**: セグメント別の churn 率を**1ミリも動かさず**、構成比だけを
    変えると、集計上の Churn MRR は大きく動く。ツリーは「悪化」と読み解くが、
    実際にはオペレーションは何も変わっていない。
    """)
    return


@app.cell
def _(E):
    exp06 = E.run_exp06_mix_shift(seed=0)
    return (exp06,)


@app.cell
def _(exp06):
    {"shares_t0": exp06["shares_t0"], "shares_t1": exp06["shares_t1"]}
    return


@app.cell
def _(exp06, mo):
    mo.md(
        f"""
        | 時点 | Churn rate | Churned MRR | Avg ARPU |
        |------|------------|-------------|----------|
        | t0   | {exp06['aggregate_t0']['churn_rate']:.2%} | {exp06['aggregate_t0']['churned_mrr']:,.0f} | {exp06['aggregate_t0']['avg_arpu']:.1f} |
        | t1   | {exp06['aggregate_t1']['churn_rate']:.2%} | {exp06['aggregate_t1']['churned_mrr']:,.0f} | {exp06['aggregate_t1']['avg_arpu']:.1f} |

        Churn MRR の変化率: **{exp06['delta_churned_mrr_pct']:+.1%}**

        rates は固定（全セグメント 6%）。動いているのは構成比だけ。

        **学び**: {exp06['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    ## Part 1 まとめ

    6つの実験で確認した構造的な欠陥：

    | 実験 | 罠 | ツリーで見えないもの |
    |------|-----|---------------------|
    | 1 | 恒等式の人為相関 | 高い相関係数は分解の妥当性を保証しない |
    | 2 | 隠れた負相関 | 兄弟ノード間のトレードオフ |
    | 3 | ROIフリップ | コスト・機会費用の次元 |
    | 4 | コホート盲点 | ライフサイクル段階別の真の挙動 |
    | 5 | 自然変動 | 自然な揺らぎとの区別（有意性） |
    | 6 | ミックスシフト | 構成比の変化 vs 真のオペレーション変化 |

    Part 2 では、これらを**回避する**ための分析エンジンとして IV/WOE を
    導入する。
    """)
    return


if __name__ == "__main__":
    app.run()
