"""scripts/preprocess_f1c.py（不動産取引価格 CSV の前処理）の形式テスト

**注意：ここで使う CSV はテスト用に作った形式見本（架空の値）で、実データではない。**
見出しは旧「土地総合情報システム」の CSV の見出しを候補として書いたもので、不動産情報ライブラリの実際の CSV で確認していない。
このテストが通っても「実データで検証済み」とはしない。配布物にも data/ にも書き出さない（一時フォルダだけ）。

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
HEADER = ["No", "種類", "価格情報区分", "地域", "市区町村コード", "都道府県名", "市区町村名", "地区名", "最寄駅：名称",
          "最寄駅：距離（分）", "取引価格（総額）", "坪単価", "間取り", "面積（㎡）", "取引価格（㎡単価）", "土地の形状",
          "間口", "延床面積（㎡）", "建築年", "建物の構造", "用途", "今後の利用目的", "前面道路：方位", "前面道路：種類",
          "前面道路：幅員（ｍ）", "都市計画", "建ぺい率（％）", "容積率（％）", "取引時期", "改装", "取引の事情等"]


def fixture_row(**kw):
    row = dict.fromkeys(HEADER, "")
    row.update({"種類": "中古マンション等", "価格情報区分": "不動産取引価格情報", "市区町村コード": "99999",
                "都道府県名": "テスト県", "市区町村名": "テスト市", "地区名": "見本町", "最寄駅：名称": "見本",
                "最寄駅：距離（分）": "5", "取引価格（総額）": "30000000", "面積（㎡）": "60", "建築年": "2005年",
                "取引時期": "2024年第1四半期"})
    row.update(kw)
    return row


class PreprocessTransactionsFormat(unittest.TestCase):
    def run_with(self, rows, encoding="cp932", extra=()):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "transactions"
            raw.mkdir(parents=True)
            with open(raw / "fixture.csv", "w", encoding=encoding, newline="") as f:
                w = csv.DictWriter(f, HEADER, lineterminator="\r\n")
                w.writeheader()
                w.writerows(rows)
            out = Path(tmp) / "out.csv"
            env = dict(os.environ, F1_RAW_DIR=str(Path(tmp) / "raw"))
            res = subprocess.run([sys.executable, str(SCRIPT), "--output", str(out), *extra], env=env,
                                 capture_output=True, text=True, cwd=PROJECT_DIR / "scripts")
            data = None
            if out.exists():
                with open(out, encoding="utf-8", newline="") as f:
                    data = list(csv.DictReader(f))
            return res, data

    def test_cp932_and_filters(self):
        rows = [fixture_row(),
                fixture_row(**{"取引時期": "令和4年第4四半期"}),                       # --since より前
                fixture_row(**{"価格情報区分": "成約価格情報"}),                       # 成約価格は混ぜない
                fixture_row(**{"種類": "林地"}),                                     # 種類が対象外
                fixture_row(**{"面積（㎡）": "2000㎡以上", "取引価格（総額）": "990000000"}),  # 面積が打ち切り
                fixture_row(**{"取引価格（総額）": ""}),                               # 価格なし
                fixture_row(**{"建築年": "戦前", "最寄駅：距離（分）": "1H?1H30"})]
        res, data = self.run_with(rows)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(len(data), 3)
        censored = next(d for d in data if d["area_is_censored"] == "1")
        self.assertEqual(censored["area_m2"], "")
        self.assertEqual(censored["price_per_m2_yen"], "")
        prewar = next(d for d in data if d["station_minutes_raw"])
        self.assertEqual(prewar["building_year"], "")             # 推測で埋めない
        self.assertEqual(prewar["station_minutes"], "")
        normal = next(d for d in data if float(d["price"]) == 3000 and d["building_year"] == "2005")
        self.assertEqual(normal["price_per_m2_yen"], "500000")
        self.assertEqual(normal["duplicate_count"], "1")
        self.assertIn("除外 1 行：取引時期が対象より前", res.stdout)
        self.assertIn("成約価格情報", res.stdout)

    def test_utf8_bom_and_duplicates(self):
        res, data = self.run_with([fixture_row(), fixture_row()], encoding="utf-8-sig")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["duplicate_count"], "2")

    def test_missing_required_column_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "transactions"
            raw.mkdir(parents=True)
            (raw / "bad.csv").write_text("種類,価格\n中古マンション等,100\n", encoding="utf-8")
            res = subprocess.run([sys.executable, str(SCRIPT), "--output", str(Path(tmp) / "o.csv")],
                                 env=dict(os.environ, F1_RAW_DIR=str(Path(tmp) / "raw")),
                                 capture_output=True, text=True, cwd=PROJECT_DIR / "scripts")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("必須の列", res.stderr + res.stdout)
            self.assertFalse((Path(tmp) / "o.csv").exists())

    def test_no_raw_files_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run([sys.executable, str(SCRIPT), "--output", str(Path(tmp) / "o.csv")],
                                 env=dict(os.environ, F1_RAW_DIR=tmp), capture_output=True, text=True,
                                 cwd=PROJECT_DIR / "scripts")
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("手動", res.stderr + res.stdout)

    def test_does_not_write_into_project_data(self):
        self.assertFalse((PROJECT_DIR / "data" / "f1c" / "housing_prices_small.csv").exists())


if __name__ == "__main__":
    unittest.main()
