# CLAUDE.md：D3 東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索 統合 Starter（教員の開発用。学生には配布しない）

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/teacher_guide.md`・`docs/model_assumptions.md`・`docs/dataset_audit.md`・`docs/final_audit.md`・`docs/legacy_mapping.md` を読むこと。
学生向けの生成 AI の利用方針は `AI_LEARNING_GUIDE.md`（配布物に入る）。このファイルは配布物に入らない（チームのリポジトリへの導入スクリプトも CLAUDE.md を配布しないファイルとして扱う）。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は D3 の部分だけ。ディレクトリ名・正式タイトルは変えない（副題は Notebook の中だけ）。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（18 関数、必須 12・選択 6）は **Notebook の中**。セルは「# 【学生実装課題：Level N】D3-…」で始め、関数の定義だけ。必須の実験は必須の関数だけを使う。選択の実験の関数名は `optional_` で始める。
- **公開するコード（モジュール・テスト・Notebook）に探索・閉塞・規制・再計画の完成コードを書かない**。テストの期待値は `scripts/make_test_cases.py` で別の方法で計算して `tests/cases/` に保存する。参照実装・誤りの例は `solutions/`（Git 管理外）。教員提供のモジュールは学生の関数を引数で受け取る。
- **Bellman–Ford 法は Stage 1（50 ノード・500 辺以下）だけ**。実道路・災害時・再計画の実験に使わない（`disasterbench.check_bellman_ford_size`）。
- データ：同梱は OSM（ODbL）・N02（CC BY 4.0）・警視庁の公表内容の構造化（出典・加工の明示）と Synthetic だけ。N10（非商用・再配布不可）など、条件を確認できないものは同梱しない。元データは `~/Programming_Lab_2026/teacher_audit/d3/raw/`（/tmp だけに置かない）。
- 安全上の注意（README・Notebook の冒頭）を消さない。実際の災害時の行動を勧める表現、実在の地域・橋の危険性を断定する表現を書かない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認の手順は `docs/teacher_guide.md`。

## グラフの日本語フォント（全トピック共通の規約。Phase 1.6b で提案）

- 正本は `visual_style.py`（Notebook 型のトピックは `tools/visual_learning/vl_notebook_cells.py` の `FONT_CELL`）。トピックごとに書き換えない。
- まず既存の日本語フォントを名前と既知の場所で探して使う（ファイルを直接登録するので再起動は不要）。
- 自動導入は **Google Colab のランタイムの中だけ**（`fonts-ipaexfont-gothic` を apt で 1 つ、`--no-install-recommends`、タイムアウト付き）。
- WSL・Windows・macOS・VS Code・ローカルの Jupyter では**何もインストールしない**。
- 見つからない・導入に失敗したときは英語（ローマ字）のラベルに切り替え、エラーにしない。フォント処理で計算や課題の進行を止めない。
- ランタイムの再起動を求めない。確認用に `VISUAL_STYLE_FORCE_NO_JP_FONT=1` で「フォントなし」の経路を強制できる。
- 規約を変えたときは Notebook を再生成し、Colab で再確認する。
