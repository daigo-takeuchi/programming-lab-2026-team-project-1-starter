# CLAUDE.md：B-1 ルービックキューブ Starter

このファイルは、Claude Code でこのディレクトリを開発するときのルールです。作業を始める前に、次を読むこと。

1. `CLAUDE.md`（このファイル）
2. `docs/development_status.md`（現在の状況と残っていること）
3. `docs/algorithm_design.md`（状態表現・探索の仕様と、設計上の判断）
4. `docs/textbook_dependency_audit.md`（既存教材の監査、教科書依存の解消、RQ の対応）

## 目的

プログラミング演習Ⅰ（AI システム学科、Python 初学者）のチーム課題 B-1「ルービックキューブの解法アルゴリズムと計算量の比較」の自己完結型 Starter。
教科書のサンプルコード・外部ソルバー・外部 API なしで、状態表現・BFS・DFS・計算量を学ぶ。**完全なソルバーを作ることは目的ではない。**

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックのディレクトリに触れない**（C-1・F-1 は読み取り専用の参照対象）。
  親 README は B1 に関する部分だけを変更する。
- ディレクトリ名 `b1-rubiks-cube-solving/` と課題名は変えない。
- 教科書のコードを import・コピーしない（`textbook/` は使わない。ローカルの教科書コードは 2026-11-30 に削除済み）。
- **学生用ファイル（`search.py`・`advanced_search.py`・Notebook・README・TASKS・tests・data）に完成解答を書かない。** 参照実装は `solutions/`（Git 管理外）。
  公開テストに BFS などの完成した探索を書かない（基盤の検証は参照実装で行い、結果を文書に書く）。
- 学生の関数の数え方（展開・生成・重複・探索候補・訪問済み）は `search.py` の docstring と `search_common.py` が仕様。変えるときはテスト・Notebook・参照実装・誤りの例をそろえて直す。
- 未実装は `raise NotImplementedError("学生実装課題")`。`checker.check` は NotImplementedError だけを [未実装] にし、他の例外を隠さない。
- Notebook は `scripts/build_notebook.py` から生成する（ipynb を直接編集しない。出力を含めずにコミットする）。
- 探索の実験は必ず制限付き。Notebook の「すべて実行」で重い実験が走らないようにする。
- 実測していない数値を実測として書かない。状態数は前提（全体の向き、同色センター）を書く。N×N×N の一般式を推測で作らない。
- 学生向けの文章は自然で短い日本語。変数名・関数名・ファイル名は英語。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel あり）を借用する。新しい venv を作らない。
  標準ライブラリだけのスクリプトは `/usr/bin/python3` でもよい。
- Windows C: の空きが少ない（WSL の仮想ディスクも C: 上）。大きな探索結果・一時ファイルを残さない。
- 確認の手順：`<python> scripts/build_notebook.py` → `python3 -m unittest discover -s tests`（b1 ディレクトリで）
  → `<python> scripts/run_reference_check.py --notebook`（未実装・参照実装・誤りの例 15 種類、約 2 分）
  → `python3 scripts/build_student_package.py --force`。
- `data/scramble_cases.json` を変えるときは `scripts/build_scramble_cases.py`（参照実装で最短手数を確かめる）。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図があると止まる）。
- B1 は matplotlib を使わない（キューブは `visualization.show_cube` の HTML、表は文字）ため、`visual_style.py` を同梱しない。Notebook の中の `benchmark.print_table` は HTML の表（Notebook の外は文字の表。値・列は同じ）。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトに学生課題の完成コードを書かない。キューブの状態は教員提供の `cube.py` で計算し、探索の結果（展開数・状態数・解）は図に書かない（深さごとの状態数は count_states_by_depth の期待値、木の上限の数値は cell-099 の TODO の答えのため、記号だけで示す）。

