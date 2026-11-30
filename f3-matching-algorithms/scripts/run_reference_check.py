"""【教員用】参照実装と誤りの例で、学生用の教材（Notebook・テスト）を検証する

配布物と同じファイル（scripts/build_student_package.py の許可リスト）を一時フォルダにコピーして、次を確かめる。
  1. 未実装のまま : unittest が成功する（学生課題はスキップ）。Notebook を最後まで実行でき、[OK]・[NG]・[エラー] が出ない。
  2. 参照実装     : Notebook の学生実装課題のセルを solutions/reference_solutions.py に置き換える。
                    unittest がスキップなしで成功し、Notebook の動作確認がすべて [OK]、[未実装]・[スキップ] が出ない。
  3. 親フォルダから: 参照実装の Notebook を、モノレポの親フォルダを作業ディレクトリにして実行しても動く。
  4. 誤りの例     : solutions/student_mistakes.py の各誤りを 1 つずつ入れると、tests が失敗する
                    （--notebook を付けると、Notebook の動作確認でも [NG]・[エラー]・セルの例外が出るかを確かめる）。
誤りの例は、メモリの上限（2 GB）と時間の上限を付けた別のプロセスで実行する。
無限ループの誤りは、unittest はプロセスの時間切れ、Notebook はセルの時間切れ（60 秒）を「検出」とみなす。

使い方（f3-matching-algorithms ディレクトリで。nbclient・ipykernel がある Python で実行する）:
    <python> scripts/run_reference_check.py [--work-dir <dir>] [--notebook]
"""

import argparse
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
# 必須の学生実装課題は 12 関数。選択の 9 関数（ルート A・B・C・共通）は tests/test_career・test_social・test_optional だけが使う
OPTIONAL_TEST_MODULES = ("test_career", "test_social", "test_optional")
OPTIONAL_EXPERIMENTS = {"optional_"}


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


package = load(PROJECT_DIR / "scripts" / "build_student_package.py", "build_student_package")
reference = load(SOLUTIONS / "reference_solutions.py", "reference_solutions")
mistakes = load(SOLUTIONS / "student_mistakes.py", "student_mistakes")
REQUIRED = reference.REQUIRED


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


def make_copy(base, name, files, solutions=None, folder_name=None):
    target = base / name / (folder_name or package.PACKAGE_NAME)
    copied = dict(files)
    if solutions is not None:
        copied[package.NOTEBOOK_NAME] = notebook_with(files, solutions)
    package.write_package(copied, target)
    return target


def execute_notebook(folder, cwd=None, allow_errors=False, timeout=600, block_matplotlib=None):
    """Notebook を実行し、行頭の [OK] などの数、セルの例外の数、実行時間を返す"""
    nb_path = folder / package.NOTEBOOK_NAME
    script = (
        "import json, nbformat, sys\n"
        "from nbclient import NotebookClient\n"
        "from nbclient.exceptions import CellTimeoutError\n"
        f"nb = nbformat.read({str(nb_path)!r}, as_version=4)\n"
        "try:\n"
        f"    NotebookClient(nb, timeout={60 if allow_errors else 240}, kernel_name='python3', allow_errors={allow_errors},"
        f" resources={{'metadata': {{'path': {str(cwd or folder)!r}}}}}).execute()\n"
        "except CellTimeoutError:\n"
        f"    if not {allow_errors}:\n"
        "        raise\n"
        "    print('RESULT ' + json.dumps({'timeout': True, 'NG': 0, 'エラー': 0, 'cell_errors': 1}))\n"
        "    sys.exit(0)\n"
        "lines = [l for c in nb.cells if c.cell_type == 'code' for o in c.outputs for l in o.get('text', '').splitlines()]\n"
        "json.dump(lines, open('notebook_lines.json', 'w', encoding='utf-8'), ensure_ascii=False)\n"
        f"counts = {{k: sum(l.startswith('[' + k + ']') for l in lines) for k in {TAGS!r}}}\n"
        "counts['cell_errors'] = sum(1 for c in nb.cells if c.cell_type == 'code' for o in c.outputs if o.output_type == 'error')\n"
        "counts['images'] = sum(1 for c in nb.cells if c.cell_type == 'code' for o in c.outputs if 'image/png' in o.get('data', {}))\n"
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
        if allow_errors and code == "timeout":
            return {"timeout": True, "NG": 0, "エラー": 0, "cell_errors": 1}, seconds
        raise SystemExit(f"Notebook の実行に失敗しました（{folder}）: {code}\n{out[-3000:]}")
    return json.loads(lines[-1][len("RESULT "):]), seconds


def unittest_summary(output):
    def num(pattern):
        m = re.search(pattern, output)
        return int(m.group(1)) if m else 0
    return {"ran": num(r"Ran (\d+) test"), "skipped": num(r"skipped=(\d+)"),
            "failures": num(r"failures=(\d+)"), "errors": num(r"errors=(\d+)")}


def main():
    parser = argparse.ArgumentParser(description="参照実装と誤りの例による検証（教員用）")
    parser.add_argument("--work-dir", help="一時フォルダを作る場所")
    parser.add_argument("--notebook", action="store_true", help="誤りの例でも Notebook を実行する（時間がかかる）")
    args = parser.parse_args()
    files = package.collect_files()
    package.verify(files)
    unittest_cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests"]
    ok = True
    with tempfile.TemporaryDirectory(dir=args.work_dir) as tmp:
        base = Path(tmp)

        print("== 1. 未実装のまま ==")
        folder = make_copy(base, "stub", files)
        code, out, sec = run(unittest_cmd, folder)
        print(f"unittest: 終了コード {code}、{unittest_summary(out)}、{sec:.1f} 秒")
        ok &= code == 0
        counts, sec = execute_notebook(folder)
        print(f"Notebook: {counts}、Run All {sec:.1f} 秒")
        ok &= counts["OK"] == 0 and counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0

        print("\n== 2. 参照実装 ==")
        folder = make_copy(base, "reference", files, reference.SOLUTIONS)
        code, out, sec = run(unittest_cmd, folder)
        summary = unittest_summary(out)
        print(f"unittest: 終了コード {code}、{summary}、{sec:.1f} 秒")
        ok &= code == 0 and summary["skipped"] == 0
        counts, sec = execute_notebook(folder)
        print(f"Notebook: {counts}、Run All {sec:.1f} 秒")
        ok &= (counts["NG"] == 0 and counts["エラー"] == 0 and counts["未実装"] == 0 and counts["スキップ"] == 0
               and counts["cell_errors"] == 0 and counts["OK"] > 0)

        print("\n== 2b. 必須の 12 関数だけ参照実装（選択の 9 関数は未実装） ==")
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
            route_ok = [l for l in lines if l.startswith("[OK]") and any(n in l for n in names)]
            print(f"Notebook: {counts}、このルートの [OK] {len(route_ok)} 行、{sec:.1f} 秒")
            ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0

        print("\n== 3. モノレポの親フォルダから開いた場合（参照実装） ==")
        folder = make_copy(base, "monorepo", files, reference.SOLUTIONS, folder_name="f3-matching-algorithms")
        counts, sec = execute_notebook(folder, cwd=folder.parent)
        print(f"Notebook: {counts}、{sec:.1f} 秒")
        ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0 and counts["OK"] > 0

        print("\n== 3b. matplotlib がない環境（参照実装） ==")
        folder = make_copy(base, "nompl", files, reference.SOLUTIONS)
        counts, sec = execute_notebook(folder, block_matplotlib=base / "blocker")
        text_fallback = sum("[図なし]" in l for l in json.loads((folder / "notebook_lines.json").read_text(encoding="utf-8")))
        print(f"Notebook: {counts}、図の代わりの文字表示 {text_fallback} か所、{sec:.1f} 秒")
        ok &= counts["NG"] == 0 and counts["エラー"] == 0 and counts["cell_errors"] == 0 and counts["images"] == 0 and text_fallback > 0

        print("\n== 4. 誤りの例 ==")
        for name, (description, func_name, wrong) in mistakes.MISTAKES.items():
            solutions = dict(reference.SOLUTIONS)
            solutions[func_name] = wrong
            folder = make_copy(base, f"mistake_{name}", files, solutions)
            code, out, sec = run(unittest_cmd, folder, timeout=180)
            summary = unittest_summary(out) if code != "timeout" else {"timeout": "プロセスの時間切れ"}
            detected = code != 0
            line = f"{'検出' if detected else '見逃し'}  {name:<26} {description}  unittest={summary}"
            if args.notebook:
                counts, _ = execute_notebook(folder, allow_errors=True, timeout=300)
                nb_detected = counts["NG"] + counts["エラー"] + counts["cell_errors"] > 0
                line += (f"  Notebook={'検出' if nb_detected else '見逃し'}（"
                         + ("セルの時間切れ" if counts.get("timeout") else f"NG {counts['NG']}・エラー {counts['エラー']}・例外 {counts['cell_errors']}") + "）")
                detected &= nb_detected
            print(line, flush=True)
            ok &= detected
    print("\n結果:", "すべて期待どおり" if ok else "期待と違う結果があります")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
