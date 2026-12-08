# F5 の図表の出典と作り方（F5 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> f5-open-research-project/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir f5-open-research-project --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir f5-open-research-project --base origin/main --config f5-open-research-project/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| F5-Fig01 | 自然言語の指示からロボットまでの 7 つの層 | 概念図・模式図 | F5-Fig01 | `f5-002` | `figures/F5-Fig01.png`（47,731 B、1000×1030） |
| F5-Fig02 | 命令文 → 正規化 → 構造化コマンド | 架空データを用いた説明図 | F5-Fig02 | `f5-016` | `figures/F5-Fig02.png`（45,366 B、1000×940） |
| F5-Fig03 | 状態のグラフと、BFS・Dijkstra 法の違い | 概念図・模式図 | F5-Fig03 | `f5-042` | `figures/F5-Fig03.png`（26,034 B、1000×800） |
| F5-Fig04 | 二層の安全構造と Mock Robot | 概念図・模式図 | F5-Fig04 | `f5-063` | `figures/F5-Fig04.png`（33,291 B、1000×860） |
| F5-Fig05 | フィードバック制御のループ | 概念図・模式図 | F5-Fig05 | `f5-131` | `figures/F5-Fig05.png`（20,701 B、1000×620） |
| F5-Fig06 | ステップ応答と評価指標の定義（模式図） | 概念図・模式図 | F5-Fig06 | `f5-141` | `figures/F5-Fig06.png`（28,373 B、1000×720） |
| F5-Tab01 | 制御器の作り方と、1 回の計算 | 表 | F5-Tab01 | `f5-188` | `figure_sources/tables/F5-Tab01.md`（Markdown の表） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
