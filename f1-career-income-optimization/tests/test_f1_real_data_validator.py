"""リアルデータの validator（scripts/validate_real_data.py）が異常な入力で失敗することのテスト

data/ を一時フォルダにコピーし、1 か所だけ壊して --base-dir で検証する。原データは使わない。
実行：<python> -m unittest tests.test_f1_real_data_validator（f1-career-income-optimization ディレクトリで）
"""

import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "scripts" / "validate_real_data.py"


def run_validator(base):
    res = subprocess.run([sys.executable, str(SCRIPT), "--base-dir", str(base)], capture_output=True, text=True)
    return res.returncode, res.stdout


class ValidatorRejectsBadData(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        shutil.copytree(PROJECT_DIR / "data", self.base / "data",
                        ignore=shutil.ignore_patterns("raw", "__pycache__"))

    def tearDown(self):
        self.tmp.cleanup()

    def edit(self, rel, row_index, column, value):
        """rel の row_index 行目（0 始まり、見出しを除く）の column を value にする"""
        path = self.base / "data" / rel
        with open(path, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            header, rows = reader.fieldnames, list(reader)
        rows[row_index][column] = value
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, header, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        return rows

    def assert_rejected(self, expected_fragment):
        code, out = run_validator(self.base)
        self.assertEqual(code, 1, out[-2000:])
        ng = [ln for ln in out.splitlines() if ln.startswith("[NG]")]
        self.assertTrue(any(expected_fragment in ln for ln in ng), "\n".join(ng))

    def test_unmodified_copy_passes(self):
        code, out = run_validator(self.base)
        self.assertEqual(code, 0, out[-2000:])
        self.assertIn("[NG] 0 件", out)

    def test_negative_land_price(self):
        self.edit("f1c/land_price_points_small.csv", 0, "price_per_m2", "-500000")
        self.assert_rejected("price_per_m2 が範囲内")

    def test_zero_land_price(self):
        self.edit("f1c/land_price_points_small.csv", 5, "price_per_m2", "0")
        self.assert_rejected("price_per_m2 が範囲内")

    def test_negative_change_rate_is_allowed_but_absurd_rate_is_not(self):
        self.edit("f1c/land_price_points_small.csv", 0, "change_rate_pct", "-150")
        self.assert_rejected("change_rate_pct が範囲内")

    def test_nan_index(self):
        self.edit("f1c/housing_price_index_small.csv", 3, "condominium", "nan")
        self.assert_rejected("condominium がすべて有限の数値")

    def test_infinite_index(self):
        self.edit("f1c/housing_price_index_small.csv", 3, "residential_total", "inf")
        self.assert_rejected("residential_total がすべて有限の数値")

    def test_zero_index(self):
        self.edit("f1c/housing_price_index_small.csv", 10, "detached_house", "0")
        self.assert_rejected("detached_house が範囲内")

    def test_bad_month_format(self):
        self.edit("f1c/housing_price_index_small.csv", 0, "month", "2008/04")
        self.assert_rejected("month が YYYY-MM の形式")

    def test_duplicate_month_key(self):
        rows = self.edit("f1c/housing_price_index_small.csv", 1, "month", "2008-04")
        self.assertEqual(rows[0]["region_code"], rows[1]["region_code"])
        self.assert_rejected("重複がない")

    def test_time_over_one_day(self):
        self.edit("f1b/time_use_small.csv", 0, "childcare", "1500")
        self.assert_rejected("childcare が範囲内")

    def test_negative_time(self):
        self.edit("f1b/time_use_small.csv", 2, "housework", "-5")
        self.assert_rejected("housework が範囲内")

    def test_blank_time_replaced_by_zero_is_not_flagged_but_new_blank_is(self):
        self.edit("f1b/time_use_small.csv", 4, "work", "")
        self.assert_rejected("work がすべて有限の数値")

    def test_rent_incl_zero_above_excl_zero(self):
        rows = self.edit("f1c/rent_by_floor_area_small.csv", 0, "avg_rent_yen_incl_zero", "999999")
        self.assertNotEqual(rows[0]["avg_rent_yen_excl_zero"], "")
        self.assert_rejected("家賃 0 円を含む平均 ≤ 含まない平均")

    def test_rent_secret_value_filled_with_zero(self):
        path = self.base / "data" / "f1c/rent_by_floor_area_small.csv"
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        i = next(i for i, r in enumerate(rows) if r["avg_rent_yen_incl_zero"] == "" and r["rental_units"] not in ("", "0"))
        self.edit("f1c/rent_by_floor_area_small.csv", i, "avg_rent_yen_excl_zero", "0")
        self.assert_rejected("avg_rent_yen_excl_zero が範囲内")

    def test_wrong_unit(self):
        self.edit("f1c/land_price_points_small.csv", 0, "unit", "万円／㎡")
        self.assert_rejected("単位（unit）")

    def test_negative_liabilities(self):
        self.edit("f1d/household_assets_small.csv", 0, "financial_liabilities", "-1")
        self.assert_rejected("financial_liabilities が範囲内")

    def test_processed_file_changed_after_manifest(self):
        self.edit("f1b/time_use_small.csv", 0, "sleep", "500")
        self.assert_rejected("processed_sha256 が一致")

    def test_transaction_prices_checked_when_present(self):
        path = self.base / "data" / "f1c" / "housing_prices_small.csv"
        cols = ["record_id", "property_type", "prefecture", "municipality_code", "municipality", "district",
                "nearest_station", "station_minutes", "station_minutes_raw", "price", "area_m2", "area_is_censored",
                "total_floor_area_m2", "floor_plan", "building_year", "structure", "trade_year", "trade_quarter",
                "price_per_m2_yen", "price_outlier", "duplicate_count", "source"]
        row = dict.fromkeys(cols, "")
        row.update(record_id="T000001", property_type="中古マンション等", price="-10", area_m2="50",
                   area_is_censored="0", trade_year="2024", trade_quarter="5", price_per_m2_yen="1",
                   duplicate_count="1", source="reinfolib_transaction_price")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, cols, lineterminator="\n")
            w.writeheader()
            w.writerow(row)
        code, out = run_validator(self.base)
        self.assertEqual(code, 1)
        self.assertIn("housing_prices_small.csv：price が範囲内", out)
        self.assertIn("housing_prices_small.csv：trade_quarter が範囲内", out)


if __name__ == "__main__":
    unittest.main()
