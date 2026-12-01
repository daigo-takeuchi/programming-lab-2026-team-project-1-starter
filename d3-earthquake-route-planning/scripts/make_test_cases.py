"""【教員用・配布しない】学生用テストの期待値（tests/cases/expected_cases.json）を作る

配布するテストには、BFS・Bellman–Ford 法などの**完成した探索のコードを入れない**（学生の課題の答えになるため）。
期待値はこのスクリプトで、学生の課題とは**別の方法**で計算して JSON に保存し、テストはその値を読むだけにする。

  - 非負の重み・負の重み（負閉路なし）の最短コスト、最小ホップ数：**単純経路の全列挙**（小さいグラフ）
  - 負閉路の有無：**単純閉路の全列挙**と、始点からの到達可能性（単純経路の全列挙）
  - 負の重みのグラフは「非負の重み w ＋ ポテンシャル p(u) − p(v)」で作る（どの閉路でも合計は w の合計 ≥ 0 なので、負閉路がないことが保証される）
  - 実道路（東京湾岸・主要道路）の期待値は、参照実装（solutions/、Git 管理外）の Dijkstra 法・A*・BFS で計算し、Dijkstra と A* の一致を確かめる

  python3 scripts/make_test_cases.py
"""

import collections
import heapq
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "solutions"))
import disasterbench            # noqa: E402
import disasterdata             # noqa: E402
import disastergraph            # noqa: E402
import reference_solutions as R  # noqa: E402

ns = {"math": math, "heapq": heapq, "collections": collections, "statistics": statistics, "random": random, "disastergraph": disastergraph}
for code in R.SOLUTIONS.values():
    exec(code, ns)


def rand_edges(n, seed, p, parallel=0.15, negative=False):
    rng = random.Random(f"cases-{seed}-{negative}")
    pot = {f"v{i}": rng.randint(0, 15) for i in range(n)}
    edges, k = {}, 0
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < p:
                for _ in range(2 if rng.random() < parallel else 1):
                    k += 1
                    base = rng.randint(1, 8 if negative else 20)
                    t = base + (pot[f"v{i}"] - pot[f"v{j}"] if negative else 0)
                    edges[f"x{k:03d}"] = {"from": f"v{i}", "to": f"v{j}", "time_s": float(t), "length_m": float(base * 10),
                                          "risk": float(rng.randint(0, 5)), "modes": ["walk", "car", "emergency", "disaster_response"],
                                          "road_type": "road", "name": "", "bridge": False}
    return edges


def simple_paths_best(edges, nodes, source, weight):
    """単純経路の全列挙で、各ノードへの最小コストと最小の辺の数（独立した期待値）"""
    out = collections.defaultdict(list)
    for eid, e in edges.items():
        out[e["from"]].append(eid)
    best = {v: math.inf for v in nodes}
    hops = {v: math.inf for v in nodes}
    best[source], hops[source] = 0.0, 0

    def dfs(u, cost, k, seen):
        for eid in out[u]:
            v = edges[eid]["to"]
            if v in seen:
                continue
            c = cost + weight(edges[eid])
            best[v] = min(best[v], c)
            hops[v] = min(hops[v], k + 1)
            seen.add(v)
            dfs(v, c, k + 1, seen)
            seen.discard(v)
    dfs(source, 0.0, 0, {source})
    return best, hops


def negative_cycle_reachable(edges, nodes, source):
    """始点から到達できる負閉路があるか（単純閉路の全列挙）"""
    out = collections.defaultdict(list)
    for eid, e in edges.items():
        out[e["from"]].append(eid)
    reach = {v for v, h in simple_paths_best(edges, nodes, source, lambda e: 0.0)[1].items() if h != math.inf}
    found = [False]

    def dfs(start, u, cost, seen):
        for eid in out[u]:
            v = edges[eid]["to"]
            c = cost + edges[eid]["time_s"]
            if v == start and c < 0:
                found[0] = True
            elif v not in seen and v > start:          # 閉路を 1 回だけ数える（最小のノードから始める）
                seen.add(v)
                dfs(start, v, c, seen)
                seen.discard(v)
    for s in sorted(reach):
        dfs(s, s, 0.0, {s})
    return found[0]


def nulls(d):
    return {k: (None if v == math.inf else v) for k, v in sorted(d.items())}


cases = {"description": "学生用テストの期待値（教員が、単純経路の全列挙などの学生の課題とは別の方法で計算した。すべて架空のグラフ、または実道路の参照値）",
         "nonneg": [], "negative": [], "negcycle": [], "real": []}
TIME = lambda e: e["time_s"]                               # noqa: E731
MIX = lambda e: e["time_s"] + 3 * e["risk"]                # noqa: E731
for seed in range(10):
    n = 9 if seed < 6 else 10
    edges = rand_edges(n, seed, 0.28)
    nodes = [f"v{i}" for i in range(n)]
    item = {"seed": seed, "nodes": nodes, "edges": edges, "sources": ["v0", "v3"], "time": {}, "mix": {}, "hops": {}}
    g = disastergraph.make_graph({v: {"x_m": 0, "y_m": 0, "lat": None, "lon": None, "name": v} for v in nodes}, edges)
    for s in item["sources"]:
        bt, bh = simple_paths_best(edges, nodes, s, TIME)
        bm, _ = simple_paths_best(edges, nodes, s, MIX)
        assert all(abs(ns["dijkstra"](g, s, TIME)[0][v] - bt[v]) < 1e-9 or bt[v] == math.inf for v in nodes)   # 参照実装との一致
        assert ns["bfs"](g, s)[0] == bh
        item["time"][s], item["mix"][s], item["hops"][s] = nulls(bt), nulls(bm), nulls(bh)
    cases["nonneg"].append(item)
for seed in range(8):
    n = 8
    edges = rand_edges(n, 100 + seed, 0.3, negative=True)
    nodes = [f"v{i}" for i in range(n)]
    assert any(e["time_s"] < 0 for e in edges.values())
    item = {"seed": seed, "nodes": nodes, "edges": edges, "sources": ["v0", "v5"], "time": {}}
    g = disastergraph.make_graph({v: {"x_m": 0, "y_m": 0, "lat": None, "lon": None, "name": v} for v in nodes}, edges)
    for s in item["sources"]:
        assert not negative_cycle_reachable(edges, nodes, s)
        bt, _ = simple_paths_best(edges, nodes, s, TIME)
        r = ns["bellman_ford"](g, s, TIME)
        assert all(abs(r[0][v] - bt[v]) < 1e-9 or bt[v] == math.inf for v in nodes)
        item["time"][s] = nulls(bt)
    cases["negative"].append(item)
for seed in range(12):
    n = 7
    rng = random.Random(f"negcycle-{seed}")
    edges = rand_edges(n, 200 + seed, 0.22)
    a, b, c = rng.sample(range(n), 3)                      # 負閉路を 1 つ埋め込む
    for k, (u, v, w) in enumerate([(a, b, 2.0), (b, c, 2.0), (c, a, -6.0 if seed % 3 else 1.0)]):
        edges[f"y{k}"] = {"from": f"v{u}", "to": f"v{v}", "time_s": w, "length_m": 10.0, "risk": 0.0, "modes": ["walk"], "road_type": "road", "name": "", "bridge": False}
    nodes = [f"v{i}" for i in range(n)]
    g = disastergraph.make_graph({v: {"x_m": 0, "y_m": 0, "lat": None, "lon": None, "name": v} for v in nodes}, edges)
    item = {"seed": seed, "nodes": nodes, "edges": edges, "negative_cycle": {}}
    for s in nodes:
        flag = negative_cycle_reachable(edges, nodes, s)
        assert ns["bellman_ford"](g, s, TIME)[2]["negative_cycle"] == flag
        item["negative_cycle"][s] = flag
    cases["negcycle"].append(item)
print("negcycle の True / False:", sum(v for c in cases["negcycle"] for v in c["negative_cycle"].values()),
      sum(not v for c in cases["negcycle"] for v in c["negative_cycle"].values()))
wf = disasterdata.load_waterfront_roads("drive")
places = {p["place"]: p for p in disasterdata.load_waterfront_places()}
bridges = disasterdata.load_waterfront_bridges()
closed = sorted(disasterdata.bridge_edges(wf, bridges, ["晴海大橋", "豊洲大橋", "東雲橋", "勝鬨橋"]))
g2 = ns["apply_road_closures"](wf, closed)
vmax = max(disasterdata.SPEED_KMH.values()) / 3.6
for a, b in [("東雲", "豊洲"), ("有明", "銀座"), ("晴海", "築地"), ("月島", "銀座"), ("辰巳", "豊洲"), ("銀座", "新富町")]:
    s, t = places[a]["drive_node"], places[b]["drive_node"]
    for label, g in [("normal", wf), ("bridges_closed", g2)]:
        d = ns["dijkstra"](g, s, TIME)[0][t]
        ca = ns["a_star"](g, s, t, TIME, disasterbench.lower_bound_heuristic(g, t, vmax))[1]
        assert abs(d - ca) < 1e-6
        cases["real"].append({"network": "waterfront_drive", "scenario": label, "od": [a, b], "source": s, "target": t,
                              "time_s": d, "hops": ns["bfs"](g, s)[0][t]})
road = disasterdata.load_tokyo_roads("drive")
for s, t in [(sorted(road["nodes"])[10], sorted(road["nodes"])[5000]), (sorted(road["nodes"])[123], sorted(road["nodes"])[7777])]:
    d = ns["dijkstra"](road, s, TIME)[0][t]
    assert abs(d - ns["a_star"](road, s, t, TIME, disasterbench.lower_bound_heuristic(road, t, vmax))[1]) < 1e-6
    cases["real"].append({"network": "tokyo_major_drive", "scenario": "normal", "od": [s, t], "source": s, "target": t, "time_s": d,
                          "hops": ns["bfs"](road, s)[0][t]})
cases["real_closed_edges"] = closed
path = ROOT / "tests" / "cases" / "expected_cases.json"
path.parent.mkdir(exist_ok=True)
path.write_text(json.dumps(cases, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
print(path, path.stat().st_size, {k: len(v) for k, v in cases.items() if isinstance(v, list)})
