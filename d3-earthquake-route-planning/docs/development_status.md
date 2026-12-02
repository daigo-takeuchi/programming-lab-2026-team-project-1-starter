# D3 開発状況（2026-12-01、案 E の追加改訂の後に教員が正式承認）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/d3-integrated-starter`（正式承認コミットの後に push・PR・main へマージ。PR 番号・マージコミットは `team_project/starter_packages.json` に記録） |
| 版 | **v1.0（2026-12-01 教員正式承認）** |
| 承認された ZIP | SHA-256 `7f8b2d8f6caa6c977317aa05c919ec08d552ac84d783c790ed5557527aa26adb`（49 ファイル・946,955 バイト）。**旧候補** `a1de7041…6194603`（47 ファイル・914,706 バイト）は**承認されておらず、使わない**（`~/Programming_Lab_2026/teacher_audit/d3/revE_start_2026-12-01/old_candidate_a1de7041.zip` に保存） |
| 正式タイトル | D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索（変更なし） |
| チームへの導入 | 正式登録の後、T011 NaV に既存の管理スクリプト（変更なし）で導入する（導入コミットは `team_project/starter_installations.json` に記録） |
| starter_packages.json・teams.json | 正式承認・マージの後に D3 を登録する（`approved: true`・上の SHA・49 ファイル・946,955 バイト・18 関数・`subtheme_undecided: false`） |

## 経緯

1. 2026-12-01 に学生の希望で改訂（Bellman–Ford 法の追加・A* の必須化・東京湾岸詳細道路ネットワーク）。旧候補 `a1de7041…` を作った。
2. 正式承認の指示（難易度 概念 ★4・実装 ★3・総合 ★4 などの教員判断）を受け、承認の前の監査で、徒歩のグラフが foot=no の車道（東京湾岸 676 辺・主要道路 1,299 辺）と歩行者の通行禁止の道路トンネル（20 辺）を歩けるものとして扱っていることが分かり、承認の作業を止めた。
3. 教員の判断（案 E ＋ 主要道路は「Strict ＋ 徒歩の比較を外す」）で、徒歩のネットワークだけを追加改訂した（このページ）。

## 教員の正式判断（2026-12-01）

難易度（概念 ★★★★☆・実装 ★★★☆☆・総合負荷 ★★★★☆。親 README の表と ※12 を更新した）、
必須 12・選択 6、4 手法の必須化、Bellman–Ford 法は小規模の人工グラフ（50 ノード・500 辺以下）だけ、東京湾岸詳細道路ネットワーク、築地大橋を名前で特定しない、
主要道路網の簡略化による制約、旧公開コミット 7e2966d を書き換えない、N10 の非同梱、環八の遅れの近似と重複、公園を仮想的な避難先の候補とする方式。
**T011 の研究方向**：「災害時の経路探索アルゴリズムの比較」（4 手法。鉄道・避難・復旧・緊急物資の発展課題は残す）。`subtheme_undecided` は `false`。

## 追加改訂（案 E）の内容

| 対象 | 変更 |
| --- | --- |
| 東京湾岸の徒歩 | **Strict Pedestrian Network**（foot=no の車道・foot の指定のない道路トンネル・access=no の道路を使わない）と **Proxy Sidewalk Network**（Strict ＋ 根拠のある区間だけの仮想歩道辺 594 辺 × 両方向）。Notebook の徒歩の実験の既定は Proxy |
| 仮想歩道辺の判定 | `scripts/prepare_real_data.py proxy_sidewalks`（既存の元データだけ。新しい取得なし）→ `data/real/tokyo_waterfront_proxy_sidewalks.csv`（676 行。根拠・信頼度・理由） |
| 主要道路の徒歩 | Strict だけ。Proxy は作らない。23 区の歩道データは取得しない |
| 実験 5 | 徒歩の列を外した（車両 3 区分は同じ結果）。Strict の徒歩の到達 2 / 12 をモデルの制約として Notebook・監査に記録 |
| ルート B | 主要道路の徒歩は Strict。「徒歩だけ」の遠回り・到達不能の制約を明記（鉄道の有利さの根拠にしない）。**東京湾岸の徒歩 ＋ 鉄道**の選択の実験を追加（`load_rail(network="waterfront")`） |
| 実験 8 | 徒歩の閉塞を仮想歩道辺にも広げる（`walk_edges_for`。橋の閉塞では橋の仮想歩道辺も閉塞）。車両だけの規制は徒歩に当てない |
| 選択 RQ11 | 「歩道の表し方は、災害時の徒歩の到達可能性・移動時間・橋への依存の推定にどの程度影響するか」（第13章の比較の実験。必須の関数だけで動く。必須の実験は 8 のまま） |
| 変えていないもの | 学生の 18 関数のセル（ハッシュが同じ）・参照実装・確認セル 14（並びと内容が同じ）・探索の仕様・必須の実験の数・RQ1〜10・車両のグラフ（ハッシュが同じ） |

構成：Notebook Markdown 104・コード 57（161 セル）、学生用テスト 81 メソッド（test_walk_network 10 を追加）、教員提供モジュール 7（disasterdata を変更）、誤りの例 学生 70・教員提供 12（徒歩 7 を追加）。

## 検証（2026-12-01、案 E の内容で実行）

| 確認 | 結果 |
| --- | --- |
| 1. 未実装（State A） | unittest OK（81 件、スキップ 56）、Notebook の例外 0・[OK]/[NG]/[エラー] 0（[未実装] 113・[スキップ] 17） |
| 2. 参照実装（State C） | unittest OK（スキップ 0）、Notebook の確認 113 件すべて [OK]、図 17。Bellman–Ford 法は 450 回・最大 50 ノード・236 辺 |
| 2b. 必須だけ（State B） | unittest のスキップは選択課題の 6 件だけ。必須の [未実装]・必須の実験の [スキップ] なし |
| 2c. 必須 ＋ 各ルート（5 通り） | すべて Notebook の例外 0・[NG] 0 |
| 3・3b. 親フォルダから・matplotlib なし | すべて [OK]（文字表示 17 か所） |
| 4. 学生の誤りの例 70（unittest） | 70 / 70 検出（assertion_failure 65・timeout 4・resource_limit_exceeded 1（bfs_no_visited。メモリの上限で止まった。参照実装は同じ上限で成功）） |
| 4'. 学生の誤りの例（Notebook） | **再実行 14**：変更したセル（データの読み込み・実験 5・実験 8・鉄道）と新しい実験が使う関数の誤り（dijkstra 2・reconstruct_path・calculate_path_cost・bfs 2・閉塞 2・規制 2・a_star・replan・multimodal・集計）→ 14 / 14 検出（すべて [NG]）。**再利用 56**：前回（a1de7041 の候補、14:43〜16:03 の全体の検証）の結果。根拠：検出はすべて確認セルの [NG] で、確認セル 14 は改訂の前と並び・内容が同じ（Tiny などの人工のグラフだけを使い、東京湾岸の徒歩のデータを使わない）、学生の関数・参照実装も同じ |
| 4b. 教員提供のモジュールの誤りの例 12 | 12 / 12 検出（既存 5、徒歩 7：foot=no の無視・トンネルの除外忘れ・根拠のない仮想歩道辺・Strict への混入・橋の閉塞で仮想歩道辺を閉塞しない・車両のグラフの変更・主要道路の徒歩の仮定） |
| 車両の実験の不変性 | 東京湾岸・主要道路の車両のグラフと鉄道の駅・リンク・乗換のハッシュが改訂の前と同じ。参照実装の車両の結果（実験 3・4・5・7・8）が実行時間を除いて同じ |
| Windows ネイティブ Python 3.12.4 | unittest 3 状態（OK・スキップ 56、OK・スキップ 6、OK）。Notebook・Python 3.13・3.14 は未確認 |
| 配布 ZIP | 2 回の作成でバイト一致。展開して単独で、外部接続を遮断して unittest・Notebook（未実装、例外 0）・全データ（Strict・Proxy・判定の記録・主要道路・鉄道・東京湾岸の鉄道）・7 モジュールの import |
| 模擬導入（T011） | 本物と同じハッシュの管理スクリプトで dry-run・apply・check・再 apply（スキップ）が成功。50 ファイル、import 7・tests 81（スキップ 56）、git archive だけで動作。本物の T011 は変化なし |
| 管理スクリプトのテスト | 48 OK |

ログ・結果（Git 管理外）：`~/Programming_Lab_2026/teacher_audit/d3/refcheck_revE.log`・`mutation_results_revE_unittest.json`・`refcheck_revE_notebook_subset.log`・`mutation_results_revE_notebook_subset.json`（前回の全体の検証は `refcheck_final.log`・`mutation_results_final.json`）。

## 登録の内容（starter_packages.json。merge_commit・pull_request はマージの後の実際の値を登録する）

```json
"D3": {
  "version": "1.0",
  "source_directory": "d3-earthquake-route-planning",
  "zip_path": "d3-earthquake-route-planning/dist/d3-earthquake-route-planning-starter.zip",
  "sha256": "7f8b2d8f6caa6c977317aa05c919ec08d552ac84d783c790ed5557527aa26adb",
  "merge_commit": "（未確定）",
  "pull_request": "（未確定）",
  "expected_file_count": 49,
  "expected_zip_bytes": 946955,
  "zip_root": "d3-earthquake-route-planning-starter",
  "main_notebook": "D3_earthquake_route_planning_starter.ipynb",
  "expected_student_functions": 18,
  "has_tests": true,
  "subtheme_undecided": false,
  "approved": true,
  "readme_replacements": [
    {"old": "GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。", "new": "このチーム専用リポジトリのファイルと Python だけで進められます。"},
    {"old": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`d3-earthquake-route-planning`、ZIP の場合は `d3-earthquake-route-planning-starter`）を開く。", "new": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このリポジトリのフォルダ（clone したフォルダ）を開く。"},
    {"old": "```text\nd3-earthquake-route-planning/\n", "new": "```text\n（このリポジトリ）/\n"},
    {"old": "このフォルダ（またはモノレポの親フォルダ）を開く", "new": "このリポジトリのフォルダを VS Code で開く"}
  ],
  "max_uncompressed_bytes": 5000000
}
```

ZIP：49 ファイル、946,955 バイト（展開後 3,875,666 バイト）。旧候補からの変更：追加 2（`data/real/tokyo_waterfront_proxy_sidewalks.csv`・`tests/test_walk_network.py`）、
変更 9（Notebook・README・TASKS・data の README・データ辞書・マニフェスト・出典・disasterdata.py・tests/test_data.py）、削除 0。

## 正式承認で受け入れた事項と既知の制約

教員が承認・受容したもの：必須 12・選択 6、4 手法の必須化、必須の実験 8、RQ1〜10 と選択の RQ11、Notebook 161 セル、学生用テスト 81、
Bellman–Ford 法は小規模の人工グラフだけ、東京湾岸の Strict・Proxy（東京湾岸の実験の既定は Proxy、Strict は比較対照）、仮想歩道辺の採用の条件（10 m ごと・9 割以上・25 m・30 度・layer と橋の一致・両端 30 m。根拠の不十分な区間・sidewalk=no と矛盾する 6 辺・道路トンネル 20 辺を除く）、
主要道路網は Strict だけ（Proxy は作らない・歩道データを取得しない・実験 5 から徒歩を外す）、ルート B（東京湾岸の徒歩 ＋ 鉄道は選択の発展課題、駅の接続は直線 150 m の近似）。

既知の制約（承認の時点）：

- high・medium は幾何の採用の条件に対する分類で、実際の歩道の通行のしやすさ・安全を保証しない。近くの歩道の線・被覆率・両端の歩道の情報は、歩道の連続性・実際の接続を保証しない。仮想歩道辺は現地で確かめていない。
- 仮想歩道辺の両方向化：採用した 594 辺の元の道路と根拠の歩道の線には、歩行者の方向の制限（oneway:foot・foot:forward / backward）も foot:conditional もない（元データ全体の oneway:foot=yes の 56 本は階段・歩道で、東京湾岸の道路網に含まれない）。矛盾なし。
- 主要道路網にはトンネルの列がなく、元データも失われているので、Strict でもすべての道路の歩きやすさを確かめたわけではない。徒歩の到達は 12 組のうち 2 組（主要道路網の抽象化と、歩道・生活道路の欠落による制約）。
- 駅と道路の接続（直線 150 m 以内）は、運河・立体交差・駅の出入口・実際の歩行のアクセスを保証しない。学生用の Notebook には「直線距離 150 m 以内」「駅の出入口の位置は表していない」と書いてあるが、運河・立体交差は明記していない（配布物を変えないため、ここに記録する）。実際の災害時の鉄道の運行・移動時間を保証しない。
- 築地大橋を名前で特定しない、主要道路網の簡略化による内側 → 内側の車両の到達率 0.7、環八の流入の抑制を遅れで近似、境界を何度も通る場合の遅れの重複、N10 の非同梱、公園などを仮想的な避難先の候補として扱う。
- Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。旧公開コミット 7e2966d に完成コードが残っている（履歴は書き換えない）。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：49 ファイル、950,314 バイト、SHA-256 `7df22dc476ffac3af041a6acadaf25b3dc8cd41cf3f29735837029be48062136`。v1.0 の ZIP（SHA-256 `7f8b2d8f6caa6c977317aa05c919ec08d552ac84d783c790ed5557527aa26adb`）の記録は上のとおり保持。
