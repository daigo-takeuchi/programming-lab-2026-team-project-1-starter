"""【教員用】改訂前後の Notebook の不変性と図表の整合を検証する（v1.3 Visual Learning Edition）

確認する項目（結果は機械可読の JSON と、人が読む Markdown に出力）:
 1 コードセルの数が同じ            2 全コードセルの source が同じ        3 コードセルの相対順序が同じ
 4 コードセルの ID・metadata・outputs・execution_count を含む構造全体が同じ（セル全体の JSON のハッシュで比較）
 5 既存の Markdown が削除・変更されていない（セル全体の JSON で比較）
 6 既存のセルが削除されていない      7 既存のセルの相対順序が同じ
 8 追加・変更されたセルが、manifest に登録された vl の Markdown セルだけ（Notebook の metadata・nbformat も同じ）
 9 画像の参照先・attachment が存在し、PNG として正しく、SHA-256 が manifest と一致
10 図表 ID・セル ID が重複しない   11 manifest と Notebook の内容（図表の集合・挿入位置）が一致
12 追加したセルに、参照解答・秘密情報・教員専用のパスが含まれない
13 既存のデータファイルの SHA-256 が変わっていない（基準のスナップショットと比較）
14 Notebook として読み込める（JSON・nbformat の検証。nbformat がなければ JSON と必須キーのみ）
15 同じ挿入処理を再実行しても同じ（重複しない、バイト単位で一致）
（Phase 1.1 で追加）
16 自己完結性（embedded_base64 のとき）：追加した図の表示に外部 URL・別の PNG ファイル・attachment を使わない。
   図の画像は Notebook の中の Data URI だけから取り出せる（他の方式では「対象外」として合格扱い）
17 図表セルの本文（タイトル・alt・キャプション・図の種類・出典、表の内容）が manifest・表の Markdown と一致

使い方:
    python tools/visual_learning/vlverify.py --topic-dir d3-earthquake-route-planning --notebook main \
        [--data-baseline baseline.json] [--json out.json] [--md out.md]
    python tools/visual_learning/vlverify.py --snapshot-data d3-earthquake-route-planning/data --out baseline.json
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlembed  # noqa: E402

FORBIDDEN = ("/home/", "/mnt/", "C:\\Users", "solutions/", "reference_solution", "teacher_audit", "teacher_private",
             "student_access", "salt", "password", "token=", "BEGIN PRIVATE KEY")
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def jhash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def snapshot_data(data_dir: Path) -> dict:
    data_dir = Path(data_dir)
    return {str(p.relative_to(data_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(data_dir.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def png_problem(data: bytes) -> str:
    """PNG として正しいか（署名・各チャンクの CRC・IHDR で始まり IEND で終わる）。問題がなければ空文字。"""
    if not data.startswith(PNG_SIG):
        return "PNG の署名がない"
    i, first, end = 8, None, False
    while i + 8 <= len(data):
        n, = struct.unpack(">I", data[i:i + 4])
        t = data[i + 4:i + 8]
        if i + 12 + n > len(data):
            return "チャンクが途中で切れている"
        crc, = struct.unpack(">I", data[i + 8 + n:i + 12 + n])
        if zlib.crc32(t + data[i + 8:i + 8 + n]) & 0xFFFFFFFF != crc:
            return f"チャンク {t!r} の CRC が違う"
        first = first or t
        i += 12 + n
        if t == b"IEND":
            end = True
            break
    if first != b"IHDR":
        return "IHDR で始まらない"
    if not end or i != len(data):
        return "IEND で正しく終わらない"
    return ""


def _is_subsequence(small: list, big: list) -> bool:
    it = iter(big)
    return all(x in it for x in small)


def verify(original: dict, revised: dict, manifest: dict, topic_dir: Path, notebook_key: str, nb_dir: Path,
           mode: str = vlembed.DEFAULT_MODE, data_dir: Path | None = None, data_baseline: dict | None = None,
           revised_text: str | None = None) -> dict:
    topic_dir, nb_dir = Path(topic_dir), Path(nb_dir)
    mode = vlembed.normalize_mode(mode)
    R: dict = {}

    def put(n, name, ok, detail=""):
        R[f"{n:02d}"] = {"check": name, "ok": bool(ok), "detail": detail}

    oc, rc = original["cells"], revised["cells"]
    o_code = [c for c in oc if c["cell_type"] == "code"]
    r_code = [c for c in rc if c["cell_type"] == "code"]
    put(1, "コードセルの数が同じ", len(o_code) == len(r_code), f"前 {len(o_code)}・後 {len(r_code)}")
    put(2, "全コードセルの source が同じ", len(o_code) == len(r_code) and all(vlembed.source_text(a) == vlembed.source_text(b) for a, b in zip(o_code, r_code)),
        f"source のハッシュ 前 {jhash([vlembed.source_text(c) for c in o_code])[:12]}・後 {jhash([vlembed.source_text(c) for c in r_code])[:12]}")
    put(3, "コードセルの相対順序が同じ", [c.get("id") for c in o_code] == [c.get("id") for c in r_code])
    diff4 = [a.get("id") for a, b in zip(o_code, r_code) if jhash(a) != jhash(b)]
    put(4, "コードセルの構造全体（ID・metadata・outputs・execution_count）が同じ", len(o_code) == len(r_code) and not diff4,
        f"全体のハッシュ 前 {jhash(o_code)[:12]}・後 {jhash(r_code)[:12]}" + (f"、違うセル {diff4[:5]}" if diff4 else ""))
    r_by_id = {c.get("id"): c for c in rc}
    o_md = [c for c in oc if c["cell_type"] != "code"]
    md_bad = [c.get("id") for c in o_md if c.get("id") not in r_by_id or jhash(r_by_id[c.get("id")]) != jhash(c)]
    put(5, "既存の Markdown が削除・変更されていない", not md_bad, f"確認 {len(o_md)} セル" + (f"、問題 {md_bad[:5]}" if md_bad else ""))
    missing = [c.get("id") for c in oc if c.get("id") not in r_by_id]
    put(6, "既存のセルが削除されていない", not missing, f"元のセル {len(oc)}" + (f"、ない {missing[:5]}" if missing else ""))
    o_ids = [c.get("id") for c in oc]
    r_old_order = [c.get("id") for c in rc if c.get("id") in set(o_ids)]
    put(7, "既存のセルの相対順序が同じ", r_old_order == o_ids)
    added = [c for c in rc if c.get("id") not in set(o_ids)]
    items = {i["id"]: i for i in manifest["items"] if i["notebook"] == notebook_key}
    bad_added = [c.get("id") for c in added if not (c["cell_type"] == "markdown" and vlembed.is_vl_cell(c)
                                                    and c["metadata"][vlembed.META_KEY].get("item") in items
                                                    and c.get("id") == vlembed.cell_id_for(c["metadata"][vlembed.META_KEY]["item"]))]
    same_meta = original.get("metadata") == revised.get("metadata") and original.get("nbformat") == revised.get("nbformat") \
        and original.get("nbformat_minor") == revised.get("nbformat_minor")
    put(8, "追加セルは登録済みの vl の Markdown セルだけ（Notebook の metadata・nbformat も同じ）", not bad_added and same_meta,
        f"追加 {len(added)} セル" + (f"、登録外 {bad_added[:5]}" if bad_added else "") + ("" if same_meta else "、Notebook の metadata・nbformat が違う"))
    # 9 画像
    img_problems, n_img = [], 0
    for c in added:
        it = items.get(c.get("metadata", {}).get(vlembed.META_KEY, {}).get("item"))
        if not it or it["type"] != "figure":
            continue
        text = vlembed.source_text(c)
        refs = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text)
        if len(refs) != 1:
            img_problems.append(f"{it['id']}：画像の参照が {len(refs)} 個")
            continue
        n_img += 1
        ref = refs[0]
        if ref.startswith("data:"):
            try:
                data = vlembed.decode_data_uri(ref)
            except vlembed.EmbedError as e:
                img_problems.append(f"{it['id']}：Data URI が不正（{e}）")
                continue
            prob = png_problem(data)
            if prob:
                img_problems.append(f"{it['id']}：{prob}")
            if hashlib.sha256(data).hexdigest() != it["sha256"]:
                img_problems.append(f"{it['id']}：SHA-256 が manifest と違う")
            src_png = topic_dir / it["file"]
            if not src_png.exists() or src_png.read_bytes() != data:
                img_problems.append(f"{it['id']}：元の PNG（{it['file']}）とバイト単位で一致しない")
        elif ref.startswith("attachment:"):
            name = ref.split(":", 1)[1]
            att = c.get("attachments", {}).get(name, {}).get("image/png")
            if not att:
                img_problems.append(f"{it['id']}：attachment {name} がない")
                continue
            try:
                data = base64.b64decode(att, validate=True)
            except Exception:
                img_problems.append(f"{it['id']}：Base64 として読めない")
                continue
            if not data.startswith(PNG_SIG):
                img_problems.append(f"{it['id']}：PNG ではない")
            if hashlib.sha256(data).hexdigest() != it["sha256"]:
                img_problems.append(f"{it['id']}：SHA-256 が manifest と違う")
        elif re.match(r"^[a-z]+://", ref):
            img_problems.append(f"{it['id']}：外部 URL に依存（{ref}）")
        else:
            p = (nb_dir / ref).resolve()
            if not p.exists():
                img_problems.append(f"{it['id']}：参照先がない（{ref}）")
            elif p.suffix == ".png" and hashlib.sha256(p.read_bytes()).hexdigest() != it["sha256"]:
                img_problems.append(f"{it['id']}：SHA-256 が manifest と違う")
    put(9, "画像の参照先・attachment が存在し正しい", not img_problems, f"画像 {n_img}" + (f"、問題 {img_problems[:5]}" if img_problems else ""))
    all_ids = [c.get("id") for c in rc]
    vl_items = [c["metadata"][vlembed.META_KEY]["item"] for c in rc if vlembed.is_vl_cell(c)]
    m_ids = [i["id"] for i in manifest["items"]]
    dups = sorted({x for x in all_ids if all_ids.count(x) > 1} | {x for x in vl_items if vl_items.count(x) > 1} | {x for x in m_ids if m_ids.count(x) > 1})
    put(10, "図表 ID・セル ID が重複しない", not dups and all(all_ids), f"セル {len(all_ids)}" + (f"、重複 {dups}" if dups else ""))
    # 11 manifest との一致（集合と挿入位置）
    placement = []
    for k, c in enumerate(rc):
        if vlembed.is_vl_cell(c):
            it = items.get(c["metadata"][vlembed.META_KEY]["item"])
            j = k - 1
            while j >= 0 and vlembed.is_vl_cell(rc[j]):
                j -= 1
            if not it or j < 0 or rc[j].get("id") != it["anchor_cell_id"]:
                placement.append(c["metadata"][vlembed.META_KEY]["item"])
    put(11, "manifest と Notebook が一致（図表の集合・挿入位置）", set(vl_items) == set(items) and not placement,
        f"manifest {len(items)}・Notebook {len(vl_items)}" + (f"、位置の違い {placement}" if placement else "")
        + (f"、差 {sorted(set(vl_items) ^ set(items))}" if set(vl_items) != set(items) else ""))
    leaks = []
    for c in added:
        # Base64 の文字列の中に偶然 "salt" などの並びが現れることがあるので、Data URI の中身は除いてから調べる
        txt = re.sub(r"data:image/png;base64,[A-Za-z0-9+/=]*", "data:image/png;base64,…", vlembed.source_text(c))
        leaks += [f"{c.get('id')}：{w}" for w in FORBIDDEN if w in txt]
        for name, mimes in c.get("attachments", {}).items():
            if set(mimes) - {"image/png"}:
                leaks.append(f"{c.get('id')}：画像以外の attachment（{name}）")
    put(12, "追加セルに参照解答・秘密情報・教員専用のパスがない", not leaks, "; ".join(leaks[:5]))
    if data_dir is not None and data_baseline is not None:
        now = snapshot_data(data_dir)
        changed = sorted(k for k in set(now) | set(data_baseline) if now.get(k) != data_baseline.get(k))
        put(13, "既存のデータファイルの SHA-256 が同じ", not changed, f"{len(data_baseline)} ファイル" + (f"、違い {changed[:5]}" if changed else ""))
    else:
        put(13, "既存のデータファイルの SHA-256 が同じ", False, "基準のスナップショットが指定されていない（未確認）")
    # 16 自己完結性
    if mode == "embedded_base64":
        dep = []
        for c in added:
            txt = vlembed.source_text(c)
            if c.get("attachments"):
                dep.append(f"{c.get('id')}：attachments がある")
            for _, ref in vlembed.IMG_REF_RE.findall(txt):
                if not ref.startswith(vlembed.DATA_URI_PREFIX):
                    dep.append(f"{c.get('id')}：Data URI 以外の画像参照（{ref[:60]}）")
            for src in re.findall(r"<img[^>]*src=[\"']([^\"']+)", txt, flags=re.I):
                if not src.startswith(vlembed.DATA_URI_PREFIX):
                    dep.append(f"{c.get('id')}：HTML の img が外部を参照（{src[:60]}）")
        try:
            got = vlembed.extract_images(revised)
        except vlembed.EmbedError as e:
            got, dep = {}, dep + [f"取り出せない（{e}）"]
        figs = {k: v for k, v in items.items() if v["type"] == "figure"}
        bad = [k for k, v in figs.items() if k not in got or hashlib.sha256(got[k]).hexdigest() != v["sha256"]]
        dep += [f"{k}：Notebook から元の画像を復元できない" for k in bad]
        put(16, "自己完結性（外部 URL・PNG ファイル・attachment なしで図を表示・復元できる）", not dep,
            f"図 {len(figs)}、Notebook の中だけから復元 {len(figs) - len(bad)}" + (f"、問題 {dep[:5]}" if dep else ""))
    else:
        put(16, "自己完結性（外部 URL・PNG ファイル・attachment なしで図を表示・復元できる）", True, f"対象外（方式 {mode}）")
    # 17 本文の一致
    txt_bad = []
    for c in added:
        it = items.get(c.get("metadata", {}).get(vlembed.META_KEY, {}).get("item"))
        if not it:
            continue
        txt = vlembed.source_text(c)
        if it["type"] == "figure":
            refs = vlembed.IMG_REF_RE.findall(txt)
            want = vlembed._figure_markdown(it, refs[0][1]) if len(refs) == 1 else None
        else:
            want = vlembed._table_markdown(it, topic_dir)
        if txt != want:
            txt_bad.append(it["id"])
    put(17, "図表セルの本文（タイトル・alt・キャプション・出典・表の内容）が manifest と一致", not txt_bad,
        f"確認 {len(added)} セル" + (f"、違い {txt_bad}" if txt_bad else ""))
    ok14, d14 = True, "JSON"
    try:
        if revised_text is not None:
            json.loads(revised_text)
        import nbformat  # noqa: F401
        nbformat.validate(nbformat.from_dict(revised))
        d14 = "JSON・nbformat.validate"
    except ImportError:
        ok14 = all(k in revised for k in ("cells", "metadata", "nbformat", "nbformat_minor"))
        d14 = "JSON と必須キー（nbformat なし）"
    except Exception as e:  # noqa: BLE001
        ok14, d14 = False, f"{type(e).__name__}: {str(e)[:200]}"
    put(14, "Notebook として読み込める", ok14, d14)
    try:
        again = vlembed.embed(revised, manifest, topic_dir, notebook_key, mode, nb_dir)
        same = vlembed.dump_nb(again) == (revised_text if revised_text is not None else vlembed.dump_nb(revised))
        put(15, "再実行しても同じ（冪等・重複なし）", same, "再挿入の結果がバイト単位で一致" if same else "再挿入の結果が違う")
    except vlembed.EmbedError as e:
        put(15, "再実行しても同じ（冪等・重複なし）", False, f"再挿入に失敗: {e}")
    summary = {"ok": all(v["ok"] for v in R.values()), "passed": sum(v["ok"] for v in R.values()), "total": len(R),
               "cells_before": len(oc), "cells_after": len(rc), "markdown_before": len(oc) - len(o_code),
               "markdown_after": len(rc) - len(r_code), "code_cells": len(r_code), "added_cells": len(added),
               "code_cells_sha256_before": jhash(o_code), "code_cells_sha256_after": jhash(r_code)}
    return {"summary": summary, "checks": dict(sorted(R.items()))}


def to_markdown(name: str, res: dict) -> str:
    s = res["summary"]
    lines = [f"### {name}", "", f"- 判定：**{'合格' if s['ok'] else '不合格'}**（{s['passed']}/{s['total']}）",
             f"- セル数：{s['cells_before']} → {s['cells_after']}（Markdown {s['markdown_before']} → {s['markdown_after']}、コード {s['code_cells']}、追加 {s['added_cells']}）",
             f"- コードセル全体のハッシュ：前 `{s['code_cells_sha256_before'][:16]}`・後 `{s['code_cells_sha256_after'][:16]}`", "",
             "| # | 確認 | 結果 | 詳細 |", "| --- | --- | --- | --- |"]
    for k, v in res["checks"].items():
        lines.append(f"| {k} | {v['check']} | {'OK' if v['ok'] else 'NG'} | {v['detail']} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="改訂前後の Notebook の不変性と図表の整合を検証する（教員用）")
    ap.add_argument("--topic-dir")
    ap.add_argument("--notebook")
    ap.add_argument("--mode", default=vlembed.DEFAULT_MODE)
    ap.add_argument("--data-baseline")
    ap.add_argument("--json")
    ap.add_argument("--md")
    ap.add_argument("--snapshot-data")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.snapshot_data:
        Path(a.out).write_text(json.dumps(snapshot_data(Path(a.snapshot_data)), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        return 0
    topic_dir = Path(a.topic_dir).resolve()
    m = vlembed.load_manifest(topic_dir)
    spec = m["notebooks"][a.notebook]
    proto = topic_dir / spec["prototype"]
    text = proto.read_text(encoding="utf-8")
    base = json.loads(a.data_baseline and Path(a.data_baseline).read_text(encoding="utf-8") or "null")
    res = verify(vlembed.load_nb(topic_dir / spec["source"]), json.loads(text), m, topic_dir, a.notebook, proto.parent,
                 a.mode, topic_dir / "data", base, text)
    res["notebook"] = {"source": spec["source"], "prototype": spec["prototype"]}
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.md:
        Path(a.md).write_text(to_markdown(f"{m['topic']} {a.notebook}（{spec['prototype']}）", res), encoding="utf-8")
    print(f"{m['topic']} {a.notebook}: {'合格' if res['summary']['ok'] else '不合格'} {res['summary']['passed']}/{res['summary']['total']}")
    return 0 if res["summary"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
