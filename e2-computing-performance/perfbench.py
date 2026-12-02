"""E2：時間の計測・統計・記録（【教員提供コード】このファイルは編集しなくてよい）

■ 計測の約束
  - 経過時間（wall-clock）は time.perf_counter_ns、CPU 時間は time.process_time_ns（プロセスの全スレッドの合計。
    マルチスレッドの BLAS では wall より大きくなることがある）。
  - 最初の warmup 回は捨てる（初回の初期化・キャッシュ・JIT・GPU のコンテキストの作成）。初回だけの時間は cold_start として別に記録する。
  - 1 回が短すぎる処理（既定 0.2 ms 未満）は、1 回の測定で number 回まとめて実行し、1 回あたりに直す（タイマーの分解能と呼び出しの手間の影響を減らす）。
  - setup() は毎回の測定の前に呼び、その時間は含めない（ソートのように入力を書き換える処理では、毎回新しいコピーを作る）。
  - GPU のような**非同期**の計算では sync() を呼んでから時計を止める（呼ばないと「計算を頼んだ時間」しか測れない）。
  - 統計：中央値（代表値）・平均・標準偏差・IQR・p95・最小・最大・試行の数。**試行が少ない p95 は不安定**（n < 20 では参考値）。
  - 外れ値を勝手に除かない。

  measure(func, repeats=7, warmup=1, setup=None, sync=None, number=None) → dict
  gpu_time(func, repeats, warmup, torch_module) → CUDA Event による GPU の実行時間（GPU がなければ None）
  Recorder(run_id, folder) : 結果の行をためて CSV・JSON に保存する（大きな配列は保存しない）
"""

import csv
import json
import math
import statistics
import time
from pathlib import Path

MIN_SAMPLE_S = 2e-4


def stats(samples):
    """秒のリストの統計（median・mean・std・iqr・p95・min・max・n）"""
    s = sorted(samples)
    n = len(s)
    if n == 0:
        raise ValueError("試行が 0 回")

    def q(p):                       # 線形補間の分位点
        if n == 1:
            return s[0]
        x = p * (n - 1)
        lo = math.floor(x)
        hi = min(lo + 1, n - 1)
        return s[lo] + (s[hi] - s[lo]) * (x - lo)
    return {"median": statistics.median(s), "mean": statistics.fmean(s), "std": statistics.stdev(s) if n > 1 else 0.0,
            "iqr": q(0.75) - q(0.25), "p95": q(0.95), "min": s[0], "max": s[-1], "n": n}


def _call(func, arg, has_setup):
    return func(arg) if has_setup else func()


def measure(func, repeats=7, warmup=1, setup=None, sync=None, number=None, min_sample_s=MIN_SAMPLE_S):
    """func の時間を測る。setup があれば func(setup()) を、なければ func() を測る。

    返り値：wall（秒の統計）・cpu（秒の統計）・number（1 回の測定でまとめて実行した回数）・cold_start（最初の 1 回の秒）・result（最後の結果）
    """
    if repeats < 1 or warmup < 0:
        raise ValueError("repeats は 1 以上、warmup は 0 以上")
    has_setup = setup is not None

    def once(k):
        args = [setup() if has_setup else None for _ in range(k)]
        c0, t0 = time.process_time_ns(), time.perf_counter_ns()
        result = None
        for a in args:
            result = _call(func, a, has_setup)
        if sync is not None:
            sync()
        t1, c1 = time.perf_counter_ns(), time.process_time_ns()
        return (t1 - t0) / 1e9 / k, (c1 - c0) / 1e9 / k, result

    cold, _, result = once(1)
    for _ in range(max(warmup - 1, 0)):
        once(1)
    if number is None:
        number = 1
        while True:
            w, _, _ = once(number)
            if w * number >= min_sample_s or number >= 10 ** 6:
                break
            number = min(10 ** 6, max(number * 2, int(min_sample_s / max(w, 1e-9)) + 1))
    walls, cpus = [], []
    for _ in range(repeats):
        w, c, result = once(number)
        walls.append(w)
        cpus.append(c)
    return {"wall": stats(walls), "cpu": stats(cpus), "number": number, "cold_start": cold, "result": result}


def gpu_time(func, repeats=7, warmup=2, torch_module=None):
    """CUDA Event で GPU の実行時間 [秒] を測る（記録の範囲は func() の中で GPU に出した処理だけ。転送を含めるかは func の書き方による）。
    GPU が使えなければ None。各試行で end.synchronize() してから時間を読む"""
    torch = torch_module
    if torch is None:
        try:
            import torch                    # noqa: F811
        except ImportError:
            return None
    if not torch.cuda.is_available():
        return None
    for _ in range(warmup):
        func()
    torch.cuda.synchronize()
    samples = []
    for _ in range(repeats):
        start, end = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        start.record()
        func()
        end.record()
        end.synchronize()
        samples.append(start.elapsed_time(end) / 1000.0)
    return stats(samples)


def fmt_seconds(x):
    if x is None:
        return "-"
    if isinstance(x, str):
        return x
    for unit, scale in (("s", 1.0), ("ms", 1e-3), ("µs", 1e-6)):
        if abs(x) >= scale:
            return f"{x / scale:.3g} {unit}"
    return f"{x / 1e-9:.3g} ns"


def table(rows, columns=None):
    """辞書のリストを文字の表にする（_s で終わる列は秒として整形。_per_s で終わる列（GB_per_s など）は数値のまま）。
    columns を省くと、全部の行の列（記録用の run_id・experiment を除く）を表示する。matplotlib がなくても結果を読めるように使う"""
    if not rows:
        return "(結果なし)"
    if columns is None:
        columns = []
        for r in rows:
            columns += [k for k in r if k not in columns and k not in ("run_id", "experiment")]

    def cell(r, k):
        v = r.get(k)
        if k.endswith("_s") and not k.endswith("_per_s"):
            return fmt_seconds(v)
        if isinstance(v, bool) or v is None:
            return "-" if v is None else str(v)
        if isinstance(v, float):
            return f"{v:.4g}"
        if isinstance(v, int):
            return f"{v:,}"
        return str(v)
    body = [[cell(r, k) for k in columns] for r in rows]
    widths = [max(len(str(c)), *(len(b[i]) for b in body)) for i, c in enumerate(columns)]
    lines = ["  ".join(str(c).rjust(w) for c, w in zip(columns, widths)), "  ".join("-" * w for w in widths)]
    lines += ["  ".join(c.rjust(w) for c, w in zip(b, widths)) for b in body]
    return "\n".join(lines)


class Recorder:
    """実験の結果（集計した値だけ）をためて保存する。保存先：<folder>/<run_id>/"""

    def __init__(self, run_id, folder="results"):
        self.run_id = run_id
        self.folder = Path(folder) / run_id
        self.rows = {}

    def add(self, name, row, kind="benchmark"):
        """kind="benchmark"（時間）または "memory"（メモリ）。リスト・辞書の列は保存しない"""
        row = {k: v for k, v in row.items() if not isinstance(v, (list, tuple, dict))}
        row = {"run_id": self.run_id, "experiment": name, **row}
        self.rows.setdefault(kind, []).append(row)
        return row

    def save(self, environment=None, config=None):
        """benchmark_results.csv・memory_results.csv・environment.json・experiment_config.json を書く。書いたファイルのリスト"""
        self.folder.mkdir(parents=True, exist_ok=True)
        written = []
        for kind, filename in (("benchmark", "benchmark_results.csv"), ("memory", "memory_results.csv")):
            rows = self.rows.get(kind, [])
            if not rows:
                continue
            keys = []
            for r in rows:
                keys += [k for k in r if k not in keys]
            path = self.folder / filename
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=keys)
                w.writeheader()
                w.writerows(rows)
            written.append(path)
        for name, obj in (("environment.json", environment), ("experiment_config.json", config)):
            if obj is not None:
                path = self.folder / name
                path.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
                written.append(path)
        return written
