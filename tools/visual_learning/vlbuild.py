"""【教員用】Notebook の再生成と図表の埋め込みを 1 回の操作で行う（Visual Learning Edition 共通基盤、Phase 2.0）

背景（既知の問題）：課題の scripts/build_notebook.py は図表のセル（vl-…）を知らないので、--force で再生成すると
Visual Display の図表が Notebook から消える（D3 v1.2 で確認）。このスクリプトは、
  1. 課題の生成スクリプトを **一時ファイルへ** 実行する（正式の Notebook は直接上書きさせない）
  2. figure_manifest.json の図表を vlembed.embed で入れ直す（挿入位置のセルの SHA-256 が manifest と違えば中止）
  3. vlverify.verify で「生成スクリプトの出力 → 図表入り」の差が vl セルの追加だけであることを確かめる
  4. 既存の Notebook を上書きしてよいか確かめてから書き出す
     （実行結果が残っていない・vl セルを除いた内容が生成スクリプトの指紋と一致する＝手で編集されていない）
の順に行う。--check を付けると書き出さず、再生成した結果が今の Notebook とバイト単位で同じかだけを確かめる（再現性の検査）。

manifest の notebooks.<key>.build に課題ごとの設定を書く（課題固有の処理は課題側に残す）:
    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "a1_generator",
              "cell_edition": "1.2-visual-learning-a1"}
  command はトピックのディレクトリで、--python の Python で実行する。{out} は一時ファイルに置き換える。
  generator_key は生成スクリプトが Notebook の metadata に書く指紋の場所（source_fingerprint）。
  cell_edition は vl セルの metadata.visual_learning.edition に書く版（省略時は vlembed.EDITION のまま）。

既存の正式版（C1・D3・F1）の挙動は変えない（vlembed・vlverify は読み込んで使うだけ）。

使い方（starter リポジトリの直下で）:
    <python> tools/visual_learning/vlbuild.py --topic-dir a1-search-algorithms --notebook main [--check] [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlembed  # noqa: E402
import vlverify  # noqa: E402


class BuildError(Exception):
    pass


def fingerprint(cells: list) -> str:
    """課題の build_notebook.py と同じ計算（[cell_type, source] の JSON の SHA-256）"""
    payload = json.dumps([[c["cell_type"], vlembed.source_text(c)] for c in cells], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def overwrite_problem(existing: dict, generator_key: str | None) -> str | None:
    if any(c.get("outputs") or c.get("execution_count") for c in existing["cells"] if c["cell_type"] == "code"):
        return "実行結果が残っています"
    if not generator_key:
        return None
    stored = existing.get("metadata", {}).get(generator_key, {}).get("source_fingerprint")
    if stored is None:
        return "生成スクリプトの記録（指紋）がありません"
    if fingerprint(vlembed.strip_vl(existing)["cells"]) != stored:
        return "生成した後に（図表のセル以外の）内容が編集されています"
    return None


def set_cell_edition(nb: dict, edition: str | None) -> dict:
    if edition:
        for c in nb["cells"]:
            if vlembed.is_vl_cell(c):
                c["metadata"][vlembed.META_KEY]["edition"] = edition
    return nb


def build(topic_dir: Path, key: str, python: str, mode: str = vlembed.DEFAULT_MODE, data_baseline: dict | None = None) -> tuple[dict, dict, dict]:
    """(生成スクリプトの出力, 図表入りの Notebook, 検証結果) を返す。ファイルは一時フォルダにだけ書く。"""
    m = vlembed.load_manifest(topic_dir)
    spec = m["notebooks"][key]
    cfg = spec.get("build")
    if not cfg:
        raise BuildError(f"manifest の notebooks.{key}.build がありません")
    with tempfile.TemporaryDirectory(prefix="vlbuild-") as tmp:
        out = Path(tmp) / Path(spec["source"]).name
        cmd = [python] + [a.replace("{out}", str(out)) for a in cfg["command"]]
        r = subprocess.run(cmd, cwd=topic_dir, capture_output=True, text=True, env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"})
        if r.returncode != 0 or not out.exists():
            raise BuildError(f"生成スクリプトが失敗しました（終了コード {r.returncode}）\n{r.stdout}{r.stderr}")
        plain = vlembed.load_nb(out)
    if any(vlembed.is_vl_cell(c) for c in plain["cells"]):
        raise BuildError("生成スクリプトの出力に vl セルが含まれています（生成スクリプトは図表を扱わない約束）")
    nb_dir = (topic_dir / spec["source"]).parent
    embedded = vlembed.embed(plain, m, topic_dir, key, mode, nb_dir)
    text = vlembed.dump_nb(embedded)
    # 検証は vlembed の出力そのものに対して行う（15 の冪等性の検査が vlembed.EDITION を前提にするため）。版の記録はその後に書く
    res = vlverify.verify(plain, json.loads(text), m, topic_dir, key, nb_dir, mode, topic_dir / "data", data_baseline, text)
    new = set_cell_edition(json.loads(text), cfg.get("cell_edition"))
    return plain, new, res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Notebook の再生成と図表の埋め込み（教員用）")
    ap.add_argument("--topic-dir", required=True)
    ap.add_argument("--notebook", required=True)
    ap.add_argument("--python", default=sys.executable, help="課題の生成スクリプトを実行する Python（nbformat が必要）")
    ap.add_argument("--mode", default=vlembed.DEFAULT_MODE)
    ap.add_argument("--check", action="store_true", help="書き出さず、今の Notebook と同じになるかだけ確かめる")
    ap.add_argument("--force", action="store_true", help="手で編集・実行された Notebook でも上書きする")
    ap.add_argument("--out", help="出力先（省略時は manifest の source。--check では比較の対象）")
    ap.add_argument("--json", help="検証結果の JSON の出力先")
    ap.add_argument("--data-baseline", help="vlverify --snapshot-data で作ったデータの基準（省略時は 13 を「未確認」として扱い、中止の理由にしない）")
    a = ap.parse_args(argv)
    topic_dir = Path(a.topic_dir).resolve()
    m = vlembed.load_manifest(topic_dir)
    spec = m["notebooks"][a.notebook]
    target = Path(a.out).resolve() if a.out else topic_dir / spec["source"]
    base = json.loads(Path(a.data_baseline).read_text(encoding="utf-8")) if a.data_baseline else None
    _, new, res = build(topic_dir, a.notebook, a.python, a.mode, base)
    text = vlembed.dump_nb(new)
    failed = [dict(c, n=k) for k, c in res["checks"].items() if not c["ok"] and not (k == "13" and base is None)]
    summary = {"target": str(target.relative_to(topic_dir) if target.is_relative_to(topic_dir) else target),
               "vl_cells": sum(vlembed.is_vl_cell(c) for c in new["cells"]), "cells": len(new["cells"]),
               "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
               "verify": f"{res['summary']['passed']}/{res['summary']['total']}", "data_check": "baseline" if base is not None else "未確認（--data-baseline なし）", "verify_failed": [c["check"] for c in failed]}
    if failed:
        print("中止：図表の埋め込みの検証で不合格:", [c["check"] for c in failed], file=sys.stderr)
        rc = 1
    elif a.check:
        same = target.exists() and target.read_text(encoding="utf-8") == text
        summary["reproducible"] = same
        print(f"{summary['target']}: 再生成の結果は今の Notebook と{'同じ（バイト単位）' if same else '違う'}")
        rc = 0 if same else 1
    else:
        if target.exists() and not a.force:
            problem = overwrite_problem(vlembed.load_nb(target), spec["build"].get("generator_key"))
            if problem:
                raise BuildError(f"{target.name}：{problem}。上書きしません（上書きしてよい場合は --force）。")
        target.write_text(text, encoding="utf-8")
        print(f"{summary['target']}: 再生成し、図表 {summary['vl_cells']} 個を埋め込みました（検証 {summary['verify']}、SHA-256 {summary['sha256'][:12]}…）")
        rc = 0
    if a.json:
        Path(a.json).write_text(json.dumps({"summary": summary, "verify": res}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return rc


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (BuildError, vlembed.EmbedError) as e:
        print("中止:", e, file=sys.stderr)
        sys.exit(2)
