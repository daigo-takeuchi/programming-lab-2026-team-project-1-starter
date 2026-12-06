"""Phase 1.1：embedded_base64（Markdown＋Base64 Data URI）方式のテスト。小さな架空の Notebook だけを使う。

既存の test_visual_learning.py（23 件）は legacy_attachment（旧 attachment）方式の回帰テストとしてそのまま残す。

実行: python -m unittest discover -s tools/visual_learning/tests
"""
import base64
import copy
import hashlib
import json
import re
import struct
import sys
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import vlembed  # noqa: E402
import vlverify  # noqa: E402
from test_visual_learning import PNG, Base  # noqa: E402


def other_png() -> bytes:
    """PNG と同じ大きさの、別の色の 1×1 の有効な PNG。"""
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    idat = zlib.compress(b"\x00\x00\x00\x00")
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def fig_cell(nb):
    return next(c for c in nb["cells"] if c["id"] == "vl-t-fig01")


def set_uri(nb, new_uri):
    c = fig_cell(nb)
    text = re.sub(r"\(data:[^)]*\)", "(" + new_uri + ")", vlembed.source_text(c))
    c["source"] = vlembed.to_lines(text)


class TestEmbeddedBase64(Base):
    MODE = "embedded_base64"

    def emb(self):
        return self.revised(self.MODE)

    def chk(self, r):
        return self.check(r, self.MODE)

    # ---- 正常系 ----
    def test_default_mode_is_embedded_base64(self):
        self.assertEqual(vlembed.DEFAULT_MODE, "embedded_base64")
        r = vlembed.embed(self.nb, self.manifest, self.dir, "main")   # mode を省略
        self.assertIn("](data:image/png;base64,", vlembed.source_text(fig_cell(r)))

    def test_all_checks_pass_17_items(self):
        res = self.chk(self.emb())
        self.assertTrue(res["summary"]["ok"], res["checks"])
        self.assertEqual(res["summary"]["total"], 17)

    def test_data_uri_syntax_mime_and_bytes_identical(self):           # 1・2・3・4・5
        text = vlembed.source_text(fig_cell(self.emb()))
        refs = vlembed.IMG_REF_RE.findall(text)
        self.assertEqual(len(refs), 1)
        self.assertTrue(refs[0][1].startswith("data:image/png;base64,"))
        data = base64.b64decode(refs[0][1].split(",", 1)[1], validate=True)
        self.assertEqual(data, PNG)
        self.assertEqual(vlverify.png_problem(data), "")
        self.assertEqual(hashlib.sha256(data).hexdigest(), self.manifest["items"][0]["sha256"])

    def test_id_alt_caption_kind_kept(self):                            # 6・7・8・9
        text = vlembed.source_text(fig_cell(self.emb()))
        self.assertIn("**図 T-Fig01　題**", text)
        self.assertIn("![T-Fig01：説明](data:", text)
        self.assertIn("キャプション", text)
        self.assertIn("*図の種類：概念図・模式図*", text)

    def test_license_kept(self):                                         # 9
        self.manifest["items"][0]["source_license"] = "© OpenStreetMap contributors（ODbL 1.0）"
        text = vlembed.source_text(fig_cell(self.emb()))
        self.assertIn("出典：© OpenStreetMap contributors（ODbL 1.0）", text)

    def test_same_position_as_legacy(self):                             # 10
        ids = lambda nb: [c["id"] for c in nb["cells"]]  # noqa: E731
        self.assertEqual(ids(self.emb()), ids(self.revised("legacy_attachment")))

    def test_no_attachments_no_url_no_code_added(self):                 # 20〜23
        r = self.emb()
        added = [c for c in r["cells"] if vlembed.is_vl_cell(c)]
        self.assertTrue(all("attachments" not in c for c in added))
        self.assertTrue(all("http" not in vlembed.source_text(c) for c in added))
        self.assertEqual(sum(c["cell_type"] == "code" for c in r["cells"]), sum(c["cell_type"] == "code" for c in self.nb["cells"]))

    def test_extract_without_repository(self):                           # 24・25
        text = vlembed.dump_nb(self.emb())
        for p in self.dir.rglob("*.png"):
            p.unlink()                                                  # 元の PNG を消しても
        got = vlembed.extract_images(json.loads(text))                  # Notebook だけから復元できる
        self.assertEqual(got, {"T-Fig01": PNG})

    def test_reproducible_and_idempotent(self):                          # 26・27
        a, b = vlembed.dump_nb(self.emb()), vlembed.dump_nb(self.emb())
        self.assertEqual(a, b)
        again = vlembed.embed(json.loads(a), self.manifest, self.dir, "main", self.MODE, self.dir)
        self.assertEqual(vlembed.dump_nb(again), a)
        self.assertEqual(sum(vlembed.is_vl_cell(c) for c in again["cells"]), 2)

    def test_switch_from_legacy_attachment_gives_same_result(self):
        legacy = self.revised("legacy_attachment")
        switched = vlembed.embed(legacy, self.manifest, self.dir, "main", self.MODE, self.dir)
        self.assertEqual(vlembed.dump_nb(switched), vlembed.dump_nb(self.emb()))

    def test_old_mode_names_still_work(self):
        self.assertEqual(vlembed.normalize_mode("attachment"), "legacy_attachment")
        self.assertEqual(vlembed.normalize_mode("png-relative"), "local_relative")

    def test_release_https_is_not_implemented(self):
        with self.assertRaises(vlembed.EmbedError):
            vlembed.normalize_mode("release_https")

    # ---- 異常系（埋め込みのとき） ----
    def test_missing_png_refuses(self):                                  # 28
        (self.dir / "figures" / "T-Fig01.png").unlink()
        with self.assertRaises(vlembed.EmbedError):
            self.emb()

    def test_non_png_source_refuses(self):
        (self.dir / "figures" / "T-Fig01.png").write_bytes(b"GIF89a....")
        self.manifest["items"][0]["sha256"] = hashlib.sha256(b"GIF89a....").hexdigest()
        with self.assertRaises(vlembed.EmbedError):
            self.emb()

    def test_different_png_refuses(self):                                # 32（manifest と違う画像）
        (self.dir / "figures" / "T-Fig01.png").write_bytes(other_png())
        with self.assertRaises(vlembed.EmbedError):
            self.emb()

    def test_bad_anchor_refuses(self):                                   # 33
        self.manifest["items"][0]["anchor_cell_id"] = "nope"
        with self.assertRaises(vlembed.EmbedError):
            self.emb()

    def test_duplicate_id_refuses(self):                                 # 31
        self.manifest["items"].append(dict(self.manifest["items"][0]))
        (self.dir / "figure_manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        with self.assertRaises(vlembed.EmbedError):
            vlembed.load_manifest(self.dir)

    # ---- 検証が改ざんを見つける ----
    def failed_e(self, r):
        return self.failed(self.chk(r))

    def test_detect_invalid_base64(self):                                # 29
        r = self.emb()
        set_uri(r, "data:image/png;base64,@@@not-base64@@@")
        self.assertIn("09", self.failed_e(r))

    def test_detect_wrong_mime(self):                                    # 30
        r = self.emb()
        set_uri(r, "data:image/jpeg;base64," + base64.b64encode(PNG).decode())
        self.assertTrue({"09", "16"} <= self.failed_e(r))

    def test_detect_not_png_payload(self):                               # 4
        r = self.emb()
        set_uri(r, "data:image/png;base64," + base64.b64encode(b"hello world").decode())
        self.assertIn("09", self.failed_e(r))

    def test_detect_different_image(self):                               # 32
        r = self.emb()
        set_uri(r, "data:image/png;base64," + base64.b64encode(other_png()).decode())
        f = self.failed_e(r)
        self.assertTrue({"09", "16"} <= f)

    def test_detect_corrupted_png_crc(self):
        bad = bytearray(PNG)
        bad[-5] ^= 0xFF                                                 # IEND の CRC を壊す
        self.assertNotEqual(vlverify.png_problem(bytes(bad)), "")

    def test_detect_external_url(self):                                  # 20
        r = self.emb()
        set_uri(r, "https://example.com/T-Fig01.png")
        self.assertTrue({"09", "16"} <= self.failed_e(r))

    def test_detect_relative_png(self):                                  # 21
        r = self.emb()
        set_uri(r, "figures/T-Fig01.png")
        self.assertIn("16", self.failed_e(r))

    def test_detect_attachment_reference(self):                          # 22
        r = self.emb()
        c = fig_cell(r)
        c["attachments"] = {"T-Fig01.png": {"image/png": base64.b64encode(PNG).decode()}}
        set_uri(r, "attachment:T-Fig01.png")
        self.assertIn("16", self.failed_e(r))

    def test_detect_html_img_external(self):
        r = self.emb()
        c = fig_cell(r)
        c["source"].append('\n<img src="https://example.com/x.png">')
        f = self.failed_e(r)
        self.assertIn("16", f)

    def test_detect_alt_changed(self):                                   # 7
        r = self.emb()
        c = fig_cell(r)
        c["source"] = vlembed.to_lines(vlembed.source_text(c).replace("![T-Fig01：説明]", "![T-Fig01：別の説明]"))
        self.assertIn("17", self.failed_e(r))

    def test_detect_caption_changed(self):                               # 8
        r = self.emb()
        c = fig_cell(r)
        c["source"] = vlembed.to_lines(vlembed.source_text(c).replace("キャプション", "書き換えたキャプション"))
        self.assertIn("17", self.failed_e(r))

    def test_detect_table_changed(self):                                 # 16
        r = self.emb()
        c = next(c for c in r["cells"] if c["id"] == "vl-t-tab01")
        c["source"] = vlembed.to_lines(vlembed.source_text(c).replace("| 1 | 2 |", "| 1 | 3 |"))
        self.assertIn("17", self.failed_e(r))

    def test_detect_code_cell_added_for_display(self):                   # 23
        r = self.emb()
        r["cells"].append({"cell_type": "code", "id": "show", "metadata": {}, "execution_count": None, "outputs": [],
                           "source": ["from IPython.display import Image"]})
        self.assertTrue({"01", "08"} <= self.failed_e(r))

    def test_detect_code_changed_embedded(self):                         # 11・17
        r = self.emb()
        next(c for c in r["cells"] if c["id"] == "c1")["source"] = ["def f(x):\n", "    return x  # 解答"]
        self.assertTrue({"02", "04"} <= self.failed_e(r))

    def test_base64_never_triggers_forbidden_words(self):                # 12 の誤検出防止
        r = self.emb()
        payload = "AAAAsalt/home/AA"                                    # Base64 として有効な文字だけ（長さ 16）
        base64.b64decode(payload, validate=True)
        set_uri(r, "data:image/png;base64," + payload)
        f = self.failed_e(r)
        self.assertNotIn("12", f)                                       # Base64 の中の偶然の並びは禁止語として扱わない
        self.assertIn("09", f)                                          # 画像としては不正なので 09 で検出する

    def test_forbidden_word_outside_base64_still_detected(self):         # 12
        r = self.emb()
        fig_cell(r)["source"].append("\n/home/teacher/solutions/x.py")
        self.assertIn("12", self.failed_e(r))

    def test_cli_default_writes_embedded(self):
        (self.dir / "figure_manifest.json").write_text(json.dumps(self.manifest, ensure_ascii=False), encoding="utf-8")
        out = self.dir / "figure_prototypes" / "nb.ipynb"
        self.assertEqual(vlembed.main(["--topic-dir", str(self.dir), "--notebook", "main"]), 0)
        text = out.read_text(encoding="utf-8")
        self.assertIn("data:image/png;base64,", text)
        self.assertNotIn('"attachments"', text)


if __name__ == "__main__":
    unittest.main()
