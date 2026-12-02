# TASKS：E1 Starter の進め方

各段階の「到達基準」を満たしてから次へ進みます。Notebook の動作確認（[OK]）と unittest（`python -m unittest discover -s tests`）の
両方で確かめてください。**全員が段階 0〜3、選んだルートの段階 4〜5、全員が段階 7** に取り組みます。

## 段階 0：準備（Stage 0）

- [ ] 研究ルート（A・B・C）をチームで選び、設定のセルの `SELECTED_ROUTES` を書きかえる（教員に報告する）
- [ ] 役割分担（担当する関数・章）と、Notebook の編集の順番・Git の運用を決める（README の「チームでの共同作業」）
- **到達基準**：セル (r, c) とワールド座標 (x, y) の変換を、地図の例で説明できる（r が増えると y が減る理由を含む）

## 段階 1：地図・C 空間・衝突判定（第1.1〜1.3章、全員）

- [ ] get_valid_neighbors（角のすり抜けの禁止）・inflate_obstacles（地図の辺も障害物）・is_collision_free（線分全体の判定）
- **到達基準**：第1.1〜1.3章の動作確認がすべて [OK]、`tests/test_core.py` の TestNeighbors・TestInflate・TestCollision が成功。
  「間隔をあけて調べる検証」が細い障害物を見逃す理由を説明できる

## 段階 2：格子の探索（第1.4〜1.6章、全員）

- [ ] reconstruct_path・bfs_path・dijkstra_path・astar_path（展開の数・待ち行列の最大も数える）
- **到達基準**：BFS（手数の最小）と Dijkstra 法（コストの最小）の違い、A* のヒューリスティックの許容性を説明できる。`tests/test_core.py` が成功

## 段階 3：経路の評価と共通の実験（第1.7章・第3.0〜3.6章、全員）

- [ ] calculate_path_metrics と第1.7章の統合（C 空間で計画 → 評価 → 2 つの衝突判定）
- [ ] 実験 C1〜C5 を実行し、表を記録する（`results/` の CSV）。第3.6章の計算量の表を埋める
- **到達基準**：実験 C1〜C5 の考察課題に、表の数値を引用して答えている

## 段階 4：選んだルートの実装（Stage 2）

| ルート | 実装 | テスト |
| --- | --- | --- |
| A | nearest_node・steer・rrt_plan・choose_parent・rewire・rrt_star_plan | test_route_a |
| B | update_observed_map・should_replan・replan_route・evaluate_dynamic_planner | test_route_b |
| C | unicycle_step・select_lookahead_point・heading_controller・pure_pursuit・evaluate_path_tracking | test_route_c |

- **到達基準**：選んだルートの章の動作確認がすべて [OK]、対応するテストが成功。
  （A）乱数の呼び出しの順序を守り、同じ seed で同じ結果になる。（B）真の環境・観測した地図・未来の情報を区別している。（C）速度・角速度の制限をかけている

## 段階 5：選んだルートの比較実験（Stage 3）

- [ ] 選んだルートの実験（3A・3B・3C）を実行し、表を記録する
- [ ] 計測の条件（地図・半径・seed・くり返し・QUICK）をそろえ、記録する。失敗・到達不能も結果として数える
- **到達基準**：性能（成功率・長さ・時間・安全）と計算資源（時間・衝突判定の回数・木の大きさ・再計画の回数）のトレードオフを、条件の違いとともに説明できる

## 段階 6：発展（選択）

- [ ] Route D（forward_kinematics・arm_configuration_free・joint_space_plan）と実験 D
- [ ] shortcut_path・pareto_front と Pareto 分析（第3.9章）
- [ ] 独自の手法（例：Jump Point Search・RRT-Connect・D* Lite・コストに余裕を加えた A*）

## 段階 7：独自研究とまとめ（Stage 5、全員）

- [ ] 独自の Research Question と仮説を、**実験の前に**書く（第5.2章）
- [ ] 限界（人工の地図・シミュレーションと実機の違い・計測の誤差）を書く
- [ ] 生成 AI の利用の記録（AI_LEARNING_GUIDE.md）と、自分で実装した部分の区別を書く
- **到達基準**：他のチームが再現できる手順（地図・seed・環境・計測の方法）が書かれている
