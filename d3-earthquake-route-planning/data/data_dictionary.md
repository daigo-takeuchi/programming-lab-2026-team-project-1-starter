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
| road_type | OSM の highway（trunk・primary・residential・footway など） | R |
| name・ref | 道路名・路線番号（OSM。空欄あり） | R |
| oneway・bridge | 一方通行・橋（True / False） | R |
| foot・motor | 徒歩・車両が通れるか（OSM の access・foot などから） | R・D |
| osm_way_id | OSM の way の ID | R |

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

## 施設（real/ryogoku_detail_facilities.csv）

facility_id（OSM の要素）・kind（park）・name・node_id（最も近い徒歩のノード）・snap_m（その距離 [m]）・lat・lon。**公式の指定・開設・容量の情報はない**（容量・開設は S）。

## 規制のルール表（official/keishicho_earthquake_rules.json）

regulation_id・phase（1 / 2）・restriction_type・official_text（公式ページの要旨）・affected_modes・exempt_modes・delay_s（A）・scenario_assumption（A）・mapping_method・mapping_confidence（D）・sources（URL・確認日）。

## イベント（disasterenv）

event_id・event_time（実際に起きた時刻 [s]）・known_time（計画に届いた時刻 [s]）・type（close / reopen）・edge_id・source_type（synthetic / observed）。すべて S。
