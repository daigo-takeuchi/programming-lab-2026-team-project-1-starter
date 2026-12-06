**(1) 辺（`data/real/*_edges.csv`）の列と、`graph` の辞書のキー**

| CSV の列 | `graph` の辞書のキー | 単位・内容（由来） |
| --- | --- | --- |
| `edge_id` | `graph["edges"]` のキー、`"edge_id"` | 辺の ID（教材で付けた番号）（加工） |
| `from`・`to` | `"from"`・`"to"`、`graph["out"][ノードID]` | 辺の始点・終点のノード ID、有向（実データ） |
| `length_m` | `"length_m"` | 道路の形に沿った長さ [m]（加工） |
| （読み込み時に計算） | `"time_s"` | 推定の所要時間 [s]＝長さ ÷ 道路種別の速度の**仮定**（仮定） |
| `road_type` | `"road_type"` | OSM の道路種別（trunk・primary など）（実データ） |
| `name`・`ref` | `"name"`・`"ref"` | 道路名・路線番号、空欄あり（実データ） |
| `oneway`・`bridge` | `"oneway"`・`"bridge"` | 一方通行・橋（True / False）（実データ） |
| `foot`・`motor` | `"modes"` | 通れる移動手段（walk・car・emergency など）（加工） |
| （読み込み時に計算） | `"risk"` | リスクスコア。**Synthetic なハザード**から計算、確率ではない（Synthetic） |
| nodes.csv の `lat`・`lon`・`x_m`・`y_m` | `graph["nodes"][ID]` | 緯度経度、東京駅付近を原点とする平面座標 [m]（実データ・加工） |
| nodes.csv の `zone` | `graph["nodes"][ID]["zone"]` | 環七・環八に対する位置、教材の近似（加工・仮定） |

**(2) 主に使う場面**

| `graph` の辞書のキー | 主に使う場面 |
| --- | --- |
| `"edge_id"` | 経路（辺 ID のリスト）・閉塞の指定 |
| `"from"`・`"to"`、`graph["out"]` | すべての探索（隣のノードをたどる） |
| `"length_m"` | Dijkstra・A*・Bellman–Ford の重み（距離） |
| `"time_s"` | 重み（時間）、到達時間の比較 |
| `"road_type"` | 速度の仮定、規制の対応づけ |
| `"name"`・`"ref"` | 交通規制の対応づけ（第9章） |
| `"oneway"`・`"bridge"` | 有向の辺の作り方、橋の閉塞 |
| `"modes"` | 移動手段ごとのグラフ、交通規制 |
| `"risk"` | リスク調整つき経路探索（第11章） |
| `graph["nodes"][ID]` の座標 | 描画、A* のヒューリスティック（直線距離） |
| `graph["nodes"][ID]["zone"]` | 交通規制の範囲（第9章） |

由来は `data/data_dictionary.md` の区分（実在のデータ・加工・仮定・Synthetic）に合わせています。列の正確な定義は `data/data_dictionary.md` を見てください。
