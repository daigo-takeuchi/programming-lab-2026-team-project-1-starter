# D2 のデータ

すべての必須の課題・実験は、このフォルダのデータだけで、**インターネットに接続せずに**実行できます。

| フォルダ・ファイル | 種類 | 内容 | 読み込み |
| --- | --- | --- | --- |
| `tiny/tiny_instances.json` | Tiny | 手で確かめられる 13 件（配送先 0 件・1 件、旧 D2 の Town 1・Town 2、同じ座標、同点、非対称、到達不能、容量、期限、壁のあるグリッド）と期待値 | `routedata.load_tiny(name)` |
| `real/amazon/amazon_routes_small.json` | Real-world（実配送の記録） | 米国の Amazon の実際の配送ルート 3 本（105・140・154 地点、2018 年）。非対称な移動時間 [s]、実際の配送順、時間指定、サービス時間、荷物の体積 | `routedata.amazon_instance(i)` |
| `real/japan/nihonbashi_*.csv`・`.json` | Real-world（実環境の地図） | 東京都中央区 日本橋周辺の車道（OpenStreetMap）。交差点 332・有向の辺 592（一方通行 328） | `roadgraph.load_nihonbashi()` |
| `real/drone/drone_*.csv` | Real-world（実測の飛行） | ドローン（DJI Matrice 100）の 30 便の要約（速度・積載・エネルギー）と 1 便の 1 秒ごとの記録 | `routedata.load_drone_flights()` |
| `licenses/` | — | データのライセンスと帰属表示 | — |
| `optional/README.md` | — | 同梱していないデータ（取得方法・同梱しなかった理由） | — |

- **Synthetic**（`routedata.make_points` など）と **Hybrid**（Tokyo Delivery Challenge）はファイルではなく、固定の seed で作ります。
- **日本国内の実配送の記録は含まれていません。** 日本のデータは「実道路（OpenStreetMap）＋ 架空の注文」です。
- 列の説明は `data_dictionary.md`、出典・加工・SHA-256 は `dataset_sources.md`。
