# F-3 開発状況（2026-11-30）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/f3-integrated-starter`（ローカルのみ。push・PR・merge は未実施） |
| 版 | v1.0 候補（**教員の承認待ち**） |
| 配布 ZIP | `dist/f3-matching-recommender-starter.zip`（Git 管理外）。SHA-256・大きさは下の登録候補を参照 |
| チームへの導入 | 未実施（T017 は初期状態のまま） |
| starter_packages.json | **未登録**（下の候補は `approved: false`） |

## 構成

- Notebook `F3_matching_recommender_starter.ipynb`（正本は `scripts/build_notebook.py`）：Markdown 81・コード 48、学生実装課題 21 関数（必須 12・選択 9）。
- 教員提供モジュール 7 つ：matchdata・matchbench・matchcheck・matchviz・lifeenv・careerenv・socialenv。
- データ：公開統計 3 表（賃金・家計・生活時間）、O*NET 31.0 の抜粋（12 職業、600 行）、Tiny の 10 人。研究データ（Speed Dating・SNAP など）は同梱していない（`docs/data_audit.md`）。
- テスト：学生用 11 本（54 テストメソッド、ほかに common・notebook_tasks）＋ 教員用 `test_student_package`。

## 検証（scripts/run_reference_check.py --notebook）

| 状態 | 結果 |
| --- | --- |
| 1. 未実装 | unittest OK（スキップ 57）、Notebook 例外 0・[OK]/[NG]/[エラー] 0 |
| 2. 参照実装 | unittest OK（スキップ 0）、Notebook すべて [OK] |
| 2b. 必須だけ | unittest のスキップは選択課題だけ、必須の [未実装]・実験の [スキップ] なし |
| 2c. 必須 ＋ 1 ルート（life・career・social・common） | 4 状態とも Notebook 例外 0・[NG] 0 |
| 3・3b. 親フォルダから・matplotlib なし | すべて [OK] |
| 4. 誤りの例 42 個 | unittest で 42 / 42、Notebook でも 42 / 42 を検出 |
| Windows ネイティブ Python 3.12.4 | unittest 3 状態（未実装・必須だけ・すべて）OK。Notebook は未確認 |
| 配布 ZIP | 2 回の作成で SHA-256 一致、展開して単独で unittest・Notebook を実行、教員用ファイル・参照実装の混入なし |
| 導入スクリプトとの互換性 | 一時フォルダの模擬リポジトリ（T017 と同じ名前・初期状態）で `install_team_starters.py --dry-run/--apply/--check` が成功。本物の T017 には触れていない |

## 登録候補（starter_packages.json に追加する場合の案。今回は追加していない）

`sha256`・`expected_zip_bytes` は最終ビルドの値。`merge_commit`・`pull_request` は **PR のマージ後に記入**する（未確定）。

```json
"F3": {
  "version": "1.0",
  "source_directory": "f3-matching-algorithms",
  "zip_path": "f3-matching-algorithms/dist/f3-matching-recommender-starter.zip",
  "sha256": "7c4b250b5387957908fbe3b0a56028bc36ef8b18b611719c186f71aa80d05b0a",
  "merge_commit": "（未確定）",
  "pull_request": "（未確定）",
  "expected_file_count": 35,
  "expected_zip_bytes": 107206,
  "zip_root": "f3-matching-recommender-starter",
  "main_notebook": "F3_matching_recommender_starter.ipynb",
  "expected_student_functions": 21,
  "has_tests": true,
  "subtheme_undecided": false,
  "approved": false,
  "readme_replacements": [
    {"old": "GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。", "new": "このチーム専用リポジトリのファイルと Python だけで進められます。"},
    {"old": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`f3-matching-algorithms`、ZIP の場合は `f3-matching-recommender-starter`）を開く。", "new": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このリポジトリのフォルダ（clone したフォルダ）を開く。"},
    {"old": "```text\nf3-matching-algorithms/\n", "new": "```text\n（このリポジトリ）/\n"},
    {"old": "このフォルダ（またはモノレポの親フォルダ）を開く", "new": "このリポジトリのフォルダを VS Code で開く"}
  ],
  "max_uncompressed_bytes": 5000000
}
```

ZIP を作り直すと SHA-256 が変わる（README などを変えた場合）。承認の直前に作り直し、値を更新すること。

## 未解決・教員の判断が必要なこと

1. 難易度（★★★ / ★★★ / ★★★★）は提案。親 README の ※10 に記載。
2. 改訂前の公開コミット 7e2966d に旧 F3 の完成コードがある（履歴は書き換えていない。`docs/textbook_dependency_audit.md`）。
3. F4 は変更していない。F4 を今後どう扱うか（存続・F3 への案内の追加など）は教員の判断。
4. Speed Dating などの研究データは、利用条件を確認できたら `data/optional/` に置く手順だけ用意してある。
5. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。
