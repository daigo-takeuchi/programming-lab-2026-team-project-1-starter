# データの出典・利用条件・加工方法

（教員が 2026-12-01 に確認・作成。加工したデータは、元の作成者が作成・承認したものではありません）

## 1. Real network（実在の交通網）

### 1.1 東京都区部の主要道路（OpenStreetMap）

| 項目 | 内容 |
| --- | --- |
| ファイル | `real/tokyo_major_roads_nodes.csv`（8,079 行）・`real/tokyo_major_roads_edges.csv`（11,014 行）・`real/tokyo_major_roads_metadata.json` |
| 提供 | OpenStreetMap の貢献者（取得は Overpass API、overpass-api.de） |
| 公式 URL | https://www.openstreetmap.org/ 、ライセンス https://www.openstreetmap.org/copyright |
| データ基準日 | OSM のデータの時点 2026-11-30T22:43:46Z |
| 取得日 | 2026-11-30T22:45:37Z（UTC。日本時間 2026-12-01 07:45） |
| 対象地域 | 南 35.53・西 139.56・北 35.82・東 139.92（東京都区部とその周辺。神奈川・埼玉・千葉の一部を含む） |
| 元の形式 | Overpass の JSON（14,141,722 バイト、SHA-256 `db38a85452805a98ef2fe12de600318721be956b937e6cc14197f0d5816a0f27`。加工後に削除） |
| 加工 | trunk・primary（と link）の道路を使用（secondary も取得したが規模のため除外。motorway は取得していない）。範囲の外で道路を切り、交差点・端点だけをノードにし、形状点の間の Haversine 距離の合計を辺の長さにした。OSM で同じノードを共有する道路だけを接続（立体交差は接続しない）。一方通行を有向の辺で表した。車両で互いに行き来できる最大の部分（強連結成分）だけを残した。zone は環状七号線（ref 318）・環状八号線（ref 311）からの方位ごとの距離による近似 |
| 出力 | CSV（UTF-8）。ノード：node_id・lat・lon・x_m・y_m・zone。辺：edge_id・from・to・length_m・road_type・name・ref・oneway・bridge・foot・motor・osm_way_id |
| SHA-256 | nodes `b3fc8fe6c87fa49b278fd2429ed688db0bec6ab37112a5ce055ea4aa21379f0e`、edges `0932d4bed467ff1e1223b0d01e76fd7968db3611984e5869be2c25698428376f` |
| ライセンス・再配布 | **Open Database License (ODbL) 1.0**。加工したデータベースは ODbL で提供する |
| 帰属表示 | © OpenStreetMap contributors（https://www.openstreetmap.org/copyright） |
| 欠損 | name・ref が空の道路がある。速度・車線数は使っていない |
| 制約 | 通行の可否・交通規制・災害時の状態を保証しない。右左折の禁止・道路の幅・高速道路は含まない。範囲の境界の外の迂回路は含まない |

### 1.2 東京湾岸詳細道路ネットワーク（Tokyo Waterfront Road Network、OpenStreetMap）

2026-12-01 の改訂で、両国周辺の詳細な道路と公園（`ryogoku_detail_*`）から置き換えた（旧データは配布物から除いた。Git の履歴には残る）。

| 項目 | 内容 |
| --- | --- |
| ファイル | `real/tokyo_waterfront_roads_nodes.csv`（5,559 行）・`real/tokyo_waterfront_roads_edges.csv`（11,429 行）・`real/tokyo_waterfront_roads_metadata.json`・`real/tokyo_waterfront_bridges.csv`（290 行）・`real/tokyo_waterfront_places.csv`（10 行）・`real/tokyo_waterfront_facilities.csv`（257 行） |
| 提供 | OpenStreetMap の貢献者（取得は Overpass API） |
| API | https://overpass-api.de/api/interpreter（件数の問い合わせ 1 回と本体の取得 1 回。混雑のため別のサーバー overpass.kumi.systems にも各 1 回問い合わせたが、応答なし・504 だった。合計 4 回の HTTP 要求） |
| 取得日 | 2026-12-01T03:34:27Z（UTC。日本時間 2026-12-01 12:34）、OSM のデータの時点 2026-12-01T03:33:20Z |
| 範囲（bounding box） | 南 35.625・西 139.750・北 35.685・東 139.825（Overpass の表記 `(35.625,139.750,35.685,139.825)`。初期候補のまま。代表地点 10 か所の間がすべて車両・徒歩で到達でき、規模が目標の範囲に入ったため調整しなかった） |
| 取得の問い合わせ | `[out:json][timeout:240][maxsize:536870912];(way["highway"](bbox);way["leisure"="park"](bbox);node["emergency"="assembly_point"](bbox);node["leisure"="park"](bbox););out body;>;out skel qt;` |
| 元の形式 | Overpass の JSON（12,726,644 バイト、SHA-256 `0f44a1ac7c91b5d696065ee732f958b1a4839f21594d183e142fd44fab725c81`。教員の監査用フォルダに保存。配布しない） |
| 使った道路種別 | trunk・primary・secondary・tertiary（と各 link）・unclassified・residential・living_street・pedestrian。**含めない**：footway（12,936 本）・service（2,015）・steps（1,690）・path・cycleway・motorway・motorway_link（首都高速道路など）・建設中・計画中 |
| 加工 | 範囲の外のノードで道路を切った（行政区の境界では切らない）。交差点・端点だけをノードにし、途中の形状点（17,733 点）の間の Haversine 距離の合計を辺の長さ [m] にした（形状点の座標は残していない）。OSM で同じノードを共有する道路だけを接続した（橋・トンネル・高架は、平面上で交わっていても接続しない）。oneway=yes/-1・ロータリーを有向の辺で表した。access・motor_vehicle・motorcar が no / private の道路は車両不可、pedestrian は車両不可、access が no / private は徒歩も不可。徒歩・車両のどちらかで通れる辺の弱連結の最大の部分だけを残した（取得の時点の 102 の弱連結の成分のうち最大のもの。孤立したノード 6）。橋の辺は、同じ名前・道路種別で端点を共有する辺を 1 つの橋（bridge_id）にまとめた |
| 保持した属性 | OSM のノード ID・way ID、緯度経度、道路種別、道路名、ref、長さ、一方通行、bridge（橋・高架。viaduct を含む）・bridge:name、tunnel、layer、maxspeed、access、motor_vehicle、foot（元のタグ `foot_tag`、タグどおりの可否 `foot_osm`、並行する歩道の仮定を含む可否 `foot`）、motor |
| 規模 | 5,559 ノード・11,429 辺（車両のグラフ 11,041 辺、徒歩のグラフ 17,040 辺）。CSV の合計 約 1.5 MB |
| 橋 | 290 のまとまり（名前の出典：bridge:name 160、道路の名前 123、近くの歩道の橋の名前 7）。東雲橋・晴海大橋・木遣り橋・豊洲大橋・勝鬨橋・黎明橋・相生橋はデータにある（勝鬨橋は、車道の way に橋の名前がなく、7 m 離れた歩道の橋の名前から付けた）。**築地大橋は、取得したデータに橋の名前がない**（環二通りの bridge=viaduct として表れる）ので、名前では使わない |
| 代表地点 | 東雲・豊洲・有明・辰巳・勝どき・月島・築地・銀座・新富町は国土数値情報 N02 の駅の位置（複数の路線は平均）、晴海は駅がないため OSM の公園「晴海第三公園」の重心。最も近い車両・徒歩のノード（最大 87 m） |
| 公園 | leisure=park 257 か所（範囲の中、道路から 300 m 以内）。emergency=assembly_point のタグは範囲の中になかった |
| SHA-256 | nodes `94f7e2f5a65723d8997106f6567ad482fe65415cb89beabfe2cbc437cb4a1042`、edges `150171ce7169736ed903d84a19f8c4f40ec658e4f185e059ccebcfcacdd5875a`、metadata `32bb31d4fd2204d7d0316cc1f604ba4dd25a504c1b4b0a49b8af707b6e3cecc6`、bridges `cdbfcdb6be2a8be563cb03f713271351d6a23d62162ac6f969434eccb768fbc4`、places `d0d449cc3fd4f7ceeb3f6c0f2715619edf4b129cba0af005757eb73e4f559251`、facilities `02c65dc5a012aa9fab69f76a14d8798918fcdddcb3d3de358cd94449c21b3469` |
| ライセンス・再配布 | **Open Database License (ODbL) 1.0**。加工したデータベースは ODbL で提供する |
| 帰属表示 | © OpenStreetMap contributors（https://www.openstreetmap.org/copyright） |
| 欠損 | name・ref が空の道路がある。maxspeed は 2,346 辺だけ（速度の計算には使わない） |
| 制約 | **歩道（footway）の線を含まない**。徒歩は 2 種類（2026-12-01 の追加改訂）：Strict（foot=no の車道・歩行者の通行を確かめられない道路トンネル・access=no の道路を使わない）と Proxy（Strict ＋ 根拠のある区間だけの仮想歩道辺。下の 1.2.1）。範囲の境界で 210 本の道路を切った（範囲の外の迂回路は含まない）。右左折の禁止・時間帯の規制・道路の幅は表していない。**公園は行政が指定する避難場所・避難所ではない**（指定・開設・容量を保証しない。容量・開設は教材の中で Synthetic に設定する）。通行の可否・災害時の状態・橋の耐震性を保証しない |

### 1.2.1 東京湾岸の仮想歩道辺の判定（`real/tokyo_waterfront_proxy_sidewalks.csv`、2026-12-01 の追加改訂）

| 項目 | 内容 |
| --- | --- |
| 区分 | Real network（OSM の車道・歩道の線）から教材の作成者が**判定した近似**（仮想歩道辺は実際の歩道の位置・幅・連続性・通行の可否を保証しない） |
| 元データ | 1.2 と同じ Overpass の JSON（SHA-256 `0f44a1ac…5c81`）。**新しい取得はしていない** |
| 対象 | foot=no の車道の辺 676（way 372）。各行が 1 辺 |
| 判定 | 車道の形状（形状点）に沿って 10 m ごとに、25 m 以内に向きのそろった（30 度以内）歩道系の線（footway・path・pedestrian・steps・cycleway。横断歩道は除く）があるか。layer・橋が一致すること（地下通路・歩道橋で地上の道路を代用しない）、歩道系の線のトンネル・access=no は使わない。両端の交差点から 30 m 以内に歩道系の線（横断歩道を含む）があること。**9 割以上**で両端があれば採用（98 % 以上は high、それ以外は medium）。道路トンネル・access による立入禁止・sidewalk=no のタグがある区間は採用しない |
| 結果 | 採用 594 辺（high 591・medium 3）。採用しない 82 辺：一部の区間だけ 43・近くに並行する歩道の線がない 13・道路トンネル 20・sidewalk タグが歩道なし 6。way 単位では全辺採用 298・一部の辺だけ採用 9・採用なし 65。採用の長さの合計 49.9 km、橋の辺 71 のうち採用 56 |
| 列 | source_edge_id・osm_way_id・from・to・length_m・road_type・name・bridge・bridge_id・tunnel・layer・sidewalk_tags・coverage・start_support・end_support・evidence_ways（根拠の歩道の OSM way、最大 5）・adopted・confidence・reason |
| SHA-256 | `22e4574cc2e80318d0500f8a88307939db12a016d15b5850e4b7433cae9f2fdf` |
| ライセンス・帰属 | ODbL 1.0、© OpenStreetMap contributors |
| 制約 | 歩道の線の有無・位置は OSM の記録による。現地の確認はしていない。交差点で道路を横断できることを仮定している。歩道の幅・段差・通行止めは表さない |

### 1.3 東京都区部の鉄道（国土数値情報 N02）

| 項目 | 内容 |
| --- | --- |
| ファイル | `real/tokyo_rail_stations.csv`（793 行）・`real/tokyo_rail_links.csv`（764 行）・`real/tokyo_rail_metadata.json` |
| 提供 | 国土交通省「国土数値情報（鉄道データ）」N02、令和5年度（2023年度）版 |
| 公式 URL | https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2023.html |
| データ基準日 | 2023-12-31 時点 |
| 取得日 | 2026-12-01（全国版の zip 17,518,918 バイトのうち、UTF-8 の GeoJSON 2 つだけを HTTP の Range 要求で取得） |
| 元の形式 | `N02-23_RailroadSection.geojson`（SHA-256 `3e046812c9dca3fc875913be5c6894f52d3fe4c7b9a265a819cc2f3821277155`）、`N02-23_Station.geojson`（SHA-256 `0251e06aa68236ca17a613d7b183353fdf6ac9ecb904232fafaa548de42d0e17`）。加工後に削除 |
| 加工 | 主要道路と同じ範囲の駅と路線を抜き出し、同じ路線の線路に沿って隣の駅までの長さ（Haversine の合計）を求めて駅の間のリンクにした。別の路線の線路の交差を接続とみなさない（乗換は同じグループコードの駅だけ） |
| SHA-256 | stations `56fbdf048cccbb6acf227951c39eb2d01e867c5f65efb7cd73ab808bcd149065`、links `4564dca913b4b77a0015a7b14dee0b638e5151cc843dbce7393af650d3d544b7` |
| ライセンス・再配布 | **CC BY 4.0**（N02 2023 年度版のページの使用許諾条件「2020年（令和2年）以降：オープンデータ（CC_BY_4.0）」。「一部制限」の表記・第三者の権利の制限の記載はない。2026-12-01 に再確認） |
| 帰属表示 | 出典：国土交通省国土数値情報ダウンロードサイト（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2023.html）。「国土数値情報（鉄道データ）」（国土交通省）をもとに教材の作成者が加工して作成（利用規約 2026-03-23 施行の記載例に合わせた。2026-12-01 確認） |
| 制約 | 時刻表・運行本数は含まない（所要時間は仮定）。N02 の路線名は正式な路線の区分（例：東京〜田端は「東北線」、山手線は品川〜新宿〜田端）で、運転系統とは違う。並行する線路（快速線など）の駅の飛ばしがリンクに表れることがある |

## 2. Official regulatory（公式の規制）

| 項目 | 内容 |
| --- | --- |
| ファイル | `official/keishicho_earthquake_rules.json`（SHA-256 `d77825823c5223192a0503b3f0d711e286ec32d8f406ac14e658633987eb307c`） |
| 元の情報 | 警視庁「大震災発生時の交通規制」・よくある質問・「大震災発生時に運転者がとるべき措置」、警察庁「首都直下地震発生時等の車両使用自粛」（URL・確認日はファイルの中） |
| 作成 | **教材の作成者が、公表内容を要約・構造化した**ルール表（文章・地図の転載ではない）。警視庁が作成したものではない |
| 利用条件 | 警視庁ホームページ「権利、リンクについて」：引用・転載の際は出典を記載し、編集・加工した場合はその旨を記載する |
| 帰属表示 | 出典：警視庁ホームページ（各ページの URL）の内容をもとに、教材の作成者が構造化・加工して作成 |
| 制約 | 規制の区間（緊急自動車専用路の区間など）は公式ページに記載がなく、路線図の PDF は確認していない。対応づけは仮定を含む（mapping_confidence）。規制の開始・解除の時刻、右左折の禁止、現場の指示は表さない |

## 3. Synthetic

| データ | 内容 |
| --- | --- |
| `tiny/tiny_graphs.json`（SHA-256 `534f104555127ae808762ce6ce8016817935a5e786def637608acd354fe9da27`） | 手で確かめられる 9 つのグラフと期待値（教材の作成者が作成。negative・negcycle は負の重みを含む人工のグラフ。2026-12-01 に 5 つ追加し、既存の 4 つは変えていない） |
| `scenarios/synthetic_hazard.json`（SHA-256 `c92b51e44c670cad7548f9f665efff60607e75aa89b53266ceaf745b82b228b4`） | 架空のハザード（リスク）の地点。**実在の地域の危険度ではない** |
| `disasterdata.make_small_city`・`make_scaling_graph`・`disasterenv` の閉塞・混雑・需要・容量・情報の遅れ | 固定の seed で作る架空のデータ（ファイルとしては同梱しない） |

## 4. Historical disaster（過去の災害の観測）

**含まれていません。** 調べた結果は `optional/README.md`。

## 5. 同梱していないデータ

`optional/README.md` を参照（緊急輸送道路 N10・避難施設・地域危険度・J-SHIS・PLATEAU・過去の通行実績など）。
