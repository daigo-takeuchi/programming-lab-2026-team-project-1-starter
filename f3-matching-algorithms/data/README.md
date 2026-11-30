# F-3 のデータ

この教材のデータは 4 種類です。**どの数値が実測（公開統計）で、どの数値が教育用の仮定か**を区別してください。出典と利用条件は [dataset_sources.md](dataset_sources.md)、列の説明は [data_dictionary.md](data_dictionary.md)。

| 種類 | ファイル・関数 | 内容 |
| --- | --- | --- |
| Type A 公開統計（加工して同梱） | `public_statistics/wage_by_age_2025.csv` | 賃金構造基本統計調査（令和7年）年齢階級別の所定内給与額など（男女計・学歴計、万円/月） |
| | `public_statistics/household_expenses_2025.csv` | 家計調査（2025 年）二人以上の世帯の 1 か月の支出（世帯主の年齢 44 歳以下の 3 階級、万円/月） |
| | `public_statistics/time_use_2021.csv` | 社会生活基本調査（令和3年）行動の種類別の生活時間（10 歳以上の総数、週全体、1 日あたり） |
| | `career/onet_it_skills_31_0.csv` | O*NET 31.0 の IT 系 12 職業 × 25 技能の水準（Level）と重要度（Importance） |
| Type B 研究データ | （同梱していない） | Speed Dating・SNAP など（`optional/README.md`） |
| Type C 校正した Synthetic data | `matchdata.generate_population`、`lifeenv` | 月収の水準・生活時間・支出を公開統計で校正した架空の参加者・世帯 |
| Type D 教育用 Synthetic data | `tiny/participants_tiny.json`、`careerenv.make_jobs`、`socialenv.make_social_graph`、`matchdata.generate_choice_data` | 手で確かめられる 10 人、架空の求人・求職者・SNS・選択のデータ |

## Tiny の 10 人（`tiny/participants_tiny.json`）

Group A・B 各 5 人の架空の参加者（Group はアルゴリズム上の区分で、性別や性的指向を意味しない）。手で確かめられるように、次のケースを入れています。

- A1 と B1：相互に第 1 希望／B2：A2・A3 の両方が第 1 希望（B2 は A3 を好む）→ Greedy と Gale–Shapley で結果が違う
- A5：希望条件（min_score 0.85）が厳しく、受け入れ可能な相手がいない（未成立）
- `life`（月収・仕事の時間・技能・分担の方針）は教育用の仮定（改訂で追加）

## 教育用の仮定の一覧（実測の根拠がないもの）

- 手取りの割合 0.78、個人差（0.8〜1.25 倍）、非正規雇用 25%・手取り 65%、短時間勤務の世帯 30%（収入 40%・仕事の時間 50%）
- 価値観（career）と仕事の時間・月収の相関、2 人分・1 人分の支出への換算（平方根の等価尺度）
- イベントの種類・確率・大きさ・期間、外部支援の価格（2,500 円/時）、生活機能 W の定義（4 要素の等しい重み）
- キャリアのモデル（技能の伸び・賃金の伸び・失業の期間の短縮）、求人の技能プロフィールの作り方、SNS の接続確率・受諾確率

公開統計から分かるのは**集団の平均・分布の一部**だけです。変数の間の相関や因果関係は分かりません。結論を書くときは、どの仮定に依存しているかを明記してください。
