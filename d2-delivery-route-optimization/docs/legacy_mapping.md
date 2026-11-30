# 旧 D2 と新 D2 の対応（継承・拡張・再構成・選択への移動・廃止）

旧 D2（公開コミット 7e2966d の `starter.py` 版）の内容を調べ、新しい統合 Starter に次のように対応させた。

| 旧 D2 | 新 D2 | 区分 |
| --- | --- | --- |
| RQ1 配送ルートの最適化（拠点から出て全配送先を 1 回ずつ訪問して戻る） | 第2〜4章、RQ1〜RQ2 | そのまま継承 |
| RQ2 解の品質（総距離・実行時間・評価数・最適解との差） | 実験 1・2（最適解との差・改善率・評価回数・時間の中央値） | 拡張して継承 |
| RQ3 配送先数 N と計算量 | 実験 1（全探索 N = 4〜8、最近傍法・2-opt N = 10〜200） | 拡張して継承 |
| データ：`data/sample_deliveries.json`（Town 1・Town 2） | `data/tiny/tiny_instances.json` の town1・town2（座標は同じ） | そのまま継承（ファイルは移動） |
| ルートの表し方（拠点を含めない訪問順のリスト） | 同じ（地点 ID の文字列から番号に変更） | 継承（形を変更） |
| `distance.py`（距離・総距離・ルートの検証） | 学生実装 `euclidean_distance`・`route_cost`、検証は教員提供 `routebench.route_problems` | 再構成（完成コードは公開ツリーから削除） |
| `locations.py`（JSON の読み込み・重複キーの検出） | `routedata.load_tiny` ほか | 再構成 |
| `solvers.py`：ランダム探索 | 廃止（ベースラインは「地点 ID の順」・「期限の順」・実際の配送順に置き換えた。ランダムな初期解は多目的の選択実験で使う） | 廃止 |
| `solvers.py`：最近傍法・全探索（**完成コード**） | 学生実装 `nearest_neighbor`・`brute_force_tsp` | 再構成（学生実装へ） |
| `two_opt.py`（2-opt は学生課題、`reverse_segment` は提供） | 学生実装 `two_opt`（候補の作り方もヒントで示す） | 継承 |
| `solvers.optimality_gap` | `routebench.gap_percent`（最適値 0 のとき None） | 継承 |
| `benchmark.py`（地点の生成・1 回の測定の例、TODO 1〜11） | `routedata.make_points`（分布 3 種）・`routebench.timed`（中央値）・実験 1・2 | 拡張して継承 |
| Core Research 1〜12 | 必須 10 関数 ＋ 実験 1〜5 | 再構成 |
| Advanced A：2-opt の改善効果 | 必須（第4章・実験 1・2）。差分の計算は発展の注記 | 必須へ移動 |
| Advanced B：探索空間の増大 | 必須（実験 1） | 必須へ移動 |
| Advanced C：道路ネットワーク・Dijkstra・非対称 | 必須（第5章、実験 3a・3b、日本橋の実道路） | 必須へ移動・拡張 |
| Advanced D：ドローンとエネルギー | 選択ルート B（実測データ） | 選択として継承・拡張 |
| Advanced E：複数車両・容量・時間制約 | 容量・時間は必須（第6章・実験 4）、複数車両は選択ルート C | 一部を必須へ移動 |
| 教科書との関連（直接の import なし、`textbook/__init__.py` だけ） | 教科書依存なし（`docs/textbook_dependency_audit.md`） | 廃止 |
| README 18 章の参考文献（Dijkstra・Dantzig & Ramser） | README 15 章 | 継承 |
| （なし） | 時間指定・サービス時間・容量の必須化、Amazon の実配送、日本橋の実道路、フードデリバリー・動的配送、配膳ロボット、A*、複数車両、多目的、独自研究の必須化 | 新規 |

## 公開済みの履歴について

旧 D2 の公開コミット 7e2966d には、最近傍法・全探索・ランダム探索・距離・ルートの検証の**完成コード**（`solvers.py`・`distance.py`）が含まれる。履歴は書き換えない方針。チーム専用リポジトリには配布 ZIP を展開して導入するので、Starter リポジトリの履歴は引き継がれない。
