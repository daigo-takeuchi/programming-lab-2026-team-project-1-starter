"""F-3：マッチングの評価・ベースライン・時間の測定（【教員提供コード】このファイルは編集しなくてよい）

  random_matching(prefs_a, prefs_b, seed)  : ベースライン（相互に受け入れ可能な組を乱数の順に並べ、両方が空いていれば成立）
  rank_index(prefs)                        : {id: {候補: 順位（0 が第 1 希望）}}
  blocking_pairs(matching, prefs_a, prefs_b): Blocking pair のリスト
  matching_metrics(matching, prefs_a, prefs_b, scores=None) : 成立数・成立率・希望順位・Blocking pair などの評価
  check_one_to_one(matching, prefs_a, prefs_b) : 一対一・受け入れ可能性の問題点のリスト
  timed(func, *args, repeat=3) / print_table(rows) / summarize(values) / quantile(values, q)
  check_size(n, allow_large=False)         : 全ペアのスコアを計算する実験の安全な人数の上限

■ 用語（この課題で統一）
  prefs_a = {a の ID: [受け入れ可能な b の ID を好きな順に]}（prefs_b も同様）。リストにない相手は「受け入れない」。
  matching = {a の ID: b の ID}（成立した組だけ。未成立の人は含めない）。
  相互に受け入れ可能 = b が prefs_a[a] にあり、かつ a が prefs_b[b] にある。
  Blocking pair (a, b)：相互に受け入れ可能で、今は組になっておらず、a は b を今の相手より好み（a が未成立なら常に好む）、
                       b も a を今の相手より好む（b が未成立なら常に好む）。1 つもなければ「安定」。
  成立率：成立した人数 ÷ 全参加者数（両側の合計）を全体の成立率とし、片側の成立率（成立した a の数 ÷ a の数）と区別する。
  希望順位：成立した人について、相手が自分のリストの何番目か（1 が第 1 希望）。未成立の人は平均に含めず、未成立の数を別に示す。

このファイルには、学生が実装する適合性・希望順位・Greedy・Gale–Shapley の処理は書いていない。
"""

import random
import statistics
import time

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

SAFE_MAX_PER_SIDE = 300
LARGE_MAX_PER_SIDE = 1_000


def check_size(n_per_side, allow_large=False):
    """片側の人数の上限（全ペアのスコア n² を計算するので、大きすぎると時間とメモリがかかる）"""
    limit = LARGE_MAX_PER_SIDE if allow_large else SAFE_MAX_PER_SIDE
    if n_per_side > limit:
        raise ValueError(f"片側 {n_per_side:,} 人は上限 {limit:,} を超えています（allow_large=True で上限 {LARGE_MAX_PER_SIDE:,}）")


def rank_index(prefs):
    return {pid: {c: r for r, c in enumerate(lst)} for pid, lst in prefs.items()}


def mutually_acceptable(a, b, prefs_a, prefs_b):
    return b in prefs_a.get(a, ()) and a in prefs_b.get(b, ())


def random_matching(prefs_a, prefs_b, seed=0):
    """ベースライン：相互に受け入れ可能な組をすべて列挙し、乱数で並べ替えて先頭から「2 人とも空いていれば成立」"""
    pairs = sorted((a, b) for a in prefs_a for b in prefs_a[a] if mutually_acceptable(a, b, prefs_a, prefs_b))
    random.Random(seed).shuffle(pairs)
    used_b, matching = set(), {}
    for a, b in pairs:
        if a not in matching and b not in used_b:
            matching[a] = b
            used_b.add(b)
    return matching


def check_one_to_one(matching, prefs_a, prefs_b):
    """matching の問題点（一対一でない・存在しない ID・相互に受け入れ可能でない組）のリスト"""
    problems = []
    if not isinstance(matching, dict):
        return ["matching は {a: b} の辞書"]
    bs = list(matching.values())
    if len(set(bs)) != len(bs):
        problems.append("同じ b が 2 人以上の a とマッチングしています")
    for a, b in matching.items():
        if a not in prefs_a or b not in prefs_b:
            problems.append(f"存在しない ID の組です: {a}–{b}")
        elif not mutually_acceptable(a, b, prefs_a, prefs_b):
            problems.append(f"相互に受け入れ可能でない組です: {a}–{b}")
    return problems


def blocking_pairs(matching, prefs_a, prefs_b):
    """Blocking pair (a, b) のリスト（a・b の ID の昇順）"""
    ra, rb = rank_index(prefs_a), rank_index(prefs_b)
    partner_of_b = {b: a for a, b in matching.items()}
    result = []
    for a in sorted(prefs_a):
        current = matching.get(a)
        for b in prefs_a[a]:
            if b == current:
                break                                   # これより下の候補は今の相手より好まない
            if a not in rb.get(b, {}):
                continue
            other = partner_of_b.get(b)
            if other is None or rb[b][a] < rb[b][other]:
                result.append((a, b))
    return result


def matching_metrics(matching, prefs_a, prefs_b, scores=None):
    """評価の辞書。scores = {(評価する人, 相手): 適合性} があれば、成立した組の平均適合性と双方の差も求める"""
    ra, rb = rank_index(prefs_a), rank_index(prefs_b)
    n_a, n_b = len(prefs_a), len(prefs_b)
    pairs = len(matching)
    rank_a = [ra[a][b] + 1 for a, b in matching.items()]
    rank_b = [rb[b][a] + 1 for a, b in matching.items()]
    out = {"n_a": n_a, "n_b": n_b, "pairs": pairs,
           "match_rate_all": (2 * pairs / (n_a + n_b)) if n_a + n_b else 0.0,
           "match_rate_a": pairs / n_a if n_a else 0.0, "match_rate_b": pairs / n_b if n_b else 0.0,
           "unmatched_a": n_a - pairs, "unmatched_b": n_b - pairs,
           "mean_rank_a": statistics.mean(rank_a) if rank_a else None,
           "mean_rank_b": statistics.mean(rank_b) if rank_b else None,
           "blocking_pairs": len(blocking_pairs(matching, prefs_a, prefs_b))}
    if scores is not None:
        sa = [scores[(a, b)] for a, b in matching.items()]
        sb = [scores[(b, a)] for a, b in matching.items()]
        out["mean_score_a"] = statistics.mean(sa) if sa else None
        out["mean_score_b"] = statistics.mean(sb) if sb else None
        out["mean_score_gap"] = statistics.mean(abs(x - y) for x, y in zip(sa, sb)) if sa else None
    return out


def timed(func, *args, repeat=3, **kwargs):
    """func(*args) を repeat 回実行し、(最後の結果, 実行時間の中央値[秒])。とても短い処理では時計の読み取りの影響に注意"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上")
    times, result = [], None
    for _ in range(repeat):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        times.append(time.perf_counter() - start)
    return result, statistics.median(times)


def quantile(values, q):
    """値のリストの q 分位点（0 ≤ q ≤ 1。statistics.quantiles の inclusive 方式と同じ線形補間）"""
    values = sorted(values)
    if not values:
        raise ValueError("値がありません")
    if not 0 <= q <= 1:
        raise ValueError("q は 0〜1")
    pos = (len(values) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def summarize(values):
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "p10": quantile(values, 0.1), "p90": quantile(values, 0.9), "min": min(values), "max": max(values)}


def print_table(rows, columns=None):
    """dict のリストを表として表示する（小数は 4 桁、None は -）"""
    if not rows:
        print("（結果がありません）")
        return
    columns = list(columns or rows[0].keys())

    def fmt(v):
        if isinstance(v, bool):
            return str(v)
        if isinstance(v, float):
            return f"{v:.4f}"
        if isinstance(v, int):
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
