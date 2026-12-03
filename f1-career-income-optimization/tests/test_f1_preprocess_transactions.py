"""scripts/preprocess_f1c.py（不動産取引価格 CSV の前処理）の形式テスト

ここで使う CSV はテスト用に作った**形式見本（架空の値）**で、実データではない。
見出しは、教員が 2026-12-03 に不動産情報ライブラリから取得した実際の CSV の見出しと同じにしてある
（「中古マンション等」21 列、「土地建物」26 列、東京都の「土地建物」28 列）。実データでの検証結果は
teacher_audit/f1/real_data_extension/final_f1_real_data_release_readiness_report.md。
テストは一時フォルダだけに書き出し、data/ には書き出さない。

実行：<python> -m unittest tests.test_f1_preprocess_transactions
"""

import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "scripts" / "preprocess_f1c.py"
CONDO_HEADER = ["種類", "価格情報区分", "市区町村コード", "都道府県名", "市区町村名", "地区名", "最寄駅：名称",
                "最寄駅：距離（分）", "取引価格（総額）", "間取り", "面積（㎡）", "建築年", "建物の構造", "用途",
                "今後の利用目的", "都市計画", "建ぺい率（％）", "容積率（％）", "取引時期", "改装", "取引の事情等"]
HOUSE_HEADER = ["種類", "価格情報区分", "地域", "市区町村コード", "都道府県名", "市区町村名", "地区名", "最寄駅：名称",
                "最寄駅：距離（分）", "取引価格（総額）", "坪単価", "面積（㎡）", "取引価格（㎡単価）", "土地の形状", "間口",
                "延床面積（㎡）", "建築年", "建物の構造", "用途", "今後の利用目的", "前面道路：方位", "前面道路：種類",
                "前面道路：幅員（ｍ）", "都市計画", "建ぺい率（％）", "容積率（％）", "取引時期", "取引の事情等"]


def condo(**kw):
    row = dict.fromkeys(CONDO_HEADER, "")
    row.update({"種類": "中古マンション等", "価格情報区分": "不動産取引価格情報", "市区町村コード": "99999",
                "都道府県名": "テスト県", "市区町村名": "テスト市", "地区名": "見本町", "最寄駅：名称": "見本",
                "最寄駅：距離（分）": "5", "取引価格（総額）": "30000000", "面積（㎡）": "60", "建築年": "2005年",
                "今後の利用目的": "住宅", "取引時期": "2025年第3四半期"})
    row.update(kw)
    return row


def house(**kw):
    row = dict.fromkeys(HOUSE_HEADER, "")
    row.update({"種類": "宅地(土地と建物)", "価格情報区分": "不動産取引価格情報", "地域": "住宅地",
                "市区町村コード": "99998", "都道府県名": "テスト県", "市区町村名": "見本市", "地区名": "例町",
                "最寄駅：名称": "例", "最寄駅：距離（分）": "12", "取引価格（総額）": "45000000", "面積（㎡）": "150",
                "延床面積（㎡）": "90", "建築年": "2025年", "今後の利用目的": "住宅", "取引時期": "2025年第4四半期"})
    row.update(kw)
    return row


def write(path, header, rows, encoding="cp932"):
    with open(path, "w", encoding=encoding, newline="") as f:
        w = csv.DictWriter(f, header, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class PreprocessTransactionsFormat(unittest.TestCase):
    def run_with(self, files, extra=()):
        """files: [(ファイル名, 見出し, 行, 文字コード)]。戻り値：(結果, small, extended, full)"""
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "transactions"
            raw.mkdir(parents=True)
            for name, header, rows, enc in files:
                write(raw / name, header, rows, enc)
            out = {k: Path(tmp) / f"{k}.csv" for k in ("small", "ext", "full")}
            res = subprocess.run([sys.executable, str(SCRIPT), "--since", "2025Q1", "--output", str(out["small"]),
                                  "--extended-output", str(out["ext"]), "--full-output", str(out["full"]), *extra],
                                 env=dict(os.environ, F1_RAW_DIR=str(Path(tmp) / "raw")),
                                 capture_output=True, text=True, cwd=PROJECT_DIR / "scripts")
            data = {k: read(p) if p.exists() else None for k, p in out.items()}
            return res, data["small"], data["ext"], data["full"]

    def test_two_header_layouts_and_area_meaning(self):
        res, small, ext, full = self.run_with([("a_condo.csv", CONDO_HEADER, [condo()], "cp932"),
                                               ("b_house.csv", HOUSE_HEADER, [house()], "cp932")])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(len(ext), 2)
        c = next(r for r in ext if r["property_type_code"] == "condo")
        h = next(r for r in ext if r["property_type_code"] == "house_with_land")
        self.assertEqual((c["floor_area"], c["land_area"], c["price"]), ("60", "", "3000"))
        self.assertEqual((h["floor_area"], h["land_area"]), ("90", "150"))      # 面積＝土地、延床面積＝床
        self.assertEqual(h["price_per_floor_m2_yen"], "500000")                   # 床面積で割る（土地面積で割らない）
        self.assertEqual((h["period"], h["trade_year"], h["trade_quarter"]), ("2025Q4", "2025", "4"))
        self.assertEqual(len(small), 2)

    def test_filters_and_exclusions(self):
        rows = [condo(),
                condo(**{"取引時期": "令和6年第4四半期"}),                       # --since より前
                condo(**{"価格情報区分": "成約価格情報"}),                       # 成約価格は混ぜない
                condo(**{"取引価格（総額）": ""}),                                # 価格なし
                condo(**{"取引の事情等": "調停・競売等"}),                       # 学生用から除外
                condo(**{"今後の利用目的": "事務所"}),                           # 学生用から除外
                condo(**{"建築年": "戦前", "最寄駅：距離（分）": "1H～1H30", "取引価格（総額）": "1500"})]
        houses = [house(**{"種類": "宅地(土地)", "延床面積（㎡）": ""}),          # 土地だけの取引
                  house(**{"取引の事情等": "私道を含む取引"}),                   # 残す
                  house(**{"面積（㎡）": "2,000㎡以上", "延床面積（㎡）": "300"}),  # 土地の面積が打ち切り
                  house(**{"延床面積（㎡）": "10㎡未満"})]                          # 床面積が範囲 → 学生用から除外
        res, small, ext, full = self.run_with([("a.csv", CONDO_HEADER, rows, "cp932"),
                                               ("b.csv", HOUSE_HEADER, houses, "utf-8-sig")])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("除外 1 行：取引時期が対象より前", res.stdout)
        self.assertIn("成約価格情報", res.stdout)
        self.assertIn("種類が対象外（宅地(土地)）", res.stdout)
        self.assertEqual(len(full), 7)
        self.assertEqual(sorted(r["exclude_reason"] for r in full if r["student_include"] == "0"),
                         ["今後の利用目的が住宅以外", "取引の事情等あり", "床面積が空欄・範囲表記"])
        self.assertEqual(len(ext), 4)
        odd = next(r for r in ext if r["station_minutes_raw"])
        self.assertEqual((odd["station_minutes"], odd["station_minutes_raw"], odd["building_year"]), ("", "1H～1H30", ""))
        self.assertEqual(odd["price"], "0.15")                                    # 1 万円未満も丸めて 0 にしない
        censored = next(r for r in ext if r["land_area_is_censored"] == "1")
        self.assertEqual((censored["land_area"], censored["floor_area"]), ("", "300"))

    def test_duplicates_are_merged_with_count(self):
        res, small, ext, full = self.run_with([("a.csv", CONDO_HEADER, [condo(), condo()], "cp932")])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(len(ext), 1)
        self.assertEqual(ext[0]["duplicate_count"], "2")

    def test_sampling_is_stratified_and_reproducible(self):
        rows = [condo(**{"取引価格（総額）": str(10_000_000 + i * 10_000), "取引時期": f"2025年第{1 + i % 2}四半期"})
                for i in range(40)]
        houses = [house(**{"取引価格（総額）": str(40_000_000 + i * 10_000)}) for i in range(20)]
        files = [("a.csv", CONDO_HEADER, rows, "cp932"), ("b.csv", HOUSE_HEADER, houses, "cp932")]
        r1, s1, e1, _ = self.run_with(files, ["--sample-size", "12", "--seed", "7"])
        r2, s2, _, _ = self.run_with(files, ["--sample-size", "12", "--seed", "7"])
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertEqual(s1, s2)
        self.assertEqual(len(s1), 12)
        types = [r["property_type_code"] for r in s1]
        self.assertEqual((types.count("condo"), types.count("house_with_land")), (8, 4))   # 比例配分
        self.assertTrue({r["record_id"] for r in s1} <= {r["record_id"] for r in e1})

    def test_missing_required_column_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "transactions"
            raw.mkdir(parents=True)
            (raw / "bad.csv").write_text("種類,価格\n中古マンション等,100\n", encoding="utf-8")
            res = subprocess.run([sys.executable, str(SCRIPT), "--output", str(Path(tmp) / "o.csv"),
                                  "--extended-output", str(Path(tmp) / "e.csv"), "--full-output", str(Path(tmp) / "f.csv")],
                                 env=dict(os.environ, F1_RAW_DIR=str(Path(tmp) / "raw")),
                                 capture_output=True, text=True, cwd=PROJECT_DIR / "scripts")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("必須の列", res.stderr + res.stdout)
            self.assertIn("bad.csv", res.stderr + res.stdout)
            self.assertFalse((Path(tmp) / "o.csv").exists())

    def test_no_raw_files_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run([sys.executable, str(SCRIPT), "--output", str(Path(tmp) / "o.csv")],
                                 env=dict(os.environ, F1_RAW_DIR=tmp), capture_output=True, text=True,
                                 cwd=PROJECT_DIR / "scripts")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("手動", res.stderr + res.stdout)


if __name__ == "__main__":
    unittest.main()
