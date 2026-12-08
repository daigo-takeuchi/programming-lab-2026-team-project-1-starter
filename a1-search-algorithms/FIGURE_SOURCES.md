# A1 の図表の出典と作り方（A1 v1.2 Visual Learning Edition 候補。Phase 2.1 パイロット）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> a1-search-algorithms/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir a1-search-algorithms --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir a1-search-algorithms --base origin/main --config a1-search-algorithms/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| A1-Fig01 | この課題の全体像：探索の場面から、探索方法の選択まで | 概念図・模式図 | A1-Fig01 | `cell-002` | `figures/A1-Fig01.png`（44,604 B、1000×960） |
| A1-Fig02 | 探索回数の数え方（線形探索、架空の 8 個の配列） | 架空データを用いた説明図 | A1-Fig02＋A1-Fig03 | `cell-010` | `figures/A1-Fig02.png`（22,430 B、1000×620） |
| A1-Fig03 | 二分探索の探索範囲の縮小（昇順の配列、見つからない場合） | 架空データを用いた説明図 | A1-Fig04 | `cell-021` | `figures/A1-Fig03.png`（36,984 B、1000×1060） |
| A1-Fig04 | 探索回数の理論値：O(N) と O(log N) の増え方 | 理論的な関係を示す図 | A1-Fig05 | `cell-043` | `figures/A1-Fig04.png`（42,689 B、1000×1120） |
| A1-Fig05 | 前処理（ソート）を含めた探索戦略の総時間と損益分岐点（模式図） | 理論的な関係を示す図 | A1-Fig06 | `cell-048` | `figures/A1-Fig05.png`（25,134 B、1000×780） |

すべて教材の本文の式と架空の値から描いたもので、データファイル・学生の関数・`solutions/` を使っていません。架空の配列（`[12, 5, 31, 8, 26, 17, 3, 40]` と、その昇順）は、Notebook の例・動作確認・tests の配列と重ならないものを選びました。二分探索の手順（A1-Fig03）は手で求めた値を書いています（公開するコードに探索アルゴリズムの完成コードを書かない）。設計の A1-Tab01（探索方法の比較表）は、第2章（`cell-010`）と第7章（`cell-059`）に同じ内容の表があるため作りませんでした。
