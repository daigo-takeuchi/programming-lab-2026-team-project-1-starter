"""リアルデータ拡充（v1.2 候補）のテスト：加工済みデータ・manifest・Notebook との接続

- 原データ（教員専用領域）は使わない。加工済み CSV と manifest の整合、Notebook の読み込みセル、
  学生用（未実装）の状態で Notebook を実行したときの読み込み結果を確かめる。
- 参照実装を使う発展演習の完全実行は、教員専用領域のスクリプトで行う（公開リポジトリに解答を置かない）。

実行：<python> -m unittest tests.test_f1_real_data（f1-career-income-optimization ディレクトリで）
"""

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
NOTEBOOK = PROJECT_DIR / "F1_life_planning_starter.ipynb"
CAN_EXECUTE = all(importlib.util.find_spec(m) for m in ("nbformat", "nbclient", "ipykernel"))
NEW_FILES = {5: "f1b/time_use_small.csv", 6: "f1c/land_price_points_small.csv"}
NEW_VARS = {"time_use_small": 5, "land_small": 6, "price_index_small": 6}


def source(cell):
    return "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]


class TestRealDataFiles(unittest.TestCase):
    def test_validate_real_data_script(self):
        res = subprocess.run([sys.executable, str(PROJECT_DIR / "scripts" / "validate_real_data.py")],
                             capture_output=True, text=True, cwd=PROJECT_DIR)
        self.assertEqual(res.returncode, 0, res.stdout[-3000:])
        self.assertIn("[NG] 0 件", res.stdout)

    def test_manifest_has_no_fake_entries(self):
        m = json.loads((PROJECT_DIR / "data" / "real_data_manifest.json").read_text(encoding="utf-8"))
        ids = [d["dataset_id"] for d in m["datasets"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 10)         # v1.0 の 4 件 + v1.2 候補の 3 件 + 候補 2 の家賃 1 件 + 不動産取引価格 2 件
        for d in m["datasets"]:
            self.assertTrue((PROJECT_DIR / d["processed_path"]).exists(), d["processed_path"])
            self.assertEqual(len(d["processed_sha256"]), 64)
            self.assertTrue(d["license"])
            self.assertNotRegex(json.dumps(d, ensure_ascii=False), r"/home/|teacher_private|C:\\\\")
        for d in m["not_acquired"]:
            self.assertIsNone(d["processed_sha256"])
            self.assertIsNone(d["raw_sha256"])
        tx = {d["dataset_id"]: d for d in m["datasets"] if d["dataset_id"].startswith("f1c_reinfolib_transactions")}
        self.assertEqual(set(tx), {"f1c_reinfolib_transactions_small", "f1c_reinfolib_transactions_extended"})
        for d in tx.values():                  # 教員が手動で取得した原本 8 ファイル（SHA-256 つき）から作った
            self.assertEqual(d["added_in"], "v1.2")
            self.assertEqual(len(d["raw_files"]), 8)
            self.assertTrue(all(len(f["sha256"]) == 64 for f in d["raw_files"]))
            self.assertIn("不動産情報ライブラリ", d["license"])
        self.assertNotIn("f1c_reinfolib_transaction_prices", [d["dataset_id"] for d in m["not_acquired"]])

    def test_existing_small_datasets_unchanged(self):
        """v1.0・v1.1 の Small Dataset（e-Stat 由来 4 ファイル）は変更していない（manifest の v1.0 の SHA-256 と一致）"""
        expected = {
            "data/f1a/salary_by_age_small.csv", "data/f1b/household_expenses_small.csv",
            "data/f1d/household_assets_small.csv", "data/f1d/learning_cost_small.csv"}
        m = json.loads((PROJECT_DIR / "data" / "real_data_manifest.json").read_text(encoding="utf-8"))
        v10 = {d["processed_path"] for d in m["datasets"] if d["added_in"] == "v1.0"}
        self.assertEqual(v10, expected)


class TestNotebookConnection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        cls.cells, cls.chapters, ch = nb["cells"], [], None
        for c in cls.cells:
            s = source(c)
            if c["cell_type"] == "markdown" and s.startswith("# 第"):
                ch = int(s[3])
            cls.chapters.append(ch)

    def test_loaders_in_theme_chapters(self):
        for var, ch in NEW_VARS.items():
            cells = [c for c, n in zip(self.cells, self.chapters)
                     if c["cell_type"] == "code" and f"{var} = load_csv(" in source(c)]
            self.assertEqual(len(cells), 1, var)
            self.assertEqual(self.chapters[self.cells.index(cells[0])], ch, var)
            self.assertIn("small_path.exists()", source(cells[0]))     # データがなくても止まらない

    def test_scaffolds_have_no_solution(self):
        """発展演習のひな形はコメントの TODO だけ（完成コードを提供しない）"""
        titles = ("F-1B 生活時間の演習", "F-1C 地価公示の演習", "F-1C 価格指数の感度分析")
        for t in titles:
            cells = [c for c in self.cells if c["cell_type"] == "code" and t in source(c)]
            self.assertEqual(len(cells), 1, t)
            lines = [ln.strip() for ln in source(cells[0]).splitlines() if ln.strip()]
            self.assertTrue(all(ln.startswith("#") for ln in lines), t)
            self.assertGreaterEqual(sum("TODO" in ln for ln in lines), 3, t)

    def test_extension_notebook_defines_no_student_function(self):
        """別冊の発展演習 Notebook は学生実装課題の関数を定義しない（def の読み込みだけ。解答を含めない）"""
        import re
        task_names = set()
        for c in self.cells:
            if c["cell_type"] == "code" and "【学生実装課題" in source(c):
                task_names.update(re.findall(r"^def (\w+)\(", source(c), re.M))
        self.assertEqual(len(task_names), 28)
        ext = json.loads((PROJECT_DIR / "F1_real_data_extension.ipynb").read_text(encoding="utf-8"))["cells"]
        defined = {n for c in ext if c["cell_type"] == "code" for n in re.findall(r"^\s*def (\w+)\(", source(c), re.M)}
        self.assertFalse(defined & task_names)
        self.assertTrue(all(not c.get("outputs") for c in ext if c["cell_type"] == "code"))

    def test_student_tasks_unchanged(self):
        stubs = [c for c in self.cells if c["cell_type"] == "code" and "【学生実装課題" in source(c)]
        self.assertEqual(len(stubs), 28)

    @unittest.skipUnless(CAN_EXECUTE, "nbformat・nbclient・ipykernel がない")
    def test_notebook_loads_real_data_without_network(self):
        """学生用（未実装）の Notebook を実行し、リアルデータの読み込み・確認セルが動く（外部への通信は不要）"""
        import nbformat
        from nbclient import NotebookClient
        nb = nbformat.read(NOTEBOOK, as_version=4)
        NotebookClient(nb, timeout=300, kernel_name="python3",
                       resources={"metadata": {"path": str(PROJECT_DIR)}}).execute()
        out = []
        for c in nb.cells:
            if c.cell_type == "code":
                for o in c.get("outputs", []):
                    out.append(o.get("text", "") if o.get("output_type") == "stream"
                               else "".join(o.get("data", {}).get("text/plain", "")) + "\n")
        # 1 回の print が複数の stream 出力に分かれることがある（ipykernel の送信のタイミング）。
        # "\n" でつなぐと行の途中に改行が入るので、stream はそのままつなぐ（Jupyter の表示と同じ）
        text = "".join(out)
        self.assertIn("f1b/time_use_small.csv: 112 行", text)
        self.assertIn("f1c/land_price_points_small.csv: 1661 行", text)
        self.assertIn("f1c/housing_price_index_small.csv: 1302 行", text)
        self.assertIn("地点数: 1661", text)
        self.assertIn("妻 末子 ０歳", text)
        self.assertEqual(text.count("[エラー]"), 1)        # 第3章のわざと出す例だけ


if __name__ == "__main__":
    unittest.main()
