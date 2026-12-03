# 公開統計の出典と利用条件

`_small.csv`（Small Dataset）は、政府の公開統計を加工して作ったファイルです。発表や Notebook で使う場合は、下の「出典の書き方」で出典を示してください。
`_tiny.csv`（Tiny Dataset）は教材のために作った人工データで、出典はありません（「教材の人工データ」と書きます）。

## 1. ファイルごとの出典

4 ファイルとも、政府統計の総合窓口（e-Stat、https://www.e-stat.go.jp/ ）から 2026 年 11 月 27 日に取得しました。

| ファイル | 統計（作成機関） | 統計表 | 調査年 | 公式 URL（ファイル） | 加工内容 |
| --- | --- | --- | --- | --- | --- |
| `f1a/salary_by_age_small.csv` | 賃金構造基本統計調査（厚生労働省） | 一般労働者 産業大分類「学歴、年齢階級別きまって支給する現金給与額、所定内給与額及び年間賞与その他特別給与額」（産業計） | 令和7年（2025） | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040420843&fileKind=4 | 男女計の学歴 7 区分 × 年齢階級 12 区分を抜き出し、千円を万円に換算 |
| `f1b/household_expenses_small.csv` | 家計調査（家計収支編）（総務省統計局） | 二人以上の世帯 詳細結果表「世帯主の年齢階級別」 | 2025 年 | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040409533&fileKind=0 | 年齢階級 12 区分 × 13 項目を抜き出し、円を万円に換算、縦長の形式に |
| `f1d/household_assets_small.csv` | 全国家計構造調査（総務省統計局） | 表番号4-4「世帯主の年齢階級，資産・負債の種類別1世帯当たり資産現在高・負債現在高」 | 令和6年（2024） | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040488257&fileKind=0 | 世帯の種類 3 × 年齢階級 13 の主な資産・負債を抜き出し、千円を万円に換算 |
| `f1d/learning_cost_small.csv` | 子供の学習費調査（文部科学省） | 「1 学校種別の学習費」 | 令和5年度（2023） | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040233659&fileKind=0 | 幼稚園〜高等学校 × 公立・私立の学習費を抜き出し、円を万円に換算 |

### 1.1 リアルデータ拡充で追加したファイル（2026 年 12 月 3 日に取得）

| ファイル | 統計・データ（作成機関） | 統計表・データセット | 対象時点 | 公式 URL（ファイル） | 加工内容 |
| --- | --- | --- | --- | --- | --- |
| `f1b/time_use_small.csv` | 社会生活基本調査（総務省統計局） | 第12-1表・第12-2表「共働きか否か，末子の年齢，行動の種類別総平均時間－週全体，子供がいる世帯の夫／妻（夫婦と子供の世帯）」（主要統計表） | 令和3年（2021） | https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032262877&fileKind=0 （夫）、https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032262878&fileKind=0 （妻） | 夫・妻の表を縦に並べ、主な行動の列（仕事・家事・介護・看護・育児など）を抜き出し。単位は原表のまま（分／日） |
| `f1c/land_price_points_small.csv` | 国土数値情報（地価公示データ）（国土交通省） | L01-25_13（東京都、製品仕様書 第3.3版）。市区町村名は国土数値情報「行政区域コード」表 | 令和7年（2025）1 月 1 日 | https://nlftp.mlit.go.jp/ksj/gml/data/L01/L01-25/L01-25_13_GML.zip （データセットのページ：https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-L01-2025.html ） | 用途区分「住宅地」の標準地 1,661 地点の主な属性を抜き出し。単位は原データのまま（円／㎡）。地番・座標は含めない |
| `f1c/housing_price_index_small.csv` | 不動産価格指数（住宅）（国土交通省） | 最新データ（令和8年11月30日公表） | 2008 年 4 月〜2026 年 4 月（月次） | https://www.mlit.go.jp/totikensangyo/content/001473668.xlsx （公表ページ：https://www.mlit.go.jp/totikensangyo/totikensangyo_tk5_000085.html ） | 全国・南関東圏・東京都の季節調整・原系列の指数とサンプル数を抜き出し、縦長の形式に |

- 学生が行う計算（年額への変換、純資産、累積など）は、加工の段階では行っていません。
- 空欄は「統計がない・該当しない」を表し、0 ではありません。

## 2. 利用条件

- e-Stat の利用規約（https://www.e-stat.go.jp/terms-of-use 、政府標準利用規約 第2.0版に準拠、CC BY 4.0 と互換）に従います。
  出典を書けば、複製・加工・再配布ができます。加工した場合は「加工して作成」と書きます。
- 加工したデータを、**国（各府省）が作成したもののように**示してはいけません。
- 各府省の利用規約（厚生労働省・総務省統計局・文部科学省）の例外（ロゴ、写真など第三者が権利を持つもの）は、これらの統計表には当てはまりません（教員が 2026 年 11 月 27 日に確認）。

- **国土交通省のデータ（`f1c/land_price_points_small.csv`・`f1c/housing_price_index_small.csv`）**：
  国土交通省ウェブサイトのコンテンツと、国土数値情報ダウンロードサイトのコンテンツには「公共データ利用規約（第1.0版）」（PDL1.0、CC BY 4.0 と互換）が適用されます
  （https://www.mlit.go.jp/link.html 、https://nlftp.mlit.go.jp/ksj/other/agreement.html ）。地価公示データ（2019 年以降）の使用許諾条件は「オープンデータ（CC BY 4.0）」です。
  出典を書けば複製・加工・再配布ができます。加工した場合はその旨を書き、国が作成したもののように示してはいけません。
- 不動産価格指数の東京都の **2008 年 3 月以前**の値は、引用するときに（公社）東京都不動産鑑定士協会も出典として示す必要がある（原表の注）ため、この教材には含めていません。
- 地価公示データの座標は地理院タイル等を使って作られたものです。演習に不要なため含めていません。

## 3. 出典の書き方（例）

> 出典：厚生労働省「令和7年賃金構造基本統計調査」（政府統計の総合窓口(e-Stat)、https://www.e-stat.go.jp/ 、2026年11月27日に利用）を加工して作成

> 出典：「国土数値情報（地価公示データ）」（国土交通省）（https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-L01-2025.html ）を加工して作成

> 出典：「不動産価格指数（住宅）」（国土交通省）（https://www.mlit.go.jp/totikensangyo/totikensangyo_tk5_000085.html ）を加工して作成

自分たちでさらに計算・加工した表やグラフにも、「〇〇を加工して作成」と書きます。

## 4. この教材に含まれていない公開データ

| データ | 公式の取得先 | 状態 |
| --- | --- | --- |
| 不動産取引価格情報（国土交通省） | 不動産情報ライブラリ https://www.reinfolib.mlit.go.jp/realEstatePrices/ | 含まれていない。授業で用意された場合だけ `f1c/housing_prices_small.csv` がある（出典：国土交通省　不動産情報ライブラリ（https://www.reinfolib.mlit.go.jp/）を加工して作成） |
| 住宅ローンの金利（住宅金融支援機構【フラット３５】など） | https://www.flat35.com/kinri/kinri_suii.html | 含まれていない（公開の形式が PDF で、再配布の条件を確認できなかった）。金利は自分たちで決めるシナリオの値として扱い、根拠を書く |
