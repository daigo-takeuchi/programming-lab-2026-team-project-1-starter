# E3 の図表の出典と作り方（E3 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> e3-ann-snn-comparison/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir e3-ann-snn-comparison --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir e3-ann-snn-comparison --base origin/main --config e3-ann-snn-comparison/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| E3-Fig01 | この課題で比べる 3 つの計算方式 | 概念図・模式図 | E3-Fig01 | `e3-001` | `figures/E3-Fig01.png`（28,654 B、1000×900） |
| E3-Fig02 | 人工ニューロン 1 個：重み付き和＋バイアス → ReLU | 概念図・模式図 | E3-Fig02 | `e3-020` | `figures/E3-Fig02.png`（14,928 B、1000×640） |
| E3-Fig03 | LIF ニューロンの模式図（積分・発火・リセット・漏れ） | 概念図・模式図 | E3-Fig03 | `e3-028` | `figures/E3-Fig03.png`（31,285 B、1000×700） |
| E3-Fig04 | スパイク列の 2 つの表現：密な表とイベント列 | 概念図・模式図 | E3-Fig04 | `e3-036` | `figures/E3-Fig04.png`（26,459 B、1000×760） |
| E3-Fig05 | anchor pair の比較 → ビット → 番号 → LUT の行 | 概念図・模式図 | E3-Fig05 | `e3-054` | `figures/E3-Fig05.png`（29,710 B、1000×860） |
| E3-Fig06 | 時間ステップの全走査とイベント駆動 | 概念図・模式図 | E3-Fig06 | `e3-152` | `figures/E3-Fig06.png`（30,615 B、1000×760） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
