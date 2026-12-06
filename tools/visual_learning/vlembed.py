"""【教員用】図表を Notebook に新しい Markdown セルとして挿入する（v1.3 Visual Learning Edition）

安全のための決まり:
- 既存のセル（コード・Markdown）は 1 つも変更・削除・並べ替えしない。挿入するのは新しい Markdown セルだけ。
- 挿入するセルの ID は `vl-` で始まり、metadata.visual_learning.item に図表 ID を持つ。
- 何度実行しても同じ結果（冪等）：既にある vl セルを取り除いてから、manifest の順に入れ直す。
- 挿入位置は anchor のセル ID で指定し、そのセルの本文の SHA-256 が manifest と違えば中止する（学生や再生成で内容が変わった場合に、違う場所へ入れないため）。
- Notebook の保存形式は元と同じ（JSON、indent=1、ensure_ascii=False、末尾の改行）。

方式（mode）:
- embedded_base64（既定。Phase 1.1 で採用）：PNG を Base64 の Data URI にして、Markdown の画像の構文
  `![…](data:image/png;base64,…)` で本文に直接入れる。Notebook 単体で表示でき、外部 URL・PNG ファイル・
  コードの実行・attachment を必要としない。Google Colab で表示できることを教員が確認した方式（Test D、2026-12-04）。
- local_relative（旧名 png-relative）：PNG を相対パスで参照する（ローカル環境向け。PNG を一緒に配る必要がある）。
- legacy_attachment（旧名 attachment）：PNG を Markdown セルの attachments に入れる旧方式。Colab で表示されない
  ことを教員が確認した（Test A・B）。比較・回帰の検証専用。
- svg-relative：SVG を相対パスで参照する（比較の試作用）。
- release_https（将来の軽量オンライン版）：未実装。設計は teacher_audit の visual_embedding_architecture.md を参照。

どの方式でも、元の PNG は同じもの（manifest の SHA-256 で確認）を使い、方式ごとに描き直さない。
画像を更新するときは、元の PNG と manifest を更新してから Notebook を再生成する（Base64 を手で編集しない）。

使い方:
    python tools/visual_learning/vlembed.py --topic-dir d3-earthquake-route-planning --notebook main [--mode embedded_base64]
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import os
import re
import sys
from pathlib import Path

VL_PREFIX = "vl-"
META_KEY = "visual_learning"
EDITION = "1.3-phase1-prototype"
PNG_SIG = b"\x89PNG\r\n\x1a\n"
DATA_URI_PREFIX = "data:image/png;base64,"

DEFAULT_MODE = "embedded_base64"
# 旧名 → 新名（Phase 1 の名前でも動くようにする）
MODE_ALIASES = {"attachment": "legacy_attachment", "png-relative": "local_relative"}
MODES = ("embedded_base64", "local_relative", "legacy_attachment", "svg-relative")
PLANNED_MODES = ("release_https",)


def normalize_mode(mode: str) -> str:
    m = MODE_ALIASES.get(mode, mode)
    if m in PLANNED_MODES:
        raise EmbedError(f"方式 {m} は将来の拡張として設計だけ行っており、未実装です")
    if m not in MODES:
        raise EmbedError(f"未知の方式: {mode}")
    return m


class EmbedError(Exception):
    pass


def read_png_checked(path: Path, want_sha: str, item_id: str) -> bytes:
    """元の PNG を読み、存在・PNG の署名・SHA-256（manifest の値）を確認する。"""
    if not Path(path).exists():
        raise EmbedError(f"{item_id}：元の PNG がありません: {path}")
    data = Path(path).read_bytes()
    if not data.startswith(PNG_SIG):
        raise EmbedError(f"{item_id}：PNG ではありません: {path}")
    if hashlib.sha256(data).hexdigest() != want_sha:
        raise EmbedError(f"{item_id}：画像の SHA-256 が manifest と一致しません（図を作り直したら manifest も更新する）")
    return data


def data_uri(data: bytes) -> str:
    return DATA_URI_PREFIX + base64.b64encode(data).decode("ascii")


def decode_data_uri(uri: str) -> bytes:
    """`data:image/png;base64,…` を厳密に解釈して PNG のバイト列を返す（形式・MIME・Base64・PNG の署名を確認）。"""
    if not uri.startswith("data:"):
        raise EmbedError("Data URI ではありません")
    head, sep, payload = uri.partition(",")
    if not sep:
        raise EmbedError("Data URI にカンマがありません")
    if head != DATA_URI_PREFIX[:-1]:
        raise EmbedError(f"Data URI の MIME type・符号化が image/png;base64 ではありません（{head[:40]}）")
    try:
        data = base64.b64decode(payload, validate=True)
    except (ValueError, base64.binascii.Error) as e:
        raise EmbedError(f"Base64 として読めません: {e}") from e
    if not data.startswith(PNG_SIG):
        raise EmbedError("デコードした結果が PNG ではありません")
    return data


IMG_REF_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def extract_images(nb: dict) -> dict:
    """Notebook の vl 図表セルから PNG を取り出す（{図表 ID: バイト列}）。リポジトリや外部への接続は不要。"""
    out = {}
    for c in nb.get("cells", []):
        if not is_vl_cell(c):
            continue
        item = c["metadata"][META_KEY].get("item")
        for _, ref in IMG_REF_RE.findall(source_text(c)):
            if ref.startswith("data:"):
                out[item] = decode_data_uri(ref)
            elif ref.startswith("attachment:"):
                b = c.get("attachments", {}).get(ref.split(":", 1)[1], {}).get("image/png")
                if b:
                    out[item] = base64.b64decode("".join(b) if isinstance(b, list) else b, validate=True)
    return out


def load_nb(path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump_nb(nb: dict) -> str:
    return json.dumps(nb, indent=1, ensure_ascii=False) + "\n"


def source_text(cell: dict) -> str:
    s = cell.get("source", "")
    return "".join(s) if isinstance(s, list) else s


def source_sha(cell: dict) -> str:
    return hashlib.sha256(source_text(cell).encode("utf-8")).hexdigest()


def to_lines(text: str) -> list:
    lines = text.split("\n")
    return [l + "\n" for l in lines[:-1]] + ([lines[-1]] if lines[-1] else [])


def is_vl_cell(cell: dict) -> bool:
    return str(cell.get("id", "")).startswith(VL_PREFIX) and META_KEY in cell.get("metadata", {})


def cell_id_for(item_id: str) -> str:
    return VL_PREFIX + item_id.lower()


def strip_vl(nb: dict) -> dict:
    out = dict(nb)
    out["cells"] = [c for c in nb["cells"] if not is_vl_cell(c)]
    return out


def load_manifest(topic_dir: Path) -> dict:
    m = json.loads((topic_dir / "figure_manifest.json").read_text(encoding="utf-8"))
    ids = [i["id"] for i in m["items"]]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise EmbedError(f"manifest の図表 ID が重複しています: {dup}")
    return m


def _figure_markdown(item: dict, ref: str) -> str:
    parts = [f"**図 {item['id']}　{item['title']}**", "", f"![{item['id']}：{item['alt']}]({ref})", "", item["caption"].strip(), "",
             f"*図の種類：{item['kind']}*" + (f"　出典：{item['source_license']}" if item.get("source_license") else "")]
    return "\n".join(parts)


def _table_markdown(item: dict, topic_dir: Path) -> str:
    body = (topic_dir / item["markdown_file"]).read_text(encoding="utf-8").strip()
    parts = [f"**表 {item['id']}　{item['title']}**", "", body]
    if item.get("caption"):
        parts += ["", item["caption"].strip()]
    if item.get("source_license"):
        parts += ["", f"*出典：{item['source_license']}*"]
    return "\n".join(parts)


def build_cell(item: dict, topic_dir: Path, mode: str, nb_dir: Path) -> dict:
    mode = normalize_mode(mode)
    cell = {"cell_type": "markdown", "id": cell_id_for(item["id"]),
            "metadata": {META_KEY: {"item": item["id"], "edition": EDITION}}, "source": []}
    if item["type"] == "table":
        text = _table_markdown(item, topic_dir)
    elif mode == "embedded_base64":
        data = read_png_checked(topic_dir / item["file"], item["sha256"], item["id"])
        text = _figure_markdown(item, data_uri(data))
    elif mode == "legacy_attachment":
        data = read_png_checked(topic_dir / item["file"], item["sha256"], item["id"])
        name = Path(item["file"]).name
        cell["attachments"] = {name: {"image/png": base64.b64encode(data).decode("ascii")}}
        text = _figure_markdown(item, f"attachment:{name}")
    elif mode in ("local_relative", "svg-relative"):
        key = "file" if mode == "local_relative" else "svg_file"
        if not item.get(key):
            raise EmbedError(f"{item['id']}：{key} がありません")
        target = topic_dir / item[key]
        if not target.exists():
            raise EmbedError(f"{item['id']}：画像ファイルがありません: {item[key]}")
        rel = os.path.relpath(target, nb_dir).replace(os.sep, "/")
        text = _figure_markdown(item, rel)
    else:
        raise EmbedError(f"未知の方式: {mode}")
    cell["source"] = to_lines(text)
    return cell


def embed(nb: dict, manifest: dict, topic_dir: Path, notebook_key: str, mode: str = DEFAULT_MODE, nb_dir: Path | None = None) -> dict:
    """vl セルを入れ直した新しい Notebook の辞書を返す（元の辞書は変更しない）。"""
    mode = normalize_mode(mode)
    topic_dir = Path(topic_dir)
    nb_dir = Path(nb_dir) if nb_dir else topic_dir
    base = strip_vl(copy.deepcopy(nb))   # 呼び出し元の辞書とセルを共有しない
    items = [i for i in manifest["items"] if i["notebook"] == notebook_key]
    by_anchor: dict = {}
    ids_in_nb = {c.get("id") for c in base["cells"]}
    for it in items:
        if it["anchor_cell_id"] not in ids_in_nb:
            raise EmbedError(f"{it['id']}：挿入位置のセル {it['anchor_cell_id']} が Notebook にありません")
        by_anchor.setdefault(it["anchor_cell_id"], []).append(it)
        if cell_id_for(it["id"]) in ids_in_nb:
            raise EmbedError(f"{it['id']}：同じ ID のセルが既にあります（vl の印のないセル）")
    cells = []
    for c in base["cells"]:
        cells.append(c)
        for it in by_anchor.get(c.get("id"), []):
            want = it.get("anchor_source_sha256")
            if want and source_sha(c) != want:
                raise EmbedError(f"{it['id']}：挿入位置のセル {c['id']} の内容が manifest の記録と違います（中止）")
            cells.append(build_cell(it, topic_dir, mode, nb_dir))
    out = dict(base)
    out["cells"] = cells
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="図表を新しい Markdown セルとして Notebook に挿入する（教員用）")
    ap.add_argument("--topic-dir", required=True)
    ap.add_argument("--notebook", required=True, help="manifest の notebooks のキー（main・ext など）")
    ap.add_argument("--mode", default=DEFAULT_MODE, choices=list(MODES) + list(MODE_ALIASES))
    ap.add_argument("--out", help="出力先（省略時は manifest の prototype）")
    a = ap.parse_args(argv)
    topic_dir = Path(a.topic_dir).resolve()
    m = load_manifest(topic_dir)
    spec = m["notebooks"][a.notebook]
    src = topic_dir / spec["source"]
    out = Path(a.out).resolve() if a.out else topic_dir / spec["prototype"]
    if out.resolve() == src.resolve():
        raise EmbedError("出力先が元の Notebook と同じです。元の Notebook は上書きしません。")
    new = embed(load_nb(src), m, topic_dir, a.notebook, a.mode, out.parent)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(dump_nb(new), encoding="utf-8")
    n = sum(is_vl_cell(c) for c in new["cells"])
    print(f"{out.relative_to(topic_dir)}：図表セル {n} 個を挿入（方式 {a.mode}）。元の Notebook は変更していません。")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except EmbedError as e:
        print("中止:", e, file=sys.stderr)
        sys.exit(2)
