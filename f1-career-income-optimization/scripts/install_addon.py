"""【教員用】リアルデータ発展演習アドオンを、学生 repository の**ローカルの作業コピー**に追加する（既定は確認だけ）

安全のための決まり:
- 既定は dry-run（何も変更しない）。--apply のときだけ、新しいブランチを作ってファイルを追加し、ローカルでコミットする。
- **push・PR の作成・マージはしない**（教員が別に承認してから手作業で行う）。
- 既存のファイルは変更しない。同じ場所に内容の違うファイルがあれば、何も変更せずに中止する（同じ内容なら飛ばす）。
- 作業ツリーに未コミットの変更がある、指定のブランチがすでにある、ZIP・ファイルの SHA-256 が合わない、
  ZIP の中のパスが不正（絶対パス・..）、F-1 の repository に見えない、のいずれかなら中止する。
- 実行後、追加したファイル以外のすべての既存ファイル（Git 管理下）の内容が変わっていないことを確かめる。

使い方:
    python scripts/install_addon.py --addon dist/v1.2-addon-candidate/f1-real-data-addon.zip --repo <学生 repository の作業コピー>
    python scripts/install_addon.py ... --apply [--branch addon/f1-real-data-v1.2]
"""

import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

DEFAULT_BRANCH = "addon/f1-real-data-v1.2"
COMMIT_MESSAGE = ("F1: リアルデータ発展演習（任意・Level 3）を追加\n\n"
                  "新しいファイルを追加するだけで、既存のファイルは変更していません。\n"
                  "使い方は REAL_DATA_ADDON.md を見てください。\n")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git(repo, *args, check=True):
    res = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check and res.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} に失敗: {res.stderr.strip()}")
    return res.stdout


def tracked_hashes(repo):
    """Git 管理下のファイルの内容の SHA-256（作業ツリーの実体）"""
    out = {}
    for rel in git(repo, "ls-files", "-z").split("\0"):
        if rel:
            out[rel] = sha256((Path(repo) / rel).read_bytes())
    return out


def read_addon(zip_path, expected_zip_sha=None):
    data = Path(zip_path).read_bytes()
    if expected_zip_sha and sha256(data) != expected_zip_sha:
        raise SystemExit("アドオン ZIP の SHA-256 が一致しません（改変・破損の可能性）")
    files = {}
    with zipfile.ZipFile(zip_path) as zf:
        for name in zf.namelist():
            p = PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts or len(p.parts) < 2:
                raise SystemExit(f"ZIP の中のパスが不正です: {name}")
            if name.endswith("/"):
                continue
            files[str(PurePosixPath(*p.parts[1:]))] = zf.read(name)
    if "ADDON_MANIFEST.json" not in files:
        raise SystemExit("ADDON_MANIFEST.json がありません")
    manifest = json.loads(files.pop("ADDON_MANIFEST.json").decode("utf-8"))
    listed = {f["path"]: f for f in manifest["files"]}
    if set(listed) != set(files):
        raise SystemExit(f"ZIP の中身と ADDON_MANIFEST.json の一覧が一致しません: {sorted(set(listed) ^ set(files))}")
    for path, info in listed.items():
        p = PurePosixPath(path)
        if p.is_absolute() or ".." in p.parts:
            raise SystemExit(f"ADDON_MANIFEST.json のパスが不正です: {path}")
        if sha256(files[path]) != info["sha256"] or len(files[path]) != info["bytes"]:
            raise SystemExit(f"{path} の SHA-256・バイト数が ADDON_MANIFEST.json と一致しません")
        if path in manifest.get("protected_files", []):
            raise SystemExit(f"アドオンが保護対象のファイルを含んでいます: {path}")
    return manifest, files


def plan(repo, manifest, files):
    repo = Path(repo)
    if not (repo / ".git").exists():
        raise SystemExit(f"{repo} は Git の作業コピーではありません")
    if not (repo / "F1_life_planning_starter.ipynb").exists():
        raise SystemExit("F1_life_planning_starter.ipynb がありません（F-1 の学生 repository ではない可能性）")
    if git(repo, "status", "--porcelain"):
        raise SystemExit("作業ツリーに未コミットの変更があります。中止します（学生の変更を巻き込まないため）")
    add, same, conflict = [], [], []
    for path, data in sorted(files.items()):
        target = repo / path
        if target.is_symlink() or (target.exists() and not target.is_file()):
            conflict.append((path, "ファイル以外（リンク・フォルダ）がある"))
        elif not target.exists():
            add.append(path)
        elif sha256(target.read_bytes()) == sha256(data):
            same.append(path)
        else:
            conflict.append((path, "内容の違うファイルがある"))
    return add, same, conflict


def main(argv=None):
    ap = argparse.ArgumentParser(description="リアルデータ発展演習アドオンを学生 repository の作業コピーに追加する（教員用）")
    ap.add_argument("--addon", required=True)
    ap.add_argument("--addon-sha256", help="ZIP の SHA-256（.sha256 ファイルの値）。省略時は隣の .sha256 を読む")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--apply", action="store_true", help="ブランチを作って追加・ローカルでコミットする（push しない）")
    ap.add_argument("--branch", default=DEFAULT_BRANCH)
    a = ap.parse_args(argv)
    expected = a.addon_sha256
    sha_file = Path(a.addon).with_suffix(".sha256")
    if not expected and sha_file.exists():
        expected = sha_file.read_text(encoding="utf-8").split()[0]
    if not expected:
        raise SystemExit("ZIP の SHA-256 を確認できません（--addon-sha256 か .sha256 ファイルが必要）")
    manifest, files = read_addon(a.addon, expected)
    repo = Path(a.repo).resolve()
    add, same, conflict = plan(repo, manifest, files)
    head = git(repo, "rev-parse", "HEAD").strip()
    branch_now = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    print(f"repository: {repo.name}  HEAD {head[:12]}（{branch_now}）")
    print(f"追加 {len(add)} 件、同じ内容のため飛ばす {len(same)} 件、衝突 {len(conflict)} 件")
    for p in add:
        print(f"  追加: {p}")
    for p in same:
        print(f"  同じ: {p}")
    for p, why in conflict:
        print(f"  衝突: {p}（{why}）")
    if conflict:
        print("中止：衝突があるため、何も変更しません。")
        return 2
    if not a.apply:
        print("dry-run：何も変更していません（--apply で、ブランチ作成・追加・ローカルコミット）。")
        return 0
    if not add:
        print("追加するファイルがありません（すでに導入済み）。何も変更しません。")
        return 0
    if git(repo, "branch", "--list", a.branch).strip():
        raise SystemExit(f"ブランチ {a.branch} がすでにあります。中止します。")
    before = tracked_hashes(repo)
    git(repo, "switch", "-c", a.branch)
    for p in add:
        dest = repo / p
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(files[p])
    git(repo, "add", "--", *add)
    staged = set(filter(None, git(repo, "diff", "--cached", "--name-only", "-z").split("\0")))
    if staged != set(add):
        raise SystemExit(f"想定外のファイルがステージされています: {sorted(staged ^ set(add))}")
    status = git(repo, "diff", "--cached", "--name-status").splitlines()
    if any(not line.startswith("A\t") for line in status):
        raise SystemExit(f"追加以外の変更があります: {status}")
    git(repo, "commit", "-q", "-m", COMMIT_MESSAGE)
    after = tracked_hashes(repo)
    changed = [p for p in before if after.get(p) != before[p]]
    if changed:
        raise SystemExit(f"既存のファイルが変わっています（想定外）: {changed}")
    new_head = git(repo, "rev-parse", "HEAD").strip()
    print(f"ブランチ {a.branch} にローカルでコミットしました: {new_head[:12]}（親 {head[:12]}）。push はしていません。")
    print(f"確認：既存の {len(before)} ファイルの内容は変わっていません。追加 {len(add)} ファイル。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
