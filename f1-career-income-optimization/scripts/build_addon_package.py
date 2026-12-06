"""【教員用】v1.1 を使っている学生 repository に追加する「リアルデータ発展演習」アドオンの ZIP を作る

- 追加するファイルだけを含む（既存の Notebook・README・TASKS・data の既存ファイルは含めない＝置き換えない）。
- ZIP の中に ADDON_MANIFEST.json（各ファイルの SHA-256・バイト数・前提の版）を入れる。install_addon.py がこれで検証する。
- 生成は決定的（ZIP 内の日時を固定）。Notebook は実行結果・教員用メタデータを消してから入れる。

- Phase 1.6c 案（教員承認 ADDON：版別の再現）：入力の SHA-256 を v1.2（merge f50dee7）の記録と照合する。発展 Notebook は
  v1.3 で図表入りになったため、v1.2 の真正な版を addon/frozen/ に保存して使う（v1.3 の Notebook を v1.2 の名前で入れない）。
  正式の置き場所（dist/v1.2-addon/ など）には --force でも書かない。--release は SHA-256 が違えば何も書かずに終了コード 3。

使い方（f1-career-income-optimization ディレクトリで）:
    python scripts/build_addon_package.py --output-dir <一時フォルダ> [--release] [--force]
"""

import argparse
import hashlib
import io
import json
import re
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
    "F1_real_data_extension.ipynb": "addon/frozen/F1_real_data_extension.e94027d3.ipynb",   # v1.2 の真正な版（Git f50dee7 の blob）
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


# 入力の SHA-256（v1.2 の正式アドオン 488b8b21… を作ったときの内容。Git f50dee7 の blob と同じ。変更しない）
INPUT_SHA256 = {
    "F1_real_data_extension.ipynb": "e94027d3dd0b9800c67142e2a58ac0f8eb69ad53686b668766c4ba65e920bce0",
    "REAL_DATA_ADDON.md": "450aab7f4a6bcf270efa7f00b0be67b1001aa77887bce33701548284d8246db8",
    "data/f1b/time_use_small.csv": "49b51f1acc00c34169bf1421b655a3aa612fb541832de7f295105509051a0ce3",
    "data/f1c/land_price_points_small.csv": "72e64709f3c5f674a957e4825193731a7c8b760064298904130c12a17967e509",
    "data/f1c/housing_price_index_small.csv": "c72f3e61b40e1516e79bfe3c014bfd69e78d42680a04ca1d5614a5803c1990b7",
    "data/f1c/rent_by_floor_area_small.csv": "63fec090898077ec3918efc5f47f1a45f44c256fe656eb338d69adf117eb0ec0",
    "data/f1c/housing_prices_small.csv": "347fd432c9f13bccdc8b01bcbd33be2d5252250323e4a43f6d8c0ae29915bff9",
    "data/f1c/housing_prices_extended.csv": "3afa7cf63024f7e257f198076eebaf8700537d91a8db3a0f55a811788ae98983",
}
ZIP_SHA256 = "488b8b21f9b04b10ed4d546ef2bc0d64703078f0eeda9a7d82b4bbe643947643"   # 正式 v1.2-addon（T015・T016 に配布済み）
OFFICIAL_DIR_RE = re.compile(r"v\d+(\.\d+)*(-addon)?")   # dist/ の中の正式版の保存場所
EXIT_EXPECTED_MISMATCH, EXIT_INPUT_MISMATCH = 3, 4


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def build_files():
    files = {}
    for target, source in FILES.items():
        data = checked_source(source).read_bytes()
        if sha256(data) != INPUT_SHA256[target]:
            print(f"[addon] 入力 {target}（{source}）の SHA-256 が v1.2 の記録と違います。何も作りません", file=sys.stderr)
            raise SystemExit(EXIT_INPUT_MISMATCH)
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
    ap.add_argument("--release", action="store_true", help="ZIP の SHA-256 が正式版の記録と違えば何も書かずに失敗する")
    a = ap.parse_args()
    out = Path(a.output_dir)
    try:
        rel = out.resolve().relative_to((PROJECT_DIR / "dist").resolve())
    except ValueError:
        rel = None
    if rel is not None and rel.parts and OFFICIAL_DIR_RE.fullmatch(rel.parts[0]):
        ap.error(f"正式版の保存場所（dist/{rel.parts[0]}/）には出力しません（--force でも不可）")
    zip_path, sha_path = out / f"{ADDON_NAME}.zip", out / f"{ADDON_NAME}.sha256"
    if (zip_path.exists() or sha_path.exists()) and not a.force:
        raise SystemExit(f"{zip_path} がすでにあります（上書きしません。作り直す場合は --force）")
    files = build_files()
    manifest = {"addon": ADDON_NAME, "addon_version": ADDON_VERSION, "requires": BASE_VERSION,
                "policy": "add_only: 既存のファイルは変更しない。同じ場所に内容の違うファイルがあれば、何も変更せずに中止する。",
                "protected_files": PROTECTED,
                "files": [{"path": p, "sha256": sha256(d), "bytes": len(d)} for p, d in sorted(files.items())]}
    files["ADDON_MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in sorted(files):
            info = zipfile.ZipInfo(f"{ADDON_NAME}/{rel}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[rel])
    data = buf.getvalue()
    digest = sha256(data)
    if a.release and digest != ZIP_SHA256:
        print(f"[addon] ZIP の SHA-256 {digest} が正式版の記録 {ZIP_SHA256} と違います。何も書きません", file=sys.stderr)
        return EXIT_EXPECTED_MISMATCH
    out.mkdir(parents=True, exist_ok=True)
    zip_path.write_bytes(data)
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    print(f"作成: {zip_path}（{zip_path.stat().st_size:,} バイト、{len(files)} ファイル、SHA-256 {digest}）")
    print("[addon] 正式版の記録と" + ("一致" if digest == ZIP_SHA256 else "不一致（正式版ではない）") + "。ZIP を作れたことは配布の承認を意味しません。")
    for f in manifest["files"]:
        print(f"  {f['bytes']:>9,}  {f['sha256']}  {f['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
