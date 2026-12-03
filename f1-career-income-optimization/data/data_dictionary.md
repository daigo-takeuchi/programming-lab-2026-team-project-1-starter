# データ辞書

金額は**万円**です。`_tiny.csv` は教材のために作った**人工データ（仮定値）**、
`_small.csv` は**公開統計を加工したデータ**です。数値の列の**空欄**は「統計がない・秘匿・該当なし」を表し、0 ではありません。

Notebook の Mini Dataset（第4〜7章）は、同じ意味の項目に同じキー名を使っています。

## ファイルの一覧（概要）

| ファイル | 種類 | 行数 | 列数 | 空欄（欠損） | 出典・利用条件 | 加工内容 |
| --- | --- | ---: | ---: | --- | --- | --- |
| `f1a/career_options_tiny.csv` | 人工データ | 25 | 7 | なし | 教材用に作成（仮定値） | ― |
| `f1b/work_options_tiny.csv` | 人工データ | 6 | 4 | なし | 同上 | ― |
| `f1b/household_scenarios_tiny.csv` | 人工データ | 25 | 6 | なし | 同上 | ― |
| `f1c/housing_options_tiny.csv` | 人工データ | 30 | 7 | なし | 同上 | ― |
| `f1d/family_members_tiny.csv` | 人工データ | 24 | 8 | なし | 同上 | ― |
| `f1d/transfer_scenarios_tiny.csv` | 人工データ | 32 | 6 | なし | 同上 | ― |
| `f1a/salary_by_age_small.csv` | 公開統計 | 84 | 12 | 34 個（年齢階級の端 14、統計がない「－」20） | 厚生労働省「令和7年賃金構造基本統計調査」（e-Stat 利用規約） | 男女計・産業計を抜き出し、千円 → 万円 |
| `f1b/household_expenses_small.csv` | 公開統計 | 156 | 8 | なし | 総務省統計局「家計調査（家計収支編）」2025 年（同上） | 二人以上の世帯を抜き出し、円 → 万円、縦長の形式 |
| `f1d/household_assets_small.csv` | 公開統計 | 39 | 10 | なし | 総務省統計局「令和6年全国家計構造調査」（同上） | 主な資産・負債を抜き出し、千円 → 万円 |
| `f1d/learning_cost_small.csv` | 公開統計 | 8 | 9 | 2 個（高等学校の学校給食費：調査対象外） | 文部科学省「令和5年度子供の学習費調査」（同上） | 学校種別の学習費を抜き出し、円 → 万円 |
| `f1b/time_use_small.csv` | 公開統計 | 112 | 25 | `schoolwork` 1 個（原表の「-」：該当数値なし） | 総務省統計局「令和3年社会生活基本調査」（同上） | 第12-1・12-2表の夫・妻を縦に並べ、主な行動の列を抜き出し（単位は原表のまま 分／日） |
| `f1c/land_price_points_small.csv` | 公的データ | 1,661 | 17 | `change_rate_pct` 14 個（新設・選定替え）、`station_distance_m` 1 個、`price_per_m2_2020` 71 個・`price_per_m2_2015` 443 個（その年に調査対象でない） | 国土交通省「国土数値情報（地価公示データ）」令和7年・東京都（CC BY 4.0） | 住宅地の標準地を抜き出し、主な属性の列を選んだ（単位は原表のまま 円／㎡） |
| `f1c/rent_by_floor_area_small.csv` | 公開統計 | 2,160 | 16 | 家賃の平均 208 個・戸数 195 個など（原表の「-」：該当なし・全戸が家賃不詳） | 総務省統計局「令和5年住宅・土地統計調査」（e-Stat 利用規約） | 第130表から全国・南関東 4 都県・東京都の区市・3 県の政令市を抜き出し（円／月のまま） |
| `f1c/housing_price_index_small.csv` | 公的データ | 1,302 | 15 | なし | 国土交通省「不動産価格指数（住宅）」（公共データ利用規約 第1.0版） | 全国・南関東圏・東京都、2008 年 4 月以降の指数とサンプル数を縦長に |

- 出典の詳しい情報（公式 URL・統計表名・取得日・利用条件・出典の書き方）は `dataset_sources.md` にあります。
- **空欄は 0 ではありません。** `load_csv()` で読み込むと、数値の列の空欄は `None` になります。計算の前に、空欄の扱いを決めてください。
- 人工データの値は教材のための**仮定値**です。公開統計の値は**平均値**で、特定の人・家族を表しません。

## 入力例（各ファイルの 1 行目）

```text
f1a/career_options_tiny.csv        C01,high_school_job_1,18,60,255,0.02,0
f1b/work_options_tiny.csv          W1,full_time,400,40
f1b/household_scenarios_tiny.csv   S01,390,50,0,35,0
f1c/housing_options_tiny.csv       H01,area_A,3000,9.6,50,40,90
f1d/family_members_tiny.csv        F01-P,F01,1,parent,52,480,360,2900
f1d/transfer_scenarios_tiny.csv    T01,parent,child,0,1,0
f1a/salary_by_age_small.csv        all,学歴計,～19歳,,19,19,22.53,20.83,14.98,17868,2025,wage_census_2025
f1b/household_expenses_small.csv   ～34歳,household_size,世帯人員,3.28,人,2025,二人以上の世帯,family_income_expenditure_2025
f1d/household_assets_small.csv     all,総世帯,30歳未満,25.9,1.32,315.7,219.7,327.9,2024,national_survey_family_income_2024
f1d/learning_cost_small.csv        幼稚園,public,公立,18.4646,6.9362,1.5235,10.0049,2023年度,learning_cost_survey_2023
f1b/time_use_small.csv             12-1,husband,夫,all,総数,総数,0,13418,466,74,94,46,378,2,25,2,20,18,634,490,316,37910,分／日（週全体平均・総平均時間）,2021,survey_time_use_2021
f1c/land_price_points_small.csv    13101-000-001,2025,13101,千代田区,3960000,10,1,969,住宅,半蔵門,500,60,400,3160000,2430000,円／㎡,ksj_land_price_l01_2025
f1c/rent_by_floor_area_small.csv   00000,全国,national,total,総数,0,総数,,,15639600,187700,64819,65496,戸・円／月（共益費・管理費を含まない）,2023,housing_land_survey_2023_table130
f1c/housing_price_index_small.csv  2008-04,japan,全国,seasonally_adjusted,季節調整,108.41,12344,112.2,3497,110.24,5427,101.62,3420,2010年平均=100,mlit_residential_property_price_index
```

## モデル上の限界（データごと）

| ファイル | 注意すること |
| --- | --- |
| 人工データ（Tiny） | 実在の人・家族・住宅ではない。境界条件（同じ値、0、ちょうど条件を満たす値など）を確かめるために作った値 |
| `salary_by_age_small.csv` | 2025 年の異なる年齢の人の平均（横断的）。同じ人の生涯の推移ではない。学歴の差を因果関係と断定しない。賞与は前年分 |
| `household_expenses_small.csv` | 二人以上の世帯の平均。世帯人員は年齢階級で違う。月額なので年額にするには 12 倍する。教育費は消費支出に含まれる |
| `household_assets_small.csv` | 平均値は資産の多い世帯の影響で大きくなりがち。年齢階級の違う値は**別々の世帯**の平均で、親子のデータではない |
| `learning_cost_small.csv` | 子供 1 人・1 年あたりの平均。在学年数や進学先は自分で仮定する |
| `time_use_small.csv` | 夫婦と子供の世帯の夫・妻の**総平均時間**（その行動をしなかった人も含む）。実際に使った時間で、必要な時間ではない。分／日（週全体の平均）なので、時間／週にするには × 7 ÷ 60。2021 年調査（新型コロナウイルス感染症の影響がある時期） |
| `land_price_points_small.csv` | 標準的な住宅地 1 ㎡の鑑定評価の価格（取引価格・販売価格ではない）。**建物の価格を含まない**。東京都の地点だけ |
| `rent_by_floor_area_small.csv` | 民営借家（専用住宅）に**今住んでいる世帯**の家賃の平均（新しく借りるときの募集家賃ではない）。共益費・管理費を含まない。標本調査の推定値なので、戸数（`rental_units`）の少ない区分の平均は不安定 |
| `housing_price_index_small.csv` | 指数（2010 年平均 = 100）で、価格そのものではない。地域・種類の平均の変化で、1 つの物件の変化ではない。最新の値は改定されることがある |

---

## 人工データ（Tiny Dataset）

### F-1A `f1a/career_options_tiny.csv`（25 行）

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `career_id` | 文字列 | ― | 候補の ID（C01〜C25） |
| `career_name` | 文字列 | ― | 候補の名前（英語の識別名） |
| `start_age` | 整数 | 歳 | 就業開始年齢（この年は初年度年収。昇給は翌年から） |
| `retirement_age` | 整数 | 歳 | 退職年齢（この年齢の年からは所得なし） |
| `initial_salary` | 小数 | 万円／年 | 初年度年収（額面） |
| `annual_growth` | 小数 | 割合 | 年間昇給率（0.02 = 2%） |
| `education_cost` | 整数 | 万円 | 教育費の総額（この教材では 18 歳の年にまとめて払うと仮定） |

境界条件：C21 昇給率 0、C21・C24 同じ条件（同じ生涯所得）、C22 教育費を回収できない、C25 就業期間 0。

### F-1B `f1b/work_options_tiny.csv`（6 行）

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `option_id` | 文字列 | ― | 勤務形態の ID（W1〜W6） |
| `work_style` | 文字列 | ― | 勤務形態の名前 |
| `annual_income` | 整数 | 万円／年 | 年収（額面） |
| `weekly_work_hours` | 整数 | 時間／週 | 労働時間（**通勤を含む**） |

### F-1B `f1b/household_scenarios_tiny.csv`（25 行）

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `scenario_id` | 文字列 | ― | 世帯の条件の ID（S01〜S25） |
| `living_cost` | 整数 | 万円／年 | 生活費 |
| `childcare_cost` | 整数 | 万円／年 | 育児費（0 = 子どもがいない） |
| `eldercare_cost` | 整数 | 万円／年 | 介護費（0 = 介護がない） |
| `required_childcare_hours` | 整数 | 時間／週 | 世帯で必要な育児の時間（育児に直接伴う家事を含む） |
| `required_eldercare_hours` | 整数 | 時間／週 | 世帯で必要な介護の時間（介護に直接伴う家事を含む） |

境界条件：S23 2 人とも休業しても時間が足りない、S24 どの組合せでも赤字、S25 フルタイム 2 人で残り時間がちょうど 0。

### F-1C `f1c/housing_options_tiny.csv`（30 行）

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `housing_id` | 文字列 | ― | 住宅の ID（H01〜H30） |
| `area` | 文字列 | ― | 地域の名前（架空） |
| `purchase_price` | 整数 | 万円 | 購入価格（総額） |
| `monthly_rent` | 小数 | 万円／月 | 同じ住宅を借りる場合の月額家賃 |
| `floor_area` | 整数 | ㎡ | 床面積 |
| `annual_maintenance_cost` | 整数 | 万円／年 | 購入した場合の年間維持費 |
| `commute_minutes` | 整数 | 分 | 通勤時間（片道） |

境界条件：3,000 万円ちょうどの物件 4 件（同じ価格の物件が複数）、通勤 60 分超の物件。価格の範囲 1,800〜5,200 万円。

### F-1D `f1d/family_members_tiny.csv`（24 行 = 12 家族 × 親子）

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `person_id` | 文字列 | ― | 人の ID（例：F01-P は家族 F01 の親、F01-C は子） |
| `family_id` | 文字列 | ― | 家族の ID |
| `generation` | 整数 | ― | 世代（1 = 親、2 = 子） |
| `role` | 文字列 | ― | `parent`（親）／`child`（子） |
| `age` | 整数 | 歳 | シミュレーション開始時の年齢 |
| `annual_income` | 整数 | 万円／年 | 年収（額面） |
| `annual_expense` | 整数 | 万円／年 | 年間支出 |
| `initial_assets` | 整数 | 万円 | シミュレーション開始時の資産（初期資産） |

### F-1D `f1d/transfer_scenarios_tiny.csv`（32 行）

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `scenario_id` | 文字列 | ― | シナリオの ID（T01〜T32） |
| `sender_role` | 文字列 | ― | 資金を出す人（`parent`） |
| `receiver_role` | 文字列 | ― | 資金を受け取る人（`child`） |
| `annual_transfer` | 整数 | 万円／年 | 毎年の移転額（0 を含む） |
| `start_year` | 整数 | 年 | 移転を始める年（1 = 1 年目。3 は発展課題用） |
| `duration_years` | 整数 | 年 | 移転を続ける年数（0 を含む） |

---

## 公開統計を加工したデータ（Small Dataset）

### F-1A `f1a/salary_by_age_small.csv`（84 行）

出典：厚生労働省「令和7年賃金構造基本統計調査」（政府統計の総合窓口(e-Stat)、https://www.e-stat.go.jp/）を加工して作成。
一般労働者、民営事業所、企業規模 10 人以上、産業計、男女計の平均値。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `education_code` | 文字列 | ― | 学歴の識別名（`all`、`junior_high`、`high_school`、`vocational`、`college`、`university`、`graduate`） |
| `education` | 文字列 | ― | 学歴（原データの区分名） |
| `age_group` | 文字列 | ― | 年齢階級（原データの区分名） |
| `age_min`・`age_max` | 整数 | 歳 | 年齢階級の下限・上限（「～19歳」の下限と「70歳～」の上限は空欄） |
| `mean_age` | 小数 | 歳 | 平均年齢 |
| `monthly_cash_earnings` | 小数 | 万円／月 | きまって支給する現金給与額（残業代などを含む月額） |
| `monthly_scheduled_earnings` | 小数 | 万円／月 | 所定内給与額（残業代などを含まない月額） |
| `annual_special_earnings` | 小数 | 万円／年 | 年間賞与その他特別給与額（前年 1 年間の額） |
| `workers_10` | 小数 | 十人 | 労働者数（推計） |
| `survey_year` | 整数 | 年 | 調査年（2025） |
| `source` | 文字列 | ― | 出典の識別名 |

### F-1B `f1b/household_expenses_small.csv`（156 行）

出典：総務省統計局「家計調査（家計収支編）」2025 年（e-Stat）を加工して作成。二人以上の世帯、1 世帯当たり 1 か月間の平均。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `age_group` | 文字列 | ― | 世帯主の年齢階級 |
| `category_code` | 文字列 | ― | 項目の識別名（`consumption_total`、`food`、`housing`、`education` など） |
| `category` | 文字列 | ― | 項目（原データの名前） |
| `value` | 小数 | `unit` の列 | 値 |
| `unit` | 文字列 | ― | `万円/月`（支出）または `人`（世帯人員・18 歳未満人員） |
| `survey_year` | 整数 | 年 | 調査年（2025） |
| `household_type` | 文字列 | ― | 世帯の種類（二人以上の世帯） |
| `source` | 文字列 | ― | 出典の識別名 |

### F-1D `f1d/household_assets_small.csv`（39 行）

出典：総務省統計局「令和6年全国家計構造調査」（e-Stat）を加工して作成。1 世帯当たりの平均（世帯区分は全世帯、世帯主の性別は平均）。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `household_type_code`・`household_type` | 文字列 | ― | 世帯の種類（`all` 総世帯、`two_or_more` 二人以上の世帯、`single` 単身世帯） |
| `head_age_group` | 文字列 | ― | 世帯主の年齢階級（5 歳階級） |
| `head_mean_age` | 小数 | 歳 | 世帯主の平均年齢 |
| `household_size` | 小数 | 人 | 世帯人員 |
| `financial_assets` | 小数 | 万円 | 金融資産残高（貯蓄現在高） |
| `financial_liabilities` | 小数 | 万円 | 金融負債残高 |
| `housing_land_assets` | 小数 | 万円 | 住宅・宅地資産額 |
| `survey_year` | 整数 | 年 | 調査年（2024） |
| `source` | 文字列 | ― | 出典の識別名 |

### F-1D `f1d/learning_cost_small.csv`（8 行）

出典：文部科学省「令和5年度子供の学習費調査」（e-Stat）を加工して作成。子供 1 人当たりの年間の平均額。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `school_type` | 文字列 | ― | 学校種（幼稚園・小学校・中学校・高等学校（全日制）） |
| `ownership_code`・`ownership` | 文字列 | ― | 設置者（`public` 公立、`private` 私立） |
| `total_cost` | 小数 | 万円／年 | 学習費総額 |
| `school_education_cost` | 小数 | 万円／年 | 学校教育費 |
| `school_lunch_cost` | 小数 | 万円／年 | 学校給食費（高等学校は空欄：調査対象外） |
| `out_of_school_cost` | 小数 | 万円／年 | 学校外活動費 |
| `survey_year` | 文字列 | ― | 調査年度（2023年度） |
| `source` | 文字列 | ― | 出典の識別名 |

### F-1B `f1b/time_use_small.csv`（112 行）

出典：総務省統計局「令和3年社会生活基本調査」第12-1表・第12-2表「共働きか否か，末子の年齢，行動の種類別総平均時間－週全体」
（子供がいる世帯の夫・妻、夫婦と子供の世帯）（e-Stat）を加工して作成。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `table_no` | 文字列 | ― | 原表の表番号（12-1 = 夫、12-2 = 妻） |
| `spouse_code`・`spouse` | 文字列 | ― | `husband`（夫）・`wife`（妻） |
| `work_status_code`・`work_status` | 文字列 | ― | `all`（総数）、`dual_earner`（夫が有業で妻も有業＝共働き）、`dual_employee`（うち夫も妻も雇用されている）、`husband_only_earner`（夫が有業で妻が無業） |
| `youngest_child_age` | 文字列 | ― | 末子の年齢（総数、０歳、１～２歳、…、18歳以上、再掲の区分） |
| `is_regrouped` | 整数 | ― | 1 = 原表の「(再掲)」の行（３歳未満・６歳未満・６～９歳・10～14歳・15歳以上）。合計に使うときは 0 の行だけ |
| `population_thousand` | 整数 | 千人 | 15 歳以上推定人口 |
| `sleep`・`personal_care`・`meals` | 整数 | 分／日 | 睡眠・身の回りの用事・食事 |
| `commuting`・`work`・`schoolwork` | 整数 | 分／日 | 通勤・通学、仕事、学業 |
| `housework`・`caring_nursing`・`childcare`・`shopping` | 整数 | 分／日 | 家事、介護・看護、育児、買い物 |
| `primary_activities`・`secondary_activities`・`tertiary_activities` | 整数 | 分／日 | 1 次活動（睡眠・身の回り・食事）・2 次活動（仕事・家事など）・3 次活動（自由時間の活動）の合計。3 つの合計はほぼ 1,440 分 |
| `sample_size` | 整数 | 人 | 集計に使った人数（調査の標本） |
| `unit` | 文字列 | ― | 分／日（週全体平均・総平均時間） |
| `survey_year`・`source` | 整数・文字列 | ― | 調査年（2021）・出典の識別名 |

### F-1C `f1c/land_price_points_small.csv`（1,661 行）

出典：「国土数値情報（地価公示データ）」令和7年・東京都（国土交通省、CC BY 4.0）を加工して作成。用途区分が「住宅地」の標準地だけ。
市区町村名は国土数値情報の「行政区域コード」表で引いた。地番・座標は含めない。

| 列 | 型 | 単位 | 意味（原データの属性） |
| --- | --- | --- | --- |
| `point_id` | 文字列 | ― | 標準地番号（行政区域コード-用途区分-連番、L01_001〜003） |
| `survey_year` | 整数 | 年 | 地価公示の年（2025 年 1 月 1 日時点の価格） |
| `municipality_code`・`municipality` | 文字列 | ― | 行政区域コード（5 桁）・市区町村名 |
| `price_per_m2` | 整数 | 円／㎡ | 地価公示価格（L01_008）。1 ㎡あたりの土地の価格 |
| `change_rate_pct` | 小数 | % | 対前年変動率（L01_009）。**空欄**＝今年新しく選ばれた地点（前年の価格がない） |
| `selection_status` | 整数 | ― | 選定状況（L01_010）：1 継続、2 標準地番号の変更、4 新設・選定替え |
| `land_area_m2` | 整数 | ㎡ | 地積（L01_027） |
| `current_use` | 文字列 | ― | 利用の現況（L01_028。住宅、店舗など。複数はカンマ区切り） |
| `nearest_station` | 文字列 | ― | 最寄り駅名（L01_048） |
| `station_distance_m` | 整数 | m | 最寄り駅までの道路距離（L01_050）。空欄＝記載なし |
| `building_coverage_pct`・`floor_area_ratio_pct` | 整数 | % | 建蔽率・容積率の上限（L01_057・058） |
| `price_per_m2_2020`・`price_per_m2_2015` | 整数 | 円／㎡ | 2020 年・2015 年の公示価格（L01_099・L01_094）。**空欄**＝その年は調査対象でない（原データの 0） |
| `unit`・`source` | 文字列 | ― | 円／㎡・出典の識別名 |

### F-1C `f1c/housing_price_index_small.csv`（1,302 行）

出典：「不動産価格指数（住宅）」（国土交通省）を加工して作成。3 地域 × 2 系列 × 217 か月（2008 年 4 月〜2026 年 4 月）。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `month` | 文字列 | 年月 | YYYY-MM |
| `region_code`・`region` | 文字列 | ― | `japan`（全国）、`south_kanto`（南関東圏）、`tokyo`（東京都） |
| `adjustment_code`・`adjustment` | 文字列 | ― | `seasonally_adjusted`（季節調整）、`original`（原系列） |
| `residential_total`・`residential_land`・`detached_house`・`condominium` | 小数 | 指数（2010 年平均 = 100） | 住宅総合・住宅地・戸建住宅・マンション（区分所有）。小数第 2 位に四捨五入 |
| `..._samples` | 整数 | 件 | 指数の計算に使ったサンプル数 |
| `base`・`source` | 文字列 | ― | 基準（2010年平均=100）・出典の識別名 |

### F-1C `f1c/rent_by_floor_area_small.csv`（2,160 行）

出典：総務省統計局「令和5年住宅・土地統計調査」住宅及び世帯に関する基本集計 第130表（e-Stat）を加工して作成。
民営借家（専用住宅）。60 地域 × 建て方 6 区分 × 延べ面積 6 階級＋総数。

| 列 | 型 | 単位 | 意味 |
| --- | --- | --- | --- |
| `region_code`・`region` | 文字列 | ― | 地域コード（5 桁）・地域名 |
| `region_level` | 文字列 | ― | `national` 全国、`prefecture` 都県、`major_city` 大都市（特別区部・政令市）、`ward` 東京都の区、`city` 東京都の市 |
| `building_type_code`・`building_type` | 文字列 | ― | `total` 総数、`detached` 一戸建、`row_house` 長屋建、`apartment_wooden` 共同住宅（木造）、`apartment_non_wooden` 共同住宅（非木造）、`other` その他 |
| `floor_area_code`・`floor_area_class` | 文字列 | ― | 延べ面積の階級（0 総数、1 29㎡以下 … 6 150㎡以上） |
| `floor_area_min_m2`・`floor_area_max_m2` | 整数 | ㎡ | 階級の下限・上限（ない側は空欄） |
| `rental_units` | 整数 | 戸 | 民営借家（専用住宅）の数（推定値。10 戸単位など丸めがある）。空欄＝原表の「-」 |
| `rent_unknown_units` | 整数 | 戸 | 家賃が「不詳」の戸数 |
| `avg_rent_yen_incl_zero`・`avg_rent_yen_excl_zero` | 整数 | 円／月 | 1 か月当たり家賃の平均（家賃 0 円を含む／含まない）。**空欄**＝該当なし、または全戸が家賃不詳。`excl_zero` だけ空欄＝全戸が家賃 0 円 |
| `unit`・`survey_year`・`source` | ― | ― | 単位の説明・調査年（2023）・出典の識別名 |

### F-1C `f1c/housing_prices_small.csv`（教員が用意した場合だけ）

出典：国土交通省「不動産情報ライブラリ」不動産取引価格情報を加工。取引価格（`price`、万円）、面積（`floor_area`、㎡）、
取引時期、市区町村名、地区名、種類、建築年。**家賃・通勤時間は含まれません。**
