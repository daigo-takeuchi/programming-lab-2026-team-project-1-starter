"""【教員用・配布しない】配布物（scripts/build_student_package.py）の確認。dist/ に ZIP がなければスキップ"""

import json
import unittest
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
ZIP = PROJECT_DIR / "dist" / "e3-ann-snn-comparison-starter.zip"
ROOT = "e3-ann-snn-comparison-starter/"
NB = "E3_spiking_neural_network_starter.ipynb"


@unittest.skipUnless(ZIP.exists(), "配布物がまだない（教員の環境だけで実行する）")
class TestStudentPackage(unittest.TestCase):
    def setUp(self):
        self.zf = zipfile.ZipFile(ZIP)
        self.names = [n[len(ROOT):] for n in self.zf.namelist()]

    def tearDown(self):
        self.zf.close()

    def test_excluded(self):
        for n in self.names:
            parts = n.split("/")
            self.assertFalse({"solutions", "scripts", "docs", "dist", "__pycache__", ".venv", "textbook", "results", "legacy"} & set(parts), n)
            self.assertNotIn(parts[-1], ("CLAUDE.md", ".env", "test_student_package.py"))

    def test_required_files(self):
        for n in ("README.md", "TASKS.md", "COLAB_GUIDE.md", "AI_LEARNING_GUIDE.md", NB, "snnenv.py", "snncheck.py", "snndata.py", "snnmodels.py", "snnviz.py", "snnbench.py", "DATA_SOURCES.md", "REFERENCES.md", "requirements.txt",
                  "tests/test_core.py", "tests/test_route_a.py", "tests/notebook_tasks.py", "tests/test_colab.py", ".gitignore"):
            self.assertIn(n, self.names)

    def test_notebook_clean(self):
        nb = json.loads(self.zf.read(ROOT + NB))
        self.assertEqual(set(nb["metadata"]), {"kernelspec", "language_info"})
        for c in nb["cells"]:
            self.assertEqual(c["metadata"], {})
            if c["cell_type"] == "code":
                self.assertEqual((c["outputs"], c["execution_count"]), ([], None))

    def test_fixed_dates(self):
        self.assertEqual({i.date_time for i in self.zf.infolist()}, {(2026, 1, 1, 0, 0, 0)})


if __name__ == "__main__":
    unittest.main()
