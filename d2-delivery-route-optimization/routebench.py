"""D2：正しさの確認・性能の測定・集計（【教員提供コード】このファイルは編集しなくてよい）

  route_problems(route, n, depot=0, customers=None) : ルートの問題点のリスト（なければ []）。速度を比べる前に必ず確かめる
  path_problems(path, graph, source, target)        : 道路上の経路（ノードの列）の問題点（存在しない辺・逆走など）
  path_length(path, graph)                          : 経路の辺の重みの合計（存在しない辺があれば ValueError）
  cost_matrix_from_graph(graph, stops, dijkstra)    : 学生の dijkstra を使って、配送地点の間のコスト行列を作る（到達不能は math.inf）
  gap_percent(value, best)                          : 最適値（または最良既知値）との差 [%]。best が 0 なら None
  improvement_percent(before, after)                : 改善率 [%] = (before − after) / before × 100。before が 0 なら None
  timed(func, *args, repeat=5)                      : 実行時間の中央値 [s] と結果（入力のコピー・生成は含めない）
  guard_brute_force(n, limit=8)                     : 全探索を大きな N で起動しないための確認
  quantile(values, q) / print_table(rows)

このファイルには、学生が実装する距離・ルート評価・探索の処理は書いていない（学生の関数は引数で受け取る）。
"""

import math
import statistics
import time

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

BRUTE_FORCE_LIMIT = 8      # 全探索の配送先の数の上限（8! = 40,320 通り）


def route_problems(route, n, depot=0, customers=None):
    """route が「配送先 customers（省略時は depot 以外の 0..n−1）をちょうど 1 回ずつ訪問する」か。問題点の日本語のリスト"""
    customers = [i for i in range(n) if i != depot] if customers is None else list(customers)
    problems = []
    if not isinstance(route, (list, tuple)):
        return [f"ルートがリストではありません（{type(route).__name__}）"]
    if depot in route:
        problems.append("拠点がルートの途中に入っています（拠点はルートに含めない約束）")
    unknown = [x for x in route if x not in customers and x != depot]
    if unknown:
        problems.append(f"配送先ではない地点があります: {unknown[:5]}")
    dup = sorted({x for x in route if route.count(x) > 1}, key=str)
    if dup:
        problems.append(f"同じ配送先を 2 回以上訪問しています: {dup[:5]}")
    missing = [c for c in customers if c not in route]
    if missing:
        problems.append(f"訪問していない配送先があります: {missing[:5]}")
    return problems


def path_problems(path, graph, source, target):
    """道路上の経路（ノードの列）が source から target まで、存在する辺だけでつながっているか"""
    if path is None:
        return ["経路がありません（None）"]
    if not path or path[0] != source or path[-1] != target:
        return [f"経路の始点・終点が違います（{source} → {target} のはず）"]
    bad = [(a, b) for a, b in zip(path, path[1:]) if all(v != b for v, _ in graph.get(a, ()))]
    return [f"存在しない辺（逆走・通行止め・壁など）を通っています: {bad[:3]}"] if bad else []


def path_length(path, graph):
    total = 0.0
    for a, b in zip(path, path[1:]):
        ws = [w for v, w in graph.get(a, ()) if v == b]
        if not ws:
            raise ValueError(f"辺 {a} → {b} はありません")
        total += min(ws)
    return total


def cost_matrix_from_graph(graph, stops, dijkstra):
    """stops（グラフのノードのリスト、0 番目が拠点）の間のコスト行列。dijkstra は学生の関数 dijkstra(graph, source) → (dist, pred)"""
    matrix = []
    for s in stops:
        dist, _pred = dijkstra(graph, s)
        matrix.append([0.0 if s == t else dist.get(t, math.inf) for t in stops])
    return matrix


def gap_percent(value, best):
    if value is None or best is None or best == 0 or math.isinf(best):
        return None
    return (value - best) / best * 100


def improvement_percent(before, after):
    if before is None or after is None or before == 0 or math.isinf(before):
        return None
    return (before - after) / before * 100


def timed(func, *args, repeat=5, prepare=None):
    """func(*args) を repeat 回実行し、(実行時間の中央値 [s], すべての時間のリスト, 最後の結果) を返す

    prepare を渡すと、毎回 prepare() の戻り値（引数のタプル）を**時間の外で**作って使う（入力を壊す関数の測定用）。
    """
    times, result = [], None
    for _ in range(repeat):
        a = prepare() if prepare is not None else args
        start = time.perf_counter()
        result = func(*a)
        times.append(time.perf_counter() - start)
    return statistics.median(times), times, result


def guard_brute_force(n, limit=BRUTE_FORCE_LIMIT):
    if n > limit:
        raise ValueError(f"配送先 {n} 件は全探索の上限 {limit} 件を超えます（{n}! 通りは多すぎる）")


def quantile(values, q):
    """線形補間の分位点（0 ≤ q ≤ 1）"""
    xs = sorted(values)
    if not xs:
        return None
    pos = (len(xs) - 1) * q
    lo, hi = math.floor(pos), math.ceil(pos)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def _fmt(v):
    if isinstance(v, float):
        if math.isinf(v):
            return "inf"
        return f"{v:,.4f}" if abs(v) < 1e6 else f"{v:,.0f}"
    return "-" if v is None else str(v)


def print_table(rows, columns=None):
    """辞書のリストを表にして表示する"""
    if not rows:
        print("（結果がありません）")
        return
    columns = columns or list(rows[0])
    cells = [[_fmt(r.get(c)) for c in columns] for r in rows]
    if visual_style is not None:      # 値の書式（_fmt）は同じ。全角の幅をそろえ、Notebook では HTML の表にする
        visual_style.show_table([str(c) for c in columns], cells)
        return
    widths = [max(len(str(c)), *(len(x[i]) for x in cells)) for i, c in enumerate(columns)]
    print("  ".join(str(c).rjust(w) for c, w in zip(columns, widths)))
    print("  ".join("-" * w for w in widths))
    for x in cells:
        print("  ".join(v.rjust(w) for v, w in zip(x, widths)))
