"""【教員用】Visual Display の改訂で、教材の中身（学生実装・計算・データ・テスト）が変わっていないことを検査する（Phase 2.0 共通基盤）

基準（改訂前）は Git の参照（例：origin/main）から読み、作業ツリーの改訂後と比べる。結果は JSON と Markdown に出す。

検査:
 P1 既存のセル ID が削除されていない・相対順序が同じ（vl- のセルを除く）
 P2 学生実装課題のセル（task_prefixes で始まるコードセル）がバイト単位で同じ
 P3 全コードセル（Notebook）と Python モジュールの関数シグネチャ（名前・引数・既定値）が同じ
 P4 TODO の行と raise NotImplementedError の数が同じ（Notebook・モジュール）
 P5 計算の同一性：変わったコードセルは、可視化の呼び出し（viz_modules の関数呼び出しだけの文）を除いた AST が同じ。
    除いても違うセルは、設定の declared_changes に理由が書かれていれば「申告済みの変更」、なければ不合格
 P6 Markdown セルの変更は declared_changes に申告されたものだけ（vl- の追加セルは対象外）
 P7 データファイル（data_globs）の SHA-256 が基準と同じ
 P8 テスト（tests/）：テストの関数・assert の数が減っていない。変わったファイルは申告済み
 P9 モジュール（*.py、トップレベル）：変わったファイルは申告済み。計算に使う関数の本体は、可視化の文を除いて同じ

設定（JSON、例：<topic>/figure_sources/vl_protect.json）:
    {"notebook": "A1_search_algorithms_starter.ipynb", "task_prefixes": ["# 【学生実装課題"],
     "viz_modules": ["searchviz", "visual_style"], "data_globs": ["data/**/*"],
     "declared_changes": {"cell-005": "理由", "searchbench.py": "理由", …}}

使い方（starter リポジトリの直下で）:
    python tools/visual_learning/vlprotect.py --topic-dir a1-search-algorithms --base origin/main --config <json> [--json out] [--md out]
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


def git_show(repo: Path, ref: str, path: str) -> bytes | None:
    r = subprocess.run(["git", "-C", str(repo), "show", f"{ref}:{path}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def git_ls(repo: Path, ref: str, prefix: str) -> list[str]:
    r = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", ref, prefix], capture_output=True, text=True)
    return r.stdout.split()


def src(cell) -> str:
    s = cell.get("source", "")
    return "".join(s) if isinstance(s, list) else s


def is_vl(cell) -> bool:
    return str(cell.get("id", "")).startswith("vl-")


def signatures(code: str) -> dict:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[n.name] = ast.unparse(n.args)
    return out


def todo_lines(code: str) -> list[str]:
    return [l.strip() for l in code.splitlines() if "TODO" in l]


def n_not_impl(code: str) -> int:
    return len(re.findall(r"raise\s+NotImplementedError", code))


class _MaskViz(ast.NodeTransformer):
    """viz_modules の関数呼び出しだけからなる文（式文・代入）を取り除く。print の中の表示用の文字列は変えない"""

    def __init__(self, modules):
        self.modules = set(modules)

    def _is_viz_call(self, node) -> bool:
        if not isinstance(node, ast.Call):
            return False
        f = node.func
        while isinstance(f, ast.Attribute):
            f = f.value
        return isinstance(f, ast.Name) and f.id in self.modules

    def generic_visit(self, node):
        super().generic_visit(node)
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list):
                kept = [s for s in stmts if not ((isinstance(s, ast.Expr) and self._is_viz_call(s.value))
                                                 or (isinstance(s, ast.Assign) and self._is_viz_call(s.value)))]
                setattr(node, field, kept or [ast.Pass()])
        return node


def masked(code: str, modules) -> str | None:
    try:
        return ast.dump(_MaskViz(modules).visit(ast.parse(code)))
    except SyntaxError:
        return None


def count_tests(code: str) -> tuple[int, int]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return (0, 0)
    tests = sum(isinstance(n, ast.FunctionDef) and n.name.startswith("test") for n in ast.walk(tree))
    asserts = sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr.startswith("assert") for n in ast.walk(tree))
    asserts += sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
    return tests, asserts


def run(topic: Path, base: str, cfg: dict) -> dict:
    repo = Path(subprocess.run(["git", "-C", str(topic), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip())
    rel = topic.resolve().relative_to(repo)
    declared = cfg.get("declared_changes", {})
    viz = cfg.get("viz_modules", [])
    R, details = {}, {}

    def put(k, name, ok, detail=""):
        R[k] = {"check": name, "ok": bool(ok), "detail": detail}

    nb_path = cfg["notebook"]
    old = json.loads(git_show(repo, base, f"{rel}/{nb_path}"))
    new = json.loads((topic / nb_path).read_text(encoding="utf-8"))
    oc = old["cells"]
    nc = [c for c in new["cells"] if not is_vl(c)]
    oids, nids = [c.get("id") for c in oc], [c.get("id") for c in nc]
    put("P1", "既存のセル ID と相対順序が同じ（vl- を除く）", oids == nids,
        f"前 {len(oids)}・後 {len(nids)}（vl- の追加 {sum(is_vl(c) for c in new['cells'])}）" + ("" if oids == nids else f"、違い {sorted(set(oids) ^ set(nids))[:5]}"))
    by_id = {c.get("id"): c for c in nc}
    pref = tuple(cfg.get("task_prefixes", []))
    tasks = [c for c in oc if c["cell_type"] == "code" and src(c).lstrip().startswith(pref)]
    diff_tasks = [c["id"] for c in tasks if c["id"] not in by_id or src(by_id[c["id"]]) != src(c)]
    put("P2", "学生実装課題のセルがバイト単位で同じ", tasks and not diff_tasks, f"{len(tasks)} セル" + (f"、違い {diff_tasks}" if diff_tasks else ""))

    mods_old = {p: git_show(repo, base, f"{rel}/{p}").decode("utf-8") for p in sorted(x[len(str(rel)) + 1:] for x in git_ls(repo, base, f"{rel}/"))
                if p.endswith(".py") and "/" not in p}
    mods_new = {p: (topic / p).read_text(encoding="utf-8") for p in mods_old if (topic / p).exists()}
    code_old = "\n".join(src(c) for c in oc if c["cell_type"] == "code")
    code_new = "\n".join(src(c) for c in nc if c["cell_type"] == "code")
    sig_diff = []
    if signatures(code_old) != signatures(code_new):
        sig_diff.append("Notebook")
    for p in mods_old:
        so, sn = signatures(mods_old[p]), signatures(mods_new.get(p, ""))
        lost = {k: v for k, v in so.items() if sn.get(k) != v}
        if lost:
            sig_diff.append(f"{p}: {sorted(lost)}")
    put("P3", "関数シグネチャが同じ（Notebook・既存モジュール。追加は可）", not sig_diff, "; ".join(sig_diff) or f"Notebook {len(signatures(code_old))} 関数・モジュール {len(mods_old)} 個")
    todo_ok = todo_lines(code_old) == todo_lines(code_new) and n_not_impl(code_old) == n_not_impl(code_new)
    for p in mods_old:
        todo_ok &= todo_lines(mods_old[p]) == todo_lines(mods_new.get(p, "")) and n_not_impl(mods_old[p]) == n_not_impl(mods_new.get(p, ""))
    put("P4", "TODO の行と raise NotImplementedError の数が同じ", todo_ok,
        f"Notebook：TODO {len(todo_lines(code_old))} 行、NotImplementedError {n_not_impl(code_old)} 個")

    changed_code, bad_code = [], []
    for c in oc:
        if c["cell_type"] != "code" or c["id"] not in by_id or src(by_id[c["id"]]) == src(c):
            continue
        same = masked(src(c), viz) == masked(src(by_id[c["id"]]), viz)
        kind = "可視化の文だけの変更" if same else ("申告済みの変更" if c["id"] in declared else "未申告の計算の変更")
        changed_code.append({"id": c["id"], "kind": kind, "reason": declared.get(c["id"], "")})
        if kind == "未申告の計算の変更":
            bad_code.append(c["id"])
    details["changed_code_cells"] = changed_code
    put("P5", "計算の同一性（可視化の文を除いた AST が同じ、または申告済み）", not bad_code,
        f"変更 {len(changed_code)} セル：" + "、".join(f"{x['id']}（{x['kind']}）" for x in changed_code) if changed_code else "変更なし")
    changed_md = [c["id"] for c in oc if c["cell_type"] == "markdown" and c["id"] in by_id and src(by_id[c["id"]]) != src(c)]
    put("P6", "既存の Markdown の変更は申告済みのものだけ", all(i in declared for i in changed_md), f"変更 {changed_md or 'なし'}")
    details["changed_markdown_cells"] = [{"id": i, "reason": declared.get(i, "（未申告）")} for i in changed_md]

    dglobs = cfg.get("data_globs", ["data/**/*"])
    dfiles = [x[len(str(rel)) + 1:] for x in git_ls(repo, base, f"{rel}/") if any(fnmatch.fnmatch(x[len(str(rel)) + 1:], g) for g in dglobs)]
    ddiff = [p for p in dfiles if not (topic / p).exists() or hashlib.sha256((topic / p).read_bytes()).hexdigest() != hashlib.sha256(git_show(repo, base, f"{rel}/{p}")).hexdigest()]
    put("P7", "データファイルの SHA-256 が基準と同じ", not ddiff, f"{len(dfiles)} ファイル" + (f"、違い {ddiff}" if ddiff else ""))

    tfiles = [x[len(str(rel)) + 1:] for x in git_ls(repo, base, f"{rel}/tests/")]
    tchanged, tweak = [], []
    for p in tfiles:
        o = git_show(repo, base, f"{rel}/{p}").decode("utf-8")
        n = (topic / p).read_text(encoding="utf-8") if (topic / p).exists() else ""
        if o != n:
            (to, ao), (tn, an) = count_tests(o), count_tests(n)
            tchanged.append({"file": p, "tests": f"{to}→{tn}", "asserts": f"{ao}→{an}", "reason": declared.get(p, "（未申告）")})
            if tn < to or an < ao or p not in declared:
                tweak.append(p)
    put("P8", "テストの関数・assert が減っていない・変更は申告済み", not tweak, f"{len(tfiles)} ファイル、変更 {[x['file'] for x in tchanged] or 'なし'}")
    details["changed_tests"] = tchanged

    mchanged, mbad = [], []
    for p in mods_old:
        if mods_new.get(p) == mods_old[p]:
            continue
        same = masked(mods_old[p], viz) == masked(mods_new.get(p, ""), viz)
        mchanged.append({"file": p, "masked_ast_same": same, "reason": declared.get(p, "（未申告）")})
        if p not in declared:
            mbad.append(p)
    put("P9", "既存モジュールの変更は申告済みのものだけ", not mbad, f"変更 {[x['file'] for x in mchanged] or 'なし'}")
    details["changed_modules"] = mchanged
    details["new_files"] = sorted(str(p.relative_to(topic)) for p in topic.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                                  and not p.is_symlink() and not any(q.is_symlink() for q in p.parents if topic in q.parents)
                                  and f"{rel}/{p.relative_to(topic)}" not in set(git_ls(repo, base, f"{rel}/"))
                                  and not str(p.relative_to(topic)).startswith(("dist/", "solutions/", "results/")))
    summary = {"ok": all(v["ok"] for v in R.values()), "passed": sum(v["ok"] for v in R.values()), "total": len(R),
               "base": base, "base_commit": subprocess.run(["git", "-C", str(repo), "rev-parse", base], capture_output=True, text=True).stdout.strip()}
    return {"summary": summary, "checks": R, "details": details}


def to_markdown(title: str, res: dict) -> str:
    s = res["summary"]
    out = [f"# 教材の保護検査：{title}", "", f"基準 `{s['base']}`（{s['base_commit'][:12]}）　結果 **{'合格' if s['ok'] else '不合格'}** {s['passed']}/{s['total']}", "",
           "| # | 検査 | 結果 | 詳細 |", "| --- | --- | --- | --- |"]
    out += [f"| {k} | {v['check']} | {'✅' if v['ok'] else '❌'} | {v['detail']} |" for k, v in res["checks"].items()]
    d = res["details"]
    for key, head in (("changed_code_cells", "変更したコードセル"), ("changed_markdown_cells", "変更した Markdown セル"),
                      ("changed_modules", "変更したモジュール"), ("changed_tests", "変更したテスト")):
        if d.get(key):
            out += ["", f"## {head}", ""] + [f"- {json.dumps(x, ensure_ascii=False)}" for x in d[key]]
    out += ["", "## 追加したファイル", ""] + [f"- `{p}`" for p in d.get("new_files", [])]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="教材の中身の保護検査（教員用）")
    ap.add_argument("--topic-dir", required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--config", required=True)
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    topic = Path(a.topic_dir).resolve()
    res = run(topic, a.base, json.loads(Path(a.config).read_text(encoding="utf-8")))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.md:
        Path(a.md).write_text(to_markdown(topic.name, res), encoding="utf-8")
    for k, v in res["checks"].items():
        print(f"{k} {'OK ' if v['ok'] else 'NG '} {v['check']}：{v['detail']}")
    print(f"結果: {'合格' if res['summary']['ok'] else '不合格'} {res['summary']['passed']}/{res['summary']['total']}")
    return 0 if res["summary"]["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
