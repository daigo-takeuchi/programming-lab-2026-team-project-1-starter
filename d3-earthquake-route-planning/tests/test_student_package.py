"""【教員用】学生配布物（scripts/build_student_package.py）のテスト。このファイルは配布物に含めない。

実行（d3-earthquake-route-planning ディレクトリで）:  python -m unittest tests.test_student_package -v
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "scripts" / "build_student_package.py"


def load_builder():
    spec = importlib.util.spec_from_file_location("build_student_package", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@unittest.skipUnless(SCRIPT.exists(), "教員用スクリプトがありません（配布物の中では実行しない）")
class TestStudentPackage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.builder = load_builder()
        cls.files = cls.builder.collect_files()

    def test_allowlist_only(self):
        for path in self.files:
            self.assertFalse(path.startswith(("solutions/", "scripts/", "docs/", "textbook/", "dist/")), path)
            self.assertNotIn("__pycache__", path)
        self.assertNotIn("CLAUDE.md", self.files)                  # 教員の開発用（導入スクリプトも配布しないファイルとして扱う）
        guide = self.files["AI_LEARNING_GUIDE.md"].decode("utf-8")   # 学生向けの生成 AI の利用方針
        self.assertNotIn("solutions", guide)
        for name in ("README.md", "TASKS.md"):
            self.assertIn("AI_LEARNING_GUIDE.md", self.files[name].decode("utf-8"))
        for old in ["starter.py", "routing.py", "road_network.py", "disaster.py", "benchmark.py", "textbook/__init__.py",
                    "data/sample_tokyo_network.json", "data/real/ryogoku_detail_roads_edges.csv", "data/real/ryogoku_detail_facilities.csv"]:
            self.assertNotIn(old, self.files)                    # 旧教材（完成コードを含む）は入れない
        self.assertNotIn("tests/test_student_package.py", self.files)
        common = self.files["tests/common.py"].decode("utf-8")
        for word in ("def bellman_ford", "def bfs", "def dijkstra", "heapq", "deque"):     # 配布するテストに完成した探索のコードを入れない
            self.assertNotIn(word, common)
        for required in ["README.md", "TASKS.md", "requirements.txt", ".gitignore", "D3_earthquake_route_planning_starter.ipynb",
                         "disasterdata.py", "disastergraph.py", "disasterrules.py", "disasterenv.py", "data/dataset_sources.md",
                         "data/licenses/README.md", "data/real/tokyo_major_roads_edges.csv", "data/official/keishicho_earthquake_rules.json",
                         "data/real/tokyo_waterfront_roads_edges.csv", "data/real/tokyo_waterfront_bridges.csv", "tests/cases/expected_cases.json",
                         "tests/notebook_tasks.py", "tests/common.py"]:
            self.assertIn(required, self.files)
        for path in self.files:                                  # 再配布の条件を確認できなかったデータは入れない
            self.assertFalse(path.startswith("data/optional/") and path != "data/optional/README.md", path)
            self.assertNotIn("N10", path)

    def test_safety_notice(self):
        for name in ["README.md", "D3_earthquake_route_planning_starter.ipynb"]:
            text = self.files[name].decode("utf-8")
            for phrase in ["教育・研究用のシミュレーション", "公式情報", "最短の経路が安全な経路とは限りません"]:
                self.assertIn(phrase, text, (name, phrase))

    def test_size_limit(self):
        self.assertLess(sum(len(b) for b in self.files.values()), 5_000_000)

    def test_attribution_is_shipped(self):
        text = self.files["data/dataset_sources.md"].decode("utf-8") + self.files["data/licenses/README.md"].decode("utf-8")
        for word in ["OpenStreetMap contributors", "ODbL", "CC BY 4.0", "国土数値情報", "警視庁", "SHA-256"]:
            self.assertIn(word, text)

    def test_verify_and_notebook_clean(self):
        self.builder.verify(self.files)
        nb = json.loads(self.files["D3_earthquake_route_planning_starter.ipynb"])
        self.assertNotIn("d3_generator", nb["metadata"])
        self.assertTrue(all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code"))

    def test_zip_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            hashes = []
            for i in range(2):
                out = Path(tmp) / str(i)
                subprocess.run([sys.executable, str(SCRIPT), "--output-dir", str(out)], check=True, capture_output=True)
                with zipfile.ZipFile(out / f"{self.builder.PACKAGE_NAME}.zip") as zf:
                    names = zf.namelist()
                self.assertTrue(all(n.startswith(self.builder.PACKAGE_NAME + "/") for n in names))
                hashes.append((out / f"{self.builder.PACKAGE_NAME}.sha256").read_text().split()[0])
            self.assertEqual(hashes[0], hashes[1])


if __name__ == "__main__":
    unittest.main()
