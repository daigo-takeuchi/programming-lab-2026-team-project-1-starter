"""C-5：商品データの読み込み・生成・検証（【教員提供コード】このファイルは編集しなくてよい）

商品は次のような辞書で表す（すべて架空のデータ）。
    {"id": 1007, "name": "Notebook", "category": "Stationery", "price": 350, "stock": 20}

    id       : 商品ID（整数、重複なし）。商品を一意に決めるキー
    name     : 商品名（文字列）。**一意とは限らない**（同じ名前の別商品があってよい）
    category : カテゴリ（文字列）。多くの商品が同じカテゴリを持つ
    price    : 価格（円、0 以上の整数）。小数（float）は使わない
    stock    : 在庫数（0 以上の整数）

  load_products(path)                       : CSV を読み込む（不正なデータは ValueError）
  product_problems(product)                 : 1 件の商品の問題点のリスト（問題がなければ []）
  generate_products(n, seed)                : 実験用の架空の商品を n 件作る（同じ seed なら同じデータ）
  make_queries(products, q, success_rate, seed) : 検索する商品IDのリスト（指定した割合で存在するID）
  make_workload(products, n_ops, read_ratio, seed, update_mix) : 検索と更新が混ざった操作の列
  workload_counts(operations)               : 操作の列の種類ごとの件数
  store_problems(store)                     : 3 つの索引（list・ソート済み list・dict）の整合性の問題点のリスト
  snapshot(products)                        : 比較用の (id, name, category, price, stock) の昇順リスト

このファイルには、学生が実装する検索・在庫更新・索引の維持の処理は書いていない（それは Notebook の課題）。
"""

import csv
import random

FIELDS = ["id", "name", "category", "price", "stock"]
CATEGORIES = ["Stationery", "Electronics", "Kitchen", "Furniture", "Books", "Outdoor"]
_ADJECTIVES = ["Wireless", "Compact", "Classic", "Smart", "Eco", "Large", "Mini", "Premium", "Basic", "Portable"]
_NOUNS = {
    "Stationery": ["Notebook", "Pen", "Marker", "Stapler", "Ruler", "Folder"],
    "Electronics": ["Mouse", "Keyboard", "Headphones", "Charger", "Cable", "Speaker"],
    "Kitchen": ["Mug", "Bottle", "Lunch Box", "Kettle", "Knife", "Plate"],
    "Furniture": ["Chair", "Desk Lamp", "Shelf", "Cushion", "Stool", "Desk"],
    "Books": ["Novel", "Guidebook", "Comic", "Dictionary", "Cookbook", "Atlas"],
    "Outdoor": ["Tent", "Backpack", "Umbrella", "Flashlight", "Cooler", "Hat"],
}


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def product_problems(product):
    """商品 1 件の問題点（日本語の説明）のリストを返す。問題がなければ []"""
    if not isinstance(product, dict):
        return ["商品が辞書ではありません"]
    problems = [f"{name} がありません" for name in FIELDS if name not in product]
    if problems:
        return problems
    if not _is_int(product["id"]):
        problems.append(f"id が整数ではありません（{product['id']!r}）")
    for name in ("name", "category"):
        if not isinstance(product[name], str) or not product[name].strip():
            problems.append(f"{name} が空、または文字列ではありません（{product[name]!r}）")
    for name in ("price", "stock"):
        if not _is_int(product[name]):
            problems.append(f"{name} が整数ではありません（{product[name]!r}）")
        elif product[name] < 0:
            problems.append(f"{name} が負です（{product[name]}）")
    return problems


def _to_int(value, name, line_number):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{line_number}行目：{name} が整数ではありません（{value!r}）") from None


def load_products(path):
    """CSV ファイルから商品のリストを読み込む（ファイルの行の順番のまま）

    数値でない値・負の価格・負の在庫・空の名前やカテゴリ・重複した商品ID・列の不足は ValueError。
    空のファイルや、見出し行だけのファイルは空のリストを返す。
    """
    products = []
    seen = set()
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return []
        missing = [name for name in FIELDS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"必要な列がありません：{missing}")
        for line_number, row in enumerate(reader, start=2):
            product = {"id": _to_int(row["id"], "id", line_number), "name": row["name"], "category": row["category"],
                       "price": _to_int(row["price"], "price", line_number),
                       "stock": _to_int(row["stock"], "stock", line_number)}
            problems = product_problems(product)
            if problems:
                raise ValueError(f"{line_number}行目：" + "、".join(problems))
            if product["id"] in seen:
                raise ValueError(f"{line_number}行目：商品ID {product['id']} が重複しています")
            seen.add(product["id"])
            products.append(product)
    return products


def generate_products(n, seed=0, id_space=2):
    """実験用に、架空の商品を n 件作る（同じ n・seed なら毎回同じデータ）

    商品IDは 1 〜 id_space × n の範囲から重複なしに選び、順番はばらばら（ソートされていない）にする。
    使われていない ID が残るので、「存在しない商品IDの検索」も試せる。商品名は重複することがある。
    """
    if not _is_int(n) or n < 0:
        raise ValueError("n は 0 以上の整数にしてください")
    if not _is_int(id_space) or id_space < 1:
        raise ValueError("id_space は 1 以上の整数にしてください")
    rng = random.Random(seed)
    ids = rng.sample(range(1, id_space * n + 1), n)
    products = []
    for product_id in ids:
        category = rng.choice(CATEGORIES)
        products.append({"id": product_id,
                         "name": f"{rng.choice(_ADJECTIVES)} {rng.choice(_NOUNS[category])}",
                         "category": category,
                         "price": rng.randrange(100, 20001, 10),
                         "stock": rng.choice([0, 0, 1, 2, 3, 5]) if rng.random() < 0.15 else rng.randrange(0, 200)})
    return products


def unused_ids(products, count, seed=0):
    """products に存在しない商品IDを count 個（重複なし）返す（存在しない商品の検索・新しい商品の登録用）"""
    used = {p["id"] for p in products}
    rng = random.Random(seed)
    top = max(used, default=0)
    result, chosen = [], set()
    limit = 2 * top + 2 * count + 10
    while len(result) < count:
        candidate = rng.randrange(1, limit)
        if candidate not in used and candidate not in chosen:
            chosen.add(candidate)
            result.append(candidate)
    return result


def make_queries(products, q, success_rate=0.5, seed=0):
    """検索する商品IDのリストを作る。ちょうど round(q × success_rate) 個が存在する ID（順番はばらばら）

    存在する ID は products から一様に選ぶ（同じ ID が何度か選ばれることがある）。
    """
    if not _is_int(q) or q < 0:
        raise ValueError("q は 0 以上の整数にしてください")
    if not 0.0 <= success_rate <= 1.0:
        raise ValueError("success_rate は 0.0〜1.0 にしてください")
    hits = round(q * success_rate)
    if hits and not products:
        raise ValueError("商品がないので、存在する ID を選べません")
    rng = random.Random(seed)
    keys = [rng.choice(products)["id"] for _ in range(hits)]
    misses = unused_ids(products, q - hits, seed=seed + 1)
    keys += misses
    rng.shuffle(keys)
    return keys


DEFAULT_UPDATE_MIX = {"stock": 0.8, "insert": 0.1, "delete": 0.1}


def make_workload(products, n_ops, read_ratio, seed=0, update_mix=None, search_success_rate=0.8):
    """検索と更新が混ざった操作の列を作る（同じ引数なら毎回同じ列）

    read_ratio          : 検索の割合（0.0〜1.0）。残りが更新
    update_mix          : 更新の内訳 {"stock": 在庫の更新, "insert": 商品の登録, "delete": 商品の削除} の割合
    search_success_rate : 検索のうち、その時点で存在する商品を探す割合
    操作（タプル）:
        ("search", 商品ID)
        ("sell", 商品ID, 数量) / ("restock", 商品ID, 数量)   ← 在庫の更新（その時点で存在する商品）
        ("insert", 商品の辞書)                                ← その時点で存在しない新しい商品ID
        ("delete", 商品ID)                                    ← その時点で存在する商品
    操作の列は、商品IDの集合（set）だけを追いかけて作る。どの方式で処理しても同じ結果になるはず。
    """
    if not 0.0 <= read_ratio <= 1.0:
        raise ValueError("read_ratio は 0.0〜1.0 にしてください")
    mix = dict(DEFAULT_UPDATE_MIX if update_mix is None else update_mix)
    if set(mix) - set(DEFAULT_UPDATE_MIX) or any(v < 0 for v in mix.values()) or sum(mix.values()) <= 0:
        raise ValueError("update_mix は stock・insert・delete の 0 以上の割合にしてください")
    rng = random.Random(seed)
    present = [p["id"] for p in products]
    position = {pid: i for i, pid in enumerate(present)}
    fresh = iter(unused_ids(products, n_ops, seed=seed + 7))
    kinds = list(mix)
    weights = [mix[k] for k in kinds]

    def pick_present():
        return present[rng.randrange(len(present))]

    def drop(pid):
        i = position.pop(pid)
        last = present.pop()
        if last != pid:
            present[i] = last
            position[last] = i

    operations = []
    for _ in range(n_ops):
        if rng.random() < read_ratio:
            if present and rng.random() < search_success_rate:
                operations.append(("search", pick_present()))
            else:
                operations.append(("search", next(fresh)))
            continue
        kind = rng.choices(kinds, weights)[0]
        if kind in ("stock", "delete") and not present:
            kind = "insert"
        if kind == "stock":
            operations.append((rng.choice(["sell", "sell", "restock"]), pick_present(), rng.randint(1, 5)))
        elif kind == "delete":
            pid = pick_present()
            drop(pid)
            operations.append(("delete", pid))
        else:
            pid = next(fresh)
            category = rng.choice(CATEGORIES)
            operations.append(("insert", {"id": pid, "name": f"{rng.choice(_ADJECTIVES)} {rng.choice(_NOUNS[category])}",
                                          "category": category, "price": rng.randrange(100, 20001, 10),
                                          "stock": rng.randrange(0, 50)}))
            position[pid] = len(present)
            present.append(pid)
    return operations


def workload_counts(operations):
    """操作の列の種類ごとの件数 {"search", "sell", "restock", "insert", "delete"}"""
    counts = {"search": 0, "sell": 0, "restock": 0, "insert": 0, "delete": 0}
    for op in operations:
        counts[op[0]] += 1
    return counts


def snapshot(products):
    """比較用：商品の (id, name, category, price, stock) を商品IDの昇順に並べたリスト"""
    return sorted((p["id"], p["name"], p["category"], p["price"], p["stock"]) for p in products)


def store_problems(store):
    """3 つの索引の整合性の問題点（日本語の説明）のリストを返す。問題がなければ []

    store = {"products": [...], "sorted_ids": [...], "sorted_products": [...], "by_id": {...}}
    確かめること：
      - 3 つの索引に、同じ商品IDの集合が入っている（追加・削除の反映漏れがない）
      - sorted_ids が厳密な昇順で、sorted_ids[i] と sorted_products[i]["id"] が一致する
      - by_id のキーと、その商品の "id" が一致する
      - 同じ商品IDについて、3 つの索引が**同じ辞書（同じオブジェクト）**を指している（コピーが混ざっていない）
      - どの商品も product_problems が空（在庫が負になっていない など）
    """
    problems = []
    products, sorted_ids = store["products"], store["sorted_ids"]
    sorted_products, by_id = store["sorted_products"], store["by_id"]
    list_ids = [p["id"] for p in products]
    if len(set(list_ids)) != len(list_ids):
        problems.append("products に同じ商品IDが 2 回以上あります")
    if len(sorted_ids) != len(sorted_products):
        problems.append(f"sorted_ids（{len(sorted_ids)} 件）と sorted_products（{len(sorted_products)} 件）の長さが違います")
    if any(a >= b for a, b in zip(sorted_ids, sorted_ids[1:])):
        problems.append("sorted_ids が厳密な昇順になっていません")
    if any(i != p["id"] for i, p in zip(sorted_ids, sorted_products)):
        problems.append("sorted_ids[i] と sorted_products[i] の商品IDが一致しない位置があります")
    if any(k != p["id"] for k, p in by_id.items()):
        problems.append("by_id のキーと商品の id が一致しないものがあります")
    sets = {"products": set(list_ids), "sorted": set(sorted_ids), "by_id": set(by_id)}
    if not (sets["products"] == sets["sorted"] == sets["by_id"]):
        only = {name: sorted(ids - set.intersection(*sets.values()))[:5] for name, ids in sets.items()}
        problems.append(f"索引によって商品IDの集合が違います（その索引にだけある ID の例：{only}）")
    objects = {p["id"]: p for p in products}
    for pid, p in zip(sorted_ids, sorted_products):
        if pid in objects and objects[pid] is not p:
            problems.append(f"商品ID {pid}：products と sorted_products が別の辞書（コピー）を指しています")
            break
    for pid, p in by_id.items():
        if pid in objects and objects[pid] is not p:
            problems.append(f"商品ID {pid}：products と by_id が別の辞書（コピー）を指しています")
            break
    for p in products:
        bad = product_problems(p)
        if bad:
            problems.append(f"商品ID {p.get('id')}：" + "、".join(bad))
            break
    return problems
