# D3 開発状況（2026-12-01）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/d3-integrated-starter`（ローカルのみ。push・PR・マージはしていない） |
| 版 | **v1.0 候補（教員の承認待ち）** |
| 正式タイトル | D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索（変更なし。副題「首都直下地震を想定した交通ネットワーク・避難経路・動的再計画」／Tokyo Earthquake Challenge は教材の中だけ） |
| 配布 ZIP | `dist/d3-earthquake-route-planning-starter.zip`（Git 管理外）。値は下の登録候補 |
| チームへの導入 | T011 NaV には**導入していない**（一時フォルダの模擬リポジトリでだけ確認） |
| starter_packages.json・teams.json | 変更していない（正式登録は教員の承認後） |
| 難易度 | 親 README の ※12 に**提案**として記載（概念 ★★★☆☆・実装 ★★★☆☆・総合負荷 ★★★☆☆、教員の確認待ち） |

開発の途中（全体検証の 2 回目の実行中）に PC の電源が切れて中断した。再開時に、Git 管理外の一時フォルダ（OSM・N02 の元ファイル、作業開始時の管理ファイルの SHA-256 の記録、模擬導入のスクリプト）が失われていたことを確認した。
元ファイルの SHA-256 と取得日時は `data/dataset_sources.md` に記録済みで、加工したデータはリポジトリにある。管理ファイルは更新日時（すべて 2026-12-01 07:19 の D2 導入以前）で変化がないことを確かめた。模擬導入のスクリプトは作業記録から作り直した。

## 構成

- Notebook `D3_earthquake_route_planning_starter.ipynb`（正本は `scripts/build_notebook.py`）：Markdown 80・コード 47・第0〜14章、学生実装課題 17 関数（必須 10・選択 7）、動作確認のセル 11 か所。
- 必須 10：bfs_reachable・dijkstra・reconstruct_path・calculate_path_cost・apply_road_closures・apply_traffic_restrictions・calculate_risk_adjusted_cost・find_best_destination・replan_route・evaluate_routing_strategy。
- 選択 7：ルート A（search）a_star・find_alternative_routes・simulate_partial_observation、ルート B（rail）multimodal_shortest_path、ルート C（evacuation）assign_evacuation_destinations、ルート D（restoration）evaluate_restoration_priority、共通 pareto_front。
- 参照実装（`solutions/`、Git 管理外）：必須 120 行・選択 103 行（空行・コメントを除く）。必須で最長は dijkstra の 25 行、全体で最長は a_star の 28 行。
- 教員提供モジュール 7 つ：disasterdata・disastergraph・disasterrules・disasterenv・disasterbench・disastercheck・disasterviz（学生の関数は引数で受け取る。完成コードは含まない）。
- データ：Tiny 4 グラフ（Synthetic）、東京都区部の主要道路（OSM、8,079 ノード・11,014 辺）、両国周辺の詳細な道路（OSM、3,900 ノード・10,148 辺、公園 35）、鉄道（N02 2023、793 駅・764 区間）、警視庁の規制の構造化（4 規則）、Synthetic のハザード。監査は `dataset_audit.md`、仮定は `model_assumptions.md`、旧教材との対応は `legacy_mapping.md`。
- テスト：学生用 6 本（44 テストメソッド、ほかに common・notebook_tasks）＋ 教員用 `test_student_package`（6）。
- 教員用スクリプト：build_notebook・build_student_package・run_reference_check・make_tiny_data・prepare_real_data。

## 検証（scripts/run_reference_check.py --notebook、2026-12-01 再開後）

| 状態 | 結果 |
| --- | --- |
| 1. 未実装（State A） | unittest OK（スキップ 36）、Notebook 例外 0・[OK]/[NG]/[エラー] 0（[未実装] 77・[スキップ] 11） |
| 2. 参照実装（State C） | unittest OK（スキップ 0）、Notebook の確認 77 件すべて [OK]、図 11 |
| 2b. 必須だけ（State B） | unittest のスキップは選択課題（test_optional）の 8 件だけ、必須の [未実装]・必須の実験の [スキップ] なし |
| 2c. 必須 ＋ 1 ルート（search・rail・evacuation・restoration・common） | 5 状態とも Notebook 例外 0・[NG] 0 |
| 3・3b. 親フォルダから・matplotlib なし | すべて [OK]（matplotlib なしでは図の代わりの文字表示 11 か所） |
| 4. 誤りの例 45 個（必須 37・選択 8） | unittest で 45 / 45、Notebook でも 45 / 45 を検出 |
| Windows ネイティブ Python 3.12.4 | unittest 3 状態（未実装・必須だけ・すべて）OK。Notebook は未確認 |
| 配布 ZIP | 2 回の作成で SHA-256 一致。展開して単独で（ネットワークの名前空間を分けて外部接続を遮断）unittest・Notebook（未実装の状態、例外 0）・全データの読み込み。教員用ファイル・参照実装・絶対パスの混入なし |
| 管理スクリプトのテスト | team_project の 48 テスト OK |

再開後の 1 回目の検証では、Notebook が誤りの例 3 個（同じ辺の遅れを合計しない・同じコストで ID の大きい方を選ぶ・違反の数を集計しない）を見逃した（unittest は検出）。Notebook の確認の例が足りなかったので、3 つの確認を追加した（一覧から外したものはない）。
その前の検証では、`test_real_phase1_no_inflow_for_cars` が緊急自動車専用路の辺を流入の対象に数えていた（テストの誤り）ので直した。

## 模擬導入（T011）

一時フォルダに T011 と同じ名前・初期状態の模擬リポジトリを作り、`install_team_starters.py --dry-run/--apply/--check` を実行した。本物の T011（main、f3a5829、1 コミット、clean、remote なし）は変化していない。

- **そのままの導入スクリプトでは失敗する**：`CLAUDE.md: 配布しないファイル`（`FORBIDDEN_NAMES` に `claude.md` がある）。
- 一時フォルダのコピーでだけ `claude.md` の禁止を外すと成功した：42 ファイル（ZIP の 41 ＋ STARTER_ORIGIN.md）、import 7 モジュール・tests 44（スキップ 36）が成功、README のチーム情報を保持、.gitignore を統合、ZIP は置かない、`git archive` したファイルだけで unittest とデータの読み込みが成功、`--check` で導入済み 1。

## 登録候補（starter_packages.json に追加する場合の案。今回は追加していない）

`merge_commit`・`pull_request` は **PR のマージ後に記入**する。README などを変えると ZIP の SHA-256 が変わるので、承認の直前に作り直して値を更新すること。

```json
"D3": {
  "version": "1.0",
  "source_directory": "d3-earthquake-route-planning",
  "zip_path": "d3-earthquake-route-planning/dist/d3-earthquake-route-planning-starter.zip",
  "sha256": "1dcc17fce927aca81ad037b0bbd01ea4e9424340c387dcfa8c797209b62691d0",
  "merge_commit": "（未確定）",
  "pull_request": "（未確定）",
  "expected_file_count": 41,
  "expected_zip_bytes": 740764,
  "zip_root": "d3-earthquake-route-planning-starter",
  "main_notebook": "D3_earthquake_route_planning_starter.ipynb",
  "expected_student_functions": 17,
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

ZIP：41 ファイル、740,764 バイト（展開後 2,941,034 バイト）。

## 未解決・教員の判断が必要なこと

1. **学生向け CLAUDE.md と導入スクリプトの不整合**（上の模擬導入）。①導入スクリプトで（D3 などのパッケージに限って）学生向けの CLAUDE.md を許可する、②学生向けの方針を別の名前のファイルにする／README に統合する、のどちらか。①は管理スクリプトとそのテストの変更、②は ZIP の作り直し（SHA-256 が変わる）になる。
2. 難易度（親 README ※12）は提案のまま。
3. 警視庁の規制の区間（緊急自動車専用路・緊急交通路）と環七・環八の内側・外側の判定は近似（mapping_confidence は medium〜low）。公式の規制図と一致する実用の規制ネットワークではない（README・Notebook・model_assumptions に明記）。
4. 緊急輸送道路 N10（2024）は「非商用」で複製物の再配布ができないため同梱していない（optional の README で各自の取得を案内）。
5. 公式の避難場所（国土地理院・東京都）、地域危険度、2011 年の実測の交通データは取得できなかった（`dataset_audit.md`）。避難先は OSM の公園、ハザードは Synthetic。
6. 旧 D3 の公開コミット 7e2966d に BFS・Dijkstra 法・A* の完成コード（`routing.py`）がある（履歴は書き換えていない）。
7. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。
