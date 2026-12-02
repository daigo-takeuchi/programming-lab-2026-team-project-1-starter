"""テストで共通に使うもの（【教員提供コード】）。探索・衝突判定の完成したコードは入れない。

期待値は (1) 手計算、(2) 下の独立した確認（すべての辺を緩和しつづける Bellman–Ford 型の最短コスト・細かい間隔の距離の検査）で作る。
"""

import math

import pathenv
import pathgeometry

SQ2 = math.sqrt(2.0)


def moves_allowed(grid, a, b, connectivity):
    """a → b が 1 回の移動として許されるか（独立の確認：近傍の規則を別の書き方で表したもの）"""
    dr, dc = b[0] - a[0], b[1] - a[1]
    if (dr, dc) == (0, 0) or abs(dr) > 1 or abs(dc) > 1:
        return False
    if not (grid.is_free(a) and grid.is_free(b)):
        return False
    if dr != 0 and dc != 0:
        return connectivity == 8 and grid.is_free((a[0] + dr, a[1])) and grid.is_free((a[0], a[1] + dc))
    return True


def edge_cost(a, b):
    return SQ2 if a[0] != b[0] and a[1] != b[1] else 1.0


_CACHE = {}


def relaxed_costs(grid, start, connectivity, unit=False):
    """すべての辺の緩和を、値が変わらなくなるまでくり返す（遅いが単純で、探索の実装とは独立）。unit=True なら手数"""
    key = (grid.cells, start, connectivity, unit)
    if key not in _CACHE:
        _CACHE[key] = _relax(grid, start, connectivity, unit)
    return dict(_CACHE[key])


def _relax(grid, start, connectivity, unit):
    dist = {start: 0.0}
    changed = True
    cells = grid.free_cells()
    while changed:
        changed = False
        for a in cells:
            if a not in dist:
                continue
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    b = (a[0] + dr, a[1] + dc)
                    if moves_allowed(grid, a, b, connectivity):
                        nd = dist[a] + (1.0 if unit else edge_cost(a, b))
                        if nd < dist.get(b, math.inf) - 1e-12:
                            dist[b] = nd
                            changed = True
    return dist


def path_is_valid(grid, path, start, goal, connectivity):
    return (bool(path) and path[0] == start and path[-1] == goal
            and all(moves_allowed(grid, a, b, connectivity) for a, b in zip(path, path[1:])))


def path_cost(path):
    return sum(edge_cost(a, b) for a, b in zip(path, path[1:]))


def sampled_segment_clearance(p, q, boxes, bounds, n=4000):
    """線分の上に n + 1 点を取って、余裕の最小値（細かい間隔の検査。正確な値の近似）"""
    best = math.inf
    for k in range(n + 1):
        t = k / n
        pt = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        best = min(best, pathgeometry.clearance(pt, boxes, bounds))
    return best


class ScriptedRNG:
    """決められた値を順に返す乱数の代わり（RRT の乱数の呼び出しの順序を確かめる）。calls に (関数名, 引数) を記録する"""

    def __init__(self, randoms, uniforms):
        self.randoms, self.uniforms = list(randoms), list(uniforms)
        self.calls = []

    def random(self):
        self.calls.append(("random",))
        return self.randoms.pop(0) if self.randoms else 0.0

    def uniform(self, a, b):
        self.calls.append(("uniform", a, b))
        return self.uniforms.pop(0) if self.uniforms else a


def close(a, b, tol=1e-9):
    if a is None or b is None:
        return a is b
    if math.isinf(a) or math.isinf(b):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(b))


def grid(rows, resolution=1.0):
    return pathenv.parse_rows(rows, resolution)
