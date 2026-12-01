"""【教員用】参照実装と誤りの例で、学生用の教材（Notebook・テスト）を検証する

配布物と同じファイル（scripts/build_student_package.py の許可リスト）を一時フォルダにコピーして、次を確かめる。
  1. 未実装のまま（State A）: unittest が成功する（学生課題はスキップ）。Notebook を最後まで実行でき、[OK]・[NG]・[エラー] が出ない。
  2. 参照実装（State C）    : Notebook の学生実装課題のセルを solutions/reference_solutions.py に置き換える。
                             unittest がスキップなしで成功し、Notebook の動作確認がすべて [OK]、[未実装]・[スキップ] が出ない。
                             Bellman–Ford 法に渡されたグラフの最大の大きさを記録し、50 ノード・500 辺以下であることを確かめる。
  2b. 必須だけ（State B）   : 選択課題だけがスキップされ、必須の実験がすべて動く。
  2c. 必須 ＋ 各ルート      : ルートごと。
  3. 親フォルダから・matplotlib なし。
  4. 誤りの例（学生）       : solutions/student_mistakes.py の MISTAKES を 1 つずつ入れて、unittest と（--notebook なら）Notebook で検出されるか。
  4b. 誤りの例（教員提供）  : TEACHER_MUTATIONS（disasterbench の誤り）を入れて、unittest（test_bench）が失敗するか。

■ 検出の方法の区別（2026-12-01）
  unittest：assertion_failure（失敗）・exception（テストの中の例外）・timeout（プロセスの時間切れ）・
            resource_limit_exceeded（MemoryError）・infrastructure_error（テストを実行できない）・survived（検出されない）
  Notebook：assertion_failure（[NG]）・check_timeout（確認の時間の上限 10 秒：無限ループ）・cell_error（[エラー]・セルの例外）・
            timeout（セルの時間切れ）・dead_kernel（カーネルの停止。**原因が分からないので判定保留 inconclusive**）・survived
  検出とみなすのは、unittest は assertion_failure・exception・timeout・resource_limit_exceeded、
  Notebook は assertion_failure・check_timeout・cell_error・timeout。dead_kernel・infrastructure_error は判定保留（検出に数えない）。
  正常な参照実装が同じ環境・同じ上限で成功すること（1・2）を先に確かめる。
誤りの例は、メモリの上限（2 GB）と時間の上限を付けた別のプロセスで、3 つずつ並行して実行する。

使い方（d3-earthquake-route-planning ディレクトリで。nbclient・ipykernel がある Python で実行する）:
    <python> scripts/run_reference_check.py [--work-dir <dir>] [--notebook] [--only name1,name2] [--jobs 3]
"""

import argparse
import concurrent.futures
import importlib.util
import json
import re
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOLUTIONS = PROJECT_DIR / "solutions"
TAGS = ["OK", "NG", "未実装", "エラー", "スキップ"]
# 必須の学生実装課題は 12 関数。選択の 6 関数（ルート A・B・C・D・共通）は tests/test_optional だけが使う
OPTIONAL_TEST_MODULES = ("test_optional",)
OPTIONAL_EXPERIMENTS = {"optional_"}
UNITTEST_DETECTED = {"assertion_failure", "exception", "timeout", "resource_limit_exceeded"}
NOTEBOOK_DETECTED = {"assertion_failure", "check_timeout", "cell_error", "timeout"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


package = load(PROJECT_DIR / "scripts" / "build_student_package.py", "build_student_package")
reference = load(SOLUTIONS / "reference_solutions.py", "reference_solutions")
mistakes = load(SOLUTIONS / "student_mistakes.py", "student_mistakes")
REQUIRED = reference.REQUIRED
BF_PROBE = '''

import disasterbench as _db_probe
_bf_student = bellman_ford
def bellman_ford(graph, source, weight, early_stop=True, trace=None):
    _db_probe.BF_SIZES_SEEN.append((len(graph["nodes"]), len(graph["edges"])))
    return _bf_student(graph, source, weight, early_stop, trace)
'''


def limit_resources():
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024 ** 3, 2 * 1024 ** 3))


def run(cmd, cwd, timeout=300, env=None):
    start = time.perf_counter()
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              preexec_fn=limit_resources, env=env)
        return proc.returncode, proc.stdout + proc.stderr, time.perf_counter() - start
    except subprocess.TimeoutExpired:
        return "timeout", "", time.perf_counter() - start


def notebook_with(files, replacements, probe=False):
    """学生実装課題のセルのうち、replacements（関数名 → コード）にある関数のセルを置き換えた Notebook の bytes"""
    nb = json.loads(files[package.NOTEBOOK_NAME].decode("utf-8"))
    replaced = set()
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] != "code" or not src.startswith("# 【学生実装課題："):
            continue
        name = re.search(r"^def (\w+)\(", src, re.M).group(1)
        if name in replacements:
            cell["source"] = src.splitlines()[0] + "\n" + replacements[name].strip() + "\n" + (BF_PROBE if probe and name == "bellman_ford" else "")
            replaced.add(name)
    missing = set(replacements) - replaced
    if missing:
        raise SystemExit(f"Notebook に見つからない関数: {missing}")
    if probe:
        nb["cells"].append({"cell_type": "code", "metadata": {}, "outputs": [], "execution_count": None,
                            "source": "import json as _j\nimport disasterbench as _db\nprint('BF_SIZES ' + _j.dumps(_db.BF_SIZES_SEEN))\n"})
    return (json.dumps(nb, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def make_copy(base, name, files, solutions=None, folder_name=None, probe=False, patch=None):
    target = base / name / (folder_name or package.PACKAGE_NAME)
    copied = dict(files)
    if solutions is not None:
        copied[package.NOTEBOOK_NAME] = notebook_with(files, solutions, probe=probe)
    if probe:
        copied["disasterbench.py"] = copied["disasterbench.py"] + "\nBF_SIZES_SEEN = []   # 検証用（参照実装の Notebook で、Bellman–Ford 法に渡されたグラフの大きさを記録する）\n".encode("utf-8")
    if patch:
        path, old, new = patch
        text = copied[path].decode("utf-8")
        if text.count(old) != 1:
            raise SystemExit(f"教員提供のモジュールの誤りの例を入れられません: {path} {old[:40]}")
        copied[path] = text.replace(old, new).encode("utf-8")
    package.write_package(copied, target)
    return target


def execute_notebook(folder, cwd=None, allow_errors=False, timeout=900, block_matplotlib=None, cell_timeout=None):
    """Notebook を実行し、行頭の [OK] などの数、セルの例外の数、時間切れ・カーネルの停止、実行時間を返す（途中で止まっても、それまでの数を返す）"""
    nb_path = folder / package.NOTEBOOK_NAME
    cell_timeout = cell_timeout or (180 if allow_errors else 300)
    script = (
        "import json, nbformat, sys\n"
        "from nbclient import NotebookClient\n"
        "from nbclient.exceptions import CellTimeoutError, DeadKernelError\n"
        f"nb = nbformat.read({str(nb_path)!r}, as_version=4)\n"
        "stop = None\n"
        "try:\n"
        f"    NotebookClient(nb, timeout={cell_timeout}, kernel_name='python3', allow_errors={allow_errors},"
        f" resources={{'metadata': {{'path': {str(cwd or folder)!r}}}}}).execute()\n"
        "except CellTimeoutError:\n"
        f"    if not {allow_errors}:\n"
        "        raise\n"
        "    stop = 'timeout'\n"
        "except DeadKernelError:\n"
        f"    if not {allow_errors}:\n"
        "        raise\n"
        "    stop = 'dead_kernel'\n"
        "lines = [l for c in nb.cells if c.cell_type == 'code' for o in c.get('outputs', []) for l in o.get('text', '').splitlines()]\n"
        "json.dump(lines, open('notebook_lines.json', 'w', encoding='utf-8'), ensure_ascii=False)\n"
        f"counts = {{k: sum(l.startswith('[' + k + ']') for l in lines) for k in {TAGS!r}}}\n"
        "counts['cell_errors'] = sum(1 for c in nb.cells if c.cell_type == 'code' for o in c.get('outputs', []) if o.output_type == 'error')\n"
        "counts['images'] = sum(1 for c in nb.cells if c.cell_type == 'code' for o in c.get('outputs', []) if 'image/png' in o.get('data', {}))\n"
        "counts['check_timeouts'] = sum('CheckTimeout' in l for l in lines)\n"
        "counts['stop'] = stop\n"
        "print('RESULT ' + json.dumps(counts, ensure_ascii=False))\n"
    )
    env = None
    if block_matplotlib:                                   # matplotlib を import できない環境を作る
        import os
        blocker = Path(block_matplotlib) / "matplotlib"
        blocker.mkdir(parents=True, exist_ok=True)
        (blocker / "__init__.py").write_text("raise ImportError('matplotlib は使えない設定（検証用）')\n")
        env = dict(os.environ, PYTHONPATH=str(block_matplotlib))
    code, out, seconds = run([sys.executable, "-c", script], folder, timeout=timeout, env=env)
    lines = [line for line in out.splitlines() if line.startswith("RESULT ")]
    if code != 0 or not lines:
        if allow_errors:
            kind = "timeout" if code == "timeout" else ("resource_limit_exceeded" if "MemoryError" in out else "infrastructure_error")
            return {"NG": 0, "エラー": 0, "cell_errors": 0, "check_timeouts": 0, "stop": kind}, seconds
        raise SystemExit(f"Notebook の実行に失敗しました（{folder}）: {code}\n{out[-3000:]}")
    return json.loads(lines[-1][len("RESULT "):]), seconds


def unittest_summary(output):
    def num(pattern):
        m = re.search(pattern, output)
        return int(m.group(1)) if m else 0
    return {"ran": num(r"Ran (\d+) test"), "skipped": num(r"skipped=(\d+)"),
            "failures": num(r"failures=(\d+)"), "errors": num(r"errors=(\d+)")}


def classify_unittest(code, out):
    if code == "timeout":
        return "timeout"
    if code == 0:
        return "survived"
    if "MemoryError" in out:
        return "resource_limit_exceeded"
    s = unittest_summary(out)
    if s["ran"] == 0:
        return "infrastructure_error"
    if s["failures"]:
        return "assertion_failure"
    if s["errors"]:
        return "exception"
    return "infrastructure_error"


def classify_notebook(counts):
    if counts.get("NG"):
        return "assertion_failure"
    if counts.get("check_timeouts"):
        return "check_timeout"
    if counts.get("エラー") or counts.get("cell_errors"):
        return "cell_error"
    if counts.get("stop") in ("timeout", "resource_limit_exceeded"):
        return "timeout" if counts["stop"] == "timeout" else "resource_limit_exceeded"
    if counts.get("stop") in ("dead_kernel", "infrastructure_error"):
        return counts["stop"]
    return "survived"


def check_mistake(base, files, name, description, func_name, wrong, with_notebook, unittest_cmd):
    solutions = dict(reference.SOLUTIONS)
    solutions[func_name] = wrong
    folder = make_copy(base, f"mistake_{name}", files, solutions)
    code, out, sec = run(unittest_cmd, folder, timeout=180)
    ut = classify_unittest(code, out)
    result = {"name": name, "description": description, "function": func_name, "required": func_name in REQUIRED,
              "unittest": ut, "unittest_summary": unittest_summary(out) if code != "timeout" else {"timeout": True}}
    if with_notebook:
        counts, _ = execute_notebook(folder, allow_errors=True, timeout=1500)
        result["notebook"] = classify_notebook(counts)
        result["notebook_counts"] = {k: counts.get(k) for k in ("NG", "エラー", "cell_errors", "check_timeouts", "stop")}
    return result


def main():
    parser = argparse.ArgumentParser(description="参照実装と誤りの例による検証（教員用）")
    parser.add_argument("--work-dir", help="一時フォルダを作る場所")
    parser.add_argument("--notebook", action="store_true", help="誤りの例でも Notebook を実行する（時間がかかる）")
    parser.add_argument("--only", help="誤りの例の名前（カンマ区切り）だけを調べる（1〜3 は省略）")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--json", help="誤りの例の結果を JSON で保存する")
    args = parser.parse_args()
    files = package.collect_files()
    package.verify(files)
    unittest_cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
    ok = True
    only = set(args.only.split(",")) if args.only else None
    with tempfile.TemporaryDirectory(dir=args.work_dir) as tmp:
        base = Path(tmp)
        if not only:
            print("== 1. 未実装のまま（State A） ==")
            folder = make_copy(base, "stub", files)
            code, out, sec = run(unittest_cmd, folder)
            print(f"unittest: 終了コード {code}、{unittest_summary(out)}、{sec:.1f} 秒")
            ok &= code == 0
            counts, sec = execute_notebook(folder)
            print(f"Notebook: {counts}、Run All {sec:.1f} 秒")
            ok &= counts["OK"] == 0 and counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0

            print("\n== 2. 参照実装（State C）＋ Bellman–Ford 法に渡されたグラフの大きさの記録 ==")
            folder = make_copy(base, "reference", files, reference.SOLUTIONS, probe=True)
            code, out, sec = run(unittest_cmd, folder)
            summary = unittest_summary(out)
            print(f"unittest: 終了コード {code}、{summary}、{sec:.1f} 秒")
            ok &= code == 0 and summary["skipped"] == 0
            counts, sec = execute_notebook(folder)
            print(f"Notebook: {counts}、Run All {sec:.1f} 秒")
            ok &= (counts["NG"] == 0 and counts["エラー"] == 0 and counts["未実装"] == 0 and counts["スキップ"] == 0
                   and counts["cell_errors"] == 0 and counts["OK"] > 0)
            lines = json.loads((folder / "notebook_lines.json").read_text(encoding="utf-8"))
            sizes = json.loads(next(l for l in lines if l.startswith("BF_SIZES "))[len("BF_SIZES "):])
            max_n, max_m = max(s[0] for s in sizes), max(s[1] for s in sizes)
            print(f"Bellman–Ford 法の呼び出し {len(sizes)} 回、最大のグラフ {max_n} ノード・{max_m} 辺（上限 50・500）")
            ok &= max_n <= 50 and max_m <= 500

            print("\n== 2b. 必須の 12 関数だけ参照実装（選択の 6 関数は未実装、State B） ==")
            folder = make_copy(base, "required", files, {k: v for k, v in reference.SOLUTIONS.items() if k in REQUIRED})
            code, out, sec = run(unittest_cmd + ["-v"], folder)
            summary = unittest_summary(out)
            skipped = set(re.findall(r"^test_\w+ \((.*?)\) .*?\.\.\. skipped", out, re.M))
            print(f"unittest: 終了コード {code}、{summary}、スキップしたテスト（すべて選択課題のはず）: {sorted(skipped)}")
            ok &= code == 0 and all(any(m in s for m in OPTIONAL_TEST_MODULES) for s in skipped) and bool(skipped)
            counts, sec = execute_notebook(folder)
            lines = json.loads((folder / "notebook_lines.json").read_text(encoding="utf-8"))
            bad_todo = [l for l in lines if l.startswith("[未実装]") and "（選択）" not in l]
            bad_skip = [l for l in lines if l.startswith("[スキップ]") and not any(n in l for n in OPTIONAL_EXPERIMENTS)]
            print(f"Notebook: {counts}、Run All {sec:.1f} 秒")
            print(f"  必須なのに [未実装]: {bad_todo}  必須の実験の [スキップ]: {bad_skip}")
            ok &= (counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0
                   and not bad_todo and not bad_skip and counts["OK"] > 0)

            for route, names in reference.ROUTES.items():
                print(f"\n== 2c. 必須 ＋ ルート {route} だけ参照実装（ほかの選択ルートは未実装） ==")
                chosen = {k: v for k, v in reference.SOLUTIONS.items() if k in REQUIRED or k in names}
                folder = make_copy(base, f"route_{route}", files, chosen)
                counts, sec = execute_notebook(folder)
                lines = json.loads((folder / "notebook_lines.json").read_text(encoding="utf-8"))
                route_ok = [l for l in lines if l.startswith("[OK]") and "（選択）" in l]
                print(f"Notebook: {counts}、（選択）の [OK] {len(route_ok)} 行、{sec:.1f} 秒")
                ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0

            print("\n== 3. モノレポの親フォルダから開いた場合（参照実装） ==")
            folder = make_copy(base, "monorepo", files, reference.SOLUTIONS, folder_name="d3-earthquake-route-planning")
            counts, sec = execute_notebook(folder, cwd=folder.parent)
            print(f"Notebook: {counts}、{sec:.1f} 秒")
            ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0 and counts["OK"] > 0

            print("\n== 3b. matplotlib がない環境（参照実装） ==")
            folder = make_copy(base, "nompl", files, reference.SOLUTIONS)
            counts, sec = execute_notebook(folder, block_matplotlib=base / "blocker")
            text_fallback = sum("[図なし]" in l for l in json.loads((folder / "notebook_lines.json").read_text(encoding="utf-8")))
            print(f"Notebook: {counts}、図の代わりの文字表示 {text_fallback} か所、{sec:.1f} 秒")
            ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0 and counts["images"] == 0 and text_fallback > 0

        print("\n== 4. 誤りの例（学生の実装） ==", flush=True)
        items = [(n, v) for n, v in mistakes.MISTAKES.items() if not only or n in only]
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {pool.submit(check_mistake, base, files, n, d, f, w, args.notebook, unittest_cmd): n for n, (d, f, w) in items}
            for fut in concurrent.futures.as_completed(futures):
                r = fut.result()
                results.append(r)
                ut_ok = r["unittest"] in UNITTEST_DETECTED
                nb_ok = (r["notebook"] in NOTEBOOK_DETECTED) if args.notebook else True
                line = (f"{'検出' if ut_ok and nb_ok else '見逃し・保留'}  {r['name']:<30} {r['description']}  unittest={r['unittest']}"
                        + (f"  Notebook={r['notebook']} {r['notebook_counts']}" if args.notebook else ""))
                print(line, flush=True)
                ok &= ut_ok and nb_ok
        results.sort(key=lambda r: r["name"])
        print("\n内訳（unittest）:", dict(sorted(__import__("collections").Counter(r["unittest"] for r in results).items())))
        if args.notebook:
            print("内訳（Notebook）:", dict(sorted(__import__("collections").Counter(r["notebook"] for r in results).items())))

        if not only:
            print("\n== 4b. 誤りの例（教員提供のモジュール disasterbench） ==")
            for name, (path, old, new, description) in mistakes.TEACHER_MUTATIONS.items():
                folder = make_copy(base, f"teacher_{name}", files, reference.SOLUTIONS, patch=(path, old, new))
                code, out, sec = run([sys.executable, "-m", "unittest", "tests.test_bench"], folder, timeout=180)
                kind = classify_unittest(code, out)
                print(f"{'検出' if kind in UNITTEST_DETECTED else '見逃し'}  {name:<30} {description}  unittest(test_bench)={kind}")
                ok &= kind in UNITTEST_DETECTED
        if args.json:
            Path(args.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n結果:", "すべて期待どおり" if ok else "期待と違う結果があります")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
