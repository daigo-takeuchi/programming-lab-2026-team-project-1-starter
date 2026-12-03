"""【教員用】公開統計の原データ（Excel）を e-Stat の公式ファイルダウンロードから取得する

- 保存先：data/raw/<テーマ>/（Git 管理外。学生に配布しない）。環境変数 F1_RAW_DIR で教員専用領域に変えられる
  （例：F1_RAW_DIR=~/Programming_Lab_2026/teacher_private/f1_real_data/raw）
- e-Stat の「ファイル」画面にあるダウンロードリンク（登録不要）と同じ URL を使う。API（要登録）は使わない。
- 取得前に HEAD でファイル容量を確かめ、1 ファイル 10MB を超えるものは取得しない（教員の承認が必要）。
- 取得後に SHA-256 と容量を data/raw/download_log.csv に記録する。既にあるファイルは取得し直さない（--force で再取得）。
- 不動産情報ライブラリの取引価格 CSV は Web 画面の操作で教員が取得する（docs/dataset_sources.md）。このスクリプトでは取得しない
  （Web 画面の内部の仕組みの解析は同サイトの利用規約 第6条で禁止。API は利用申請と API キーが必要）。
- e-Stat 以外（国土交通省ウェブサイト・国土数値情報ダウンロードサイト）の公式ファイルは、SOURCES の "url" で指定する。
- 標準ライブラリだけで動く。

使い方（f1-career-income-optimization ディレクトリで）:
    python3 scripts/download_datasets.py            # すべて取得
    python3 scripts/download_datasets.py --list     # 取得対象の一覧だけ表示
"""

import argparse
import csv
import datetime
import hashlib
import os
import sys
import urllib.request
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = Path(os.path.expanduser(os.environ.get("F1_RAW_DIR", str(PROJECT_DIR / "data" / "raw"))))
MAX_BYTES = 10 * 1024 * 1024
DOWNLOAD_URL = "https://www.e-stat.go.jp/stat-search/file-download?statInfId={id}&fileKind={kind}"
USER_AGENT = "educational-material-preparation (python urllib)"

SOURCES = [
    {"theme": "f1a", "file": "wage_census_2025_education_age.xlsx", "stat_inf_id": "000040420843", "kind": 4,
     "survey": "賃金構造基本統計調査（令和7年）", "agency": "厚生労働省",
     "table": "一般労働者 産業大分類：学歴、年齢階級別きまって支給する現金給与額、所定内給与額及び年間賞与その他特別給与額（産業計・産業別）"},
    {"theme": "f1b", "file": "family_income_expenditure_2025_age.xlsx", "stat_inf_id": "000040409533", "kind": 0,
     "survey": "家計調査（家計収支編）2025年", "agency": "総務省統計局",
     "table": "二人以上の世帯 詳細結果表 年次：世帯主の年齢階級別 二人以上の世帯・勤労者世帯・無職世帯"},
    {"theme": "f1d", "file": "household_assets_2024_age.xlsx", "stat_inf_id": "000040488257", "kind": 0,
     "survey": "全国家計構造調査（令和6年）", "agency": "総務省統計局",
     "table": "表番号4-4 世帯の種類，世帯区分，世帯主の性別，世帯主の年齢階級，資産・負債の種類別1世帯当たり資産現在高・負債現在高－全国"},
    {"theme": "f1d", "file": "learning_cost_2023_school_type.xlsx", "stat_inf_id": "000040233659", "kind": 0,
     "survey": "子供の学習費調査（令和5年度）", "agency": "文部科学省",
     "table": "1 学校種別の学習費"},
    # ---- リアルデータ拡充（2026-12-03 追加。F-1B 生活時間・F-1C 住宅価格）----
    {"theme": "f1b", "file": "time_use_2021_husband_with_children.xlsx", "stat_inf_id": "000032262877", "kind": 0,
     "survey": "社会生活基本調査（令和3年）", "agency": "総務省統計局",
     "table": "第12-1表 共働きか否か，末子の年齢，行動の種類別総平均時間－週全体，子供がいる世帯の夫（夫婦と子供の世帯）"},
    {"theme": "f1b", "file": "time_use_2021_wife_with_children.xlsx", "stat_inf_id": "000032262878", "kind": 0,
     "survey": "社会生活基本調査（令和3年）", "agency": "総務省統計局",
     "table": "第12-2表 共働きか否か，末子の年齢，行動の種類別総平均時間－週全体，子供がいる世帯の妻（夫婦と子供の世帯）"},
    {"theme": "f1c", "file": "residential_property_price_index.xlsx",
     "url": "https://www.mlit.go.jp/totikensangyo/content/001473668.xlsx",
     "survey": "不動産価格指数（住宅）", "agency": "国土交通省",
     "table": "不動産価格指数（住宅）最新データ（全国・地方・都市圏・都府県別、季節調整・原系列、月次）"},
    {"theme": "f1c", "file": "L01-25_13_GML.zip",
     "url": "https://nlftp.mlit.go.jp/ksj/gml/data/L01/L01-25/L01-25_13_GML.zip",
     "survey": "国土数値情報（地価公示）令和7年", "agency": "国土交通省",
     "table": "地価公示 東京都（GeoJSON・Shapefile・GML。2019 年以降 CC BY 4.0）"},
    {"theme": "f1c", "file": "AdminiBoundary_CD.xlsx",
     "url": "https://nlftp.mlit.go.jp/ksj/gml/codelist/AdminiBoundary_CD.xlsx",
     "survey": "国土数値情報 コードリスト", "agency": "国土交通省",
     "table": "行政区域コード（令和6年1月1日現在）"},
    {"theme": "f1c", "file": "housing_land_survey_2023_rent_by_floor_area.xlsx", "stat_inf_id": "000040210078", "kind": 0,
     "survey": "住宅・土地統計調査（令和5年）", "agency": "総務省統計局",
     "table": "第130表 住宅の建て方(5区分)、延べ面積(6区分)別住宅の１か月当たり家賃(19区分)別民営借家(専用住宅)数及び１か月当たり家賃－全国、都道府県、市区"},
]


def url_of(src):
    if "url" in src:
        return src["url"]
    return DOWNLOAD_URL.format(id=src["stat_inf_id"], kind=src["kind"])


def request(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(req, timeout=60)


def download(src, force=False):
    path = RAW_DIR / src["theme"] / src["file"]
    if path.exists() and not force:
        print(f"取得済み: {src['theme']}/{src['file']}")
        return path
    with request(url_of(src), "HEAD") as r:
        size = int(r.headers.get("Content-Length", "0"))
    if size > MAX_BYTES:
        raise SystemExit(f"{src['file']} は {size:,} バイトで 10MB を超えます。教員の承認を得てから取得してください。")
    with request(url_of(src)) as r:
        data = r.read()
    if len(data) > MAX_BYTES or not data.startswith(b"PK"):
        raise SystemExit(f"{src['file']}：Excel（xlsx）・ZIP ではない応答です（{len(data):,} バイト）。")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    log = RAW_DIR / "download_log.csv"
    new = not log.exists()
    with open(log, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["file", "url", "bytes", "sha256", "downloaded_at", "survey", "table"])
        w.writerow([f"{src['theme']}/{src['file']}", url_of(src), len(data), hashlib.sha256(data).hexdigest(),
                    datetime.datetime.now().isoformat(timespec="seconds"), src["survey"], src["table"]])
    print(f"取得: {src['theme']}/{src['file']}（{len(data):,} バイト）")
    return path


def main():
    parser = argparse.ArgumentParser(description="公開統計の原データの取得（e-Stat）")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    for src in SOURCES:
        if args.list:
            print(src["theme"], src["file"], url_of(src), src["survey"], src["table"], sep="\n  ")
        else:
            download(src, args.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
