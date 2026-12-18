"""【教員用】Dataset C（Realistic Synthetic：現実に近い特性を模した架空の商品カタログ）を作る。学生配布物に含めない。

既存の ecdata.generate_products（Dataset B、必須実験 1〜5 で使う）を**置き換えない**、独立した発展用のデータ。
Python の標準ライブラリだけで動き、ecdata.py にも依存しない（読み込みの互換性は scripts/validate_datasets.py で確かめる）。

  python3 scripts/generate_realistic_products.py                       # 100・1,000・10,000・100,000 件（seed 2026）
  python3 scripts/generate_realistic_products.py --sizes 1000000       # 1,000,000 件（任意。時間とメモリに注意）
  python3 scripts/generate_realistic_products.py --check               # 書き出さずに、既存の CSV が生成結果と一致するか

■ 性質（すべて設計した合成分布。実際の EC 市場から推定した値ではない）
  - スキーマは data/sample_products.csv と同じ：id,name,category,price,stock（UTF-8・BOM なし・LF）
  - 部分集合性：同じ seed なら、n 件のデータは、それより大きい件数のデータの**先頭 n 行と完全に一致**する
    （乱数の列を 1 本だけ使い、商品を先頭から順に作る。乱数の使い方は n によらない）
  - 商品ID：1,000,000〜9,999,999 の 7 桁の整数から重複なしに抽選（ファイルの中では並んでいない。使われていない ID が多い）
  - カテゴリ：既存の教材と同じ 6 種類（ecdata.CATEGORIES）。商品数に偏りを持たせる
  - 商品名：架空ブランド・シリーズ・特徴・品名・色やサイズや容量・型番の組み合わせ。品名・ブランドの出現頻度に偏り（Zipf 型）
  - 価格（円、整数）：品名ごとの基準価格 × シリーズ・ブランドの係数 × 対数正規分布のばらつき → 980 円・1,480 円のような価格帯に寄せる
    （中間値を 100〜300,000 円に制限してから価格帯に寄せるので、**最終の価格は 98〜300,000 円**。98 円は「100 円 − 2 円」の価格帯）
  - 在庫（stock）：**合成した値**（実在の在庫ではない）。在庫切れ・少量・通常・大量の混合分布
ブランド名・出版社名はすべて架空（実在の企業・商品とは関係ありません）。
"""

import argparse
import csv
import io
import math
import os
import random
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
FIELDS = ["id", "name", "category", "price", "stock"]
GENERATOR_VERSION = "c5-realistic-v1"     # 生成の規則を変えたら版を上げる（同じ版・同じ seed なら同じデータ）
DEFAULT_SIZES = [100, 1_000, 10_000, 100_000]
DEFAULT_SEED = 2026
ID_MIN, ID_MAX = 1_000_000, 9_999_999
LARGE_N = 1_000_000                       # これ以上は注意を表示する
HARD_LIMIT = 5_000_000                    # これを超える件数は作らない（ID の範囲・メモリのため）
PRICE_MIN, PRICE_MAX = 100, 300_000       # 中間値（価格帯に寄せる前）の上下限。外れ値の制御。最終の価格は 98〜300,000 円

# カテゴリ（既存の 6 種類）と、商品数の重み（偏り）
CATEGORY_WEIGHTS = {"Stationery": 0.26, "Kitchen": 0.21, "Electronics": 0.19,
                    "Books": 0.15, "Outdoor": 0.11, "Furniture": 0.08}

# 品名と基準価格（円、中央値の目安）。リストの前ほど出やすい（Zipf 型の重み）
NOUNS = {
    "Stationery": [("Ballpoint Pen", 150), ("Notebook", 250), ("Gel Pen", 180), ("Sticky Notes", 280), ("Highlighter", 120),
                   ("Mechanical Pencil", 300), ("Eraser", 100), ("Clear Folder", 250), ("Correction Tape", 280), ("Ruler", 200),
                   ("Binder", 450), ("Scissors", 600), ("Stapler", 900), ("Pencil Case", 1200), ("Planner", 1500),
                   ("Tape Dispenser", 1000), ("Desk Organizer", 1800), ("Fountain Pen", 4500)],
    "Kitchen": [("Mug", 1000), ("Food Container", 600), ("Water Bottle", 1800), ("Plate", 800), ("Bowl", 700),
                ("Tumbler", 2200), ("Lunch Box", 1500), ("Chopsticks", 500), ("Tea Towel", 500), ("Cutting Board", 1500),
                ("Coffee Dripper", 1800), ("Frying Pan", 3500), ("Kitchen Knife", 3000), ("Kettle", 4500), ("Toaster", 6800),
                ("Rice Cooker", 15800)],
    "Electronics": [("USB Cable", 900), ("Charger", 2400), ("Wireless Mouse", 2500), ("Earbuds", 4500), ("HDMI Cable", 1200),
                    ("USB Flash Drive", 1500), ("Power Bank", 3500), ("Keyboard", 4800), ("Headphones", 6800),
                    ("Bluetooth Speaker", 5800), ("Tablet Stand", 1980), ("Webcam", 5200), ("Router", 8800), ("SSD", 9800),
                    ("Smartwatch", 19800), ("Monitor", 24800)],
    "Books": [("Paperback", 800), ("Comic", 550), ("Novel", 900), ("Workbook", 1200), ("Magazine", 900), ("Guidebook", 1600),
              ("Cookbook", 1700), ("Picture Book", 1400), ("Textbook", 3500), ("Atlas", 2800), ("Dictionary", 3200),
              ("Art Book", 4500)],
    "Outdoor": [("Umbrella", 1800), ("Hat", 2800), ("Flashlight", 2500), ("Water Jug", 1980), ("Backpack", 6800),
                ("Lantern", 4500), ("Camping Chair", 4980), ("Hiking Poles", 5980), ("Cooler Box", 7800), ("Rain Jacket", 8800),
                ("Sleeping Bag", 9800), ("Tent", 19800)],
    "Furniture": [("Cushion", 1980), ("Storage Box", 1480), ("Desk Lamp", 3980), ("Stool", 3980), ("Curtain", 3980),
                  ("Shoe Rack", 3980), ("Coat Rack", 4980), ("Rug", 5980), ("Side Table", 6980), ("Floor Lamp", 7980),
                  ("Bookshelf", 9800), ("Office Chair", 15800), ("Desk", 19800), ("Mattress", 29800)],
}

# 架空ブランド（Books は架空の出版社）と価格の係数。リストの前ほど出やすい
BRANDS = {
    "Stationery": [("Penvora", 1.0), ("Notalis", 0.9), ("Scribeon", 1.2), ("Marqo", 0.8), ("Lineo", 1.0), ("Papyra", 1.3),
                   ("Quillix", 1.6), ("Tessu", 0.85)],
    "Kitchen": [("Cookora", 1.0), ("Panvell", 1.1), ("Mugwell", 0.9), ("Grano", 0.8), ("Ferrio", 1.4), ("Tablio", 1.0),
                ("Kettora", 1.2), ("Bowlen", 0.85)],
    "Electronics": [("Voltaro", 1.0), ("Zentrix", 1.2), ("Audiora", 1.3), ("Nexcell", 0.85), ("Pixelon", 1.1),
                    ("Wavely", 0.9), ("Cirquo", 1.5), ("Ampero", 0.8)],
    "Books": [("Pagewood Press", 1.0), ("Leafline Books", 0.95), ("Bluequill", 1.1), ("Tomeworks", 1.0),
              ("Readmere House", 1.2), ("Kanata Shobo", 1.0), ("Hoshizora Books", 0.9), ("Inkfield", 1.3)],
    "Outdoor": [("Trailmark", 1.0), ("Summitra", 1.3), ("Campvell", 0.9), ("Ridgeon", 1.1), ("Wildora", 1.0),
                ("Packly", 0.85), ("Forestia", 1.2), ("Northvale", 1.5)],
    "Furniture": [("Furnova", 1.0), ("Sitwell", 1.1), ("Roomly", 0.85), ("Woodara", 1.3), ("Casalo", 1.0),
                  ("Nestiq", 0.9), ("Lampio", 1.0), ("Shelvia", 1.2)],
}

# シリーズ（付く確率 40%）と価格の係数
SERIES = [("Classic", 1.0), ("Lite", 0.75), ("Pro", 1.5), ("Plus", 1.15), ("Mini", 0.7), ("Max", 1.4), ("Neo", 1.05),
          ("Air", 1.1), ("Eco", 0.95), ("Premium", 1.8)]

# 特徴・材質（付く確率 50%）。Books は分野
FEATURES = {
    "Stationery": ["Smooth", "Quick-Dry", "Recycled", "Slim", "Refillable", "Kraft", "Erasable", "Waterproof"],
    "Kitchen": ["Stainless", "Ceramic", "Bamboo", "Insulated", "Nonstick", "Glass", "Enamel", "Microwave-Safe"],
    "Electronics": ["Compact", "Ergonomic", "Slim", "Portable", "Quiet", "Rechargeable"],
    "Books": ["Python", "History", "Travel", "Cooking", "Science", "Art", "Japanese", "Mystery", "Fantasy", "Business"],
    "Outdoor": ["Ultralight", "Waterproof", "Compact", "Reflective", "Packable", "Windproof"],
    "Furniture": ["Oak", "Walnut", "Steel", "Foldable", "Linen", "Rattan", "Stackable", "Adjustable"],
}

COLORS = ["Black", "White", "Navy", "Gray", "Red", "Beige", "Green", "Blue", "Pink", "Yellow", "Brown", "Silver"]
SIZES = ["S", "M", "L", "XL"]
# 色・サイズ・容量など（付く確率 60%）。カテゴリごとに選べる種類
VARIANTS = {
    "Stationery": [("color", COLORS), ("pack", ["Pack of 3", "Pack of 5", "Pack of 10", "Set of 12"])],
    "Kitchen": [("color", COLORS), ("capacity", ["300ml", "350ml", "500ml", "750ml", "1L", "1.5L", "2L"])],
    "Electronics": [("color", COLORS)],
    "Books": [("volume", [f"Vol. {i}" for i in range(1, 13)]), ("edition", ["2nd Edition", "3rd Edition", "Revised Edition"])],
    "Outdoor": [("color", COLORS)],
    "Furniture": [("color", COLORS), ("size", ["Small", "Medium", "Large", "60cm", "90cm", "120cm"])],
}

# 品名ごとの上書き（「1TB の充電器」のような不自然な組み合わせを避ける）
_CABLE = {"features": ["Braided", "Fast-Charge", "USB-C", "Flat", "Slim"],
          "variants": [("length", ["0.5m", "1m", "2m", "3m"]), ("color", COLORS)]}
_STORAGE = {"features": ["Portable", "High-Speed", "Compact", "Rugged"],
            "variants": [("capacity", ["32GB", "64GB", "128GB", "256GB", "512GB", "1TB", "2TB"])]}
_AUDIO = {"features": ["Wireless", "Noise-Cancelling", "Waterproof", "Compact", "Portable"]}
_PACK = {"variants": [("capacity", ["10L", "20L", "30L", "45L", "60L"]), ("color", COLORS)]}
_WEAR = {"features": ["Waterproof", "Packable", "Windproof", "Ultralight"], "variants": [("size", SIZES), ("color", COLORS)]}
_LIGHT = {"features": ["Rechargeable", "Solar", "Compact", "Waterproof"]}
NOUN_OVERRIDES = {
    "USB Cable": _CABLE, "HDMI Cable": _CABLE, "USB Flash Drive": _STORAGE, "SSD": _STORAGE,
    "Earbuds": _AUDIO, "Headphones": _AUDIO, "Bluetooth Speaker": _AUDIO,
    "Charger": {"features": ["Fast-Charge", "USB-C", "Compact", "Foldable"],
                "variants": [("power", ["20W", "30W", "45W", "65W"]), ("color", COLORS)]},
    "Power Bank": {"features": ["Fast-Charge", "Slim", "Compact"],
                   "variants": [("capacity", ["5000mAh", "10000mAh", "20000mAh"]), ("color", COLORS)]},
    "Monitor": {"features": ["4K", "Curved", "Ultra-Wide", "Slim"], "variants": [("size", ["24-inch", "27-inch", "32-inch"])]},
    "Wireless Mouse": {"features": ["Compact", "Ergonomic", "Quiet", "Rechargeable"]},
    "Backpack": _PACK, "Cooler Box": _PACK, "Water Jug": _PACK,
    "Hat": _WEAR, "Rain Jacket": _WEAR, "Sleeping Bag": {"features": ["Ultralight", "Packable", "Compact"]},
    "Lantern": _LIGHT, "Flashlight": _LIGHT,
}

PROB_SERIES, PROB_FEATURE, PROB_VARIANT, PROB_MODEL = 0.40, 0.50, 0.60, 0.35
PRICE_SIGMA = 0.35                        # 価格のばらつき（対数正規分布の σ）
# 在庫の混合分布：在庫切れ 8%・少量（1〜5）15%・大量（500〜5,000）3%・残りは通常（対数正規、中央値 40 前後）
STOCK_OUT, STOCK_LOW, STOCK_BULK = 0.08, 0.15, 0.03
STOCK_MEDIAN, STOCK_SIGMA = 40, 0.9


def _zipf_cum_weights(k, s=1.0):
    total, cum = 0.0, []
    for rank in range(1, k + 1):
        total += 1.0 / rank ** s
        cum.append(total)
    return cum


_CAT_NAMES = list(CATEGORY_WEIGHTS)
_CAT_CUM = []
_acc = 0.0
for _c in _CAT_NAMES:
    _acc += CATEGORY_WEIGHTS[_c]
    _CAT_CUM.append(_acc)
_NOUN_CUM = {c: _zipf_cum_weights(len(v), 0.8) for c, v in NOUNS.items()}
_BRAND_CUM = {c: _zipf_cum_weights(len(v), 1.0) for c, v in BRANDS.items()}


def charm_price(raw, rng):
    """価格を、EC サイトでよく見る価格帯（198・480・980・1,480・2,980・19,800 円など）に寄せて整数にする"""
    p = min(max(raw, PRICE_MIN), PRICE_MAX)
    r = rng.random()
    if p < 1_000:
        if r < 0.6:
            return max(98, math.ceil(p / 100) * 100 - (2 if r < 0.3 else 20))   # 198・298 / 180・480（100 円 → 98 円が最終の下限）
        return max(100, int(round(p / 10)) * 10)                               # 10 円単位
    if p < 10_000:
        if r < 0.7:
            return math.ceil(p / 100) * 100 - 20                                # 1,480・2,980
        return int(round(p / 100)) * 100                                        # 100 円単位
    if r < 0.7:
        return math.ceil(p / 1_000) * 1_000 - 200                               # 19,800・24,800
    return int(round(p / 1_000)) * 1_000


def synth_stock(rng, price):
    """合成した在庫数（0 以上の整数）。安い商品ほど在庫が多めになるように、価格で少し調整する"""
    r = rng.random()
    scale = min(max((3_000 / price) ** 0.25, 0.5), 2.0)
    normal = rng.lognormvariate(math.log(STOCK_MEDIAN), STOCK_SIGMA)            # 乱数の消費を分岐によらず一定にする
    bulk = rng.randint(500, 5_000)
    low = rng.randint(1, 5)
    if r < STOCK_OUT:
        return 0
    if r < STOCK_OUT + STOCK_LOW:
        return low
    if r < STOCK_OUT + STOCK_LOW + STOCK_BULK:
        return bulk
    return min(max(int(normal * scale), 6), 2_000)


def make_name(rng, category, brand):
    parts = [brand]
    noun, base = NOUNS[category][rng.choices(range(len(NOUNS[category])), cum_weights=_NOUN_CUM[category])[0]]
    override = NOUN_OVERRIDES.get(noun, {})
    series = rng.choice(SERIES) if rng.random() < PROB_SERIES else None
    feature = rng.choice(override.get("features", FEATURES[category])) if rng.random() < PROB_FEATURE else None
    kind, values = rng.choice(override.get("variants", VARIANTS[category]))
    variant = rng.choice(values) if rng.random() < PROB_VARIANT else None
    model = None
    if rng.random() < PROB_MODEL:
        initials = "".join(w[0] for w in brand.split())[:2].upper().ljust(2, "X")
        model = f"{initials}-{rng.randint(100, 999)}"
    if series:
        parts.append(series[0])
    if feature:
        parts.append(feature)
    parts.append(noun)
    if variant:
        parts.append(variant)
    if model:
        parts.append(model)
    return " ".join(parts), base, (series[1] if series else 1.0)


def iter_products(seed=DEFAULT_SEED):
    """商品を先頭から順に、限りなく作る（同じ seed なら同じ列。先頭 n 件はどの n でも同じ）"""
    rng = random.Random(f"{GENERATOR_VERSION}:{seed}")
    used = set()
    while True:
        while True:
            pid = rng.randint(ID_MIN, ID_MAX)
            if pid not in used:
                used.add(pid)
                break
        category = rng.choices(_CAT_NAMES, cum_weights=_CAT_CUM)[0]
        brand, brand_factor = BRANDS[category][rng.choices(range(len(BRANDS[category])), cum_weights=_BRAND_CUM[category])[0]]
        name, base, series_factor = make_name(rng, category, brand)
        raw = base * brand_factor * series_factor * rng.lognormvariate(0.0, PRICE_SIGMA)
        price = charm_price(raw, rng)
        stock = synth_stock(rng, price)
        yield {"id": pid, "name": name, "category": category, "price": price, "stock": stock}


def generate_realistic_products(n, seed=DEFAULT_SEED):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n は 0 以上の整数にしてください")
    if n > HARD_LIMIT:
        raise ValueError(f"n は {HARD_LIMIT:,} 以下にしてください")
    gen = iter_products(seed)
    return [next(gen) for _ in range(n)]


def to_csv_bytes(products):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(products)
    return buf.getvalue().encode("utf-8")


def file_name(n, prefix="realistic_products"):
    return f"{prefix}_{n}.csv"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sizes", type=int, nargs="+", default=DEFAULT_SIZES)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output-dir", type=Path, default=PROJECT_DIR / "data")
    parser.add_argument("--check", action="store_true", help="書き出さずに一致を確かめる")
    parser.add_argument("--force", action="store_true", help="内容が違う既存のファイルを上書きする")
    args = parser.parse_args(argv)

    largest = max(args.sizes)
    if largest >= LARGE_N:
        print(f"[注意] {largest:,} 件の生成には数十秒〜数分と数百 MiB 以上のメモリが必要です（標準の配布対象ではありません）。",
              file=sys.stderr)
    products = generate_realistic_products(largest, args.seed)     # 最大の件数を 1 回作り、先頭を切り出す（部分集合性）
    ok = True
    for n in sorted(set(args.sizes)):
        path = args.output_dir / file_name(n)
        data = to_csv_bytes(products[:n])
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
