*(1) 出典・年・対象*

| データ（ファイル） | 出典・年 | 対象 |
| --- | --- | --- |
| `f1a/salary_by_age_small.csv` | 厚生労働省「賃金構造基本統計調査」2025 年 | 男女計・産業計、年齢階級別の**平均**（横断） |
| `f1b/time_use_small.csv` | 総務省統計局「社会生活基本調査」2021 年 | 夫婦と子供の世帯の夫・妻（末子の年齢別）の総平均時間 |
| `f1b/household_expenses_small.csv` | 総務省統計局「家計調査（家計収支編）」2025 年 | 二人以上の世帯 |
| `f1c/land_price_points_small.csv` | 国土交通省「国土数値情報（地価公示）」2025 年 | 東京都の住宅地の標準地 1,661 地点 |
| `f1c/housing_prices_small.csv`・`_extended.csv` | 国土交通省 不動産情報ライブラリ、2025 年第3〜4四半期 | 1 都 3 県の中古マンション等・土地と建物 |
| `f1c/housing_price_index_small.csv` | 国土交通省「不動産価格指数（住宅）」 | 全国・南関東圏・東京都、月次 |
| `f1c/rent_by_floor_area_small.csv` | 総務省統計局「住宅・土地統計調査」2023 年 | 民営借家の延べ面積別 |
| `f1d/household_assets_small.csv` | 総務省統計局「全国家計構造調査」2024 年 | 年齢階級別の世帯の資産・負債 |
| `f1d/learning_cost_small.csv` | 文部科学省「子供の学習費調査」2023 年度 | 学校種別の学習費 |
| 住宅ローン金利 | 収録していない | ― |

*(2) 単位と、実データか仮定か*

| データ（ファイル） | 単位 | 実データか仮定か |
| --- | --- | --- |
| `f1a/salary_by_age_small.csv` | 万円 | 実データ（平均値）。初任給・成長率の推定は**仮定** |
| `f1b/time_use_small.csv` | 分／日 | 実データ（平均値）。時間／週への換算・夫婦の合計は**近似** |
| `f1b/household_expenses_small.csv` | 万円 | 実データ（平均値） |
| `f1c/land_price_points_small.csv` | 円／㎡ | 実データ（鑑定評価。取引価格ではない） |
| `f1c/housing_prices_small.csv`・`_extended.csv` | 万円、㎡ | 実データ（**過去の取引**。予測ではない） |
| `f1c/housing_price_index_small.csv` | 2010 年平均 ＝ 100 | 実データ（変化の割合）。将来の変化は**シナリオ** |
| `f1c/rent_by_floor_area_small.csv` | 円／月 | 実データ（今住んでいる世帯の平均。募集家賃ではない） |
| `f1d/household_assets_small.csv` | 万円 | 実データ（平均値）。「仮想の親子」の組み合わせは**仮定** |
| `f1d/learning_cost_small.csv` | 万円 | 実データ（平均値） |
| 住宅ローン金利 | ― | **仮定**（チームが決めるシナリオの値） |
出典の正式な書き方・利用条件は `data/dataset_sources.md` を見てください。
