"""テストで共通に使うデータ（【教員提供コード】）"""

import math
import random

import disasterdata
import disastergraph

TIME = lambda e: e["time_s"]          # noqa: E731
LENGTH = lambda e: e["length_m"]      # noqa: E731


def tiny(name):
    return disasterdata.load_tiny(name)


def edge(u, v, time, length=None, risk=0.0, modes=("walk", "car", "emergency", "disaster_response"), **kw):
    return dict({"from": u, "to": v, "time_s": time, "length_m": length if length is not None else time * 10, "risk": risk,
                 "modes": list(modes), "road_type": "road", "name": "", "bridge": False}, **kw)


def graph(edges, extra_nodes=()):
    """{辺ID: edge(...)} から graph を作る（ノードは辺の端と extra_nodes）"""
    nodes = {n: {"x_m": 0.0, "y_m": 0.0, "lat": None, "lon": None, "name": n} for e in edges.values() for n in (e["from"], e["to"])}
    for n in extra_nodes:
        nodes[n] = {"x_m": 0.0, "y_m": 0.0, "lat": None, "lon": None, "name": n}
    return disastergraph.make_graph(nodes, edges)


def random_graph(n, seed, p=0.25, parallel=0.1):
    """乱数の有向グラフ（並列辺あり）"""
    rng = random.Random(seed)
    edges, k = {}, 0
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < p:
                for _ in range(2 if rng.random() < parallel else 1):
                    k += 1
                    edges[f"x{k:04d}"] = edge(f"v{i}", f"v{j}", round(rng.uniform(1, 20), 1), risk=round(rng.uniform(0, 5), 1))
    return graph(edges, [f"v{i}" for i in range(n)])


def bellman_ford(g, source, weight=TIME):
    """テスト用：Dijkstra の期待値を別のアルゴリズムで計算する"""
    dist = {v: math.inf for v in g["nodes"]}
    dist[source] = 0.0
    for _ in range(len(dist)):
        for e in g["edges"].values():
            if dist[e["from"]] + weight(e) < dist[e["to"]]:
                dist[e["to"]] = dist[e["from"]] + weight(e)
    return dist


def reachable(g, source):
    """テスト用：到達できるノード（深さ優先）"""
    seen, stack = {source}, [source]
    while stack:
        u = stack.pop()
        for eid in g["out"][u]:
            v = g["edges"][eid]["to"]
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen
