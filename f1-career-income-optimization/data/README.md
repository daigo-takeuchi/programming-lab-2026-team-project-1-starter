# F-1 のデータ

このフォルダには、F-1 の演習で使う CSV ファイルがあります。文字コードは UTF-8 です。

| 種類 | ファイル名の終わり | 内容 |
| --- | --- | --- |
| 人工データ（Tiny Dataset） | `_tiny.csv` | 教材のために作った**仮定値**。実際の統計・物件・人物ではありません。Level 1・2 で使います |
| 公開統計を加工したデータ（Small Dataset） | `_small.csv` | 政府の公開統計・公的データから必要な項目を取り出したもの。Level 3 で使います（なくても Level 1・2 は進められます） |

| フォルダ | ファイル | 行数 | 種類 |
| --- | --- | ---: | --- |
| `f1a/` | `career_options_tiny.csv` | 25 | 人工（キャリア候補） |
| `f1a/` | `salary_by_age_small.csv` | 84 | 公開統計（賃金構造基本統計調査） |
| `f1b/` | `work_options_tiny.csv` | 6 | 人工（勤務形態） |
| `f1b/` | `household_scenarios_tiny.csv` | 25 | 人工（世帯の条件） |
| `f1b/` | `household_expenses_small.csv` | 156 | 公開統計（家計調査） |
| `f1b/` | `time_use_small.csv` | 112 | 公開統計（社会生活基本調査：夫・妻の生活時間） |
| `f1c/` | `housing_options_tiny.csv` | 30 | 人工（住宅候補） |
| `f1c/` | `land_price_points_small.csv` | 1,661 | 公的データ（地価公示：東京都の住宅地 1 ㎡の価格） |
| `f1c/` | `housing_price_index_small.csv` | 1,302 | 公的データ（不動産価格指数：住宅価格の変化） |
| `f1c/` | `rent_by_floor_area_small.csv` | 2,160 | 公開統計（住宅・土地統計調査：延べ面積別の家賃） |
| `f1c/` | `housing_prices_small.csv` | 2,000 | 公的データ（不動産取引価格：1 都 3 県・2025 年第3〜4四半期の過去の取引。Real-Small） |
| `f1c/` | `housing_prices_extended.csv` | 29,356 | 同上（Real-Extended。データの規模による性能の比較用） |
| `f1d/` | `family_members_tiny.csv` | 24 | 人工（12 家族 × 親子） |
| `f1d/` | `transfer_scenarios_tiny.csv` | 32 | 人工（資金移転のシナリオ） |
| `f1d/` | `household_assets_small.csv` | 39 | 公開統計（全国家計構造調査） |
| `f1d/` | `learning_cost_small.csv` | 8 | 公開統計（子供の学習費調査） |

- 各ファイルの行数・列数・列の意味・単位・入力例・欠損・限界は `data_dictionary.md`、公開統計の出典と利用条件は `dataset_sources.md` を見てください。
- 公開統計の平均値は、特定の人や家族の将来を予測するものではありません。
- 公開統計の CSV の空欄は「統計がない・秘匿・該当なし」を表します。0 ではありません。
- F-1C の不動産取引価格（`f1c/housing_prices_small.csv`・`f1c/housing_prices_extended.csv`）は**過去に実際に取引された価格**です。現在の売出価格や将来の価格ではありません。家賃・通勤時間は含まれません。

## 公開統計の出典（Small Dataset）

次の統計を加工して作成しました（政府統計の総合窓口(e-Stat)、https://www.e-stat.go.jp/ 、2026年11月27日に利用）。
利用条件は e-Stat の利用規約（政府標準利用規約 第2.0版、CC BY 4.0 互換）です。加工したデータは、国が作成したものではありません。

| ファイル | 出典 | 加工内容 |
| --- | --- | --- |
| `f1a/salary_by_age_small.csv` | 厚生労働省「令和7年賃金構造基本統計調査」 | 男女計・産業計の学歴・年齢階級別の給与を抜き出し、万円に換算 |
| `f1b/household_expenses_small.csv` | 総務省統計局「家計調査（家計収支編）2025年」 | 二人以上の世帯の世帯主の年齢階級別の支出を抜き出し、万円／月に換算 |
| `f1d/household_assets_small.csv` | 総務省統計局「令和6年全国家計構造調査」 | 世帯主の年齢階級別の資産・負債を抜き出し、万円に換算 |
| `f1d/learning_cost_small.csv` | 文部科学省「令和5年度子供の学習費調査」 | 学校種別の学習費を抜き出し、万円に換算 |
| `f1c/rent_by_floor_area_small.csv` | 総務省統計局「令和5年住宅・土地統計調査」（2026年12月3日に利用） | 民営借家の建て方・延べ面積別の 1 か月当たり家賃を抜き出し（円／月のまま） |
| `f1b/time_use_small.csv` | 総務省統計局「令和3年社会生活基本調査」（2026年12月3日に利用） | 夫婦と子供の世帯の夫・妻の行動の種類別の平均時間を抜き出し（分／日のまま） |

次の 2 つは国土交通省の公的データを加工しました（2026年12月3日に取得。出典と利用条件は `dataset_sources.md`）。

| ファイル | 出典 | 加工内容 |
| --- | --- | --- |
| `f1c/land_price_points_small.csv` | 「国土数値情報（地価公示データ）」令和7年（国土交通省） | 東京都の住宅地の標準地を抜き出し（円／㎡のまま） |
| `f1c/housing_price_index_small.csv` | 「不動産価格指数（住宅）」（国土交通省） | 全国・南関東圏・東京都の 2008 年 4 月以降の指数を抜き出し |
