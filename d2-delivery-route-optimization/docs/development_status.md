# D2 開発状況（2026-12-01）

## 状態

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/d2-integrated-starter`（2026-12-01 に PR を作成して main にマージする） |
| 版 | **v1.0（2026-12-01 教員承認）** |
| 正式タイトル | D2：配送ルートの最適化（変更なし。副題「宅配・フードデリバリー・ドローン・自律配送ロボットの最適化アルゴリズム」は教材の中だけ） |
| 配布 ZIP | `dist/d2-delivery-route-optimization-starter.zip`（Git 管理外）。値は下の登録候補 |
| チームへの導入 | T010（PR のマージ・正式登録の後に導入。記録は team_project の starter_installations.json）。T010 の独自研究の応用領域は未選択のまま |
| starter_packages.json | PR のマージ後に登録する（正本は team_project の starter_packages.json。登録時に approved を true、merge_commit・pull_request を実際の値にする） |

## 教員の承認事項（2026-12-01）

- 教材の構成・必須課題（10 関数）・選択課題（7 関数）・Research Questions・データセット・独自研究の構成を承認。
- 難易度：概念 ★★★☆☆・実装 ★★★☆☆・総合負荷 ★★★☆☆（親 README ※11）。
- 正式タイトル「D2：配送ルートの最適化」を維持（チーム管理情報・T010 の README のトピック名は変えない。教材の中の副題はそのまま）。
- Amazon の実配送データ：CC BY-NC 4.0 の条件を満たす前提で、教育・研究の演習での利用を承認（教員の承認は第三者のライセンス条件に優先しない）。
- OpenStreetMap を加工した日本橋の道路ネットワーク：ODbL の条件に従って公開・配布することを承認。
- 旧公開コミット 7e2966d の旧 D2 の完成コード：既知の制約として受け入れる（履歴は書き換えない）。
- 国内データの追加の取得（xROAD・交通量 API・PLATEAU など、登録・契約が必要なもの）：今回は行わない。
- T010 の応用領域：未選択のまま（必須課題の後、教員との相談で決める。必須の実験の Tokyo Delivery Challenge とは別）。
- 承認対象の ZIP：34 ファイル、258,328 バイト（展開後 752,388 バイト）、SHA-256 `dfd2f60e11f3421ef05c0a93a528cfdce2b327d50ad2eda3e550a14b5d1bc481`。

## 最終監査（2026-12-01）

- 2-opt：候補のルート全体を再評価するので、非対称なコストで正しい（対称用の 4 辺の差分式は使わない。例：Tiny の asymmetric で全体の再評価 21、4 辺の差分式 26）。対称・非対称の乱数 200 例・Amazon 3 ルート・日本橋で、入力を変えない・順列・拠点を含まない・悪化しない・route_cost と一致・局所最適を確認。
- Dijkstra 法：日本橋の辺の重み（長さ・時間）はすべて正。経路の復元は有向の辺だけを通り、長さは最短距離と一致（150 経路）。
- 時間指定・容量・集荷配達・全探索の上限（8）・Amazon の比較（同じ移動時間の行列）を確認。
- ドローン：30 便の水平距離は 464〜483 m（変動係数 1%）。距離に比例する部分と離着陸などの固定の部分は**識別できない**（Notebook・model_assumptions に明記）。推定できるのは同じ経路での積載の効果、仮定は距離への比例。
- ライセンス：Amazon（CC BY-NC 4.0、copyright の表示・ライセンスと出典へのリンク・変更点の明示）、OSM（ODbL、帰属表示・加工したデータベースを ODbL で提供）、CMU（CC BY 4.0）。配布物の `data/licenses/`・`data/dataset_sources.md` と一致。配布は無償で、金銭の対価と結びつかない授業での利用のため、CC BY-NC 4.0 の NonCommercial の定義（commercial advantage or monetary compensation を主な目的としない）に沿うと判断した。学生が商用のサービスに発展させる場合は別に確認が必要（README・licenses に明記）。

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

1. 難易度は 2026-12-01 に教員が承認（親 README の ※11）。
2. 改訂前の公開コミット 7e2966d に旧 D2 の完成コード（最近傍法・全探索・ランダム探索）がある（履歴は書き換えていない）。
3. Amazon のデータは CC BY-NC 4.0（非営利）。授業での利用は非営利だが、学生が商用のサービスに発展させる場合は別に確認が必要（README・licenses に明記）。
4. 加工した OSM のデータ（nihonbashi_*）は ODbL で公開する（教材の公開リポジトリと配布 ZIP の中で、帰属表示とライセンスを明記済み）。
5. 日本国内の実配送の記録・実測の交通データは未取得（`japan_dataset_audit.md`）。xROAD・交通量 API を使う場合は、教員が規約を確認して登録する必要がある。
6. Windows ネイティブでの Notebook の実行、Python 3.13・3.14、学生による試行は未確認。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：34 ファイル、261,715 バイト、SHA-256 `f3ca11c03a3066048dcc562eb9c0b79fc726871909cb8f2a657918b2c0d15cee`。v1.0 の ZIP（SHA-256 `dfd2f60e11f3421ef05c0a93a528cfdce2b327d50ad2eda3e550a14b5d1bc481`）の記録は上のとおり保持。
