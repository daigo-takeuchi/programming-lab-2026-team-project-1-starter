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

### 1.2 両国周辺の詳細な道路と公園（OpenStreetMap）

| 項目 | 内容 |
| --- | --- |
| ファイル | `real/ryogoku_detail_roads_nodes.csv`（3,900 行）・`real/ryogoku_detail_roads_edges.csv`（10,148 行）・`real/ryogoku_detail_roads_metadata.json`・`real/ryogoku_detail_facilities.csv`（35 行） |
| 取得 | Overpass API、2026-11-30T22:47:00Z（OSM のデータの時点 2026-11-30T22:45:51Z） |
| 対象地域 | 南 35.684・西 139.785・北 35.700・東 139.805（墨田区・中央区・江東区、隅田川の両岸） |
| 元の形式 | Overpass の JSON（1,262,950 バイト、SHA-256 `a65d24237ff5534029e48fac47e3b609a13e396189330004b2235004f102e4a1`。加工後に削除） |
| 加工 | すべての highway（motorway を除く）。歩道・階段などは徒歩だけ。徒歩で互いに行き来できる最大の部分だけを残した。施設は leisure=park の公園（35 か所。emergency=assembly_point のタグは範囲の中になかった）を、最も近い徒歩のノードに対応づけた |
| SHA-256 | nodes `6f1501f15f850b702c9572f9737ead619cb97248ba0de691bec12f472d4ac078`、edges `d00264f72bdcc3a33d45284984bef869c17e2a5ce5eea8f48abd5bf5e6f875c9`、facilities `5b15eed576ed4ad9abb0ee742e5430defb6e71271306ad785b5594bb3a5d89d9` |
| ライセンス・帰属 | ODbL 1.0、© OpenStreetMap contributors |
| 制約 | **公園は公式の指定緊急避難場所・指定避難所ではない**（指定・開設・容量を保証しない）。容量・開設は教材の中で Synthetic に設定する |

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
| ライセンス・再配布 | **CC BY 4.0**（国土数値情報の利用規約：2020 年以降のデータはオープンデータ（CC_BY_4.0）） |
| 帰属表示 | 出典：「国土数値情報（鉄道データ）」（国土交通省）（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2023.html）を加工して作成 |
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
| `tiny/tiny_graphs.json`（SHA-256 `4935b4efb639b992f1b1e7cebc449b3b01b401278105d1a45f4a227510f8bd47`） | 手で確かめられる 4 つのグラフと期待値（教材の作成者が作成） |
| `scenarios/synthetic_hazard.json`（SHA-256 `c92b51e44c670cad7548f9f665efff60607e75aa89b53266ceaf745b82b228b4`） | 架空のハザード（リスク）の地点。**実在の地域の危険度ではない** |
| `disasterdata.make_small_city`・`disasterenv` の閉塞・需要・容量 | 固定の seed で作る架空のデータ（ファイルとしては同梱しない） |

## 4. Historical disaster（過去の災害の観測）

**含まれていません。** 調べた結果は `optional/README.md`。

## 5. 同梱していないデータ

`optional/README.md` を参照（緊急輸送道路 N10・避難施設・地域危険度・J-SHIS・PLATEAU・過去の通行実績など）。
