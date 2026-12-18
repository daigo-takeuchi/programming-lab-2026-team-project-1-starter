"""【教員用】Dataset D（Real-world Derived）：UCI Online Retail II の取引履歴から、商品カタログを作る。学生配布物に含めない。

出典：Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
配布元：https://archive.ics.uci.edu/dataset/502/online+retail+ii
ライセンス：Creative Commons Attribution 4.0 International（CC BY 4.0） https://creativecommons.org/licenses/by/4.0/legalcode

元の ZIP（約 45 MB）は Git に入れない。Python の標準ライブラリだけで xlsx を読む（pandas・openpyxl は不要）。

  python3 scripts/prepare_online_retail_ii.py --source <online+retail+ii.zip のパス>
  python3 scripts/prepare_online_retail_ii.py --download <保存先ディレクトリ>     # 公式配布元から取得してから処理する
  python3 scripts/prepare_online_retail_ii.py --source <zip> --check              # 書き出さずに、既存の出力と一致するか

■ 出力（data/real_world/）
  online_retail_ii_products.csv  : id,name,category,price,stock（data/sample_products.csv と同じ列）
      id       … 商品コードに対応づけた整数（対応表は online_retail_ii_id_map.csv）
      name     … 元データの商品説明（Description）の最頻値
      category … すべて "Uncategorized"（元データにカテゴリがないため。推定はしない）
      price    … **GBP のペンス単位の整数**（円ではない）。正常な販売取引の単価の中央値（median_low）
      stock    … **合成した在庫数**（元データに在庫はない。商品コードと seed から再現可能に作る）
  online_retail_ii_id_map.csv    : id,stock_code
  online_retail_ii_processing.json : 取得情報・除外の件数・出力の SHA-256

■ 加工の規則
  1. StockCode・Description は前後の空白を除く。StockCode は大文字にそろえる。Description は連続する空白を 1 つにする
  2. 商品ではないコード（送料 POST・手数料・調整・ギフト券・テストなど）を除く：大文字にした StockCode が
     「数字 5 桁 ＋ 英字 0 文字以上」（例 85123A）でないもの
  3. 代表価格・代表名の計算には「正常な販売取引」だけを使う：取消（Invoice が C で始まる）でない・Quantity > 0・
     単価をペンスにした値 > 0・Description が空でない
  4. 代表名：正常な販売取引の Description の最頻値（同数なら文字列の昇順で最初のもの）
  5. 代表価格：正常な販売取引の単価（ペンス、Decimal で四捨五入）の median_low（取引の行ごとに 1 票。数量で重みづけしない）
  6. 正常な販売取引が 1 件もない商品コードはカタログに入れない
  7. 行の順番：元データ（シート 1 → シート 2）で、その商品の正常な販売取引が最初に現れた順（ID 順ではない）
  8. 顧客ID（Customer ID）・国（Country）・請求書番号・日時・数量は出力に含めない
"""

import argparse
import collections
import csv
import datetime
import hashlib
import io
import json
import math
import os
import random
import re
import sys
import urllib.request
import zipfile
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET

PROJECT_DIR = Path(__file__).resolve().parent.parent
SOURCE_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
DATASET_URL = "https://archive.ics.uci.edu/dataset/502/online+retail+ii"
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/legalcode"
EXPECTED_SHA256 = "572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb"   # 2026-12-18 に取得した ZIP
DEFAULT_SEED = 2026
STOCK_VERSION = "c5-oretail-stock-v1"
FIELDS = ["id", "name", "category", "price", "stock"]
CATEGORY = "Uncategorized"
ID_BASE = 100_001
PRODUCT_CODE = re.compile(r"\d{5}[A-Z]*")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _col(ref):
    return re.match(r"[A-Z]+", ref).group()


def iter_rows(zip_path):
    """ZIP の中の xlsx の全シートの行を、見出しをキーにした dict で順に返す（標準ライブラリだけ）"""
    with zipfile.ZipFile(zip_path) as outer:
        xlsx_names = [n for n in outer.namelist() if n.lower().endswith(".xlsx")]
        if len(xlsx_names) != 1:
            raise ValueError(f"ZIP の中の xlsx が 1 つではありません：{xlsx_names}")
        with zipfile.ZipFile(io.BytesIO(outer.read(xlsx_names[0]))) as book:
            shared = []
            if "xl/sharedStrings.xml" in book.namelist():
                for _, el in ET.iterparse(book.open("xl/sharedStrings.xml")):
                    if el.tag == NS + "si":
                        shared.append("".join(t.text or "" for t in el.iter(NS + "t")))
                        el.clear()
            sheets = sorted((n for n in book.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                            key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)))
            for sheet in sheets:
                header = None
                for _, el in ET.iterparse(book.open(sheet)):
                    if el.tag != NS + "row":
                        continue
                    values = {}
                    for c in el.iter(NS + "c"):
                        v = c.find(NS + "v")
                        if v is None:
                            inline = c.find(NS + "is")
                            val = "".join(t.text or "" for t in inline.iter(NS + "t")) if inline is not None else None
                        else:
                            val = shared[int(v.text)] if c.get("t") == "s" else v.text
                        values[_col(c.get("r"))] = val
                    el.clear()
                    if header is None:
                        header = values
                        continue
                    yield sheet, {header[k]: values.get(k) for k in header}


def _text(value):
    if value is None:
        return ""
    s = str(value).strip()
    if re.fullmatch(r"-?\d+\.0", s):
        s = s[:-2]
    return s


def to_pence(value):
    try:
        return int((Decimal(_text(value)) * 100).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError):
        return None


def synth_stock(code, seed):
    """合成した在庫数（商品コードと seed だけで決まる。行の順番によらない）"""
    rng = random.Random(f"{STOCK_VERSION}:{seed}:{code}")
    r = rng.random()
    normal = rng.lognormvariate(math.log(40), 0.9)
    bulk, low = rng.randint(500, 5_000), rng.randint(1, 5)
    if r < 0.08:
        return 0
    if r < 0.23:
        return low
    if r < 0.26:
        return bulk
    return min(max(int(normal), 6), 2_000)


def build(zip_path, seed):
    stats = collections.Counter()
    excluded_codes = collections.Counter()
    first_seen, names, prices = {}, collections.defaultdict(collections.Counter), collections.defaultdict(list)
    all_product_codes, raw_case = set(), collections.defaultdict(set)
    sheets = collections.Counter()
    for sheet, row in iter_rows(zip_path):
        stats["rows_total"] += 1
        sheets[sheet] += 1
        raw_code = _text(row.get("StockCode"))
        code = raw_code.upper()
        if not code:
            stats["excluded_missing_stockcode"] += 1
            continue
        if not PRODUCT_CODE.fullmatch(code):
            stats["excluded_non_product_code_rows"] += 1
            excluded_codes[code] += 1
            continue
        all_product_codes.add(code)
        raw_case[code].add(raw_code)
        invoice = _text(row.get("Invoice") or row.get("InvoiceNo"))
        if invoice.upper().startswith("C"):
            stats["excluded_cancellation_rows"] += 1
            continue
        try:
            quantity = int(float(_text(row.get("Quantity"))))
        except ValueError:
            quantity = 0
        if quantity <= 0:
            stats["excluded_nonpositive_quantity_rows"] += 1
            continue
        pence = to_pence(row.get("Price") if row.get("Price") is not None else row.get("UnitPrice"))
        if pence is None or pence <= 0:
            stats["excluded_nonpositive_price_rows"] += 1
            continue
        desc = " ".join(_text(row.get("Description")).split())
        if not desc:
            stats["excluded_missing_description_rows"] += 1
            continue
        stats["valid_sale_rows"] += 1
        if code not in first_seen:
            first_seen[code] = len(first_seen)
        names[code][desc] += 1
        prices[code].append(pence)

    codes_sorted = sorted(first_seen)
    id_of = {code: ID_BASE + i for i, code in enumerate(codes_sorted)}
    products = []
    for code in sorted(first_seen, key=first_seen.get):
        counter = names[code]
        top = max(counter.values())
        name = min(d for d, c in counter.items() if c == top)
        values = sorted(prices[code])
        price = values[(len(values) - 1) // 2]                       # median_low
        products.append({"id": id_of[code], "name": name, "category": CATEGORY, "price": price,
                         "stock": synth_stock(code, seed)})
    id_map = [{"id": id_of[c], "stock_code": c} for c in codes_sorted]
    info = {
        "sheets_rows": dict(sheets),
        "counts": dict(stats),
        "unique_product_like_codes_in_source": len(all_product_codes),
        "product_codes_without_valid_sale": len(all_product_codes) - len(first_seen),
        "products_in_catalog": len(products),
        "excluded_non_product_codes": len(excluded_codes),
        "excluded_non_product_code_examples": [c for c, _ in excluded_codes.most_common(20)],
        "codes_merged_by_uppercasing": sum(1 for v in raw_case.values() if len(v) > 1),
        "codes_with_multiple_descriptions": sum(1 for c in first_seen if len(names[c]) > 1),
        "price_pence": {"min": min(p["price"] for p in products), "max": max(p["price"] for p in products),
                        "median": sorted(p["price"] for p in products)[(len(products) - 1) // 2]},
        "out_of_stock_products": sum(p["stock"] == 0 for p in products),
    }
    return products, id_map, info


def csv_bytes(rows, fields):
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--source", type=Path, help="取得済みの online+retail+ii.zip")
    src.add_argument("--download", type=Path, help="公式配布元から ZIP（約 45 MB）を取得して保存するディレクトリ")
    parser.add_argument("--retrieved-on", default=None, help="元の ZIP を取得した日（YYYY-MM-DD）。--download なら今日")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="合成在庫の seed")
    parser.add_argument("--output-dir", type=Path, default=PROJECT_DIR / "data" / "real_world")
    parser.add_argument("--check", action="store_true", help="書き出さずに、既存の出力（CSV 2 つ）と一致するかを確かめる")
    parser.add_argument("--allow-other-source", action="store_true", help="SHA-256 が記録と違う ZIP でも処理する")
    args = parser.parse_args(argv)

    if args.download:
        args.download.mkdir(parents=True, exist_ok=True)
        zip_path = args.download / "online+retail+ii.zip"
        print(f"取得：{SOURCE_URL} → {zip_path}")
        urllib.request.urlretrieve(SOURCE_URL, zip_path)
        retrieved = datetime.date.today().isoformat()
    else:
        zip_path = args.source
        retrieved = args.retrieved_on
    digest = sha256_file(zip_path)
    if digest != EXPECTED_SHA256 and not args.allow_other_source:
        raise SystemExit(f"元の ZIP の SHA-256 が記録と違います：{digest}（配布元の版が変わった可能性。確かめてから --allow-other-source）")

    products, id_map, info = build(zip_path, args.seed)
    files = {"online_retail_ii_products.csv": csv_bytes(products, FIELDS),
             "online_retail_ii_id_map.csv": csv_bytes(id_map, ["id", "stock_code"])}
    if args.check:
        ok = True
        for name, data in files.items():
            path = args.output_dir / name
            same = path.exists() and path.read_bytes() == data
            ok &= same
            print(f"{'[一致]' if same else '[不一致]'} {path}")
        return 0 if ok else 1
    meta = {
        "dataset": "Online Retail II", "author": "Daqing Chen", "publisher": "UCI Machine Learning Repository",
        "doi": "https://doi.org/10.24432/C5CG6D", "dataset_url": DATASET_URL, "source_url": SOURCE_URL,
        "license": "CC BY 4.0", "license_url": LICENSE_URL, "retrieved_on": retrieved,
        "source_zip_sha256": digest, "source_zip_bytes": zip_path.stat().st_size,
        "processing_script": "scripts/prepare_online_retail_ii.py", "stock_seed": args.seed, "stock_generator": STOCK_VERSION,
        "price_unit": "GBP pence (integer)", "category": CATEGORY, "synthetic_columns": ["stock"],
        "dropped_source_columns": ["Invoice", "Quantity", "InvoiceDate", "Customer ID", "Country"],
        **info,
        "outputs": {name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                           "rows": data.count(b"\n") - 1} for name, data in files.items()},
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        tmp = args.output_dir / (name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, args.output_dir / name)
        print(f"[書き出し] {args.output_dir / name}（{len(data):,} バイト）")
    (args.output_dir / "online_retail_ii_processing.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: meta[k] for k in ("counts", "products_in_catalog", "price_pence")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
