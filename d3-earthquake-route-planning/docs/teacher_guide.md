# D3 教員用ガイド（開発のルール・検証・配布物の作り直し）

すべて `d3-earthquake-route-planning` ディレクトリで実行する。`PY=../c1-web-attack-detection/.venv/bin/python`（nbformat・nbclient・ipykernel・matplotlib がある既存の環境を借用。新しい venv は作らない）。

## 開発のルール（Claude Code などで開発するとき）

- 開発のルールの要約は `CLAUDE.md`（教員の開発用。配布物に入らない）。学生向けの生成 AI の利用方針は `AI_LEARNING_GUIDE.md`（配布物に入る）。
- Git ルートは親のモノレポ（**公開リポジトリ**）。他のトピックに触れない。親 README は D3 の部分だけ。正式タイトルは変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。学生は配布された Notebook を直接編集する（生成スクリプトは配布しない。編集・実行済みの Notebook には上書きを拒否する）。
- 学生実装課題（18 関数、必須 12・選択 6）は Notebook の中。セルは「# 【学生実装課題：Level N】D3-…」で始め、関数の定義だけ。必須の実験は必須の関数だけを使う。選択の実験は `optional_` で始める。
- **公開するコード（モジュール・テスト・Notebook）に探索・閉塞・規制・再計画の完成コードを書かない**。テストの期待値は `scripts/make_test_cases.py` が、単純経路の全列挙などの別の方法で計算して `tests/cases/expected_cases.json` に保存する。参照実装・誤りの例は `solutions/`（Git 管理外）。
- **Bellman–Ford 法は Stage 1（50 ノード・500 辺以下）だけ**（`disasterbench.check_bellman_ford_size`）。実道路・災害時・再計画の実験に使わない。
- データ：同梱は OSM（ODbL）・N02（CC BY 4.0）・警視庁の公表内容の構造化（出典・加工の明示）と Synthetic だけ。N10（非商用・再配布不可）など、条件を確認できないものは同梱しない。
- 安全上の注意（README・Notebook の冒頭）を消さない。実際の災害時の行動を勧める表現、実在の地域・橋の危険性を断定する表現を書かない。
- 監査の記録・元データは `~/Programming_Lab_2026/teacher_audit/d3/`（Git 管理外。/tmp だけに置かない）。

## 検証

| 目的 | コマンド |
| --- | --- |
| Notebook の再生成 | `$PY scripts/build_notebook.py`（上書きは `--force`） |
| 学生用 unittest（未実装の状態） | `python3 -m unittest discover -s tests -v` |
| テストの期待値の作り直し | `python3 scripts/make_test_cases.py`（参照実装が必要） |
| 参照実装・誤りの例による検証 | `$PY scripts/run_reference_check.py [--notebook] [--jobs 3] [--json <file>] [--only a,b] [--work-dir <dir>]` |
| 追加監査（規制の重なり・到達率 0・環八の遅れ・リスク・再計画・鉄道・東京湾岸の品質） | `python3 scripts/audit_d3.py` |
| 配布物の作成 | `python3 scripts/build_student_package.py [--force] [--output-dir <dir>]`（既定は dist/、Git 管理外） |
| Tiny のデータ | `python3 scripts/make_tiny_data.py`（期待値は参照実装で計算） |
| 実データの加工 | `python3 scripts/prepare_real_data.py rail <dir>`・`roads <dir>`・`waterfront <dir>`・`proxy_sidewalks <dir>`（仮想歩道辺の判定。取得済みの元ファイルから。取得方法は data/dataset_sources.md） |

run_reference_check.py は、未実装（State A）・すべて（State C、Bellman–Ford 法に渡されたグラフの最大の大きさも記録）・必須だけ（State B）・必須 ＋ 各ルート（search・rail・evacuation・restoration・common）・
親フォルダから・matplotlib なし・誤りの例（学生 70・教員提供 5。unittest と Notebook、検出の方法の内訳）を確かめる。
参照実装の Notebook の「すべて実行」は約 2 分。誤りの例を Notebook でも確かめると、3 並列で約 1 時間。

## 配布物

- 許可リスト方式（`ALLOWLIST`）。`scripts/`・`docs/`・`solutions/`・`CLAUDE.md`（教員の開発用）・`tests/test_student_package.py` は含めない。`AI_LEARNING_GUIDE.md`（学生向け）は含める。
- チーム専用リポジトリへの導入は、教員の承認後に `team_project/install_team_starters.py` で行う（このスクリプトは CLAUDE.md を配布しないファイルとして扱う。D3 の配布物には CLAUDE.md がないので、変更せずに導入できる）。
