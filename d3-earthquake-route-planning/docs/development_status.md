# D3 開発状況（2026-12-01、学生の希望による改訂の後）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/d3-integrated-starter`（ローカルのみ。push・PR・マージはしていない） |
| 版 | **v1.0 の正式承認候補（教員の承認待ち）** |
| 正式タイトル | D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索（変更なし。副題「実道路ネットワークにおける災害時経路探索と動的再計画 ― BFS・Dijkstra・A*・Bellman–Fordの比較」は Notebook・README の中だけ） |
| 配布 ZIP | `dist/d3-earthquake-route-planning-starter.zip`（Git 管理外）。値は下の登録候補 |
| チームへの導入 | T011 NaV には**導入していない**（一時フォルダの模擬リポジトリでだけ確認。管理スクリプトは変更していない） |
| starter_packages.json・teams.json | 変更していない（正式登録は教員の承認後） |
| 難易度 | 親 README の ※12 に**提案**（概念 ★★★★☆・実装 ★★★☆☆・総合負荷 ★★★★☆）。表の値は暫定の基準（★★★☆☆・★★★☆☆・★★★☆☆）のまま |

## 教員の判断の反映（2026-12-01）

- 学生向けの生成 AI の利用方針は `AI_LEARNING_GUIDE.md`（配布物に入る。ChatGPT・Copilot などにも使える書き方）。`CLAUDE.md` は教員の開発用に戻し、配布物から除いた。`install_team_starters.py` の禁止ファイルの規則は変えていない。
- 正式タイトル・teams.json・T011 の README・チーム ID・チーム名・repository slug は変えていない。
- データの採用方針：主要道路（変更なし）・N02 鉄道（変更なし）・警視庁の規制の構造化（変更なし）・環七の方向による流入規制・環八の 600 秒（仮定）・N10 の非同梱・Synthetic なリスク・公園を仮想的な避難先の候補とする方式を維持。
  **両国周辺の詳細な道路は、教員の追加指示により東京湾岸詳細道路ネットワークに置き換えた**（追加指示が統合版の 2.4 より優先）。
- 旧公開コミット 7e2966d の旧 D3 の完成コード：既知の制約として受け入れ（履歴は書き換えていない）。
- **T011 の研究方向**：「災害時の経路探索アルゴリズムの比較」。BFS・Dijkstra・A*・Bellman–Ford の 4 手法を主要な比較の対象とする（Bellman–Ford は 50 ノード以下の人工のグラフ。実道路では BFS・Dijkstra・A*）。
  鉄道・避難・復旧・緊急物資の発展課題は残している。どこまで取り組むかは今後の相談で決める。`subtheme_undecided` は F1 のテーマ選択用のフラグなので、D3 では `false`（研究方向の記録はこの文書に書く）。

## 構成（改訂の前 → 後）

| 項目 | 改訂の前（27b1b52） | 改訂の後 |
| --- | --- | --- |
| 学生実装課題 | 17（必須 10・選択 7） | **18（必須 12・選択 6）** |
| 必須 | bfs_reachable・dijkstra・reconstruct_path・calculate_path_cost・閉塞・規制・リスク・目的地・再計画・集計 | **bfs**（(hops, pred) を返す）・dijkstra・reconstruct_path・calculate_path_cost・**a_star**・**bellman_ford**・閉塞・規制・リスク・目的地・replan_route（planner を追加）・集計 |
| 選択 | a_star・代替経路・情報の遅れ・複合交通・避難・復旧・パレート | 代替経路・情報の遅れ・複合交通・避難・復旧・パレート |
| 参照実装の行数（空行・コメントを除く） | 必須 120・選択 103、最長 a_star 28 | **必須 188・選択 75**、最長 bellman_ford 33（必須の最長も bellman_ford） |
| Notebook | Markdown 80・コード 47、第0〜14章、動作確認 11 か所 | **Markdown 102・コード 55、Stage 1〜3・第0〜18章、動作確認 13 か所（確認 113 件）** |
| 必須の実験 | 6 | **8**（1 4 手法の基本比較、2 規模と計算性能、3 実道路の平常時、4 道路閉塞、5 Tokyo Earthquake Challenge、6 リスク、7 動的再計画、8 Tokyo Waterfront Earthquake Challenge） |
| 実道路の詳細なネットワーク | 両国周辺 3,900 ノード・10,148 辺・公園 35 | **東京湾岸 5,559 ノード・11,429 辺・橋 290・代表地点 10・公園 257** |
| 教員提供モジュール | 7 | 7（disasterbench に 4 手法の比較の測定・Bellman–Ford の大きさの上限、disastercheck に確認の時間の上限、disasterdata に東京湾岸・規模の比較用の道路網、disasterenv に混雑のシナリオを追加。完成した探索のコードは含まない） |
| 学生用テスト | 44 テストメソッド | **71 テストメソッド**（tests/cases の期待値は教員が単純経路の全列挙などで計算。配布するテストに完成した探索のコードを入れない） |
| 誤りの例 | 45 | **学生 70（必須 63・選択 7）＋ 教員提供のモジュール 5** |

## 検証（2026-12-01、最後のコミットの内容で実行）

最後の全体の検証（`scripts/run_reference_check.py --notebook --jobs 3`）の結果：

開始 2026-12-01 14:43:46、終了 16:03 ごろ（約 80 分）。ログ：`~/Programming_Lab_2026/teacher_audit/d3/refcheck_final.log`、結果：`mutation_results_final.json`（Git 管理外）。
検証の途中で C ドライブの空きが約 0.25 GB まで減ったが、教員が Windows 側で空き容量を確保し（約 5.7〜6.0 GB）、検証は中断せずに完了した（書き込みエラーなし）。

| 確認 | 結果 |
| --- | --- |
| 1. 未実装（State A） | unittest OK（71 件、スキップ 55）、Notebook の例外 0・[OK]/[NG]/[エラー] 0（[未実装] 113・[スキップ] 15）、Run All 9.8 秒 |
| 2. 参照実装（State C） | unittest OK（スキップ 0）、Notebook の確認 113 件すべて [OK]、図 16、Run All 116.8 秒（3 並列の検証と同時の実行。単独では 88〜108 秒）。Bellman–Ford 法の呼び出し 450 回、最大 50 ノード・236 辺 |
| 2b. 必須だけ（State B） | unittest のスキップは選択課題（test_optional）の 6 件だけ。必須の [未実装]・必須の実験の [スキップ] なし。[OK] 100 |
| 2c. 必須 ＋ 各ルート（search・rail・evacuation・restoration・common） | 5 状態とも Notebook の例外 0・[NG] 0・[エラー] 0 |
| 3・3b. 親フォルダから・matplotlib なし | すべて [OK]（matplotlib なしでは図の代わりの文字表示 16 か所） |
| 4. 学生の誤りの例 70（必須 63・選択 7） | unittest 70 / 70 検出（assertion_failure 65・timeout 5）、Notebook 70 / 70 検出（すべて assertion_failure）。見逃し・判定保留（dead_kernel・infrastructure_error）0 |
| 4b. 教員提供のモジュールの誤りの例 5 | test_bench で 5 / 5 検出（assertion_failure 4・exception 1） |
| Windows ネイティブ Python 3.12.4 | unittest 3 状態（未実装：OK・スキップ 55、必須だけ：OK・スキップ 6、すべて：OK）。Notebook は未確認 |
| 配布 ZIP | 2 回の作成で SHA-256 一致。展開して単独で、外部接続を遮断して unittest（OK・スキップ 55）・Notebook（未実装の状態、例外 0、[未実装] 113・[スキップ] 15）・全データの読み込み・7 モジュールの import。D2 などほかのリポジトリへの依存なし |
| 管理スクリプトのテスト | team_project の 48 テスト OK |
| 模擬導入（T011） | 本物と同じハッシュの管理スクリプトで dry-run・apply・check・再 apply（スキップ）が成功。48 ファイル、import 7・tests 71（スキップ 55）、README のチーム情報・.gitignore・STARTER_ORIGIN.md・ZIP を置かない・git archive だけで動作。本物の T011 は変化なし |

## 登録候補（starter_packages.json に追加する場合の案。今回は追加していない）

`merge_commit`・`pull_request` は **PR のマージ後に記入**する。README などの配布物を変えると ZIP の SHA-256 が変わるので、承認の直前に作り直して値を確かめること。
既存のスキーマにない情報（必須 12・選択 6 の内訳など）は、この文書に書き、管理ファイルには追加しない。

```json
"D3": {
  "version": "1.0",
  "source_directory": "d3-earthquake-route-planning",
  "zip_path": "d3-earthquake-route-planning/dist/d3-earthquake-route-planning-starter.zip",
  "sha256": "a1de7041029ba77c0e36908867653960bdcfc9f64051d016ff6da769a6194603",
  "merge_commit": "（未確定）",
  "pull_request": "（未確定）",
  "expected_file_count": 47,
  "expected_zip_bytes": 914706,
  "zip_root": "d3-earthquake-route-planning-starter",
  "main_notebook": "D3_earthquake_route_planning_starter.ipynb",
  "expected_student_functions": 18,
  "has_tests": true,
  "subtheme_undecided": false,
  "approved": false,
  "readme_replacements": [
    {"old": "GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。", "new": "このチーム専用リポジトリのファイルと Python だけで進められます。"},
    {"old": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`d3-earthquake-route-planning`、ZIP の場合は `d3-earthquake-route-planning-starter`）を開く。", "new": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このリポジトリのフォルダ（clone したフォルダ）を開く。"},
    {"old": "```text\nd3-earthquake-route-planning/\n", "new": "```text\n（このリポジトリ）/\n"},
    {"old": "このフォルダ（またはモノレポの親フォルダ）を開く", "new": "このリポジトリのフォルダを VS Code で開く"}
  ],
  "max_uncompressed_bytes": 5000000
}
```

ZIP：47 ファイル、914,706 バイト（展開後 3,704,833 バイト）。前回（41 ファイル、740,764 バイト、SHA-256 `1dcc17fc…91d0`）からの変更：
追加 11（AI_LEARNING_GUIDE.md、東京湾岸のデータ 6、tests/cases/expected_cases.json、test_astar_bellman_ford・test_bench・test_cross）、削除 5（CLAUDE.md、両国周辺のデータ 4）、そのほかは内容を変更（Notebook・README・TASKS・モジュール・データの文書・テスト・Tiny）。
東京都区部の主要道路・鉄道・規制・ハザードのデータはバイト単位で変更なし。

## 作業開始時の記録

PC の電源断の後の再開（このセッション）の作業開始時に、管理ファイルの SHA-256・24 チームの HEAD・承認済み 10 パッケージの ZIP の SHA-256（すべて登録値と一致）・C ドライブの空き（3.61 GB）を
`~/Programming_Lab_2026/teacher_audit/d3/start_2026-12-01/` に保存した。前回の作業開始時のハッシュ（/tmp に保存していた）は失われていて復元できないので、前回との比較は更新日時による確認だけ。

## 未解決・教員の判断が必要なこと

1. 難易度の提案（概念 ★★★★☆・総合負荷 ★★★★☆）を承認するか、★★★☆☆ を維持するために何かを減らすか（例：A* を選択に戻す、実験 8 の S6・S7 を選択にする）。
2. 東京湾岸の徒歩の「並行する歩道を歩ける」仮定（OSM の foot=no の車道も歩ける）でよいか（footway を含めると約 3 万ノードになり、目標の規模を超える）。
3. 築地大橋は OSM のデータに橋の名前がないので、名前では使っていない（環二通りの高架として含まれる）。
4. 主要道路の簡略化（trunk・primary だけ）のため、第一次規制で一般車両が「環七の内側どうし」でも到達できない組がある（監査の 20 組で 0.7）。教育用モデルの制約として Notebook の考察で扱う。
5. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。
