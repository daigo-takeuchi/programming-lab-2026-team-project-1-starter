"""【教員用】E3 の学生配布用のフォルダと ZIP を作る（E2 の build_student_package.py を E3 向けに書き直したもの）

- **許可リスト方式**：ALLOWLIST のファイルだけをコピーする。それ以外（scripts/、docs/、開発用の CLAUDE.md、
  tests/test_student_package.py（教員用）、仮想環境、キャッシュ、results/、dist/、旧教材の textbook/）は含まれない。
- Notebook は配布用のコピーで、実行結果・実行カウント・教員用のメタデータ（e3 の生成の指紋）を消す。学生用の .gitignore は STUDENT_GITIGNORE から作る。
- 作成後に、学生実装課題（トップレベル関数 32）が未実装のままであること、参照実装が混ざっていないこと（環境変数 E3_SOLUTIONS_DIR で
  教員専用の参照実装のフォルダを指定したとき）、教員環境の情報・秘密情報の形の文字列がないこと、
  配布するモジュールに任意のコードの実行・外部への通信の呼び出しがないこと（例外：tests/notebook_tasks.py は Notebook の課題のセルを、
  tests/test_colab.py は設定のセルの ZIP の展開の関数を、tests/test_teacher_modules.py は snncheck.implemented の確認用の小さな関数を、exec で読み込む）を確かめる。
- ZIP は中のファイルの日時・権限を固定して作る（同じ内容なら同じ SHA-256）。既存の配布物は --force のときだけ作り直す。
  **既存のフォルダ・ファイルを削除しない**（--force でも、許可リストにないファイルが出力先に残っていれば中止する）。

出力（既定。dist/ は Git 管理外）:
    dist/e3-ann-snn-comparison-starter/ と .zip・.sha256・_manifest.txt

使い方（e3-ann-snn-comparison ディレクトリで。標準ライブラリだけで動く）:
    E3_SOLUTIONS_DIR=<教員専用の参照実装のフォルダ> python3 scripts/build_student_package.py [--force] [--output-dir <dir>]
"""

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import re
import sys
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PACKAGE_NAME = "e3-ann-snn-comparison-starter"
NOTEBOOK_NAME = "E3_spiking_neural_network_starter.ipynb"
STUB = 'raise NotImplementedError("学生実装課題")'
N_TASKS = 32            # 学生実装課題のセルの関数の定義の数（すべてトップレベル）
N_UNITS = 32            # 学生実装課題のセルの数（Core 9・Route A 5・B 4・C 5・D 5・発展 4）

ALLOWLIST = [
    "README.md", "TASKS.md", "COLAB_GUIDE.md", "AI_LEARNING_GUIDE.md", "DATA_SOURCES.md", "REFERENCES.md", "requirements.txt", NOTEBOOK_NAME,
    "snnenv.py", "snndata.py", "snnmodels.py", "snncheck.py", "snnviz.py", "snnbench.py",
    "tests/__init__.py", "tests/common.py", "tests/notebook_tasks.py",
    "tests/test_core.py", "tests/test_route_a.py", "tests/test_route_b.py", "tests/test_route_c.py",
    "tests/test_route_d.py", "tests/test_optional.py", "tests/test_teacher_modules.py", "tests/test_colab.py",
]
EXEC_ALLOWED = ("tests/notebook_tasks.py", "tests/test_colab.py", "tests/test_teacher_modules.py")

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
# 実験結果（大きな結果を commit しない。必要な表は README・報告にまとめる）
results/
# 秘密情報（Git に入れない）
.env
.env.*
*.key
*.pem
"""

FORBIDDEN_WORDS = ("/home/", "/mnt/", "C:\\Users", "solutions/", "reference_solutions", "student_mistakes", "teacher_audit",
                   "teacher_private", "build_notebook", "run_reference_check", "nb_stage", "e3_generator", "snn_agent",
                   "E3_SOLUTIONS_DIR", "inject.py", "run_mutations", "from textbook", "import textbook", "bsearch", "ssearch_while", "bubble_sort1", "柴田", "新・明解",
                   "sbcr.jp", "API_KEY=", "BEGIN RSA", "ghp_", "github_pat_")
SECRET_PATTERNS = (r"sk-[A-Za-z0-9_-]{20,}", r"AKIA[0-9A-Z]{16}", r"AIza[0-9A-Za-z_-]{30,}", r"xox[bp]-[0-9A-Za-z-]{10,}")
FORBIDDEN_CALLS = {"exec", "eval", "compile", "__import__", "system", "popen", "spawnl", "execv"}
FORBIDDEN_MODULES = {"subprocess", "socket", "urllib", "http", "requests", "httpx", "ftplib", "smtplib", "ctypes", "multiprocessing"}
ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def code_problems(path, text):
    """配布するモジュールの構文木で、任意のコードの実行・外部への通信に使える import・呼び出しを探す"""
    problems = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for n in names:
                if n.split(".")[0] in FORBIDDEN_MODULES:
                    problems.append(f"{path}: import {n}")
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "platform":
                continue          # platform.system()（OS の名前を読むだけ）は対象外
            if name in FORBIDDEN_CALLS:
                problems.append(f"{path}: {name}(...) の呼び出し（{node.lineno} 行）")
    return problems


def notebook_code_problems(nb):
    """Notebook のコードセル：外部への通信・インストール・Drive のマウント・認証・任意のコードの実行がないか（文字列で調べる）"""
    words = ("pip install", "!pip", "subprocess", "drive.mount", "urllib", "requests.", "wget ", "curl ", "git clone",
             "auth.authenticate_user", "getpass", "os.system", "eval(", "exec(", "socket")
    problems = []
    for i, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        src = "".join(cell["source"])
        problems += [f"セル {i}: {w}" for w in words if w in src]
    return problems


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
    files = {}
    for rel_path in ALLOWLIST:
        if rel_path.startswith(("solutions/", "scripts/", "docs/", "textbook/", "dist/", "results/")):
            raise SystemExit(f"配布しないフォルダのファイルが許可リストにあります: {rel_path}")
        data = checked_source(rel_path).read_bytes()
        files[rel_path] = clean_notebook(data) if rel_path == NOTEBOOK_NAME else data
    files[".gitignore"] = STUDENT_GITIGNORE.encode("utf-8")
    return files


def _bodies(source):
    """関数・メソッドの名前 → docstring を除いた本体の文（ast.unparse）。クラスのメソッドは「クラス名.メソッド名」"""
    result = {}
    tree = ast.parse(source)
    owners = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    owners[id(item)] = node.name
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
                body = body[1:]
            key = f"{owners[id(node)]}.{node.name}" if id(node) in owners else node.name
            result[key] = [ast.unparse(s) for s in body]
    return result


def verify(files):
    nb = json.loads(files[NOTEBOOK_NAME].decode("utf-8"))
    n_stubs = n_units = 0
    stub_stmt = ast.unparse(ast.parse(STUB).body[0])
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] != "code":
            continue
        if cell["outputs"] or cell["execution_count"] is not None:
            raise SystemExit("Notebook に実行結果が残っています")
        if src.startswith("# 【学生実装課題："):
            n_units += 1
            for name, body in _bodies(src).items():
                if body != [stub_stmt]:
                    raise SystemExit(f"学生実装課題 {name} が未実装の状態（TODO と {STUB} だけ）になっていません")
                n_stubs += 1
    if (n_stubs, n_units) != (N_TASKS, N_UNITS):
        raise SystemExit(f"学生実装課題の定義の数 {n_stubs}・セルの数 {n_units} です（{N_TASKS}・{N_UNITS} のはず）")
    problems = notebook_code_problems(nb)
    if problems:
        raise SystemExit("Notebook に外部への通信・インストール・任意のコードの実行があります: " + "; ".join(problems))
    for path, data in files.items():
        if path.endswith(".py") and path not in EXEC_ALLOWED:
            problems = code_problems(path, data.decode("utf-8"))
            if problems:
                raise SystemExit("配布物のモジュールに、任意のコードの実行・通信に使える呼び出しがあります: " + "; ".join(problems))
        elif path in EXEC_ALLOWED:
            problems = [p for p in code_problems(path, data.decode("utf-8")) if "exec(" not in p and "compile(" not in p]
            if problems:
                raise SystemExit("配布物のテストに、通信などに使える呼び出しがあります: " + "; ".join(problems))
    all_text = "\n".join(b.decode("utf-8", errors="replace") for b in files.values())
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, all_text):
            raise SystemExit(f"配布物に API キーの形の文字列があります（{pattern}）")
    for word in FORBIDDEN_WORDS:
        if word in all_text:
            raise SystemExit(f"配布物に教員環境の情報、または配布しないものの名前が含まれています: {word}")
    sol_dir = os.environ.get("E3_SOLUTIONS_DIR")
    if not sol_dir:
        return 0
    ref_path = Path(sol_dir) / "reference_solutions.py"
    if not ref_path.exists():
        raise SystemExit("E3_SOLUTIONS_DIR に reference_solutions.py がありません")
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
    n_ref = 0
    for name, code in module.SOLUTIONS.items():
        for ref_name, ref in _bodies(code).items():
            n_ref += 1
            if len(ref) <= 1 and len(ast.unparse(ast.parse("\n".join(ref))) if ref else "") < 40:
                continue          # 「return self._size == 0」のような 1 行の短い本体は、偶然の一致があり得るので行の比較だけにする
            for key, body in student_bodies.items():
                if body == ref:
                    raise SystemExit(f"参照実装（{ref_name}）と同じ関数が配布物にあります: {key}")
        lines = [re.sub(r"\s+", " ", line).strip() for line in code.strip().splitlines()[1:]]
        for i in range(len(lines) - 2):
            chunk = lines[i:i + 3]
            if sum(len(x) for x in chunk) < 60:
                continue
            for text in code_texts:
                flat = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
                if any(flat[j:j + 3] == chunk for j in range(len(flat) - 2)):
                    raise SystemExit(f"参照実装（{name}）の一部が配布物に含まれています")
    return n_ref


def write_package(files, package_dir):
    """配布フォルダに書く。既存のファイルは上書きするが、削除はしない（許可リストにないファイルが残っていれば中止）"""
    if package_dir.exists():
        extra = sorted(str(p.relative_to(package_dir)) for p in package_dir.rglob("*") if p.is_file()
                       and str(p.relative_to(package_dir)).replace("\\", "/") not in files)
        if extra:
            raise SystemExit(f"出力先に許可リストにないファイルがあります（削除しないので中止します）: {extra[:10]}")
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
    print(f"確認: Notebook の実行結果なし、学生実装課題 {N_UNITS} 単位（定義 {N_TASKS}）は未実装のまま、"
          + (f"参照実装 {n_checked} 定義の混入なし" if n_checked else "E3_SOLUTIONS_DIR がないため参照実装の混入チェックは省略"))


if __name__ == "__main__":
    sys.exit(main())
