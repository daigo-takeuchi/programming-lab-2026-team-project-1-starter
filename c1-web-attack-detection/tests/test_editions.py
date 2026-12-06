# C-1：版（edition）ごとの配布物の作成（scripts/build_student_package.py の --edition）のテスト。Phase 1.6b で追加。
# 教員用（tests/ は配布物に含まれない）。標準ライブラリだけで動く。期待する SHA-256 は正式の記録（starter_packages.json・
# Phase 1.5 で凍結した候補）の値で、変更してはいけない。
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_DIR / "scripts" / "build_student_package.py"
EDITIONS = json.loads((PROJECT_DIR / "editions" / "EDITIONS.json").read_text(encoding="utf-8"))
PACKAGE = "c1-cybersecurity-starter"
EXPECTED = {   # 完全な SHA-256（短縮値で判定しない）
    "1.1": ("d464ff2e5f21dbdc4d8718f45d137a0855179389185444cc4639af36883efd23", 13),   # 正式 v1.1（PR #16）
    "1.2": ("eee5d4050b176689bebfa590a12643e42d88bafc9a5cd53a3c2e31b386c0a80a", 22),   # 正式 v1.2（PR #19）
    "1.3": ("d7f09fa02dd5ec333d087b4bcf9068d3cce59cc9d7a11df4e3ed7f26841493c0", 22),   # Phase 1.5 で凍結した候補
}
V11_ALLOWLIST = ["README.md", "TASKS.md", "C1_cybersecurity_starter.ipynb", "requirements.txt", "data/README.md",
                 "data/data_dictionary.md", "data/c1a/network_flows_tiny.csv", "data/c1b/authentication_tiny.csv",
                 "data/c1c/http_requests_tiny.csv", "data/c1c/web_access_log_synthetic.csv",
                 "data/c1d/file_states_before_tiny.csv", "data/c1d/file_states_after_tiny.csv",
                 "data/c1e/data_transfer_tiny.csv"]


def build(*args, script=SCRIPT, cwd=None):
    return subprocess.run([sys.executable, "-B", str(script), *map(str, args)], capture_output=True, text=True, cwd=cwd)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_blob_id(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class EditionReproductionTest(unittest.TestCase):
    """3 つの版の ZIP が、記録された SHA-256 とバイト単位で一致する（--release で確認）"""

    def test_expected_values_are_the_recorded_ones(self):
        for edition, (zip_sha, entries) in EXPECTED.items():
            with self.subTest(edition=edition):
                self.assertEqual(EDITIONS["editions"][edition]["expected"]["zip_sha256"], zip_sha)
                self.assertEqual(EDITIONS["editions"][edition]["expected"]["entries"], entries)

    def test_each_edition_reproduces_exactly(self):
        for edition, (zip_sha, entries) in EXPECTED.items():
            with self.subTest(edition=edition), tempfile.TemporaryDirectory() as tmp:
                res = build("--release", "--edition", edition, "--output-dir", tmp)
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertEqual(sha(Path(tmp) / f"{PACKAGE}.zip"), zip_sha)
                with zipfile.ZipFile(Path(tmp) / f"{PACKAGE}.zip") as z:
                    names = [i.filename.split("/", 1)[1] for i in z.infolist()]
                    self.assertEqual(len(names), entries)
                    for name in names:
                        self.assertEqual(hashlib.sha256(z.read(f"{PACKAGE}/{name}")).hexdigest(),
                                         EDITIONS["editions"][edition]["expected"]["entry_sha256"][name], name)

    def test_repeated_builds_are_identical(self):
        for edition in EXPECTED:
            with self.subTest(edition=edition), tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
                self.assertEqual(build("--edition", edition, "--output-dir", a).returncode, 0)
                self.assertEqual(build("--edition", edition, "--output-dir", b).returncode, 0)
                self.assertEqual((Path(a) / f"{PACKAGE}.zip").read_bytes(), (Path(b) / f"{PACKAGE}.zip").read_bytes())


class DefaultEditionTest(unittest.TestCase):
    """新しい既定の動作：版を省略すると開発中の最新版を作り、選んだ版を表示する"""

    def test_default_is_latest_development_and_is_shown(self):
        latest = EDITIONS["latest_development"]
        self.assertEqual(latest, "1.3")
        with tempfile.TemporaryDirectory() as tmp:
            res = build("--output-dir", tmp)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn(f"[build] edition {latest}（既定：開発中の最新版）", res.stdout)
            self.assertIn("正式リリースの承認を意味しません", res.stdout)
            self.assertEqual(sha(Path(tmp) / f"{PACKAGE}.zip"), EXPECTED[latest][0])

    def test_status_is_distinguished(self):
        self.assertEqual(EDITIONS["latest_official"], "1.3")
        self.assertEqual(EDITIONS["latest_verified"], "1.3")
        self.assertEqual(EDITIONS["editions"]["1.3"]["release_status"], "official-current")
        self.assertEqual(EDITIONS["editions"]["1.2"]["release_status"], "official-previous")
        res = build("--list-editions")
        self.assertEqual(res.returncode, 0)
        for edition in EXPECTED:
            self.assertIn(EXPECTED[edition][0], res.stdout)


class InvalidUseTest(unittest.TestCase):
    def assert_rejected(self, *args, code=2):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            res = build(*args, "--output-dir", out)
            self.assertEqual(res.returncode, code, res.stdout + res.stderr)
            self.assertFalse(out.exists(), "拒否したのに出力が作られた")

    def test_unknown_edition_rejected(self):
        self.assert_rejected("--edition", "9.9")

    def test_conflicting_real_data_rejected(self):
        self.assert_rejected("--edition", "1.1", "--with-real-data")

    def test_release_requires_explicit_edition(self):
        self.assert_rejected("--release")

    def test_official_location_is_never_written(self):
        for name in ("v1.1", "v1.2", "v1.2-addon"):
            target = PROJECT_DIR / "dist" / name
            before = {p: p.read_bytes() for p in target.rglob("*") if p.is_file()} if target.exists() else None
            res = build("--edition", "1.1", "--force", "--output-dir", target)
            with self.subTest(name=name):
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("正式版の保存場所", res.stdout + res.stderr)
                if before is None:
                    self.assertFalse(target.exists())
                else:
                    self.assertEqual({p: p.read_bytes() for p in target.rglob("*") if p.is_file()}, before)

    def test_existing_output_not_overwritten_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(build("--edition", "1.2", "--output-dir", tmp).returncode, 0)
            before = (Path(tmp) / f"{PACKAGE}.zip").read_bytes()
            res = build("--edition", "1.1", "--output-dir", tmp)
            self.assertNotEqual(res.returncode, 0)
            self.assertEqual((Path(tmp) / f"{PACKAGE}.zip").read_bytes(), before)


class InputPinningTest(unittest.TestCase):
    """共通入力・凍結した旧版の入力を変えると、作らずに止まる（旧版の入力が気づかれずに失われない）"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.copy = Path(cls.tmp.name) / "c1"
        sources = {spec["path"] for ed in EDITIONS["editions"].values() for spec in ed["inputs"].values()}
        for rel in sorted(sources | {"scripts/build_student_package.py", "editions/EDITIONS.json"}):
            (cls.copy / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PROJECT_DIR / rel, cls.copy / rel)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def tampered(self, rel, edition):
        path = self.copy / rel
        original = path.read_bytes()
        try:
            path.write_bytes(original + b"\n")
            with tempfile.TemporaryDirectory() as out:
                res = build("--edition", edition, "--output-dir", Path(out) / "x", script=self.copy / "scripts/build_student_package.py")
                return res, (Path(out) / "x").exists()
        finally:
            path.write_bytes(original)

    def test_untampered_copy_builds(self):
        with tempfile.TemporaryDirectory() as out:
            res = build("--release", "--edition", "1.1", "--output-dir", out, script=self.copy / "scripts/build_student_package.py")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_common_input_change_detected(self):
        for edition in EXPECTED:
            with self.subTest(edition=edition):
                res, created = self.tampered("README.md", edition)
                self.assertEqual(res.returncode, 4, res.stdout + res.stderr)
                self.assertFalse(created)

    def test_frozen_input_change_detected(self):
        for target, edition in (("C1_cybersecurity_starter.ipynb", "1.1"), ("C1_real_data_extension.ipynb", "1.2")):
            rel = EDITIONS["editions"][edition]["inputs"][target]["path"]
            self.assertTrue(rel.startswith("editions/frozen/"))
            with self.subTest(rel=rel):
                res, created = self.tampered(rel, edition)
                self.assertEqual(res.returncode, 4)
                self.assertFalse(created)


class ProvenanceTest(unittest.TestCase):
    """記録された入力が、その版の Git の blob と同じ内容である（ZIP から取り出した生成物ではない）"""

    def test_inputs_match_recorded_sha_and_git_blob(self):
        for edition, spec in EDITIONS["editions"].items():
            for target, item in spec["inputs"].items():
                with self.subTest(edition=edition, target=target):
                    data = (PROJECT_DIR / item["path"]).read_bytes()
                    self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"])
                    if item.get("git"):
                        self.assertEqual(git_blob_id(data), item["git"]["blob"])
                        self.assertEqual(len(item["git"]["commit"]), 40)

    def test_old_editions_have_full_git_provenance(self):
        for edition in ("1.1", "1.2"):
            for target, item in EDITIONS["editions"][edition]["inputs"].items():
                with self.subTest(edition=edition, target=target):
                    self.assertIsNotNone(item.get("git"))

    def test_only_differing_inputs_are_frozen(self):
        frozen = sorted(p.name for p in (PROJECT_DIR / "editions" / "frozen").iterdir())
        self.assertEqual(frozen, ["C1_cybersecurity_starter.f8280418.ipynb", "C1_real_data_extension.e9212461.ipynb"])


class ModuleApiTest(unittest.TestCase):
    """build_addon_package.py が使う名前と ALLOWLIST（v1.1 の 13 ファイル）が変わっていない"""

    def test_names_kept(self):
        spec = importlib.util.spec_from_file_location("bsp_api_check", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
        for name in ("ALLOWLIST", "EXTENSION_NOTEBOOK", "FORBIDDEN_WORDS", "PROJECT_DIR", "REAL_DATA_FILES", "ZIP_DATE",
                     "checked_source", "clean_notebook", "verify_extension", "verify", "apply_v12_text"):
            self.assertTrue(hasattr(module, name), name)
        self.assertEqual(module.ALLOWLIST, V11_ALLOWLIST)
        self.assertEqual(module.ZIP_DATE, (2026, 1, 1, 0, 0, 0))

    def test_editions_and_teacher_files_not_distributed(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(build("--edition", "1.3", "--output-dir", tmp).returncode, 0)
            with zipfile.ZipFile(Path(tmp) / f"{PACKAGE}.zip") as z:
                for name in z.namelist():
                    for word in ("editions/", "figures/", "figure_sources/", "figure_manifest", "FIGURE_SOURCES", "scripts/", "tests/"):
                        self.assertNotIn(word, name)


if __name__ == "__main__":
    unittest.main()
