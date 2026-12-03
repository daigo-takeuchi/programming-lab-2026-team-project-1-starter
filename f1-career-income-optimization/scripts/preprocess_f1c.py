"""【教員用】F-1C：不動産情報ライブラリ「不動産取引価格情報」CSV → data/f1c/housing_prices_small.csv

**状態：実データで未検証**（2026-12-03 時点。原データは教員が Web 画面から手動で取得する必要があり、まだ取得していない）。
列名は旧「土地総合情報システム」の CSV の見出しを候補にしている。実際の CSV で見出しが違えば、**推測で埋めずに止まる**
（見出しの一覧を表示するので、CANDIDATES に追加して再実行する）。

原データの取得（教員が手動で行う。teacher_audit/f1/real_data_extension/F1C_MANUAL_DATA_DOWNLOAD_GUIDE.md）:
  https://www.reinfolib.mlit.go.jp/realEstatePrices/ の「ダウンロード」ボタンで CSV を保存し、
  <F1_RAW_DIR>/transactions/ に置く（*.csv。ZIP の場合は展開してから置く）。
  - Web 画面の内部の仕組みをスクリプトから使わない（利用約款 第6条）。API（申請・API キーが必要）も使わない。
  - 利用条件：公共データ利用規約（第1.0版）。出典「国土交通省　不動産情報ライブラリ」と、加工した旨を書く。

処理:
  - 文字コード：UTF-8（BOM 付きを含む）→ CP932 の順に試す。どちらでもなければ止める。
  - 見出しの候補から列を探す。必須の列がなければ止める。
  - 価格情報区分が「不動産取引価格情報」の行だけ（成約価格情報は別の性質のデータなので混ぜない。列がなければ全行）。
  - 種類：--types（既定「中古マンション等」「宅地(土地と建物)」）。取引時期：--since（既定 2023 年第1四半期）以降。
  - 取引価格（総額）を万円に。面積は「2000㎡以上」など数値でない値を空欄にし、`area_is_censored` に印を付ける。
  - 異常値は削除せず `price_outlier`（㎡単価が種類ごとの 0.5〜99.5 パーセンタイルの外）で印を付ける。
  - 全列が同じ行（重複）は 1 行にして件数を表示する（取引の重複かどうかは判断できないため、`duplicate_count` に残す）。
  - 家賃・通勤時間・ローン金利は**元のデータにないので作らない**。最寄駅の距離（分）は原データの値のまま（「30分～60分」等は空欄＋原文）。

使い方:
  F1_RAW_DIR=~/Programming_Lab_2026/teacher_private/f1_real_data/raw python scripts/preprocess_f1c.py [--since 2023Q1] [--types ...]
"""

import argparse
import csv
import re
import sys
from collections import Counter

from preprocess_common import RAW_DIR, write_csv

CANDIDATES = {  # 出力の列名: 原データの見出しの候補（実データで未検証）
    "property_type": ["種類", "Type"],
    "price_category": ["価格情報区分", "PriceCategory"],
    "prefecture": ["都道府県名", "Prefecture"],
    "municipality_code": ["市区町村コード", "MunicipalityCode"],
    "municipality": ["市区町村名", "Municipality"],
    "district": ["地区名", "DistrictName"],
    "nearest_station": ["最寄駅：名称", "最寄駅:名称", "NearestStation"],
    "station_minutes_raw": ["最寄駅：距離（分）", "最寄駅：距離(分)", "最寄駅:距離(分)", "TimeToNearestStation"],
    "trade_price_yen": ["取引価格（総額）", "取引価格(総額)", "TradePrice"],
    "floor_plan": ["間取り", "FloorPlan"],
    "area_raw": ["面積（㎡）", "面積(㎡)", "Area"],
    "total_floor_area_raw": ["延床面積（㎡）", "延床面積(㎡)", "TotalFloorArea"],
    "building_year_raw": ["建築年", "BuildingYear"],
    "structure": ["建物の構造", "Structure"],
    "period": ["取引時期", "取引時点", "Period"],
}
REQUIRED = ["property_type", "municipality", "trade_price_yen", "area_raw", "period"]
COLUMNS = ["record_id", "property_type", "prefecture", "municipality_code", "municipality", "district",
           "nearest_station", "station_minutes", "station_minutes_raw", "price", "area_m2", "area_is_censored",
           "total_floor_area_m2", "floor_plan", "building_year", "structure", "trade_year", "trade_quarter",
           "price_per_m2_yen", "price_outlier", "duplicate_count", "source"]
DEFAULT_TYPES = ["中古マンション等", "宅地(土地と建物)", "宅地（土地と建物）", "土地と建物"]
TRANSACTION_CATEGORY = "不動産取引価格情報"
ZEN = str.maketrans("０１２３４５６７８９", "0123456789")


def read_any(path):
    data = path.read_bytes()
    for enc in ("utf-8-sig", "cp932"):
        try:
            text = data.decode(enc)
        except UnicodeDecodeError:
            continue
        return enc, list(csv.DictReader(text.splitlines()))
    raise SystemExit(f"{path.name}：文字コードを判定できません（UTF-8・CP932 のどちらでもない）")


def find_columns(headers):
    columns = {name: next((c for c in cands if c in headers), None) for name, cands in CANDIDATES.items()}
    missing = [n for n in REQUIRED if columns[n] is None]
    if missing:
        raise SystemExit(f"必須の列 {missing} が見つかりません。原データの見出し: {headers}\n"
                         "→ 見出しを確認し、CANDIDATES に追加してから再実行してください（推測で埋めない）。")
    return columns


def parse_period(text):
    """「2024年第1四半期」→ (2024, 1)。和暦（令和6年第1四半期）にも対応。読めなければ None。"""
    t = (text or "").translate(ZEN).replace(" ", "")
    m = re.match(r"(\d{4})年第(\d)四半期", t)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.match(r"(令和|平成)(元|\d+)年第(\d)四半期", t)
    if m:
        n = 1 if m.group(2) == "元" else int(m.group(2))
        return (2018 if m.group(1) == "令和" else 1988) + n, int(m.group(3))
    return None


def parse_year(text):
    t = (text or "").translate(ZEN).strip()
    m = re.fullmatch(r"(\d{4})年?", t)
    if m:
        return int(m.group(1))
    m = re.fullmatch(r"(令和|平成|昭和)(元|\d+)年", t)
    if m:
        n = 1 if m.group(2) == "元" else int(m.group(2))
        return {"令和": 2018, "平成": 1988, "昭和": 1925}[m.group(1)] + n
    return ""                       # 「戦前」・空欄など。推測しない


def number_or_blank(text):
    t = re.sub(r"[,\s]", "", (text or "").translate(ZEN))
    return t if re.fullmatch(r"\d+(\.\d+)?", t) else ""


def percentile(values, q):
    s = sorted(values)
    return s[min(len(s) - 1, max(0, round(q * (len(s) - 1))))]


def main(argv=None):
    ap = argparse.ArgumentParser(description="不動産取引価格情報 CSV の前処理（教員用・実データで未検証）")
    ap.add_argument("--since", default="2023Q1", help="この四半期以降（例 2023Q1）")
    ap.add_argument("--types", nargs="*", default=DEFAULT_TYPES, help="残す「種類」の値")
    ap.add_argument("--output", default="f1c/housing_prices_small.csv", help="data/ からの相対パス")
    args = ap.parse_args(argv)
    m = re.fullmatch(r"(\d{4})Q([1-4])", args.since)
    if not m:
        raise SystemExit("--since は 2023Q1 の形で指定してください")
    since = (int(m.group(1)), int(m.group(2)))
    src_dir = RAW_DIR / "transactions"
    files = sorted(src_dir.glob("*.csv"))
    if not files:
        raise SystemExit(f"{src_dir}/*.csv がありません（教員が Web 画面から手動で取得する。F1C_MANUAL_DATA_DOWNLOAD_GUIDE.md）。")
    records, headers0 = [], None
    for f in files:
        enc, rows = read_any(f)
        headers = list(rows[0].keys()) if rows else []
        if headers0 is None:
            headers0 = headers
        elif headers != headers0:
            raise SystemExit(f"{f.name} の見出しが他のファイルと違います。同じ形式の CSV だけを置いてください。")
        print(f"読み込み: {f.name}（{enc}、{len(rows)} 行）")
        records.extend(rows)
    cols = find_columns(headers0)

    def get(r, k):
        return (r.get(cols[k]) or "").strip() if cols[k] else ""

    skipped, kept = Counter(), []
    for r in records:
        if cols["price_category"] and get(r, "price_category") and get(r, "price_category") != TRANSACTION_CATEGORY:
            skipped["成約価格情報など（取引価格以外）"] += 1
            continue
        if get(r, "property_type") not in args.types:
            skipped["種類が対象外"] += 1
            continue
        period = parse_period(get(r, "period"))
        if period is None:
            skipped["取引時期を読めない"] += 1
            continue
        if period < since:
            skipped["取引時期が対象より前"] += 1
            continue
        price = number_or_blank(get(r, "trade_price_yen"))
        if not price or float(price) <= 0:
            skipped["取引価格が空欄・0・数値でない"] += 1
            continue
        area = number_or_blank(get(r, "area_raw"))
        st_raw = get(r, "station_minutes_raw")
        kept.append({
            "property_type": get(r, "property_type"), "prefecture": get(r, "prefecture"),
            "municipality_code": get(r, "municipality_code"), "municipality": get(r, "municipality"),
            "district": get(r, "district"), "nearest_station": get(r, "nearest_station"),
            "station_minutes": number_or_blank(st_raw),
            "station_minutes_raw": "" if number_or_blank(st_raw) else st_raw,
            "price": round(float(price) / 10000, 1), "area_m2": area,
            "area_is_censored": 0 if area and float(area) > 0 else 1,
            "total_floor_area_m2": number_or_blank(get(r, "total_floor_area_raw")),
            "floor_plan": get(r, "floor_plan"), "building_year": parse_year(get(r, "building_year_raw")),
            "structure": get(r, "structure"), "trade_year": period[0], "trade_quarter": period[1],
            "price_per_m2_yen": round(float(price) / float(area)) if area and float(area) > 0 else "",
        })
    counts = Counter(tuple(sorted(k.items())) for k in kept)        # 全列が同じ行をまとめる
    out = []
    for key, n in counts.items():
        row = dict(key)
        row["duplicate_count"] = n
        out.append(row)
    out.sort(key=lambda o: (o["property_type"], o["municipality_code"], o["trade_year"], o["trade_quarter"], o["price"]))
    for t in {o["property_type"] for o in out}:                     # 異常値は削除せず印を付ける
        unit = [o["price_per_m2_yen"] for o in out if o["property_type"] == t and o["price_per_m2_yen"] != ""]
        lo, hi = (percentile(unit, 0.005), percentile(unit, 0.995)) if unit else (None, None)
        for o in out:
            if o["property_type"] == t:
                v = o["price_per_m2_yen"]
                o["price_outlier"] = "" if v == "" else int(v < lo or v > hi)
    for i, o in enumerate(out, start=1):
        o["record_id"] = f"T{i:06d}"
        o["source"] = "reinfolib_transaction_price"
    print(f"原データ {len(records)} 行 → 対象 {len(kept)} 行 → 重複をまとめて {len(out)} 行")
    for reason, n in skipped.most_common():
        print(f"  除外 {n} 行：{reason}")
    if not out:
        raise SystemExit("対象の行が 0 行です。--types・--since と原データの「種類」「取引時期」の値を確認してください。")
    write_csv(args.output, COLUMNS, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
