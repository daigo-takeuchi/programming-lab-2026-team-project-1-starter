"""【教員用】学生配布用のフォルダと ZIP を作る

- **許可リスト方式**：下の ALLOWLIST に書いたファイルだけをコピーする。それ以外（旧教材、解答、教員用スクリプト、
  テスト、docs、Loghub 由来の CSV、原データ、仮想環境、キャッシュなど）は、何もしなくても含まれない。
- シンボリックリンクや、プロジェクトの外を指すパスはコピーしない（エラーにする）。
- Notebook は配布用のコピーで、実行結果・実行カウント・教員用のメタデータを消す（教員用の Notebook は変更しない）。
- 作成後に、学生実装課題が未実装のままであることと、参照実装（solutions/、あれば）が混ざっていないことを確かめる。
- ZIP は、中のファイルの日時を固定して作る（同じ内容なら同じ SHA-256 になる）。
- 既存の配布物は上書きしない（--force を付けたときだけ作り直す）。

出力（既定。dist/ は Git 管理外）:
    dist/c1-cybersecurity-starter/          学生配布用フォルダ（GitHub の配布用リポジトリの中身）
    dist/c1-cybersecurity-starter.zip       LMS 配布用 ZIP（中に c1-cybersecurity-starter/ フォルダが 1 つ）
    dist/c1-cybersecurity-starter.sha256    ZIP の SHA-256
    dist/c1-cybersecurity-starter_manifest.txt  ファイル一覧（容量と SHA-256）

使い方（c1-web-attack-detection ディレクトリで。標準ライブラリだけで動く）:
    python3 scripts/build_student_package.py
    python3 scripts/build_student_package.py --force               # 既存の配布物を作り直す
    python3 scripts/build_student_package.py --output-dir /tmp/x   # 別の場所に作る（テスト用）
"""

import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PACKAGE_NAME = "c1-cybersecurity-starter"
NOTEBOOK_NAME = "C1_cybersecurity_starter.ipynb"

ALLOWLIST = [
    "README.md",
    "TASKS.md",
    NOTEBOOK_NAME,
    "requirements.txt",
    "data/README.md",
    "data/data_dictionary.md",
    "data/c1a/network_flows_tiny.csv",
    "data/c1b/authentication_tiny.csv",
    "data/c1c/http_requests_tiny.csv",
    "data/c1c/web_access_log_synthetic.csv",
    "data/c1d/file_states_before_tiny.csv",
    "data/c1d/file_states_after_tiny.csv",
    "data/c1e/data_transfer_tiny.csv",
]
ZIP_DATE = (2026, 1, 1, 0, 0, 0)   # ZIP 内のファイルの日時（固定）

# v1.2 候補（リアルデータ発展演習）：--with-real-data のときだけ追加する。{配布物の中のパス: コピー元}
# 既定（オプションなし）の配布物は v1.1 と同じ内容のまま（v1.1 の ZIP を再現できる）。
EXTENSION_NOTEBOOK = "C1_real_data_extension.ipynb"
REAL_DATA_FILES = {
    EXTENSION_NOTEBOOK: EXTENSION_NOTEBOOK,
    "REAL_DATA_ADDON.md": "addon/REAL_DATA_ADDON.md",
    "data/real_data_manifest.json": "data/real_data_manifest.json",
    "data/c1a/network_flows_small.csv": "data/c1a/network_flows_small.csv",
    "data/c1a/network_flows_extended.csv": "data/c1a/network_flows_extended.csv",
    "data/c1a/network_flows_window.csv": "data/c1a/network_flows_window.csv",
    "data/c1e/data_transfer_small.csv": "data/c1e/data_transfer_small.csv",
    "data/c1c/web_access_log_small.csv": "data/c1c/web_access_log_small.csv",
    "data/c1c/web_access_log_extended.csv": "data/c1c/web_access_log_extended.csv",
}
# v1.2 候補：フル版の基本 Notebook の説明文（Markdown セルだけ）を、実際に収録したデータに合わせて置き換える。
# コミット済みの C1_cybersecurity_starter.ipynb は変更しない（既定のビルドは v1.1 の ZIP を再現する）。
# コードセル・学生用 TODO・関数仕様は変えない（apply_v12_text が確認する）。既存チームへのアドオンでは使わない。
MAIN_NOTEBOOK_V12_TEXT = [
    ("> C-1A・C-1E の公開データ（Level 3 の一部）は準備中です。その部分は人工データで進めてください。",
     "> C-1A・C-1C・C-1E のリアルデータ（Level 3・任意）は、別冊の `C1_real_data_extension.ipynb` で使います"
     "（CTU-13・NASA-HTTP）。データがない場合、この Notebook の Level 3 は人工データで進めてください。"),
    ("| C-1A | CIC-IDS2017（研究用の公開データ） | 準備中（なければ Tiny Dataset を使う） |",
     "| C-1A | CTU-13 Scenario 11（大学の実際の通信＋管理された環境で感染させたボット。CC BY） "
     "| 用意済み（`network_flows_small.csv`。詳しくは別冊 Notebook） |"),
    ("| C-1C | 旧教材の人工アクセスログ | 用意済み |",
     "| C-1C | 旧教材の人工アクセスログ／NASA-HTTP（1995 年の実際の Web サーバーのログ。攻撃のラベルはない） "
     "| 用意済み（NASA-HTTP は別冊 Notebook で使う） |"),
    ("| C-1E | CIC-IDS2017（C-1A と共用） | 準備中（なければ Tiny Dataset を使う） |",
     "| C-1E | CTU-13 Scenario 11（C-1A と同じ通信。**情報流出のラベルはない**） "
     "| 用意済み（`data_transfer_small.csv`。詳しくは別冊 Notebook） |"),
    ("| Small Dataset | `data/c1a/network_flows_small.csv` | 500〜5,000（予定） | CIC-IDS2017 を加工（予定） "
     "| 公開データの取得待ち（Phase 2B） |",
     "| Small Dataset | `data/c1a/network_flows_small.csv` | 3,301 | CTU-13 Scenario 11 を加工"
     "（送信元のコンピュータ単位で抽出） | 用意済み |"),
    ("Small Dataset は、研究用の公開データ **CIC-IDS2017**（カナダ・ニューブランズウィック大学）から、"
     "教員が必要な列だけを取り出して作る予定です（Phase 2B。公開データの取得と利用条件の確認が終わってから）。\n"
     "**まだ用意されていない場合は、Tiny Dataset（人工データ）を使って発展課題に取り組んでください。**",
     "Small Dataset は、研究用の公開データ **CTU-13**（チェコ工科大学 Stratosphere Laboratory、Scenario 11）から、"
     "教員が送信元のコンピュータ単位で選んで作りました（3,301 件。`label` は `benign`・`botnet`・`unknown`）。\n"
     "**ファイルがない場合は、Tiny Dataset（人工データ）を使って発展課題に取り組んでください。**"),
    ("研究用の実験環境で集めたデータなので、実際の会社のネットワークとは違うことに注意してください。",
     "大学の実際の通信に、管理された環境で感染させたボットの通信を加えたデータです。`unknown` は「確認されていない」"
     "という意味で、正常とは限りません。データの詳しい説明・偏り・評価の方法は、別冊 `C1_real_data_extension.ipynb` にあります。"),
    ("| Small Dataset | `data/c1e/data_transfer_small.csv` | 500〜5,000（予定） "
     "| CIC-IDS2017 を加工（予定。C-1A と同じ元データ） | 公開データの取得待ち（Phase 2B） |",
     "| Small Dataset | `data/c1e/data_transfer_small.csv` | 3,301 | CTU-13 Scenario 11 を加工"
     "（C-1A と同じ通信。`byte_count` は送信元が送ったバイト数） | 用意済み |"),
    ("**注意：** CIC-IDS2017 のラベルは「一般的な攻撃」のラベルで、**情報流出のラベルではありません**。",
     "**注意：** CTU-13 のラベル（`botnet`）は、ボットに感染したコンピュータの通信を示すラベルで、"
     "**情報流出のラベルではありません**。"),
    ("Small Dataset は、C-1A と同じ公開データ **CIC-IDS2017** から、通信量の列を中心に取り出して作る予定です（Phase 2B）。\n"
     "**まだ用意されていない場合は、Tiny Dataset（人工データ）を使って発展課題に取り組んでください。**",
     "Small Dataset は、C-1A と同じ公開データ **CTU-13**（Scenario 11）から、送信量の列を中心に取り出して作りました"
     "（別冊 `C1_real_data_extension.ipynb` も参照）。\n"
     "**ファイルがない場合は、Tiny Dataset（人工データ）を使って発展課題に取り組んでください。**"),
]
EXTENSION_STUBS = ("count_per_minute", "max_in_sliding_window", "first_alert_time")
FORBIDDEN_WORDS = ("/home/", "C:\\Users", "solutions/", "reference_solutions", "teacher_private", "teacher_audit",
                   "anonymization_salt", "anonymization_map")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def checked_source(rel_path):
    """許可リストのパスを確かめて、コピー元の Path を返す（リンクやプロジェクト外は拒否）"""
    path = PROJECT_DIR / rel_path
    if path.is_symlink():
        raise SystemExit(f"シンボリックリンクはコピーしません: {rel_path}")
    if not path.is_file():
        raise SystemExit(f"許可リストのファイルがありません: {rel_path}")
    if PROJECT_DIR.resolve() not in path.resolve().parents:
        raise SystemExit(f"プロジェクトの外を指しています: {rel_path}")
    return path


def clean_notebook(data):
    """配布用 Notebook：実行結果・実行カウント・教員用メタデータを消す"""
    nb = json.loads(data.decode("utf-8"))
    for cell in nb["cells"]:
        cell["metadata"] = {}
        if cell["cell_type"] == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
    nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                      "language_info": {"name": "python"}}
    return (json.dumps(nb, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def verify(files):
    """配布物の内容を確かめる。問題があればエラーにする。"""
    nb = json.loads(files[NOTEBOOK_NAME].decode("utf-8"))
    for cell in nb["cells"]:
        text = "".join(cell["source"])
        if cell["cell_type"] == "code":
            if cell["outputs"] or cell["execution_count"] is not None:
                raise SystemExit("Notebook に実行結果が残っています")
            if "【学生実装課題" in text:
                n_defs = len(re.findall(r"^def \w+\(", text, re.M))
                if n_defs != text.count('raise NotImplementedError("学生実装課題")'):
                    raise SystemExit("学生実装課題が未実装の状態になっていません: " + text.splitlines()[0])
    all_text = "\n".join(b.decode("utf-8") for b in files.values())
    for word in FORBIDDEN_WORDS:
        if word in all_text:
            raise SystemExit(f"配布物に教員環境の情報が含まれています: {word}")
    solutions_path = PROJECT_DIR / "solutions" / "reference_solutions.py"
    if solutions_path.exists():
        spec = importlib.util.spec_from_file_location("reference_solutions", solutions_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        notebook_json = files[NOTEBOOK_NAME].decode("utf-8")
        for name, code in module.SOLUTIONS.items():
            body = "\n".join(code.strip().splitlines()[1:])
            if body in all_text or json.dumps(body, ensure_ascii=False)[1:-1] in notebook_json:
                raise SystemExit(f"参照実装（{name}）が配布物に含まれています")
        return len(module.SOLUTIONS)
    return 0


def apply_v12_text(data):
    """フル版（--with-real-data）の基本 Notebook：Markdown セルの説明文だけを置き換える。

    置き換える文が Markdown セルにちょうど 1 回ずつあること、コードセルが 1 文字も変わらないことを確かめる。
    """
    nb = json.loads(data.decode("utf-8"))
    code_before = [c["source"] for c in nb["cells"] if c["cell_type"] == "code"]
    for old, new in MAIN_NOTEBOOK_V12_TEXT:
        hits = [c for c in nb["cells"] if c["cell_type"] == "markdown" and old in "".join(c["source"])]
        if len(hits) != 1 or "".join(hits[0]["source"]).count(old) != 1:
            raise SystemExit(f"基本 Notebook の説明文が見つからない、または複数あります: {old[:40]}…")
        text = "".join(hits[0]["source"]).replace(old, new)
        hits[0]["source"] = text.splitlines(keepends=True)
    if [c["source"] for c in nb["cells"] if c["cell_type"] == "code"] != code_before:
        raise SystemExit("基本 Notebook のコードセルが変わっています")
    return (json.dumps(nb, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def verify_extension(data):
    """リアルデータ発展演習の Notebook：実行結果がないこと、R1〜R3 が未実装のひな形のままであること"""
    nb = json.loads(data.decode("utf-8"))
    stubs = {}
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        if cell["outputs"] or cell["execution_count"] is not None:
            raise SystemExit(f"{EXTENSION_NOTEBOOK} に実行結果が残っています")
        text = "".join(cell["source"])
        for name in re.findall(r"^def (\w+)\(", text, re.M):
            stubs[name] = 'raise NotImplementedError("学生実装課題")' in text and text.count("def ") == 1
    for name in EXTENSION_STUBS:
        if not stubs.get(name):
            raise SystemExit(f"{EXTENSION_NOTEBOOK} の課題 {name} が未実装のひな形になっていません")
    return True


def main():
    parser = argparse.ArgumentParser(description="学生配布用のフォルダと ZIP を作る（教員用）")
    parser.add_argument("--output-dir", default=str(PROJECT_DIR / "dist"), help="出力先（既定：dist/）")
    parser.add_argument("--force", action="store_true", help="既存の配布物を作り直す")
    parser.add_argument("--with-real-data", action="store_true",
                        help="v1.2 候補：リアルデータ発展演習（Notebook・データ）を加える（既定は v1.1 と同じ内容）")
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

    files = {}
    for rel_path in ALLOWLIST:
        data = checked_source(rel_path).read_bytes()
        files[rel_path] = clean_notebook(data) if rel_path == NOTEBOOK_NAME else data
    if args.with_real_data:
        files[NOTEBOOK_NAME] = apply_v12_text(files[NOTEBOOK_NAME])
        for target, source in REAL_DATA_FILES.items():
            data = checked_source(source).read_bytes()
            files[target] = clean_notebook(data) if target.endswith(".ipynb") else data
        verify_extension(files[EXTENSION_NOTEBOOK])
    n_checked = verify(files)

    if package_dir.exists():
        shutil.rmtree(package_dir)        # --force のときだけここに来る（このスクリプトが作ったフォルダ）
    for rel_path, data in files.items():
        dest = package_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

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
    print(f"作成: {zip_path}")
    print("確認: Notebook の実行結果なし、学生実装課題は未実装のまま、"
          + (f"参照実装 {n_checked} 関数の混入なし" if n_checked else "参照実装がないため混入チェックは省略"))


if __name__ == "__main__":
    sys.exit(main())
