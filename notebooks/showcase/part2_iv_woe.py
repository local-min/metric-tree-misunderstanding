"""Part 2: IV/WOE による脱出口（Levchuk 第2回記事 §6–§12 完全解説 + 数値実験）。

Part 1 で示した「ツリーは分析エンジンとして使えない」という批判の延長で、
代替の分析エンジンとして IV/WOE を導入する。情報理論的解釈を加えながら、
数式・数値実験・実務的含意を一通り通す。元ドキュメントを参照せず本ノートブック
単体で完結する。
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

    ## Part 1 の振り返り

    Part 1 (`part1_tree_trap.py`) では、メトリックツリーが分析エンジンとして
    使えない4つの構造問題を6つの実験で確認した：

    1. コンテキスト不足（自然変動・コホート・交絡因子が見えない）
    2. 誤った精度（高い相関係数や均等視覚化が誤った確信を生む）
    3. 隠れたトレードオフ（兄弟ノード負相関が消える）
    4. 覆い隠された構造変化（ミックスシフトが「悪化」と読まれる）

    Part 1 の結論は「**ツリーは信頼できない**」までで止まっていた。
    読者の自然な疑問は「**ではどうすればよいのか**」。

    ## Part 2 の役割

    この問いに対する Levchuk 氏の処方箋を実演するのが本ノートブック。
    具体的には信用スコアリング領域で 1960 年代から使われてきた古典指標
    **IV (Information Value) / WOE (Weight of Evidence)** を持ち込み、

    - **順序非依存** の次元評価
    - **件数 vs ドル** で答えが反転する現象
    - **複数次元の交点** にある真のホットスポット
    - **分母を変えれば問いが変わる** という柔軟性
    - **ツリーが時間依存** であることの帰結

    を 6 つの数値実験で見ていく。

    Part 1 同様、各論点を「概念 → モチベーション → 数式 → 実験 → 学び」の
    テンプレートで提示する。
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

    # 第6部：第2回への橋渡し ── 「ツリー以外の何か」が必要だ

    Part 1 の批判の延長線上で、Levchuk は次の問いを立てる：

    > 単一の「正しいツリー」を探す試行錯誤を続けるのではなく、
    > **問いごとに次元を独立評価できる別のフレームワーク** を採用すれば
    > よいのではないか?

    その候補として彼が再発見するのが、信用スコアリング領域の古典である
    IV/WOE。これは

    - 信用業界で **数十年間にわたり実務利用されてきた** 既知の道具で、
    - 識別力（識別性能）を **次元単位で順序非依存に測れる** 形をしており、
    - **対数比** という解釈可能なスコアを副産物として返す

    という点で、ツリーの逐次分解に対する自然な代替候補となる。

    Part 2 はまず仮想 SaaS 企業のシミュレーションをセットアップし（§7）、
    ツリー分析が陥る順序依存（§8）を確認したうえで、IV/WOE の二値版（§9）
    と連続値版（§10）を順に導入し、分母スワップ（§11）とセマンティック
    レイヤー論争（§12）まで展開する。
    """)
    return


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
    集計テーブル（後で生成して確認する）だけで、データ生成過程 (DGP) は
    分からない。

    ## 7.2 誰も知らない真実 (Data Generating Process)

    本ノートブックの読者にだけ、真の構造を明かしておく。実務の分析者には
    未知という前提。

    | 仕掛け | 内容 |
    |--------|------|
    | 真の原因 | 主要 Partner リセラーが崩壊し、Partner 経由顧客の Churn 率が **約 22%** に跳ね上がっている |
    | 健全 | Organic / Paid の Churn 率は通常の 7–9% 程度 |
    | リージョンと無関係 | Partner の高 churn 率は地域・セグメントに無関係。**純粋にチャネル要因** |
    | コンポジショナル・トラップ | EMEA は他リージョンに比べて **Partner 経由 Enterprise 顧客が偏在** している |
    | ARPU の差 | Enterprise ARPU ≈ 450 ドル vs SMB ≈ 40 ドル（**約 10 倍**） |

    この設計が以降で重要になる：

    - **Region で切る**と EMEA が悪く見える（compositional trap）→ 「EMEA 問題」と誤診断
    - **Channel で切る**と Partner が悪く見える → 「Partner 問題」と正診断
    - **Segment × ドルで切る**と Enterprise が悪く見える → 財務リスク所在の発見

    ### 実務での含意

    現実のデータも常に**潜在的な DGP** から生成されている。アナリストが
    知っているのは観測値だけで、真の構造は未知。同じ観測値からどんな結論
    を引き出せるかは、**分析者がどの問いを、どう投げるかで決まる**。

    ツリーは「最初に切る次元」という強い暗黙の前提を持つが、その前提が
    誤っていれば結論は丸ごと誤る。Part 2 のすべての実験は、この前提が
    誤っているケースで何が起きるかを示している。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ### DGP を生成して観察する

    実際のデータを生成し、まず最初に何も知らない分析者が見るのと同じ
    集計テーブルから確認する。ここで見えるのは集計値だけで、真の DGP は
    この時点では推測するしかない。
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

    - **Channel**: Partner の churn 率が約 22% で他の 2–3 倍。Partner が
      全 Churn 件数の約 39% を占める
    - **Region**: EMEA の churn 率が約 13% で他より高い。EMEA が全 Churn の
      約 44% を占める
    - **Segment**: SMB / Mid / Ent で churn 率に大きな差はない。しかし
      ARPU が大きく違う（40 ドル vs 180 ドル vs 450 ドル）

    ここまでは **観測される事実**。次の §8 では、これらの集計に対して
    **メトリックツリー分析者がどう振る舞うか** を見る。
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
    約 44% を占め、Churn 率は約 13% で APAC のほぼ倍に達する。

    - ツリーが語るストーリー: **「これは EMEA の地域問題だ。EMEA チームに
      何か起きている」**
    - 戦略アクション: **「EMEA 体制の見直し」**

    ## 8.2 分解順序2：Channel → Region

    最初の切り口をリージョンではなく**チャネル**にしてみる。Partner が
    全 Churn の約 39% を占め、Churn 率は約 22% で Organic のほぼ 3 倍。

    - ツリーが語るストーリー: **「これはチャネルの問題だ。Partner プログラム
      を調査せよ」**
    - 戦略アクション: **「Partner 制度の見直し」**

    ## 8.3 同じデータ、異なる診断

    ここで起きていることを明示的に確認しよう：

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
    mo.md(r"""
    ## 8.4 これは ANOVA の Type I vs Type III 問題そのもの

    統計学の言葉でこれを正確に位置づける。

    ### 数式での扱い

    目的変数 $y$ を説明変数 $X_1, X_2, X_3$ で回帰するとき、各説明変数の
    寄与（平方和）を測る方法は **複数ある**。

    **Type I 平方和（sequential SS）**: 投入順序に依存

    $$
    \mathrm{SS}_{X_1} = \mathrm{SST} - \mathrm{SSE}(X_1)
    $$
    $$
    \mathrm{SS}_{X_2 | X_1} = \mathrm{SSE}(X_1) - \mathrm{SSE}(X_1, X_2)
    $$
    $$
    \mathrm{SS}_{X_3 | X_1, X_2} = \mathrm{SSE}(X_1, X_2) - \mathrm{SSE}(X_1, X_2, X_3)
    $$

    最初に投入された変数が、後続変数と相関していようがいまいが、
    **最大の分散を吸収する**。投入順を変えれば各変数の寄与が変わる。

    **Type III 平方和（partial SS）**: 順序非依存

    $$
    \mathrm{SS}_{X_j} = \mathrm{SSE}(\text{全変数} \setminus X_j) - \mathrm{SSE}(\text{全変数})
    $$

    他のすべての変数を統制したうえで、各変数の独自の寄与を見る。
    投入順に依存しない。

    ### メトリックツリーの正体

    メトリックツリーの逐次分解は **本質的に Type I の世界に住んでいる**。
    その結果、「最初の枝」が常に過大評価される偏りを構造的に内蔵する：

    - これは分析者の不注意や経験不足ではない
    - **手法そのものの数学的性質**

    ### 実務での含意

    逐次分解（=ツリー）を使う限りこの偏りは消えない。Type III SS 的な
    「他の変数を統制した独自寄与」を出すには、**回帰モデル** または
    **IV/WOE のような独立次元評価** を使う必要がある。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ### 数値実験7：分解順序による結論の反転と Type I/III 平方和

    前述の DGP で生成したデータに対して：

    1. Region 先行のドリルダウンを実行 → headline を取得
    2. Channel 先行のドリルダウンを実行 → 別の headline
    3. ANOVA Type I SS を計算（順序入替で寄与が変わる）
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
    Channel 先行の場合、Channel の incremental SS が大きく出て、Region の
    incremental SS が **激減** する。これが Type I の順序依存性。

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

        > **持ち帰る教訓**
        >
        > メトリックツリーで分析を出すとき、「**最初にどの次元で切ったか**」を
        > 必ず明示する。同じデータでも順序を変えれば結論が変わるからこそ、
        > 順序を意思決定として扱う必要がある。

        **明日からの行動**:
        1. 多次元の attribution 分析では、Type III SS（または同等の partial 効果、
           IV/WOE）を出す習慣をつける
        2. 逐次分解を出す場合は「**投入順序を変えると結果が変わりうる**」と
           必ず断り書きを入れる
        3. 経営層への提示では、複数の順序で結論が一致するかを示す（一致しない
           なら次元評価を IV/WOE に切り替える）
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
      偏った分布を持つかを **対数比** で表現する
    - 各次元を **完全に独立に** 評価する。順序依存はなく、評価結果は
      次元の投入順とは無関係に常に同じ値

    メトリックツリーが「どの次元から分解するか」という順序の問題に
    縛られているのに対し、IV/WOE は **そもそも順序という概念を持たない**。
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 9.2 二値ターゲットの数式と情報理論的解釈

    Churn の有無のような二値ターゲット $Y \in \{0, 1\}$ を考える。
    ある次元 $D$ のあるカテゴリ $i$（例: Channel 次元の Partner カテゴリ）について
    2つの条件付き分布を比較する：

    $$
    p_i^E = P(D = i \mid Y = 1) = \frac{\text{カテゴリ}\, i\, \text{の event 件数}}{\text{総 event 件数}}
    $$

    $$
    p_i^{NE} = P(D = i \mid Y = 0) = \frac{\text{カテゴリ}\, i\, \text{の non-event 件数}}{\text{総 non-event 件数}}
    $$

    WOE はこれらの **対数比** として定義される：

    $$
    \mathrm{WOE}_i = \ln \frac{p_i^{NE}}{p_i^E}
    $$

    ### 直感的な読み解き

    - そのカテゴリが Churn 顧客と残存顧客で **同じ割合** （churn と無関係）
      なら対数の中身は 1 で **WOE = 0**
    - Churn 顧客にそのカテゴリが多く偏れば対数の中身は 1 未満
      → **WOE は負**（オーバーインデックス、悪い兆候）
    - 残存顧客に偏れば **WOE は正**（アンダーインデックス、良い兆候）

    ### 次元全体の Information Value

    $$
    \mathrm{IV}(D) = \sum_i (p_i^{NE} - p_i^E) \cdot \ln \frac{p_i^{NE}}{p_i^E}
    $$

    ### 情報理論的解釈：これは **Jeffreys 距離 (symmetric KL divergence)**

    WOE/IV を Kullback–Leibler 距離で書き直すと：

    $$
    \mathrm{IV}(D) = \mathrm{KL}(p^{NE} \,\|\, p^E) + \mathrm{KL}(p^E \,\|\, p^{NE})
    $$

    ここで $\mathrm{KL}(p \| q) = \sum_i p_i \ln (p_i / q_i)$ は KL 距離。
    IV は **「event 集団の分布と non-event 集団の分布の対称的な差」** を
    情報量で測ったもの。値が大きいほど両分布の重なりが小さく、その次元は
    **イベント発生を分離する識別力が高い**。

    この性質から：

    - $\mathrm{IV} \geq 0$ で、両分布が同じなら 0、完全に分離なら $\infty$
    - 順序非依存（KL は単一の分布対の関数で、他の次元と独立）
    - 加法分解性（カテゴリごとの寄与に分解できる）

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
    ## 9.3 数値実験8：DGP に対して二値 IV/WOE を実行

    Churn 有無を二値ターゲットとして、3 次元 (Region / Channel / Segment) の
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
    iv = exp08["iv_ranking"].set_index("dimension")
    mo.md(
        f"""
        ### 結果の読み解き

        | 次元 | IV | 慣習解釈 |
        |------|-----|----------|
        | Channel | {iv.loc['channel','iv']:.3f} | **強い識別力** (> 0.30) |
        | Region | {iv.loc['region','iv']:.3f} | 弱い |
        | Segment | {iv.loc['segment','iv']:.3f} | ほぼ識別力なし |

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

        > **持ち帰る教訓**
        >
        > 二値ターゲット問題（チャーン・コンバージョン・欠陥率など）では、
        > **まず IV/WOE を回す** のがツリードリルダウンより堅実。
        > 識別力の強い次元 → そのカテゴリの WOE という流れで、
        > 「**どの次元の、どのカテゴリが原因か**」が順序非依存に出る。

        **明日からの行動**:
        1. ダッシュボードに **IV ランキング** を 1 枚追加する（次元単位の識別力）
        2. RCA 提案では IV を最初に提示し、ツリードリルダウンはその後で
        3. WOE は **符号付きスコア** なので、ステークホルダー向けプレゼンに使いやすい
           ── 「Partner は WOE −0.91 で、これは churn 集団に 2.5 倍偏在している意味」
           のように口頭でも語れる
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # 第10部：プロットツイスト ── ターゲットを「件数」から「ドル」へ

    ## 10.1 ステークホルダーが本当に気にしているもの

    §9 までの分析は **件数ベース** だった。しかし経営層・CFO が本当に
    気にしているのは「Churn した **金額** がいくらか」。

    ### Enterprise vs SMB の非対称性

    SaaS では Enterprise の ARPU が SMB の 10 倍ほど（450 ドル対 40 ドル）
    になることが珍しくない。すると Enterprise の Churn 率が他より高く
    なくても、 **Enterprise 顧客が 1 人 Churn するたびの金銭的痛みが
    10 倍重い**。

    - 件数で見ると Enterprise はそれほど目立たない（5–6% の小さい割合）
    - ドルで見ると **最大の痛みを生んでいる可能性がある**

    ### 実務的な含意

    「KPI として件数を取るかドルを取るか」の選択は中立ではない：

    - **財務意思決定**（予算配分、施策 ROI、リテンション投資）には**ドル**が必要
    - **オペレーション改善**には**件数**が必要（顧客対応工数は単価に依らない）

    この 2 つを並行して見られる仕組みが必要になる。
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 10.2 IV/WOE を連続値ターゲットに拡張する

    §9 の二値版は次のように一般化できる：

    > 「**event / non-event の比較**」を「**価値シェア / 件数シェア
    > の比較**」に置き換える。

    各カテゴリ $i$ について

    $$
    p_i^V = \frac{\text{カテゴリ}\, i\, \text{の churned MRR}}{\text{総 churned MRR}}, \qquad
    p_i^W = \frac{\text{カテゴリ}\, i\, \text{の顧客数}}{\text{総顧客数}}
    $$

    と定義し、

    $$
    \mathrm{WOE}_i = \ln \frac{p_i^V}{p_i^W}, \qquad
    \mathrm{IV}(D) = \sum_i (p_i^V - p_i^W) \cdot \ln \frac{p_i^V}{p_i^W}
    $$

    ### この拡張の意味

    - WOE が**正** → そのカテゴリは **件数比に対して MRR を集中させて
      失っている** （平均より高い単価で失っている領域）
    - WOE が**負** → そのカテゴリは件数比ほどには金額損失していない
    - WOE = 0 → 件数とドルが比例的

    ### 情報理論的解釈

    二値版と同じく、これも Jeffreys 距離

    $$
    \mathrm{IV}(D) = \mathrm{KL}(p^V \,\|\, p^W) + \mathrm{KL}(p^W \,\|\, p^V)
    $$

    二値版は $p^V = p^E, p^W = p^{NE}$ という特殊ケース。一般には
    分子・分母とも任意の正規化された分布で OK。

    この拡張のキモは **同じ数式エンジン** で「件数の問い」と「ドルの問い」を
    切り替えられること。後で見るように、分母を変えれば**さらに違う問い**
    も立てられる（§11）。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 10.3 数値実験9：ターゲットを「件数」→「ドル」に変えて再実行

    実験 8 と同じ DGP に対して、今度は連続値版 IV/WOE を回す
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
    iv9 = exp09["iv_ranking"].set_index("dimension")
    mo.md(
        f"""
        ### 結果の読み解き

        勝つ次元が **Channel から Segment に完全に入れ替わった**。

        | 次元 | IV (件数版) | IV (ドル版) |
        |------|------------|-------------|
        | Channel | 0.27 | {iv9.loc['channel','iv']:.3f} |
        | Region | 0.04 | {iv9.loc['region','iv']:.3f} |
        | Segment | ~0 | **{iv9.loc['segment','iv']:.3f}** |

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
    ## 10.4 同じデータから 2 つの異なる答え

    実験 8 と実験 9 で起きたことを整理する。

    | 問い | 勝つ次元 | 勝つカテゴリ | 解釈 |
    |------|---------|------------|------|
    | 誰が最も Churn する？（率） | Channel | Partner (WOE −0.91) | **原因のメカニズム** — Partner リセラーの崩壊 |
    | どこで最も金を失う？（金額） | Segment | Enterprise (WOE +1.46) | **財務的痛みの所在** — 単価で全体損失を増幅 |

    2 つの異なる問いを発しただけで、2 つの異なる答えが出てきた。重要な
    のはこれらが **矛盾ではなく相補** だということ：

    - **Channel 軸** は「**原因のメカニズム**」を語る
    - **Segment 軸** は「**財務的痛みの所在**」を語る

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
        集中して背負う。**比率にして 7 倍の集中**。

        ### 自然なアクション提案

        - **Partner 経由 Enterprise 顧客** に対して、リテンション施策・契約
          救済・代替経路の提供などを最優先で投入する
        - 全 Partner 顧客への一律施策ではコスト効率が悪い
        - 全 Enterprise 顧客への一律施策では Organic / Paid の Enterprise を
          含めて過剰投資

        ### なぜツリーではこれが見えないか

        メトリックツリーは1つの順序、1つのメトリック、1つの分解パスしか提示
        できない。この 2 つの洞察を **同時に** 浮かび上がらせることが原理的に
        できない。複数の問いを並走させて交点を取る、という発想自体がツリー
        フレームの外にある。

        ### 学び

        {exp10['moral']}

        > **持ち帰る教訓**
        >
        > **複数の問いを並走させ、勝者カテゴリの直積を取る**。これが
        > ツリーでは原理的に到達できない複眼的ホットスポットを発見する手順。

        **明日からの行動**:
        1. 「件数の問い」と「ドルの問い」の両方を IV/WOE で出し、勝者カテゴリの
           **直積** をホットスポットとして提示する
        2. ツリーは結論プレゼンの形式として残してよいが、**ホットスポット発見の
           ロジックは IV/WOE で動かす**
        3. プロダクト・営業・マーケのリソース配分会議では、まずこのホットスポット表を
           出してから議論を始める
        """
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---

    # 第11部：分母を変えると問いが変わる ── IV/WOE の真価

    ## 11.1 連続値版の分母には何でも入る

    §10 の連続値版 IV/WOE の数式における分母（件数シェア）は、実は
    「顧客数」である必要はない。

    $$
    \mathrm{WOE}_i = \ln \frac{p_i^V}{p_i^W}
    $$

    この $p^W$（重みシェア）には **「公平な比較基準」となる任意の量** を
    入れることができる。これが IV/WOE の真の柔軟性で、メトリックツリーには
    絶対にできない芸当。

    ### 分母の選び方と問いの対応

    | 分母 $W$ | 問い | いつ使うか |
    |---------|------|-----------|
    | 顧客数 | 1 人あたりどれだけ Churn 損失を出しているか | 単価で重み付けしたい |
    | アクティブ MRR | 自分が今稼いでいる収益に対してどれだけ崩壊しているか | リスク密度を見たい |
    | 獲得コスト (CAC) | 投じた獲得投資のうちどれだけが消えたか | 投資効率を見たい |
    | アクセス数 | 流入 1 アクセスあたりの収益損失 | マーケ費用対効果を見たい |
    | 営業時間 | 営業 1 時間あたりの…… | 工数生産性を見たい |

    分母が違えば、まったく違う問いになる。**確率論の言葉では、参照する
    確率測度を変えていることに相当する**。

    ### 実務での含意 ── ステークホルダー別の関心

    ステークホルダーが違えば気にしている分母が違う。

    - **CFO**: ドル / アクティブ MRR
    - **CRO**: ドル / 営業工数
    - **CEO**: ドル / 顧客数（=ARPU 系列）
    - **マーケ**: ドル / 流入数 or CAC
    - **オペレーション**: 件数 / 顧客数

    IV/WOE は **同じデータ・同じ次元・同じ数式エンジン** で、分母を切り替える
    だけでこれら全部の問いに対応できる。**1 つのコードベースで、複数の役員に
    異なるストーリーを提示する** ことが可能。
    """)
    return


@app.cell
def _(mo):
    mo.md("""
    ## 11.2 Enterprise の評価が分母で変わる例

    ### 数値実験11：3 つの分母で同じ問い (churned MRR) を評価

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
    **分母 = アクティブ MRR**（Channel が再び勝者に）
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

        分母を顧客数 → アクティブ MRR に変えた瞬間、Segment IV が約 0.79 →
        約 0.003 に **激減** し、Channel IV が再び勝者に。これは：

        - 件数で見ると Enterprise が異常 → **financial impact 視点**
        - アクティブ MRR で見ると Channel (Partner) が異常 → **risk density 視点**

        という 2 つの視点が、それぞれ独立に有効である、ということ。

        ## 11.3 中心命題：「正しい単一の分解」は存在しない

        ここから第2回記事の **中心命題** が出てくる：

        > **「正しい単一の分解」というものは存在しない。
        > 存在するのは異なる問いであり、IV/WOE は分母を入れ替えるだけで
        > 問いそのものを入れ替えられる。**

        メトリックツリーは1つの分解、1つの問いに分析者を縛り付ける。
        IV/WOE はそうしない。

        ### パラダイムシフト

        - **古い問い**: 「正しいツリーを見つけよう」と試行錯誤する
        - **新しい問い**: 「**今どの問いを発しているのか**」を明示し、その
          問いに対応する分母を選んで IV/WOE を回す

        これは単なる技法の話ではなく、データ実務の **規律** の話。

        ### 学び

        {exp11['moral']}

        > **持ち帰る教訓**
        >
        > 同じカテゴリ（Enterprise）の評価が、分母を入れ替えるだけで「異常 +1.46」
        > から「健全 −0.08」へと劇的に反転する。**結論は問いの関数**であり、
        > 分母選択 = 問い選択である。

        **明日からの行動**:
        1. 重要な意思決定の前には、必ず **複数の分母** で IV/WOE を回し、結論の
           頑健性を確認する
        2. 結論が分母によって大きく変わるなら、それは「**複数の問いに対して
           別々の答えがある**」という事実を発見したことになり、その違いを
           ステークホルダーと共有することがそのまま戦略議論の出発点になる
        3. ダッシュボードでは **「どの分母で評価したか」を必ず明示** する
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

    直感的には魅力的に響く: メトリック関係を形式化し、再利用可能にし、
    AI で半自動化できるなら良いことのように思える。

    ## 12.2 著者が示す 4 つの構造的不整合

    しかし著者は、本記事の分析がこの提案の **構造的な不適切さ** を明らか
    にしていると主張する。これまでの実験を振り返ると次の 4 点が見える：

    ### 第一に、ツリーは question-dependent（問い依存）

    「Churn 率はなぜ高い？」と「MRR はどこで一番失われた？」は最適なツリー
    構造が異なる（実験 8 と実験 9 で見た通り、勝つ次元が逆転した）。
    セマンティックレイヤーは **安定した定義** を保持すべき層であり、
    問いごとに変わってしまう分析的アーティファクトを置く場所ではない。

    ### 第二に、ツリーは time-dependent（時間依存）

    Partner リセラーが崩壊したのは今四半期の話で、前四半期にはまったく
    違うツリーが「正解」だっただろう。期間ごとにツリーを作り直さねば
    ならないなら、それは **耐久性のあるデータモデルではなく単なる
    クエリ結果**。

    ### 第三に、ツリーは composition-dependent（構成依存）

    来四半期に EMEA の Enterprise 顧客が増えれば、Churn 率自体は何も
    変わっていないのに、地域別の寄与だけが大きく動いて見える（Part 1 の
    実験 6 で見た mix shift）。**運用上は何も変わっていないのにツリーが
    変わる**。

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
        t=1 では Channel の IV だけが「強い識別力」レベルにジャンプする。

        ### 学び

        {exp12['moral']}

        > **持ち帰る教訓**
        >
        > セマンティックレイヤーに固定してよいのは **メトリクス定義** だけ。
        > 「**どの次元で分解するか**」は固定しない。代わりに **IV/WOE 計算
        > プロセス** を共通基盤として置き、毎回の分析でランキングを動的に
        > 再計算する。

        **明日からの行動**:
        1. 既存のセマンティックレイヤー設計をレビュー: ツリー構造が「焼き付けられた
           分解」になっていないか確認
        2. ツリーは**プレゼンの形式**として残すが、**分析エンジンは IV/WOE 計算**で動かす
        3. AI による自動ツリー推論の導入には慎重に: その AI も Type I 平方和の
           罠を踏む可能性が高い
        """
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ---

    # Part 2 まとめ

    ## 6 つの実験で示した IV/WOE の力

    | # | 実験 | 何が示されたか | キー数値 |
    |---|------|---------------|---------|
    | 7 | 順序依存 | ツリーの逐次分解は ANOVA Type I と同じ順序依存問題を抱える。Type III SS や IV/WOE は順序非依存 | Region 単独: 0.04 → Channel 統制後: 0.005 |
    | 8 | 二値 IV/WOE | 順序を一切選ばずに Channel 次元・Partner カテゴリが一意に特定 | Channel IV ≈ 0.27, Partner WOE ≈ −0.91 |
    | 9 | 連続値 IV/WOE | ターゲットを件数→ドルに変えると勝者が Channel→Segment に**完全に反転** | Segment IV ≈ 0.79, Enterprise WOE ≈ +1.46 |
    | 10 | 交点ホットスポット | 件数勝者×ドル勝者の交点が真のホットスポット | 顧客 1% で MRR 7% を背負う |
    | 11 | 分母スワップ | 分母を変えれば問いが変わる。Enterprise WOE が +1.46 → ≈0 | 同じ数式で 3 つの異なる問い |
    | 12 | 時間反転 | IV ランキングは時間依存 | t=0 で IV<0.01 / t=1 で IV≈0.27 |

    ## 中心命題

    > **「正しい単一の分解」は存在しない。違う分母は違う問いに答える。**

    メトリックツリーは1つの分解、1つの問いに分析者を縛り付ける。
    IV/WOE はそうしない。**ターゲット**と**分母**の選択を明示するという
    規律が、分析者に「いま何を問うているのか」を意識させる強制力として
    働く。

    ## 数式の整理

    全実験で使った中核公式：

    $$
    \mathrm{WOE}_i = \ln     rac{p_i^V}{p_i^W}, \qquad
    \mathrm{IV}(D) = \sum_i (p_i^V - p_i^W) \ln     rac{p_i^V}{p_i^W} = \mathrm{KL}(p^V \| p^W) + \mathrm{KL}(p^W \| p^V)
    $$

    - 二値版: $p^V = $ event 分布、$p^W = $ non-event 分布
    - 連続値版: $p^V = $ 価値シェア（churned MRR）、$p^W = $ 重みシェア（顧客数 / アクティブ MRR / CAC / ...）
    - **同じ数式で問いを切り替える** ことが、ツリーの逐次分解にはできない

    ## 次のステップ

    次のノートブック (`summary.py`) で、第13–14部に対応する **実務に
    落とし込む 4 ステップワークフロー** と **両記事を貫く中心思想** を
    確認する。Part 2 で見た IV/WOE のメカニズムを、明日からの実務に
    どう組み込むかをまとめている。
    """)
    return


if __name__ == "__main__":
    app.run()
