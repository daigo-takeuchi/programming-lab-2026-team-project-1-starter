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
| 1 | 第0〜1章 | なし（安全上の注意・3 つの段階・データの区分・グラフの表し方を読む） | — | 「実在のデータ」「公式の規制」「Synthetic」の違い、最小ホップと最小コストの違いを説明できる |
| 2 | 第2章 | `bfs` | `test_search` | FIFO のキューで最小ホップ数が分かる。有向グラフで到達できるノードが分かる |
| 3 | 第3章 | `dijkstra`・`reconstruct_path`・`calculate_path_cost` | `test_search` | 並列辺のうち速い方を使う。到達できなければ None。負の重みは ValueError |
| 4 | 第4章 | `a_star` | `test_astar_bellman_ford` | h = 0 なら Dijkstra と同じ。整合的でない h でも取り出し直して最適 |
| 5 | 第5章 | `bellman_ford` | `test_astar_bellman_ford` | 漸化式・表を手で書ける。早期終了・負閉路の検出。**負の重みは人工の例だけ** |
| 6 | 第6章 | なし（4 手法の比較） | `test_cross` | **実験 1・2**：4 手法の結果・計算量の違いを説明できる |
| 7 | 第7章 | なし（実道路） | — | **実験 3**：Bellman–Ford 法を使わない理由を説明できる |
| 8 | 第8章 | `apply_road_closures` | `test_closures_rules` | 元のグラフを変えない。**実験 4** |
| 9 | 第9〜10章 | `apply_traffic_restrictions` | `test_closures_rules` | 環状線に沿っては移動でき、内側へは流入できない。流入抑制は遅れ。重なった規制。**実験 5** |
| 10 | 第11章 | `calculate_risk_adjusted_cost`・`find_best_destination` | `test_risk_destination` | 重みの単位を説明できる。**実験 6** |
| 11 | 第12〜13章 | `replan_route`・`evaluate_routing_strategy` | `test_replan` | 未来の情報を使わない。到達できなかった試行を除かない。planner で手法を選ぶ。**実験 7・8** |
| 12 | 第14〜17章 | 選択ルート（A〜E・共通）から選ぶ | `test_optional` | 独自研究の計画を立てる |
| 13 | 第18章 | 独自研究 | — | 仮説・比較・反復・図・考察・限界 |

## 3. 必須課題（12 関数）

| ID | 関数 | 内容 |
| --- | --- | --- |
| D3-L1-1 | `bfs(graph, source)` | 最小ホップ数と、各ノードを最初に見つけた辺ID |
| D3-L1-2 | `dijkstra(graph, source, weight)` | 最小コストと、各ノードに入る辺ID（並列辺を区別。負の重みは ValueError） |
| D3-L1-3 | `reconstruct_path(graph, pred, source, target)` | 辺ID のリスト（到達できなければ None） |
| D3-L1-4 | `calculate_path_cost(graph, path, weight)` | 経路の重みの合計（つながっていなければ ValueError） |
| D3-L1-5 | `a_star(graph, source, target, weight, heuristic)` | f = g + h。経路・コスト・取り出したノードの数 |
| D3-L1-6 | `bellman_ford(graph, source, weight, early_stop=True, trace=None)` | 動的計画法の反復緩和。早期終了・負閉路の検出・走査の回数 |
| D3-L2-1 | `apply_road_closures(graph, closed_edge_ids)` | 閉塞した辺を除いた新しいグラフ |
| D3-L2-2 | `apply_traffic_restrictions(graph, rules, mode)` | 移動手段ごとの禁止・遅れ |
| D3-L2-3 | `calculate_risk_adjusted_cost(edge, risk_weight)` | time_s + risk_weight × risk |
| D3-L2-4 | `find_best_destination(graph, source, candidates, weight)` | 到達できて最もコストの小さい目的地 |
| D3-L2-5 | `replan_route(graph, state, destination, events, weight, planner=None)` | 届いた情報だけで、今いる場所から再計画（探索の手法を選べる） |
| D3-L2-6 | `evaluate_routing_strategy(trips)` | 到達率・時間・距離・待ち・再計画・違反の集計 |

### 必須の実験

| 実験 | 内容 | 手法 | データの区分 | RQ |
| --- | --- | --- | --- | --- |
| 実験 1 | 4 手法の基本比較（Tiny：重み・ホップ・負の重み・負閉路） | 4 手法 | Synthetic | RQ9 |
| 実験 2 | ネットワークの規模と計算性能（25〜1,000 ノード。Bellman–Ford は 50 ノードまで） | 4 手法 | Synthetic | RQ9 |
| 実験 3 | 実道路の平常時（主要道路・東京湾岸の地域の間の移動） | BFS・Dijkstra・A* | Real network | RQ1・RQ9 |
| 実験 4 | 道路閉塞（ランダム・地域に集中・主要道路・橋） | Dijkstra・A* | Hybrid（閉塞は Synthetic） | RQ1・RQ10 |
| 実験 5 | Tokyo Earthquake Challenge（平常時・閉塞・第一次・第二次・復旧 × 車両の区分、出発地・目的地の位置。徒歩は比べない：主要道路網の徒歩は Strict だけのため） | BFS・Dijkstra・A* | Hybrid（規制は Official の構造化） | RQ1・RQ2・RQ10 |
| 実験 6 | リスクと時間のトレードオフ（東京湾岸・徒歩） | Dijkstra・A* | Hybrid（リスクは Synthetic） | RQ3 |
| 実験 7 | 動的な再計画（固定・再計画・oracle × 探索の手法） | BFS・Dijkstra・A* | Synthetic | RQ4・RQ10 |
| 実験 8 | Tokyo Waterfront Earthquake Challenge（S0〜S7：閉塞・橋・コスト・仮想の規制・情報の遅れ・復旧） | BFS・Dijkstra・A* | Hybrid（災害は Synthetic） | RQ1・RQ4・RQ10 |

## 4. 選択課題

| ルート | 関数 | 章 | RQ |
| --- | --- | --- | --- |
| A 探索の発展と情報 | `find_alternative_routes`・`simulate_partial_observation`（Bellman–Ford 法の収束・A* のヒューリスティックの実験は必須の関数で実行） | 第17章 | RQ8 |
| B 鉄道 | `multimodal_shortest_path`（東京湾岸の徒歩 ＋ 鉄道の比較も） | 第14章 | RQ5・RQ11 |
| 徒歩のネットワークの比較 | 新しい関数は不要（Strict と Proxy を必須の関数で比べる） | 第13章 | RQ11（選択） |
| C 避難 | `assign_evacuation_destinations` | 第15章 | RQ7 |
| D 復旧・E 緊急物資 | `evaluate_restoration_priority`（物資の輸送は必須の関数で実行） | 第16章 | RQ6 |
| 共通 | `pareto_front` | 第17章 | RQ3 |

## 5. 独自研究（必須）

第18章の候補（A〜M）から選ぶか、チームで新しいテーマを提案します（**応用領域はチームと教員の相談で決めます**）。
4 手法の比較を希望するチームは、候補 A（探索の効率）・B（A* のヒューリスティック）・C（Bellman–Ford 法の収束。50 ノード以下）が出発点になります。
RQ・仮説・比較する戦略・データとシナリオ（区分）・独立変数と従属変数・統制した条件・反復・結果の図・考察・モデルの限界・役割と実装の履歴を、第18章の【記入欄】に書きます。
提供された実験のパラメータを変えるだけでも、明確な仮説と妥当な比較があれば初級の独自研究として認められます。
第18章の「考察の問い」（10 問）は、研究の目的に合わせて選んで考えます（すべてを独立したレポート課題にする必要はありません）。

## 6. 役割分担の例

| 担当 | 内容 |
| --- | --- |
| A | 第2〜4章（BFS・Dijkstra 法・経路・A*）と実験 1・3 |
| B | 第5・6章（Bellman–Ford 法・4 手法の比較）と実験 2 |
| C | 第8〜10章（閉塞・規制）と実験 4・5 |
| D（4 人の場合） | 第11〜13章（リスク・目的地・再計画・集計）と実験 6〜8、選択ルート・独自研究の実装 |

- **全員が何らかの形で実装・実験に関わるようにしましょう。** 同じ Notebook を同時に編集しない（Git で衝突しやすい）。main への直接 push でも、branch と Pull Request を使う方法でもかまいません。

## 7. 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜6章（必須 6 関数・実験 1・2） | 6〜9 時間 |
| 第7〜13章（必須 6 関数・実験 3〜8） | 7〜10 時間 |
| 第14〜18章（選択・独自研究） | チームの計画による |

## 8. 最終成果物

1. **Notebook**：必須 12 関数、実験 1〜8 の結果と考察、選択したルート・独自研究、まとめ
2. **コード**：独自研究で追加・変更したコード（テストが成功すること）
3. **報告・発表**（形式は教員の指示に従う）：RQ への答え、4 手法の選び方、データの区分、モデルの限界、**安全上の注意**、データの出典・帰属表示
4. **Git の記録**：branch・Pull Request・コミットの履歴
5. 生成 AI を使った場合は、[AI_LEARNING_GUIDE.md](AI_LEARNING_GUIDE.md) の方針に従ったこと（使い方の記録は教員の指示に従う）

## 9. 提出前チェックリスト

- [ ] 必須の 12 関数を実装し、Notebook の最後の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] Bellman–Ford 法を 50 ノード以下の人工のグラフだけに使った（実道路に使わない理由を説明できる）
- [ ] `python -m unittest discover -s tests -v` が成功する
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 閉塞・規制した辺を使った経路が 0 であることを確かめた。到達できなかった試行を除いていない
- [ ] 実験の条件（OD の組・seed・閉塞の数・シナリオ・重み）と結果を記録した。Real・Official・Hybrid・Synthetic を区別した
- [ ] 実際の災害時の行動を勧める結論、実在の地域の危険性を断定する結論を書いていない
- [ ] データの出典・ライセンスの帰属表示を書いた。個人情報・大きなデータをコミットしていない

## 発表について

発表時点で達成したところまでの成果をまとめて発表してください。すべての課題が完成している必要はありません。
実装できた部分、得られた実験結果、試行錯誤した点、今後の課題などを整理して伝えましょう。

構成の例（すべての項目に完成した成果がそろっている必要はありません）：

1. 研究・開発テーマの背景と目的
2. チームが取り組んだ課題
3. 使用したアルゴリズム・データ構造・技術
4. 実装できた機能
5. 実験結果・動作確認・テスト結果
6. 試行錯誤した点と学んだこと
7. 現在の到達点と未完成の部分
8. 今後の改善・発展の方向性

- 実験まで到達していない場合は、実装の状況、実験の計画、技術的な課題を説明しましょう。
- 実験の結果が期待と違った場合も、その理由を考察してみましょう。
- 未完成の部分は、完成したように見せず、現在の到達点・残っている問題・今後の方針として説明してください。
- 実施していない実験を実施したものとして扱ったり、存在しない結果を作ったりしないでください。
- 発表の形式・時間・提出の方法は、教員の指示に従ってください。
