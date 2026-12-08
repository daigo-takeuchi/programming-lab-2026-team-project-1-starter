# C2 の図表の出典と作り方（C2 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> c2-network-resilience/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir c2-network-resilience --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir c2-network-resilience --base origin/main --config c2-network-resilience/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| C2-Fig01 | この課題の全体像：ネットワークを表し、障害を起こし、回復させる | 概念図・模式図 | C2-Fig01 | `cell-002` | `figures/C2-Fig01.png`（46,518 B、1000×1180） |
| C2-Fig02 | 典型的なネットワーク構造（同じ 12 ノード、6 種類） | 架空データを用いた説明図 | C2-Fig02 | `cell-017` | `figures/C2-Fig02.png`（90,610 B、1000×1560） |
| C2-Fig03 | 同じグラフの 3 つの表現：図・隣接リスト・隣接行列 | 概念図・模式図 | C2-Fig03 | `cell-021` | `figures/C2-Fig03.png`（24,861 B、1000×1160） |
| C2-Fig04 | 連結成分と最大連結成分（架空の 9 ノード） | 架空データを用いた説明図 | C2-Fig04 | `cell-056` | `figures/C2-Fig04.png`（21,900 B、1000×640） |
| C2-Fig05 | ノード障害とエッジ障害の違い（架空の 7 ノード） | 架空データを用いた説明図 | C2-Fig05 | `cell-067` | `figures/C2-Fig05.png`（34,687 B、1000×1180） |
| C2-Fig06 | ランダム障害と次数の大きいノードの障害（模式図） | 概念図・模式図 | C2-Fig06 | `cell-081` | `figures/C2-Fig06.png`（37,372 B、1000×900） |
| C2-Fig07 | 代替経路（迂回路）による通信の回復（架空の 8 ノード） | 架空データを用いた説明図 | C2-Fig07 | `cell-121` | `figures/C2-Fig07.png`（25,278 B、1000×900） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
