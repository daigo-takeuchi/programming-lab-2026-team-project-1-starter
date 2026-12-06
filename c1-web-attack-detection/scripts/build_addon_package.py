"""【教員用】v1.1 を使っている学生 repository に追加する「リアルデータ発展演習」アドオンの ZIP を作る

- 追加するファイルだけを含む（既存の Notebook・README・TASKS・data の既存ファイルは含めない＝置き換えない）。
- ZIP の中に ADDON_MANIFEST.json（各ファイルの SHA-256・バイト数・前提の版）を入れる。install_addon.py がこれで検証する。
- 生成は決定的（ZIP 内の日時を固定）。Notebook は実行結果・教員用メタデータを消してから入れる。
- 正式リリース前の候補。既存の正式 ZIP（dist/v1.1/）には触れない。
- Phase 1.6c 案（教員承認 ADDON：版別の再現）：入力は作業ツリーではなく editions/EDITIONS.json の版（既定 1.2）の記録から読み、
  SHA-256 を確かめる（v1.3 の Notebook を v1.2 の名前で入れない）。正式の置き場所（dist/v1.2-addon/ など）には --force でも書かない。
  --release は ZIP の SHA-256 が記録と違えば何も書かずに終了コード 3。v1.3-addon は未承認のため、版の選択肢にない。

使い方（c1-web-attack-detection ディレクトリで）:
    python3 scripts/build_addon_package.py --output-dir <一時フォルダ> [--edition 1.2] [--release] [--force]
"""

import argparse
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_student_package import (ALLOWLIST, EXIT_EXPECTED_MISMATCH, EXIT_INPUT_MISMATCH, EXTENSION_NOTEBOOK,  # noqa: E402
                                   FORBIDDEN_WORDS, PROJECT_DIR, REAL_DATA_FILES, ZIP_DATE, checked_source, clean_notebook,
                                   load_editions, official_dir_problem, verify_extension)

ADDON_NAME = "c1-real-data-addon"
ADDON_VERSION = "v1.2-addon-candidate"
BASE_VERSION = {"version": "v1.1", "package_sha256": "d464ff2e5f21dbdc4d8718f45d137a0855179389185444cc4639af36883efd23"}
FILES = dict(REAL_DATA_FILES)
# v1.1 の配布物に含まれていて、アドオンが**変更してはいけない**ファイル（インストール時に確認する）
PROTECTED = list(ALLOWLIST)
# アドオンの版 → 入力に使う本体の版（editions/EDITIONS.json）と、正式 ZIP の SHA-256（省略しない 64 桁。変更しない）
ADDON_EDITIONS = {
    "1.2": {"base_edition": "1.2", "zip_sha256": "23fb0ee5c4a0c239fa929c025f0f19ff7ee4bcd2df89b87556e2f258082d5401",
            "applies_to": "v1.1（d464ff2e…）のチーム。2026-12-04 に 6 チームへ配布済み"},
}
DEFAULT_ADDON_EDITION = "1.2"   # 承認済みのアドオンは v1.2 だけ（v1.3-addon は未承認）


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def addon_inputs(edition):
    """アドオンの版の入力を {配布物の中のパス: バイト列} で返す。EDITIONS.json の記録と SHA-256 が違えば終了コード 4"""
    record = load_editions()["editions"][ADDON_EDITIONS[edition]["base_edition"]]["inputs"]
    out = {}
    for target in FILES:
        item = record[target]
        data = checked_source(item["path"]).read_bytes()
        if sha256(data) != item["sha256"]:
            print(f"[addon] 入力 {target}（{item['path']}）の SHA-256 が版 {edition} の記録と違います。何も作りません", file=sys.stderr)
            raise SystemExit(EXIT_INPUT_MISMATCH)
        out[target] = data
    return out


def build_files(edition=DEFAULT_ADDON_EDITION):
    files = {}
    for target, data in addon_inputs(edition).items():
        files[target] = clean_notebook(data) if target.endswith(".ipynb") else data
    verify_extension(files[EXTENSION_NOTEBOOK])
    text = "\n".join(d.decode("utf-8") for d in files.values())
    for word in FORBIDDEN_WORDS:
        if word in text:
            raise SystemExit(f"アドオンに教員環境の情報が含まれています: {word}")
    overlap = set(files) & set(PROTECTED)
    if overlap:
        raise SystemExit(f"アドオンが既存の配布ファイルを含んでいます: {sorted(overlap)}")
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="リアルデータ発展演習アドオンの ZIP を作る（教員用）")
    ap.add_argument("--output-dir", default=str(PROJECT_DIR / "dist" / "v1.2-addon-candidate"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--edition", choices=sorted(ADDON_EDITIONS), default=DEFAULT_ADDON_EDITION,
                    help="アドオンの版（既定 1.2。入力は editions/EDITIONS.json の記録から読む）")
    ap.add_argument("--release", action="store_true", help="ZIP の SHA-256 が正式版の記録と違えば何も書かずに失敗する")
    a = ap.parse_args(argv)
    out = Path(a.output_dir)
    problem = official_dir_problem(out)
    if problem:
        ap.error(problem)
    print(f"[addon] アドオン {a.edition}（入力：本体の版 {ADDON_EDITIONS[a.edition]['base_edition']} の記録）")
    zip_path, sha_path = out / f"{ADDON_NAME}.zip", out / f"{ADDON_NAME}.sha256"
    if (zip_path.exists() or sha_path.exists()) and not a.force:
        raise SystemExit(f"{zip_path} がすでにあります（上書きしません。作り直す場合は --force）")
    files = build_files(a.edition)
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
    want = ADDON_EDITIONS[a.edition]["zip_sha256"]
    if a.release and digest != want:
        print(f"[addon] ZIP の SHA-256 {digest} が正式版の記録 {want} と違います。何も書きません", file=sys.stderr)
        return EXIT_EXPECTED_MISMATCH
    out.mkdir(parents=True, exist_ok=True)
    zip_path.write_bytes(data)
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")
    print(f"作成: {zip_path}（{zip_path.stat().st_size:,} バイト、{len(files)} ファイル、SHA-256 {digest}）")
    print("[addon] 正式版の記録と" + ("一致" if digest == want else "不一致（正式版ではない）") + "。ZIP を作れたことは配布の承認を意味しません。")
    for f in manifest["files"]:
        print(f"  {f['bytes']:>9,}  {f['sha256']}  {f['path']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
