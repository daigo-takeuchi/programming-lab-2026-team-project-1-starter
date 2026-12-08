# A2 の図表の出典と作り方（A2 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> a2-sorting-algorithms/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir a2-sorting-algorithms --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir a2-sorting-algorithms --base origin/main --config a2-sorting-algorithms/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| A2-Fig01 | この課題の全体像：並べ替えの場面から、アルゴリズムの選択まで | 概念図・模式図 | A2-Fig01 | `cell-002` | `figures/A2-Fig01.png`（45,331 B、1000×1000） |
| A2-Fig02 | 入力データの 6 種類の並び方（架空の 20 個） | 架空データを用いた説明図 | A2-Fig02 | `cell-014` | `figures/A2-Fig02.png`（22,660 B、1000×1080） |
| A2-Fig03 | バブルソートの 1 パス目（架空の 6 個の配列） | 架空データを用いた説明図 | A2-Fig03 | `cell-017` | `figures/A2-Fig03.png`（30,490 B、1000×1060） |
| A2-Fig04 | 選択ソート：最小値を選んで先頭と交換（1 回目） | 架空データを用いた説明図 | A2-Fig04 | `cell-020` | `figures/A2-Fig04.png`（18,049 B、1000×560） |
| A2-Fig05 | 挿入ソート：整列済みの部分への 1 要素の挿入 | 架空データを用いた説明図 | A2-Fig05 | `cell-023` | `figures/A2-Fig05.png`（20,318 B、1000×620） |
| A2-Fig06 | マージソートの分割と統合（8 個の配列） | 架空データを用いた説明図 | A2-Fig06 | `cell-030` | `figures/A2-Fig06.png`（34,804 B、1000×1180） |
| A2-Fig07 | partition（Lomuto 方式）：pivot による分割の前と後 | 架空データを用いた説明図 | A2-Fig07 | `cell-035` | `figures/A2-Fig07.png`（24,967 B、1000×700） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
