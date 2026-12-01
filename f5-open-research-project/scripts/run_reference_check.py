"""【教員用】参照実装と誤りの例で、学生用の教材（Notebook・unittest）を検証する（D3 の run_reference_check.py を F5 向けに書き直したもの）

配布物と同じファイル（scripts/build_student_package.py の許可リスト）を一時フォルダにコピーして、次を確かめる。
  A. 未実装のまま（State A）: unittest が成功する（学生課題はスキップ）。Notebook を最後まで実行でき、[OK]・[NG]・[エラー]・セルの例外が出ない。
  B. 必須だけ（State B）     : 選択の 6 関数だけが未実装。unittest は選択のテストだけスキップ。Notebook は [NG]・[エラー]・例外なしで、
                              必須の実験 1〜7 の表が出る。
  C. すべて（State C）       : unittest がスキップなしで成功。Notebook の動作確認がすべて [OK]、[未実装]・未実装の [スキップ] が出ない。
  C2. matplotlib なし         : State C の Notebook を、matplotlib を import できない設定で実行する。unittest は matplotlib のない Python で実行する。
  C3. 親フォルダから          : unittest を、配布フォルダの親フォルダから -s で実行する。
  M. 誤りの例（学生）         : solutions/student_mistakes.py の MISTAKES を 1 つずつ State C に入れて、unittest と（--notebook なら）Notebook で検出されるか。
  T. 誤りの例（教員提供）     : TEACHER_MUTATIONS を入れて、unittest が失敗するか。

■ 検出の方法の区別
  unittest：assertion_failure（失敗）・exception（テストの中の例外）・timeout（プロセスの時間切れ）・resource_limit_exceeded（MemoryError）・
            infrastructure_error（テストを実行できない）・survived（検出されない）
  Notebook：assertion_failure（[NG]）・check_timeout（確認の時間の上限：無限ループ）・cell_error（[エラー]・セルの例外）・
            timeout（セルの時間切れ）・dead_kernel（カーネルの停止。**判定保留 inconclusive**）・survived
  検出とみなすのは unittest の assertion_failure・exception・timeout・resource_limit_exceeded、Notebook の assertion_failure・check_timeout・
  cell_error・timeout。dead_kernel・infrastructure_error は判定保留（検出に数えない）。
  equivalent（同値の候補）の誤りは、検出されなくても「同値」として別に数える。
■ 記録：誤りの例ごとの結果を --audit-dir（既定 ~/Programming_Lab_2026/teacher_audit/f5/mutations）に JSON で保存する。
  --reuse のとき、配布物のファイル・誤りのコード・このスクリプトの SHA-256 が同じ記録だけを再利用する（中断しても再開できる）。
  --only name1,name2 で対象を指定して再実行できる。
誤りの例は、メモリの上限（2 GB）と時間の上限を付けた別のプロセスで、--jobs 個ずつ並行して実行する。

使い方（f5-open-research-project ディレクトリで。nbclient・ipykernel がある Python で実行する）:
    <python> scripts/run_reference_check.py [--states] [--mutations] [--notebook] [--only a,b] [--jobs 3] [--reuse]
"""

import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOLUTIONS = PROJECT_DIR / "solutions"
DEFAULT_AUDIT = Path.home() / "Programming_Lab_2026" / "teacher_audit" / "f5" / "mutations"
SYSTEM_PYTHON = "/usr/bin/python3"           # matplotlib のない Python（unittest の確認用）
TAGS = ["OK", "NG", "未実装", "エラー", "スキップ"]
OPTIONAL_TEST_MODULE = "test_optional"
UNITTEST_DETECTED = {"assertion_failure", "exception", "timeout", "resource_limit_exceeded"}
NOTEBOOK_DETECTED = {"assertion_failure", "check_timeout", "cell_error", "timeout"}
OUTPUTS = {
    "core": ["実験 C1：rule（Benchmark）", "実験 C2：BFS と Dijkstra 法", "実験 C3：規模と探索の手間", "実験 C4b", "実験 C5"],
    "A": ["実験 A1：Benchmark 全体", "実験 A2：閾値", "実験 A3a", "実験 A3b"],
    "B": ["実験 B1", "実験 B2：規模と展開数", "実験 B3：順序の手法"],
    "E": ["実験 E1〜E3", "実験 E4・E5", "実験 E6：制御周期", "実験 E7：規模と計算資源"],
    "F": ["実験 F1：密行列とイベント駆動", "条件 A：N = 32", "実験 F4：SNN のパラメータ"],
}
REQUIRED_OUTPUTS = [x for v in OUTPUTS.values() for x in v]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


package = load(PROJECT_DIR / "scripts" / "build_student_package.py", "build_student_package")
sys.path.insert(0, str(SOLUTIONS))
reference = load(SOLUTIONS / "reference_solutions.py", "reference_solutions")
mistakes = load(SOLUTIONS / "student_mistakes.py", "student_mistakes")


def limit_resources():
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024 ** 3, 2 * 1024 ** 3))


def run(cmd, cwd, timeout=600, env=None):
    start = time.perf_counter()
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, preexec_fn=limit_resources, env=env)
        return proc.returncode, proc.stdout + proc.stderr, time.perf_counter() - start
    except subprocess.TimeoutExpired:
        return "timeout", "", time.perf_counter() - start


def notebook_with(files, replacements):
    """学生実装課題のセルのうち、replacements（関数名 → コード）にある関数のセルを置き換えた Notebook の bytes"""
    nb = json.loads(files[package.NOTEBOOK_NAME].decode("utf-8"))
    replaced = set()
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] != "code" or not src.startswith("# 【学生実装課題："):
            continue
        name = re.search(r"^def (\w+)\(", src, re.M).group(1)
        if name in replacements:
            cell["source"] = src.splitlines()[0] + "\n" + replacements[name].strip() + "\n"
            replaced.add(name)
    missing = set(replacements) - replaced
    if missing:
        raise SystemExit(f"Notebook に見つからない関数: {missing}")
    return (json.dumps(nb, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def make_copy(base, name, files, solutions=None, patch=None):
    target = base / name / package.PACKAGE_NAME
    copied = dict(files)
    if solutions is not None:
        copied[package.NOTEBOOK_NAME] = notebook_with(files, solutions)
    if patch:
        path, old, new = patch
        text = copied[path].decode("utf-8")
        if text.count(old) != 1:
            raise SystemExit(f"教員提供のモジュールの誤りの例を入れられません: {path}")
        copied[path] = text.replace(old, new).encode("utf-8")
    for rel, data in copied.items():
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return target


def env_for(no_matplotlib=False, base=None):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP",
                                                             "F5_ENABLE_LIVE_LLM", "F5_REAL_ROBOT_ENABLE", "F5_NOTEBOOK")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if no_matplotlib:
        block = base / "_block_matplotlib"
        (block / "matplotlib").mkdir(parents=True, exist_ok=True)
        (block / "matplotlib" / "__init__.py").write_text('raise ImportError("matplotlib を使えない設定（検証用）")\n', encoding="utf-8")
        env["PYTHONPATH"] = str(block)
    return env


def run_unittest(folder, python=None, cwd=None, start="tests", timeout=600, top=None):
    cmd = [python or sys.executable, "-m", "unittest", "discover", "-s", start] + (["-t", top] if top else [])
    code, out, sec = run(cmd, cwd or folder, timeout, env_for())
    ran = re.search(r"Ran (\d+) test", out)
    skipped = re.search(r"skipped=(\d+)", out)
    if code == "timeout":
        status = "timeout"
    elif "MemoryError" in out:
        status = "resource_limit_exceeded"
    elif not ran:
        status = "infrastructure_error"
    elif code == 0:
        status = "passed"
    elif re.search(r"failures=\d+", out):
        status = "assertion_failure"
    else:
        status = "exception"
    return {"status": status, "ran": int(ran.group(1)) if ran else 0, "skipped": int(skipped.group(1)) if skipped else 0,
            "seconds": round(sec, 1), "tail": out[-1500:] if status != "passed" else ""}


NB_RUNNER = r'''
import json, sys
import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import DeadKernelError, CellTimeoutError
nb = nbformat.read(sys.argv[1], as_version=4)
client = NotebookClient(nb, timeout=int(sys.argv[3]), kernel_name="python3", resources={"metadata": {"path": sys.argv[2]}}, allow_errors=True)
status = "finished"
try:
    client.execute()
except DeadKernelError:
    status = "dead_kernel"
except CellTimeoutError:
    status = "timeout"
texts, errors = [], []
for i, c in enumerate(nb.cells):
    if c.cell_type != "code":
        continue
    for o in c.get("outputs", []):
        if o.get("output_type") == "error":
            errors.append(f"セル {i}: {o.get('ename')}: {o.get('evalue')}"[:300])
        elif "text" in o:
            texts.append(o["text"])
print(json.dumps({"status": status, "text": "\n".join(texts), "errors": errors}, ensure_ascii=False))
'''


def run_notebook(folder, timeout=900, no_matplotlib=False, cwd=None):
    """cwd：カーネルの作業フォルダ（既定は Notebook のフォルダ。親フォルダから開いた場合の確認に folder.parent）"""
    runner = folder.parent / "_nb_runner.py"
    runner.write_text(NB_RUNNER, encoding="utf-8")
    code, out, sec = run([sys.executable, str(runner), str(folder / package.NOTEBOOK_NAME), str(cwd or folder), "120"], folder, timeout,
                         env_for(no_matplotlib, folder.parent))
    if code == "timeout":
        return {"status": "timeout", "seconds": round(sec, 1)}
    try:
        line = next(l for l in reversed(out.strip().splitlines()) if l.startswith('{"status"'))   # カーネルの警告（stderr）を除く
        data = json.loads(line)
    except (json.JSONDecodeError, StopIteration):
        return {"status": "infrastructure_error", "seconds": round(sec, 1), "tail": out[-1500:]}
    text = data["text"]
    counts = {t: len(re.findall(rf"^\[{t}\]", text, re.M)) for t in TAGS}
    counts["未実装スキップ"] = text.count("がまだ未実装")
    timeouts = text.count("秒以内に終わりませんでした")
    ng_lines = [l for l in text.splitlines() if l.startswith("[NG]") or l.startswith("[エラー]")][:8]
    result = {"status": data["status"], "counts": counts, "cell_errors": data["errors"], "check_timeouts": timeouts,
              "ng_lines": ng_lines, "seconds": round(sec, 1), "text_outputs": text,
              "matplotlib_used": "matplotlib: あり" in text}
    return result


def classify_notebook(r):
    if r["status"] in ("dead_kernel", "infrastructure_error"):
        return "inconclusive"
    if r["status"] == "timeout":
        return "timeout"
    if r.get("check_timeouts"):
        return "check_timeout"
    if r["counts"]["NG"]:
        return "assertion_failure"
    if r["counts"]["エラー"] or r["cell_errors"]:
        return "cell_error"
    return "survived"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(files, extra):
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode())
        h.update(sha(files[rel]).encode())
    h.update(sha(Path(__file__).read_bytes()).encode())
    h.update(extra.encode("utf-8"))
    return h.hexdigest()


# ----------------------------------------------------------------------
STATE_SETS = {
    "A_none": [], "B_core": ["core"], "core_A": ["core", "A"], "core_B": ["core", "B"], "core_E": ["core", "E"],
    "core_F": ["core", "F"], "core_EF": ["core", "E", "F"], "C_all": ["all"],
}


def names_for(spec):
    if spec == ["all"]:
        return list(reference.SOLUTIONS)
    if not spec:
        return []
    return reference.route_set(*[r for r in spec if r != "core"])


def check_states(files, base, notebook):
    """状態ごとに unittest と Notebook を確かめる。各状態で、実装した部分の実験の表が出て、[NG]・[エラー]・セルの例外がないこと"""
    report, problems = {}, []
    for state, spec in STATE_SETS.items():
        names = names_for(spec)
        folder = make_copy(base, state, files, {n: reference.SOLUTIONS[n] for n in names} if names else None)
        u = run_unittest(folder)
        report[f"{state}_unittest"] = u
        if u["status"] != "passed" or (state == "C_all" and u["skipped"] != 0) or (state == "A_none" and u["skipped"] == 0):
            problems.append(f"{state} の unittest（{u['status']}、スキップ {u['skipped']}）")
        if not notebook:
            continue
        r = run_notebook(folder)
        expect = sum((OUTPUTS[k] for k in (["core", "A", "B", "E", "F"] if spec == ["all"] else spec)), [])
        text = r.pop("text_outputs", "")
        r["missing_outputs"] = [k for k in expect if k not in text]
        report[f"{state}_notebook"] = r
        bad = r["status"] != "finished" or r["cell_errors"] or r["counts"]["NG"] or r["counts"]["エラー"] or r["missing_outputs"]
        if state == "A_none" and r["counts"]["OK"]:
            bad = True
        if state == "C_all" and (r["counts"]["未実装"] or r["counts"]["未実装スキップ"]):
            bad = True
        if bad:
            problems.append(f"{state} の Notebook")
        if state == "C_all":
            nn = run_notebook(folder, no_matplotlib=True)
            text = nn.pop("text_outputs", "")
            nn["missing_outputs"] = [k for k in expect if k not in text]
            report["C_notebook_no_matplotlib"] = nn
            par = run_notebook(folder, cwd=folder.parent)
            text = par.pop("text_outputs", "")
            par["missing_outputs"] = [k for k in expect if k not in text]
            report["C_notebook_from_parent"] = par
            for key, x in (("C_notebook_no_matplotlib", nn), ("C_notebook_from_parent", par)):
                if x["status"] != "finished" or x["cell_errors"] or x["counts"]["NG"] or x["counts"]["エラー"] or x["missing_outputs"]:
                    problems.append(key)
            if nn["matplotlib_used"]:
                problems.append("matplotlib を止められていない")
    c = base / "C_all" / package.PACKAGE_NAME
    for key, kw in (("C_unittest_no_matplotlib_python", {"python": SYSTEM_PYTHON}),
                    ("C_unittest_from_parent", {"cwd": c.parent, "start": f"{package.PACKAGE_NAME}/tests", "top": package.PACKAGE_NAME})):
        report[key] = run_unittest(c, **kw)
        if report[key]["status"] != "passed" or report[key]["skipped"] != 0:
            problems.append(key)
    report["problems"] = problems
    return report


def mutation_job(name, desc, func, code, kind, files, base, notebook, audit_dir, reuse):
    fp = fingerprint(files, f"{name}\n{func}\n{code}\n{notebook}")
    record_path = audit_dir / f"{name}.json"
    if reuse and record_path.exists():
        old = json.loads(record_path.read_text(encoding="utf-8"))
        if old.get("fingerprint") == fp:
            old["reused"] = True
            return old
    sols = dict(reference.SOLUTIONS)
    sols[func] = code
    folder = make_copy(base, f"m_{name}", files, sols)
    u = run_unittest(folder, timeout=300)
    record = {"name": name, "description": desc, "function": func, "kind": kind, "fingerprint": fp,
              "unittest": u["status"], "unittest_detail": {k: u[k] for k in ("ran", "skipped", "seconds")}, "reused": False,
              "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if notebook:
        nb = run_notebook(folder, timeout=900)
        record["notebook"] = classify_notebook(nb)
        nb.pop("text_outputs", None)
        record["notebook_detail"] = {k: nb.get(k) for k in ("status", "counts", "check_timeouts", "seconds", "ng_lines", "cell_errors")}
    shutil.rmtree(folder.parent, ignore_errors=True)
    audit_dir.mkdir(parents=True, exist_ok=True)
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return record


def teacher_job(name, desc, path, old, new, files, base, audit_dir, reuse):
    fp = fingerprint(files, f"teacher\n{name}\n{path}\n{old}\n{new}")
    record_path = audit_dir / f"teacher_{name}.json"
    if reuse and record_path.exists():
        prev = json.loads(record_path.read_text(encoding="utf-8"))
        if prev.get("fingerprint") == fp:
            prev["reused"] = True
            return prev
    folder = make_copy(base, f"t_{name}", files, dict(reference.SOLUTIONS), patch=(path, old, new))
    u = run_unittest(folder, timeout=300)
    record = {"name": name, "description": desc, "file": path, "fingerprint": fp, "unittest": u["status"],
              "unittest_detail": {k: u[k] for k in ("ran", "skipped", "seconds")}, "reused": False,
              "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    shutil.rmtree(folder.parent, ignore_errors=True)
    audit_dir.mkdir(parents=True, exist_ok=True)
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--states", action="store_true", help="State A・B・C などを確かめる")
    parser.add_argument("--mutations", action="store_true", help="誤りの例を確かめる")
    parser.add_argument("--notebook", action="store_true", help="Notebook も実行する")
    parser.add_argument("--only", default="")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--audit-dir", default=str(DEFAULT_AUDIT))
    parser.add_argument("--work-dir", default=None)
    args = parser.parse_args()
    files = package.collect_files()
    package.verify(files)
    audit_dir = Path(args.audit_dir)
    work = Path(tempfile.mkdtemp(prefix="f5check_", dir=args.work_dir))
    summary = {"started_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "python": sys.version.split()[0]}
    try:
        if args.states:
            rep = check_states(files, work, args.notebook)
            summary["states"] = rep
            print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk not in ("tail", "ng_lines")})
                              for k, v in rep.items()}, ensure_ascii=False, indent=1))
        if args.mutations:
            only = {x for x in args.only.split(",") if x}
            jobs = [(n, v) for n, v in mistakes.MISTAKES.items() if not only or n in only]
            tjobs = [(n, v) for n, v in mistakes.TEACHER_MUTATIONS.items() if not only or n in only]
            print(f"誤りの例：学生 {len(jobs)}・教員提供 {len(tjobs)}、並列 {args.jobs}、Notebook {'あり' if args.notebook else 'なし'}", flush=True)
            results = []
            with concurrent.futures.ThreadPoolExecutor(args.jobs) as ex:
                futs = [ex.submit(mutation_job, n, d, f, c, k, files, work, args.notebook, audit_dir, args.reuse) for n, (d, f, c, k) in jobs]
                futs += [ex.submit(teacher_job, n, d, p, o, nw, files, work, audit_dir, args.reuse) for n, (d, p, o, nw) in tjobs]
                for fut in concurrent.futures.as_completed(futs):
                    r = fut.result()
                    results.append(r)
                    print(f"  {r['name']:<28} unittest={r['unittest']:<24} notebook={r.get('notebook', '-'):<18}"
                          f"{' (再利用)' if r.get('reused') else ''}", flush=True)
            summary["mutations"] = sorted(results, key=lambda r: r["name"])
            student = [r for r in results if "function" in r]
            bugs = [r for r in student if r["kind"] == "bug"]
            eq = [r for r in student if r["kind"] == "equivalent"]
            det_u = [r for r in bugs if r["unittest"] in UNITTEST_DETECTED]
            det_n = [r for r in bugs if r.get("notebook") in NOTEBOOK_DETECTED]
            inconclusive = [r["name"] for r in results if r["unittest"] == "infrastructure_error" or r.get("notebook") == "inconclusive"]
            survived_u = [r["name"] for r in bugs if r["unittest"] not in UNITTEST_DETECTED]
            survived_n = [r["name"] for r in bugs if args.notebook and r.get("notebook") not in NOTEBOOK_DETECTED]
            teacher = [r for r in results if "file" in r]
            print(f"\n学生の誤り（bug）{len(bugs)}：unittest で検出 {len(det_u)}" + (f"、Notebook で検出 {len(det_n)}" if args.notebook else ""))
            print(f"  unittest で検出されない: {survived_u}")
            if args.notebook:
                print(f"  Notebook で検出されない: {survived_n}")
            print(f"同値の候補 {len(eq)}：" + ", ".join(f"{r['name']}（unittest {r['unittest']}・Notebook {r.get('notebook', '-')}）" for r in eq))
            print(f"教員提供の誤り {len(teacher)}：unittest で検出 {sum(r['unittest'] in UNITTEST_DETECTED for r in teacher)}")
            print(f"判定保留: {inconclusive}")
        summary["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        audit_dir.parent.mkdir(parents=True, exist_ok=True)
        out = audit_dir.parent / f"reference_check_{time.strftime('%Y%m%d_%H%M%S')}.json"
        out.write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"\n記録: {out}")
        problems = summary.get("states", {}).get("problems", [])
        if problems:
            print("問題:", problems)
            return 1
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
