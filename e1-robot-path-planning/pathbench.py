"""E1：計測と比較の道具（【教員提供コード】このファイルは編集しなくてよい）

■ 計測  measure(func, *args, repeats=5, warmup=1, memory=False, **kwargs)
    同じ入力で func を warmup 回（記録しない）＋ repeats 回実行して、次を返す：
      wall_s（実経過時間 time.perf_counter）・cpu_s（このプロセスの CPU 時間 time.process_time）それぞれの
      median・p95・max・mean、最後の結果 result、（memory=True なら）tracemalloc のピーク peak_kib。
    ⚠ tracemalloc は「Python が確保したメモリ」だけを数え、計測中は処理が数倍遅くなる。**時間とメモリは別々の実行で測る**
      （memory=True のときは、時間を測る実行とは別に 1 回だけ実行してメモリを測る）。
    ⚠ 時間は PC・ほかに動いているプログラム・電源の設定で変わる。比べるときは同じ PC・同じ条件で、中央値と p95 を報告する。
■ 比較の基準  dfs_path(grid, start, goal, connectivity) … 深さ優先探索（最短とは限らない。比較用。教員提供）
■ 衝突判定の回数  CountingCollision(fn) … 呼ぶたびに calls を 1 増やす包み（RRT の比較で使う）
■ 集計  summarize(values)・table(rows, columns)・save_csv(rows, name)（results/ に保存）・percentile(values, q)
"""

import csv
import math
import time
import tracemalloc
from pathlib import Path

import pathenv

RESULTS = Path(__file__).resolve().parent / "results"


def percentile(values, q):
    """線形補間の分位点（q は 0〜100）。空なら None"""
    s = sorted(v for v in values if v is not None)
    if not s:
        return None
    k = (len(s) - 1) * q / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (k - lo)


def summarize(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return {"n": 0, "median": None, "p95": None, "max": None, "mean": None}
    return {"n": len(vals), "median": percentile(vals, 50), "p95": percentile(vals, 95), "max": max(vals),
            "mean": sum(vals) / len(vals)}


def measure(func, *args, repeats=5, warmup=1, memory=False, **kwargs):
    if repeats < 1:
        raise ValueError("repeats は 1 以上")
    for _ in range(warmup):
        func(*args, **kwargs)
    wall, cpu = [], []
    result = None
    for _ in range(repeats):
        w0, c0 = time.perf_counter(), time.process_time()
        result = func(*args, **kwargs)
        wall.append(time.perf_counter() - w0)
        cpu.append(time.process_time() - c0)
    out = {"wall_s": summarize(wall), "cpu_s": summarize(cpu), "result": result, "repeats": repeats}
    if memory:
        was = tracemalloc.is_tracing()
        if not was:
            tracemalloc.start()
        tracemalloc.reset_peak()
        base = tracemalloc.get_traced_memory()[0]
        func(*args, **kwargs)
        out["peak_kib"] = (tracemalloc.get_traced_memory()[1] - base) / 1024
        if not was:
            tracemalloc.stop()
    return out


def dfs_path(grid, start, goal, connectivity=4):
    """深さ優先探索（比較の基準。近傍は pathenv の固定の順序で、後に積んだものから取り出す）。最短とは限らない。
    スタックの各項目は (セル, 開始からそのセルまでのセルのタプル)。返す辞書の形は学生の bfs_path と同じ"""
    moves = pathenv.NEIGHBORS4 if connectivity == 4 else pathenv.NEIGHBORS8
    for cell in (start, goal):
        if not grid.is_free(cell):
            raise ValueError(f"開始・目標のセルが通れません: {cell}")
    seen = {start}
    stack = [(start, (start,))]
    expanded, max_frontier = 0, 1
    while stack:
        cell, route = stack.pop()
        if cell == goal:
            cost = sum(pathenv.SQRT2 if a[0] != b[0] and a[1] != b[1] else 1.0 for a, b in zip(route, route[1:]))
            return {"found": True, "path": list(route), "cost": cost, "steps": len(route) - 1, "expanded": expanded,
                    "generated": len(seen), "max_frontier": max_frontier}
        expanded += 1
        r, c = cell
        for dr, dc in moves:
            nxt = (r + dr, c + dc)
            if nxt in seen or not grid.is_free(nxt):
                continue
            if dr and dc and not (grid.is_free((r + dr, c)) and grid.is_free((r, c + dc))):
                continue
            seen.add(nxt)
            stack.append((nxt, route + (nxt,)))
        max_frontier = max(max_frontier, len(stack))
    return {"found": False, "path": None, "cost": math.inf, "steps": None, "expanded": expanded,
            "generated": len(seen), "max_frontier": max_frontier}


class CountingCollision:
    """衝突判定の関数を包んで、呼ばれた回数 calls を数える"""

    def __init__(self, fn):
        self.fn = fn
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self.fn(*args, **kwargs)


def _fmt(v):
    if isinstance(v, float):
        if math.isinf(v):
            return "inf"
        return f"{v:.4g}"
    return "-" if v is None else str(v)


def table(rows, columns=None):
    """行（辞書）のリストを、等幅の表の文字列にする"""
    if not rows:
        return "（行がありません）"
    columns = columns or list(rows[0])
    cells = [[str(c) for c in columns]] + [[_fmt(r.get(c)) for c in columns] for r in rows]
    widths = [max(len(row[i]) for row in cells) for i in range(len(columns))]
    lines = ["  ".join(v.ljust(w) for v, w in zip(row, widths)) for row in cells]
    lines.insert(1, "  ".join("-" * w for w in widths))
    return "\n".join(lines)


def save_csv(rows, name):
    """results/<name>.csv に保存してパスを返す（実験の記録。results/ は Git で管理しない設定）"""
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{name}.csv"
    columns = []
    for r in rows:
        columns += [k for k in r if k not in columns]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in rows:
            w.writerow({k: _fmt(v) if isinstance(v, float) else v for k, v in r.items()})
    return path
