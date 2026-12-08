# E1 の図表の出典と作り方（E1 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> e1-robot-path-planning/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir e1-robot-path-planning --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir e1-robot-path-planning --base origin/main --config e1-robot-path-planning/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| E1-Fig01 | 実環境から Occupancy Grid へ（架空の倉庫） | 概念図・模式図 | E1-Fig01 | `e1-002` | `figures/E1-Fig01.png`（41,355 B、1000×1180） |
| E1-Fig02 | 4 近傍・8 近傍と、角のすり抜けの禁止 | 概念図・模式図 | E1-Fig02 | `e1-013` | `figures/E1-Fig02.png`（24,703 B、1000×760） |
| E1-Fig03 | ロボットの大きさと障害物の膨張（C 空間） | 概念図・模式図 | E1-Fig03 | `e1-020` | `figures/E1-Fig03.png`（26,107 B、1000×820） |
| E1-Fig04 | 線分の上の点だけを調べると、細い障害物をすり抜ける | 概念図・模式図 | E1-Fig04 | `e1-029` | `figures/E1-Fig04.png`（26,004 B、1000×700） |
| E1-Fig05 | BFS・Dijkstra・A* が展開する範囲の違い（模式図） | 概念図・模式図 | E1-Fig05 | `e1-053` | `figures/E1-Fig05.png`（16,235 B、1000×560） |
| E1-Fig06 | RRT の 1 回の拡張（サンプル・最も近いノード・steer・衝突判定） | 概念図・模式図 | E1-Fig06 | `e1-081` | `figures/E1-Fig06.png`（20,939 B、1000×700） |
| E1-Fig07 | 動的な環境：観測 → 地図の更新 → 再計画の判定 → 移動 | 概念図・模式図 | E1-Fig07 | `e1-100` | `figures/E1-Fig07.png`（34,736 B、1000×820） |
| E1-Fig08 | Pure Pursuit：先読み点と向きの誤差 α | 概念図・模式図 | E1-Fig08 | `e1-124` | `figures/E1-Fig08.png`（18,081 B、1000×720） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
