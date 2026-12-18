"""【教員用】Dataset B-CSV（標準ベンチマーク）を CSV に書き出す。学生配布物に含めない。

既存の ecdata.generate_products(n, seed) を**そのまま**呼び出し、結果を data/products_<n>.csv に書き出す。
生成方式（ecdata.py）は変更しない。CSV を ecdata.load_products で読み込むと、generate_products(n, seed) と同じリスト
（同じ商品・同じ並び順）になる。

  python3 scripts/export_standard_datasets.py                 # 100・1,000・10,000・100,000 件（seed 2026）を書き出す
  python3 scripts/export_standard_datasets.py --check         # 書き出さずに、既存の CSV が生成結果と一致するかを確かめる
  python3 scripts/export_standard_datasets.py --force         # 内容が違う既存の CSV を上書きする（通常は不要）

形式：UTF-8（BOM なし）・改行 LF・見出し id,name,category,price,stock（data/sample_products.csv と同じ）。
"""

import argparse
import csv
import io
import os
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
sys.dont_write_bytecode = True

import ecdata  # noqa: E402

DEFAULT_SIZES = [100, 1_000, 10_000, 100_000]
DEFAULT_SEED = 2026
PROTECTED = {"sample_products.csv"}


def file_name(n):
    return f"products_{n}.csv"


def to_csv_bytes(products):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=ecdata.FIELDS, lineterminator="\n")
    writer.writeheader()
    for p in products:
        writer.writerow({k: p[k] for k in ecdata.FIELDS})
    return buf.getvalue().encode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sizes", type=int, nargs="+", default=DEFAULT_SIZES)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output-dir", type=Path, default=PROJECT_DIR / "data")
    parser.add_argument("--check", action="store_true", help="書き出さずに一致を確かめる")
    parser.add_argument("--force", action="store_true", help="内容が違う既存のファイルを上書きする")
    args = parser.parse_args(argv)

    if any(n > 100_000 for n in args.sizes) and not args.check:
        print("[注意] 100,000 件を超える CSV は標準の配布対象ではありません（教材の既定の N は 10 万まで）。", file=sys.stderr)
    ok = True
    for n in args.sizes:
        path = args.output_dir / file_name(n)
        if path.name in PROTECTED:
            raise SystemExit(f"{path.name} は既存の Tiny データなので書き出しません")
        data = to_csv_bytes(ecdata.generate_products(n, seed=args.seed))
        exists = path.exists()
        same = exists and path.read_bytes() == data
        if args.check:
            print(f"{'[一致]' if same else '[不一致]'} {path}")
            ok &= same
            continue
        if same:
            print(f"[変更なし] {path}")
            continue
        if exists and not args.force:
            print(f"[中止] {path} は内容が違います。上書きするときは --force", file=sys.stderr)
            ok = False
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".csv.tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)
        print(f"[書き出し] {path}（{n:,} 件、{len(data):,} バイト）")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
