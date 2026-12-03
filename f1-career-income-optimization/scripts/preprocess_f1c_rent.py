"""【教員用】F-1C：住宅・土地統計調査（令和5年）第130表 → data/f1c/rent_by_floor_area_small.csv

原データ：e-Stat statInfId=000040210078（download_datasets.py で取得。F1_RAW_DIR で場所を変更可）
  第130表 住宅の建て方(5区分)、延べ面積(6区分)別住宅の１か月当たり家賃(19区分)別民営借家(専用住宅)数及び１か月当たり家賃
  －全国、都道府県、市区（調査時点 2023 年 10 月 1 日）

処理:
  - 地域：全国、埼玉県・千葉県・東京都・神奈川県、東京都の特別区部・区・市、他の 3 県の政令指定都市（市全体）
  - region_level：national 全国、prefecture 都道府県、major_city 21 大都市（特別区部を含む）、ward 区、city 市
  - 残す値：民営借家（専用住宅）数（戸）、家賃不詳の数（戸）、1 か月当たり家賃（円。家賃 0 円を含む／含まない）
  - 家賃の階級別の戸数（19 区分）は含めない（平均の算出に使われた分布は原表を参照）
  - 原表の「-」（該当なし・秘匿を含む）は空欄。0 にしない。家賃は**共益費・管理費を含まない**
  - 延べ面積の階級の下限・上限（㎡）を別の列にする（上限なしは空欄）
"""

import re
import sys

from preprocess_common import require_raw, write_csv
from xlsx_reader import read_xlsx

RAW = "f1c/housing_land_survey_2023_rent_by_floor_area.xlsx"
OUT = "f1c/rent_by_floor_area_small.csv"
PREFS = {"11000", "12000", "13000", "14000"}
CITIES = {"11100", "12100", "14100", "14130", "14150"}      # さいたま市・千葉市・横浜市・川崎市・相模原市（市全体）
BUILDING = {"0": "total", "1": "detached", "2": "row_house", "3": "apartment_wooden", "4": "apartment_non_wooden",
            "5": "other"}
AREA_RANGE = {"0": ("", ""), "1": ("", "29"), "2": ("30", "49"), "3": ("50", "69"), "4": ("70", "99"),
              "5": ("100", "149"), "6": ("150", "")}
COLUMNS = ["region_code", "region", "region_level", "building_type_code", "building_type", "floor_area_code",
           "floor_area_class", "floor_area_min_m2", "floor_area_max_m2", "rental_units", "rent_unknown_units",
           "avg_rent_yen_incl_zero", "avg_rent_yen_excl_zero", "unit", "survey_year", "source"]
LEVEL = {"1": "major_city", "0": "ward", "2": "city"}   # 原表の地域識別コード：a 全国・都道府県、1 21 大都市、0 区、2 市（町村は表にない）


def level_of(flag, code):
    if flag == "a":
        return "national" if code == "00000" else "prefecture"
    if flag not in LEVEL:
        raise SystemExit(f"想定外の地域識別コード：{flag!r}")
    return LEVEL[flag]


def keep(code):
    if code == "00000" or code in PREFS or code in CITIES:
        return True
    return code.startswith("13") and code not in PREFS            # 東京都の特別区部・区・市町村


def split(label):
    m = re.fullmatch(r"(\w+?)_(.+)", label.strip())
    if not m:
        raise SystemExit(f"想定外の区分ラベル：{label!r}")
    return m.group(1), m.group(2).replace("　", " ")


def num(v):
    v = (v or "").strip()
    if v in ("-", ""):
        return ""
    if not re.fullmatch(r"\d+", v):
        raise SystemExit(f"想定外の値：{v!r}")
    return v


def main():
    rows = read_xlsx(require_raw(RAW))["e130"]
    head = rows[6]
    expected = {4: "00_総数", 24: "99_不詳", 25: "1_家賃０円を含む", 26: "2_家賃０円を含まない"}
    for col, name in expected.items():
        if head[col] != name:
            raise SystemExit(f"見出しが想定と違います（列 {col}：{head[col]!r}）")
    if rows[7][25] != "円" or rows[7][4] != "戸":
        raise SystemExit("単位の行が想定と違います")
    out = []
    for r in rows[9:]:
        if len(r) < 27 or not r[1]:
            continue
        code, region = split(r[1])
        if not keep(code):
            continue
        bcode, bname = split(r[2])
        acode, aname = split(r[3])
        if bcode not in BUILDING or acode not in AREA_RANGE:
            raise SystemExit(f"想定外の区分：{r[2]!r} {r[3]!r}")
        lo, hi = AREA_RANGE[acode]
        out.append({"region_code": code, "region": region, "region_level": level_of(r[0], code),
                    "building_type_code": BUILDING[bcode], "building_type": bname,
                    "floor_area_code": acode, "floor_area_class": aname.replace("ｍ2", "㎡"),
                    "floor_area_min_m2": lo, "floor_area_max_m2": hi,
                    "rental_units": num(r[4]), "rent_unknown_units": num(r[24]),
                    "avg_rent_yen_incl_zero": num(r[25]), "avg_rent_yen_excl_zero": num(r[26]),
                    "unit": "戸・円／月（共益費・管理費を含まない）", "survey_year": 2023,
                    "source": "housing_land_survey_2023_table130"})
    write_csv(OUT, COLUMNS, out)
    print(f"{OUT}: {len(out)} 行（地域 {len({o['region_code'] for o in out})}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
