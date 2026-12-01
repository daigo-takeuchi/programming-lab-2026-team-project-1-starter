# D3 教員用ガイド（開発のルール・検証・配布物の作り直し）

すべて `d3-earthquake-route-planning` ディレクトリで実行する。`PY=../c1-web-attack-detection/.venv/bin/python`（nbformat・nbclient・ipykernel・matplotlib がある既存の環境を借用。新しい venv は作らない）。

## 開発のルール（Claude Code などで開発するとき）

- Git ルートは親のモノレポ（**公開リポジトリ**）。他のトピックに触れない。親 README は D3 の部分だけ。正式タイトルは変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。学生は配布された Notebook を直接編集する（生成スクリプトは配布しない。編集・実行済みの Notebook には上書きを拒否する）。
- 学生実装課題（17 関数、必須 10・選択 7）は Notebook の中。セルは「# 【学生実装課題：Level N】D3-…」で始め、関数の定義だけ。必須の実験は必須の関数だけを使う。選択の実験は `optional_` で始める。
- **公開するコードに探索・閉塞・規制・再計画の完成コードを書かない**。参照実装・誤りの例は `solutions/`（Git 管理外）。教員提供のモジュールは学生の関数を引数で受け取る。
- `CLAUDE.md`（このディレクトリの直下）は**学生向け**の生成 AI の利用方針で、配布物に入る。教員の開発のルールはこのファイルに書く。
- データ：同梱は OSM（ODbL）・N02（CC BY 4.0）・警視庁の公表内容の構造化（出典・加工の明示）と Synthetic だけ。N10（非商用・再配布不可）など、条件を確認できないものは同梱しない。
- 安全上の注意（README・Notebook の冒頭）を消さない。実際の災害時の行動を勧める表現、実在の地域の危険性を断定する表現を書かない。

## 検証

| 目的 | コマンド |
| --- | --- |
| Notebook の再生成 | `$PY scripts/build_notebook.py`（上書きは `--force`） |
| 学生用 unittest（未実装の状態） | `python3 -m unittest discover -s tests -v` |
| 参照実装・誤りの例による検証 | `$PY scripts/run_reference_check.py [--notebook] [--work-dir <dir>]` |
| 配布物の作成 | `python3 scripts/build_student_package.py [--force] [--output-dir <dir>]`（既定は dist/、Git 管理外） |
| Tiny のデータ | `python3 scripts/make_tiny_data.py`（期待値は参照実装で計算） |
| 実データの加工 | `python3 scripts/prepare_real_data.py rail <dir>`・`roads <dir>`（取得済みの元ファイルから。取得方法は data/dataset_sources.md） |

run_reference_check.py は、未実装（State A）・必須だけ（State B）・すべて（State C）・必須 ＋ 各ルート（search・rail・evacuation・restoration・common）・
親フォルダから・matplotlib なし・誤りの例（unittest と Notebook）を確かめる。参照実装の Notebook の「すべて実行」は約 30〜100 秒（環境による。2026-12-01 の WSL2 で 32〜52 秒）。

## 配布物

- 許可リスト方式（`ALLOWLIST`）。`scripts/`・`docs/`・`solutions/`・`tests/test_student_package.py` は含めない。`CLAUDE.md`（学生向け）は含める。
- チーム専用リポジトリへの導入は、教員の承認後に `team_project/install_team_starters.py` で行う。
- **注意（2026-12-01 時点の未解決事項）**：`install_team_starters.py` は `CLAUDE.md` を「配布しないファイル」として拒否する（`FORBIDDEN_NAMES`。ほかのトピックの CLAUDE.md は教員の開発用で配布しないため）。D3 の ZIP には学生向けの `CLAUDE.md` が入っているので、正式導入の前に、教員が ①導入スクリプトで学生向けの CLAUDE.md を許可する、②D3 の学生向けの方針を別の名前にする（または README に統合する）のどちらかを決める必要がある。詳しくは `development_status.md`。
