"""E2：理論モデル（【教員提供コード】このファイルは編集しなくてよい）

  speedup(t_base, t_new) / efficiency(speedup, p)
  amdahl_speedup(f, p)            : S(P) = 1 / ((1 − f) + f / P)（f は並列化できる割合）
  work_span_bound(work, span, p)  : T_P ≥ max(T1 / P, T∞)（理想的な並列計算機。同期・通信・メモリの待ちは含まない）
  fit_power_law(ns, ts)           : log T = log a + p·log N の最小二乗で (a, p)。**測った範囲の近似で、Big-O の証明ではない**
  pareto_front(points, keys)      : keys（すべて小さいほどよい）で、ほかに支配されない点
  COMPLEXITY                      : 基本アルゴリズムの理論計算量の表（教材の実装の方式に合わせたもの）
  VIRTUAL_MACHINES                : 説明用の**仮想**の計算機（ピーク性能・帯域）。実在の製品の値ではない
"""

import math

COMPLEXITY = {
    # 名前: (最良, 平均, 最悪, 補助領域, 安定, その場（in-place）, 並列化の見通し)
    "bubble_sort": ("O(N)（早期終了あり）", "O(N²)", "O(N²)", "O(1)", "安定", "はい", "各パスが前のパスに依存。奇偶転置ソートは別のアルゴリズム"),
    "selection_sort": ("O(N²)", "O(N²)", "O(N²)", "O(1)", "不安定", "はい", "最小値の探索は Reduction（並列化できる）、外側のループは逐次"),
    "insertion_sort": ("O(N)", "O(N²)", "O(N²)", "O(1)", "安定", "はい", "挿入は直前までの結果に依存（逐次的）"),
    "merge_sort": ("O(N log N)", "O(N log N)", "O(N log N)", "O(N)＋再帰 O(log N)", "安定", "いいえ",
                   "2 つの部分は独立。逐次マージなら Span O(N)、並列マージなら O(log² N)"),
    "quick_sort": ("O(N log N)", "O(N log N)", "O(N²)", "O(log N)（小さい側を再帰）", "不安定", "はい",
                   "分割の後の 2 つは独立。分割は 1 段で O(N)。ピボットの偏りで負荷が不均衡"),
    "heap_sort": ("O(N log N)", "O(N log N)", "O(N log N)", "O(1)", "不安定", "はい",
                  "取り出しは逐次。ヒープ構築（下から）は O(N)。アクセスが飛び飛び"),
    "linear_search": ("O(1)", "O(N)", "O(N)", "O(1)", "-", "-", "比較は独立（データ並列）。最初の一致の早期終了は逐次の考え方"),
    "binary_search": ("O(1)", "O(log N)", "O(log N)", "O(1)", "-", "-", "1 つのクエリの中は逐次依存。クエリどうしは独立（Batch）"),
    "bfs": ("O(V+E)", "O(V+E)", "O(V+E)", "O(V)（visited・キュー）", "-", "-", "同じ段の frontier の頂点は並列に処理できる"),
    "dfs": ("O(V+E)", "O(V+E)", "O(V+E)", "O(V)〜O(E)（スタック。この実装では重複して積む）", "-", "-", "深さ方向の逐次依存が強い"),
}

VIRTUAL_MACHINES = {
    # 説明のための仮想の値（実在の製品の性能ではない）。単位：FLOP/s・byte/s
    "virtual-cpu": {"peak_flops": 5.0e11, "bandwidth": 5.0e10, "note": "仮想の値（説明用）"},
    "virtual-gpu": {"peak_flops": 1.0e13, "bandwidth": 5.0e11, "note": "仮想の値（説明用）"},
}


def speedup(t_base, t_new):
    if t_new is None or t_base is None or t_new <= 0:
        return None
    return t_base / t_new


def efficiency(s, p):
    if s is None or p <= 0:
        return None
    return s / p


def amdahl_speedup(f, p):
    if not 0.0 <= f <= 1.0 or p < 1:
        raise ValueError("0 ≤ f ≤ 1、P ≥ 1")
    return 1.0 / ((1.0 - f) + f / p)


def work_span_bound(work, span, p):
    if p < 1 or work < 0 or span < 0:
        raise ValueError("P ≥ 1、work・span ≥ 0")
    return max(work / p, span)


def parallelism(work, span):
    return math.inf if span == 0 else work / span


def fit_power_law(ns, ts):
    """T(N) ≈ a·N^p の (a, p, 決定係数 R²)。0 以下・None の値は除く。点が 2 未満なら None"""
    pts = [(math.log(n), math.log(t)) for n, t in zip(ns, ts) if n and t and n > 0 and t > 0]
    if len(pts) < 2:
        return None
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    if sxx == 0:
        return None
    p = sum((x - mx) * (y - my) for x, y in pts) / sxx
    a = math.exp(my - p * mx)
    ss_tot = sum((y - my) ** 2 for _, y in pts)
    ss_res = sum((y - (my + p * (x - mx))) ** 2 for x, y in pts)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
    return a, p, r2


def pareto_front(points, keys):
    """points（辞書のリスト）のうち、keys のすべてで「小さいほどよい」とみなして、ほかの点に支配されない点のリスト（元の順）"""
    def dominates(p, q):
        return all(p[k] <= q[k] for k in keys) and any(p[k] < q[k] for k in keys)
    valid = [p for p in points if all(p.get(k) is not None for k in keys)]
    return [p for p in valid if not any(dominates(q, p) for q in valid if q is not p)]


def comparison_bounds(n):
    """N 要素のソートの比較回数の目安：N(N−1)/2（単純なソートの最大）と log2(N!)（比較ソートの下限）"""
    lower = sum(math.log2(k) for k in range(2, n + 1))
    return {"n": n, "quadratic": n * (n - 1) // 2, "lower_bound_log2_factorial": lower}
