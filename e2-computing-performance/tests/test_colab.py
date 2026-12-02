"""Colab の利用の手順に関係する部分のテスト（Colab がなくても実行できる）。

- Notebook の設定のセルの ZIP の安全な展開（_safe_unzip）が、危険な ZIP を拒否するか
- 設定のセルが、外部への接続・インストール・Google Drive のマウント・認証をしないか（ソースの検査）
- 今のカーネルの関数でテストする仕組み（set_namespace）が、保存されたファイルより優先されるか
"""

import ast
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from tests import notebook_tasks


def _setup_cell():
    nb = json.loads(Path(notebook_tasks.NOTEBOOK).read_text(encoding="utf-8"))
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "code" and "SELECTED_ROUTES = " in src and "def _safe_unzip" in src:
            return src
    raise AssertionError("設定のセル（SELECTED_ROUTES と _safe_unzip）が見つかりません")


def _load_safe_unzip():
    tree = ast.parse(_setup_cell())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_safe_unzip")
    ns = {}
    exec("import zipfile\nfrom pathlib import Path, PurePosixPath\n" + ast.unparse(fn), ns)
    return ns["_safe_unzip"]


class TestSetupCell(unittest.TestCase):
    def test_no_network_install_drive_auth(self):
        src = _setup_cell()
        for word in ("pip install", "!pip", "subprocess", "drive.mount", "urllib", "requests", "wget", "curl", "git clone", "auth.authenticate_user",
                     "getpass", "os.system"):
            self.assertNotIn(word, src, word)

    def test_safe_unzip(self):
        unzip = _load_safe_unzip()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ok = root / "ok.zip"
            with zipfile.ZipFile(ok, "w") as zf:
                zf.writestr("e2-computing-performance-starter/perfenv.py", "# x")
            self.assertEqual(unzip(ok, root / "out"), 1)
            with self.assertRaises(RuntimeError):
                unzip(ok, root / "out")          # 既にあるファイルは上書きしない
            for i, name in enumerate(["../evil.py", "/abs.py", "C:/x.py"]):
                bad = root / f"bad{i}.zip"
                with zipfile.ZipFile(bad, "w") as zf:
                    zf.writestr("safe.py", "s")
                    zf.writestr(name, "x")
                with self.assertRaises(RuntimeError, msg=name):
                    unzip(bad, root / f"o{i}")
                self.assertFalse((root / f"o{i}" / "safe.py").exists())
            link = root / "link.zip"
            with zipfile.ZipFile(link, "w") as zf:
                info = zipfile.ZipInfo("lnk")
                info.external_attr = 0o120777 << 16
                zf.writestr(info, "/etc/passwd")
            with self.assertRaises(RuntimeError):
                unzip(link, root / "ol")


class TestNamespaceOverride(unittest.TestCase):
    def tearDown(self):
        notebook_tasks.set_namespace(None)

    def test_kernel_functions_win(self):
        def linear_search(a, key):
            return ("kernel", 0)
        notebook_tasks.set_namespace({"linear_search": linear_search, "unrelated": 1})
        self.assertEqual(notebook_tasks.student.linear_search([1], 1), ("kernel", 0))
        self.assertNotIn("unrelated", notebook_tasks.load_namespace())
        notebook_tasks.set_namespace(None)
        self.assertIsNot(notebook_tasks.load_namespace().get("linear_search"), linear_search)

    def test_fallback_names_match_notebook(self):
        self.assertEqual(notebook_tasks.task_names(), notebook_tasks.ALL_NAMES)

    def test_task_names(self):
        names = notebook_tasks.task_names()
        self.assertEqual(names[:2], ["StackBase", "QueueBase"])
        self.assertEqual(len(names), 2 + 37)
        self.assertEqual(len(set(names)), len(names))


if __name__ == "__main__":
    unittest.main()
