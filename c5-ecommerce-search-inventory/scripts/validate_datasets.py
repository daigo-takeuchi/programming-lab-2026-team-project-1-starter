"""【教員用】C5 のデータセット（A・B-CSV・C・D）の品質と、既存の読み込み処理（ecdata.load_products）との互換性を確かめる。

学生配布物に含めない。学生の課題の関数は使わない（完成解答なしで動く）。

  python3 scripts/validate_datasets.py                    # すべて確かめる（失敗があれば終了コード 1）
  python3 scripts/validate_datasets.py --write-manifest   # 合格したら docs/datasets_manifest.json を書き出す
"""

import argparse
import collections
import csv
import hashlib
import importlib.util
import json
import re
import sys
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
sys.dont_write_bytecode = True

import ecdata  # noqa: E402

DATA = PROJECT_DIR / "data"
SIZES = [100, 1_000, 10_000, 100_000]
SEED = 2026
HEADER = b"id,name,category,price,stock\n"
TINY_SHA256 = "dcfc91f6d10a94d433f634252fba25e1218c54f5f27d770419430737f7618da6"   # v1.2 の data/sample_products.csv


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, PROJECT_DIR / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Report:
    def __init__(self):
        self.results = []

    def check(self, dataset, name, ok, detail=""):
        self.results.append((dataset, name, bool(ok), detail))
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
        return ok

    @property
    def failed(self):
        return [r for r in self.results if not r[2]]


def format_checks(rep, label, path, expected_n):
    """バイト列の形式・既存の読み込み処理・一般的な制約"""
    raw = path.read_bytes()
    rep.check(label, "UTF-8 として読める", _utf8(raw))
    rep.check(label, "BOM なし・改行 LF のみ・最後に改行", not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw and raw.endswith(b"\n"))
    rep.check(label, "見出しが id,name,category,price,stock", raw.startswith(HEADER))
    text = raw.decode("utf-8", errors="replace")
    rep.check(label, "文字化けの印（U+FFFD・制御文字）なし", not re.search(r"[\ufffd\x00-\x08\x0b\x0c\x0e-\x1f]", text))
    start = time.perf_counter()
    products = ecdata.load_products(path)                     # 既存の読み込み処理（不正な値・重複 ID は ValueError）
    seconds = time.perf_counter() - start
    rep.check(label, "ecdata.load_products で読み込める", True, f"{seconds:.3f} 秒")
    rep.check(label, "件数が指定どおり", len(products) == expected_n, f"{len(products):,} 件")
    ids = [p["id"] for p in products]
    rep.check(label, "商品IDが一意", len(set(ids)) == len(ids))
    rep.check(label, "商品IDが昇順・降順に並んでいない", len(ids) < 3 or (ids != sorted(ids) and ids != sorted(ids, reverse=True)))
    rep.check(label, "欠損・型の問題なし（ecdata.product_problems）", all(not ecdata.product_problems(p) for p in products))
    rep.check(label, "価格が正（> 0）", all(p["price"] > 0 for p in products),
              f"{min(p['price'] for p in products):,}〜{max(p['price'] for p in products):,}")
    rep.check(label, "在庫が 0 以上の整数", all(isinstance(p["stock"], int) and p["stock"] >= 0 for p in products),
              f"在庫 0：{sum(p['stock'] == 0 for p in products):,} 件")
    rep.check(label, "同じ価格の商品がある", len({p["price"] for p in products}) < len(products))
    return products, raw


def manifest_entry(dataset, path, raw, products, **extra):
    return {"dataset": dataset, "path": str(path.relative_to(PROJECT_DIR)), "rows": len(products), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(), **extra}


def _utf8(raw):
    try:
        raw.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write-manifest", action="store_true")
    parser.add_argument("--skip-real-world", action="store_true", help="Dataset D を確かめない")
    args = parser.parse_args(argv)
    rep, manifest = Report(), []

    print("■ Dataset A：Tiny（data/sample_products.csv）")
    tiny_path = DATA / "sample_products.csv"
    tiny_raw = tiny_path.read_bytes()
    rep.check("A", "v1.2 から変更なし（SHA-256）", hashlib.sha256(tiny_raw).hexdigest() == TINY_SHA256)
    tiny = ecdata.load_products(tiny_path)
    manifest.append(manifest_entry("A", tiny_path, tiny_raw, tiny, generator="手作業（v1.0〜）"))

    print("■ Dataset B-CSV：標準ベンチマーク（ecdata.generate_products の書き出し）")
    for n in SIZES:
        path = DATA / f"products_{n}.csv"
        print(f" {path.name}")
        if not rep.check("B-CSV", "ファイルがある", path.exists()):
            continue
        products, raw = format_checks(rep, "B-CSV", path, n)
        rep.check("B-CSV", f"ecdata.generate_products({n}, seed={SEED}) と完全に一致（全列・並び順）",
                  products == ecdata.generate_products(n, seed=SEED))
        rep.check("B-CSV", "カテゴリが ecdata.CATEGORIES の中", {p["category"] for p in products} <= set(ecdata.CATEGORIES))
        manifest.append(manifest_entry("B-CSV", path, raw, products, seed=SEED,
                                       generator=f"ecdata.generate_products(n, seed={SEED})（scripts/export_standard_datasets.py）"))

    print("■ Dataset C：Realistic Synthetic（scripts/generate_realistic_products.py）")
    gen = load_script("generate_realistic_products")
    reference = gen.generate_realistic_products(max(SIZES), SEED)
    previous = None
    for n in SIZES:
        path = DATA / f"realistic_products_{n}.csv"
        print(f" {path.name}")
        if not rep.check("C", "ファイルがある", path.exists()):
            continue
        products, raw = format_checks(rep, "C", path, n)
        rep.check("C", f"生成スクリプトで作り直すと一致（seed={SEED}、再現性）", products == reference[:n])
        rep.check("C", "カテゴリが既存の 6 種類（ecdata.CATEGORIES）の中", {p["category"] for p in products} <= set(ecdata.CATEGORIES))
        if n >= 1_000:
            rep.check("C", "在庫切れの商品がある", any(p["stock"] == 0 for p in products))
        if previous is not None:
            m = len(previous)
            rep.check("C", f"先頭 {m:,} 行が realistic_products_{m}.csv と完全に一致（部分集合性）", products[:m] == previous)
        previous = products
        manifest.append(manifest_entry("C", path, raw, products, seed=SEED,
                                       generator=f"scripts/generate_realistic_products.py（{gen.GENERATOR_VERSION}）"))
    other = gen.generate_realistic_products(1_000, SEED + 1)
    rep.check("C", "seed を変えるとデータが変わる", other != reference[:1_000])
    names = collections.Counter(p["name"] for p in reference)
    words = collections.Counter(w.lower() for p in reference for w in set(p["name"].split()))
    rep.check("C", "商品名の種類が 360 種類で頭打ちにならない（100,000 件）", len(names) > 10_000, f"{len(names):,} 種類")
    rep.check("C", "同じ商品名の商品がある（商品名は一意ではない）", any(c > 1 for c in names.values()))
    top_word, top_count = words.most_common(1)[0]
    rare = sum(1 for c in words.values() if c <= len(reference) * 0.001)
    rep.check("C", "頻出（5% 以上の商品）と低頻度（0.1% 以下）のキーワードがある",
              top_count >= len(reference) * 0.05 and rare > 0,
              f"最頻 {top_word!r} {top_count:,} 件、0.1% 以下の語 {rare:,} 種類")

    if not args.skip_real_world:
        print("■ Dataset D：Real-world Derived（UCI Online Retail II、価格は GBP のペンス）")
        rw = DATA / "real_world"
        meta = json.loads((rw / "online_retail_ii_processing.json").read_text(encoding="utf-8"))
        path = rw / "online_retail_ii_products.csv"
        products, raw = format_checks(rep, "D", path, meta["products_in_catalog"])
        rep.check("D", "カテゴリがすべて Uncategorized", {p["category"] for p in products} == {"Uncategorized"})
        with open(rw / "online_retail_ii_id_map.csv", encoding="utf-8", newline="") as f:
            id_map = list(csv.DictReader(f))
        map_ids = [int(r["id"]) for r in id_map]
        codes = [r["stock_code"] for r in id_map]
        rep.check("D", "商品コードと整数IDが一対一", len(set(map_ids)) == len(map_ids) == len(set(codes)))
        rep.check("D", "カタログの ID の集合と対応表の ID の集合が同じ", set(map_ids) == {p["id"] for p in products})
        for name, info in meta["outputs"].items():
            rep.check("D", f"{name} の SHA-256 が処理の記録と一致", hashlib.sha256((rw / name).read_bytes()).hexdigest() == info["sha256"])
        rep.check("D", "出典・ライセンス・価格単位の記録がある",
                  meta.get("license") == "CC BY 4.0" and meta.get("price_unit", "").startswith("GBP pence") and meta.get("source_zip_sha256"))
        with open(path, encoding="utf-8", newline="") as f:
            columns = next(csv.reader(f))
        rep.check("D", "顧客ID・国などの取引の属性の列がない", columns == ecdata.FIELDS)
        manifest.append(manifest_entry("D", path, raw, products, generator="scripts/prepare_online_retail_ii.py",
                                       price_unit="GBP pence", source_zip_sha256=meta["source_zip_sha256"], license="CC BY 4.0"))
        id_raw = (rw / "online_retail_ii_id_map.csv").read_bytes()
        manifest.append({"dataset": "D", "path": "data/real_world/online_retail_ii_id_map.csv", "rows": len(id_map),
                         "bytes": len(id_raw), "sha256": hashlib.sha256(id_raw).hexdigest(), "generator": "scripts/prepare_online_retail_ii.py"})

    total = len(rep.results)
    print(f"\n結果：{total - len(rep.failed)} / {total} 合格")
    for r in rep.failed:
        print("  FAIL:", r)
    if args.write_manifest and not rep.failed:
        out = PROJECT_DIR / "docs" / "datasets_manifest.json"
        out.write_text(json.dumps({"note": "教員用。scripts/validate_datasets.py が書き出す（学生配布物に含めない）",
                                   "files": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"[書き出し] {out}")
    return 1 if rep.failed else 0


if __name__ == "__main__":
    sys.exit(main())
