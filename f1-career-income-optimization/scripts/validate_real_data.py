"""【教員用】リアルデータ（公的データを加工した Small Dataset）の検証と data/real_data_manifest.json の作成

使い方（f1-career-income-optimization ディレクトリで。標準ライブラリだけで動く）:
    python3 scripts/validate_real_data.py                     # 加工済み CSV と manifest の検証（原データ不要）
    F1_RAW_DIR=<原データの場所> python3 scripts/validate_real_data.py --raw
                                                              # 原データと照合（代表値の一致・再現性）
    F1_RAW_DIR=<原データの場所> python3 scripts/validate_real_data.py --raw --write-manifest
                                                              # manifest を作り直す（教員のみ）
    python3 scripts/validate_real_data.py --base-dir <dir>   # <dir>/data/ を検証する（異常値テスト用）

検証の内容:
- 加工済み CSV：存在、読み込み、列名、行数、数値の型（有限の値。nan・inf を認めない）、変数ごとの値の範囲
  （価格・指数は正、時間は 0 以上かつ 1 日 1,440 分以下、負債・資産は 0 以上、変動率は負も認めるなど、定義に合わせる）、
  空欄（0 に置き換えていない）、秘匿・不詳の扱い、区分の値、単位、キーの重複、年月の形式と範囲。
- 不動産取引価格（data/f1c/housing_prices_small.csv・housing_prices_extended.csv）：列・範囲・面積の意味（種類ごと）・
  Small が Extended の部分集合であること。--raw では原本の行数・学生用の規則の件数との一致と、前処理の再現性。
- manifest：processed_sha256・行数・列数が実際のファイルと一致する。取得していないデータに SHA-256 を書かない。
- --raw：原データの SHA-256 が download_log.csv と一致し、原表の代表値が加工済み CSV と一致する。
  前処理スクリプトを一時ディレクトリで実行し直し、同じ SHA-256 になることを確かめる（再現性）。

終了コード：問題がなければ 0、あれば 1
"""

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPTS.parent
BASE = PROJECT_DIR            # --base-dir で変更（異常値テスト用）。原データとの照合・manifest の作成は常に PROJECT_DIR
DATA_DIR = PROJECT_DIR / "data"
MANIFEST = DATA_DIR / "real_data_manifest.json"
sys.path.insert(0, str(SCRIPTS))

PREPROCESS_VERSION = "2026-12-03.2"

TRANSACTION_RAW_FILES = [f"transactions/{p}_20253_20254_{k}.csv"
                         for p in ("Chiba Prefecture", "Kanagawa Prefecture", "Saitama Prefecture", "Tokyo")
                         for k in ("中古マンション", "土地建物")]
_TX_COMMON = {
    "research_route": "F-1C", "source_agency": "国土交通省",
    "source_title": "不動産情報ライブラリ 不動産取引価格情報（中古マンション等、宅地(土地と建物)）",
    "source_url": "https://www.reinfolib.mlit.go.jp/realEstatePrices/",
    "source_table_id": "不動産取引価格情報 CSV（東京都・神奈川県・埼玉県・千葉県）",
    "reference_period": "取引時期 2025年第3四半期～第4四半期",
    "raw_files": TRANSACTION_RAW_FILES, "downloaded_at": "2026-12-03T16:36:28",
    "license": "公共データ利用規約（第1.0版）（PDL1.0。複製・加工・再配布・商用利用可。出典「国土交通省　不動産情報ライブラリ」と、加工した旨の記載が必要。加工した情報を国が作成したかのように示さない。2026-12-03 確認）",
    "redistribution_allowed": True, "preprocessing_script": "scripts/preprocess_f1c.py", "added_in": "v1.2", "preprocessing_version": "2026-12-03.3",
    "limitations": "アンケートの回答を個別の物件が特定できないよう加工した過去の取引の価格（現在の売出価格・将来の価格ではない。全取引を網羅しない）。"
                   "取引の事情等（競売・関係者間など）と住宅以外の利用目的の取引を除いた。面積の意味は種類で違う（floor_area は中古マンション等＝面積、"
                   "土地と建物＝延床面積）。最寄駅の距離（分）は通勤時間ではない。家賃・ローン金利は含まない。"}
DATASETS = [
    {"dataset_id": "f1a_wage_census_2025", "research_route": "F-1A", "processed_path": "data/f1a/salary_by_age_small.csv",
     "source_agency": "厚生労働省", "source_title": "令和7年賃金構造基本統計調査 一般労働者 産業大分類：学歴、年齢階級別きまって支給する現金給与額、所定内給与額及び年間賞与その他特別給与額（産業計）",
     "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040420843&fileKind=4",
     "source_table_id": "e-Stat statInfId=000040420843", "reference_period": "令和7年（2025年）調査",
     "raw_files": ["f1a/wage_census_2025_education_age.xlsx"], "downloaded_at": "2026-11-27T02:55:45",
     "license": "政府標準利用規約（第2.0版）準拠の e-Stat 利用規約（CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1a.py", "added_in": "v1.0",
     "limitations": "年齢階級別の横断統計（同じ人の生涯の賃金の推移ではない）。男女計・産業計の平均。月額と年間賞与は別の列。"},
    {"dataset_id": "f1b_family_income_expenditure_2025", "research_route": "F-1B", "processed_path": "data/f1b/household_expenses_small.csv",
     "source_agency": "総務省統計局", "source_title": "家計調査（家計収支編）2025年 二人以上の世帯 詳細結果表 世帯主の年齢階級別",
     "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040409533&fileKind=0",
     "source_table_id": "e-Stat statInfId=000040409533", "reference_period": "2025年（年平均・1か月当たり）",
     "raw_files": ["f1b/family_income_expenditure_2025_age.xlsx"], "downloaded_at": "2026-11-27T02:55:46",
     "license": "政府標準利用規約（第2.0版）準拠の e-Stat 利用規約（CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1b.py", "added_in": "v1.0",
     "limitations": "二人以上の世帯の平均（世帯人員が年齢階級で違う）。月額。教育は消費支出に含まれる。"},
    {"dataset_id": "f1b_time_use_2021", "research_route": "F-1B", "processed_path": "data/f1b/time_use_small.csv",
     "source_agency": "総務省統計局", "source_title": "令和3年社会生活基本調査 第12-1表・第12-2表 共働きか否か，末子の年齢，行動の種類別総平均時間－週全体，子供がいる世帯の夫・妻（夫婦と子供の世帯）",
     "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032262877&fileKind=0 ; https://www.e-stat.go.jp/stat-search/file-download?statInfId=000032262878&fileKind=0",
     "source_table_id": "e-Stat statInfId=000032262877（夫）, 000032262878（妻）", "reference_period": "令和3年（2021年）調査",
     "raw_files": ["f1b/time_use_2021_husband_with_children.xlsx", "f1b/time_use_2021_wife_with_children.xlsx"],
     "downloaded_at": "2026-12-03T15:11:01",
     "license": "政府標準利用規約（第2.0版）準拠の e-Stat 利用規約（CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1b_time_use.py", "added_in": "v1.2-candidate",
     "limitations": "夫婦と子供の世帯の夫・妻の総平均時間（行動しなかった人を含む平均）。分／日（週全体平均）。実際に使った時間で、必要な時間ではない。2021年はコロナ禍の影響を受けた時期。(再掲) 行は is_regrouped=1。"},
    {"dataset_id": "f1c_land_price_2025_tokyo", "research_route": "F-1C", "processed_path": "data/f1c/land_price_points_small.csv",
     "source_agency": "国土交通省", "source_title": "国土数値情報（地価公示データ）令和7年 東京都（L01-25_13）",
     "source_url": "https://nlftp.mlit.go.jp/ksj/gml/data/L01/L01-25/L01-25_13_GML.zip",
     "source_table_id": "国土数値情報 L01（製品仕様書 第3.3版）。市区町村名は行政区域コード表（AdminiBoundary_CD.xlsx、令和6年1月1日現在）",
     "reference_period": "2025年1月1日時点（過去の価格は2020年・2015年の1月1日時点）",
     "raw_files": ["f1c/L01-25_13_GML.zip", "f1c/AdminiBoundary_CD.xlsx"], "downloaded_at": "2026-12-03T15:11:03",
     "license": "オープンデータ（CC BY 4.0。国土数値情報ダウンロードサイト利用規約・公共データ利用規約 第1.0版）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1c_land_price.py", "added_in": "v1.2-candidate",
     "limitations": "住宅地の標準地の1㎡当たりの鑑定評価による価格（取引価格・販売価格ではない。建物を含まない）。東京都のみ。座標・地番は含めない。"},
    {"dataset_id": "f1c_residential_price_index", "research_route": "F-1C", "processed_path": "data/f1c/housing_price_index_small.csv",
     "source_agency": "国土交通省", "source_title": "不動産価格指数（住宅）最新データ（令和8年11月30日公表）",
     "source_url": "https://www.mlit.go.jp/totikensangyo/content/001473668.xlsx",
     "source_table_id": "国土交通省 不動産価格指数（住宅）（https://www.mlit.go.jp/totikensangyo/totikensangyo_tk5_000085.html）",
     "reference_period": "2008年4月〜2026年4月（月次）",
     "raw_files": ["f1c/residential_property_price_index.xlsx"], "downloaded_at": "2026-12-03T15:11:02",
     "license": "公共データ利用規約（第1.0版）（国土交通省ウェブサイトの著作権・利用規約。CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1c_price_index.py", "added_in": "v1.2-candidate",
     "limitations": "2010年平均=100の指数（価格そのものではない）。全国・南関東圏・東京都のみ。最新の数か月は改定されることがある。東京都の2008年3月以前の値（第三者の出典表示が必要）は含めない。"},
    {"dataset_id": "f1c_rent_by_floor_area_2023", "research_route": "F-1C", "processed_path": "data/f1c/rent_by_floor_area_small.csv",
     "source_agency": "総務省統計局", "source_title": "令和5年住宅・土地統計調査 住宅及び世帯に関する基本集計 第130表 住宅の建て方(5区分)、延べ面積(6区分)別住宅の１か月当たり家賃(19区分)別民営借家(専用住宅)数及び１か月当たり家賃－全国、都道府県、市区",
     "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040210078&fileKind=0",
     "source_table_id": "e-Stat statInfId=000040210078", "reference_period": "2023年10月1日現在",
     "raw_files": ["f1c/housing_land_survey_2023_rent_by_floor_area.xlsx"], "downloaded_at": "2026-12-03T15:47:08",
     "license": "政府標準利用規約（第2.0版）準拠の e-Stat 利用規約（CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1c_rent.py", "added_in": "v1.2-candidate-2",
     "limitations": "民営借家（専用住宅）の1か月当たり家賃の平均（共益費・管理費を含まない）。標本調査による推定値で、戸数の少ない区分の平均は不安定。現在の住人の家賃で、新しく借りる場合の募集家賃ではない。全国・南関東4都県・東京都の区市・3県の政令市のみ。"},
    {"dataset_id": "f1d_household_assets_2024", "research_route": "F-1D", "processed_path": "data/f1d/household_assets_small.csv",
     "source_agency": "総務省統計局", "source_title": "令和6年全国家計構造調査 表番号4-4 世帯主の年齢階級，資産・負債の種類別1世帯当たり資産現在高・負債現在高",
     "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040488257&fileKind=0",
     "source_table_id": "e-Stat statInfId=000040488257", "reference_period": "令和6年（2024年）調査",
     "raw_files": ["f1d/household_assets_2024_age.xlsx"], "downloaded_at": "2026-11-27T02:55:47",
     "license": "政府標準利用規約（第2.0版）準拠の e-Stat 利用規約（CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1d.py", "added_in": "v1.0",
     "limitations": "世帯主の年齢階級別の平均（分布の偏りが大きく、中央値ではない）。相続の実態を表すものではない。"},
    {"dataset_id": "f1d_learning_cost_2023", "research_route": "F-1D", "processed_path": "data/f1d/learning_cost_small.csv",
     "source_agency": "文部科学省", "source_title": "令和5年度子供の学習費調査 1 学校種別の学習費",
     "source_url": "https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040233659&fileKind=0",
     "source_table_id": "e-Stat statInfId=000040233659", "reference_period": "2023年度",
     "raw_files": ["f1d/learning_cost_2023_school_type.xlsx"], "downloaded_at": "2026-11-27T02:55:47",
     "license": "政府標準利用規約（第2.0版）準拠の e-Stat 利用規約（CC BY 4.0 互換）", "redistribution_allowed": True,
     "preprocessing_script": "scripts/preprocess_f1d.py", "added_in": "v1.0",
     "limitations": "幼稚園〜高等学校のみ（専門学校・大学の学費を含まない）。子供1人当たりの年間平均。"},
    {"dataset_id": "f1c_reinfolib_transactions_small", "processed_path": "data/f1c/housing_prices_small.csv", **_TX_COMMON},
    {"dataset_id": "f1c_reinfolib_transactions_extended", "processed_path": "data/f1c/housing_prices_extended.csv",
     **_TX_COMMON},
]
NOT_ACQUIRED = [
    {"dataset_id": "f1c_mortgage_rates", "research_route": "F-1C", "status": "not_acquired",
     "source_agency": "住宅金融支援機構", "source_title": "【フラット３５】借入金利の推移",
     "source_url": "https://www.flat35.com/kinri/kinri_suii.html",
     "license": "再配布不可（同機構サイトポリシー「私的使用または引用等著作権法上認められた行為を除き、住宅金融支援機構に無断で転載等を行うことはできません」、無断改変不可。2026-12-03 確認）",
     "reason": "【フラット３５】の金利は PDF のみで、サイトポリシーで無断転載・改変が禁止されているため収録しない。日本銀行の貸出約定平均金利には住宅ローン別の系列がない（住宅ローンは「長期」に含まれる一般の貸出金利）。教材では金利を学生が決めるシナリオの値として扱い、学生が出典を明記して引用する。",
     "raw_sha256": None, "processed_sha256": None},
]

# 加工済み CSV の構造の検証（原データ不要）
# ranges：列 → (最小, 最大, 最小を含むか)。None は制限なし。空欄は "blank" で許可した列だけ認める。
# すべての変数に一律の正値制約はかけない（変動率は負を認める、時間・戸数・負債は 0 を認めるなど、定義に合わせる）。
TIME_COLS = ["sleep", "personal_care", "meals", "commuting", "work", "schoolwork", "housework", "caring_nursing",
             "childcare", "shopping", "primary_activities", "secondary_activities", "tertiary_activities"]
SPEC = {
    "data/f1b/time_use_small.csv": {
        "rows": 112, "int_or_blank": ["is_regrouped", "survey_year"] + TIME_COLS,
        "number": ["population_thousand", "sample_size", "sleep", "work", "housework", "caring_nursing", "childcare"],
        # 原表の「-」（該当数値なし）は空欄。2026-12-03 時点で schoolwork の 1 個（妻・夫が有業で妻が無業・末子３～５歳）
        "blank_max": {"schoolwork": 1, **{c: 0 for c in TIME_COLS if c != "schoolwork"}},
        "ranges": {**{c: (0, 1440, True) for c in TIME_COLS},                 # 分／日：0 以上、1 日 1,440 分以下
                   "population_thousand": (0, None, False), "sample_size": (0, None, False)},
        "enum": {"spouse_code": {"husband", "wife"},
                 "work_status_code": {"all", "dual_earner", "dual_employee", "husband_only_earner"},
                 "is_regrouped": {"0", "1"}},
        "key": ["spouse_code", "work_status_code", "youngest_child_age"],
        "unit": ("unit", "分／日（週全体平均・総平均時間）")},
    "data/f1c/land_price_points_small.csv": {
        "rows": 1661,
        "int_or_blank": ["price_per_m2", "station_distance_m", "price_per_m2_2020", "price_per_m2_2015", "land_area_m2",
                         "building_coverage_pct", "floor_area_ratio_pct"],
        "number": ["price_per_m2", "land_area_m2"],
        "ranges": {"price_per_m2": (0, None, False), "price_per_m2_2020": (0, None, False),
                   "price_per_m2_2015": (0, None, False), "land_area_m2": (0, None, False),
                   "station_distance_m": (0, 100000, True), "building_coverage_pct": (0, 100, False),
                   "floor_area_ratio_pct": (0, 2000, False), "change_rate_pct": (-100, 1000, False)},
        "key": ["point_id"], "enum": {"selection_status": {"1", "2", "4"}},
        "unit": ("unit", "円／㎡")},
    "data/f1c/housing_price_index_small.csv": {
        "rows": 1302,
        "number": ["residential_total", "residential_land", "detached_house", "condominium"],
        "int_or_blank": ["residential_total_samples", "residential_land_samples", "detached_house_samples",
                         "condominium_samples"],
        "ranges": {**{c: (0, 1000, False) for c in ("residential_total", "residential_land", "detached_house",
                                                   "condominium")},
                   **{c: (0, None, True) for c in ("residential_total_samples", "residential_land_samples",
                                                  "detached_house_samples", "condominium_samples")}},
        "month": ("month", "2008-04", "2026-12"),
        "key": ["month", "region_code", "adjustment_code"],
        "enum": {"region_code": {"japan", "south_kanto", "tokyo"},
                 "adjustment_code": {"seasonally_adjusted", "original"}},
        "unit": ("base", "2010年平均=100")},
    "data/f1c/rent_by_floor_area_small.csv": {
        "rows": 2160,
        "int_or_blank": ["rental_units", "rent_unknown_units", "avg_rent_yen_incl_zero", "avg_rent_yen_excl_zero",
                         "floor_area_min_m2", "floor_area_max_m2"],
        "ranges": {"rental_units": (0, None, True), "rent_unknown_units": (0, None, True),
                   "avg_rent_yen_incl_zero": (0, 2000000, True), "avg_rent_yen_excl_zero": (0, 2000000, False)},
        "key": ["region_code", "building_type_code", "floor_area_code"],
        "enum": {"region_level": {"national", "prefecture", "major_city", "ward", "city"},
                 "building_type_code": {"total", "detached", "row_house", "apartment_wooden", "apartment_non_wooden",
                                        "other"},
                 "floor_area_code": {"0", "1", "2", "3", "4", "5", "6"}},
        "unit": ("unit", "戸・円／月（共益費・管理費を含まない）")},
    # v1.0 の Small Dataset（値の範囲だけを追加で確かめる。内容は変更していない）
    "data/f1a/salary_by_age_small.csv": {
        "rows": 84, "ranges": {"monthly_cash_earnings": (0, None, False), "monthly_scheduled_earnings": (0, None, False),
                               "annual_special_earnings": (0, None, True), "workers_10": (0, None, True),
                               "age_min": (15, 100, True), "age_max": (15, 100, True)}},
    "data/f1b/household_expenses_small.csv": {"rows": 156, "number": ["value"], "ranges": {"value": (0, None, True)}},
    "data/f1d/household_assets_small.csv": {
        "rows": 39, "ranges": {"financial_assets": (0, None, True), "financial_liabilities": (0, None, True),
                               "housing_land_assets": (0, None, True), "household_size": (0, 20, False)}},
    "data/f1d/learning_cost_small.csv": {
        "rows": 8, "ranges": {c: (0, None, True) for c in ("total_cost", "school_education_cost", "school_lunch_cost",
                                                           "out_of_school_cost")}},
}
# 不動産取引価格（v1.2。Small は Extended から層別無作為抽出）
TRANSACTIONS_SMALL = "data/f1c/housing_prices_small.csv"
TRANSACTIONS_EXTENDED = "data/f1c/housing_prices_extended.csv"
TRANSACTION_COLUMNS = [
    "record_id", "property_type", "property_type_code", "prefecture", "municipality_code", "municipality", "district",
    "nearest_station", "station_minutes", "station_minutes_raw", "price", "floor_area", "floor_area_basis",
    "land_area", "land_area_is_censored", "floor_plan", "building_year", "structure", "renovation", "period",
    "trade_year", "trade_quarter", "price_per_floor_m2_yen", "price_outlier", "duplicate_count", "source"]
TRANSACTION_SPEC = {
    "number": ["price", "floor_area", "trade_year", "trade_quarter", "price_per_floor_m2_yen", "duplicate_count"],
    "int_or_blank": ["trade_year", "trade_quarter", "building_year", "price_outlier", "duplicate_count",
                     "land_area_is_censored", "price_per_floor_m2_yen", "station_minutes"],
    "ranges": {"price": (0, None, False), "floor_area": (0, 5000, False), "land_area": (0, 100000, False),
               "station_minutes": (0, 600, True), "trade_quarter": (1, 4, True), "trade_year": (2005, 2030, True),
               "building_year": (1868, 2030, True), "price_per_floor_m2_yen": (0, None, False),
               "duplicate_count": (1, None, True)},
    "key": ["record_id"],
    "enum": {"property_type": {"中古マンション等", "宅地(土地と建物)"}, "property_type_code": {"condo", "house_with_land"},
             "floor_area_basis": {"面積（住戸）", "延床面積"}, "land_area_is_censored": {"0", "1", ""},
             "price_outlier": {"0", "1"}, "source": {"reinfolib_transaction_price"},
             "station_minutes_raw": {"", "30分～60分", "1H～1H30", "1H30～2H", "2H～"}},
}
TRANSACTION_ROWS = {TRANSACTIONS_SMALL: 2000, TRANSACTIONS_EXTENDED: 29356}


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_rows(rel, base=None):
    with open((base or BASE) / rel, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


class Report:
    def __init__(self):
        self.errors, self.infos = [], []

    def check(self, cond, msg):
        (self.infos if cond else self.errors).append(("[OK] " if cond else "[NG] ") + msg)
        return cond


def finite_number(v):
    try:
        x = float(v)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def check_table(rep, rel, spec):
    """1 つの加工済み CSV の型・範囲・区分・キー・単位を確かめる"""
    header, rows = read_rows(rel)
    if "rows" in spec:
        rep.check(len(rows) == spec["rows"], f"{rel}：{len(rows)} 行（期待 {spec['rows']}）")
    for col in spec.get("number", []):
        bad = [r[col] for r in rows if finite_number(r[col]) is None]
        rep.check(not bad, f"{rel}：{col} がすべて有限の数値（空欄・非数値・nan・inf {len(bad)} 件）")
    for col in spec.get("int_or_blank", []):
        bad = [r[col] for r in rows if r[col] != "" and not re.fullmatch(r"-?\d+", r[col])]
        rep.check(not bad, f"{rel}：{col} は整数か空欄（違反 {len(bad)} 件）")
    for col, (lo, hi, lo_inclusive) in spec.get("ranges", {}).items():
        bad = []
        for r in rows:
            v = r[col]
            if v == "":
                continue
            x = finite_number(v)
            if x is None or (lo is not None and (x < lo or (x == lo and not lo_inclusive))) or (hi is not None and x > hi):
                bad.append(v)
        rng = f"{'≥' if lo_inclusive else '>'} {lo}" + (f" かつ ≤ {hi}" if hi is not None else "")
        rep.check(not bad, f"{rel}：{col} が範囲内（{rng}、空欄を除く。違反 {len(bad)} 件 {bad[:3]}）")
    for col, allowed in spec.get("enum", {}).items():
        vals = {r[col] for r in rows}
        rep.check(vals <= allowed, f"{rel}：{col} の値 {sorted(vals)}")
    for col, n in spec.get("blank_max", {}).items():
        blanks = sum(1 for r in rows if r[col] == "")
        rep.check(blanks <= n, f"{rel}：{col} の空欄 {blanks} 個（上限 {n}。原表の「-」だけ）")
    if "key" in spec:
        keys = [tuple(r[k] for k in spec["key"]) for r in rows]
        dup = len(keys) - len(set(keys))
        rep.check(dup == 0, f"{rel}：キー {spec['key']} に重複がない（重複 {dup} 件）")
    if "month" in spec:
        col, first, last = spec["month"]
        bad = [r[col] for r in rows if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", r[col]) or not first <= r[col] <= last]
        rep.check(not bad, f"{rel}：{col} が YYYY-MM の形式で {first}〜{last} の範囲（違反 {len(bad)} 件 {bad[:3]}）")
    if "unit" in spec:
        col, unit = spec["unit"]
        rep.check({r[col] for r in rows} == {unit}, f"{rel}：単位（{col}）が「{unit}」")
    return header, rows


def validate_processed(rep):
    for rel, spec in SPEC.items():
        if rep.check((BASE / rel).exists(), f"{rel} がある"):
            check_table(rep, rel, spec)
    tables = {}
    for rel in (TRANSACTIONS_SMALL, TRANSACTIONS_EXTENDED):
        if rep.check((BASE / rel).exists(), f"{rel} がある"):
            header, rows = check_table(rep, rel, {**TRANSACTION_SPEC, "rows": TRANSACTION_ROWS[rel]})
            rep.check(header == TRANSACTION_COLUMNS, f"{rel}：列名と順序")
            tables[rel] = rows
            validate_transactions(rep, rel, rows)
    if len(tables) == 2:
        ext = {tuple(r.items()) for r in tables[TRANSACTIONS_EXTENDED]}
        rep.check(all(tuple(r.items()) in ext for r in tables[TRANSACTIONS_SMALL]),
                  "transactions：Small の全行が Extended に同じ内容で含まれる（record_id も同じ）")
    # 個別の意味の検証
    _, tu = read_rows("data/f1b/time_use_small.csv")
    combos = {(r["spouse_code"], r["work_status_code"]) for r in tu}
    rep.check(len(combos) == 8 and all(sum(1 for r in tu if (r["spouse_code"], r["work_status_code"]) == c
                                            and r["is_regrouped"] == "0") == 9 for c in combos),
              "time_use：夫・妻 × 4 区分 × 9 行（再掲を除く）")
    for r in tu:
        if r["is_regrouped"] == "0" and r["youngest_child_age"] != "総数":
            total = float(r["primary_activities"]) + float(r["secondary_activities"]) + float(r["tertiary_activities"])
            if abs(total - 1440) > 3:
                rep.check(False, f"time_use：1 次〜3 次活動の合計が 1440 分にならない行 {r}")
                break
    else:
        rep.check(True, "time_use：1 次＋2 次＋3 次活動 ≒ 1,440 分／日（±3 分、四捨五入の誤差）")
    _, lp = read_rows("data/f1c/land_price_points_small.csv")
    rep.check(all(r["change_rate_pct"] == "" for r in lp if r["selection_status"] == "4")
              and all(r["change_rate_pct"] != "" for r in lp if r["selection_status"] != "4"),
              "land_price：新設・選定替え（4）の地点だけ対前年変動率が空欄（0 にしていない）")
    rep.check(all(r["price_per_m2_2020"] != "0" and r["price_per_m2_2015"] != "0" for r in lp),
              "land_price：過去の価格の「0（選定対象外）」を空欄にしている")
    rep.check(all(r["municipality"].endswith(("区", "市", "町", "村")) for r in lp), "land_price：市区町村名の形式")
    _, pi = read_rows("data/f1c/housing_price_index_small.csv")
    months = sorted({r["month"] for r in pi})
    rep.check(months[0] == "2008-04" and len(months) == 217, f"price_index：2008-04 から連続 {len(months)} か月（{months[-1]} まで）")
    rep.check(not any(r["region_code"] == "tokyo" and r["month"] < "2008-04" for r in pi),
              "price_index：東京都の 2008 年 3 月以前（第三者の出典表示が必要）を含まない")
    expected = []
    y, mth = 2008, 4
    while (y, mth) <= tuple(int(x) for x in months[-1].split("-")):
        expected.append(f"{y}-{mth:02d}")
        y, mth = (y + 1, 1) if mth == 12 else (y, mth + 1)
    rep.check(months == expected and all(sum(1 for r in pi if r["month"] == m) == 6 for m in months[:3] + months[-3:]),
              "price_index：月が欠けずに連続し、各月が 3 地域 × 2 系列")
    for r in tu:                                                    # 1 日の時間の合計（同時行動は主なもの 1 つ）
        if r["is_regrouped"] == "0":
            parts = sum(float(r[c]) for c in ("primary_activities", "secondary_activities", "tertiary_activities"))
            if parts > 1443:
                rep.check(False, f"time_use：1 次〜3 次活動の合計が 1 日の分数を超える行 {r['spouse_code']} {r['youngest_child_age']}")
                break
    _, rent = read_rows("data/f1c/rent_by_floor_area_small.csv")
    blank_ok = all(r["rental_units"] in ("", "0") or r["rent_unknown_units"] == r["rental_units"]
                   for r in rent if r["avg_rent_yen_incl_zero"] == "")
    rep.check(blank_ok, "rent：家賃の平均が空欄の区分は、戸数が空欄・0 か、全戸が家賃不詳（秘匿・不詳を 0 にしていない）")
    rep.check(all(r["avg_rent_yen_incl_zero"] == "0" for r in rent
                  if r["avg_rent_yen_excl_zero"] == "" and r["avg_rent_yen_incl_zero"] != ""),
              "rent：「家賃 0 円を含まない」平均が空欄なのは、全戸が家賃 0 円の区分だけ")
    rep.check(all(int(r["avg_rent_yen_incl_zero"]) <= int(r["avg_rent_yen_excl_zero"]) for r in rent
                  if r["avg_rent_yen_incl_zero"] and r["avg_rent_yen_excl_zero"]),
              "rent：家賃 0 円を含む平均 ≤ 含まない平均")
    rep.check(all(int(r["rent_unknown_units"] or 0) <= int(r["rental_units"] or 0) for r in rent),
              "rent：家賃不詳の戸数 ≤ 戸数")
    rep.check(all(not (r["floor_area_min_m2"] and r["floor_area_max_m2"]) or int(r["floor_area_min_m2"]) < int(r["floor_area_max_m2"])
                  for r in rent), "rent：延べ面積の階級の下限 < 上限")


def validate_transactions(rep, rel, rows):
    """不動産取引価格の意味の検証（面積の意味・単位・時期の形式・計算した列）"""
    name = Path(rel).name
    condo = [r for r in rows if r["property_type_code"] == "condo"]
    house = [r for r in rows if r["property_type_code"] == "house_with_land"]
    rep.check(all(r["property_type"] == "中古マンション等" and r["floor_area_basis"] == "面積（住戸）"
                  and r["land_area"] == "" and r["land_area_is_censored"] == "" for r in condo),
              f"{name}：中古マンション等は floor_area＝面積（住戸）、land_area は空欄（土地の面積を作らない）")
    rep.check(all(r["property_type"] == "宅地(土地と建物)" and r["floor_area_basis"] == "延床面積"
                  and (r["land_area"] == "") == (r["land_area_is_censored"] == "1") for r in house),
              f"{name}：土地と建物は floor_area＝延床面積、land_area が空欄の行だけ land_area_is_censored = 1")
    rep.check(all(r["period"] == f"{r['trade_year']}Q{r['trade_quarter']}" for r in rows),
              f"{name}：period が trade_year・trade_quarter と一致（YYYYQn）")
    rep.check(all(abs(float(r["price"]) * 10000 / float(r["floor_area"]) - int(r["price_per_floor_m2_yen"])) <= 1
                  for r in rows), f"{name}：price_per_floor_m2_yen ＝ price（万円）× 10,000 ÷ floor_area（±1 円）")
    rep.check(all((r["station_minutes"] == "") != (r["station_minutes_raw"] == "") or
                  (r["station_minutes"] == "" and r["station_minutes_raw"] == "") for r in rows),
              f"{name}：最寄駅の時間は数値か原文（範囲表記）のどちらか一方")
    rep.check(not any(k in rows[0] for k in ("rent", "monthly_rent", "commute_minutes", "interest_rate")) if rows else True,
              f"{name}：家賃・通勤時間・金利の列を作っていない")
    rep.check(bool(condo) and bool(house), f"{name}：2 種類を含む（中古マンション等 {len(condo)}、土地と建物 {len(house)}）")


def _is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def validate_manifest(rep):
    manifest = BASE / "data" / "real_data_manifest.json"
    if not rep.check(manifest.exists(), "data/real_data_manifest.json がある"):
        return
    m = json.loads(manifest.read_text(encoding="utf-8"))
    ids = [d["dataset_id"] for d in m["datasets"]]
    rep.check(len(ids) == len(set(ids)) and set(ids) == {d["dataset_id"] for d in DATASETS},
              f"manifest：データセットの一覧が DATASETS と一致し、重複がない（{len(ids)} 件）")
    for d in m["datasets"]:
        path = BASE / d["processed_path"]
        if not rep.check(path.exists(), f"manifest：{d['dataset_id']} のファイル {d['processed_path']} がある"):
            continue
        header, rows = read_rows(d["processed_path"])
        rep.check(d["processed_sha256"] == sha256_file(path), f"manifest：{d['dataset_id']} の processed_sha256 が一致")
        rep.check(d["row_count"] == len(rows) and d["column_count"] == len(header),
                  f"manifest：{d['dataset_id']} の行数・列数が一致（{len(rows)} 行 × {len(header)} 列）")
        rep.check(d["redistribution_allowed"] is True, f"manifest：{d['dataset_id']} は再配布可と確認済み")
    for d in m["not_acquired"]:
        rep.check(d["raw_sha256"] is None and d["processed_sha256"] is None
                  and not (BASE / d.get("processed_path", "data/__none__")).exists(),
                  f"manifest：未取得の {d['dataset_id']} に SHA-256・ファイルがない")


def raw_dir():
    default = PROJECT_DIR / "data" / "raw"
    return Path(os.path.expanduser(os.environ.get("F1_RAW_DIR", str(default))))


def download_log():
    log = raw_dir() / "download_log.csv"
    if not log.exists():
        return {}
    with open(log, encoding="utf-8", newline="") as f:
        return {r["file"]: r for r in csv.DictReader(f)}


def validate_raw(rep):
    from xlsx_reader import read_xlsx
    R, log = raw_dir(), download_log()
    for d in DATASETS:
        for rf in d["raw_files"]:
            p = R / rf
            if rep.check(p.exists(), f"原データ {rf} がある"):
                rep.check(rf in log and log[rf]["sha256"] == sha256_file(p), f"原データ {rf} の SHA-256 が取得記録と一致")
    # 代表値の照合（原表 → 加工済み CSV）
    _, tu = read_rows("data/f1b/time_use_small.csv")
    for rf, spouse, row_no, csv_key in [("f1b/time_use_2021_husband_with_children.xlsx", "husband", "1", ("all", "総数")),
                                        ("f1b/time_use_2021_wife_with_children.xlsx", "wife", "16", ("dual_earner", "０歳")),
                                        ("f1b/time_use_2021_wife_with_children.xlsx", "wife", "44", ("husband_only_earner", "０歳"))]:
        sheet = next(iter(read_xlsx(R / rf).values()))
        raw = next(r for r in sheet if len(r) > 35 and r[0].startswith("012") and r[10].strip() == row_no)
        row = next(r for r in tu if r["spouse_code"] == spouse and r["work_status_code"] == csv_key[0]
                   and r["youngest_child_age"] == csv_key[1] and r["is_regrouped"] == "0")
        pairs = [("population_thousand", 11), ("work", 16), ("housework", 18), ("caring_nursing", 19), ("childcare", 20),
                 ("sample_size", 35)]
        rep.check(all(float(row[k]) == float(raw[c]) for k, c in pairs),
                  f"time_use 代表値：{spouse} {csv_key} の人口・仕事・家事・介護・育児・サンプル数が原表と一致"
                  f"（育児 {row['childcare']} 分）")
    _, lp = read_rows("data/f1c/land_price_points_small.csv")
    with zipfile.ZipFile(R / "f1c/L01-25_13_GML.zip") as z:
        feats = json.loads(z.read(next(n for n in z.namelist() if n.endswith(".geojson"))))["features"]
    props = {f"{p['L01_001']}-{p['L01_002']}-{p['L01_003']}": p for p in (f["properties"] for f in feats)}
    rep.check(sum(1 for k in props if k.split("-")[1] == "000") == len(lp), "land_price：原データの住宅地の地点数と一致")
    mism = [r["point_id"] for r in lp if int(r["price_per_m2"]) != props[r["point_id"]]["L01_008"]
            or (r["station_distance_m"] and int(r["station_distance_m"]) != props[r["point_id"]]["L01_050"])]
    rep.check(not mism, f"land_price：全 {len(lp)} 地点の価格・駅距離が原データと一致（不一致 {len(mism)}）")
    for pid in ("13101-000-001", "13113-000-001", "13201-000-001"):
        if pid in props:
            r = next(x for x in lp if x["point_id"] == pid)
            rep.check(int(r["price_per_m2"]) == props[pid]["L01_008"],
                      f"land_price 代表値：{pid}（{r['municipality']}）{r['price_per_m2']} 円／㎡")
    _, pi = read_rows("data/f1c/housing_price_index_small.csv")
    book = read_xlsx(R / "f1c/residential_property_price_index.xlsx")
    for sheet_name, serial, region, adj, col, key in [
            ("全国Japan季節調整", "46113", "japan", "seasonally_adjusted", 1, "residential_total"),
            ("東京都Tokyo原系列", "39539", "tokyo", "original", 10, "condominium"),
            ("南関東圏Tokyo including原系列", "44197", "south_kanto", "original", 7, "detached_house")]:
        raw = next(r for r in book[sheet_name] if r and r[0].strip() == serial)
        month = next(r["month"] for r in pi if r["region_code"] == region)  # 型の確認用
        row = [r for r in pi if r["region_code"] == region and r["adjustment_code"] == adj]
        import datetime
        ym = (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(serial))).strftime("%Y-%m")
        val = next(r[key] for r in row if r["month"] == ym)
        rep.check(abs(float(val) - round(float(raw[col]), 2)) < 1e-9 and month,
                  f"price_index 代表値：{sheet_name} {ym} {key} = {val}（原表 {float(raw[col]):.4f}）")
    _, rent = read_rows("data/f1c/rent_by_floor_area_small.csv")
    sheet = read_xlsx(R / "f1c/housing_land_survey_2023_rent_by_floor_area.xlsx")["e130"]
    for region, bcode, acode in [("13000_東京都", "0_総数", "0_総数"), ("13100_特別区部", "4_共同住宅(非木造)", "3_50～69ｍ2"),
                                 ("14100_横浜市", "1_一戸建", "4_70～99ｍ2")]:
        raw = next(r for r in sheet if len(r) > 26 and r[1] == region and r[2] == bcode and r[3] == acode)
        row = next(r for r in rent if r["region_code"] == region[:5] and r["building_type"] == bcode.split("_", 1)[1]
                   and r["floor_area_code"] == acode[0])
        rep.check(row["rental_units"] == raw[4] and row["avg_rent_yen_incl_zero"] == raw[25]
                  and row["avg_rent_yen_excl_zero"] == raw[26],
                  f"rent 代表値：{region} {bcode} {acode} の戸数・家賃が原表と一致（{row['avg_rent_yen_excl_zero']} 円）")
    # 不動産取引価格：原本の行数と、前処理の件数の照合
    import importlib
    pre = importlib.import_module("preprocess_f1c")
    full, skipped, inputs = pre.load_raw(R / "transactions", (2025, 3), set(pre.DEFAULT_TYPES))
    rep.check(sum(i["rows"] for i in inputs) == 35818 and len(inputs) == 8,
              f"transactions：原本 {len(inputs)} ファイル {sum(i['rows'] for i in inputs)} 行（期待 8 ファイル 35,818 行）")
    rep.check(skipped == {"種類が対象外（宅地(土地)）": 2422}, f"transactions：前処理で除いた行 {dict(skipped)}")
    _, ext = read_rows(TRANSACTIONS_EXTENDED, PROJECT_DIR)
    n_rule = sum(r["student_include"] for r in full)
    rep.check(sum(int(r["duplicate_count"]) for r in ext) == n_rule,
              f"transactions：Extended の duplicate_count の合計 ＝ 学生用の規則に合う原本の行数（{n_rule}）")
    for f in inputs:                                       # 原本のファイルごとに、最初の対象行が Extended にある
        r0 = next((r for r in full if r["source_file"] == f["file"] and r["student_include"]), None)
        hit = r0 and any(e["municipality_code"] == r0["municipality_code"] and e["district"] == r0["district"]
                         and float(e["price"]) == r0["price"] and e["floor_area"] == r0["floor_area"]
                         and e["period"] == r0["period"] for e in ext)
        rep.check(bool(hit), f"transactions 代表値：{f['file']} の最初の対象行（{r0 and r0['municipality']} "
                             f"{r0 and r0['price']} 万円・{r0 and r0['floor_area']} ㎡）が Extended にある")
    # 再現性：前処理を一時ディレクトリで実行し直す
    for script, outs in [("preprocess_f1b_time_use.py", ["f1b/time_use_small.csv"]),
                         ("preprocess_f1c_land_price.py", ["f1c/land_price_points_small.csv"]),
                         ("preprocess_f1c_price_index.py", ["f1c/housing_price_index_small.csv"]),
                         ("preprocess_f1c_rent.py", ["f1c/rent_by_floor_area_small.csv"]),
                         ("preprocess_f1c.py", ["f1c/housing_prices_small.csv", "f1c/housing_prices_extended.csv"])]:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            shutil.copytree(SCRIPTS, proj / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            (proj / "data").mkdir()
            env = dict(os.environ, F1_RAW_DIR=str(R))
            extra = ["--since", "2025Q3", "--full-output", str(Path(tmp) / "full.csv")] if script == "preprocess_f1c.py" else []
            res = subprocess.run([sys.executable, str(proj / "scripts" / script), *extra], cwd=proj / "scripts", env=env,
                                 capture_output=True, text=True)
            ok = res.returncode == 0 and all(sha256_file(proj / "data" / o) == sha256_file(DATA_DIR / o) for o in outs)
            rep.check(ok, f"再現性：{script} を実行し直すと同じ SHA-256 になる")


def write_manifest():
    log = download_log()
    out = []
    for d in DATASETS:
        header, rows = read_rows(d["processed_path"])
        item = {k: d[k] for k in ("dataset_id", "research_route", "source_agency", "source_title", "source_url",
                                  "source_table_id", "reference_period", "downloaded_at", "license",
                                  "redistribution_allowed")}
        item["raw_files"] = [{"file": rf, "sha256": log[rf]["sha256"], "bytes": int(log[rf]["bytes"])}
                             for rf in d["raw_files"]]
        item["raw_sha256"] = item["raw_files"][0]["sha256"]
        item.update({"processed_path": d["processed_path"], "processed_sha256": sha256_file(PROJECT_DIR / d["processed_path"]),
                     "row_count": len(rows), "column_count": len(header),
                     "preprocessing_script": d["preprocessing_script"], "preprocessing_version": d.get("preprocessing_version", PREPROCESS_VERSION)
                     if d["added_in"] != "v1.0" else "v1.0",
                     "added_in": d["added_in"], "data_kind": "公的機関から取得した統計・公的データを加工したもの（実測値・集計値）",
                     "limitations": d["limitations"]})
        out.append(item)
    manifest = {"manifest_version": 1, "material": "F-1 Life Planning Programming Starter",
                "note": "教材に収録した公的データ（Small Dataset）の管理情報。Tiny Dataset（_tiny.csv）は人工データのため含めない。"
                        "取得していないデータにはファイル名・SHA-256 を記録しない（not_acquired）。",
                "datasets": out, "not_acquired": NOT_ACQUIRED}
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"作成: data/real_data_manifest.json（{len(out)} 件、未取得 {len(NOT_ACQUIRED)} 件）")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raw", action="store_true", help="原データと照合する（教員の環境のみ）")
    ap.add_argument("--write-manifest", action="store_true", help="manifest を作り直す（--raw と一緒に使う）")
    ap.add_argument("--base-dir", help="<dir>/data/ を検証する（異常値の検出テスト用。--raw とは併用しない）")
    a = ap.parse_args(argv)
    global BASE
    if a.base_dir:
        if a.raw or a.write_manifest:
            ap.error("--base-dir は --raw・--write-manifest と併用できません")
        BASE = Path(a.base_dir).resolve()
    rep = Report()
    validate_processed(rep)
    if a.raw:
        validate_raw(rep)
    if a.write_manifest:
        if not a.raw or rep.errors:
            print("manifest は、--raw の検証がすべて [OK] のときだけ作り直します。")
        else:
            write_manifest()
    validate_manifest(rep)
    for line in rep.infos + rep.errors:
        print(line)
    print(f"結果：[OK] {len(rep.infos)} 件、[NG] {len(rep.errors)} 件")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
