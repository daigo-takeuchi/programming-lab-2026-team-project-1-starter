"""【教員用】学生配布用のフォルダと ZIP を作る

- **許可リスト方式**：下の ALLOWLIST に書いたファイルだけをコピーする。それ以外（旧教材、解答、教員用スクリプト、
  テスト、docs、Loghub 由来の CSV、原データ、仮想環境、キャッシュなど）は、何もしなくても含まれない。
- シンボリックリンクや、プロジェクトの外を指すパスはコピーしない（エラーにする）。
- Notebook は配布用のコピーで、実行結果・実行カウント・教員用のメタデータを消す（教員用の Notebook は変更しない）。
- 作成後に、学生実装課題が未実装のままであることと、参照実装（solutions/、あれば）が混ざっていないことを確かめる。
- ZIP は、中のファイルの日時を固定して作る（同じ内容なら同じ SHA-256 になる）。
- 既存の配布物は上書きしない（--force を付けたときだけ作り直す）。正式版の保存場所（dist/v1.1/ など）には出力しない。
- **版（edition）ごとの入力**（Phase 1.6b）：editions/EDITIONS.json に、版ごとの入力ファイル・SHA-256・Git の由来・
  期待する ZIP の SHA-256 を記録している。版によって中身が違う入力（旧版の Notebook）は editions/frozen/ に保存。
  作る前に全入力の SHA-256 を記録と照合し、違えば作らない（終了コード 4）。
- 版を指定しないときは「開発中の最新版」（EDITIONS.json の latest_development）を作り、選んだ版を必ず表示する。
  正式リリース用（--release）は版の明示が必須で、ZIP の SHA-256 が記録と違えば何も書かずに失敗する（終了コード 3）。
  **ZIP を作れたことは、正式リリースの承認を意味しない。**

出力（既定。dist/ は Git 管理外）:
    dist/c1-cybersecurity-starter/          学生配布用フォルダ（GitHub の配布用リポジトリの中身）
    dist/c1-cybersecurity-starter.zip       LMS 配布用 ZIP（中に c1-cybersecurity-starter/ フォルダが 1 つ）
    dist/c1-cybersecurity-starter.sha256    ZIP の SHA-256
    dist/c1-cybersecurity-starter_manifest.txt  ファイル一覧（容量と SHA-256）

使い方（c1-web-attack-detection ディレクトリで。標準ライブラリだけで動く）:
    python3 scripts/build_student_package.py                       # 開発中の最新版（現在 1.3）。版を表示する
    python3 scripts/build_student_package.py --edition 1.1         # 旧版（v1.1 の ZIP を再現）
    python3 scripts/build_student_package.py --edition 1.2         # v1.2（リアルデータ発展演習を含むフル版）
    python3 scripts/build_student_package.py --release --edition 1.3 --output-dir /tmp/x   # 正式リリース用の確認
    python3 scripts/build_student_package.py --list-editions       # 版の一覧
    python3 scripts/build_student_package.py --force               # 既存の配布物を作り直す
    python3 scripts/build_student_package.py --output-dir /tmp/x   # 別の場所に作る（テスト用）

終了コード: 0 成功、1 既存の配布物・内容の確認の失敗、2 引数の誤り（不明な版・矛盾する指定）、
            3 正式リリース用で ZIP の SHA-256 が記録と違う、4 入力の SHA-256 が記録と違う
"""

import argparse
import hashlib
import importlib.util
import io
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

# リアルデータ発展演習（v1.2 から）：EDITIONS.json で with_real_data の版（1.2・1.3）だけ追加する。{配布物の中のパス: コピー元}
# ALLOWLIST は v1.1 の配布物の一覧のまま変えない（build_addon_package.py が「既存チームの保護対象」として使う）。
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
# フル版（with_real_data の版）の基本 Notebook の説明文（Markdown セルだけ）を、実際に収録したデータに合わせて置き換える。
# 入力の Notebook は変更しない（v1.1 の ZIP は --edition 1.1 で再現する）。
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

# 版（edition）ごとの入力の記録（Phase 1.6b）。期待する SHA-256 は変更しない。
EDITIONS_FILE = PROJECT_DIR / "editions" / "EDITIONS.json"
EXIT_EXPECTED_MISMATCH = 3   # --release で ZIP の SHA-256 が記録と違う
EXIT_INPUT_MISMATCH = 4      # 入力ファイルの SHA-256 が記録と違う
OFFICIAL_DIR_RE = re.compile(r"v\d+(\.\d+)*(-addon)?")   # dist/ の中の正式版の保存場所（v1.1、v1.2-addon など）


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


def load_editions():
    """editions/EDITIONS.json（版ごとの入力・期待値の記録）を読む"""
    return json.loads(EDITIONS_FILE.read_text(encoding="utf-8"))


def resolve_inputs(edition, editions):
    """版の入力を {配布物の中のパス: コピー元の Path} で返す。

    入力の一覧が ALLOWLIST（＋ with_real_data なら REAL_DATA_FILES）と一致すること、全入力の SHA-256 が
    EDITIONS.json の記録と一致することを確かめる。違えば何も作らずに終了する（終了コード 4）。
    """
    spec = editions["editions"][edition]
    want = set(ALLOWLIST) | (set(REAL_DATA_FILES) if spec["with_real_data"] else set())
    if set(spec["inputs"]) != want:
        raise SystemExit(f"EDITIONS.json の版 {edition} の入力一覧が、ALLOWLIST・REAL_DATA_FILES と一致しません")
    sources, bad = {}, []
    for target in sorted(spec["inputs"]):
        item = spec["inputs"][target]
        path = checked_source(item["path"])
        if sha256_bytes(path.read_bytes()) != item["sha256"]:
            bad.append(f"  {item['path']}（記録 {item['sha256'][:12]}…）")
        sources[target] = path
    if bad:
        print(f"版 {edition} の入力が記録（editions/EDITIONS.json）と違います。作りません：\n" + "\n".join(bad)
              + "\n旧版の入力を変える場合は、先に旧内容を editions/frozen/ に移して記録を更新してください。", file=sys.stderr)
        raise SystemExit(EXIT_INPUT_MISMATCH)
    return sources


def build_files(edition, editions):
    """版の配布物の中身 {配布物の中のパス: バイト列} を作る（ファイルには書かない）"""
    spec = editions["editions"][edition]
    sources = resolve_inputs(edition, editions)
    files = {}
    for rel_path in ALLOWLIST:
        data = sources[rel_path].read_bytes()
        files[rel_path] = clean_notebook(data) if rel_path == NOTEBOOK_NAME else data
    if spec["with_real_data"]:
        files[NOTEBOOK_NAME] = apply_v12_text(files[NOTEBOOK_NAME])
        for target in REAL_DATA_FILES:
            data = sources[target].read_bytes()
            files[target] = clean_notebook(data) if target.endswith(".ipynb") else data
        verify_extension(files[EXTENSION_NOTEBOOK])
    return files


def zip_bytes(files):
    """ZIP のバイト列を作る（パスの昇順・日時固定・ZIP_DEFLATED・属性 0644。v1.1 から変えていない）"""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel_path in sorted(files):
            info = zipfile.ZipInfo(f"{PACKAGE_NAME}/{rel_path}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[rel_path])
    return buffer.getvalue()


def official_dir_problem(out_dir):
    """出力先が dist/ の中の正式版の保存場所（dist/v1.1/ など）なら理由を返す"""
    try:
        rel = Path(out_dir).resolve().relative_to((PROJECT_DIR / "dist").resolve())
    except ValueError:
        return None
    if rel.parts and OFFICIAL_DIR_RE.fullmatch(rel.parts[0]):
        return f"正式版の保存場所（dist/{rel.parts[0]}/）には出力しません（--force でも不可）"
    return None


def list_editions(editions):
    lines = [f"{'版':<6}{'状態':<22}{'リアルデータ':<10}期待する ZIP の SHA-256"]
    for name, spec in editions["editions"].items():
        mark = []
        for key, label in (("latest_development", "既定（開発中の最新）"), ("latest_verified", "検証済みの最新"),
                           ("latest_official", "正式版の最新")):
            if editions.get(key) == name:
                mark.append(label)
        lines.append(f"{name:<6}{spec['release_status']:<22}{'あり' if spec['with_real_data'] else 'なし':<10}"
                     f"{spec['expected']['zip_sha256']}  {'・'.join(mark)}")
    return "\n".join(lines)


def main():
    editions = load_editions()
    parser = argparse.ArgumentParser(description="学生配布用のフォルダと ZIP を作る（教員用）")
    parser.add_argument("--edition", choices=list(editions["editions"]),
                        help=f"作る版（省略時は開発中の最新版 {editions['latest_development']}。選んだ版を必ず表示する）")
    parser.add_argument("--release", action="store_true",
                        help="正式リリース用：--edition の明示が必須。ZIP の SHA-256 が記録と違えば何も書かずに失敗する")
    parser.add_argument("--list-editions", action="store_true", help="版の一覧を表示して終わる")
    parser.add_argument("--output-dir", default=str(PROJECT_DIR / "dist"), help="出力先（既定：dist/）")
    parser.add_argument("--force", action="store_true", help="既存の配布物を作り直す")
    parser.add_argument("--with-real-data", action="store_true",
                        help="互換のための指定：リアルデータ発展演習を含む版であることを確かめる（含まない版と一緒に指定するとエラー）")
    args = parser.parse_args()
    if args.list_editions:
        print(list_editions(editions))
        return 0
    if args.release and args.edition is None:
        parser.error("正式リリース用（--release）では --edition を明示してください")
    edition = args.edition or editions["latest_development"]
    spec = editions["editions"][edition]
    if args.with_real_data and not spec["with_real_data"]:
        parser.error(f"--with-real-data は、リアルデータを含まない版 {edition} と一緒に指定できません")
    status = editions["status_meaning"].get(spec["release_status"], spec["release_status"])
    print(f"[build] edition {edition}（{'既定：開発中の最新版' if args.edition is None else '指定'}）／状態：{status}")
    if args.edition is None and args.with_real_data:
        print(f"[build] 注意：--edition なしの --with-real-data は、以前は v1.2 を作りましたが、現在は既定の版 {edition} を作ります"
              "（v1.2 は --edition 1.2）", file=sys.stderr)

    out_dir = Path(args.output_dir)
    problem = official_dir_problem(out_dir)
    if problem:
        raise SystemExit(problem)
    package_dir = out_dir / PACKAGE_NAME
    zip_path = out_dir / f"{PACKAGE_NAME}.zip"
    sha_path = out_dir / f"{PACKAGE_NAME}.sha256"
    manifest_path = out_dir / f"{PACKAGE_NAME}_manifest.txt"
    existing = [p for p in (package_dir, zip_path, sha_path, manifest_path) if p.exists()]
    if existing and not args.force:
        raise SystemExit("配布物がすでにあります（上書きしません）: " + ", ".join(str(p) for p in existing)
                         + "\n作り直す場合は --force を付けてください。")

    files = build_files(edition, editions)
    n_checked = verify(files)
    data = zip_bytes(files)
    zip_sha = sha256_bytes(data)
    expected = spec["expected"]["zip_sha256"]
    if args.release and zip_sha != expected:
        print(f"[build] 正式リリース用：ZIP の SHA-256 {zip_sha} が版 {edition} の記録 {expected} と違います。"
              "何も書かずに終了します。", file=sys.stderr)
        raise SystemExit(EXIT_EXPECTED_MISMATCH)

    if package_dir.exists():
        shutil.rmtree(package_dir)        # --force のときだけここに来る（このスクリプトが作ったフォルダ）
    for rel_path, content in files.items():
        dest = package_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path.write_bytes(data)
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
    print(f"[build] 版 {edition} の記録（{expected[:12]}…）と" + ("一致" if zip_sha == expected else
          "不一致（開発中の変更、または検証環境との違い。正式リリースには使えない）"))
    print("[build] ZIP を作れたことは、正式リリースの承認を意味しません。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
