"""【教員用】学生配布物（scripts/build_student_package.py）のテスト。このファイルは配布物に含めない。

実行（d2-delivery-route-optimization ディレクトリで）:  python -m unittest tests.test_student_package -v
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
        self.assertNotIn("CLAUDE.md", self.files)
        for old in ["starter.py", "solvers.py", "two_opt.py", "distance.py", "locations.py", "benchmark.py", "textbook/__init__.py"]:
            self.assertNotIn(old, self.files)                    # 旧教材（完成コードを含む）は入れない
        self.assertNotIn("tests/test_student_package.py", self.files)
        for required in ["README.md", "TASKS.md", "requirements.txt", ".gitignore", "D2_delivery_route_optimization_starter.ipynb",
                         "routedata.py", "roadgraph.py", "deliveryenv.py", "visual_style.py", "data/dataset_sources.md", "data/licenses/README.md",
                         "data/real/japan/nihonbashi_edges.csv", "data/real/amazon/amazon_routes_small.json",
                         "tests/notebook_tasks.py", "tests/common.py"]:
            self.assertIn(required, self.files)
        for path in self.files:                                  # 再配布の条件を確認できなかったデータは入れない
            self.assertFalse(path.startswith("data/optional/") and path != "data/optional/README.md", path)

    def test_size_limit(self):
        self.assertLess(sum(len(b) for b in self.files.values()), 5_000_000)

    def test_attribution_is_shipped(self):
        text = self.files["data/dataset_sources.md"].decode("utf-8") + self.files["data/licenses/README.md"].decode("utf-8")
        for word in ["OpenStreetMap contributors", "ODbL", "CC BY-NC 4.0", "CC BY 4.0", "Amazon", "Rodrigues"]:
            self.assertIn(word, text)

    def test_verify_and_notebook_clean(self):
        self.builder.verify(self.files)
        nb = json.loads(self.files["D2_delivery_route_optimization_starter.ipynb"])
        self.assertNotIn("d2_generator", nb["metadata"])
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
