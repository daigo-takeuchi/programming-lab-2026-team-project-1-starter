"""E2：合成データの生成（【教員提供コード】このファイルは編集しなくてよい）

**外部のデータセットは使いません。**すべてこのファイルの関数で、乱数の seed を固定して作ります（同じ seed なら同じデータ）。
Python の list を返す関数は random.Random(seed) を使う（NumPy の版によらず同じ値）。NumPy の配列は np.random.default_rng(seed)。

サイズの区分（SIZES）：tiny（動作確認）・small（Run All の実験）・benchmark（研究用、明示して実行）・stress（任意。メモリの見積もりを確かめてから）

  配列     : random_ints・sorted_unique・reverse_sorted・nearly_sorted・many_duplicates・sort_inputs・records
  探索     : search_case（ソート済みの配列とクエリ。hit_rate の割合は存在する値）
  グラフ   : path_graph・star_graph・balanced_tree・grid_graph・random_graph（辺のリスト。無向）
  行列     : dense_matrix（list）・dense_np・sparse_dense（疎な行列を密な list で。random・banded・skewed）
  アクセス : access_indices（sequential・strided・random）
  その他   : small_image・kernel・particles・records_aos
  describe(): 生成の条件（記録用）
"""

import random

import numpy as np

SIZES = {
    "tiny": {"sort": 8, "search": 16, "graph": 10, "matrix": 4},
    "small": {"sort": 300, "search": 20_000, "graph": 400, "matrix": 48},
    "benchmark": {"sort": 3_000, "search": 1_000_000, "graph": 5_000, "matrix": 128},
    "stress": {"sort": 20_000, "search": 10_000_000, "graph": 50_000, "matrix": 512},
}


def _rng(seed):
    return random.Random(seed)


def random_ints(n, seed=0, lo=0, hi=None):
    hi = 10 * n if hi is None else hi
    r = _rng(seed)
    return [r.randint(lo, hi) for _ in range(n)]


def sorted_unique(n, seed=0, step_max=3):
    """狭義の昇順の整数（隣との差 1〜step_max）"""
    r = _rng(seed)
    out, x = [], r.randint(0, 5)
    for _ in range(n):
        out.append(x)
        x += r.randint(1, step_max)
    return out


def reverse_sorted(n, seed=0):
    return sorted(random_ints(n, seed), reverse=True)


def nearly_sorted(n, seed=0, swap_fraction=0.02):
    """昇順の配列の、ランダムな隣どうし（n·swap_fraction 組）を入れ替えたもの"""
    a = sorted(random_ints(n, seed))
    r = _rng(seed + 1)
    for _ in range(max(1, int(n * swap_fraction)) if n > 1 else 0):
        i = r.randrange(n - 1)
        a[i], a[i + 1] = a[i + 1], a[i]
    return a


def many_duplicates(n, seed=0, distinct=5):
    r = _rng(seed)
    return [r.randrange(distinct) for _ in range(n)]


def sort_inputs(n, seed=0):
    """ソートの実験の入力の種類（名前 → list）"""
    return {"random": random_ints(n, seed), "sorted": sorted(random_ints(n, seed)), "reverse": reverse_sorted(n, seed),
            "nearly_sorted": nearly_sorted(n, seed), "many_duplicates": many_duplicates(n, seed)}


def records(n, seed=0, keys=4):
    """(キー, 元の番号) の組。安定性の確認用（タプルの比較はキーが同じなら番号で決まるので、比べるのはキーだけにする）"""
    r = _rng(seed)
    return [(r.randrange(keys), i) for i in range(n)]


class Keyed:
    """キーだけで比べる値（安定性の確認用）。key が同じなら == も < も False/True はキーだけで決まる"""
    __slots__ = ("key", "tag")

    def __init__(self, key, tag):
        self.key, self.tag = key, tag

    def __lt__(self, other):
        return self.key < other.key

    def __gt__(self, other):
        return self.key > other.key

    def __le__(self, other):
        return self.key <= other.key

    def __ge__(self, other):
        return self.key >= other.key

    def __eq__(self, other):
        return isinstance(other, Keyed) and self.key == other.key

    def __hash__(self):
        return hash(self.key)

    def __repr__(self):
        return f"K({self.key},{self.tag})"


def keyed_records(n, seed=0, keys=4):
    return [Keyed(k, i) for k, i in records(n, seed, keys)]


def search_case(n, q, seed=0, hit_rate=0.5):
    """(ソート済みの配列, クエリのリスト)。クエリの約 hit_rate は配列にある値、残りは配列にない値"""
    a = sorted_unique(n, seed, step_max=3)
    r = _rng(seed + 7)
    present = set(a)
    queries = []
    for _ in range(q):
        if a and r.random() < hit_rate:
            queries.append(a[r.randrange(n)])
        else:
            x = r.randint(a[0] - 2 if a else 0, a[-1] + 2 if a else 10)
            while x in present:
                x += 1
            queries.append(x)
    return a, queries


# ---------------------------------------------------------------------- グラフ（無向の辺のリスト）
def path_graph(n):
    return n, [(i, i + 1) for i in range(n - 1)]


def star_graph(n):
    return n, [(0, i) for i in range(1, n)]


def balanced_tree(n, branching=2):
    return n, [((i - 1) // branching, i) for i in range(1, n)]


def grid_graph(rows, cols):
    edges = []
    for r in range(rows):
        for c in range(cols):
            v = r * cols + c
            if c + 1 < cols:
                edges.append((v, v + 1))
            if r + 1 < rows:
                edges.append((v, v + cols))
    return rows * cols, edges


def random_graph(n, m, seed=0):
    """頂点 n・異なる辺 m 本の無向グラフ（自己ループなし。m は最大の辺の数を超えない）"""
    m = min(m, n * (n - 1) // 2)
    r = _rng(seed)
    edges = set()
    while len(edges) < m:
        u, v = r.randrange(n), r.randrange(n)
        if u != v:
            edges.add((min(u, v), max(u, v)))
    return n, sorted(edges)


def graph_shapes(n, seed=0):
    side = max(2, int(round(n ** 0.5)))
    return {"path": path_graph(n), "star": star_graph(n), "tree": balanced_tree(n), "grid": grid_graph(side, side),
            "random": random_graph(n, 3 * n, seed)}


# ---------------------------------------------------------------------- 行列・疎行列
def dense_matrix(m, n, seed=0):
    r = _rng(seed)
    return [[round(r.uniform(-1, 1), 6) for _ in range(n)] for _ in range(m)]


def dense_np(shape, seed=0, dtype=np.float64):
    return np.random.default_rng(seed).standard_normal(shape).astype(dtype)


def sparse_dense(m, n, density, seed=0, pattern="random"):
    """疎な行列を密な list で返す（0 でない値の割合 ≈ density）。
    random：一様に散らばる ／ banded：対角線の近くだけ（規則的） ／ skewed：一部の行に非ゼロが集中（行ごとの偏り・負荷の不均衡）"""
    r = _rng(seed)
    M = [[0.0] * n for _ in range(m)]
    target = max(1, int(round(density * m * n)))
    if pattern == "banded":
        width = max(1, int(round(density * n / 2)))
        for i in range(m):
            for j in range(max(0, i - width), min(n, i + width + 1)):
                M[i][j] = round(r.uniform(0.1, 1.0), 6)
        return M
    placed = 0
    heavy = set(range(max(1, m // 10))) if pattern == "skewed" else set()
    while placed < target:
        i = r.choice(list(heavy)) if heavy and r.random() < 0.8 else r.randrange(m)
        j = r.randrange(n)
        if M[i][j] == 0.0:
            M[i][j] = round(r.uniform(0.1, 1.0), 6)
            placed += 1
    return M


def access_indices(n, pattern, seed=0, stride=16):
    """0..n−1 を 1 回ずつ使うアクセスの順序：sequential（0,1,2,…）・strided（stride おき）・random（乱数の順）"""
    if pattern == "sequential":
        return list(range(n))
    if pattern == "strided":
        return [j * stride + i for i in range(stride) for j in range((n - i + stride - 1) // stride)]
    if pattern == "random":
        idx = list(range(n))
        _rng(seed).shuffle(idx)
        return idx
    raise ValueError(f"未知のパターン: {pattern}")


def small_image(h, w, seed=0):
    r = _rng(seed)
    return [[round(r.uniform(0, 1), 6) for _ in range(w)] for _ in range(h)]


def kernel(k, kind="blur"):
    if kind == "blur":
        return [[1.0 / (k * k)] * k for _ in range(k)]
    if kind == "edge" and k == 3:
        return [[-1.0, -1.0, -1.0], [-1.0, 8.0, -1.0], [-1.0, -1.0, -1.0]]
    raise ValueError("kind は blur か edge（k=3）")


def particles(n, seed=0):
    """(x, y, 質量) のリスト"""
    r = _rng(seed)
    return [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0.5, 1.5)) for _ in range(n)]


def records_aos(n, seed=0):
    """Array of Structures：{"x", "y", "z", "mass"} の辞書のリスト"""
    r = _rng(seed)
    return [{"x": r.uniform(-1, 1), "y": r.uniform(-1, 1), "z": r.uniform(-1, 1), "mass": r.uniform(0.5, 1.5)} for _ in range(n)]


def describe():
    """生成の条件（記録用）"""
    return {"generator": "perfdata (E2 v1.0)", "python_random": "random.Random(seed)", "numpy_random": "np.random.default_rng(seed)",
            "sizes": SIZES, "external_data": "none"}
