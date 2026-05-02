"""Part 2: IV/WOE による脱出口（article 2 / §7–§12）。

ツリーが原理的に見えないものを、IV/WOE がどう浮かび上がらせるかを
6つの数値実験で再現する。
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
    # Part 2 — IV/WOE による脱出口

    Paul Levchuk による第2回記事 *"Stop Decomposing Metric Tree"* の主張を
    再現する。仮想 SaaS 企業（5,900 顧客 / 3 リージョン × 3 セグメント ×
    3 チャネル）で MRR が落ちており、原因の真因は **Partner リセラーの
    崩壊**だが、データ構成上 **EMEA に Partner Enterprise が偏在**している。

    ツリーは順序によって異なる結論を出してしまう。IV/WOE は**順序非依存に
    分析**して、誰が原因か・どこで損するかを直接抽出する。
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
    ## 実験7：分解順序による結論の反転 — §8

    **主張**: Region先行で分解すれば「EMEA 問題」、Channel先行で分解すれば
    「Partner 問題」。同じデータ・同じ集計手法でも、最初に切る次元の選択だけで
    診断が反転する。これは ANOVA の Type I 平方和の構造的な順序依存性そのもの。
    """)
    return


@app.cell
def _(E):
    exp07 = E.run_exp07_order_dependence(seed=0)
    return (exp07,)


@app.cell
def _(exp07, mo):
    mo.md(
        f"""
        - **Region 先行**: {exp07['region_first_headline']}
        - **Channel 先行**: {exp07['channel_first_headline']}
        """
    )
    return


@app.cell
def _(exp07):
    exp07["region_first_first_ranking"]
    return


@app.cell
def _(exp07):
    exp07["channel_first_first_ranking"]
    return


@app.cell
def _(mo):
    mo.md("""
    ### ANOVA Type I（順序依存）
    """)
    return


@app.cell
def _(exp07):
    exp07["anova_type1_region_first"]
    return


@app.cell
def _(exp07):
    exp07["anova_type1_channel_first"]
    return


@app.cell
def _(mo):
    mo.md("""
    ### ANOVA Type III（順序非依存）
    """)
    return


@app.cell
def _(exp07):
    exp07["anova_type3"]
    return


@app.cell
def _(exp07, mo):
    mo.md(f"**学び**: {exp07['moral']}")
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験8：二値IV/WOE で Channel が決定的に勝つ — §9

    **主張**: Churn の有無を二値ターゲットとして3次元の IV を比較すると、
    Channel が圧倒的に高い。Partner WOE は強い負の値で、「Partner が
    Churn 顧客の中に過剰に偏在している」ことを定量的に示す。
    順序という概念がないので、毎回必ず同じ答えが出る。
    """)
    return


@app.cell
def _(E):
    exp08 = E.run_exp08_iv_woe_binary(seed=0)
    return (exp08,)


@app.cell
def _(exp08):
    exp08["iv_ranking"]
    return


@app.cell
def _(P, exp08, plt):
    fig8, axes8 = plt.subplots(1, 2, figsize=(11, 3))
    P.iv_bar(exp08["iv_ranking"], "IV by dimension (binary)", ax=axes8[0])
    P.woe_bar(exp08["channel_woe_table"], "WOE by Channel category", ax=axes8[1])
    fig8.tight_layout()
    fig8
    return


@app.cell
def _(exp08):
    exp08["channel_woe_table"]
    return


@app.cell
def _(exp08, mo):
    mo.md(
        f"""
        - Channel IV = **{exp08['channel_iv']:.4f}**
        - Partner WOE = **{exp08['partner_woe']:+.3f}**（原文: −0.86）

        **学び**: {exp08['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験9：ターゲットを「件数」→「ドル」に変えると勝者が反転 — §10

    **主張**: 連続値版 IV/WOE（value=Churned MRR, weight=customer count）
    では、勝つ次元が Channel から Segment に **完全に入れ替わる**。
    Enterprise は全顧客の数%しかいないのに、Churned MRR の大きな割合を
    背負っている。これは矛盾ではなく**相補**。
    """)
    return


@app.cell
def _(E):
    exp09 = E.run_exp09_iv_woe_continuous(seed=0)
    return (exp09,)


@app.cell
def _(exp09):
    exp09["iv_ranking"]
    return


@app.cell
def _(P, exp09, plt):
    fig9, axes9 = plt.subplots(1, 2, figsize=(11, 3))
    P.iv_bar(exp09["iv_ranking"], "IV by dimension (dollar-weighted)", ax=axes9[0])
    P.woe_bar(exp09["segment_woe_table"], "WOE by Segment category", ax=axes9[1])
    fig9.tight_layout()
    fig9
    return


@app.cell
def _(exp09):
    exp09["segment_woe_table"]
    return


@app.cell
def _(exp09, mo):
    mo.md(
        f"""
        - Segment IV = **{exp09['segment_iv']:.4f}**
        - Enterprise WOE = **{exp09['enterprise_woe']:+.3f}**（原文: +1.48）

        **学び**: {exp09['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験10：複数の問いの交点 — §10.4

    **主張**: 件数の問いの勝ちカテゴリ（Partner）と、ドルの問いの勝ち
    カテゴリ（Enterprise）の **交点** こそ、最優先で対処すべきホットスポット。
    ツリーは1つの分解パスしか提示できないため、この複眼的な交点を
    原理的に浮かび上がらせることができない。
    """)
    return


@app.cell
def _(E):
    exp10 = E.run_exp10_hotspot_intersection(seed=0)
    return (exp10,)


@app.cell
def _(exp10, mo):
    mo.md(
        f"""
        | 指標 | 値 |
        |------|-----|
        | Partner × Enterprise の顧客数 | {exp10['n_hotspot_customers']} |
        | 全顧客に占める割合 | {exp10['hotspot_share_of_customers']:.2%} |
        | Hotspot の Churn 率 | {exp10['hotspot_churn_rate']:.2%} |
        | 全 Churn 件数のうちの割合 | {exp10['hotspot_share_of_churn_count']:.2%} |
        | 全 Churn MRR のうちの割合 | **{exp10['hotspot_share_of_churned_mrr']:.2%}** |

        全顧客の~1%にすぎないこのセルが、Churn MRR の~7%を集中して背負う。

        **学び**: {exp10['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験11：分母を変えると問いが変わる — §11

    **主張**: 連続値版の分母には、顧客数だけでなく**任意の量**を入れられる。
    分母 = アクティブ MRR にすれば「リスク密度」、分母 = CAC にすれば
    「投資効率」を問う。Enterprise は顧客数で見ると WOE +1.48 と異常だが、
    アクティブ MRR で割ると比例的なだけで WOE は0付近に収まる。
    """)
    return


@app.cell
def _(E):
    exp11 = E.run_exp11_denominator_swap(seed=0)
    return (exp11,)


@app.cell
def _(mo):
    mo.md("""
    ### Enterprise WOE が分母でどう変わるか
    """)
    return


@app.cell
def _(exp11):
    exp11["enterprise_woe_by_denominator"]
    return


@app.cell
def _(mo):
    mo.md("""
    ### IV ランキングの比較
    """)
    return


@app.cell
def _(exp11):
    exp11["ranking_by_count"]
    return


@app.cell
def _(exp11):
    exp11["ranking_by_active_mrr"]
    return


@app.cell
def _(exp11):
    exp11["ranking_by_cac"]
    return


@app.cell
def _(exp11, mo):
    mo.md(f"**学び**: {exp11['moral']}")
    return


@app.cell
def _(mo):
    mo.md("""
    ## 実験12：ツリーの時間依存性 — §12

    **主張**: Partner リセラーが崩壊する**前** (t=0) と**後** (t=1) で、
    IV ランキングは大きく変わる。前四半期と今四半期で「正解のツリー」が
    違うなら、それは耐久性のあるデータモデルではなく単なるクエリ結果。
    ツリーをセマンティックレイヤーに焼き付けることは「今日の答えを
    永続的真理として埋め込む」行為に等しい。
    """)
    return


@app.cell
def _(E):
    exp12 = E.run_exp12_time_inversion(seed=0)
    return (exp12,)


@app.cell
def _(mo):
    mo.md("""
    ### t=0 (Partner 健全)
    """)
    return


@app.cell
def _(exp12):
    exp12["iv_t0_partner_healthy"]
    return


@app.cell
def _(mo):
    mo.md("""
    ### t=1 (Partner 崩壊)
    """)
    return


@app.cell
def _(exp12):
    exp12["iv_t1_partner_collapsed"]
    return


@app.cell
def _(exp12, mo):
    mo.md(
        f"""
        IV の絶対値で見ると、t=0 ではすべての次元が0.01未満（ほぼノイズ）で
        どの次元も識別力を持たない。t=1 では Channel が0.26と圧倒的に上昇する。

        **学び**: {exp12['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    ## Part 2 まとめ

    | 実験 | 何が示されたか |
    |------|---------------|
    | 7 | ツリーの逐次分解は順序依存（Type I 構造）。Type III は順序非依存 |
    | 8 | 二値 IV/WOE で順序を選ばず Channel が原因と特定（Partner WOE ≈ −0.9） |
    | 9 | ターゲットを件数→ドルに変えると勝者が Channel→Segment に反転（Enterprise WOE ≈ +1.4） |
    | 10 | 件数勝者×ドル勝者の交点が真のホットスポット（Partner×Enterprise） |
    | 11 | 分母を変えれば問いが変わる。Enterprise は分母でWOEが+1.4→−0.08に |
    | 12 | ツリーは時間依存。固定したらすぐ嘘になる |

    次のノートブック（`summary.py`）で、実務に落とし込む4ステップ
    ワークフローと両記事を貫く中心思想を確認する。
    """)
    return


if __name__ == "__main__":
    app.run()
