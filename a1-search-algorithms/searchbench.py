"""A-1：実行時間の測定・結果の検証・探索戦略の総時間（【教員提供コード】このファイルは編集しなくてよい）

  timed(func, *args, repeat=5)            : (最後の結果, 実行時間の中央値[秒])
  timed_with_setup(setup, func, repeat)   : 毎回 setup() で作ったデータに func を実行し、func の時間だけの中央値（準備の時間を含めない）
  summarize(values) / print_table(rows)   : 統計の要約・表の表示
  time_queries(search, a, keys, repeat)   : 同じ探索要求 keys をまとめて探索し、1 回の探索あたりの時間（中央値）[秒]
  check_results(a, keys, results)         : 探索結果のインデックスが正しいか（値が一致する・失敗なら -1）を確かめる
  measure_strategies(data, keys, linear, binary, repeat) : 戦略 A（線形探索を Q 回）と戦略 B（ソート＋二分探索を Q 回）の総時間を実測する
  MAX_LINEAR_WORK                         : 自動で実行する線形探索の仕事量（N × Q）の上限

測定のルール：データ・探索要求の生成、print、グラフの時間を含めない／正しさを確かめてから測る／同じ探索要求を使う／複数回測って中央値。
"""

import statistics
import time

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

MAX_LINEAR_WORK = 20_000_000          # N × Q がこれを超える線形探索の実験は、明示的に limit を上げない限り行わない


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
    """数のリストの要約（平均・中央値・標準偏差（n − 1 で割る標本標準偏差）・最小・最大・四分位範囲）"""
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    q = statistics.quantiles(values, n=4, method="inclusive") if len(values) >= 2 else [values[0]] * 3
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "stdev": statistics.stdev(values) if len(values) >= 2 else 0.0,
            "min": min(values), "max": max(values), "iqr": q[2] - q[0]}


def print_table(rows, columns=None):
    """dict のリストを表として表示する（小数は 4 桁）"""
    if not rows:
        print("（結果がありません）")
        return
    columns = list(columns or rows[0].keys())

    def fmt(v):
        if isinstance(v, float):
            return f"{v:.4f}"
        if isinstance(v, int) and not isinstance(v, bool):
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


def time_queries(search, a, keys, repeat=3):
    """search(a, key) を keys のすべてについて実行する時間を repeat 回測り、1 回の探索あたりの時間の中央値[秒] を返す"""
    if not keys:
        raise ValueError("keys が空です")
    _, seconds = timed(lambda: [search(a, k) for k in keys], repeat=repeat)
    return seconds / len(keys)


def _index_of(result):
    return result[0] if isinstance(result, tuple) else result


def check_results(a, keys, results):
    """探索結果が正しいかを確かめる（インデックスが一致するかではなく、そのインデックスの値が探索値と同じかで判定する）

    results の各要素は、インデックス、または (インデックス, 探索回数) のタプル。
    探索値が a にあるなら 0 ≤ インデックス < len(a) かつ a[インデックス] == 探索値、ないなら -1 であれば正しい。
    """
    present = set(a)
    for key, result in zip(keys, results):
        index = _index_of(result)
        if key in present:
            if not (isinstance(index, int) and 0 <= index < len(a) and a[index] == key):
                return False
        elif index != -1:
            return False
    return len(keys) == len(results)


def measure_strategies(data, keys, linear, binary, repeat=3, limit=MAX_LINEAR_WORK):
    """未整列の data に対する 2 つの戦略の総時間を実測する（同じ探索要求 keys を使う）

    戦略 A：data に linear を Q 回（Q = len(keys)）
    戦略 B：sorted(data) でソートしてから binary を Q 回（ソートの時間を含める）
    測る前に、両方の戦略の結果が正しいことを check_results で確かめる（正しくなければ ValueError）。
    戻り値：{"n", "q", "a_total", "b_sort", "b_search", "b_total"}（秒、各 repeat 回の中央値）
    """
    check_work(len(data), len(keys), limit)
    ordered = sorted(data)
    if not check_results(data, keys, [linear(data, k) for k in keys]):
        raise ValueError("線形探索の結果が正しくありません（性能を比べる前に直してください）")
    if not check_results(ordered, keys, [binary(ordered, k) for k in keys]):
        raise ValueError("二分探索の結果が正しくありません（性能を比べる前に直してください）")
    _, a_total = timed(lambda: [linear(data, k) for k in keys], repeat=repeat)
    _, b_sort = timed(sorted, data, repeat=repeat)            # sorted は data を変えずに新しいリストを作る
    _, b_search = timed(lambda: [binary(ordered, k) for k in keys], repeat=repeat)
    return {"n": len(data), "q": len(keys), "a_total": a_total, "b_sort": b_sort, "b_search": b_search,
            "b_total": b_sort + b_search}
