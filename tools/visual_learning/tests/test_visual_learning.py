"""vlembed（挿入）と vlverify（不変性の検証）のテスト。小さな架空の Notebook だけを使う（実際の教材は読まない）。

実行: python -m unittest discover -s tools/visual_learning/tests
"""
import base64
import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import vlembed  # noqa: E402
import vlverify  # noqa: E402

# 1×1 の白い PNG（有効な PNG）
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4//8/AAX+Av4N70a4AAAAAElFTkSuQmCC")


def make_nb():
    return {"cells": [
        {"cell_type": "markdown", "id": "m1", "metadata": {}, "source": ["# 第1章\n", "説明"]},
        {"cell_type": "code", "id": "c1", "metadata": {"tags": ["t"]}, "execution_count": None, "outputs": [],
         "source": ["def f(x):\n", "    # TODO\n", "    raise NotImplementedError('学生実装課題')"]},
        {"cell_type": "markdown", "id": "m2", "metadata": {}, "source": ["## 1.1 節"]},
        {"cell_type": "code", "id": "c2", "metadata": {}, "execution_count": None, "outputs": [], "source": ["print(1)"]},
    ], "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
        "nbformat": 4, "nbformat_minor": 5}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "figures").mkdir()
        (self.dir / "figures" / "T-Fig01.png").write_bytes(PNG)
        (self.dir / "figure_sources" / "tables").mkdir(parents=True)
        (self.dir / "figure_sources" / "tables" / "T-Tab01.md").write_text("| a | b |\n| --- | --- |\n| 1 | 2 |\n", encoding="utf-8")
        (self.dir / "data").mkdir()
        (self.dir / "data" / "x.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        self.nb = make_nb()
        (self.dir / "nb.ipynb").write_text(vlembed.dump_nb(self.nb), encoding="utf-8")
        self.manifest = {"topic": "T", "notebooks": {"main": {"source": "nb.ipynb", "prototype": "figure_prototypes/nb.ipynb"}}, "items": [
            {"id": "T-Fig01", "notebook": "main", "type": "figure", "anchor_cell_id": "m1",
             "anchor_source_sha256": vlembed.source_sha(self.nb["cells"][0]), "file": "figures/T-Fig01.png",
             "sha256": hashlib.sha256(PNG).hexdigest(), "title": "題", "alt": "説明", "caption": "キャプション", "kind": "概念図・模式図"},
            {"id": "T-Tab01", "notebook": "main", "type": "table", "anchor_cell_id": "m2", "markdown_file": "figure_sources/tables/T-Tab01.md",
             "title": "表の題", "caption": "", "kind": "表"}]}
        self.baseline = vlverify.snapshot_data(self.dir / "data")

    def tearDown(self):
        self.tmp.cleanup()

    def revised(self, mode="attachment"):
        return vlembed.embed(self.nb, self.manifest, self.dir, "main", mode, self.dir)

    def check(self, revised, mode="attachment", manifest=None):
        return vlverify.verify(self.nb, revised, manifest or self.manifest, self.dir, "main", self.dir, mode,
                               self.dir / "data", self.baseline, vlembed.dump_nb(revised))

    def failed(self, res):
        return {k for k, v in res["checks"].items() if not v["ok"]}


class TestEmbed(Base):
    def test_normal_embed_passes_all_checks(self):
        res = self.check(self.revised())
        self.assertTrue(res["summary"]["ok"], res["checks"])
        self.assertEqual(res["summary"]["added_cells"], 2)

    def test_inserted_right_after_anchor_and_original_untouched(self):
        before = vlembed.dump_nb(self.nb)
        r = self.revised()
        self.assertEqual([c["id"] for c in r["cells"]], ["m1", "vl-t-fig01", "c1", "m2", "vl-t-tab01", "c2"])
        self.assertEqual(vlembed.dump_nb(self.nb), before)   # 元の辞書を変えない

    def test_rerun_is_idempotent_and_does_not_duplicate(self):
        r1 = self.revised()
        r2 = vlembed.embed(r1, self.manifest, self.dir, "main", "attachment", self.dir)
        self.assertEqual(vlembed.dump_nb(r1), vlembed.dump_nb(r2))
        self.assertEqual(sum(vlembed.is_vl_cell(c) for c in r2["cells"]), 2)

    def test_anchor_changed_refuses(self):
        nb = copy.deepcopy(self.nb)
        nb["cells"][0]["source"] = ["# 第1章\n", "学生が書き換えた説明"]
        with self.assertRaises(vlembed.EmbedError):
            vlembed.embed(nb, self.manifest, self.dir, "main", "attachment", self.dir)

    def test_missing_anchor_refuses(self):
        self.manifest["items"][0]["anchor_cell_id"] = "nope"
        with self.assertRaises(vlembed.EmbedError):
            self.revised()

    def test_image_hash_mismatch_refuses(self):
        self.manifest["items"][0]["sha256"] = "0" * 64
        with self.assertRaises(vlembed.EmbedError):
            self.revised()

    def test_duplicate_manifest_id_refuses(self):
        self.manifest["items"].append(dict(self.manifest["items"][0]))
        (self.dir / "figure_manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaises(vlembed.EmbedError):
            vlembed.load_manifest(self.dir)

    def test_cli_refuses_to_overwrite_source(self):
        (self.dir / "figure_manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaises(vlembed.EmbedError):
            vlembed.main(["--topic-dir", str(self.dir), "--notebook", "main", "--out", str(self.dir / "nb.ipynb")])


class TestVerifyDetects(Base):
    def test_code_changed(self):
        r = self.revised()
        next(c for c in r["cells"] if c["id"] == "c1")["source"] = ["def f(x):\n", "    return x"]
        self.assertTrue({"02", "04"} <= self.failed(self.check(r)))

    def test_code_metadata_or_outputs_changed(self):
        r = self.revised()
        c = next(c for c in r["cells"] if c["id"] == "c2")
        c["outputs"] = [{"output_type": "stream", "name": "stdout", "text": ["1\n"]}]
        c["execution_count"] = 1
        f = self.failed(self.check(r))
        self.assertIn("04", f)
        self.assertNotIn("02", f)   # source は同じでも構造の違いを検出する

    def test_code_deleted(self):
        r = self.revised()
        r["cells"] = [c for c in r["cells"] if c["id"] != "c2"]
        self.assertTrue({"01", "06"} <= self.failed(self.check(r)))

    def test_code_reordered(self):
        r = self.revised()
        i1 = next(i for i, c in enumerate(r["cells"]) if c["id"] == "c1")
        i2 = next(i for i, c in enumerate(r["cells"]) if c["id"] == "c2")
        r["cells"][i1], r["cells"][i2] = r["cells"][i2], r["cells"][i1]
        self.assertTrue({"03", "07"} <= self.failed(self.check(r)))

    def test_markdown_deleted(self):
        r = self.revised()
        r["cells"] = [c for c in r["cells"] if c["id"] != "m2"]
        self.assertTrue({"05", "06"} <= self.failed(self.check(r)))

    def test_markdown_edited(self):
        r = self.revised()
        next(c for c in r["cells"] if c["id"] == "m2")["source"] = ["## 1.1 節（書き換え）"]
        self.assertIn("05", self.failed(self.check(r)))

    def test_unregistered_cell_added(self):
        r = self.revised()
        r["cells"].append({"cell_type": "markdown", "id": "x9", "metadata": {}, "source": ["勝手な追加"]})
        self.assertIn("08", self.failed(self.check(r)))

    def test_broken_relative_image_reference(self):
        r = self.revised("png-relative")
        self.assertTrue(self.check(r, "png-relative")["summary"]["ok"])
        (self.dir / "figures" / "T-Fig01.png").unlink()
        self.assertIn("09", self.failed(self.check(r, "png-relative")))

    def test_missing_attachment(self):
        r = self.revised()
        next(c for c in r["cells"] if c["id"] == "vl-t-fig01")["attachments"] = {}
        self.assertIn("09", self.failed(self.check(r)))

    def test_external_url_rejected(self):
        r = self.revised()
        c = next(c for c in r["cells"] if c["id"] == "vl-t-fig01")
        c["source"] = [s.replace("attachment:T-Fig01.png", "https://example.com/a.png") for s in c["source"]]
        self.assertIn("09", self.failed(self.check(r)))

    def test_duplicate_figure_id(self):
        r = self.revised()
        dup = copy.deepcopy(next(c for c in r["cells"] if c["id"] == "vl-t-fig01"))
        r["cells"].append(dup)
        self.assertIn("10", self.failed(self.check(r)))

    def test_manifest_mismatch(self):
        r = self.revised()
        r["cells"] = [c for c in r["cells"] if c["id"] != "vl-t-tab01"]
        self.assertIn("11", self.failed(self.check(r)))

    def test_forbidden_text(self):
        r = self.revised()
        next(c for c in r["cells"] if c["id"] == "vl-t-fig01")["source"].append("\n/home/teacher/solutions/x.py")
        self.assertIn("12", self.failed(self.check(r)))

    def test_data_file_changed(self):
        r = self.revised()
        (self.dir / "data" / "x.csv").write_text("a,b\n1,3\n", encoding="utf-8")
        self.assertIn("13", self.failed(self.check(r)))

    def test_not_idempotent_detected(self):
        r = self.revised()
        r["cells"].insert(1, r["cells"].pop(2))   # vl セルを anchor から離す
        f = self.failed(self.check(r))
        self.assertIn("11", f)
        self.assertIn("15", f)


if __name__ == "__main__":
    unittest.main()
