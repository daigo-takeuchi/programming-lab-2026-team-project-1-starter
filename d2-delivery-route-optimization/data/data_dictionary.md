# データ辞書（列・キーと単位）

## tiny/tiny_instances.json

`{"instances": {名前: {...}}}`。共通のキー：`note`（説明）、`expected`（期待値）。

| キー | 内容 |
| --- | --- |
| `points` | 地点の座標 `[[x, y], ...]`（0 番が拠点）。単位なし（距離 = 座標の差のユークリッド距離） |
| `cost` | コスト行列（`null` は到達できない = `math.inf`） |
| `graph` | `{ノード: [[隣, 重み], ...]}`（有向） |
| `orders` | `{地点: {"earliest", "latest", "service"}}`（時間。期限 latest はサービス開始の期限） |
| `demands`・`capacity`・`route` | 容量の例 |
| `grid` | 文字のグリッド（`#` は壁、`S`・`G` は出発・目的地） |

## real/amazon/amazon_routes_small.json

`license`・`changes`・`source_files`（元のファイルの SHA-256）・`routes`（3 本）。各ルート：

| キー | 単位・内容 |
| --- | --- |
| `route_id`・`station_code`・`date`・`departure_time_utc` | 元のデータの識別子・拠点のコード・日付・出発時刻（UTC） |
| `executor_capacity_cm3` | 車両の容量 [cm³] |
| `route_score` | 元のデータのルートの評価（High・Medium・Low） |
| `stops[i]` | `stop_id`、`type`（Station・Dropoff）、`zone_id`、`x_km`・`y_km`（拠点からの相対座標 [km]）、`n_packages`（個）、`volume_cm3`、`service_time_s`（計画サービス時間の合計 [s]）、`earliest_s`・`latest_s`（時間指定。出発からの秒。なければ null） |
| `actual_sequence` | 実際に回った順の地点番号（0 = 拠点から） |
| `travel_time_s[i][j]` | 地点 i から j への移動時間 [s]（過去の実績の平均。非対称。三角不等式を満たさない組もある） |

## real/japan/

| ファイル | 列 |
| --- | --- |
| `nihonbashi_nodes.csv` | `node_id`（OSM のノード ID）、`lat`・`lon`（度、WGS84）、`x_m`・`y_m`（範囲の中心からの局所的な平面座標 [m]） |
| `nihonbashi_edges.csv` | `from`・`to`（ノード ID、有向）、`length_m`（道路の形に沿った長さ [m]）、`highway`（道路種別。`service_alley` は路地）、`oneway`（True なら一方通行）、`osm_way_id`、`name`（道路名。ない道路は空） |
| `nihonbashi_metadata.json` | 範囲・取得日・出典・ライセンス・加工方法・件数・限界 |

## real/drone/

| ファイル | 列（単位） |
| --- | --- |
| `drone_flights_summary.csv` | `flight`、`route`（R1）、`speed_mps`（設定の巡航速度 [m/s]）、`payload_g`（積載 [g]）、`altitude_m`（設定の高度 [m]）、`date`、`duration_s`（[s]）、`horizontal_distance_m`（[m]）、`energy_Wh`（[Wh]）、`mean_power_W`（[W]）、`mean_wind_mps`（風速の平均 [m/s]）、`samples`（記録の数） |
| `drone_flight_148_1hz.csv` | `time_s`、`battery_voltage_V`（[V]）、`battery_current_A`（[A]、放電で正）、`altitude_m_rel`（離陸地点からの高さ [m]）、`wind_speed_mps` |

電力 [W] = 電圧 [V] × 電流 [A]。エネルギー [Wh] = 電力を時間 [s] で積分した値 [J] ÷ 3,600。
