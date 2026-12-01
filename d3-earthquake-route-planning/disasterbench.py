"""D3：比較実験の測定・集計（【教員提供コード】このファイルは編集しなくてよい）

  timed(func, *args, repeat=5)          : 実行時間の中央値 [s]、すべての時間、最後の結果（グラフの読み込み・コピーは測定に含めない）
  path_change(path_a, path_b)           : 2 つの経路の違い（辺の集合の Jaccard 距離：0 = 同じ辺、1 = 共通の辺なし）
  ignore_oneway(graph)                  : 一方通行を無視した比較用のグラフ（**実際には通れない経路を含む**。違反を確かめる比較だけに使う）
  quantile(values, q) / print_table(rows, columns=None)

このファイルには、学生が実装する探索・閉塞・規制・再計画の処理は書いていない。
"""

import math
import statistics
import time

import disastergraph


def timed(func, *args, repeat=5):
    times, result = [], None
    for _ in range(repeat):
        start = time.perf_counter()
        result = func(*args)
        times.append(time.perf_counter() - start)
    return statistics.median(times), times, result


def path_change(path_a, path_b):
    """辺の集合の Jaccard 距離（どちらかが None なら None、両方とも空なら 0）"""
    if path_a is None or path_b is None:
        return None
    a, b = set(path_a), set(path_b)
    if not a and not b:
        return 0.0
    return 1 - len(a & b) / len(a | b)


def ignore_oneway(graph):
    """一方通行の辺に逆向きの辺（ID は元の ID ＋ "_rev"）を足したグラフ。**実際には通れない経路を含む**ので、比較だけに使う"""
    edges = {eid: dict(e) for eid, e in graph["edges"].items()}
    have = {(e["from"], e["to"]) for e in edges.values()}
    for eid, e in graph["edges"].items():
        if (e["to"], e["from"]) not in have:
            edges[eid + "_rev"] = dict(e, **{"from": e["to"], "to": e["from"], "name": (e.get("name") or "") + "（逆走・比較用）"})
    return disastergraph.make_graph(graph["nodes"], edges)


def quantile(values, q):
    xs = sorted(values)
    if not xs:
        return None
    pos = (len(xs) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def _fmt(v):
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float):
        if math.isinf(v):
            return "inf"
        return f"{v:,.3f}" if abs(v) < 1e6 else f"{v:,.0f}"
    if v is None:
        return "-"
    text = str(v)
    return text if len(text) <= 60 else text[:57] + "..."


def print_table(rows, columns=None):
    if not rows:
        print("（結果がありません）")
        return
    columns = columns or list(rows[0])
    cells = [[_fmt(r.get(c)) for c in columns] for r in rows]
    widths = [max(len(str(c)), *(len(x[i]) for x in cells)) for i, c in enumerate(columns)]
    print("  ".join(str(c).rjust(w) for c, w in zip(columns, widths)))
    print("  ".join("-" * w for w in widths))
    for x in cells:
        print("  ".join(v.rjust(w) for v, w in zip(x, widths)))
