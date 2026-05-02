"""Part 2: IV/WOE による脱出口（article 2 / §6–§12）。

ツリーの逐次分解を取り替える分析エンジンとして IV/WOE を導入する。
背景・理論・実務的な含意を一通り解説したうえで、6つの数値実験で原文の
主張を再現する。本ノートブック単体で完結するように書かれている。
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

    ## このノートブックの目的

    Paul Levchuk の第2回記事 *"Stop Decomposing Metric Tree"* (2026年4月)
    の主張を、Python による数値実験で検証する。Part 1 が問題提起だった
    のに対し、Part 2 は **解決策** の論文。具体的には：

    - Part 1 で論じた「ツリーは分析エンジンとして使えない」という批判の
      延長で、では**何が分析エンジンになるか**を提示する。
    - 提案手法は信用スコアリング領域で長年使われてきた古典的指標
      **IV (Information Value) / WOE (Weight of Evidence)**。
    - 仮想 SaaS 企業のシミュレーションで「ツリー分析」と「IV/WOE 分析」を
      並べて、何が違うかを見る。

    Part 1 を読んでいない読者向けに、橋渡しから始める。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 第6部：Part 1 の振り返り — なぜ「ツリー以外の何か」が必要か

    Part 1 の結論は「メトリックツリーは可視化フレームワークとしては
    優秀だが、データを当てはめて『メトリクスの動きを説明する』『テコの
    優先順位を決める』目的で使い始めた瞬間、4つの構造問題が立ち上がる」
    というものだった：

    1. コンテキスト不足（自然変動・コホート・交絡因子が見えない）
    2. 誤った精度（高い相関係数や均等視覚化が誤った確信を生む）
    3. 隠れたトレードオフ（兄弟ノード負相関が消える）
    4. 覆い隠された構造変化（ミックスシフトが「悪化」と読まれる）

    Part 1 は「ツリーは信頼できない」までで終わっていた。読者の自然な
    疑問は「**ではどうすればよいのか**」。

    Part 2 はその問いに答える形で書かれている。著者は信用スコアリング
    領域で長年使われてきた **IV / WOE** という指標を持ち込み、ツリーが
    原理的にできなかった分析を実演する。
    """)
    return


@app.cell
def _():
    import matplotlib.pyplot as plt
    from metric_tree_misunderstanding import experiments as E
    from metric_tree_misunderstanding import plots as P
    from metric_tree_misunderstanding.dgp import generate_customers, summarize_population

    return E, P, generate_customers, plt, summarize_population


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第7部：思考実験のセットアップ

    ## 7.1 表に見えている状況

    仮想の SaaS 企業を考える。

    - 約 **5,900 人** の顧客
    - **3 リージョン**: NA, EMEA, APAC
    - **3 セグメント**: SMB, Mid-Market, Enterprise
    - **3 獲得チャネル**: Organic, Paid, Partner

    MRR が落ちており、原因を突き止めたい状況。アナリストが見るのは
    集計テーブル（後で生成して確認する）だけ。

    ## 7.2 誰も知らない真実 (Data Generating Process)

    著者は**読者にだけ**真の構造 (DGP) を明かす。実際の分析者には未知。

    | 仕掛け | 内容 |
    |--------|------|
    | 真の原因 | 主要 Partner リセラーが崩壊し、Partner 経由顧客の Churn 率が **22%** に跳ね上がっている |
    | 健全 | Organic / Paid の Churn 率は通常の 5–9% 程度 |
    | リージョンと無関係 | Partner の高 churn 率は地域・セグメントに無関係。**純粋にチャネル要因** |
    | コンポジショナル・トラップ | EMEA は他リージョンに比べて **Partner 経由 Enterprise 顧客が偏在** している |
    | ARPU の差 | Enterprise ARPU ≈ 450ドル vs SMB ≈ 40ドル（**約10倍**） |

    この設計が後で重要になる：

    - **Region で切る**と EMEA が悪く見える（compositional trap）→ 「EMEA 問題」と誤診断
    - **Channel で切る**と Partner が悪く見える → 「Partner 問題」と正診断
    - **Segment × ドルで切る**と Enterprise が悪く見える → 財務リスク所在の発見

    ### 実務での含意

    現実のデータも常に**潜在的な DGP** から生成されている。アナリストが
    知っているのは観測値だけで、真の構造は未知。同じ観測値からどんな結論
    を引き出せるかは、**分析者がどの問いを、どう投げるかで決まる**。
    ツリーは「最初に切る次元」という強い暗黙の前提を持っているが、その
    前提が誤っていれば結論は丸ごと誤る。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ### DGP を生成して観察してみる

    実際のデータがどう見えるかを確認する。まず最初に何も知らない
    分析者が見るのと同じ集計テーブルから。
    """)
    return


@app.cell
def _(generate_customers):
    df = generate_customers(seed=0)
    return (df,)


@app.cell
def _(df, mo):
    mo.md(f"**生成された顧客数: {len(df):,} 行**")
    return


@app.cell
def _(df):
    df.head()
    return


@app.cell
def _(df, mo, summarize_population):
    summaries = summarize_population(df)
    mo.md("### Channel 別集計（**真の原因**が潜む次元）")
    return (summaries,)


@app.cell
def _(summaries):
    summaries["by_channel"]
    return


@app.cell
def _(mo):
    mo.md("""
    ### Region 別集計（**コンポジショナル・トラップ**が潜む次元）
    """)
    return


@app.cell
def _(summaries):
    summaries["by_region"]
    return


@app.cell
def _(mo):
    mo.md("""
    ### Segment 別集計（**ドル金額**で意味を持つ次元）
    """)
    return


@app.cell
def _(summaries):
    summaries["by_segment"]
    return


@app.cell
def _(mo):
    mo.md("""
    集計を眺めると：

    - Channel: Partner の churn 率が **22%** で他の3倍。Partner が
      全 Churn 件数の **39%** を占める。
    - Region: EMEA の churn 率が **13%** で他より高い。EMEA が全 Churn の
      **44%** を占める。
    - Segment: SMB / Mid / Ent で churn 率に大きな差はない。しかし
      ARPU が大きく違う（40ドル vs 180ドル vs 450ドル）。

    ここまでは**事実**。次の §8 では、これらの集計に対して**メトリックツリー
    分析者がどう振る舞うか** を見る。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第8部：方法 A — メトリックツリーで分析するとどうなるか

    ## 8.1 分解順序1：Region → Channel

    最も自然な手順は「MRR が落ちた、Churn 顧客にドリルダウン、まずは
    どのリージョンで失ったか」。リージョンで切ると、EMEA が全 Churn の
    約44% を占め、Churn 率は約13% で APAC のほぼ倍に達する。

    ツリーが語るストーリー: **「これは EMEA の地域問題だ。EMEA チームに
    何か起きている」**

    戦略アクション: 「EMEA 体制の見直し」

    ## 8.2 分解順序2：Channel → Region

    最初の切り口をリージョンではなく**チャネル**にしてみる。Partner が
    全 Churn の約 39% を占め、Churn 率は 22% で Organic のほぼ4倍。

    ツリーが語るストーリー: **「これはチャネルの問題だ。Partner プログラム
    を調査せよ」**

    戦略アクション: 「Partner 制度の見直し」

    ## 8.3 同じデータ、異なる診断

    ここで起きていることを明示的に確認しよう。

    - データは **同じ**
    - 集計手法も **同じ**
    - 違うのは **どの次元から最初に分解したか** だけ

    それだけで、診断が「地域問題」から「チャネル問題」へ、戦略が
    「EMEA 改革」から「Partner プログラム改革」へと、まったく異なる
    方向に振れた。

    そしてツリー自身は、この2つの結論のどちらが正しいのかを **教えて
    くれない**。なぜならツリーは「最初にどの次元で分解するか」という
    事前の問いを発する仕組みを持っていないから。

    ### 実務での含意

    この罠は実務で頻繁に踏まれる：

    - 「最初に切る次元」は分析者の習慣・組織の責任分担・ダッシュボードの
      デフォルト順序によって決まる。**問題の真の構造**ではなく、**周辺事情**
      が結論を決める。
    - 経営層から「EMEA をなんとかしろ」と言われると、Region 先行の分析が
      自動的に行われ、自己強化する。
    - 真の原因（Partner 制度）が EMEA 体制改革では解消されないので、
      施策投下しても結果が出ず、「対策が足りない」とさらに EMEA に投資する
      負のループに入りうる。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 8.4 これは ANOVA の Type I vs Type III 問題そのもの

    統計学の言葉でこれを正確に位置づけよう。

    ### 用語

    - **Type I 平方和 (sequential SS)**: 説明変数の投入順序に依存する分散分解。
      最初に投入された変数が、後続変数と相関していようがいまいが、**最大の
      分散を吸収する**。
    - **Type III 平方和 (partial SS)**: 他のすべての変数を統制したうえで、
      各変数の独自の寄与を見る。**順序非依存**。

    この区別は古典統計の常識で、ANOVA を扱う統計教科書には必ず出てくる。

    ### メトリックツリーの正体

    メトリックツリーの逐次分解は **本質的に Type I の世界に住んでいる**。
    その結果、「最初の枝」が常に過大評価される偏りを構造的に内蔵している。

    - これは分析者の不注意や経験不足ではない
    - **手法そのものの数学的性質**

    ### 実務での含意

    逐次分解（=ツリー）を使う限りこの偏りは消えない。Type III SS 的な
    「他の変数を統制した独自寄与」を出すには、**回帰モデル**または
    **IV/WOE のような独立次元評価**を使う必要がある。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ### 数値実験7：分解順序による結論の反転と Type I/III 平方和

    前述の DGP で生成したデータに対して：

    1. Region 先行のドリルダウンを実行 → headline を取得
    2. Channel 先行のドリルダウンを実行 → 別の headline
    3. ANOVA Type I SS を計算（順序入替で寄与が変わることを確認）
    4. ANOVA Type III SS を計算（順序非依存）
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
        ### ドリルダウン結果

        - **Region 先行**: {exp07['region_first_headline']}
        - **Channel 先行**: {exp07['channel_first_headline']}

        同じデータから、同じ集計で、頭の切り出し順だけ変えた結果、まったく
        違うストーリーが出ている。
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

    Region 先行と Channel 先行で、各変数の incremental SS（残差平方和の
    減少量）がどう変わるかを比較する。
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
    Region 先行の場合、Region の incremental SS が大きく出る。
    Channel 先行の場合、Channel の incremental SS が大きく出て、
    Region の incremental SS が**激減**する。これが Type I の順序依存性。

    ### ANOVA Type III（順序非依存）

    各変数を一つだけ抜いた full モデルとの差分を見る。順序に関係なく
    同じ partial SS が出る。
    """)
    return


@app.cell
def _(exp07):
    exp07["anova_type3"]
    return


@app.cell
def _(exp07, mo):
    mo.md(
        f"""
        Type III では Channel が圧倒的に大きい partial SS を持つ。これは
        「他の変数を統制した上で、Channel が独自に説明する分散」が大きい
        ことを意味する。これこそ **真の原因が Channel である** ことの
        統計的証拠。

        ### 学び

        {exp07['moral']}

        **実務的にどうすればよいか**: 多次元の attribution 分析では、Type III
        SS（または同等の partial 効果）を出す習慣をつける。逐次分解を出す
        場合は「投入順序を変えると結果が変わりうる」と必ず断り書きを入れる。
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第9部：方法 B — IV/WOE による独立次元評価

    ## 9.1 信用リスク領域からのインポート

    **IV (Information Value)** と **WOE (Weight of Evidence)** は、伝統的に
    信用スコアリングで使われてきた指標。「この申込者はデフォルトしそうか」
    を変数ごとに評価する文脈で、 **1960年代から** 商業銀行・信用機関が
    利用してきた。

    基本的な考え方：

    - ある変数のあるカテゴリが、目的変数（イベント）に対してどれだけ
      偏った分布を持つかを **対数比** で表現する。
    - 各次元を **完全に独立に** 評価する。順序依存はなく、評価結果は
      次元の投入順とは無関係に常に同じ値。

    メトリックツリーが「どの次元から分解するか」という順序の問題に
    縛られているのに対し、IV/WOE は **そもそも順序という概念を持たない**。
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 9.2 二値ターゲットの数式

    Churn の有無のような二値ターゲットを考える。ある次元のあるカテゴリ
    （例: Channel 次元の Partner カテゴリ）について、2つの分布を比較する：

    - **イベントシェア**: Churn した全顧客のうち何 % がそのカテゴリか
    - **非イベントシェア**: 残存している全顧客のうち何 % がそのカテゴリか

    そのカテゴリの WOE は次のように定義される：

    $$
    \mathrm{WOE} = \ln\left(\frac{\text{非イベントシェア}}{\text{イベントシェア}}\right)
    $$

    ### 直感的な読み解き

    - そのカテゴリが Churn 顧客と残存顧客で **同じ割合** （churn と無関係）
      なら対数の中身は1で **WOE = 0**
    - Churn 顧客のほうにそのカテゴリが多く偏っていれば対数の中身は1未満
      → **WOE は負**（オーバーインデックス、悪い兆候）
    - 残存顧客にそのカテゴリが多く偏っていれば **WOE は正**
      （アンダーインデックス、良い兆候）

    次元全体の Information Value は、

    $$
    \mathrm{IV} = \sum_{\text{categories}} (\text{非イベントシェア} - \text{イベントシェア}) \times \mathrm{WOE}
    $$

    として、すべてのカテゴリにわたって寄与を足し上げたもの。直感的には、
    **その次元が Churn 顧客と非 Churn 顧客をどれだけよく分離するかの指標**。
    IV が大きい次元ほどその問いに対する識別力が高い。

    ### IV の経験則的な解釈（信用スコアリングの慣習）

    | IV | 解釈 |
    |-----|------|
    | < 0.02 | 識別力なし |
    | 0.02–0.10 | 弱い識別力 |
    | 0.10–0.30 | 中程度 |
    | > 0.30 | 強い識別力 |

    この経験則は信用業界の慣例で、絶対的なルールではないが感覚的な
    基準として有用。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 9.3 数値計算結果：Channel が決定的に勝つ

    ### 数値実験8：DGP に対して二値 IV/WOE を実行

    Churn 有無を二値ターゲットとして、3次元 (Region / Channel / Segment) の
    IV を計算する。次にチャンピオン次元 (Channel) について各カテゴリの
    WOE を計算する。順序の選択は一切しない。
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
        ### 結果の読み解き

        | 次元 | IV | 慣習解釈 |
        |------|-----|----------|
        | Channel | {exp08['iv_ranking'].set_index('dimension').loc['channel','iv']:.3f} | **強い識別力** |
        | Region | {exp08['iv_ranking'].set_index('dimension').loc['region','iv']:.3f} | 弱い |
        | Segment | {exp08['iv_ranking'].set_index('dimension').loc['segment','iv']:.3f} | ほぼ識別力なし |

        Channel カテゴリ別の WOE を読むと：

        - Partner WOE = **{exp08['partner_woe']:+.3f}** ← 強い負、Partner が
          churn に過剰偏在
        - Organic / Paid は WOE がほぼゼロまたは正で、churn と無関係または
          逆に「健全な顧客が多い」

        順序を一切選ばずに、**「次元としては Channel が問題、その中でも Partner
        が原因」** という結論が一意に出てきた。これは方法 A のツリーが
        「分解順序2 でしか到達できなかった結論」だが、IV/WOE では分解順序
        という概念自体が存在しないため、毎回必ず同じ答えになる。

        ### 学び

        {exp08['moral']}

        **実務的にどうすればよいか**: チャーン分析・コンバージョン分析・
        欠陥率分析のような **二値ターゲット** の問題で、まず IV/WOE を最初に
        回す習慣をつける。ツリーで「最初にどう切るか」を悩む前に、
        「どの次元が識別力を持つか」を独立に確認する。
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第10部：プロットツイスト — ターゲットを「件数」から「ドル」へ

    ## 10.1 ステークホルダーが本当に気にしているもの

    ここで著者は鋭い視点転換を行う。これまでの分析は **件数ベース**
    だった。しかし経営層やCFOにとって本当に重要なのは「Churn した
    **金額** がいくらか」。

    ### Enterprise vs SMB の非対称性

    SaaS では Enterprise の ARPU が SMB の10倍ほど（450ドル対40ドル）
    になることが珍しくない。すると Enterprise の Churn 率が他より高く
    なくても、 **Enterprise 顧客が1人 Churn するたびの金銭的痛みが10倍重い**。

    - 件数で見ると Enterprise はそれほど目立たない（5–6% の小さい割合）
    - ドルで見ると **最大の痛みを生んでいる可能性がある**

    ### 実務的な含意

    「KPI として件数を取るかドルを取るか」の選択は中立ではない。財務
    意思決定（予算配分、施策ROI、リテンション投資）には**ドル**が必要。
    しかし運用的なオペレーション改善には**件数**が必要（顧客対応工数は
    単価に依らない）。

    この2つを並行して見られる仕組みが必要になる。
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 10.2 IV/WOE を連続値ターゲットに拡張する

    IV/WOE は信用領域では二値（デフォルトする/しない）に対して使われる
    のが一般的だが、連続値ターゲットへの自然な拡張がある。

    > 「イベント / 非イベント」の比較を「価値シェア / 件数シェア」の比較に
    > **置き換える**

    具体的に：

    - **価値シェア**: Churn によって失われた MRR 総額のうち、そのカテゴリが
      何 % を占めるか
    - **件数シェア**: 全顧客のうちそのカテゴリが何 % を占めるか

    同じ形の数式を当てはめる：

    $$
    \mathrm{WOE} = \ln\left(\frac{\text{価値シェア}}{\text{件数シェア}}\right), \quad
    \mathrm{IV} = \sum (\text{価値シェア} - \text{件数シェア}) \times \mathrm{WOE}
    $$

    ### この拡張の意味

    WOE が正になるとき、その意味は **「件数の比率以上に Churn MRR を集中
    させているカテゴリ」**、すなわち **平均より高い単価で失っている領域**。

    - 件数シェア < 価値シェア → そのカテゴリは ARPU が高い顧客が偏在 →
      ドルで見ると「異常値」として浮かび上がる
    - 件数シェア > 価値シェア → そのカテゴリは ARPU が低い顧客が偏在 →
      ドルで見ると「件数ほどには損していない」

    この拡張のキモは **同じ数式エンジン** で「件数の問い」と「ドルの問い」を
    切り替えられること。後で見るように、分母を変えれば**さらに違う問い**
    も立てられる。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 10.3 数値計算結果：勝者が反転する

    ### 数値実験9：ターゲットを「件数」→「ドル」に変えて再実行

    実験8 と同じ DGP に対して、今度は連続値版 IV/WOE を回す
    （value = churned MRR, weight = customer count）。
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
        ### 結果の読み解き

        勝つ次元が **Channel から Segment に完全に入れ替わった**。

        | 次元 | IV (件数版) | IV (ドル版) |
        |------|------------|-------------|
        | Channel | 0.27 | {exp09['iv_ranking'].set_index('dimension').loc['channel','iv']:.3f} |
        | Region | 0.04 | {exp09['iv_ranking'].set_index('dimension').loc['region','iv']:.3f} |
        | Segment | ~0 | **{exp09['iv_ranking'].set_index('dimension').loc['segment','iv']:.3f}** |

        Segment カテゴリ別の WOE を読むと：

        - Enterprise WOE = **{exp09['enterprise_woe']:+.3f}** ← 強い正、件数シェアの
          数倍の Churn MRR を集中
        - SMB WOE はマイナス（件数シェアほど MRR を失っていない）

        Enterprise は全顧客の約 6% しかいないのに、Churn MRR の約 27% を
        背負っている。これは **「件数ベースでは見えなかった財務エクスポージャー」**
        を直接抽出している。

        ### 学び

        {exp09['moral']}
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ## 10.4 同じデータから2つの異なる答え

    実験8 と実験9 で起きたことを整理する。

    | 問い | 勝つ次元 | 勝つカテゴリ | 解釈 |
    |------|---------|------------|------|
    | 誰が最も Churn する？（率） | Channel | Partner (WOE −0.91) | 原因の同定（リセラー崩壊） |
    | どこで最も金を失う？（金額） | Segment | Enterprise (WOE +1.46) | 財務エクスポージャー |

    二つの異なる問いを発しただけで、二つの異なる答えが出てきた。重要な
    のはこれらが **矛盾ではなく相補** だということ：

    - **Channel 軸** は「**原因のメカニズム**」を語る：Partner リセラー
      の崩壊が Churn を引き起こしている
    - **Segment 軸** は「**財務的痛みの所在**」を語る：Enterprise が単価面
      で全体の損失を増幅している

    そして両者を **掛け合わせた交点** こそが、最優先で対処すべきホット
    スポット。

    ### 数値実験10：交点ホットスポット

    Partner × Enterprise セルを切り出し、その小集団が全体 Churn MRR の
    何 % を占めるかを定量化する。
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

        全顧客の **約 1%** にすぎないこのセルが、Churn MRR の **約 7%** を
        集中して背負う。**比率にして7倍の集中**。

        ### 自然なアクション提案

        - **Partner 経由 Enterprise 顧客** に対して、リテンション施策・契約
          救済・代替経路の提供などを最優先で投入する
        - 全 Partner 顧客への一律施策ではコスト効率が悪い
        - 全 Enterprise 顧客への一律施策では Organic / Paid の Enterprise を
          含めて過剰投資

        ### なぜツリーではこれが見えないか

        メトリックツリーは1つの順序、1つのメトリック、1つの分解パスしか提示
        できない。この2つの洞察を **同時に** 浮かび上がらせることが原理的に
        できない。複数の問いを並走させて交点を取る、という発想自体がツリー
        フレームの外にある。

        ### 学び

        {exp10['moral']}

        **実務的にどうすればよいか**: 「件数の問い」と「ドルの問い」の両方を
        IV/WOE で出し、勝者カテゴリの **直積** をホットスポットとして提示する。
        ツリーは結論プレゼンの形式として残してよいが、ホットスポット発見の
        ロジックは IV/WOE で動かす。
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第11部：分母を変えると問いが変わる — IV/WOE の真価

    ## 11.1 連続値版の分母には何でも入る

    前節の連続値版 IV/WOE の数式における分母（件数シェア）は、実は
    「顧客数」である必要はない。

    > **「公平な比較基準」となる任意の量** を入れることができる。

    これが IV/WOE の真の柔軟性で、メトリックツリーには絶対にできない芸当。

    ### 分母の選び方と問いの対応

    | 分母 | 問い | いつ使うか |
    |------|------|-----------|
    | 顧客数 | 1人あたりどれだけ Churn 損失を出しているか | 単価で重み付けしたい |
    | アクティブ MRR | 自分が今稼いでいる収益に対してどれだけ崩壊しているか | リスク密度を見たい |
    | 獲得コスト (CAC) | 投じた獲得投資のうちどれだけが消えたか | 投資効率を見たい |
    | アクセス数 | 流入 1 アクセスあたりの収益損失 | マーケ費用対効果を見たい |
    | 営業時間 | 営業1時間あたりの…… | 工数生産性を見たい |

    分母が違えば、まったく違う問いになる。

    ### 実務での含意

    ステークホルダーが違えば気にしている分母が違う。

    - **CFO**: ドル / アクティブ MRR
    - **CRO**: ドル / 営業工数
    - **CEO**: ドル / 顧客数（=ARPU 系列）
    - **マーケ**: ドル / 流入数 or CAC
    - **オペレーション**: 件数 / 顧客数

    IV/WOE は **同じデータ・同じ次元・同じ数式エンジン** で、分母を切り替える
    だけでこれら全部の問いに対応できる。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 11.2 Enterprise の評価が分母で変わる例

    ### 数値実験11：3つの分母で同じ問い (churned MRR) を評価

    Enterprise は 1 人あたりの Churn MRR は確かに大きい。しかし
    Enterprise は **そもそも生み出している MRR も大きい**。

    もし「アクティブ MRR を分母にした WOE」で評価すると、Enterprise の
    Churn が収益基盤に対して比例的なだけなら、Enterprise の WOE は
    **下がる可能性がある**。これは「Enterprise の Churn は確かに金額が
    大きいが、ベースに対して特別ひどいわけではない」という冷静な解釈。

    - 分母 = 顧客数 → 「件数あたりの異常性」
    - 分母 = アクティブ MRR → 「収益基盤に対する崩壊密度」
    - 分母 = CAC → 「獲得投資に対する焼失率」
    """)
    return


@app.cell
def _(E):
    exp11 = E.run_exp11_denominator_swap(seed=0)
    return (exp11,)


@app.cell
def _(mo):
    mo.md("""
    **Enterprise WOE がどう変わるか**
    """)
    return


@app.cell
def _(exp11):
    exp11["enterprise_woe_by_denominator"]
    return


@app.cell
def _(exp11, mo):
    woe = exp11["enterprise_woe_by_denominator"]
    mo.md(
        f"""
        - 顧客数で割る → WOE = **{woe['denominator=customer_count']:+.3f}** （強い異常）
        - アクティブ MRR で割る → WOE = **{woe['denominator=active_mrr']:+.3f}** （ほぼ健全）
        - CAC proxy で割る → WOE = **{woe['denominator=cac_proxy']:+.3f}** （ほぼ健全）

        **同じデータ、同じ Enterprise カテゴリ、同じ数式**。動いているのは
        分母だけ。それでも Enterprise の解釈は「件数の数倍 churn 集中」から
        「ベースに対しては比例的」へと劇的に変わる。

        ### 次元別 IV ランキングも変わる
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    **分母 = 顧客数**
    """)
    return


@app.cell
def _(exp11):
    exp11["ranking_by_count"]
    return


@app.cell
def _(mo):
    mo.md("""
    **分母 = アクティブ MRR**（Channel が再び勝者に！）
    """)
    return


@app.cell
def _(exp11):
    exp11["ranking_by_active_mrr"]
    return


@app.cell
def _(mo):
    mo.md("""
    **分母 = CAC proxy**
    """)
    return


@app.cell
def _(exp11):
    exp11["ranking_by_cac"]
    return


@app.cell
def _(exp11, mo):
    mo.md(
        f"""
        ### 何が起きたか

        分母を顧客数 → アクティブ MRR に変えた瞬間、Segment IV が 0.79 →
        0.003 に **激減** し、Channel IV が再び勝者に。これは：

        - 件数で見ると Enterprise が異常 → **financial impact 視点**
        - アクティブ MRR で見ると Channel (Partner) が異常 → **risk density 視点**

        という2つの視点が、それぞれ独立に有効である、ということ。

        ## 11.3 中心命題：「正しい単一の分解」は存在しない

        ここから第2回記事の **中心命題** が出てくる：

        > **「正しい単一の分解」というものは存在しない。
        > 存在するのは異なる問いであり、IV/WOE は分母を入れ替えるだけで
        > 問いそのものを入れ替えられる。**

        メトリックツリーは1つの分解、1つの問いに分析者を縛り付ける。
        IV/WOE はそうしない。

        ### パラダイムシフト

        - **古い問い**: 「正しいツリーを見つけよう」と試行錯誤する
        - **新しい問い**: 「今どの問いを発しているのか」を明示し、その問いに
          対応する分母を選んで IV/WOE を回す

        これは単なる技法の話ではなく、データ実務の **規律** の話。

        ### 学び

        {exp11['moral']}

        **実務的にどうすればよいか**: 重要な意思決定の前には、必ず**複数の
        分母**で IV/WOE を回し、結論の頑健性を確認する。結論が分母によって
        大きく変わるなら、それは「複数の問いに対して別々の答えがある」という
        事実を発見したことになり、その違いをステークホルダーと共有することが
        そのまま戦略議論の出発点になる。
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第12部：セマンティックレイヤー論争への含意

    ## 12.1 「ツリーをセマンティックレイヤーに埋め込もう」という提案

    最近のデータエンジニアリング界隈では、メトリックツリーをセマンティック
    レイヤー（メトリック定義を一元管理する層）に **ファーストクラスの
    オブジェクト** として埋め込もうという提案が出ている。AI にエッジを
    推論させ、メトリック定義と並列に格納することで、組織全体で共有できる
    分析資産にしよう、というもの。

    直感的には魅力的に響く：メトリック関係を形式化し、再利用可能にし、
    AI で半自動化できるなら良いことのように思える。

    ## 12.2 著者が示す4つの構造的不整合

    しかし著者は、本記事の分析がこの提案の **構造的な不適切さ** を明らか
    にしていると主張する。

    ### 第一に、ツリーは question-dependent（問い依存）

    「Churn 率はなぜ高い？」と「MRR はどこで一番失われた？」は最適なツリー
    構造が異なる（実験8 と実験9 で見た通り）。セマンティックレイヤーは
    **安定した定義**を保持すべき層であり、問いごとに変わってしまう
    分析的アーティファクトを置く場所ではない。

    ### 第二に、ツリーは time-dependent（時間依存）

    Partner リセラーが崩壊したのは今四半期の話で、前四半期にはまったく
    違うツリーが「正解」だっただろう。期間ごとにツリーを作り直さねば
    ならないなら、それは **耐久性のあるデータモデルではなく単なる
    クエリ結果**。

    ### 第三に、ツリーは composition-dependent（構成依存）

    来四半期に EMEA の Enterprise 顧客が増えれば、Churn 率自体は何も
    変わっていないのに、地域別の寄与だけが大きく動いて見える（Part 1 の
    実験6 で見たミックスシフト）。**運用上は何も変わっていないのに
    ツリーが変わる**。

    ### 第四に、ツリーは反転しうる（can invert）

    データが少し動いて寄与率がわずかに揺らぐ程度の話ではない。
    **トップに来る次元そのものが完全にひっくり返る** ことがある。
    固定したツリーをセマンティックレイヤーに焼き付けることは、
    **「今日の答えを永続的真理として埋め込む」** 行為に等しく、
    明日には嘘になる。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ### 数値実験12：t=0 (Partner 健全) と t=1 (Partner 崩壊) で IV ランキング比較

    Partner リセラーが崩壊する**前**（全 channel が 7-9% で同水準）の
    状態と、**後**（Partner = 22%）の状態でそれぞれ IV ランキングを計算。

    前者では「どの次元も識別力なし」、後者では「Channel が圧倒的勝者」と
    なる。前四半期にツリーを作っていたら、今四半期にはまったく嘘に
    なっている。
    """)
    return


@app.cell
def _(E):
    exp12 = E.run_exp12_time_inversion(seed=0)
    return (exp12,)


@app.cell
def _(mo):
    mo.md("""
    **t=0（Partner 健全な世界）**
    """)
    return


@app.cell
def _(exp12):
    exp12["iv_t0_partner_healthy"]
    return


@app.cell
def _(mo):
    mo.md("""
    **t=1（Partner リセラー崩壊後）**
    """)
    return


@app.cell
def _(exp12):
    exp12["iv_t1_partner_collapsed"]
    return


@app.cell
def _(exp12, mo):
    iv0 = exp12["iv_t0_partner_healthy"].set_index("dimension")
    iv1 = exp12["iv_t1_partner_collapsed"].set_index("dimension")
    mo.md(
        f"""
        IV の絶対値で見ると：

        | 次元 | t=0 IV | t=1 IV | 倍率 |
        |------|--------|--------|------|
        | Channel | {iv0.loc['channel','iv']:.4f} | {iv1.loc['channel','iv']:.4f} | **{iv1.loc['channel','iv']/max(iv0.loc['channel','iv'],1e-6):.0f}×** |
        | Region | {iv0.loc['region','iv']:.4f} | {iv1.loc['region','iv']:.4f} | — |
        | Segment | {iv0.loc['segment','iv']:.4f} | {iv1.loc['segment','iv']:.4f} | — |

        t=0 ではすべての次元の IV が 0.01 未満（信用業界の慣例で「識別力なし」）。
        t=1 では Channel の IV だけが信用業界の慣例で「強い識別力」レベルに
        ジャンプする。

        ### 学び

        {exp12['moral']}

        **実務的にどうすればよいか**: セマンティックレイヤーに固定するのは
        「メトリクス定義」（MRR とは何か、Churn とは何か）だけ。**「どの次元で
        分解するか」は固定しない**。代わりに「IV/WOE 計算プロセス」を共通
        基盤として置き、毎回の分析でランキングを動的に再計算する。
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    ## Part 2 まとめ

    | # | 実験 | 何が示されたか |
    |---|------|---------------|
    | 7 | 順序依存 | ツリーの逐次分解は ANOVA Type I と同じ順序依存問題を抱える。Type III SS や IV/WOE は順序非依存 |
    | 8 | 二値 IV/WOE | Channel 次元が圧倒的に勝ち、Partner WOE ≈ −0.9 で原因が一意に特定される |
    | 9 | 連続値 IV/WOE | ターゲットを件数→ドルに変えると勝者が Channel→Segment に**完全に反転** |
    | 10 | 交点ホットスポット | 件数勝者×ドル勝者の交点が真のホットスポット（Partner×Enterprise が顧客 1% で MRR 7%） |
    | 11 | 分母スワップ | 分母を変えれば問いが変わる。Enterprise の WOE は分母で +1.46 → ≈0 と劇的に変動 |
    | 12 | 時間反転 | IV ランキングは時間依存。固定したらすぐ嘘になる |

    ### IV/WOE 採用後の実務ワークフロー

    次のノートブック (`summary.py`) で **第13部の4ステップワークフロー**
    と **第14部の中心思想** を確認する。

    - 単一の「正しい答え」を探す習慣をやめる
    - 複数の問い（複数の分母、複数のターゲット）を意識的に並走させる
    - 結論はその問いに対する答えとして提示する
    - メトリック定義は固定するが、分析手続きは動的に
    """)
    return


if __name__ == "__main__":
    app.run()
