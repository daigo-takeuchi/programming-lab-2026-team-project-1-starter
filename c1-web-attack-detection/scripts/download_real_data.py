"""リアルデータ発展演習の原本を取得する（教員用。学生は使わない）

取得するもの（合計 約 35MB。どちらも登録不要の公式配布元）:
    ctu13/scenario11_botnet52/capture20110818-2.binetflow   14,596,615 バイト（CTU-13 Scenario 11、CC BY）
    nasa_http/NASA_access_log_Jul95.gz                       20,676,672 バイト（NASA-HTTP 7 月分、"freely redistributed"）

- 保存先は --raw-dir（教員の非公開領域。Git・配布物に入れない）。
- 既にファイルがあれば SHA-256 だけを確かめ、ダウンロードしない。
- SHA-256 が記録と違えば、ファイルを消さずにエラーにする（原本は直接編集しない）。
- download_log.csv に URL・日時・バイト数・SHA-256 を追記する。

使い方:
    python3 scripts/download_real_data.py --raw-dir <原本の保存先>
"""

import argparse
import csv
import hashlib
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

FILES = [
    ("ctu13/scenario11_botnet52/capture20110818-2.binetflow",
     "https://mcfp.felk.cvut.cz/publicDatasets/CTU-Malware-Capture-Botnet-52/detailed-bidirectional-flow-labels/capture20110818-2.binetflow",
     "cee542d4b5efe4fa1cd59b87ece5aaea9a13d8f0abe56cd07cee31590736428c", 14596615),
    ("nasa_http/NASA_access_log_Jul95.gz", "https://ita.ee.lbl.gov/traces/NASA_access_log_Jul95.gz",
     "199109ed0f273e095da6ccd5fc9dc4cd8bb58daa06d62135e62090fea9d27488", 20676672),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description="C-1 リアルデータの原本を取得する（教員用）")
    ap.add_argument("--raw-dir", required=True)
    a = ap.parse_args(argv)
    raw = Path(a.raw_dir)
    log = raw / "download_log.csv"
    for rel, url, expected, size in FILES:
        path = raw / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(path.suffix + ".part")
            print(f"取得: {url}（{size:,} バイト）")
            with urllib.request.urlopen(url, timeout=600) as res, open(tmp, "wb") as f:
                while block := res.read(1 << 20):
                    f.write(block)
            tmp.rename(path)
            new_log = not log.exists()
            with open(log, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if new_log:
                    w.writerow(["retrieved_at", "url", "local_path", "bytes", "sha256"])
                w.writerow([datetime.now().astimezone().isoformat(timespec="seconds"), url, rel,
                            path.stat().st_size, sha256_file(path)])
        actual = sha256_file(path)
        if actual != expected:
            raise SystemExit(f"SHA-256 が記録と違います: {rel}\n  記録 {expected}\n  実際 {actual}")
        print(f"OK: {rel}（SHA-256 一致）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
