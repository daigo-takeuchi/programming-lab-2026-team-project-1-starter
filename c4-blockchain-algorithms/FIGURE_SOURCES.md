# C4 の図表の出典と作り方（C4 v1.2 Visual Learning Edition 候補。Phase 2.2）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/`・`figure_manifest.json` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込みます（C1・D3・F1・A1 と同じ方式）。

- 図の生成：`PYTHONDONTWRITEBYTECODE=1 <python> c4-blockchain-algorithms/figure_sources/make_figures.py`（starter リポジトリの直下。共通スタイル `tools/visual_learning/vlstyle.py`）
- Notebook の再生成と図表の埋め込み：`<python> tools/visual_learning/vlbuild.py --topic-dir c4-blockchain-algorithms --notebook main`（`--check` で再現性の確認）。**`scripts/build_notebook.py` を直接 `--force` で実行しない**（図表が消える。図表があると止まるようにしてある）
- 教材の保護検査：`<python> tools/visual_learning/vlprotect.py --topic-dir c4-blockchain-algorithms --base origin/main --config c4-blockchain-algorithms/figure_sources/vl_protect.json`

| ID | 題 | 種類 | 設計（02_visual_content_design.md） | 挿入位置 | 画像 |
| --- | --- | --- | --- | --- | --- |
| C4-Fig01 | 中央集権型と分散型の台帳、この課題で作るもの | 概念図・模式図 | C4-Fig01 | `cell-002` | `figures/C4-Fig01.png`（49,315 B、1000×1240） |
| C4-Fig02 | ブロックの内部構造：6 つのフィールドから hash を計算する | 概念図・模式図 | C4-Fig02 | `cell-018` | `figures/C4-Fig02.png`（33,013 B、1000×900） |
| C4-Fig03 | previous_hash によるブロックの連結（架空の短縮ハッシュ） | 架空データを用いた説明図 | C4-Fig03 | `cell-036` | `figures/C4-Fig03.png`（18,988 B、1000×760） |
| C4-Fig04 | 1 ブロックの改ざんとハッシュの不一致（実験 B の形） | 架空データを用いた説明図 | C4-Fig04 | `cell-062` | `figures/C4-Fig04.png`（27,700 B、1000×820） |
| C4-Fig05 | 検出と改ざん耐性の違い | 概念図・模式図 | C4-Fig05 | `cell-063` | `figures/C4-Fig05.png`（32,769 B、1000×900） |
| C4-Fig06 | 難易度と平均の試行回数の理論的な関係（16ᵈ） | 理論的な関係を示す図 | C4-Fig06 | `cell-064` | `figures/C4-Fig06.png`（23,545 B、1000×700） |
| C4-Fig07 | Merkle Tree（8 件）と包含証明に必要な兄弟ノード | 概念図・模式図 | C4-Fig07 | `cell-087` | `figures/C4-Fig07.png`（18,319 B、1000×820） |

図はすべて `figure_sources/make_figures.py` の中の値（教材の本文の式・架空の値・手で求めた手順）から描いたもので、学生の関数・`solutions/` を使っていません。詳しい出典・目的・確認点は `figure_manifest.json` の各項目と、生成スクリプトの先頭の説明にあります。
