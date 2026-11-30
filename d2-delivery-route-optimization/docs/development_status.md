# D2 開発状況（2026-12-01）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/d2-integrated-starter`（ローカルのみ。push・PR・merge は未実施） |
| 版 | v1.0 候補（**教員の承認待ち**） |
| 正式タイトル | D2：配送ルートの最適化（変更なし。副題「宅配・フードデリバリー・ドローン・自律配送ロボットの最適化アルゴリズム」は教材の中だけ） |
| 配布 ZIP | `dist/d2-delivery-route-optimization-starter.zip`（Git 管理外）。値は下の登録候補 |
| チームへの導入 | 未実施（T010 は初期状態 `a6fabba` のまま。応用領域は未選択） |
| starter_packages.json | **未登録**（下の候補は `approved: false`） |

## 構成

- Notebook `D2_delivery_route_optimization_starter.ipynb`（正本は `scripts/build_notebook.py`）：Markdown 87・コード 48・第0〜13章、学生実装課題 17 関数（必須 10・選択 7）。
- 教員提供モジュール 6 つ：routedata・roadgraph・routebench・routecheck・routeviz・deliveryenv。
- データ：Tiny 13 件、Amazon の実配送 3 ルート（CC BY-NC 4.0）、日本橋周辺の実道路（OpenStreetMap、ODbL）、ドローンの実測 30 便の要約（CC BY 4.0）。監査は `dataset_audit.md`・`japan_dataset_audit.md`。
- テスト：学生用 8 本（54 テストメソッド、ほかに common・notebook_tasks）＋ 教員用 `test_student_package`。
- 教員用スクリプト：build_notebook・build_student_package・run_reference_check・make_tiny_data・prepare_real_data。

## 検証（scripts/run_reference_check.py --notebook）

| 状態 | 結果 |
| --- | --- |
| 1. 未実装（State A） | unittest OK（スキップ 57）、Notebook 例外 0・[OK]/[NG]/[エラー] 0 |
| 2. 参照実装（State C） | unittest OK（スキップ 0）、Notebook の確認 87 件すべて [OK]、図 11 |
| 2b. 必須だけ（State B） | unittest のスキップは選択課題（test_optional）の 8 件だけ、必須の [未実装]・必須の実験の [スキップ] なし |
| 2c. 必須 ＋ 1 ルート（dynamic・drone・robot・common） | 4 状態とも Notebook 例外 0・[NG] 0 |
| 3・3b. 親フォルダから・matplotlib なし | すべて [OK]（matplotlib なしでは図の代わりの文字表示 11 か所） |
| 4. 誤りの例 51 個（必須 40・選択 11） | unittest で 51 / 51、Notebook でも 51 / 51 を検出 |
| Windows ネイティブ Python 3.12.4 | unittest 3 状態（未実装・必須だけ・すべて）OK。Notebook は未確認 |
| 配布 ZIP | 2 回の作成で SHA-256 一致、展開して単独で unittest・Notebook・全データの読み込み、ネットワーク接続のコードなし、教員用ファイル・参照実装の混入なし |
| 導入スクリプトとの互換性 | 一時フォルダの模擬リポジトリ（T010 と同じ名前・初期状態）で `install_team_starters.py --dry-run/--apply/--check` が成功（35 ファイル）。本物の T010 には触れていない |

誤りの例の最初の検証では 51 個のうち unittest で 5 個、Notebook で 7 個を見逃した。1 個（入力を書き換える 2-opt）は等価な誤りの例だったので、実際に入力を書き換える誤りに作り直した。残りはテストの例が足りなかったので、テストと Notebook の確認を加えた（一覧から外したものはない）。

## 登録候補（starter_packages.json に追加する場合の案。今回は追加していない）

`merge_commit`・`pull_request` は **PR のマージ後に記入**する（未確定）。README などを変えると ZIP の SHA-256 が変わるので、承認の直前に作り直して値を更新すること。

```json
"D2": {
  "version": "1.0",
  "source_directory": "d2-delivery-route-optimization",
  "zip_path": "d2-delivery-route-optimization/dist/d2-delivery-route-optimization-starter.zip",
  "sha256": "dfd2f60e11f3421ef05c0a93a528cfdce2b327d50ad2eda3e550a14b5d1bc481",
  "merge_commit": "（未確定）",
  "pull_request": "（未確定）",
  "expected_file_count": 34,
  "expected_zip_bytes": 258328,
  "zip_root": "d2-delivery-route-optimization-starter",
  "main_notebook": "D2_delivery_route_optimization_starter.ipynb",
  "expected_student_functions": 17,
  "has_tests": true,
  "subtheme_undecided": false,
  "approved": false,
  "readme_replacements": [
    {"old": "GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。", "new": "このチーム専用リポジトリのファイルと Python だけで進められます。"},
    {"old": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`d2-delivery-route-optimization`、ZIP の場合は `d2-delivery-route-optimization-starter`）を開く。", "new": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このリポジトリのフォルダ（clone したフォルダ）を開く。"},
    {"old": "```text\nd2-delivery-route-optimization/\n", "new": "```text\n（このリポジトリ）/\n"},
    {"old": "このフォルダ（またはモノレポの親フォルダ）を開く", "new": "このリポジトリのフォルダを VS Code で開く"}
  ],
  "max_uncompressed_bytes": 5000000
}
```

`subtheme_undecided` は F1 のように「テーマを 1 つ選ぶ」トピック用のフラグで、D2 の応用ルートは全チーム共通の課題の中で独自研究の段階に選ぶので `false`。T010 の応用領域は未選択のまま（教員が決める）。

## 未解決・教員の判断が必要なこと

1. 難易度の提案（★★★ / ★★★ / ★★★：総合負荷を ★★★★ から下げる）。親 README の ※11。
2. 改訂前の公開コミット 7e2966d に旧 D2 の完成コード（最近傍法・全探索・ランダム探索）がある（履歴は書き換えていない）。
3. Amazon のデータは CC BY-NC 4.0（非営利）。授業での利用は非営利だが、学生が商用のサービスに発展させる場合は別に確認が必要（README・licenses に明記）。
4. 加工した OSM のデータ（nihonbashi_*）は ODbL で公開する（教材の公開リポジトリと配布 ZIP の中で、帰属表示とライセンスを明記済み）。
5. 日本国内の実配送の記録・実測の交通データは未取得（`japan_dataset_audit.md`）。xROAD・交通量 API を使う場合は、教員が規約を確認して登録する必要がある。
6. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。
