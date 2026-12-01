# D3 のデータ

すべての必須の課題・実験は、このフォルダのデータだけで、**インターネットに接続せずに**実行できます。

| ファイル | 区分 | 内容 | 読み込み |
| --- | --- | --- | --- |
| `tiny/tiny_graphs.json` | Synthetic | 手で確かめられる 4 つのグラフ（basic・ring・dynamic・destinations）と期待値 | `disasterdata.load_tiny(name)` |
| （ファイルなし） | Synthetic | Small：川と橋のある架空の街（400 ノード） | `disasterdata.make_small_city()` |
| `real/tokyo_major_roads_*` | Real network | 東京都区部の主要道路（OpenStreetMap、8,079 ノード・11,014 辺） | `disasterdata.load_tokyo_roads("drive" / "walk")` |
| `real/ryogoku_detail_*` | Real network | 両国周辺の詳細な道路（3,900 ノード）と公園 35 か所（**公式の避難場所ではない**） | `load_detail_roads()`・`load_detail_facilities()` |
| `real/tokyo_rail_*` | Real network | 鉄道（国土数値情報 N02 2023 年度版、62 路線・793 駅・764 リンク） | `disasterdata.load_rail()` |
| `official/keishicho_earthquake_rules.json` | Official regulatory | 警視庁の大震災発生時の交通規制を、教材の作成者が構造化したルール表 | `disasterrules.load_rule_table()`・`map_rules()` |
| `scenarios/synthetic_hazard.json` | Synthetic | 架空のハザード（リスク）の地点 | 道路の読み込みのときに辺の risk に使う |
| `licenses/README.md` | — | データのライセンスと帰属表示 | — |
| `optional/README.md` | — | 同梱していないデータ（理由） | — |

- **Hybrid**：実在の道路網 ＋ Synthetic な閉塞・リスク・需要・目的地（Tokyo Earthquake Challenge など）。
- **Historical（過去の災害の観測）**：含まれていません。
- 所要時間・速度・乗換時間・遅れ・リスクは**教育用の仮定**から計算した推定値です。
- 列の説明は `data_dictionary.md`、出典・加工・SHA-256 は `dataset_sources.md`。
