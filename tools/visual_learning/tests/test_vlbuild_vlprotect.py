"""vlbuild（再生成＋図表の埋め込み）と vlprotect（教材の保護検査）の単体テスト（Phase 2.0 共通基盤）

実行: python -m unittest discover -s tools/visual_learning/tests
"""
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import vlbuild  # noqa: E402
import vlembed  # noqa: E402
import vlprotect  # noqa: E402

GEN = textwrap.dedent('''
    import hashlib, json, sys
    out = sys.argv[sys.argv.index("--output") + 1]
    cells = [{"cell_type": "markdown", "id": "cell-001", "metadata": {}, "source": "# 見出し"},
             {"cell_type": "code", "id": "cell-002", "metadata": {}, "source": "x = 1", "outputs": [], "execution_count": None}]
    fp = hashlib.sha256(json.dumps([[c["cell_type"], c["source"]] for c in cells], ensure_ascii=False).encode()).hexdigest()
    nb = {"cells": cells, "metadata": {"t_generator": {"source_fingerprint": fp}}, "nbformat": 4, "nbformat_minor": 5}
    open(out, "w", encoding="utf-8").write(json.dumps(nb, indent=1, ensure_ascii=False) + "\\n")
''')


def make_topic(d: Path):
    (d / "scripts").mkdir(parents=True)
    (d / "scripts" / "gen.py").write_text(GEN, encoding="utf-8")
    (d / "tables").mkdir()
    (d / "tables" / "T-Tab01.md").write_text("| a | b |\n| --- | --- |\n| 1 | 2 |\n", encoding="utf-8")
    (d / "data").mkdir()
    subprocess.run([sys.executable, str(d / "scripts" / "gen.py"), "--output", str(d / "nb.ipynb")], check=True)
    anchor = vlembed.source_sha({"source": "# 見出し"})
    m = {"schema": "visual-learning-manifest/1", "topic": "T",
         "notebooks": {"main": {"source": "nb.ipynb", "prototype": "nb.ipynb",
                                "build": {"command": ["scripts/gen.py", "--output", "{out}"], "generator_key": "t_generator"}}},
         "items": [{"id": "T-Tab01", "notebook": "main", "type": "table", "anchor_cell_id": "cell-001", "anchor_source_sha256": anchor,
                    "title": "表", "markdown_file": "tables/T-Tab01.md", "kind": "表", "caption": "", "source_license": ""}]}
    (d / "figure_manifest.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")


class TestVlbuild(unittest.TestCase):

    def test_build_check_and_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "topic"
            make_topic(d)
            args = ["--topic-dir", str(d), "--notebook", "main", "--python", sys.executable]
            self.assertEqual(vlbuild.main(args), 0)                       # 図表のない Notebook → 図表入りに
            nb = vlembed.load_nb(d / "nb.ipynb")
            self.assertEqual([c["id"] for c in nb["cells"]], ["cell-001", "vl-t-tab01", "cell-002"])
            self.assertEqual(vlbuild.main(args + ["--check"]), 0)          # 再生成の再現性
            self.assertEqual(vlbuild.main(args), 0)                       # vl セルがあっても、それ以外が未編集なら上書きできる
            nb["cells"][2]["source"] = "x = 2"                             # 手で編集すると上書きしない
            (d / "nb.ipynb").write_text(vlembed.dump_nb(nb), encoding="utf-8")
            with self.assertRaises(vlbuild.BuildError):
                vlbuild.main(args)
            self.assertEqual(vlbuild.main(args + ["--check"]), 1)

    def test_overwrite_problem_outputs(self):
        nb = {"cells": [{"cell_type": "code", "source": "x", "outputs": [{"output_type": "stream"}], "execution_count": 1}], "metadata": {}}
        self.assertIn("実行結果", vlbuild.overwrite_problem(nb, None))


class TestVlprotectMask(unittest.TestCase):

    def test_viz_only_changes_are_masked(self):
        a = "def f(n):\n    r = n * 2\n    viz.plot(r, title='a')\n    return r\n"
        b = "def f(n):\n    r = n * 2\n    viz.plot(r, title=viz.label('題', 'title'))\n    return r\nFONT = viz.setup()\n"
        self.assertEqual(vlprotect.masked(a, ["viz"]), vlprotect.masked(b, ["viz"]))

    def test_computation_change_is_detected(self):
        a = "def f(n):\n    r = n * 2\n    viz.plot(r)\n    return r\n"
        b = "def f(n):\n    r = n * 3\n    viz.plot(r)\n    return r\n"
        self.assertNotEqual(vlprotect.masked(a, ["viz"]), vlprotect.masked(b, ["viz"]))

    def test_viz_result_used_in_computation_is_not_masked(self):
        a = "r = 1\n"
        b = "r = viz.scale(1) + 1\n"
        self.assertNotEqual(vlprotect.masked(a, ["viz"]), vlprotect.masked(b, ["viz"]))

    def test_signatures_and_todo(self):
        code = "def g(a, b=2):\n    # TODO: 実装\n    raise NotImplementedError('x')\n"
        self.assertEqual(vlprotect.signatures(code), {"g": "a, b=2"})
        self.assertEqual(len(vlprotect.todo_lines(code)), 1)
        self.assertEqual(vlprotect.n_not_impl(code), 1)


if __name__ == "__main__":
    unittest.main()
