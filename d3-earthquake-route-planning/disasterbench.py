"""D3：比較実験の測定・集計（【教員提供コード】このファイルは編集しなくてよい）

  timed(func, *args, repeat=5)          : 実行時間の中央値 [s]、すべての時間、最後の結果（グラフの読み込み・コピーは測定に含めない）
  path_change(path_a, path_b)           : 2 つの経路の違い（辺の集合の Jaccard 距離：0 = 同じ辺、1 = 共通の辺なし）
  ignore_oneway(graph)                  : 一方通行を無視した比較用のグラフ（**実際には通れない経路を含む**。違反を確かめる比較だけに使う）
  quantile(values, q) / print_table(rows, columns=None)

■ 4 手法（BFS・Dijkstra 法・A*・Bellman–Ford 法）の比較（2026-12-01 追加）
  instrument(graph)                     : 数えるためのグラフの「のぞき窓」（graph の中身は同じ。ノードの展開・辺の調査を数える）
  lower_bound_heuristic(graph, target, max_speed_mps) : A* のヒューリスティック（大円距離 ÷ 最高速度。実際のコストの下界）
  run_search(algorithm, graph, source, target, weight, funcs, ...) : **学生の関数**で 1 回探索し、結果と計算量の記録を返す
  summarize(records)                    : 手法ごとの集計（到達できなかった試行・時間の上限を超えた試行を除かずに数える）
  BF_MAX_NODES・BF_MAX_EDGES            : この教材で Bellman–Ford 法を使うグラフの上限（50 ノード・500 辺）。超えると ValueError

このファイルには、学生が実装する探索・閉塞・規制・再計画の処理は書いていない（学生の関数を引数で受け取って呼ぶだけ）。
"""

import math
import statistics
import time

import disastergraph

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算には使わない
except ImportError:
    visual_style = None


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
    if visual_style is not None:      # 値の書式（_fmt）は同じ。全角の幅をそろえ、Notebook では HTML の表にする
        visual_style.show_table(columns, cells)
        return
    widths = [max(len(str(c)), *(len(x[i]) for x in cells)) for i, c in enumerate(columns)]
    print("  ".join(str(c).rjust(w) for c, w in zip(columns, widths)))
    print("  ".join("-" * w for w in widths))
    for x in cells:
        print("  ".join(v.rjust(w) for v, w in zip(x, widths)))


# ---------------------------------------------------------------------------
# 4 手法の比較（学生の関数を呼ぶだけ。探索の処理はここにはない）
# ---------------------------------------------------------------------------
BF_MAX_NODES = 50          # Bellman–Ford 法を使うグラフの上限（計算負荷のため。最悪 O(V·E)）
BF_MAX_EDGES = 500
ALGORITHMS = ("bfs", "dijkstra", "a_star", "bellman_ford")


class _Counter(dict):
    def bump(self, key, n=1):
        self[key] = self.get(key, 0) + n


class _CountingList(list):
    """out のリスト：要素を取り出すたびに edge_examinations を数える"""
    def __init__(self, items, counter):
        super().__init__(items)
        self._c = counter

    def __iter__(self):
        for x in list.__iter__(self):
            self._c.bump("edge_examinations")
            yield x


class _CountingOut(dict):
    """graph["out"]：ノードの出る辺を取り出すたびに expanded_nodes を数える"""
    def __init__(self, out, counter):
        super().__init__({k: _CountingList(v, counter) for k, v in out.items()})
        self._c = counter

    def __getitem__(self, key):
        self._c.bump("expanded_nodes")
        return dict.__getitem__(self, key)

    def get(self, key, default=None):
        self._c.bump("expanded_nodes")
        return dict.get(self, key, default)


class _CountingEdges(dict):
    """graph["edges"]：全部の辺を順に見る（Bellman–Ford 法の走査）ときに edge_scans を数える。graph["edges"][eid] は数えない"""
    def __init__(self, edges, counter):
        super().__init__(edges)
        self._c = counter

    def _count(self, it):
        for x in it:
            self._c.bump("edge_scans")
            yield x

    def items(self):
        return self._count(dict.items(self))

    def values(self):
        return self._count(dict.values(self))

    def __iter__(self):
        return self._count(dict.__iter__(self))


def instrument(graph):
    """(のぞき窓のグラフ, 数え上げの辞書) を返す。のぞき窓のグラフは元の graph と同じ内容で、学生の関数にそのまま渡せる。
    expanded_nodes：graph["out"] からノードの出る辺を取り出した回数（BFS・Dijkstra 法・A* で、展開したノードの数に当たる）
    edge_examinations：出る辺を 1 本ずつ調べた回数、edge_scans：graph["edges"] を順に見た辺の数（Bellman–Ford 法の全辺の走査）"""
    counter = _Counter(expanded_nodes=0, edge_examinations=0, edge_scans=0)
    view = dict(graph)
    view["out"] = _CountingOut(graph["out"], counter)
    view["edges"] = _CountingEdges(graph["edges"], counter)
    return view, counter


def lower_bound_heuristic(graph, target, max_speed_mps=1.0):
    """A* のヒューリスティック h(n) = 大円距離（n → target）[m] ÷ max_speed_mps。

    道路の長さ（形状点の間の大円距離の合計）は、両端の大円距離より短くならないので、重みが「長さ ÷ 速度」以上で、
    速度が max_speed_mps 以下なら、h は実際のコストを超えない（許容的）。長さを重みにするなら max_speed_mps = 1。
    緯度経度がないグラフ（Synthetic）では、平面座標 x_m・y_m の直線距離を使う。"""
    t = graph["nodes"][target]
    if t.get("lat") is not None:
        return lambda n: disastergraph.haversine_m(graph["nodes"][n]["lat"], graph["nodes"][n]["lon"], t["lat"], t["lon"]) / max_speed_mps
    return lambda n: math.dist((graph["nodes"][n]["x_m"], graph["nodes"][n]["y_m"]), (t["x_m"], t["y_m"])) / max_speed_mps


def check_bellman_ford_size(graph):
    n, m = len(graph["nodes"]), len(graph["edges"])
    if n > BF_MAX_NODES or m > BF_MAX_EDGES:
        raise ValueError(f"Bellman–Ford 法は、この教材では {BF_MAX_NODES} ノード・{BF_MAX_EDGES} 辺以下のグラフだけに使います"
                         f"（このグラフは {n} ノード・{m} 辺。最悪 O(V·E) の計算負荷のため。実道路では BFS・Dijkstra 法・A* を使う）")


def _path_totals(graph, path, weight, funcs):
    if path is None:
        return {"hop_count": None, "total_distance": None, "total_travel_time": None, "total_risk": None, "objective_cost": None}
    cost = funcs["calculate_path_cost"]
    return {"hop_count": len(path), "total_distance": cost(graph, path, lambda e: e["length_m"]),
            "total_travel_time": cost(graph, path, lambda e: e["time_s"]), "total_risk": cost(graph, path, lambda e: e.get("risk", 0.0)),
            "objective_cost": cost(graph, path, weight)}


def _call(algorithm, graph, source, target, weight, funcs, heuristic, early_stop):
    if algorithm == "bfs":
        hops, pred = funcs["bfs"](graph, source)
        return funcs["reconstruct_path"](graph, pred, source, target), {}
    if algorithm == "dijkstra":
        dist, pred = funcs["dijkstra"](graph, source, weight)
        return funcs["reconstruct_path"](graph, pred, source, target), {}
    if algorithm == "a_star":
        path, cost, expanded = funcs["a_star"](graph, source, target, weight, heuristic or (lambda n: 0.0))
        return path, {"a_star_expanded": expanded}
    if algorithm == "bellman_ford":
        dist, pred, info = funcs["bellman_ford"](graph, source, weight, early_stop=early_stop)
        if info.get("negative_cycle"):
            return None, dict(info, negative_cycle_found=True)
        return funcs["reconstruct_path"](graph, pred, source, target), dict(info)
    raise ValueError(f"algorithm は {ALGORITHMS} のどれか")


def run_search(algorithm, graph, source, target, weight, funcs, heuristic=None, repeat=3, time_limit_s=None, early_stop=True):
    """学生の関数（funcs = {"bfs", "dijkstra", "a_star", "bellman_ford", "reconstruct_path", "calculate_path_cost"}）で 1 回の探索をし、記録を返す。

    - 計算量は、のぞき窓のグラフ（instrument）で 1 回だけ数える。実行時間は**元のグラフ**で repeat 回測った中央値（データの読み込み・
      グラフの作成・のぞき窓の準備・経路のコストの計算は含めない）。
    - 該当しない指標は 0 ではなく None（例：BFS の緩和の試行、Dijkstra 法の反復回数）。
    - 実行時間の中央値が time_limit_s を超えたら status = "time_limit_exceeded"（実行時間の集計から除く。途中で止めることはできないので、
      大きなグラフでは最初から使わない）。到達できなければ status = "unreachable"（0 秒・0 m として扱わない）。
    - Bellman–Ford 法は check_bellman_ford_size を満たすグラフだけ（超えると ValueError）。負閉路なら status = "negative_cycle"。"""
    if algorithm == "bellman_ford":
        check_bellman_ford_size(graph)
    weight_calls = [0]

    def counted_weight(e):
        weight_calls[0] += 1
        return weight(e)
    view, counter = instrument(graph)
    path, extra = _call(algorithm, view, source, target, counted_weight, funcs, heuristic, early_stop)
    times = []
    for _ in range(max(1, repeat)):
        start = time.perf_counter()
        _call(algorithm, graph, source, target, weight, funcs, heuristic, early_stop)
        times.append(time.perf_counter() - start)
    runtime = statistics.median(times)
    rec = {"algorithm": algorithm, "source": source, "target": target, "reachable": path is not None, "path": path,
           "path_edge_ids": path, **_path_totals(graph, path, weight, funcs), "runtime_s": runtime,
           "expanded_nodes": counter["expanded_nodes"] if algorithm != "bellman_ford" else None,
           "edge_examinations": counter["edge_examinations"] if algorithm != "bellman_ford" else counter["edge_scans"],
           "relaxation_attempts": weight_calls[0] if algorithm != "bfs" else None,
           "successful_relaxations": extra.get("relaxations"), "iterations": extra.get("iterations"),
           "negative_cycle": extra.get("negative_cycle") if algorithm == "bellman_ford" else None}
    if algorithm == "bfs":
        rec["objective_cost"] = rec["hop_count"]               # BFS の目的は辺の数の最小（重みは使わない）
    if extra.get("negative_cycle_found"):
        rec["status"] = "negative_cycle"
    elif time_limit_s is not None and runtime > time_limit_s:
        rec["status"] = "time_limit_exceeded"
    elif path is None:
        rec["status"] = "unreachable"
    else:
        rec["status"] = "ok"
    return rec


def summarize(records):
    """手法ごとに集計。到達率の分母はすべての試行。時間・距離の平均は到達した（status が ok の）試行だけで、件数を一緒に示す。
    時間の上限を超えた試行の実行時間は、実行時間の中央値に含めない（件数は time_limit_exceeded に数える）"""
    out = []
    for alg in ALGORITHMS:
        rs = [r for r in records if r["algorithm"] == alg]
        if not rs:
            continue
        ok = [r for r in rs if r["status"] == "ok"]
        timed_ = [r["runtime_s"] for r in rs if r["status"] != "time_limit_exceeded"]

        def mean(key, rows=ok):
            vals = [r[key] for r in rows if r[key] is not None]
            return statistics.mean(vals) if vals else None
        out.append({"algorithm": alg, "trials": len(rs), "reached": len(ok), "reach_rate": len(ok) / len(rs),
                    "time_limit_exceeded": sum(r["status"] == "time_limit_exceeded" for r in rs),
                    "negative_cycle": sum(r["status"] == "negative_cycle" for r in rs),
                    "mean_hops": mean("hop_count"), "mean_distance_m": mean("total_distance"), "mean_time_s": mean("total_travel_time"),
                    "median_runtime_ms": statistics.median(timed_) * 1000 if timed_ else None,
                    "mean_expanded_nodes": mean("expanded_nodes", rs), "mean_edge_examinations": mean("edge_examinations", rs),
                    "mean_relaxation_attempts": mean("relaxation_attempts", rs), "mean_iterations": mean("iterations", rs)})
    return out
