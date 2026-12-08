# E2 の図表の出典と作り方（E2 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> e2-computing-performance/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir e2-computing-performance --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir e2-computing-performance --base origin/main --config e2-computing-performance/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| E2-Fig02 | GPU の処理の時間の内訳と、測る範囲 | 概念図・模式図 | E2-Fig02 | `e2-010` | `figures/E2-Fig02.png`（27,236 B、1000×620） |
| E2-Fig01 | CPU と GPU の概念的な構造 | 概念図・模式図 | E2-Fig01 | `e2-014` | `figures/E2-Fig01.png`（43,672 B、1000×900） |
| E2-Fig03 | 逐次処理とデータ並列（AXPY） | 概念図・模式図 | E2-Fig03 | `e2-107` | `figures/E2-Fig03.png`（27,698 B、1000×700） |
| E2-Fig04 | Reduction：逐次と木構造 | 概念図・模式図 | E2-Fig04 | `e2-109` | `figures/E2-Fig04.png`（36,182 B、1000×900） |
| E2-Fig05 | Roofline の読み方（理論の形） | 理論的な関係を示す図 | E2-Fig05 | `e2-126` | `figures/E2-Fig05.png`（26,032 B、1000×700） |
| E2-Tab01 | CPU と GPU に向く処理（性質ごと） | 表 | E2-Tab01 | `e2-134` | `figure_sources/tables/E2-Tab01.md`（Markdown の表） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
