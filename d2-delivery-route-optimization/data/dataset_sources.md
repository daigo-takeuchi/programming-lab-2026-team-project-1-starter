# データの出典・利用条件・加工方法

（教員が 2026-12-01 に確認・作成。加工したデータは、元の作成者が作成したものではなく、元の作成者は加工を承認・確認していません）

## 1. Real-world（実配送の記録・実測・実環境の地図）

| Dataset ID | 元のデータ | 国・地域・期間 | 種類 | ライセンス | 取得 |
| --- | --- | --- | --- | --- | --- |
| `amazon_routes_small` | Amazon Last Mile Routing Research Challenge（2021）の訓練データの `model_apply_inputs`・`model_score_inputs`（13 ルート）のうち 3 ルート | 米国（拠点 DSE4・DLA8・DBO2）、2018 年 7〜8 月 | **実配送の記録**（実際の配送順・過去の実績の平均の移動時間） | **CC BY-NC 4.0**（非営利） | https://registry.opendata.aws/amazon-last-mile-challenges/ （S3 の公開バケット、2026-12-01 取得） |
| `nihonbashi_*` | OpenStreetMap の車道（Overpass API で 1 回だけ問い合わせ） | 日本・東京都中央区 日本橋周辺（南 35.6800・西 139.7720・北 35.6880・東 139.7820）、2026-11-30 時点 | **実環境の地図**（道路のつながり・長さ・一方通行） | **ODbL 1.0**（© OpenStreetMap contributors） | https://overpass-api.de/api/interpreter （2026-11-30 19:56 UTC 取得） |
| `drone_*` | Rodrigues ほか「Data Collected with Package Delivery Quadcopter Drone」（DJI Matrice 100） | 米国ペンシルベニア州、2019 年 | **実測の飛行データ**（配送の注文の記録ではない） | **CC BY 4.0** | https://doi.org/10.1184/R1/12683453 （figshare の API・ファイル、2026-12-01 取得） |

### 1.1 加工（変更点の明示）

**amazon_routes_small.json**（395,408 バイト、SHA-256 `97c4b0840b9dc3cc1da5f1bfeb5771a913dcea4f1ecb098e3c17db89666b95d7`）
- 元のファイル（SHA-256）：`new_route_data.json` 5b6292cf…f362a3、`new_package_data.json` 27fc132c…20c95、`new_travel_times.json` 3a96c295…560ab6、`new_actual_sequences.json` 174625cc…c2db（合計 5.2 MB。教材の作成後に削除）
- 3 ルート（105・140・154 地点）を抜き出した。**緯度経度を拠点からの相対的な平面座標 [km]（正距円筒図法の近似）に変換し、元の緯度経度を削除**した
- 荷物を地点ごとに集計した（個数・体積の合計 [cm³]・計画サービス時間の合計 [s]・時間指定は全荷物の共通部分）。時刻は出発時刻からの秒にした。移動時間は 0.1 秒に丸めた
- 地点の並びは拠点を先頭に、ほかは stop ID の順（実際の配送順とは無関係）
- 帰属表示：「Amazon Last Mile Routing Research Challenge data, Copyright Amazon.com, Inc. or its affiliates, licensed under CC BY-NC 4.0（https://creativecommons.org/licenses/by-nc/4.0/）。加工：D2 教材の作成者」。データの説明の論文：*Transportation Science*（2022）、doi:10.1287/trsc.2022.1173
- 元のライセンス文：`licenses/amazon_last_mile_License.txt`（元の `almrrc2021/License.txt` と同じ、SHA-256 48f99d70…20c9）

**nihonbashi_nodes.csv・nihonbashi_edges.csv・nihonbashi_metadata.json**（ノード 332・有向の辺 592、うち一方通行 328）
- 元の Overpass の応答（297,245 バイト、SHA-256 17f453ce4ef75de31c708fd4a95800502ff183cba51bb62eb1f36d540fcdeeef。教材の作成後に削除）
- 問い合わせた道路種別：trunk・primary・secondary・tertiary（と各 link）、unclassified、residential、living_street、service
- 加工：範囲の外のノードで道路を切った／access・motor_vehicle が private・no の道路（2 本）と駐車場の通路など（4 本）を除いた／交差点・端点をノードにし、形状点の間の Haversine 距離の合計を辺の長さ [m] にした／一方通行を有向の辺で表した／互いに行き来できる最大の部分（強連結成分）だけを残した（除く前はノード 457・辺 737）
- SHA-256：nodes `4597632e…20bf5`、edges `ab2efc75…ca3c`、metadata `abbea12f…af99`
- 帰属表示：「© OpenStreetMap contributors」。データは Open Database License（ODbL）1.0 で利用できる：https://www.openstreetmap.org/copyright 、https://opendatacommons.org/licenses/odbl/1-0/
- **加工したデータベース（nihonbashi_*）は ODbL のもとで提供します**（教材の Python のコードには ODbL は適用されません）。

**drone_flights_summary.csv・drone_flight_148_1hz.csv**
- 元のファイル：`parameters.csv`（SHA-256 568dffae…2108a）と、`flights.zip` の中の 30 便（経路 R1・高度 50 m、速度 4・6・8・10・12 m/s × 積載 0・250・500 g の各組合せから 2 便ずつ：20, 23, 59, 78, 79, 80, 93, 94, 95, 100, 101, 117, 119, 121, 127, 130, 134, 139, 144, 148, 151, 154, 156, 157, 160, 166, 181, 199, 207, 233）。zip 全体（41 MB）はダウンロードせず、HTTP の Range 要求で必要なファイルだけを取り出した。元のファイルは教材の作成後に削除
- 要約：電力 [W] = 電圧 × 電流 を台形則で時間積分してエネルギー [Wh] にした。水平距離は GNSS の位置の間の Haversine 距離の合計。1 便全体（離陸・上昇・巡航・着陸）の値
- 例（flight 148）：1 秒ごとに間引いた。高度は離陸地点からの相対値
- SHA-256：summary `57c4c57c…737b`、flight 148 `2c0585d2…81a7`
- 帰属表示：「Rodrigues, Thiago A.; Patrikar, Jay; Choudhry, Arnav; Feldgoise, Jacob; Arcot, Vaibhav; Gahlaut, Aradhana; et al. (2020). Data Collected with Package Delivery Quadcopter Drone. Carnegie Mellon University. Dataset. https://doi.org/10.1184/R1/12683453.v1 （CC BY 4.0）。加工：D2 教材の作成者」。データの説明の論文：*Scientific Data*（2021）、doi:10.1038/s41597-021-00930-x

## 2. Hybrid

| Dataset ID | 内容 |
| --- | --- |
| Tokyo Delivery Challenge（`deliveryenv.make_tokyo_challenge`） | 日本橋周辺の**実道路**（上の OSM のデータ）の交差点に、乱数で**架空の**拠点・配送地点・注文を置く。実在の住所・建物・人物に対応しない |
| 時間帯別の走行時間（`roadgraph.load_nihonbashi("time", band)`） | 実道路の長さ ÷（道路種別の速度 × 時間帯の係数）。**速度と係数は教育用の仮定**で、実測の交通データではない |

## 3. Synthetic・Tiny

- `routedata.make_points`・`make_orders`、`roadgraph.make_grid_city`、`deliveryenv` のレストラン・フードデリバリー：固定の seed で作る架空のデータ（ファイルとしては同梱しない）
- `tiny/tiny_instances.json`（SHA-256 `4f952c41…c92cefbf`）：教員が作成。Town 1・Town 2 は旧 D2 の `sample_deliveries.json` の座標を引き継いだ

## 4. 同梱していないデータ

`optional/README.md` を参照。
