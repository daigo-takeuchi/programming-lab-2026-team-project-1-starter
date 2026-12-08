# F3 の図表の出典と作り方（F3 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> f3-matching-algorithms/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir f3-matching-algorithms --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir f3-matching-algorithms --base origin/main --config f3-matching-algorithms/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| F3-Fig01 | Match Engine と 3 つのサービス、推薦から長期の結果まで | 概念図・模式図 | F3-Fig01 | `cell-002` | `figures/F3-Fig01.png`（57,882 B、1000×1080） |
| F3-Fig02 | 3 つの類似度：集合・ベクトル・0〜1 の値（架空の 2 人） | 架空データを用いた説明図 | F3-Fig04 | `cell-016` | `figures/F3-Fig02.png`（41,348 B、1000×1180） |
| F3-Fig03 | p から見た q と、q から見た p の適合性は違う（架空の P・Q） | 架空データを用いた説明図 | （追加）2.2 の非対称な適合性 | `cell-019` | `figures/F3-Fig03.png`（31,162 B、1000×860） |
| F3-Fig04 | スコア表から希望順位のリストを作る（架空の X1〜X3） | 架空データを用いた説明図 | F3-Fig02・F3-Tab02 | `cell-031` | `figures/F3-Fig04.png`（34,179 B、1000×900） |
| F3-Fig05 | 同じ希望順位でも、Greedy と受け入れ保留方式で結果が違う（架空の 3 × 3） | 架空データを用いた説明図 | F3-Fig03 | `cell-041` | `figures/F3-Fig05.png`（37,577 B、1000×900） |
| F3-Tab01 | マッチングの評価指標の意味と読み方 | 表 | F3-Tab01 | `cell-041` | `figure_sources/tables/F3-Tab01.md`（Markdown の表） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
