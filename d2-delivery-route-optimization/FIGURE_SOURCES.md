# D2 の図表の出典と作り方（D2 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> d2-delivery-route-optimization/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir d2-delivery-route-optimization --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir d2-delivery-route-optimization --base origin/main --config d2-delivery-route-optimization/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| D2-Fig01 | 配送拠点と 8 か所の配送先（架空の地図） | 架空データを用いた説明図 | D2-Fig01 | `cell-002` | `figures/D2-Fig01.png`（20,506 B、1000×860） |
| D2-Fig02 | 最短経路問題と巡回セールスマン問題の違い | 概念図・模式図 | D2-Fig02 | `cell-002` | `figures/D2-Fig02.png`（35,764 B、1000×1160） |
| D2-Fig03 | 地点と距離行列の対応 | 架空データを用いた説明図 | D2-Fig03 | `cell-012` | `figures/D2-Fig03.png`（27,955 B、1000×720） |
| D2-Fig04 | 訪問順の数 N! の増え方（理論値） | 理論的な関係を示す図 | D2-Fig04 | `cell-022` | `figures/D2-Fig04.png`（24,420 B、1000×700） |
| D2-Fig05 | 2-opt による交差の解消（架空の 5 地点） | 架空データを用いた説明図 | D2-Fig05 | `cell-034` | `figures/D2-Fig05.png`（38,421 B、1000×1160） |
| D2-Fig06 | 直線距離と道路の距離（架空の碁盤目の街） | 架空データを用いた説明図 | D2-Fig06 | `cell-040` | `figures/D2-Fig06.png`（22,012 B、1000×800） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
