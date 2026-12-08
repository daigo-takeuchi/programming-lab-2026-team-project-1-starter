"""C-2：実行時間の測定と表の表示（【教員提供コード】このファイルは編集しなくてよい）

  timed(func, *args, repeat=5)   : func(*args) を repeat 回実行し、(最後の結果, 時間の中央値[秒]) を返す
  timed_with_setup(setup, func)  : 毎回 setup() で準備したデータに func を実行し、func の時間だけの中央値を返す（準備の時間を含めない）
  print_table(rows, columns)     : dict のリストを表にして表示する
  summarize(values)              : 平均・中央値・標準偏差・最小・最大・四分位範囲
  MAX_BENCH_NODES                : この教材で自動実行してよいノード数の上限

測定のルール:
  - 測りたい処理（探索など）だけを測る。グラフの生成・表示・print の時間は含めない。
  - 複数回測って中央値を使う。PC・Python のバージョン・測定日を記録する。
  - 結果が正しいことを確かめてから、速さを比べる。
"""

import statistics
import time

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

MAX_BENCH_NODES = 20_000


def timed(func, *args, repeat=5, **kwargs):
    """func(*args) を repeat 回実行して、(最後の結果, 実行時間の中央値[秒]) を返す"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    times, result = [], None
    for _ in range(repeat):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        times.append(time.perf_counter() - start)
    return result, statistics.median(times)


def timed_with_setup(setup, func, repeat=5):
    """毎回 data = setup() を作ってから func(data) の時間だけを測り、中央値[秒] を返す（setup の時間は含めない）"""
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    times = []
    for _ in range(repeat):
        data = setup()
        start = time.perf_counter()
        func(data)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def check_size(n_nodes, limit=MAX_BENCH_NODES):
    """大きすぎるグラフでの実験を止める（limit を変えるときは PC のメモリに注意）"""
    if n_nodes > limit:
        raise ValueError(f"ノード数 {n_nodes:,} は上限 {limit:,} を超えています。上限を上げる場合は limit を指定してください。")


def summarize(values):
    """数のリストの要約（平均・中央値・標準偏差・最小・最大・四分位範囲）。標準偏差は 2 個以上のとき"""
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    q = statistics.quantiles(values, n=4, method="inclusive") if len(values) >= 2 else [values[0]] * 3
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "stdev": statistics.stdev(values) if len(values) >= 2 else 0.0,
            "min": min(values), "max": max(values), "iqr": q[2] - q[0]}


def print_table(rows, columns=None):
    """dict のリストを表として表示する（小数は 4 桁）"""
    if not rows:
        print("（結果がありません）")
        return
    columns = list(columns or rows[0].keys())

    def fmt(v):
        if isinstance(v, float):
            return f"{v:.4f}"
        if isinstance(v, int) and not isinstance(v, bool):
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
