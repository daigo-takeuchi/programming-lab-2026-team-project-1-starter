"""【教員用】学生配布用のフォルダと ZIP を作る（D2 の build_student_package.py を D3 向けに書き直したもの）

- **許可リスト方式**：ALLOWLIST のファイルだけをコピーする。それ以外（solutions/、scripts/、docs/、
  旧教材・教科書のコード textbook/、tests/test_student_package.py（教員用）、教員の開発用の CLAUDE.md、仮想環境、キャッシュ、results/、dist/）は含まれない。
  学生向けの生成 AI の利用方針は AI_LEARNING_GUIDE.md（チームのリポジトリへの導入スクリプトは CLAUDE.md を配布しないファイルとして扱うため）。
- Notebook は配布用のコピーで、実行結果・実行カウント・教員用のメタデータを消す。学生用の .gitignore は STUDENT_GITIGNORE から作る。
- 作成後に、学生実装課題が未実装のままであること、参照実装（solutions/、あれば）と教科書コードが混ざっていないことを確かめる。
- ZIP は中のファイルの日時を固定して作る（同じ内容なら同じ SHA-256）。既存の配布物は --force のときだけ作り直す。

出力（既定。dist/ は Git 管理外）:
    dist/d3-earthquake-route-planning-starter/ と .zip・.sha256・_manifest.txt

使い方（d3-earthquake-route-planning ディレクトリで。標準ライブラリだけで動く）:
    python3 scripts/build_student_package.py [--force] [--output-dir <dir>]
"""

import argparse
import ast
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PACKAGE_NAME = "d3-earthquake-route-planning-starter"
NOTEBOOK_NAME = "D3_earthquake_route_planning_starter.ipynb"
STUB = 'raise NotImplementedError("学生実装課題")'
N_TASKS = 18

ALLOWLIST = [
    "README.md", "TASKS.md", "AI_LEARNING_GUIDE.md", "requirements.txt", NOTEBOOK_NAME,
    "disasterdata.py", "disastergraph.py", "disasterrules.py", "disasterenv.py", "disasterbench.py", "disastercheck.py", "disasterviz.py", "visual_style.py",
    "data/README.md", "data/data_dictionary.md", "data/dataset_sources.md", "data/dataset_manifest.json", "data/optional/README.md",
    "data/licenses/README.md",
    "data/tiny/tiny_graphs.json", "data/scenarios/synthetic_hazard.json", "data/official/keishicho_earthquake_rules.json",
    "data/real/tokyo_major_roads_nodes.csv", "data/real/tokyo_major_roads_edges.csv", "data/real/tokyo_major_roads_metadata.json",
    "data/real/tokyo_waterfront_roads_nodes.csv", "data/real/tokyo_waterfront_roads_edges.csv", "data/real/tokyo_waterfront_roads_metadata.json",
    "data/real/tokyo_waterfront_bridges.csv", "data/real/tokyo_waterfront_places.csv", "data/real/tokyo_waterfront_facilities.csv",
    "data/real/tokyo_waterfront_proxy_sidewalks.csv",
    "data/real/tokyo_rail_stations.csv", "data/real/tokyo_rail_links.csv", "data/real/tokyo_rail_metadata.json",
    "tests/__init__.py", "tests/common.py", "tests/notebook_tasks.py", "tests/cases/expected_cases.json", "tests/test_data.py", "tests/test_bench.py",
    "tests/test_search.py", "tests/test_astar_bellman_ford.py", "tests/test_cross.py", "tests/test_closures_rules.py",
    "tests/test_risk_destination.py", "tests/test_replan.py", "tests/test_optional.py", "tests/test_walk_network.py",
]
DATA_GLOBS = []

STUDENT_GITIGNORE = """\
# Python
__pycache__/
*.py[cod]
# 仮想環境（GitHub に上げない）
.venv/
venv/
# Jupyter・エディタ・OS
.ipynb_checkpoints/
.vscode/
.idea/
.DS_Store
Thumbs.db
# 実験結果（大きな結果を commit しない）
results/
"""

FORBIDDEN_WORDS = ("/home/", "/mnt/", "C:\\Users", "solutions/", "reference_solutions", "student_mistakes",
                   "build_notebook", "run_reference_check", "prepare_real_data", "make_tiny_data", "make_test_cases", "d3_generator", "fixed_queue",
                   "from textbook", "import textbook", "柴田", "新・明解", "sbcr.jp")
ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def checked_source(rel_path):
    path = PROJECT_DIR / rel_path
    if path.is_symlink():
        raise SystemExit(f"シンボリックリンクはコピーしません: {rel_path}")
    if not path.is_file():
        raise SystemExit(f"許可リストのファイルがありません: {rel_path}")
    if PROJECT_DIR.resolve() not in path.resolve().parents:
        raise SystemExit(f"プロジェクトの外を指しています: {rel_path}")
    return path


def clean_notebook(data):
    nb = json.loads(data.decode("utf-8"))
    for cell in nb["cells"]:
        cell["metadata"] = {}
        if cell["cell_type"] == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                      "language_info": {"name": "python"}}
    return (json.dumps(nb, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def collect_files():
    rel_paths = list(ALLOWLIST)
    for pattern in DATA_GLOBS:
        rel_paths += sorted(str(p.relative_to(PROJECT_DIR)) for p in PROJECT_DIR.glob(pattern))
    files = {}
    for rel_path in rel_paths:
        if rel_path.startswith(("solutions/", "scripts/", "docs/", "textbook/", "dist/")):
            raise SystemExit(f"配布しないフォルダのファイルが許可リストにあります: {rel_path}")
        data = checked_source(rel_path).read_bytes()
        files[rel_path] = clean_notebook(data) if rel_path == NOTEBOOK_NAME else data
    files[".gitignore"] = STUDENT_GITIGNORE.encode("utf-8")
    return files


def _bodies(source):
    """関数名 → docstring を除いた本体の文（ast.unparse）"""
    result = {}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
                body = body[1:]
            result[node.name] = [ast.unparse(s) for s in body]
    return result


def verify(files):
    nb = json.loads(files[NOTEBOOK_NAME].decode("utf-8"))
    n_stubs = 0
    stub_stmt = ast.unparse(ast.parse(STUB).body[0])
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] != "code":
            continue
        if cell["outputs"] or cell["execution_count"] is not None:
            raise SystemExit("Notebook に実行結果が残っています")
        if src.startswith("# 【学生実装課題："):
            for name, body in _bodies(src).items():
                if body != [stub_stmt]:
                    raise SystemExit(f"学生実装課題 {name} が未実装の状態（TODO と {STUB} だけ）になっていません")
                n_stubs += 1
    if n_stubs != N_TASKS:
        raise SystemExit(f"学生実装課題の関数の数が {n_stubs} です（{N_TASKS} のはず）")
    all_text = "\n".join(b.decode("utf-8", errors="replace") for b in files.values())
    for word in FORBIDDEN_WORDS:
        if word in all_text:
            raise SystemExit(f"配布物に教員環境の情報、または配布しないものの名前が含まれています: {word}")
    ref_path = PROJECT_DIR / "solutions" / "reference_solutions.py"
    if not ref_path.exists():
        return 0
    spec = importlib.util.spec_from_file_location("reference_solutions", ref_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    code_texts = [b.decode("utf-8") for p, b in files.items() if p.endswith(".py")]
    code_texts += ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    student_bodies = {}
    for text in code_texts:
        try:
            student_bodies.update({(text[:30], k): v for k, v in _bodies(text).items()})
        except SyntaxError:
            continue
    for name, code in module.SOLUTIONS.items():
        ref = _bodies(code)[name]
        for key, body in student_bodies.items():
            if body == ref:
                raise SystemExit(f"参照実装（{name}）と同じ関数が配布物にあります: {key}")
        lines = [re.sub(r"\s+", " ", line).strip() for line in code.strip().splitlines()[1:]]
        for i in range(len(lines) - 2):
            chunk = lines[i:i + 3]
            if sum(len(x) for x in chunk) < 60:
                continue
            for text in code_texts:
                flat = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
                if any(flat[j:j + 3] == chunk for j in range(len(flat) - 2)):
                    raise SystemExit(f"参照実装（{name}）の一部が配布物に含まれています")
    return len(module.SOLUTIONS)


def write_package(files, package_dir):
    if package_dir.exists():
        shutil.rmtree(package_dir)
    for rel_path, data in files.items():
        dest = package_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description="学生配布用のフォルダと ZIP を作る（教員用）")
    parser.add_argument("--output-dir", default=str(PROJECT_DIR / "dist"))
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    out_dir = Path(args.output_dir)
    package_dir = out_dir / PACKAGE_NAME
    zip_path = out_dir / f"{PACKAGE_NAME}.zip"
    sha_path = out_dir / f"{PACKAGE_NAME}.sha256"
    manifest_path = out_dir / f"{PACKAGE_NAME}_manifest.txt"
    existing = [p for p in (package_dir, zip_path, sha_path, manifest_path) if p.exists()]
    if existing and not args.force:
        raise SystemExit("配布物がすでにあります（上書きしません）: " + ", ".join(str(p) for p in existing)
                         + "\n作り直す場合は --force を付けてください。")
    files = collect_files()
    n_checked = verify(files)
    write_package(files, package_dir)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path in sorted(files):
            info = zipfile.ZipInfo(f"{PACKAGE_NAME}/{rel_path}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[rel_path])
    zip_sha = sha256_bytes(zip_path.read_bytes())
    sha_path.write_text(f"{zip_sha}  {zip_path.name}\n", encoding="utf-8")
    lines = [f"{PACKAGE_NAME}：{len(files)} ファイル、合計 {sum(len(d) for d in files.values()):,} バイト",
             f"ZIP：{zip_path.name}、{zip_path.stat().st_size:,} バイト、SHA-256 {zip_sha}", ""]
    for rel_path in sorted(files):
        lines.append(f"{len(files[rel_path]):>9,}  {sha256_bytes(files[rel_path])}  {rel_path}")
    manifest_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:2]))
    print(f"作成: {package_dir}")
    print(f"確認: Notebook の実行結果なし、学生実装課題 {N_TASKS} 関数は未実装のまま、"
          + (f"参照実装 {n_checked} 関数の混入なし" if n_checked else "参照実装がないため混入チェックは省略"))


if __name__ == "__main__":
    sys.exit(main())
