"""【教員用】学生配布物（scripts/build_student_package.py）のテスト。このファイルは配布物に含めない。

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_student_package -v
"""

import importlib.util
import json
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
        for old in ["starter.py", "matching_algorithms.py", "relationship_stability.py", "textbook/__init__.py"]:   # 旧教材
            self.assertNotIn(old, self.files)
        self.assertNotIn("tests/test_student_package.py", self.files)
        for required in ["README.md", "TASKS.md", "requirements.txt", ".gitignore", "F3_matching_recommender_starter.ipynb",
                         "matchdata.py", "lifeenv.py", "careerenv.py", "socialenv.py", "visual_style.py", "data/dataset_sources.md",
                         "data/career/onet_it_skills_31_0.csv", "tests/notebook_tasks.py", "tests/common.py"]:
            self.assertIn(required, self.files)
        for path in self.files:                                  # 再配布の条件を確認できなかったデータは入れない
            self.assertFalse(path.startswith("data/optional/") and path != "data/optional/README.md", path)
        for required in []:
            self.assertIn(required, self.files)

    def test_verify_and_notebook_clean(self):
        self.builder.verify(self.files)
        nb = json.loads(self.files["F3_matching_recommender_starter.ipynb"])
        self.assertNotIn("f3_generator", nb["metadata"])
        self.assertTrue(all(not c.get("outputs") for c in nb["cells"] if c["cell_type"] == "code"))

    def test_zip_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            hashes = []
            for i in range(2):
                out = Path(tmp) / str(i)
                import subprocess
                import sys
                subprocess.run([sys.executable, str(SCRIPT), "--output-dir", str(out)], check=True, capture_output=True)
                zip_path = out / f"{self.builder.PACKAGE_NAME}.zip"
                with zipfile.ZipFile(zip_path) as zf:
                    names = zf.namelist()
                self.assertTrue(all(n.startswith(self.builder.PACKAGE_NAME + "/") for n in names))
                hashes.append((out / f"{self.builder.PACKAGE_NAME}.sha256").read_text().split()[0])
            self.assertEqual(hashes[0], hashes[1])


if __name__ == "__main__":
    unittest.main()
