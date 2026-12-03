"""【教員用】v1.1 を使っている学生 repository に追加する「リアルデータ発展演習」アドオンの ZIP を作る

- 追加するファイルだけを含む（既存の Notebook・README・TASKS・data の既存ファイルは含めない＝置き換えない）。
- ZIP の中に ADDON_MANIFEST.json（各ファイルの SHA-256・バイト数・前提の版）を入れる。install_addon.py がこれで検証する。
- 生成は決定的（ZIP 内の日時を固定）。Notebook は実行結果・教員用メタデータを消してから入れる。

使い方（f1-career-income-optimization ディレクトリで）:
    python scripts/build_addon_package.py --output-dir dist/v1.2-addon-candidate [--force]
"""

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_student_package import (FORBIDDEN_WORDS, NOTEBOOK_NAME, PROJECT_DIR, ZIP_DATE,  # noqa: E402
                                   checked_source, clean_notebook, verify_extension)

ADDON_NAME = "f1-real-data-addon"
ADDON_VERSION = "v1.2-addon-final-candidate"
BASE_VERSION = {"version": "v1.1", "package_sha256": "2cc9b071711690c4cad223d5819d423ec9b3d43f59c6f2498c6f96eba20779b4"}
# 学生 repository での置き場所: 教材リポジトリでのコピー元
FILES = {
    "F1_real_data_extension.ipynb": "F1_real_data_extension.ipynb",
    "REAL_DATA_ADDON.md": "addon/REAL_DATA_ADDON.md",
    "data/f1b/time_use_small.csv": "data/f1b/time_use_small.csv",
    "data/f1c/land_price_points_small.csv": "data/f1c/land_price_points_small.csv",
    "data/f1c/housing_price_index_small.csv": "data/f1c/housing_price_index_small.csv",
    "data/f1c/rent_by_floor_area_small.csv": "data/f1c/rent_by_floor_area_small.csv",
    "data/f1c/housing_prices_small.csv": "data/f1c/housing_prices_small.csv",          # v1.2 最終候補で追加
    "data/f1c/housing_prices_extended.csv": "data/f1c/housing_prices_extended.csv",    # v1.2 最終候補で追加
}
# v1.1 の配布物に含まれていて、アドオンが**変更してはいけない**主なファイル（インストール時に確認する）
PROTECTED = ["F1_life_planning_starter.ipynb", "README.md", "TASKS.md", "requirements.txt", "data/README.md",
             "data/data_dictionary.md", "data/dataset_sources.md"]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def build_files():
    files = {}
    for target, source in FILES.items():
        data = checked_source(source).read_bytes()
        files[target] = clean_notebook(data) if target.endswith(".ipynb") else data
    main_nb = json.loads(clean_notebook(checked_source(NOTEBOOK_NAME).read_bytes()).decode("utf-8"))
    verify_extension(files["F1_real_data_extension.ipynb"], main_nb)
    text = "\n".join(d.decode("utf-8") for d in files.values())
    for word in FORBIDDEN_WORDS + ("teacher_private", "teacher_audit"):
        if word in text:
            raise SystemExit(f"アドオンに教員環境の情報が含まれています: {word}")
    overlap = set(files) & set(PROTECTED)
    if overlap:
        raise SystemExit(f"アドオンが既存の配布ファイルを含んでいます: {sorted(overlap)}")
    return files


def main():
    ap = argparse.ArgumentParser(description="リアルデータ発展演習アドオンの ZIP を作る（教員用）")
    ap.add_argument("--output-dir", default=str(PROJECT_DIR / "dist" / "v1.2-addon-candidate"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    out = Path(a.output_dir)
    zip_path, sha_path = out / f"{ADDON_NAME}.zip", out / f"{ADDON_NAME}.sha256"
    if (zip_path.exists() or sha_path.exists()) and not a.force:
        raise SystemExit(f"{zip_path} がすでにあります（上書きしません。作り直す場合は --force）")
    files = build_files()
    manifest = {"addon": ADDON_NAME, "addon_version": ADDON_VERSION, "requires": BASE_VERSION,
                "policy": "add_only: 既存のファイルは変更しない。同じ場所に内容の違うファイルがあれば、何も変更せずに中止する。",
                "protected_files": PROTECTED,
                "files": [{"path": p, "sha256": sha256(d), "bytes": len(d)} for p, d in sorted(files.items())]}
    files["ADDON_MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in sorted(files):
            info = zipfile.ZipInfo(f"{ADDON_NAME}/{rel}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[rel])
    digest = sha256(zip_path.read_bytes())
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    print(f"作成: {zip_path}（{zip_path.stat().st_size:,} バイト、{len(files)} ファイル、SHA-256 {digest}）")
    for f in manifest["files"]:
        print(f"  {f['bytes']:>9,}  {f['sha256']}  {f['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
