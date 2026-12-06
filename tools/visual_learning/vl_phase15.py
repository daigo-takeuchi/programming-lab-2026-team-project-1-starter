"""【教員用】Phase 1.5：図から本文（キャプション）に移した説明を manifest に反映する共通処理（C1・F1 で共用）

- 画像の中にあった題・長い注記は、意味を変えずに caption の末尾に箇条書きで足す（moved_text にも記録する）。
- image_version を 2 にし、manifest の edition を Phase 1.5 の候補にする。
"""
import json
from pathlib import Path

EDITION = "v1.3 Visual Learning Edition（Phase 1.5 可読性の改訂候補。教員の確認待ち・未リリース）"


def apply_moved_text(items, moved):
    for it in items:
        texts = moved.get(it["id"])
        if it.get("type") == "figure":
            it["image_version"] = 2
        if texts:
            it["moved_text"] = list(texts)
            it["caption"] = it["caption"].rstrip() + "\n\n" + "\n".join(f"- {t}" for t in texts)
    return items


def mark_edition(manifest_path: Path):
    m = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    m["edition"] = EDITION
    Path(manifest_path).write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
