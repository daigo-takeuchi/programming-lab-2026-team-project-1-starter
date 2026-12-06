# Phase 1.6c 案（教員承認 ADDON：版別の再現）：正式配布済みのアドオン v1.2 を、作業ツリーが v1.3 になっても
# 当時の真正な入力（addon/frozen/ と INPUT_SHA256）からバイト単位で再現でき、誤った版を作らないことのテスト。
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
BUILD = PROJECT_DIR / "scripts" / "build_addon_package.py"
OFFICIAL_ADDON_SHA256 = "488b8b21f9b04b10ed4d546ef2bc0d64703078f0eeda9a7d82b4bbe643947643"   # T015・T016 に配布済み（変更しない）
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}


def run(*args, cwd=PROJECT_DIR, script=BUILD):
    return subprocess.run([sys.executable, "-B", str(script), *map(str, args)], cwd=cwd, capture_output=True, text=True, env=ENV)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class AddonEditionTest(unittest.TestCase):
    def test_v12_addon_reproduces_official_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for _ in range(2):   # 2 回作っても同じ
                res = run("--output-dir", tmp, "--release", "--force")
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(sha(Path(tmp) / "f1-real-data-addon.zip"), OFFICIAL_ADDON_SHA256)

    def test_v13_notebook_is_not_packed_under_v12_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run("--output-dir", tmp).returncode, 0)
            with zipfile.ZipFile(Path(tmp) / "f1-real-data-addon.zip") as zf:
                packed = zf.read("f1-real-data-addon/F1_real_data_extension.ipynb")
        self.assertNotIn(b"vl-f1-", packed, "v1.3 の図表入りの発展 Notebook が v1.2 のアドオンに入っています")

    def test_official_location_is_never_written(self):
        for sub in ("v1.2-addon", "v1.2", "v1.1"):
            target = PROJECT_DIR / "dist" / sub
            before = {p: sha(p) for p in target.rglob("*") if p.is_file()} if target.exists() else None
            res = run("--output-dir", target, "--force")
            self.assertNotEqual(res.returncode, 0, sub)
            self.assertEqual({p: sha(p) for p in target.rglob("*") if p.is_file()} if target.exists() else None, before, sub)

    def test_input_change_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "proj"
            shutil.copytree(PROJECT_DIR, copy, ignore=shutil.ignore_patterns("dist", "solutions", ".venv", "__pycache__", "raw*"))
            with open(copy / "data" / "f1c" / "housing_prices_small.csv", "a", encoding="utf-8") as f:
                f.write(" ")
            res = run("--output-dir", Path(tmp) / "out", cwd=copy, script=copy / "scripts" / "build_addon_package.py")
            self.assertEqual(res.returncode, 4, res.stderr)
            self.assertFalse((Path(tmp) / "out").exists())


if __name__ == "__main__":
    unittest.main()
