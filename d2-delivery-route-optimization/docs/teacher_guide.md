# D2 教員用ガイド（検証・配布物の作り直し）

すべて `d2-delivery-route-optimization` ディレクトリで実行する。`PY=../c1-web-attack-detection/.venv/bin/python`（nbformat・nbclient・ipykernel・matplotlib がある既存の環境を借用。新しい venv は作らない）。

| 目的 | コマンド |
| --- | --- |
| Notebook の再生成（正本は build_notebook.py） | `$PY scripts/build_notebook.py`（学生の編集・実行結果があれば拒否。上書きは `--force`） |
| 学生用 unittest（未実装の状態） | `python3 -m unittest discover -s tests -v`（学生の課題はスキップ。`test_student_package` は教員用） |
| 参照実装・誤りの例による検証 | `$PY scripts/run_reference_check.py [--notebook] [--work-dir <dir>]` |
| 配布物の作成 | `python3 scripts/build_student_package.py [--force] [--output-dir <dir>]`（既定は dist/、Git 管理外） |

## run_reference_check.py が確かめること

1. 未実装のまま：unittest 成功（学生の課題はスキップ）、Notebook を最後まで実行でき、[OK]・[NG]・[エラー]・セルの例外が 0
2. 参照実装（`solutions/reference_solutions.py`）：unittest がスキップなしで成功、Notebook の確認がすべて [OK]
3. 必須 10 関数だけ参照実装：スキップは選択課題のテスト（test_optional）だけ。さらに「必須 ＋ 1 つのルート」の 4 状態（dynamic・drone・robot・common）で、ほかのルートが未実装でも例外が出ないこと、Notebook の [未実装] は「（選択）」だけ、実験の [スキップ] なし
4. モノレポの親フォルダから・matplotlib がない環境でも、参照実装の Notebook が動く
5. 誤りの例（`solutions/student_mistakes.py`）を 1 つずつ入れると、unittest（`--notebook` なら Notebook でも）が検出する

## 配布物の扱い

- 許可リスト方式（`ALLOWLIST`）。`scripts/`・`docs/`・`solutions/`・`CLAUDE.md`・`tests/test_student_package.py`・教員用 .gitignore は含めない。学生用 .gitignore は `STUDENT_GITIGNORE`。
- Notebook は実行結果・実行番号・教員用メタデータ（`d2_generator`）を消してから入れる。ZIP は日時を固定して作る（同じ内容なら同じ SHA-256）。
- チーム専用リポジトリへの導入は、教員の承認後に `team_project/install_team_starters.py` で行う（ZIP 自体はチームのリポジトリに置かない）。
  README の置き換え（`readme_replacements`）の候補は最終報告と `docs/development_status.md` を参照。

## データの作り直し（教員用）

| 目的 | コマンド |
| --- | --- |
| Tiny のデータ（期待値は参照実装で計算） | `python3 scripts/make_tiny_data.py` |
| 実データの抜粋（取得済みの元ファイルから） | `python3 scripts/prepare_real_data.py amazon <dir>`・`drone <dir>`・`osm <dir>` |

元ファイルの取得方法・取得日・SHA-256 は `data/dataset_sources.md`。元ファイル（Amazon 5.2 MB、ドローンの 30 便、Overpass の応答 0.3 MB）は保存していない（同じ手順で取り直せる）。
OpenStreetMap は時間とともに変わるので、取り直すと件数・形が変わる。取り直した場合は、Tiny 以外の期待値（テスト・Notebook の確認）と文書の件数を見直すこと。
