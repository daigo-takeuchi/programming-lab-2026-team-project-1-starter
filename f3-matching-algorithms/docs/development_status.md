# F-3 開発状況（2026-12-01 更新）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/f3-integrated-starter`（2026-12-01 に PR を作成して main にマージする） |
| 版 | **v1.0（2026-12-01 教員承認）** |
| 配布 ZIP | `dist/f3-matching-recommender-starter.zip`（Git 管理外）。SHA-256・大きさは下の登録候補を参照 |
| チームへの導入 | T017（PR のマージ・正式登録の後に導入。記録は team_project の starter_installations.json） |
| starter_packages.json | PR のマージ後に登録する（登録の正本は team_project の starter_packages.json。登録時に approved を true、merge_commit・pull_request を実際の値にする） |

## 教員の承認事項（2026-12-01）

- 正式タイトル：F3：出会いとマッチングのアルゴリズム ― AI・推薦システム・ソーシャルネットワーク（Matching Algorithms: AI, Recommender Systems and Social Networks）
- 構成：共通の Match Engine と、Life Match / Life Quest・Career Match / Career Quest・Social Connect / Network Quest
- 学生実装：必須 12・選択 9・計 21 関数。Life Quest の基本の実験は必須、Career・Social の本格的な実装は選択の発展課題、独自研究は必須
- 難易度：概念 ★★★☆☆（3/5）・実装 ★★★☆☆（3/5）・総合負荷 ★★★★☆（4/5）
- F4：独立した研究トピックとして存続（協力行動・信頼の形成・ゲーム理論・共同の意思決定・適応的な戦略を、より詳しく研究する）。今回 F4 のファイルは変更しない
- 旧公開履歴（7e2966d の旧 F3 の完成コード）：履歴の書き換え・force push はしない。チームのリポジトリには承認済み ZIP の展開内容だけを入れる
- データ：公開統計・O*NET・Synthetic data の構成を v1.0 として承認。利用条件を確認できないデータは加えない
- 承認対象の ZIP：35 ファイル、107,206 バイト、SHA-256 `7c4b250b5387957908fbe3b0a56028bc36ef8b18b611719c186f71aa80d05b0a`

最終技術監査の結果は `docs/final_audit.md`（v1.1 への申し送り：O*NET の商標記号と変更の文言、外部支援の発動の条件、住居費の仮定、compare_strategies の負担）。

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

1. 難易度は 2026-12-01 に教員が承認（親 README の ※10）。
2. 改訂前の公開コミット 7e2966d に旧 F3 の完成コードがある（履歴は書き換えていない。`docs/textbook_dependency_audit.md`）。
3. F4 は独立したトピックとして存続（2026-12-01 教員決定）。今回 F4 のファイルは変更していない。
4. Speed Dating などの研究データは、利用条件を確認できたら `data/optional/` に置く手順だけ用意してある。
5. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：35 ファイル、110,615 バイト、SHA-256 `569a779f1e133726f1c988702f1bdd9f561c692cdcd46a7eb4909b0aeb991cca`。v1.0 の ZIP（SHA-256 `7c4b250b5387957908fbe3b0a56028bc36ef8b18b611719c186f71aa80d05b0a`）の記録は上のとおり保持。
