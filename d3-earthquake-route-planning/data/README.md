# D3 のデータ

すべての必須の課題・実験は、このフォルダのデータだけで、**インターネットに接続せずに**実行できます。

| ファイル | 区分 | 内容 | 読み込み |
| --- | --- | --- | --- |
| `tiny/tiny_graphs.json` | Synthetic | 手で確かめられる 9 つのグラフ（basic・ring・dynamic・destinations・hops・negative・negcycle・chain・chain_reversed）と期待値。negative・negcycle は**負の重みを含む人工のグラフ**（実際の道路ではない） | `disasterdata.load_tiny(name)` |
| （ファイルなし） | Synthetic | Small：川と橋のある架空の街（400 ノード）、規模の比較用の道路網（碁盤目・ランダム、25〜1,000 ノード） | `disasterdata.make_small_city()`・`make_scaling_graph()` |
| `real/tokyo_major_roads_*` | Real network | 東京都区部の主要道路（OpenStreetMap、8,079 ノード・11,014 辺） | `disasterdata.load_tokyo_roads("drive" / "walk")` |
| `real/tokyo_waterfront_*` | Real network | **東京湾岸詳細道路ネットワーク**（Tokyo Waterfront Road Network。江東区の東雲・豊洲・有明・辰巳、中央区の晴海・勝どき・月島・築地・銀座・新富町とその周辺。5,559 ノード・車両 11,041 辺・徒歩 17,040 辺）、橋 290、地域の代表地点 10、公園 257（**教育用の仮想的な避難先の候補。公式の避難場所ではない**） | `load_waterfront_roads("drive" / "walk")`・`load_waterfront_bridges()`・`load_waterfront_places()`・`load_waterfront_facilities()` |
| `real/tokyo_waterfront_proxy_sidewalks.csv` | Real network から判定した近似 | foot=no の車道の辺ごとの、仮想歩道辺の根拠（並行する歩道の線の割合・両端の接続）・採用・理由 | `load_waterfront_proxy_sidewalks()`、`load_waterfront_roads("walk", walk_model="proxy")` |
| `real/tokyo_rail_*` | Real network | 鉄道（国土数値情報 N02 2023 年度版、62 路線・793 駅・764 リンク） | `disasterdata.load_rail()` |
| `official/keishicho_earthquake_rules.json` | Official regulatory | 警視庁の大震災発生時の交通規制を、教材の作成者が構造化したルール表 | `disasterrules.load_rule_table()`・`map_rules()` |
| `scenarios/synthetic_hazard.json` | Synthetic | 架空のハザード（リスク）の地点 | 道路の読み込みのときに辺の risk に使う |
| `licenses/README.md` | — | データのライセンスと帰属表示 | — |
| `optional/README.md` | — | 同梱していないデータ（理由） | — |

- **Hybrid**：実在の道路網 ＋ Synthetic な閉塞・リスク・需要・目的地（Tokyo Earthquake Challenge など）。
- **Historical（過去の災害の観測）**：含まれていません。
- 所要時間・速度・乗換時間・遅れ・リスクは**教育用の仮定**から計算した推定値です。
- 列の説明は `data_dictionary.md`、出典・加工・SHA-256 は `dataset_sources.md`。
