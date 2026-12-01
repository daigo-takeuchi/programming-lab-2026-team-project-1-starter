# D3 TASKS：学習の順番・実装の順番・チェックポイント

進め方の中心は Notebook `D3_earthquake_route_planning_starter.ipynb` です。学生が実装する関数は、すべて Notebook の【学生実装課題】セルにあります。

## 1. 日程・提出・評価（教員が記入）

| 項目 | 内容 |
| --- | --- |
| 提出期限 | 【教員記入】 |
| 提出方法 | 【教員記入】 |
| 発表日・発表時間 | 【教員記入】 |
| 評価配点・評価基準 | 【教員記入】 |
| 生成 AI の利用ルール | 【教員記入】 |
| その他の教員指示 | 【教員記入】 |

## 2. 学習と実装の順番

| 段階 | 章 | 実装する関数 | テスト | チェックポイント |
| --- | --- | --- | --- | --- |
| 1 | 第0〜2章 | なし（安全上の注意・データの区分・グラフの表し方を読む） | — | 「実在のデータ」「公式の規制」「Synthetic」の違いを説明できる |
| 2 | 第3章 | `bfs_reachable` | `test_search` | 有向グラフで到達できるノードが分かる |
| 3 | 第4章 | `dijkstra`・`reconstruct_path`・`calculate_path_cost` | `test_search` | 並列辺のうち速い方を使う。到達できなければ None。**実験 2** |
| 4 | 第5章 | `apply_road_closures` | `test_closures_rules` | 元のグラフを変えない。**実験 3** |
| 5 | 第6章 | `apply_traffic_restrictions` | `test_closures_rules` | 環状線に沿っては移動でき、内側へは流入できない。流入抑制は遅れ |
| 6 | 第7章 | `calculate_risk_adjusted_cost`・`find_best_destination` | `test_risk_destination` | 重みの単位を説明できる。**実験 5** |
| 7 | 第8章 | `replan_route`・`evaluate_routing_strategy` | `test_replan` | 未来の情報を使わない。到達できなかった試行を除かない。**実験 1・6** |
| 8 | 第9章 | なし（Tokyo Earthquake Challenge） | — | **実験 4**：移動手段ごとの到達率を、閉塞と規制に分けて説明できる |
| 9 | 第10〜14章 | 選択ルート（A〜D・共通）から選ぶ | `test_optional` | 独自研究の計画を立てる |
| 10 | 第14章 | 独自研究 | — | 仮説・比較・反復・図・考察・限界 |

## 3. 必須課題（10 関数）

| ID | 関数 | 内容 |
| --- | --- | --- |
| D3-L1-1 | `bfs_reachable(graph, source)` | 有向の辺をたどって到達できるノードの集合 |
| D3-L1-2 | `dijkstra(graph, source, weight)` | 最小コストと、各ノードに入る辺ID（並列辺を区別） |
| D3-L1-3 | `reconstruct_path(graph, pred, source, target)` | 辺ID のリスト（到達できなければ None） |
| D3-L1-4 | `calculate_path_cost(graph, path, weight)` | 経路の重みの合計（つながっていなければ ValueError） |
| D3-L2-1 | `apply_road_closures(graph, closed_edge_ids)` | 閉塞した辺を除いた新しいグラフ |
| D3-L2-2 | `apply_traffic_restrictions(graph, rules, mode)` | 移動手段ごとの禁止・遅れ |
| D3-L2-3 | `calculate_risk_adjusted_cost(edge, risk_weight)` | time_s + risk_weight × risk |
| D3-L2-4 | `find_best_destination(graph, source, candidates, weight)` | 到達できて最もコストの小さい目的地 |
| D3-L2-5 | `replan_route(graph, state, destination, events, weight)` | 届いた情報だけで、今いる場所から再計画 |
| D3-L2-6 | `evaluate_routing_strategy(trips)` | 到達率・時間・距離・待ち・再計画・違反の集計 |

### 必須の実験

| 実験 | 内容 | データの区分 | RQ |
| --- | --- | --- | --- |
| 実験 1 | Tiny による総合検証 | Synthetic | — |
| 実験 2 | 実道路の平常時（距離の最短と時間の最短） | Real network | RQ1 |
| 実験 3 | 道路閉塞（ランダム・地域に集中・主要道路・橋） | Hybrid（閉塞は Synthetic） | RQ1 |
| 実験 4 | Tokyo Earthquake Challenge（平常時・閉塞・第一次・第二次・復旧 × 移動手段） | Hybrid（規制は Official の構造化） | RQ1・RQ2 |
| 実験 5 | リスクと時間のトレードオフ（両国周辺・徒歩） | Hybrid（リスクは Synthetic） | RQ3 |
| 実験 6 | 動的な再計画（固定・再計画・oracle） | Synthetic | RQ4 |

## 4. 選択課題

| ルート | 関数 | 章 | RQ |
| --- | --- | --- | --- |
| A 探索と情報 | `a_star`・`find_alternative_routes`・`simulate_partial_observation` | 第14章 | RQ8 |
| B 鉄道 | `multimodal_shortest_path` | 第10章 | RQ5 |
| C 避難 | `assign_evacuation_destinations` | 第11章 | RQ7 |
| D 復旧 | `evaluate_restoration_priority`（第13章の物資輸送は必須の関数で実行） | 第12・13章 | RQ6 |
| 共通 | `pareto_front` | 第14章 | RQ3 |

## 5. 独自研究（必須）

第14章の候補（A〜K）から選ぶか、チームで新しいテーマを提案します（**応用領域はチームと教員の相談で決めます**）。
RQ・仮説・比較する戦略・データとシナリオ（区分）・独立変数と従属変数・統制した条件・反復・結果の図・考察・モデルの限界・役割と実装の履歴を、第14章の【記入欄】に書きます。
提供された実験のパラメータを変えるだけでも、明確な仮説と妥当な比較があれば初級の独自研究として認められます。

## 6. 役割分担の例

| 担当 | 内容 |
| --- | --- |
| A | 第3・4章（BFS・Dijkstra 法・経路）と実験 2 |
| B | 第5・6章（閉塞・規制）と実験 3・4 |
| C | 第7・8章（リスク・目的地・再計画・集計）と実験 1・5・6 |
| D（4 人の場合） | 選択ルートと独自研究の実装 |

- **全員が何らかの実装・実験に参加します。** 同じ Notebook を同時に編集しない（Git で衝突しやすい）。branch と Pull Request を使う。

## 7. 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜4章（必須 4 関数・実験 2） | 4〜6 時間 |
| 第5〜9章（必須 6 関数・実験 1・3〜6） | 6〜9 時間 |
| 第10〜14章（選択・独自研究） | チームの計画による |

## 8. 最終成果物

1. **Notebook**：必須 10 関数、実験 1〜6 の結果と考察、選択したルート・独自研究、まとめ
2. **コード**：独自研究で追加・変更したコード（テストが成功すること）
3. **報告・発表**（形式は教員の指示に従う）：RQ への答え、データの区分、モデルの限界、**安全上の注意**、データの出典・帰属表示
4. **Git の記録**：branch・Pull Request・コミットの履歴

## 9. 提出前チェックリスト

- [ ] 必須の 10 関数を実装し、Notebook の最後の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 閉塞・規制した辺を使った経路が 0 であることを確かめた。到達できなかった試行を除いていない
- [ ] 実験の条件（OD の組・seed・閉塞の数・シナリオ・重み）と結果を記録した。Real・Official・Hybrid・Synthetic を区別した
- [ ] 実際の災害時の行動を勧める結論、実在の地域の危険性を断定する結論を書いていない
- [ ] データの出典・ライセンスの帰属表示を書いた。個人情報・大きなデータをコミットしていない
