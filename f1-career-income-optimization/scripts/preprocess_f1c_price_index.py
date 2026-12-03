"""【教員用】F-1C：国土交通省「不動産価格指数（住宅）」→ data/f1c/housing_price_index_small.csv

原データ（国土交通省ウェブサイトの公式 Excel。scripts/download_datasets.py で取得）:
  f1c/residential_property_price_index.xlsx
  https://www.mlit.go.jp/totikensangyo/totikensangyo_tk5_000085.html の「最新データ」→「不動産価格指数（住宅）」

処理（docs/preprocessing_policy.md の方針）:
- 地域：全国、南関東圏、東京都（学生が住宅の地域差を比べやすい 3 つ）。系列：季節調整と原系列の両方。
- 2008 年 4 月以降だけを残す。東京都の 2008 年 3 月以前の値は、引用の際に国土交通省のほか
  （公社）東京都不動産鑑定士協会を出典として示す必要がある（原表の注）ため、教材には含めない。
- 指数（2010 年平均 = 100）とサンプル数だけを残す。前月比・前年同月比は残さない（学生が計算する）。
- 空欄は空欄のまま（0 にしない）。日付は Excel のシリアル値を「YYYY-MM」に直す。
- 最新の数か月はサンプル数が少なく、今後の公表で改定されることがある（原表の値をそのまま残す）。
- 標準ライブラリだけで動く。
"""

import datetime
import sys

from preprocess_common import require_raw, to_number, write_csv
from xlsx_reader import read_xlsx

REGIONS = [("japan", "全国", "全国Japan"), ("south_kanto", "南関東圏", "南関東圏Tokyo including"),
           ("tokyo", "東京都", "東京都Tokyo")]
ADJUSTMENTS = [("seasonally_adjusted", "季節調整", "季節調整"), ("original", "原系列", "原系列")]
SERIES = [("residential_total", 1, "住宅総合"), ("residential_land", 4, "住宅地"),
          ("detached_house", 7, "戸建住宅"), ("condominium", 10, "マンション（区分所有）")]
START_SERIAL = 39539          # 2008-04-01
EXCEL_EPOCH = datetime.date(1899, 12, 30)


def month_of(serial):
    d = EXCEL_EPOCH + datetime.timedelta(days=int(float(serial)))
    if d.day != 1:
        raise SystemExit(f"月初ではない日付: {d}")
    return f"{d.year:04d}-{d.month:02d}"


def main():
    book = read_xlsx(require_raw("f1c/residential_property_price_index.xlsx"))
    rows = []
    for region_code, region, sheet_prefix in REGIONS:
        for adj_code, adj, sheet_suffix in ADJUSTMENTS:
            sheet = book[sheet_prefix + sheet_suffix]
            header = sheet[4]
            for _, col, label in SERIES:          # 列の位置を見出しで確かめる（推測しない）
                if header[col].strip() != label:
                    raise SystemExit(f"{sheet_prefix + sheet_suffix}：列 {col} が「{label}」ではありません")
            for r in sheet[9:]:
                if not r or not r[0].strip().isdigit() or int(r[0]) < START_SERIAL:
                    continue
                row = {"month": month_of(r[0]), "region_code": region_code, "region": region,
                       "adjustment_code": adj_code, "adjustment": adj}
                for name, col, _ in SERIES:
                    v = to_number(r[col]) if col < len(r) else None
                    n = to_number(r[col + 2]) if col + 2 < len(r) else None
                    row[name] = None if v is None else round(v, 2)
                    row[name + "_samples"] = n
                row.update({"base": "2010年平均=100", "source": "mlit_residential_property_price_index"})
                rows.append(row)
    columns = (["month", "region_code", "region", "adjustment_code", "adjustment"]
               + [c for name, _, _ in SERIES for c in (name, name + "_samples")] + ["base", "source"])
    write_csv("f1c/housing_price_index_small.csv", columns, rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
