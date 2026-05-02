# metric-tree-misunderstanding

Paul Levchuk による2本の Medium 記事 "The Metric Tree Trap" と "Stop Decomposing Metric Tree" の主張を、Python による数値実験で検証するプロジェクト。

- 第1回（問題提起）: メトリックツリーの構造的欠陥を6つの実験で再現
- 第2回（解決策）: IV/WOE による独立次元評価を6つの実験で再現
- ドキュメント中の数値（Partner WOE ≈ −0.858, Enterprise WOE ≈ +1.48 など）を pytest で固定

詳細な解説は [`doc/metric_tree_complete_guide.md`](doc/metric_tree_complete_guide.md) を参照。

## 使い方

```bash
uv sync                              # 依存解決
uv run pytest                        # 数値再現テスト
uv run marimo edit notebooks/...     # ノートブック編集
uv run marimo export html notebooks/showcase/part1_tree_trap.py -o part1.html
```

## ディレクトリ構成

```
src/metric_tree_misunderstanding/    # 計算ロジック (DGP, IV/WOE, ツリー逐次分解, …)
notebooks/sandboxes/                 # 各モジュールの動作確認用 marimo
notebooks/showcase/                  # 発表用 marimo (HTML エクスポート対象)
tests/                               # 原文数値の再現を保証する pytest
doc/                                 # 元ドキュメント
```
