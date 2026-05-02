# metric-tree-misunderstanding

Paul Levchuk による2本の Medium 記事の主張を Python による数値実験で検証するプロジェクト。

- 第1回: [*The Metric Tree Trap*](https://medium.com/@paul.levchuk/the-metric-tree-trap-4280405fd35e) — メトリックツリーの構造的欠陥
- 第2回: [*Stop Decomposing Metric Tree*](https://medium.com/@paul.levchuk/stop-decomposing-metric-tree-8f8ca9ac7488) — IV/WOE による解決策

完全な解説は [`doc/metric_tree_complete_guide.md`](doc/metric_tree_complete_guide.md)。

## 何が再現されるか

合計 12 個の数値実験で原文の主張を検証する。pytest で原文値の再現が固定されている。

| # | 実験 | 原文§ | 再現される値 |
|---|------|-------|---------|
| 1 | 恒等式から生じる人為的相関 | §3.1 | corr(Sales,B), corr(Sales,C) > 0.5、corr(B,C) ≈ 0 |
| 2 | 兄弟ノードの隠れた負相関 | §3.3 | corr(B,C)=−0.67 でも子→親の相関は正 |
| 3 | 弾力性 vs ROI フリップ | §5.1 | 弾力性勝者と ROI 勝者が逆転 |
| 4 | コホート盲点 | §3.4 | 集計~9% / at-risk コホート~38% |
| 5 | 自然変動と有意性 | §4.1 | 4% 下落は ±2σ 帯の中 |
| 6 | サイレントなミックスシフト | §4.2/§12.2 | rate 固定で MRR が +54% |
| 7 | 分解順序の依存性 | §8 | EMEA 43.7% (rate 13.2%) vs Partner 39.1% (rate 24.2%) |
| 8 | 二値 IV/WOE | §9.3 | Partner WOE ≈ −0.91（原文 −0.86） |
| 9 | 連続値 IV/WOE | §10.3 | Enterprise WOE ≈ +1.46（原文 +1.48） |
| 10 | 交点ホットスポット | §10.4 | Partner×Enterprise が顧客0.9% で MRR 7.2% |
| 11 | 分母スワップ | §11 | Enterprise WOE が分母で +1.46 → ≈0 |
| 12 | ツリーの時間反転 | §12 | t=0 で IV<0.01、t=1 で IV≈0.27 |

## ディレクトリ構成

```
src/metric_tree_misunderstanding/    # 計算ロジック
  ├── dgp.py                         # 仮想 SaaS 企業の DGP（§7.2）
  ├── iv_woe.py                      # 二値・連続値・任意分母の IV/WOE
  ├── tree.py                        # 逐次分解と ANOVA Type I/III
  ├── elasticity.py                  # 弾力性・ROI（§3, §5.1）
  ├── cohort.py                      # コホート分割（§3.4）
  ├── mix_shift.py                   # 構成シフト（§4.2/§12.2）
  ├── stats.py                       # 自然変動と有意性（§4.1）
  ├── plots.py                       # matplotlib 共通プロット
  └── experiments.py                 # run_exp01..run_exp12 オーケストレーション

notebooks/sandboxes/                 # 開発・デバッグ用 marimo（モジュール毎）
notebooks/showcase/                  # 発表用 marimo（HTML エクスポート対象）
  ├── part1_tree_trap.py             # 実験 1–6
  ├── part2_iv_woe.py                # 実験 7–12
  └── summary.py                     # §13–14 の総括

tests/                               # 原文値の再現を保証する pytest（26 件）
doc/                                 # 元ドキュメント
```

## 使い方

```bash
# 依存解決
uv sync

# 数値再現テスト（26 件、~0.2 秒）
uv run pytest

# 各モジュールを対話的に確認（開発用）
uv run marimo edit notebooks/sandboxes/00_dgp.py

# 発表用 HTML を生成
uv run marimo export html notebooks/showcase/part1_tree_trap.py -o part1.html
uv run marimo export html notebooks/showcase/part2_iv_woe.py    -o part2.html
uv run marimo export html notebooks/showcase/summary.py         -o summary.html
```

## 設計方針

- **計算ロジックは `src/` に一本化**。同じ関数が showcase / sandbox / test の三方から呼ばれるので、原文数値の出所が一意になる。
- **実験はオーケストレーション関数 `run_expNN_*` に集約**。dict を返すだけで描画はしない。notebook 側が表示と図を担当する。
- **テスト固定の数値**（Partner WOE ≈ −0.86, Enterprise WOE ≈ +1.48）は `pytest.approx(..., abs=0.10〜0.15)` のトレランスで保護。乱数シードを固定。
- **DGP のサンプリング誤差**: n=5,900 で 1 シードあたり ±1〜2pp の変動がある。DGP パラメータは20シード平均で原文値とほぼ一致するよう（Partner share 37.66%, EMEA share 43.80%, WOE Partner −0.849, WOE Enterprise +1.53）チューニングしてある。
- **HTML 出力は `marimo export html`** に任せる。装飾は最小限（matplotlib 標準）。

## ライセンス

検討中。元記事の著作権は Paul Levchuk 氏に帰属。
