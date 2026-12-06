"""【教員用】各トピックの figure_manifest.json を作る補助（v1.3 Visual Learning Edition）

挿入位置（anchor）のセルの本文の SHA-256 を、元の Notebook から計算して記録する（推測で書かない）。
"""
from __future__ import annotations

import json
from pathlib import Path

import vlembed


DISPLAY = {"method": "embedded_base64",
           "decided": "2026-12-04 教員の Colab 実測（比較テスト Test D：Markdown＋Base64 Data URI が表示、Test A・B の attachment は表示されない）",
           "alternatives": {"html_img_base64": "互換性の問題が出た場合の予備", "release_https": "将来の軽量オンライン版（未実装）",
                            "local_relative": "ローカル環境向け", "legacy_attachment": "旧方式。回帰の検証専用"}}
RELEASE = {"public_release": False, "student_distribution": False,
           "note": "公開可否（画像を外部に公開してよいか）と学生への配布可否は別に判断する。どちらも教員の承認前は false。"}


def apply_display_fields(m: dict) -> dict:
    """Phase 1.1 の管理項目を補う（既にある値は変えない）。"""
    m.setdefault("display", DISPLAY)
    m.setdefault("release", RELEASE)
    for it in m["items"]:
        if it.get("type") == "figure":
            it.setdefault("mime_type", "image/png")
            it.setdefault("image_version", 1)
    return m


def save_manifest(topic_dir: Path, m: dict) -> Path:
    path = Path(topic_dir) / "figure_manifest.json"
    path.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def write_manifest(topic_dir: Path, topic: str, notebooks: dict, items: list) -> Path:
    topic_dir = Path(topic_dir)
    for it in items:
        spec = notebooks[it["notebook"]]
        nb = vlembed.load_nb(topic_dir / spec["source"])
        cell = next((c for c in nb["cells"] if c.get("id") == it["anchor_cell_id"]), None)
        if cell is None:
            raise vlembed.EmbedError(f"{it['id']}：挿入位置のセル {it['anchor_cell_id']} が {spec['source']} にありません")
        it["anchor_source_sha256"] = vlembed.source_sha(cell)
        it["anchor_heading"] = next((l.lstrip("# ").strip() for l in vlembed.source_text(cell).splitlines() if l.startswith("#")), "")[:80]
    ids = [i["id"] for i in items]
    if len(ids) != len(set(ids)):
        raise vlembed.EmbedError("図表 ID が重複しています")
    m = {"schema": "visual-learning-manifest/1", "edition": "v1.3 Visual Learning Edition（Phase 1 試作。教員の確認待ち・未リリース）",
         "topic": topic, "notebooks": notebooks,
         "note": "教員用。学生配布物（build_student_package.py の ALLOWLIST）には含めない。図は figure_sources の生成スクリプトで再現できる。",
         "items": items}
    return save_manifest(topic_dir, apply_display_fields(m))
