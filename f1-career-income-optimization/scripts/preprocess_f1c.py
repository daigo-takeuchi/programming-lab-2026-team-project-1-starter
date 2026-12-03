"""【教員用】F-1C：不動産情報ライブラリ「不動産取引価格情報」CSV → 学生配布用の 2 つの CSV

**状態：実データで検証済み**（2026-12-03。教員が Web 画面から手動で取得した 1 都 3 県・2025 年第3〜4四半期の
「中古マンション等」「土地建物」の CSV 8 個、計 35,818 行。結果は teacher_audit/f1/real_data_extension/
final_f1_real_data_release_audit_report.md）。

原データの取得（教員が手動で行う。teacher_audit/f1/real_data_extension/F1C_MANUAL_DATA_DOWNLOAD_GUIDE.md）:
  https://www.reinfolib.mlit.go.jp/realEstatePrices/ の「ダウンロード」ボタンで CSV を保存し、
  <F1_RAW_DIR>/transactions/ に置く（*.csv）。
  - Web 画面の内部の仕組みをスクリプトから使わない（利用約款 第6条）。API（申請・API キーが必要）も使わない。
  - 利用条件：公共データ利用規約（第1.0版）。出典「出典：国土交通省　不動産情報ライブラリ」と、加工した旨を書く。

実データで分かったこと（この処理の前提）:
  - 文字コードは CP932。「中古マンション等」（21 列）と「土地建物」（26 列。東京都は「坪単価」「取引価格（㎡単価）」を含む 28 列）で
    見出しが違う → **ファイルごとに**列を探す。
  - 「土地建物」のファイルに「宅地(土地)」（土地だけの取引）が含まれることがある → 種類で除く。
  - 「面積（㎡）」の意味は種類で違う：中古マンション等は住戸の面積、宅地(土地と建物)は**土地**の面積（建物の床面積は「延床面積（㎡）」）。
    → 混ぜずに `floor_area`（中古マンション等＝面積、土地と建物＝延床面積）と `land_area`（土地と建物だけ）に分ける。
    （公式の「制度と用語」の項目の説明と照合済み、2026-12-03：専有部分の床面積・土地の実測／公簿面積・建物の延床面積）
  - 範囲・打ち切りの表記：面積「2,000㎡以上」、延床面積「10㎡未満」、最寄駅「30分～60分」「1H～1H30」「2H～」→ 数値にしない（空欄＋原文）。

出力:
  1. 全件（教員用、Git 管理外）：<F1_RAW_DIR>/../processed/housing_transactions_full.csv
     対象の種類・時期の全行と、学生用に残すかどうか（`student_include`・`exclude_reason`）。
  2. Real-Extended（学生配布）：data/f1c/housing_prices_extended.csv … 下の規則で残した全行。データ規模による性能の比較用。
  3. Real-Small（学生配布）：data/f1c/housing_prices_small.csv … Extended から層別無作為抽出（シード固定、比例配分）。
     挿入ソートなど O(N²) の学生の関数でも数秒で動く規模。

学生用に残す規則（事前に決めた規則だけで選ぶ。結果を見て行を選ばない）:
  - 価格情報区分＝不動産取引価格情報、種類＝中古マンション等・宅地(土地と建物)、取引時期 ≥ --since、取引価格が正の数値
  - 取引の事情等が空欄か「私道を含む取引」だけ（調停・競売等、関係者間取引、隣地の購入、瑕疵有りの可能性、その他事情有りは除く）
  - 今後の利用目的が「住宅」か空欄（事務所・店舗・倉庫・工場・その他は除く）
  - `floor_area` が数値（空欄・範囲表記は除く）
  - 取引価格（総額、円）は万円に直す（1 万円未満の端数も丸めない）。異常値は削除せず `price_outlier`（床面積 1 ㎡あたりの価格が種類ごとの 0.5〜99.5 パーセンタイルの外）で印を付ける
  - 全列が同じ行は 1 行にまとめ、件数を `duplicate_count` に残す（別の取引か重複かは判断できない）
  - 家賃・通勤時間・ローン金利は**元のデータにないので作らない**。最寄駅の距離（分）は駅までの時間で、通勤時間ではない。

使い方:
  F1_RAW_DIR=~/Programming_Lab_2026/teacher_private/f1_real_data/raw python scripts/preprocess_f1c.py [--since 2025Q3]
  F1_RAW_DIR=... python scripts/preprocess_f1c.py --check      # 原本から作り直して、今の出力とバイト単位で一致するか確かめる
"""

import argparse
import csv
import hashlib
import io
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from preprocess_common import DATA_DIR, RAW_DIR

CANDIDATES = {  # 出力の列名: 原データの見出しの候補（不動産情報ライブラリの CSV で確認済みのものを先に書く）
    "property_type": ["種類", "Type"],
    "price_category": ["価格情報区分", "PriceCategory"],
    "region_type": ["地域", "Region"],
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
    "future_use": ["今後の利用目的", "Purpose"],
    "renovation": ["改装", "Renovation"],
    "circumstances": ["取引の事情等", "Remarks"],
    "period": ["取引時期", "取引時点", "Period"],
}
REQUIRED = ["property_type", "municipality", "trade_price_yen", "area_raw", "period"]
TRANSACTION_CATEGORY = "不動産取引価格情報"
CONDO, HOUSE = "中古マンション等", "宅地(土地と建物)"
TYPE_CODE = {CONDO: "condo", HOUSE: "house_with_land"}
DEFAULT_TYPES = [CONDO, HOUSE]
OK_CIRCUMSTANCES = {"", "私道を含む取引"}
OK_FUTURE_USE = {"", "住宅"}
SOURCE = "reinfolib_transaction_price"
DEFAULT_SEED = 20260101
DEFAULT_SAMPLE = 2000
PROCESSED_DIR = RAW_DIR.parent / "processed"

STUDENT_COLUMNS = [
    "record_id", "property_type", "property_type_code", "prefecture", "municipality_code", "municipality", "district",
    "nearest_station", "station_minutes", "station_minutes_raw", "price", "floor_area", "floor_area_basis",
    "land_area", "land_area_is_censored", "floor_plan", "building_year", "structure", "renovation", "period",
    "trade_year", "trade_quarter", "price_per_floor_m2_yen", "price_outlier", "duplicate_count", "source"]
FULL_COLUMNS = [
    "property_type", "price_category", "region_type", "prefecture", "municipality_code", "municipality", "district",
    "nearest_station", "station_minutes", "station_minutes_raw", "price", "area_raw", "total_floor_area_raw",
    "floor_area", "land_area", "floor_plan", "building_year", "structure", "future_use", "renovation",
    "circumstances", "period", "source_file", "student_include", "exclude_reason"]
ZEN = str.maketrans("０１２３４５６７８９", "0123456789")


def read_any(path):
    data = path.read_bytes()
    for enc in ("utf-8-sig", "cp932"):
        try:
            text = data.decode(enc)
        except UnicodeDecodeError:
            continue
        return enc, list(csv.DictReader(io.StringIO(text, newline="")))
    raise SystemExit(f"{path.name}：文字コードを判定できません（UTF-8・CP932 のどちらでもない）")


def find_columns(headers, name=""):
    columns = {key: next((c for c in cands if c in headers), None) for key, cands in CANDIDATES.items()}
    missing = [n for n in REQUIRED if columns[n] is None]
    if missing:
        raise SystemExit(f"{name}：必須の列 {missing} が見つかりません。原データの見出し: {headers}\n"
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
    """数値ならその文字列（桁区切りを除く）。「2,000㎡以上」「30分～60分」などの範囲・打ち切りは空欄"""
    t = re.sub(r"[,\s]", "", (text or "").translate(ZEN))
    return t if re.fullmatch(r"\d+(\.\d+)?", t) else ""


def percentile(values, q):
    s = sorted(values)
    return s[min(len(s) - 1, max(0, round(q * (len(s) - 1))))]


def fmt(v):
    if v is None or v == "":
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def to_csv_bytes(columns, rows):
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for r in rows:
        w.writerow([fmt(r[c]) for c in columns])
    return buf.getvalue().encode("utf-8")


def load_raw(src_dir, since, types):
    files = sorted(src_dir.glob("*.csv"))
    if not files:
        raise SystemExit(f"{src_dir}/*.csv がありません（教員が Web 画面から手動で取得する。F1C_MANUAL_DATA_DOWNLOAD_GUIDE.md）。")
    full, skipped, inputs = [], Counter(), []
    for f in files:
        enc, rows = read_any(f)
        headers = list(rows[0].keys()) if rows else []
        cols = find_columns(headers, f.name)
        inputs.append({"file": f.name, "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
                       "encoding": enc, "rows": len(rows), "columns": len(headers)})
        print(f"読み込み: {f.name}（{enc}、{len(rows)} 行、{len(headers)} 列）")

        def get(r, k):
            return (r.get(cols[k]) or "").strip() if cols[k] else ""

        for r in rows:
            category = get(r, "price_category")
            if cols["price_category"] and category and category != TRANSACTION_CATEGORY:
                skipped["成約価格情報など（取引価格以外）"] += 1
                continue
            ptype = get(r, "property_type")
            if ptype not in types:
                skipped[f"種類が対象外（{ptype}）"] += 1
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
            area_raw, tfa_raw = get(r, "area_raw"), get(r, "total_floor_area_raw")
            if ptype == HOUSE:          # 面積＝土地、延床面積＝建物の床
                floor_area, land_area = number_or_blank(tfa_raw), number_or_blank(area_raw)
            else:                       # 中古マンション等：面積＝住戸の面積。土地の面積はない
                floor_area, land_area = number_or_blank(area_raw), ""
            st_raw = get(r, "station_minutes_raw")
            circumstances, future_use = get(r, "circumstances"), get(r, "future_use")
            reasons = []
            if circumstances not in OK_CIRCUMSTANCES:
                reasons.append("取引の事情等あり")
            if future_use not in OK_FUTURE_USE:
                reasons.append("今後の利用目的が住宅以外")
            if not floor_area or float(floor_area) <= 0:
                reasons.append("床面積が空欄・範囲表記")
            full.append({
                "property_type": ptype, "price_category": category, "region_type": get(r, "region_type"),
                "prefecture": get(r, "prefecture"), "municipality_code": get(r, "municipality_code"),
                "municipality": get(r, "municipality"), "district": get(r, "district"),
                "nearest_station": get(r, "nearest_station"),
                "station_minutes": number_or_blank(st_raw), "station_minutes_raw": "" if number_or_blank(st_raw) else st_raw,
                "price": int(price) / 10000 if price.isdigit() else float(price) / 10000,   # 円 → 万円（丸めない）
                "price_yen": int(float(price)),
                "area_raw": area_raw, "total_floor_area_raw": tfa_raw,
                "floor_area": floor_area, "land_area": land_area,
                "land_area_is_censored": "" if ptype != HOUSE else int(not land_area),
                "floor_area_basis": "延床面積" if ptype == HOUSE else "面積（住戸）",
                "floor_plan": get(r, "floor_plan"), "building_year": parse_year(get(r, "building_year_raw")),
                "structure": get(r, "structure"), "future_use": future_use, "renovation": get(r, "renovation"),
                "circumstances": circumstances, "period": f"{period[0]}Q{period[1]}",
                "trade_year": period[0], "trade_quarter": period[1], "source_file": f.name,
                "student_include": int(not reasons), "exclude_reason": "・".join(reasons),
            })
    return full, skipped, inputs


def build_extended(full):
    keys = [c for c in STUDENT_COLUMNS if c not in ("record_id", "price_per_floor_m2_yen", "price_outlier",
                                                      "duplicate_count", "source", "property_type_code")] + ["price_yen"]
    counts = Counter(tuple(r[k] for k in keys) for r in full if r["student_include"])
    out = []
    for key, n in counts.items():
        row = dict(zip(keys, key))
        row["property_type_code"] = TYPE_CODE[row["property_type"]]
        row["duplicate_count"] = n
        row["price_per_floor_m2_yen"] = round(row["price_yen"] / float(row["floor_area"]))
        row["source"] = SOURCE
        out.append(row)
    out.sort(key=lambda o: (o["property_type_code"], o["municipality_code"], o["trade_year"], o["trade_quarter"],
                            o["price"], tuple(fmt(o[k]) for k in keys)))
    for t in sorted({o["property_type_code"] for o in out}):         # 異常値は削除せず印を付ける
        unit = [o["price_per_floor_m2_yen"] for o in out if o["property_type_code"] == t]
        lo, hi = percentile(unit, 0.005), percentile(unit, 0.995)
        for o in out:
            if o["property_type_code"] == t:
                o["price_outlier"] = int(o["price_per_floor_m2_yen"] < lo or o["price_per_floor_m2_yen"] > hi)
    for i, o in enumerate(out, start=1):
        o["record_id"] = f"T{i:06d}"
    return out


def stratified_sample(rows, size, seed):
    """層（都県 × 種類 × 四半期）ごとに比例配分（最大剰余法）し、各層から無作為に抽出する。record_id の順で返す"""
    strata = {}
    for r in rows:
        strata.setdefault((r["prefecture"], r["property_type_code"], r["period"]), []).append(r)
    total = len(rows)
    size = min(size, total)
    quota = {k: size * len(v) / total for k, v in strata.items()}
    alloc = {k: int(q) for k, q in quota.items()}
    rest = size - sum(alloc.values())
    for k in sorted(strata, key=lambda k: (-(quota[k] - alloc[k]), k))[:rest]:
        alloc[k] += 1
    rng = random.Random(seed)
    picked = []
    for k in sorted(strata):
        picked.extend(rng.sample(strata[k], alloc[k]))
    picked.sort(key=lambda r: r["record_id"])
    plan = [{"prefecture": k[0], "property_type_code": k[1], "period": k[2], "population": len(strata[k]),
             "sample": alloc[k]} for k in sorted(strata)]
    return picked, plan


def main(argv=None):
    ap = argparse.ArgumentParser(description="不動産取引価格情報 CSV の前処理（教員用）")
    ap.add_argument("--since", default="2023Q1", help="この四半期以降（例 2023Q1）")
    ap.add_argument("--types", nargs="*", default=DEFAULT_TYPES, help="残す「種類」の値")
    ap.add_argument("--output", default=str(DATA_DIR / "f1c" / "housing_prices_small.csv"), help="Real-Small の出力先")
    ap.add_argument("--extended-output", default=str(DATA_DIR / "f1c" / "housing_prices_extended.csv"))
    ap.add_argument("--full-output", default=str(PROCESSED_DIR / "housing_transactions_full.csv"),
                    help="全件（教員用、配布しない）の出力先")
    ap.add_argument("--report", default=None, help="入力の記録・件数・抽出の計画を JSON で書く場所（任意）")
    ap.add_argument("--sample-size", type=int, default=DEFAULT_SAMPLE)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--check", action="store_true", help="書き出さずに、今のファイルと一致するかだけ確かめる")
    args = ap.parse_args(argv)
    m = re.fullmatch(r"(\d{4})Q([1-4])", args.since)
    if not m:
        raise SystemExit("--since は 2023Q1 の形で指定してください")
    since = (int(m.group(1)), int(m.group(2)))

    full, skipped, inputs = load_raw(RAW_DIR / "transactions", since, set(args.types))
    if not any(r["student_include"] for r in full):
        raise SystemExit("対象の行が 0 行です。--types・--since と原データの「種類」「取引時期」の値を確認してください。")
    extended = build_extended(full)
    small, plan = stratified_sample(extended, args.sample_size, args.seed)
    n_raw = sum(i["rows"] for i in inputs)
    n_rule = sum(r["student_include"] for r in full)
    excluded = Counter(r["exclude_reason"] for r in full if not r["student_include"])
    print(f"原データ {n_raw} 行 → 対象の種類・時期 {len(full)} 行 → 学生用の規則 {n_rule} 行"
          f" → 重複をまとめて Extended {len(extended)} 行 → Small {len(small)} 行（seed {args.seed}）")
    for reason, n in sorted(skipped.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  除外 {n} 行：{reason}")
    for reason, n in sorted(excluded.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  学生用から除外 {n} 行：{reason}")

    outputs = {Path(args.output): to_csv_bytes(STUDENT_COLUMNS, small),
               Path(args.extended_output): to_csv_bytes(STUDENT_COLUMNS, extended),
               Path(args.full_output): to_csv_bytes(FULL_COLUMNS, full)}
    report = {"inputs": inputs, "since": args.since, "types": sorted(args.types), "seed": args.seed,
              "sample_size": args.sample_size, "raw_rows": n_raw, "target_rows": len(full),
              "student_rule_rows": n_rule, "extended_rows": len(extended), "small_rows": len(small),
              "skipped": dict(sorted(skipped.items())), "student_excluded": dict(sorted(excluded.items())),
              "sampling_plan": plan,
              "outputs": {p.name: {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for p, b in outputs.items()}}
    if args.check:
        bad = [p for p, b in outputs.items() if not p.exists() or p.read_bytes() != b]
        for p, b in outputs.items():
            print(f"{'一致' if p not in bad else '不一致'}: {p.name}（{len(b):,} バイト、{hashlib.sha256(b).hexdigest()}）")
        return 1 if bad else 0
    for p, b in outputs.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
        print(f"作成: {p}（{len(b):,} バイト）")
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"記録: {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
