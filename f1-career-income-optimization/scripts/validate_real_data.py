"""【教員用】リアルデータ（公的データを加工した Small Dataset）の検証と data/real_data_manifest.json の作成

使い方（f1-career-income-optimization ディレクトリで。標準ライブラリだけで動く）:
    python3 scripts/validate_real_data.py                     # 加工済み CSV と manifest の検証（原データ不要）
    F1_RAW_DIR=<原データの場所> python3 scripts/validate_real_data.py --raw
                                                              # 原データと照合（代表値の一致・再現性）
    F1_RAW_DIR=<原データの場所> python3 scripts/validate_real_data.py --raw --write-manifest
                                                              # manifest を作り直す（教員のみ）

検証の内容:
- 加工済み CSV：存在、読み込み、列名、行数、数値の型、空欄（0 に置き換えていない）、区分の値、単位。
- manifest：processed_sha256・行数・列数が実際のファイルと一致する。取得していないデータに SHA-256 を書かない。
- --raw：原データの SHA-256 が download_log.csv と一致し、原表の代表値が加工済み CSV と一致する。
  前処理スクリプトを一時ディレクトリで実行し直し、同じ SHA-256 になることを確かめる（再現性）。

終了コード：問題がなければ 0、あれば 1
"""

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPTS.parent
DATA_DIR = PROJECT_DIR / "data"
MANIFEST = DATA_DIR / "real_data_manifest.json"
sys.path.insert(0, str(SCRIPTS))

PREPROCESS_VERSION = "2026-12-03.1"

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
]
NOT_ACQUIRED = [
    {"dataset_id": "f1c_reinfolib_transaction_prices", "research_route": "F-1C",
     "processed_path": "data/f1c/housing_prices_small.csv", "status": "not_acquired",
     "source_agency": "国土交通省", "source_title": "不動産情報ライブラリ 不動産取引価格情報",
     "source_url": "https://www.reinfolib.mlit.go.jp/realEstatePrices/",
     "license": "公共データ利用規約（第1.0版）（再配布可。出典・加工の旨の記載が必要）",
     "reason": "公開されている取得手段は Web 画面の操作と API（利用申請・API キーが必要）だけ。Web 画面の内部の仕組みの解析は利用規約 第6条で禁止のため、スクリプトからは取得しない。教員が Web 画面で取得した CSV を scripts/preprocess_f1c.py で加工する。",
     "raw_sha256": None, "processed_sha256": None},
    {"dataset_id": "f1c_mortgage_rates", "research_route": "F-1C", "status": "not_acquired",
     "source_agency": "住宅金融支援機構", "source_title": "【フラット３５】借入金利の推移",
     "source_url": "https://www.flat35.com/kinri/kinri_suii.html",
     "license": "未確認（同機構サイトの利用条件を確認していない）",
     "reason": "公開形式が PDF のみで、再配布条件を確認できなかった。教材では金利を学生が決めるシナリオの値として扱う。",
     "raw_sha256": None, "processed_sha256": None},
]

# 加工済み CSV の構造の検証（原データ不要）
SPEC = {
    "data/f1b/time_use_small.csv": {"rows": 112, "int_or_blank": ["is_regrouped", "survey_year"],
                                     "number": ["population_thousand", "sleep", "work", "housework", "caring_nursing",
                                                "childcare", "sample_size"],
                                     "enum": {"spouse_code": {"husband", "wife"},
                                              "work_status_code": {"all", "dual_earner", "dual_employee", "husband_only_earner"},
                                              "is_regrouped": {"0", "1"}},
                                     "unit": ("unit", "分／日（週全体平均・総平均時間）")},
    "data/f1c/land_price_points_small.csv": {"rows": 1661, "int_or_blank": ["price_per_m2", "station_distance_m",
                                                                             "price_per_m2_2020", "price_per_m2_2015"],
                                              "number": ["price_per_m2"], "unique": "point_id",
                                              "enum": {"selection_status": {"1", "2", "4"}},
                                              "unit": ("unit", "円／㎡")},
    "data/f1c/housing_price_index_small.csv": {"rows": 1302, "number": ["residential_total", "residential_land",
                                                                         "detached_house", "condominium"],
                                                "int_or_blank": ["residential_total_samples"],
                                                "enum": {"region_code": {"japan", "south_kanto", "tokyo"},
                                                         "adjustment_code": {"seasonally_adjusted", "original"}},
                                                "unit": ("base", "2010年平均=100")},
}


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_rows(rel):
    with open(PROJECT_DIR / rel, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


class Report:
    def __init__(self):
        self.errors, self.infos = [], []

    def check(self, cond, msg):
        (self.infos if cond else self.errors).append(("[OK] " if cond else "[NG] ") + msg)
        return cond


def validate_processed(rep):
    for rel, spec in SPEC.items():
        path = PROJECT_DIR / rel
        if not rep.check(path.exists(), f"{rel} がある"):
            continue
        header, rows = read_rows(rel)
        rep.check(len(rows) == spec["rows"], f"{rel}：{len(rows)} 行（期待 {spec['rows']}）")
        for col in spec.get("number", []):
            bad = [r[col] for r in rows if r[col] == "" or not _is_number(r[col])]
            rep.check(not bad, f"{rel}：{col} がすべて数値（空欄・非数値 {len(bad)} 件）")
        for col in spec.get("int_or_blank", []):
            bad = [r[col] for r in rows if r[col] != "" and not r[col].lstrip("-").isdigit()]
            rep.check(not bad, f"{rel}：{col} は整数か空欄")
        for col, allowed in spec.get("enum", {}).items():
            vals = {r[col] for r in rows}
            rep.check(vals <= allowed, f"{rel}：{col} の値 {sorted(vals)}")
        if "unique" in spec:
            ids = [r[spec["unique"]] for r in rows]
            rep.check(len(ids) == len(set(ids)), f"{rel}：{spec['unique']} に重複がない")
        col, unit = spec["unit"]
        rep.check({r[col] for r in rows} == {unit}, f"{rel}：単位（{col}）が「{unit}」")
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


def _is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def validate_manifest(rep):
    if not rep.check(MANIFEST.exists(), "data/real_data_manifest.json がある"):
        return
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for d in m["datasets"]:
        path = PROJECT_DIR / d["processed_path"]
        header, rows = read_rows(d["processed_path"])
        rep.check(d["processed_sha256"] == sha256_file(path), f"manifest：{d['dataset_id']} の processed_sha256 が一致")
        rep.check(d["row_count"] == len(rows) and d["column_count"] == len(header),
                  f"manifest：{d['dataset_id']} の行数・列数が一致（{len(rows)} 行 × {len(header)} 列）")
        rep.check(d["redistribution_allowed"] is True, f"manifest：{d['dataset_id']} は再配布可と確認済み")
    for d in m["not_acquired"]:
        rep.check(d["raw_sha256"] is None and d["processed_sha256"] is None
                  and not (PROJECT_DIR / d.get("processed_path", "data/__none__")).exists(),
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
    # 再現性：前処理を一時ディレクトリで実行し直す
    for script, outs in [("preprocess_f1b_time_use.py", ["f1b/time_use_small.csv"]),
                         ("preprocess_f1c_land_price.py", ["f1c/land_price_points_small.csv"]),
                         ("preprocess_f1c_price_index.py", ["f1c/housing_price_index_small.csv"])]:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "proj"
            shutil.copytree(SCRIPTS, proj / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
            (proj / "data").mkdir()
            env = dict(os.environ, F1_RAW_DIR=str(R))
            res = subprocess.run([sys.executable, str(proj / "scripts" / script)], cwd=proj / "scripts", env=env,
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
                     "preprocessing_script": d["preprocessing_script"], "preprocessing_version": PREPROCESS_VERSION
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
    a = ap.parse_args(argv)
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
