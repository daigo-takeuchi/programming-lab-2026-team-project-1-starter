"""リアルデータ発展演習アドオン（build_addon_package.py・install_addon.py）のテスト

一時フォルダに「v1.1 を導入して学生が編集した」模擬 repository を作り、アドオンを追加する。
実際の学生 repository・GitHub には一切触れない。push しないことも確かめる（remote を設定しない）。
実行：<python> -m unittest tests.test_f1_addon_distribution
"""

import hashlib
import importlib.util
import json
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
INSTALL = PROJECT_DIR / "scripts" / "install_addon.py"
CAN_EXECUTE = all(importlib.util.find_spec(m) for m in ("nbformat", "nbclient", "ipykernel"))
ENV = dict(os.environ, GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.invalid",
           GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.invalid")
# v1.1 に含まれていたファイル（模擬 repository に置く。中身は現在の教材リポジトリのもの）
V11_FILES = ["F1_life_planning_starter.ipynb", "README.md", "TASKS.md", "requirements.txt", "data/README.md",
             "data/data_dictionary.md", "data/dataset_sources.md", "data/f1a/career_options_tiny.csv",
             "data/f1b/work_options_tiny.csv", "data/f1b/household_scenarios_tiny.csv",
             "data/f1c/housing_options_tiny.csv", "data/f1d/family_members_tiny.csv",
             "data/f1d/transfer_scenarios_tiny.csv", "data/f1a/salary_by_age_small.csv",
             "data/f1b/household_expenses_small.csv", "data/f1d/household_assets_small.csv",
             "data/f1d/learning_cost_small.csv"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=ENV, check=True).stdout


class AddonTestBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dist = Path(cls.tmp.name) / "dist"
        res = subprocess.run([sys.executable, str(BUILD), "--output-dir", str(cls.dist)], capture_output=True, text=True)
        assert res.returncode == 0, res.stdout + res.stderr
        cls.zip = cls.dist / "f1-real-data-addon.zip"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def make_repo(self, edit_student_notebook=True):
        repo = Path(tempfile.mkdtemp(dir=self.tmp.name)) / "student-repo"
        for rel in V11_FILES:
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PROJECT_DIR / rel, repo / rel)
        (repo / "STARTER_ORIGIN.md").write_text("starter v1.1\n", encoding="utf-8")
        git(repo.parent, "init", "-q", "-b", "main", str(repo))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "starter v1.1")
        if edit_student_notebook:                    # 学生が Notebook とメモを編集してコミットした状態
            nb = json.loads((repo / "F1_life_planning_starter.ipynb").read_text(encoding="utf-8"))
            nb["cells"].append({"cell_type": "markdown", "metadata": {}, "id": "student-note",
                                "source": ["チームのメモ（学生が追加）"]})
            (repo / "F1_life_planning_starter.ipynb").write_text(json.dumps(nb, ensure_ascii=False), encoding="utf-8")
            (repo / "team_notes.md").write_text("学生のメモ\n", encoding="utf-8")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "student work")
        return repo

    def install(self, repo, *extra):
        return subprocess.run([sys.executable, str(INSTALL), "--addon", str(self.zip), "--repo", str(repo), *extra],
                              capture_output=True, text=True, env=ENV)


class TestAddonPackage(AddonTestBase):
    def test_reproducible_and_add_only(self):
        other = Path(self.tmp.name) / "dist2"
        subprocess.run([sys.executable, str(BUILD), "--output-dir", str(other)], check=True, capture_output=True)
        self.assertEqual(sha(self.zip), sha(other / "f1-real-data-addon.zip"))
        with zipfile.ZipFile(self.zip) as zf:
            names = {n.split("/", 1)[1] for n in zf.namelist()}
            manifest = json.loads(zf.read("f1-real-data-addon/ADDON_MANIFEST.json"))
            text = "\n".join(zf.read(n).decode("utf-8") for n in zf.namelist())
        self.assertEqual(names - {"ADDON_MANIFEST.json"}, {f["path"] for f in manifest["files"]})
        self.assertFalse(names & set(V11_FILES))                  # 既存のファイルを含まない
        self.assertIn("F1_real_data_extension.ipynb", names)
        for word in ("/home/", "teacher_private", "solutions/", "reference_solutions", 'raise NotImplementedError("学生実装課題")'):
            self.assertNotIn(word, text)
        self.assertEqual(manifest["requires"]["version"], "v1.1")


class TestAddonInstall(AddonTestBase):
    def test_dry_run_changes_nothing(self):
        repo = self.make_repo()
        head = git(repo, "rev-parse", "HEAD")
        res = self.install(repo)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("dry-run", res.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(git(repo, "status", "--porcelain"), "")
        self.assertEqual(git(repo, "branch", "--list").split(), ["*", "main"])

    def test_apply_adds_files_and_preserves_student_work(self):
        repo = self.make_repo()
        before = {p: sha(repo / p) for p in git(repo, "ls-files").split()}
        main_head = git(repo, "rev-parse", "main")
        res = self.install(repo, "--apply")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(git(repo, "rev-parse", "main"), main_head)        # main は動かない
        self.assertEqual(git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip(), "addon/f1-real-data-v1.2")
        diff = git(repo, "diff", "--name-status", "main", "HEAD").splitlines()
        self.assertTrue(diff and all(line.startswith("A\t") for line in diff), diff)
        self.assertEqual(len(diff), 8)                                      # 追加のみ（v1.2 最終候補で 6 → 8 件）
        for p, h in before.items():                                         # 学生の編集を含む既存ファイルは同じ
            self.assertEqual(sha(repo / p), h, p)
        self.assertIn("チームのメモ", (repo / "F1_life_planning_starter.ipynb").read_text(encoding="utf-8"))
        self.assertEqual(git(repo, "remote"), "")                            # push 先を持たない
        self.assertEqual(git(repo, "rev-list", "--count", "main..HEAD").strip(), "1")

    def test_conflict_aborts_without_changes(self):
        repo = self.make_repo()
        (repo / "data/f1c").mkdir(parents=True, exist_ok=True)
        (repo / "data/f1c/rent_by_floor_area_small.csv").write_text("学生が作った同名のファイル\n", encoding="utf-8")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "student file with same name")
        head = git(repo, "rev-parse", "HEAD")
        res = self.install(repo, "--apply")
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("衝突: data/f1c/rent_by_floor_area_small.csv", res.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(git(repo, "status", "--porcelain"), "")
        self.assertNotIn("addon/", git(repo, "branch", "--list"))
        self.assertEqual((repo / "data/f1c/rent_by_floor_area_small.csv").read_text(encoding="utf-8"), "学生が作った同名のファイル\n")

    def test_dirty_tree_refused(self):
        repo = self.make_repo()
        (repo / "F1_life_planning_starter.ipynb").write_text("{}", encoding="utf-8")    # 未コミットの編集
        res = self.install(repo, "--apply")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("未コミット", res.stdout + res.stderr)
        self.assertEqual((repo / "F1_life_planning_starter.ipynb").read_text(encoding="utf-8"), "{}")

    def test_identical_existing_file_is_skipped_and_second_run_is_noop(self):
        repo = self.make_repo()
        self.assertEqual(self.install(repo, "--apply").returncode, 0)
        head = git(repo, "rev-parse", "HEAD")
        res = self.install(repo, "--apply", "--branch", "addon/second")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("追加 0 件、同じ内容のため飛ばす 8 件", res.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)

    def test_tampered_zip_refused(self):
        repo = self.make_repo()
        bad = Path(self.tmp.name) / "bad.zip"
        shutil.copyfile(self.zip, bad)
        with open(bad, "ab") as f:
            f.write(b"tampered")
        res = subprocess.run([sys.executable, str(INSTALL), "--addon", str(bad), "--addon-sha256", sha(self.zip),
                              "--repo", str(repo)], capture_output=True, text=True, env=ENV)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SHA-256", res.stdout + res.stderr)

    def test_path_traversal_refused(self):
        repo = self.make_repo()
        evil = Path(self.tmp.name) / "evil.zip"
        with zipfile.ZipFile(self.zip) as src, zipfile.ZipFile(evil, "w") as dst:
            for n in src.namelist():
                dst.writestr(n, src.read(n))
            dst.writestr("f1-real-data-addon/../../outside.txt", b"x")
        res = subprocess.run([sys.executable, str(INSTALL), "--addon", str(evil), "--addon-sha256", sha(evil),
                              "--repo", str(repo)], capture_output=True, text=True, env=ENV)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("不正", res.stdout + res.stderr)
        self.assertFalse((repo.parent.parent / "outside.txt").exists())

    @unittest.skipUnless(CAN_EXECUTE, "nbformat・nbclient・ipykernel がない")
    def test_extension_notebook_runs_in_installed_repo(self):
        """アドオン導入後の模擬 repository で、発展演習 Notebook が（学生の関数が未実装でも）エラーなく動く"""
        import nbformat
        from nbclient import NotebookClient
        repo = self.make_repo()
        self.assertEqual(self.install(repo, "--apply").returncode, 0)
        nb = nbformat.read(repo / "F1_real_data_extension.ipynb", as_version=4)
        NotebookClient(nb, timeout=600, kernel_name="python3",
                       resources={"metadata": {"path": str(repo)}}).execute()
        # stream 出力はそのままつなぐ（1 回の print が複数の出力に分かれても行の途中に改行を入れない）
        text = "".join(o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []))
        self.assertIn("家賃        2160 行", text)
        self.assertIn("[未実装]", text)
        self.assertIn("未実装        free_hours", text)
        self.assertEqual(git(repo, "status", "--porcelain"), "")          # 実行してもファイルを書き換えない


if __name__ == "__main__":
    unittest.main()
