# データ辞書

## `public_statistics/wage_by_age_2025.csv`（12 行）

| 列 | 意味 | 単位 |
| --- | --- | --- |
| `age_group`・`age_min`・`age_max` | 年齢階級（端の階級は min または max が空欄） | 歳 |
| `monthly_scheduled_earnings_man_yen` | 所定内給与額（男女計・学歴計・産業計、一般労働者、額面） | 万円/月 |
| `monthly_cash_earnings_man_yen` | きまって支給する現金給与額 | 万円/月 |
| `annual_special_earnings_man_yen` | 年間賞与その他特別給与額 | 万円/年 |

## `public_statistics/household_expenses_2025.csv`（33 行）

二人以上の世帯、1 世帯あたり 1 か月の平均。`age_group`（世帯主の年齢階級：～34歳・35～39歳・40～44歳）× `category_code`（food 食料、housing 住居、utilities 光熱・水道、furniture_household 家具・家事用品、clothing 被服及び履物、medical 保健医療、transport_communication 交通・通信、education 教育、culture_recreation 教養娯楽、other_consumption その他の消費支出、consumption_total 消費支出）。値は `value_man_yen_per_month`（万円/月）。
Life Quest では、food・housing・utilities・medical・transport_communication・furniture_household を必要な支出、それ以外を裁量的な支出とし、～34歳の値を 2 人分に換算しています（**分け方と換算は教育用の仮定**）。

## `public_statistics/time_use_2021.csv`（25 行）

10 歳以上の総数、週全体の平均、1 日あたり。`activity_code`・`activity`（行動の種類。1 次・2 次・3 次活動の小計を含む）、`time_h_mm`（元の表記「時間.分」。7.54 は 7 時間 54 分）、`minutes_per_day`（分に換算した値。計算にはこちらを使う）。
働いていない人も含めた全員の平均です（例：「仕事 208 分」は働いている人の仕事の時間ではない）。

## `career/onet_it_skills_31_0.csv`（600 行）

| 列 | 意味 |
| --- | --- |
| `soc_code`・`occupation` | O*NET-SOC の職業コードと職業名（IT 系 12 職業） |
| `element_id`・`skill` | 技能（Transferable Skills の 25 項目。例：Programming、Systems Analysis、Complex Problem Solving） |
| `scale_id`・`scale_name` | `IM` = Importance（重要度、1〜5）、`LV` = Level（水準、0〜7） |
| `value` | 評価の値 |
| `recommend_suppress`・`not_relevant`・`date` | 元のデータの注記（N = 推奨どおり、Y = 公表を控えることを推奨）と評価の時期 |

## `tiny/participants_tiny.json`

| 項目 | 意味 |
| --- | --- |
| `id`・`group`（A・B）・`age` | 参加者の ID・アルゴリズム上の区分・年齢 |
| `interests` | 興味のタグ（Jaccard 係数で比べる） |
| `lifestyle`（morning・social・tidy）・`values`（family・career・adventure） | 0〜1 の数（profile 類似度で比べる） |
| `preferences.weights`（interest・lifestyle・values・age、合計 1）・`age_range`・`min_score` | 本人の希望（重み・年齢の範囲・受け入れる最低の適合性） |
| `acceptable_candidates` | 会ってみてもよい相手（Hard constraint） |
| `life`（monthly_net_income 円/月・work_hours h/週・skill 0〜1・cooperation_policy） | Life Quest 用の教育用の仮定 |
