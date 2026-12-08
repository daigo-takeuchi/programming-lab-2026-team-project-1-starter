"""C-5：実行時間の測定と、検索・更新が混ざった業務の実験（【教員提供コード】このファイルは編集しなくてよい）

  timed(func, *args, repeat=5)              : (最後の結果, 実行時間の中央値[秒])
  timed_with_setup(setup, func, repeat=5)   : 毎回 setup() で作ったデータに func を実行し、func の時間だけの中央値[秒]
  summarize(values) / print_table(rows)     : 統計の要約・表の表示
  check_work(n, q, limit)                   : 線形探索の仕事量 N × Q が上限を超えていれば ValueError
  time_lookups(find, keys, repeat=3)        : 同じ商品IDのリスト keys を find(key) でまとめて検索し、1 回あたりの時間（中央値）[秒]
  run_workload(method, products, operations, funcs) : 1 つの方式で、操作の列を最初から最後まで処理する（下を参照）
  compare_workload(products, operations, funcs, methods) : 3 方式で同じ操作の列を処理し、結果と最終状態の一致を確かめる

■ 3 つの方式（run_workload の method）
  "list"   ：商品のリスト。検索は linear_search_product、登録は重複の確認（線形探索）＋末尾に追加、削除は remove_from_list
  "sorted" ：商品IDの昇順のリスト 2 本（sorted_ids・sorted_products）。検索は binary_search_product、登録は insert_sorted、削除は remove_sorted
  "dict"   ：商品IDをキーとする辞書。検索・登録・削除は Python の dict の操作
  在庫の更新（sell・restock）は、どの方式も「その方式で商品を探す」＋「sell_product / restock_product で在庫を書き換える」。

検索・索引の維持・在庫の書き換えの処理は、学生が Notebook で実装した関数（funcs）を使う。このファイルには書いていない。
測定のルール：データ・操作の列の生成、print、グラフの時間を含めない／正しさを確かめてから比べる／同じ操作の列を同じ初期状態から使う。
"""

import copy
import statistics
import time

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

import ecdata

MAX_LINEAR_WORK = 20_000_000          # N × Q がこれを超える線形探索の実験は、limit を明示的に上げない限り行わない
METHODS = ("list", "sorted", "dict")
REQUIRED_FUNCS = {
    "list": ["linear_search_product", "remove_from_list", "sell_product", "restock_product"],
    "sorted": ["build_sorted_index", "binary_search_product", "insert_sorted", "remove_sorted", "sell_product", "restock_product"],
    "dict": ["build_product_index", "sell_product", "restock_product"],
}


def timed(func, *args, repeat=5, **kwargs):
    """func(*args) を repeat 回実行して、(最後の結果, 実行時間の中央値[秒]) を返す"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    times, result = [], None
    for _ in range(repeat):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        times.append(time.perf_counter() - start)
    return result, statistics.median(times)


def timed_with_setup(setup, func, repeat=5):
    """毎回 data = setup() を作ってから func(data) の時間だけを測り、中央値[秒] を返す（setup の時間は含めない）"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    times = []
    for _ in range(repeat):
        data = setup()
        start = time.perf_counter()
        func(data)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def summarize(values):
    """数のリストの要約（平均・中央値・標本標準偏差・最小・最大）"""
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "stdev": statistics.stdev(values) if len(values) >= 2 else 0.0, "min": min(values), "max": max(values)}


def print_table(rows, columns=None):
    """dict のリストを表として表示する（小数は 4 桁）"""
    if not rows:
        print("（結果がありません）")
        return
    columns = list(columns or rows[0].keys())

    def fmt(v):
        if isinstance(v, bool):
            return str(v)
        if isinstance(v, float):
            return f"{v:.4f}"
        if isinstance(v, int):
            return f"{v:,}"
        return "-" if v is None else str(v)

    if visual_style is not None:      # 値の書式（fmt）は同じ。全角の幅をそろえ、Notebook では HTML の表にする
        visual_style.show_table(columns, [[fmt(row.get(c)) for c in columns] for row in rows])
        return
    table = [columns] + [[fmt(row.get(c)) for c in columns] for row in rows]
    widths = [max(len(r[i]) for r in table) for i in range(len(columns))]
    for i, r in enumerate(table):
        print("  ".join(v.rjust(w) for v, w in zip(r, widths)))
        if i == 0:
            print("  ".join("-" * w for w in widths))


def check_work(n, q, limit=MAX_LINEAR_WORK):
    """線形探索の仕事量 N × Q が上限を超えていれば ValueError（PC が長く止まらないように）"""
    if n * q > limit:
        raise ValueError(f"N × Q = {n * q:,} は上限 {limit:,} を超えています。limit を指定して明示的に実行してください。")


def time_lookups(find, keys, repeat=3):
    """find(key) を keys のすべてについて実行する時間を repeat 回測り、1 回あたりの時間の中央値[秒] を返す"""
    if not keys:
        raise ValueError("keys が空です")
    _, seconds = timed(lambda: [find(k) for k in keys], repeat=repeat)
    return seconds / len(keys)


def _need(funcs, method):
    missing = [name for name in REQUIRED_FUNCS[method] if name not in funcs]
    if missing:
        raise ValueError(f"方式 {method} に必要な関数が funcs にありません: {missing}")


def _build(method, products, funcs):
    """方式の初期の構造を作る（products はこの関数の中で使うだけで、変更しない）"""
    if method == "list":
        return list(products)
    if method == "sorted":
        return funcs["build_sorted_index"](products)
    return funcs["build_product_index"](products)


def run_workload(method, products, operations, funcs):
    """1 つの方式で、操作の列を処理する。products は**深いコピー**を作ってから使う（元のデータ・ほかの方式と共有しない）

    戻り値の辞書:
      "build"                         : 初期の構造を作る時間[秒]
      "search", "stock", "insert", "delete" : 操作の種類ごとの合計時間[秒]（1 操作ずつ perf_counter で挟んで足す）
      "total"                         : build ＋ すべての操作の合計
      "counts"                        : 種類ごとの操作の数
      "log"                           : 操作ごとの結果（検索：見つかった商品ID か None、sell：True/False、restock：在庫数、
                                         insert：None、delete：削除した商品ID）。方式どうしで同じになるはず
      "final"                         : 最後の商品データ（ecdata.snapshot の形）
    1 操作ずつ時間を測るので、時計を読む時間（数十ナノ秒程度）も含まれる。とても速い操作どうしの比較では注意する。
    """
    if method not in METHODS:
        raise ValueError(f"method は {METHODS} のどれかにしてください")
    _need(funcs, method)
    initial = copy.deepcopy(products)                         # コピーの時間は測定に含めない
    ops = copy.deepcopy(operations)                           # insert の商品の辞書も方式ごとに別のもの
    perf = time.perf_counter
    start = perf()
    state = _build(method, initial, funcs)
    times = {"build": perf() - start, "search": 0.0, "stock": 0.0, "insert": 0.0, "delete": 0.0}
    if method == "list":
        find = lambda pid: funcs["linear_search_product"](state, pid)            # noqa: E731

        def insert(product):
            if find(product["id"]) is not None:
                raise ValueError(f"商品ID {product['id']} はすでにあります")
            state.append(product)

        delete = lambda pid: funcs["remove_from_list"](state, pid)              # noqa: E731
    elif method == "sorted":
        sorted_ids, sorted_products = state
        find = lambda pid: funcs["binary_search_product"](sorted_ids, sorted_products, pid)   # noqa: E731
        insert = lambda product: funcs["insert_sorted"](sorted_ids, sorted_products, product)  # noqa: E731
        delete = lambda pid: funcs["remove_sorted"](sorted_ids, sorted_products, pid)          # noqa: E731
    else:
        find = state.get

        def insert(product):
            if product["id"] in state:
                raise ValueError(f"商品ID {product['id']} はすでにあります")
            state[product["id"]] = product

        delete = state.pop
    sell, restock = funcs["sell_product"], funcs["restock_product"]
    log = []
    for op in ops:
        kind = op[0]
        if kind == "search":
            t0 = perf()
            found = find(op[1])
            times["search"] += perf() - t0
            log.append(None if found is None else found["id"])
        elif kind in ("sell", "restock"):
            t0 = perf()
            product = find(op[1])
            if product is None:
                raise KeyError(f"商品ID {op[1]} が見つかりません（{method}）")
            result = (sell if kind == "sell" else restock)(product, op[2])
            times["stock"] += perf() - t0
            log.append(result)
        elif kind == "insert":
            t0 = perf()
            insert(op[1])
            times["insert"] += perf() - t0
            log.append(None)
        elif kind == "delete":
            t0 = perf()
            removed = delete(op[1])
            times["delete"] += perf() - t0
            log.append(removed["id"])
        else:
            raise ValueError(f"知らない操作です: {kind}")
    if method == "list":
        final = state
    elif method == "sorted":
        final = state[1]
    else:
        final = list(state.values())
    times["total"] = sum(times.values())
    return {"method": method, **times, "counts": ecdata.workload_counts(operations), "log": log,
            "final": ecdata.snapshot(final)}


def compare_workload(products, operations, funcs, methods=METHODS, repeat=3):
    """同じ初期データ・同じ操作の列を、各方式で repeat 回ずつ処理する

    戻り値：(表の行のリスト, すべての方式の log と final が一致したか)
    各列は repeat 回の中央値[ミリ秒]。一致しない場合は、時間を比べる前に関数を直すこと。
    """
    rows, reference, consistent = [], None, True
    for method in methods:
        runs = [run_workload(method, products, operations, funcs) for _ in range(repeat)]
        first = runs[0]
        if reference is None:
            reference = first
        elif first["log"] != reference["log"] or first["final"] != reference["final"]:
            consistent = False
        row = {"method": method}
        for key in ("build", "search", "stock", "insert", "delete", "total"):
            row[f"{key}_ms"] = statistics.median(r[key] for r in runs) * 1e3
        rows.append(row)
    return rows, consistent
