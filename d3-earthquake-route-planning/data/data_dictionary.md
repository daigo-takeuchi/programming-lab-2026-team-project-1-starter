# データ辞書（列・キー・単位・由来）

由来：R = 実在のデータ（OSM・N02）、O = 公式の規制（構造化）、A = 教育用の仮定、S = Synthetic、D = 加工で計算した値

## 道路（real/*_nodes.csv・*_edges.csv）

| 列 | 単位・内容 | 由来 |
| --- | --- | --- |
| node_id | "n" ＋ OSM のノード ID | R |
| lat・lon | 緯度・経度 [度]（WGS84） | R |
| x_m・y_m | 東京駅付近を原点とする局所的な平面座標 [m]（描画用の近似） | D |
| zone | inside7・ring7・between7_8・ring8・outside8・outside8_undefined（環七・環八からの方位ごとの距離による近似。空欄は詳細な道路網） | D・A |
| edge_id | 辺の ID（教材で付けた番号） | D |
| from・to | ノード ID（有向） | R |
| length_m | 道路の形に沿った長さ [m]（Haversine の合計） | D |
| road_type | OSM の highway（trunk・primary・residential・pedestrian など） | R |
| name・ref | 道路名・路線番号（OSM。空欄あり） | R |
| oneway・bridge | 一方通行・橋（True / False。bridge は viaduct などを含む） | R |
| bridge_id・tunnel・layer・maxspeed・access・motor_vehicle・foot_tag・foot_osm（東京湾岸だけ） | 橋のまとまりの ID（D）、OSM のタグ（R）、foot_osm = タグどおりに歩けるか（D） | R・D |
| foot・motor | 徒歩・車両が通れるか（OSM の access・foot などから。東京湾岸の foot は「並行する歩道を歩ける」の仮定を含む） | R・D・A |
| osm_way_id | OSM の way の ID | R |

徒歩のグラフの辺には **walk_kind**（"road" = 歩行者が通れる道路、"proxy_sidewalk" = 仮想歩道辺：A・D）が付きます。仮想歩道辺（辺 ID "ps_<元の車道の辺 ID>"、逆向きは末尾 "r"）は
**source_edge_id**（元の車道の辺）・**proxy_confidence**（high / medium）・**proxy_coverage**（区間に沿って歩道の線がある割合）を持ちます（判定の記録は real/tokyo_waterfront_proxy_sidewalks.csv）。

読み込み後のグラフの辺には、さらに **time_s**（推定の所要時間 [s] = 長さ ÷ 道路種別の速度の仮定、徒歩は 1.2 m/s：A）、
**modes**（通れる移動手段：D）、**risk**（リスクスコア = Synthetic なハザード × 長さ ÷ 100、単位なし・確率ではない：S）が付きます。

## 鉄道（real/tokyo_rail_*.csv）

| 列 | 内容 | 由来 |
| --- | --- | --- |
| station_code・group_code | N02 の駅コード・グループコード（300 m 以内の同じ名前の駅） | R |
| name・operator・line | 駅名・事業者・路線名 | R |
| lat・lon・x_m・y_m | 駅の線形の中央の座標 | R・D |
| from・to・length_m | 隣の駅（同じ路線）と線路に沿った長さ [m] | D |

読み込み後の所要時間：駅の間 = 長さ ÷ 35 km/h ＋ 停車 30 秒、乗換 300 秒、駅と道路の間の徒歩 = 直線距離 × 1.3 ÷ 1.2 m/s ＋ 60 秒（すべて A）。

## 東京湾岸の橋・代表地点・公園（real/tokyo_waterfront_bridges.csv・places.csv・facilities.csv）

- 橋：bridge_id・label（橋の名前。R）・label_source（bridge:name／道路の名前／近くの歩道の橋の名前：D）・road_names・road_types・n_edges・motor・edge_ids（車両・徒歩のグラフの辺 ID。徒歩の逆向きは ＋ "w"）・osm_way_ids・lat・lon（辺の端の平均：D）。
- 代表地点：place・ward・lat・lon（駅は N02 の駅の位置、晴海は OSM の公園の重心：R・D）・source・drive_node・drive_snap_m・walk_node・walk_snap_m（D）。**研究のための代表地点**で、地域の中心・特定の施設を表すものではない（A）。
- 公園：facility_id（OSM の要素）・kind（park）・name・node_id（最も近い徒歩のノード）・snap_m（その距離 [m]）・lat・lon。**教育用の仮想的な避難先の候補。公式の指定・開設・容量の情報はない**（容量・開設は S）。

## 規制のルール表（official/keishicho_earthquake_rules.json）

regulation_id・phase（1 / 2）・restriction_type・official_text（公式ページの要旨）・affected_modes・exempt_modes・delay_s（A）・scenario_assumption（A）・mapping_method・mapping_confidence（D）・sources（URL・確認日）。

## イベント（disasterenv）

event_id・event_time（実際に起きた時刻 [s]）・known_time（計画に届いた時刻 [s]）・type（close / reopen）・edge_id・source_type（synthetic / observed）。すべて S。
