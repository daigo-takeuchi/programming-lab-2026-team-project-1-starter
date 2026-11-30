# D2 TASKS：課題の一覧・達成条件・成果物

進め方の中心は Notebook `D2_delivery_route_optimization_starter.ipynb` です。学生が実装する関数は、すべて Notebook の【学生実装課題】セルにあります。

## 1. 日程・提出・評価（教員が記入）

| 項目 | 内容 |
| --- | --- |
| 提出期限 | 【教員記入】 |
| 提出方法 | 【教員記入】 |
| 発表日・発表時間 | 【教員記入】 |
| 評価配点・評価基準 | 【教員記入】 |
| 生成 AI の利用ルール | 【教員記入】 |
| その他の教員指示 | 【教員記入】 |

## 2. 必須課題（10 関数）

| ID | 関数 | 内容 | Notebook | テスト |
| --- | --- | --- | --- | --- |
| D2-L1-1 | `euclidean_distance(a, b)` | 2 点の距離 | 第2章 | `test_distance` |
| D2-L1-2 | `build_cost_matrix(points, metric)` | ユークリッド・マンハッタンの距離行列 | 第2章 | `test_distance` |
| D2-L1-3 | `route_cost(route, cost, depot)` | 拠点 → 訪問順 → 拠点の総コスト（非対称・到達不能） | 第2章 | `test_distance` |
| D2-L1-4 | `nearest_neighbor(cost, depot, customers)` | 最近傍法（同点は番号の小さい方） | 第3章 | `test_tsp` |
| D2-L1-5 | `brute_force_tsp(cost, depot, max_customers)` | 全探索（N ≤ 8） | 第3章 | `test_tsp` |
| D2-L2-1 | `two_opt(route, cost, depot)` | 2-opt（ルート全体の再評価、非対称でも正しい） | 第4章 | `test_two_opt` |
| D2-L2-2 | `dijkstra(graph, source)` | 有向グラフの最短距離（到達不能は inf） | 第5章 | `test_shortest_path` |
| D2-L2-3 | `reconstruct_path(pred, source, target)` | 経路の復元（到達不能は None） | 第5章 | `test_shortest_path` |
| D2-L2-4 | `evaluate_schedule(route, travel, orders, depot, start_time)` | 到着・待ち・サービス・遅れ・終了の時刻 | 第6章 | `test_schedule` |
| D2-L2-5 | `split_by_capacity(route, demands, capacity)` | 容量で便に分ける（載らない注文は未割当） | 第6章 | `test_schedule` |

### 必須の実験

| 実験 | 内容 | データ | RQ |
| --- | --- | --- | --- |
| 実験 1（第7章） | 計算量と解の品質（全探索 N = 4〜8、最近傍法・2-opt N = 10〜200） | Synthetic | RQ1・RQ2 |
| 実験 2（第7章） | 配送地点の分布（一様・クラスター・中心への集中 × 拠点の位置 × 5 seed） | Synthetic | RQ2 |
| 実験 3a（第5章） | 直線距離とグラフ距離（通行止め・一方通行のある架空の街） | Synthetic | RQ3 |
| 実験 3b（第9章） | Tokyo Delivery Challenge（日本橋周辺の実道路、一方通行） | Hybrid（実道路 ＋ 架空の注文） | RQ3・RQ11 |
| 実験 4（第6章） | 配送の制約と評価関数（時間指定・サービス時間・容量） | Synthetic | RQ4 |
| 実験 5（第8章） | 実際の配送順とアルゴリズム（105 地点、非対称な移動時間） | Real-world（Amazon） | RQ8・RQ9 |

各実験の【考察課題】（必須）に答えます。**実データ（Real-world）・実道路 ＋ 架空の注文（Hybrid）・Synthetic を区別**して書きます。

## 3. 選択課題（発展ルート。少なくとも 1 つの応用研究または独自研究を行う）

| ルート | 関数 | Notebook | テスト |
| --- | --- | --- | --- |
| A Food & Dynamic | `insert_new_order`・`pickup_delivery_route` | 第10章 | `test_optional` |
| B Drone & Energy | `fit_energy_model`・`plan_drone_trips` | 第11章 | `test_optional` |
| C Robot & Fleet | `astar_path`・`assign_orders_to_vehicles` | 第11章 | `test_optional` |
| 共通 | `pareto_front` | 第12章 | `test_optional` |

選択課題のテストは、未実装ならスキップされます。ルートはそれぞれ独立しています。Restaurant Delivery Challenge（第11章）は必須の関数だけで実行できます。

## 4. チーム独自研究（必須）

Notebook 第12章の候補（A〜T）から選ぶか、チームで新しいテーマを提案します。**テーマ（応用領域）はチームで決めます。**
第12章の【記入欄】に、研究タイトル・社会課題・RQ・仮説・使用データ（種類と出典・利用条件）・ベースライン・提案手法・入力条件・評価指標・実験計画・結果・仮説との対応・限界・今後の改善・チーム内の担当を書きます。

- 必須の関数を完成させただけ、実データを入手しただけでは、独自研究にはなりません。
- 追加のデータを使う場合は、出典・利用条件・再配布の条件を確認して記録します。個人情報を含むデータは使いません。
- 仮説と違う結果になっても、適切に分析・考察できれば研究の成果として認められます。

## 5. 役割分担とチーム開発（例）

| 担当 | 内容 |
| --- | --- |
| A | 第2〜4章（距離・全探索・最近傍法・2-opt）と実験 1・2 |
| B | 第5・9章（最短経路・実道路）と実験 3a・3b |
| C | 第6・8章（時間指定・容量・Amazon）と実験 4・5 |
| D（4 人の場合） | 選択ルート（第10〜12章）と独自研究の実装 |

- **全員が何らかの実装・実験に参加します。** 各自が `git clone` し、`.venv` は各自で作る。
- **同じ Notebook を複数人で同時に編集しない**（Git で衝突しやすい）。最初は編集の担当と統合担当者を決める。独自研究の段階では、機能ごとに `.py` や別の Notebook に分けてよい。
- branch と Pull Request を使う。コミットする前に Notebook の実行結果を消す。

## 6. 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜4章（データ・距離・全探索・最近傍法・2-opt、必須 6 関数） | 5〜7 時間 |
| 第5〜9章（最短経路・時間指定・容量・実験 1〜5、必須 4 関数） | 5〜8 時間 |
| 第10〜13章（選択ルート・独自研究・まとめ） | チームの計画による |

## 7. 最終成果物

1. **Notebook**：必須 10 関数、実験 1〜5（3a・3b を含む）の結果と考察、選択したルート・独自研究、まとめ
2. **コード**：独自研究で追加・変更したコード（テストが成功すること）
3. **報告・発表**（形式は教員の指示に従う）：RQ への答え、データの種類の区別、限界、**データの出典・帰属表示**
4. **Git の記録**：branch・Pull Request・コミットの履歴

## 8. 提出前チェックリスト

- [ ] 必須の 10 関数を実装し、Notebook の最後の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 実験の条件（N・seed・分布・制約・時間の測り方）と結果を記録した。Real-world・Hybrid・Synthetic を区別した
- [ ] 独自研究とまとめを書いた。データの出典・ライセンスの帰属表示を書いた
- [ ] 全員が実装・実験に参加したことを、役割分担と Git の履歴で説明できる
- [ ] Notebook の実行結果を消してからコミットした。個人情報・大きなデータをコミットしていない
