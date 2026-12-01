# D3 開発状況（2026-12-01、徒歩のネットワークの追加改訂（案 E）の後）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/d3-integrated-starter`（ローカルのみ。push・PR・マージはしていない） |
| 版 | **v1.0 の正式承認候補（教員の承認待ち）**。正式に承認・配布していないので、版は 1.0 のまま |
| 承認候補の ZIP | **新しい候補** SHA-256 `7f8b2d8f6caa6c977317aa05c919ec08d552ac84d783c790ed5557527aa26adb`（49 ファイル・946,955 バイト）。**旧候補** `a1de7041…6194603`（47 ファイル・914,706 バイト）は承認されていない（`~/Programming_Lab_2026/teacher_audit/d3/revE_start_2026-12-01/old_candidate_a1de7041.zip` に保存） |
| 正式タイトル | D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索（変更なし） |
| チームへの導入 | T011 NaV には**導入していない**（一時フォルダの模擬リポジトリでだけ確認。管理スクリプトは変更していない） |
| starter_packages.json・teams.json・starter_installations.json | 変更していない |

## 経緯

1. 2026-12-01 に学生の希望で改訂（Bellman–Ford 法の追加・A* の必須化・東京湾岸詳細道路ネットワーク）。旧候補 `a1de7041…` を作った。
2. 正式承認の指示（難易度 概念 ★4・実装 ★3・総合 ★4 などの教員判断）を受け、承認の前の監査で、徒歩のグラフが foot=no の車道（東京湾岸 676 辺・主要道路 1,299 辺）と歩行者の通行禁止の道路トンネル（20 辺）を歩けるものとして扱っていることが分かり、承認の作業を止めた。
3. 教員の判断（案 E ＋ 主要道路は「Strict ＋ 徒歩の比較を外す」）で、徒歩のネットワークだけを追加改訂した（このページ）。

## 維持する教員の判断（正式承認の指示から）

難易度（概念 ★★★★☆・実装 ★★★☆☆・総合負荷 ★★★★☆。親 README の表と ※12 は正式承認のときに更新する。今回は暫定の値と提案の注記のまま）、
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

## 登録候補（starter_packages.json に追加する場合の案。今回は追加していない）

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

ZIP：49 ファイル、946,955 バイト（展開後 3,875,666 バイト）。旧候補からの変更：追加 2（`data/real/tokyo_waterfront_proxy_sidewalks.csv`・`tests/test_walk_network.py`）、
変更 9（Notebook・README・TASKS・data の README・データ辞書・マニフェスト・出典・disasterdata.py・tests/test_data.py）、削除 0。

## 未解決・教員の判断が必要なこと

1. 新しい候補 `7f8b2d8f…` の正式承認（旧候補 `a1de7041…` は使わない）。
2. 仮想歩道辺の採用の条件（10 m ごとの 9 割以上・25 m・30 度・両端 30 m）でよいか。sidewalk=no のタグと形状の根拠が矛盾する 6 辺は採用していない。
3. 主要道路の徒歩（Strict）は、徒歩の到達が 12 組のうち 2 組と大きく下がる（実験 5 から外し、制約として記録）。ルート B の「徒歩だけ」も同じ制約。
4. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。
