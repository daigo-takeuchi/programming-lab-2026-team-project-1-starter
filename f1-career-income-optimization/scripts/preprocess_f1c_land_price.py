"""【教員用】F-1C：国土数値情報（地価公示）令和7年・東京都 → data/f1c/land_price_points_small.csv

原データ（国土数値情報ダウンロードサイトの公式 ZIP。scripts/download_datasets.py で取得）:
  f1c/L01-25_13_GML.zip（L01-25_13.geojson を ZIP から直接読む。展開したファイルは保存しない）
  製品仕様：国土数値情報（地価公示）製品仕様書 第3.3版。使用許諾条件：2019 年以降はオープンデータ（CC BY 4.0）

地域の選び方：東京都（学生が地名・駅名から現実と対応づけやすく、1 都県で住宅地の標準地が約 1,700 地点あり、
二分探索・ソートの比較に十分な件数がある）。他の県を使う場合は --pref で 2 桁の都道府県コードを指定する。

処理（docs/preprocessing_policy.md の方針）:
- 用途区分（L01_002）が「000 住宅地」の標準地だけを残す（商業地・工業地・林地は除く）。
- 価格は原表の単位のまま「円／㎡」（1 ㎡あたりの土地の価格。**建物の価格を含まない**。取引価格でもない）。
- 対前年変動率（L01_009）：選定状況（L01_010）が「4 新設・選定替え」の地点は前年の価格がないので空欄（0 にしない）。
- 過去の公示価格（L01_063〜）の「0」は「選定対象年ではない」の意味なので空欄にする。2020 年・2015 年の価格を残す。
- 住所の地番（L01_025 の町名以降）・座標は残さない（演習に不要。座標は地理院タイル等を使って取得されたもの）。
  市区町村名は、国土数値情報の公式コード表「行政区域コード」（f1c/AdminiBoundary_CD.xlsx、令和6年1月1日現在）で
  行政区域コード（L01_001）から引く（住所の文字列から推測しない。表にないコードがあれば止める）。
- 標準ライブラリだけで動く。
"""

import argparse
import json
import sys
import zipfile

from preprocess_common import require_raw, write_csv
from xlsx_reader import read_xlsx

YEAR = 2025
RESIDENTIAL = "000"
CONTINUED_STATUS = {1, 2}            # 1 継続、2 標準地番号変更（どちらも前年の価格がある）
PAST = {2020: "L01_099", 2015: "L01_094"}   # 属性名の後ろ 3 桁 + 1921 = 西暦（製品仕様書）


def municipality_names():
    """行政区域コード（5 桁）→ 市区町村名（漢字）。国土数値情報の公式コード表から作る"""
    sheet = read_xlsx(require_raw("f1c/AdminiBoundary_CD.xlsx"))["行政区域コード"]
    names = {}
    for r in sheet:
        if len(r) >= 3 and len(r[0]) == 5 and r[0].isdigit() and r[2].strip():
            names[r[0]] = r[2].strip()
    return names


def blank_zero(value):
    return None if value in (0, None) else value


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--pref", default="13", help="都道府県コード（2 桁）。既定は 13（東京都）")
    args = parser.parse_args(argv)
    yy = str(YEAR)[2:]
    zpath = require_raw(f"f1c/L01-{yy}_{args.pref}_GML.zip")
    with zipfile.ZipFile(zpath) as z:
        name = next(n for n in z.namelist() if n.endswith(".geojson"))
        features = json.loads(z.read(name).decode("utf-8"))["features"]
    names = municipality_names()
    rows, skipped = [], 0
    for f in features:
        p = f["properties"]
        if p["L01_002"] != RESIDENTIAL:
            continue
        if p["L01_007"] != YEAR or not isinstance(p["L01_008"], int) or p["L01_008"] <= 0:
            skipped += 1
            continue
        if p["L01_001"] not in names:
            raise SystemExit(f"行政区域コード {p['L01_001']} がコード表にありません")
        rows.append({
            "point_id": f"{p['L01_001']}-{p['L01_002']}-{p['L01_003']}",
            "survey_year": YEAR,
            "municipality_code": p["L01_001"],
            "municipality": names[p["L01_001"]],
            "price_per_m2": p["L01_008"],
            "change_rate_pct": p["L01_009"] if p["L01_010"] in CONTINUED_STATUS else None,
            "selection_status": p["L01_010"],
            "land_area_m2": blank_zero(p["L01_027"]),
            "current_use": p["L01_028"],
            "nearest_station": p["L01_048"] if p["L01_048"] not in ("_", "") else None,
            "station_distance_m": p["L01_050"] if isinstance(p["L01_050"], int) and p["L01_050"] > 0 else None,
            "building_coverage_pct": blank_zero(p["L01_057"]),
            "floor_area_ratio_pct": blank_zero(p["L01_058"]),
            "price_per_m2_2020": blank_zero(p[PAST[2020]]),
            "price_per_m2_2015": blank_zero(p[PAST[2015]]),
            "unit": "円／㎡",
            "source": "ksj_land_price_l01_2025",
        })
    rows.sort(key=lambda r: r["point_id"])
    print(f"住宅地 {len(rows)} 地点（除外 {skipped} 件）")
    write_csv("f1c/land_price_points_small.csv", list(rows[0].keys()), rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
