# C-1：リアルデータ発展演習（v1.2 候補）のテスト
#
# - データ検証（scripts/validate_real_data.py）：正しいデータに合格し、意図的に壊したデータを拒否すること
# - 前処理の再現性（scripts/preprocess_c1_real.py --check）：原本と salt がある教員環境だけで実行
#   （環境変数 C1_REAL_RAW_DIR・C1_REAL_SALT_FILE。なければスキップ）
# - 配布物：既定は v1.1 と同じ ZIP、--with-real-data で追加ファイルが入ること
# - アドオン：導入・再導入（冪等）・衝突時の中止・既存ファイルの保全
# - 発展演習 Notebook：生成の再現性、未実装のひな形、学生の初期状態で最後まで実行できること

import csv
import hashlib
import importlib.util
import io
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
SCRIPTS = PROJECT_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS))
import validate_real_data  # noqa: E402

V11_SHA256 = "d464ff2e5f21dbdc4d8718f45d137a0855179389185444cc4639af36883efd23"
SIZE_LIMIT = 15_000_000   # C1 v1.2 候補に限り教員が承認した暫定上限（展開後のバイト数。2026-12-04）
CAN_EXECUTE = all(importlib.util.find_spec(m) for m in ("nbformat", "nbclient", "ipykernel"))
RAW_DIR = os.environ.get("C1_REAL_RAW_DIR")
SALT_FILE = os.environ.get("C1_REAL_SALT_FILE")


def run(*args, cwd=PROJECT_DIR):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


class RealDataValidationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.clean = Path(cls.tmp.name) / "clean"
        for rel in list(validate_real_data.FILES) + [validate_real_data.MANIFEST_NAME]:
            dest = cls.clean / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(PROJECT_DIR / "data" / rel, dest)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def broken_copy(self, rel, edit):
        """clean のコピーを作り、rel の CSV の行を edit(rows) で書き換える"""
        target = Path(self.tmp.name) / f"broken_{self.id().split('.')[-1]}"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(self.clean, target)
        path = target / rel
        rows = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8"), newline="")))
        edit(rows)
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows)
        path.write_text(buf.getvalue(), encoding="utf-8")
        return target

    def assert_rejected(self, rel, edit, expected_text):
        errors, _ = validate_real_data.validate(self.broken_copy(rel, edit))
        self.assertTrue(errors, "壊したデータが合格してしまった")
        self.assertTrue(any(expected_text in e for e in errors), errors)

    def test_repository_data_passes(self):
        errors, entries = validate_real_data.validate(PROJECT_DIR / "data")
        self.assertEqual(errors, [])
        self.assertEqual(entries["c1a/network_flows_small.csv"]["rows"], 3301)
        self.assertEqual(entries["c1c/web_access_log_extended.csv"]["label_counts"], {"unknown": 36221})

    def test_total_size_within_limit(self):
        total = sum((PROJECT_DIR / "data" / rel).stat().st_size for rel in validate_real_data.FILES)
        self.assertLess(total, SIZE_LIMIT)

    def test_nasa_has_no_client_column(self):
        for rel in ("c1c/web_access_log_small.csv", "c1c/web_access_log_extended.csv"):
            header = (PROJECT_DIR / "data" / rel).read_text(encoding="utf-8").splitlines()[0].split(",")
            self.assertNotIn("src_ip", header)
            self.assertFalse(any("client" in h or "host" in h for h in header), header)

    def test_evaluation_and_traffic_ids_are_separate(self):
        errors, entries = validate_real_data.validate(PROJECT_DIR / "data")
        self.assertEqual(errors, [])
        self.assertEqual(entries["c1a/network_flows_window.csv"]["rows"], 24560)
        text = (PROJECT_DIR / "data" / "c1a/network_flows_window.csv").read_text(encoding="utf-8")
        self.assertNotIn("host-", text)
        self.assertNotIn("node-", (PROJECT_DIR / "data" / "c1a/network_flows_extended.csv").read_text(encoding="utf-8"))

    def test_rejects_unknown_label_value(self):
        def edit(rows):
            rows[5][rows[0].index("label")] = "normal"
        self.assert_rejected("c1a/network_flows_small.csv", edit, "label の値が想定外")

    def test_rejects_unknown_relabelled_as_benign(self):
        def edit(rows):
            i = next(k for k, r in enumerate(rows) if r[rows[0].index("label")] == "unknown")
            rows[i][rows[0].index("label")] = "benign"
        self.assert_rejected("c1a/network_flows_small.csv", edit, "label と ctu_label が一致しません")

    def test_rejects_raw_ip_address(self):
        def edit(rows):
            rows[3][rows[0].index("src_ip")] = "147.32.84.165"
        self.assert_rejected("c1a/network_flows_extended.csv", edit, "IPv4")

    def test_rejects_url_query_and_email(self):
        def edit(rows):
            rows[2][rows[0].index("url")] = "/cgi-bin/x?q=secret"
            rows[3][rows[0].index("url")] = "/mail/someone@example.com"
        errors, _ = validate_real_data.validate(self.broken_copy("c1c/web_access_log_small.csv", edit))
        self.assertTrue(any("url の形" in e for e in errors), errors)
        self.assertTrue(any("メールアドレス" in e for e in errors), errors)

    def test_rejects_client_column_readded(self):
        def edit(rows):
            for i, r in enumerate(rows):
                r.insert(3, "src_ip" if i == 0 else "piweba3y.prodigy.com")
        errors, _ = validate_real_data.validate(self.broken_copy("c1c/web_access_log_small.csv", edit))
        self.assertTrue(any("列名が違います" in e for e in errors), errors)

    def test_rejects_hostname_in_url(self):
        def edit(rows):
            rows[4][rows[0].index("url")] = "/piweba3y.prodigy.com/index.html"
        self.assert_rejected("c1c/web_access_log_small.csv", edit, "ドメイン名")

    def test_rejects_personal_directory_name_in_url(self):
        def edit(rows):
            rows[4][rows[0].index("url")] = "/~downs/home.html"
        self.assert_rejected("c1c/web_access_log_small.csv", edit, "個人のディレクトリ名")

    def test_redacted_user_directory_is_accepted(self):
        text = (PROJECT_DIR / "data" / "c1c/web_access_log_extended.csv").read_text(encoding="utf-8")
        self.assertIn("/~user/", text)
        self.assertNotRegex(text, r"/~(?!user/)")

    def test_rejects_evaluation_id_in_traffic_dataset(self):
        def edit(rows):
            rows[3][rows[0].index("src_ip")] = "host-00341"
        self.assert_rejected("c1a/network_flows_window.csv", edit, "匿名 ID の形ではありません")

    def test_rejects_time_outside_traffic_window(self):
        def edit(rows):
            rows[-1][rows[0].index("timestamp")] = "2011-08-18T15:55:30.000000"
        self.assert_rejected("c1a/network_flows_window.csv", edit, "時間窓の外")

    def test_rejects_infinity_and_nan(self):
        def edit(rows):
            rows[2][rows[0].index("duration")] = "inf"
            rows[3][rows[0].index("duration")] = "nan"
        self.assert_rejected("c1a/network_flows_small.csv", edit, "duration が不正")

    def test_rejects_port_out_of_range_and_non_integer(self):
        def edit(rows):
            rows[2][rows[0].index("dst_port")] = "70000"
            rows[3][rows[0].index("src_port")] = "0x0303"
        errors, _ = validate_real_data.validate(self.broken_copy("c1a/network_flows_small.csv", edit))
        self.assertTrue(any("範囲が不正" in e for e in errors), errors)
        self.assertTrue(any("整数ではありません" in e for e in errors), errors)

    def test_rejects_unsorted_time_and_bad_time(self):
        def edit(rows):
            rows[10][rows[0].index("timestamp")] = "2011-08-18T15:30:00.000000"
            rows[11][rows[0].index("timestamp")] = "2011/08/18 15:47"
        errors, _ = validate_real_data.validate(self.broken_copy("c1a/network_flows_small.csv", edit))
        self.assertTrue(any("昇順ではありません" in e for e in errors), errors)
        self.assertTrue(any("timestamp が読めません" in e for e in errors), errors)

    def test_rejects_timezone_change(self):
        def edit(rows):
            c = rows[0].index("timestamp")
            rows[1][c] = rows[1][c].replace("-04:00", "+09:00")
        self.assert_rejected("c1c/web_access_log_small.csv", edit, "-04:00 ではありません")

    def test_rejects_duplicate_row(self):
        def edit(rows):
            dup = list(rows[1])
            rows.insert(2, dup)
            for i, r in enumerate(rows[1:], start=1):
                r[0] = str(i)
        self.assert_rejected("c1a/network_flows_small.csv", edit, "重複")

    def test_rejects_removed_row_via_manifest(self):
        def edit(rows):
            del rows[-1]
        self.assert_rejected("c1c/web_access_log_extended.csv", edit, "real_data_manifest.json と一致しません")

    def test_rejects_column_change(self):
        def edit(rows):
            for r in rows:
                del r[-1]
        self.assert_rejected("c1e/data_transfer_small.csv", edit, "列名が違います")

    def test_rejects_small_not_in_extended(self):
        def edit(rows):
            rows[1][rows[0].index("byte_count")] = str(int(rows[1][rows[0].index("byte_count")]) + 1)
        self.assert_rejected("c1a/network_flows_small.csv", edit, "Extended にない、または内容が違います")

    def test_rejects_transfer_not_matching_flows(self):
        def edit(rows):
            rows[1][rows[0].index("byte_count")] = "0"
        self.assert_rejected("c1e/data_transfer_small.csv", edit, "同じフローではありません")

    def test_cli_exit_code(self):
        res = run(SCRIPTS / "validate_real_data.py")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        broken = self.broken_copy("c1a/network_flows_small.csv", lambda rows: rows[1].__setitem__(1, "bad"))
        res = run(SCRIPTS / "validate_real_data.py", "--data-dir", broken)
        self.assertEqual(res.returncode, 1)


@unittest.skipUnless(RAW_DIR and SALT_FILE, "原本と salt（教員環境）がないため、前処理の再現性テストをスキップ")
class PreprocessReproducibilityTest(unittest.TestCase):
    def test_check_matches_twice(self):
        for _ in range(2):
            res = run(SCRIPTS / "preprocess_c1_real.py", "--raw-dir", RAW_DIR, "--salt-file", SALT_FILE, "--check")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("一致", res.stdout)


class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        # Phase 1.6b（教員承認 B-3）：版を明示する（既定は開発中の最新版になったため）。期待値・検査内容は変えていない
        for args, sub in ((["--edition", "1.1", "--output-dir"], "v11"), (["--edition", "1.2", "--with-real-data", "--output-dir"], "v12"),):
            res = run(SCRIPTS / "build_student_package.py", *args, cls.out / sub)
            assert res.returncode == 0, res.stdout + res.stderr
        res = run(SCRIPTS / "build_addon_package.py", "--output-dir", cls.out / "addon")
        assert res.returncode == 0, res.stdout + res.stderr
        cls.addon = cls.out / "addon" / "c1-real-data-addon.zip"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def zip_names(self, path):
        with zipfile.ZipFile(path) as zf:
            return {n.split("/", 1)[1] for n in zf.namelist()}

    def test_default_package_reproduces_v11(self):
        data = (self.out / "v11" / "c1-cybersecurity-starter.zip").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), V11_SHA256)

    def test_full_package_contents(self):
        names = self.zip_names(self.out / "v12" / "c1-cybersecurity-starter.zip")
        self.assertEqual(len(names), 22)
        self.assertIn("data/c1a/network_flows_window.csv", names)
        self.assertIn("C1_real_data_extension.ipynb", names)
        self.assertIn("data/c1c/web_access_log_extended.csv", names)
        self.assertFalse(any("raw" in n or "solutions" in n or n.endswith((".py", ".gz", ".binetflow")) for n in names))

    def test_addon_contains_only_new_files(self):
        names = self.zip_names(self.addon)
        self.assertEqual(len(names), 10)   # 追加 9 ファイル＋ADDON_MANIFEST.json（検証用。導入はされない）
        self.assertIn("ADDON_MANIFEST.json", names)
        self.assertNotIn("C1_cybersecurity_starter.ipynb", names)   # 基本 Notebook は上書きしない
        with zipfile.ZipFile(self.addon) as zf:
            manifest = json.loads(zf.read("c1-real-data-addon/ADDON_MANIFEST.json"))
        self.assertFalse(set(names) & set(manifest["protected_files"]))
        self.assertEqual(manifest["requires"]["package_sha256"], V11_SHA256)

    def test_full_package_size_within_limit(self):
        with zipfile.ZipFile(self.out / "v12" / "c1-cybersecurity-starter.zip") as zf:
            self.assertLessEqual(sum(i.file_size for i in zf.infolist()), SIZE_LIMIT)

    def test_full_package_main_notebook_text_only(self):
        """フル版の基本 Notebook：説明文（Markdown）だけが更新され、コードセルは v1.1 と同じ"""
        with zipfile.ZipFile(self.out / "v12" / "c1-cybersecurity-starter.zip") as zf:
            v12 = json.loads(zf.read("c1-cybersecurity-starter/C1_cybersecurity_starter.ipynb"))
        with zipfile.ZipFile(self.out / "v11" / "c1-cybersecurity-starter.zip") as zf:
            v11 = json.loads(zf.read("c1-cybersecurity-starter/C1_cybersecurity_starter.ipynb"))
        code = lambda nb: [(c.get("id"), c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
        self.assertEqual(code(v12), code(v11))
        self.assertEqual(len(v12["cells"]), len(v11["cells"]))
        md12 = "\n".join("".join(c["source"]) for c in v12["cells"] if c["cell_type"] == "markdown")
        self.assertNotIn("CIC-IDS2017", md12)
        self.assertNotIn("準備中", md12)
        self.assertIn("CTU-13", md12)
        changed = sum(a["source"] != b["source"] for a, b in zip(v11["cells"], v12["cells"]))
        self.assertEqual(changed, 6)   # 置き換えた Markdown セルの数

    def make_student_repo(self, name):
        """v1.1 の配布物から学生 repository と同じ形の Git の作業コピーを作る"""
        repo = self.out / name
        if repo.exists():
            shutil.rmtree(repo)
        shutil.copytree(self.out / "v11" / "c1-cybersecurity-starter", repo)
        (repo / "STUDENT_WORK.md").write_text("学生の作業\n", encoding="utf-8")
        git(repo, "init", "-q", "-b", "main")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", "-A")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "init")
        return repo

    def install(self, repo, *extra):
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        return subprocess.run([sys.executable, SCRIPTS / "install_addon.py", "--addon", self.addon, "--repo", repo,
                               *extra], capture_output=True, text=True, env=env)

    def tracked(self, repo):
        return {p: hashlib.sha256((repo / p).read_bytes()).hexdigest()
                for p in git(repo, "ls-files").split("\n") if p}

    def test_dry_run_changes_nothing(self):
        repo = self.make_student_repo("dry")
        head, before = git(repo, "rev-parse", "HEAD"), self.tracked(repo)
        res = self.install(repo)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("追加 9 件", res.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(self.tracked(repo), before)
        self.assertEqual(git(repo, "status", "--porcelain"), "")

    def test_apply_then_reapply_is_idempotent(self):
        repo = self.make_student_repo("apply")
        before = self.tracked(repo)
        res = self.install(repo, "--apply")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        after = self.tracked(repo)
        for p, h in before.items():
            self.assertEqual(after[p], h, f"既存のファイルが変わった: {p}")
        self.assertEqual(len(after) - len(before), 9)
        self.assertNotIn("ADDON_MANIFEST.json", after)
        self.assertEqual(git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip(), "addon/c1-real-data-v1.2")
        head = git(repo, "rev-parse", "HEAD")
        res = self.install(repo, "--apply")   # 2 回目：同じ内容は飛ばし、何も変更しない
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("同じ内容のため飛ばす 9 件", res.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)

    def test_conflict_stops_without_changes(self):
        repo = self.make_student_repo("conflict")
        (repo / "C1_real_data_extension.ipynb").write_text("学生が作った同じ名前のファイル\n", encoding="utf-8")
        git(repo, "add", "-A")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "student")
        head, before = git(repo, "rev-parse", "HEAD"), self.tracked(repo)
        res = self.install(repo, "--apply")
        self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
        self.assertIn("衝突", res.stdout)
        self.assertEqual(git(repo, "rev-parse", "HEAD"), head)
        self.assertEqual(self.tracked(repo), before)
        self.assertEqual(git(repo, "branch", "--list", "addon/c1-real-data-v1.2").strip(), "")

    def test_dirty_tree_is_refused(self):
        repo = self.make_student_repo("dirty")
        (repo / "STUDENT_WORK.md").write_text("未コミットの変更\n", encoding="utf-8")
        res = self.install(repo, "--apply")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("未コミットの変更", res.stdout + res.stderr)

    def test_tampered_zip_is_refused(self):
        repo = self.make_student_repo("tamper")
        res = self.install(repo, "--addon-sha256", "0" * 64)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SHA-256", res.stdout + res.stderr)


@unittest.skipUnless(importlib.util.find_spec("nbformat"), "nbformat がないためスキップ")
class ExtensionNotebookTest(unittest.TestCase):
    def setUp(self):
        import nbformat
        self.nb = nbformat.read(PROJECT_DIR / "C1_real_data_extension.ipynb", as_version=4)

    def test_regenerated_notebook_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "x.ipynb"
            res = run(SCRIPTS / "build_extension_notebook.py", "--output", out)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(out.read_bytes(), (PROJECT_DIR / "C1_real_data_extension.ipynb").read_bytes())

    def test_no_outputs_and_stubs_unimplemented(self):
        sources = [c.source for c in self.nb.cells if c.cell_type == "code"]
        self.assertTrue(all(not c.get("outputs") for c in self.nb.cells if c.cell_type == "code"))
        for name in ("count_per_minute", "max_in_sliding_window", "first_alert_time"):
            cell = next(s for s in sources if f"def {name}(" in s)
            self.assertIn('raise NotImplementedError("学生実装課題")', cell)

    def test_no_reference_solutions(self):
        path = PROJECT_DIR / "solutions" / "reference_solutions.py"
        if not path.exists():
            self.skipTest("参照実装がない環境")
        spec = importlib.util.spec_from_file_location("reference_solutions", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        text = "\n".join(c.source for c in self.nb.cells)
        for name, code in module.SOLUTIONS.items():
            self.assertNotIn("\n".join(code.strip().splitlines()[1:]), text, name)

    def test_no_network_access_in_code(self):
        code_text = "\n".join(c.source for c in self.nb.cells if c.cell_type == "code")
        for word in ("import urllib", "import requests", "import socket", "http.client", "urlopen", "pip install"):
            self.assertNotIn(word, code_text)

    # 基本課題の Notebook・学生向け文書の保護（Phase 1.6c で改訂。以前は `git diff --quiet main` で比べていたが、
    # main は動く基準で、Git のない場所では 129 で失敗し、v1.3 の承認済みの変更（B-4）とも区別できなかった）。
    # 保護を 3 つに分けて、固定した SHA-256（省略しない 64 桁）と比べる。値を変えるには教員の承認が必要。
    PROTECTED_DOCS = {   # v1.1・v1.2・v1.3 で同じ（学生向け文書は Visual Learning Edition でも変えない）
        "README.md": "9f6208b4387fa1cd04841259a46aaadb1fb5019d53e57ae6ec956e9ce990248c",
        "TASKS.md": "b3486fd269155f5400f8843bd7fe4da49823c0732e92c57b77564cd95c946a41",
        "data/README.md": "156514c69c4ee0f116dfe90557f78e1abf393c97ed5ac45d0af6cb50a06e95ae",
        "data/data_dictionary.md": "ec6a5a679b259cba5d5c566d5b1e9fe685825ecd5a37be21fd52b17f7af11cba",
    }
    V12_MAIN_NOTEBOOK = ("editions/frozen/C1_cybersecurity_starter.f8280418.ipynb",   # v1.1・v1.2 の正式版（Git 0a93c18 と同じ）
                         "f8280418303b2f6bb3dfe6f65386e17752056025e9e75f528f64e4a3d265f39c")
    V13_MAIN_NOTEBOOK = "1af06dab3fb38ec6439083df313ac1c1344f0c9f3891a3004d64ba7900d7bb63"   # v1.3 の正本（B-4、Colab 検証済み候補の入力）

    def _sha(self, rel):
        return hashlib.sha256((PROJECT_DIR / rel).read_bytes()).hexdigest()

    def test_released_main_notebook_and_docs_preserved(self):
        # (1) 旧版の保護：正式版 v1.1・v1.2 の基本 Notebook（保存した版）と学生向け文書が、正式版のときのまま
        path, want = self.V12_MAIN_NOTEBOOK
        self.assertEqual(self._sha(path), want, "v1.1・v1.2 の基本 Notebook（editions/frozen）が変わっています")
        for rel, want in self.PROTECTED_DOCS.items():
            self.assertEqual(self._sha(rel), want, f"{rel}（学生向け文書）が正式版から変わっています")

    def test_main_notebook_is_approved_v13_canonical(self):
        # (1') v1.3 の基本 Notebook は、教員が承認した正本（図表入り）と同じバイト列。
        # v1.2 から許可した変更だけであることは tests/test_notebook_integrity.py が確かめる
        self.assertEqual(self._sha("C1_cybersecurity_starter.ipynb"), self.V13_MAIN_NOTEBOOK,
                         "基本課題の Notebook が承認済みの v1.3 の正本から変わっています")

    def test_main_notebook_unchanged_by_extension(self):
        # (2) 発展 Notebook を生成しても、基本 Notebook・学生向け文書は変わらない（生成は一時フォルダへ）
        watched = ["C1_cybersecurity_starter.ipynb", *self.PROTECTED_DOCS]
        before = {rel: self._sha(rel) for rel in watched}
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run([sys.executable, "-B", str(SCRIPTS / "build_extension_notebook.py"), "--output", str(Path(tmp) / "ext.ipynb")],
                                 cwd=PROJECT_DIR, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            self.assertEqual(res.returncode, 0, res.stderr[-2000:])
            self.assertTrue((Path(tmp) / "ext.ipynb").exists())
        self.assertEqual({rel: self._sha(rel) for rel in watched}, before, "発展 Notebook の生成で基本 Notebook・学生向け文書が変わりました")

    @unittest.skipUnless(CAN_EXECUTE, "nbclient・ipykernel がないため実行テストをスキップ")
    def test_runs_in_initial_student_state_offline(self):
        import nbformat
        from nbclient import NotebookClient
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "data").symlink_to(PROJECT_DIR / "data")
            shutil.copy(PROJECT_DIR / "C1_cybersecurity_starter.ipynb", work)
            nb = nbformat.read(PROJECT_DIR / "C1_real_data_extension.ipynb", as_version=4)
            NotebookClient(nb, timeout=600, kernel_name="python3",
                           resources={"metadata": {"path": str(work)}}).execute()
            text = "\n".join(o.get("text", "") for c in nb.cells for o in c.get("outputs", []))
            self.assertFalse(any(o.get("output_type") == "error" for c in nb.cells for o in c.get("outputs", [])))
            self.assertIn("[未実装]", text)
            self.assertNotIn("[エラー]", text)
            self.assertIn("network_flows_small.csv", text)


if __name__ == "__main__":
    unittest.main()
