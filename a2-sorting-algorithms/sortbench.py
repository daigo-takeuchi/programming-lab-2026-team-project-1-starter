"""A-2：ソートの性能評価（【教員提供コード】このファイルは編集しなくてよい）

  time_sort(sort_func, values, repeat=5, in_place=True)  : 実行時間を測る（下の「測定のルール」）。結果の辞書を返す
  count_operations(sort_func, values, in_place=True)     : 比較回数・書き込み回数を数える（時間は測らない）
  peak_memory(sort_func, values, in_place=True)          : tracemalloc で、ソート中に Python が確保したメモリのピーク
  check_size(name, n, allow_large=False)                 : アルゴリズムごとの安全な N の上限を確かめる
  python_list_sort(a) / python_sorted(values)            : Python 標準のソート（比較の対象。学生の関数の中では使わない）
  print_table(rows) / summarize(values)                  : 表の表示・統計の要約

■ 測定のルール（time_sort）
  - 毎回、測る前に入力のコピーを作る（コピーの時間は測らない）。同じ入力を、すべてのアルゴリズムに使う。
  - 測るのはソート関数の呼び出しだけ（関数の中で作る補助リストの時間は含まれる）。正しさの確認・print・グラフは測定の外。
  - time.perf_counter で repeat 回測り、中央値を代表値にする（最小・最大も返す）。最初の 1 回は測らずに実行する（ウォームアップ）。
  - RecursionError が出た場合は「測定値なし」とする（成功した測定として扱わない）。

■ 操作回数の定義（count_operations）
  - 比較回数：リストの要素どうしの比較（<, <=, >, >=, ==, !=）の回数。要素を「数える箱」に入れて自動で数える。
  - 書き込み回数：**ソートしているリスト a への代入**の回数（a[i] = x は 1 回、a[lo:hi] = 新しいリスト は その長さの回数）。
    一時変数への代入・補助リスト（merge が作る新しいリストなど）への追加は数えない。
    交換 a[i], a[j] = a[j], a[i] は書き込み 2 回（交換の回数 ＝ 書き込み回数 ÷ 2、交換だけで並べるアルゴリズムの場合）。
  - 数える処理の分だけ遅くなるので、操作回数の測定と時間の測定は別々に行う（数えながら測った時間は比べない）。

このファイルには、学生が実装するソートアルゴリズムは書いていない。
"""

import gc
import statistics
import time
import tracemalloc

try:
    import visual_style      # 表の表示（Notebook では HTML の表）。計算・測定には使わない
except ImportError:
    visual_style = None

# アルゴリズムごとの、自動で実行してよい N の上限（大きい N は allow_large=True を明示したときだけ）
QUADRATIC = {"bubble_sort", "selection_sort", "insertion_sort"}
SAFE_MAX_N = {"quadratic": 3_000, "other": 30_000}
LARGE_MAX_N = {"quadratic": 10_000, "other": 200_000}


def check_size(name, n, allow_large=False):
    """N が安全な上限を超えていれば ValueError（PC が長く止まらないように）"""
    group = "quadratic" if name in QUADRATIC else "other"
    limit = (LARGE_MAX_N if allow_large else SAFE_MAX_N)[group]
    if n > limit:
        hint = "allow_large=True を指定すると上限が上がります（時間がかかります）" if not allow_large else "これ以上は自動では実行しません"
        raise ValueError(f"{name} の N = {n:,} は上限 {limit:,} を超えています。{hint}")


def python_list_sort(a):
    """Python 標準の list.sort()（in-place、戻り値 None）。比較の対象として使う"""
    a.sort()


def python_sorted(values):
    """Python 標準の sorted()（新しいリストを返す。元のリストは変えない）。比較の対象として使う"""
    return sorted(values)


def _call(sort_func, data, in_place):
    returned = sort_func(data)
    return data if in_place else returned


def time_sort(sort_func, values, repeat=5, in_place=True, warmup=True):
    """sort_func の実行時間を測る

    戻り値：{"median", "min", "max", "times"（秒）, "correct", "error"}。
    RecursionError のときは median などが None で、error に理由が入る（測定値として扱わない）。
    """
    if repeat < 1:
        raise ValueError("repeat は 1 以上にしてください")
    expected = sorted(values)
    try:
        if warmup:
            _call(sort_func, list(values), in_place)
        times, correct = [], True
        for _ in range(repeat):
            data = list(values)                          # 入力のコピー（測定の外）
            gc_was_enabled = gc.isenabled()
            gc.disable()
            try:
                start = time.perf_counter()
                result = _call(sort_func, data, in_place)
                times.append(time.perf_counter() - start)
            finally:
                if gc_was_enabled:
                    gc.enable()
            correct = correct and result == expected      # 正しさの確認（測定の外）
    except RecursionError:
        return {"median": None, "min": None, "max": None, "times": [], "correct": False,
                "error": "RecursionError（再帰が深すぎる。測定値なし）"}
    return {"median": statistics.median(times), "min": min(times), "max": max(times), "times": times,
            "correct": correct, "error": None}


class _Counter:
    def __init__(self):
        self.comparisons = 0
        self.writes = 0


class CountedItem:
    """比較されるたびに数える箱（中身は value）。Record などの比較できる値も入れられる"""

    __slots__ = ("value", "_counter")

    def __init__(self, value, counter):
        self.value = value
        self._counter = counter

    def _other(self, other):
        self._counter.comparisons += 1
        return other.value if isinstance(other, CountedItem) else other

    def __lt__(self, other):
        return self.value < self._other(other)

    def __le__(self, other):
        return self.value <= self._other(other)

    def __gt__(self, other):
        return self.value > self._other(other)

    def __ge__(self, other):
        return self.value >= self._other(other)

    def __eq__(self, other):
        return self.value == self._other(other)

    def __ne__(self, other):
        return self.value != self._other(other)

    __hash__ = None

    def __repr__(self):
        return repr(self.value)


class TrackedList(list):
    """書き込み（a[i] = x、a[lo:hi] = ...）を数えるリスト。並べかえ用のメソッドは使えないようにしている"""

    def __init__(self, items, counter):
        super().__init__(items)
        self._counter = counter

    def __setitem__(self, index, value):
        if isinstance(index, slice):
            value = list(value)
            self._counter.writes += len(value)
        else:
            self._counter.writes += 1
        super().__setitem__(index, value)

    def _forbidden(self, *args, **kwargs):
        raise TypeError("この課題のソート関数の中では、list の sort・insert・pop・remove・append・extend などを使いません"
                        "（比較・交換・書き込みを自分で書く）")

    sort = insert = pop = remove = append = extend = reverse = clear = _forbidden
    __delitem__ = __iadd__ = _forbidden


def count_operations(sort_func, values, in_place=True):
    """比較回数と書き込み回数を数える（時間は測らない）

    戻り値：{"comparisons", "writes", "correct"}。out-of-place の関数（新しいリストを返す）は writes が 0 になる
    （書き込みは元のリストへの代入だけを数えるため）。
    """
    counter = _Counter()
    data = TrackedList([CountedItem(v, counter) for v in values], counter)
    result = _call(sort_func, data, in_place)
    plain = [x.value if isinstance(x, CountedItem) else x for x in result]
    return {"comparisons": counter.comparisons, "writes": counter.writes, "correct": plain == sorted(values)}


def peak_memory(sort_func, values, in_place=True):
    """tracemalloc で測った、ソート中に Python が確保したメモリのピーク[バイト]（入力のコピーは測る前に作る）

    プロセス全体のメモリ使用量ではない。再帰の呼び出し（スタック）に使う C のメモリなど、tracemalloc が追えないものは含まれない。
    """
    data = list(values)
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        base = tracemalloc.get_traced_memory()[0]
        _call(sort_func, data, in_place)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return max(0, peak - base)


def summarize(values):
    """数のリストの要約（平均・中央値・標本標準偏差・最小・最大）"""
    values = list(values)
    if not values:
        raise ValueError("値がありません")
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values),
            "stdev": statistics.stdev(values) if len(values) >= 2 else 0.0, "min": min(values), "max": max(values)}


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
