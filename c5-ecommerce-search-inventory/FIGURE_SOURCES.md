# C5 の図表の出典と作り方（C5 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> c5-ecommerce-search-inventory/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir c5-ecommerce-search-inventory --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir c5-ecommerce-search-inventory --base origin/main --config c5-ecommerce-search-inventory/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| C5-Fig01 | EC サイトの画面と、各操作が呼ぶ関数（架空） | 概念図・模式図 | C5-Fig01 | `cell-002` | `figures/C5-Fig01.png`（49,635 B、1000×1100） |
| C5-Fig02 | 3 つの方式は、同じ商品の辞書を指す | 架空データを用いた説明図 | C5-Fig02 | `cell-016` | `figures/C5-Fig02.png`（27,851 B、1000×880） |
| C5-Fig03 | カテゴリと価格による絞り込み（架空の 6 商品） | 架空データを用いた説明図 | C5-Fig03 | `cell-038` | `figures/C5-Fig03.png`（39,689 B、1000×1080） |
| C5-Fig04 | 注文から在庫の更新まで（異常な入力の扱いを含む） | 概念図・模式図 | C5-Fig04・C5-Fig05 | `cell-060` | `figures/C5-Fig04.png`（43,199 B、1000×1120） |
| C5-Fig05 | 商品の登録：3 つの索引を同時に更新する | 概念図・模式図 | C5-Fig04（複数の索引の同時更新） | `cell-076` | `figures/C5-Fig05.png`（41,463 B、1000×1040） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
