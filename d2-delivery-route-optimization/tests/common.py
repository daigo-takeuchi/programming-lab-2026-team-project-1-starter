"""テストで共通に使うデータ（【教員提供コード】）"""

import itertools
import math
import random

import routedata


def tiny(name):
    return routedata.load_tiny(name)


def euclid_matrix(points):
    """テスト用の距離行列（学生の build_cost_matrix を使わずに、期待値の計算だけに使う）"""
    return [[math.hypot(a[0] - b[0], a[1] - b[1]) for b in points] for a in points]


def tour_cost(route, cost, depot=0):
    """テスト用：期待値の計算だけに使う（学生の route_cost を使わない）"""
    seq = [depot] + list(route) + [depot]
    return sum(cost[a][b] for a, b in zip(seq, seq[1:]))


def optimum(cost, depot=0):
    """テスト用：小さい問題の最適値（期待値の計算だけに使う）"""
    customers = [i for i in range(len(cost)) if i != depot]
    return min((tour_cost(p, cost, depot) for p in itertools.permutations(customers)), default=tour_cost([], cost, depot))


def random_asymmetric(n, seed):
    rng = random.Random(seed)
    return [[0.0 if i == j else round(rng.uniform(1, 20), 1) for j in range(n)] for i in range(n)]


def random_graph(n, seed, p=0.3):
    rng = random.Random(seed)
    g = {i: [] for i in range(n)}
    for i in range(n):
        for j in range(n):
            if i != j and rng.random() < p:
                g[i].append((j, round(rng.uniform(1, 10), 1)))
    return g


def bellman_ford(graph, source):
    """テスト用：Dijkstra の期待値を、別のアルゴリズムで計算する"""
    nodes = set(graph) | {v for nbrs in graph.values() for v, _ in nbrs}
    dist = {v: math.inf for v in nodes}
    dist[source] = 0.0
    for _ in range(len(nodes)):
        for u, nbrs in graph.items():
            for v, w in nbrs:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
    return dist
