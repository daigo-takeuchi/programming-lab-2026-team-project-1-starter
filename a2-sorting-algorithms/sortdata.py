"""A-2：ソートの入力データの生成と読み込み（【教員提供コード】このファイルは編集しなくてよい）

  make_values(n, kind, seed)        : 長さ n の整数のリスト（kind は下の KINDS）。同じ n・kind・seed なら毎回同じ
  ORDER_KINDS                       : 同じ値の集まり（多重集合）を、並べ方だけ変えて作る種類
  DUPLICATE_KINDS                   : 値の重複の多さを変える種類（並べ方の実験とは別に使う）
  inversions(values)                : 転倒数（i < j で values[i] > values[j] となる組の数）。並びの乱れの指標
  load_tiny(name) / TINY_NAMES      : data/tiny/ の小さなデータ（手で確かめられる大きさ）
  Record(key, tag) / make_records   : 安定性を確かめるためのレコード（大小はキーだけで比べる）

このファイルには、学生が実装するソートアルゴリズムは書いていない（それは Notebook の課題）。
データの並べ替えが必要な所（整列済みの列を作るなど）は、Python 標準の sorted() を使っている。
"""

import json
import random
from functools import total_ordering
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data" / "tiny"
TINY_NAMES = ["mini_7", "duplicates_12", "negatives_10", "reversed_8", "same_6"]

ORDER_KINDS = ["random", "sorted", "reversed", "nearly_sorted"]       # 同じ多重集合の並べかえ
DUPLICATE_KINDS = ["few_unique", "all_equal"]                         # 重複の多いデータ
EXTRA_KINDS = ["runs"]                                                # 発展：整列済みの区間がいくつかある
KINDS = ORDER_KINDS + DUPLICATE_KINDS + EXTRA_KINDS
NEARLY_SORTED_RATE = 0.05          # nearly_sorted：隣どうしの交換を n × 5% 回（転倒数は交換の回数以下）


def _check_n(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n は 0 以上の整数にしてください")


def base_values(n, seed=0):
    """並べ方の実験に共通の値の集まり：-5n 〜 5n の範囲から重複なしに n 個（順番はランダム）"""
    _check_n(n)
    rng = random.Random(seed)
    return rng.sample(range(-5 * n, 5 * n + 1), n) if n else []


def make_values(n, kind="random", seed=0, swap_rate=NEARLY_SORTED_RATE):
    """長さ n の整数のリストを作る（毎回新しいリストを返す）

    random        : base_values の順番のまま（ランダムな順）
    sorted        : base_values を昇順にしたもの（同じ値の集まり）
    reversed      : base_values を降順にしたもの
    nearly_sorted : 昇順の列に、ランダムな位置の「隣どうしの交換」を round(n × swap_rate) 回（最低 1 回）行ったもの
                    1 回の隣接交換で転倒数は 1 だけ変わるので、転倒数は交換の回数以下になる（inversions で確かめられる）
    few_unique    : 値の種類が少ない（max(1, n // 10) 種類）。並べ方の実験とは別の値の集まり
    all_equal     : すべての値が同じ（7）
    runs          : 昇順の区間が 4 つ（それぞれは整列済み、全体は未整列）
    """
    _check_n(n)
    if kind not in KINDS:
        raise ValueError(f"kind は {KINDS} のどれかにしてください")
    rng = random.Random(f"{seed}-{kind}")
    if kind in ORDER_KINDS:
        values = base_values(n, seed)
        if kind == "sorted":
            values = sorted(values)
        elif kind == "reversed":
            values = sorted(values, reverse=True)
        elif kind == "nearly_sorted":
            values = sorted(values)
            for _ in range(max(1, round(n * swap_rate)) if n >= 2 else 0):
                i = rng.randrange(n - 1)
                values[i], values[i + 1] = values[i + 1], values[i]
        return values
    if kind == "few_unique":
        k = max(1, n // 10)
        return [rng.randrange(k) for _ in range(n)]
    if kind == "all_equal":
        return [7] * n
    values = base_values(n, seed)                      # runs
    size = max(1, -(-n // 4))
    return [x for start in range(0, n, size) for x in sorted(values[start:start + size])]


def inversions(values):
    """転倒数：i < j かつ values[i] > values[j] となる組 (i, j) の数（Fenwick 木を使って O(N log N)）"""
    order = {v: i + 1 for i, v in enumerate(sorted(set(values)))}
    tree = [0] * (len(order) + 1)
    count = 0
    for seen, v in enumerate(values):
        r = order[v]
        le = 0                                           # これまでに出てきた、v 以下の値の個数
        i = r
        while i > 0:
            le += tree[i]
            i -= i & -i
        count += seen - le
        i = r
        while i < len(tree):
            tree[i] += 1
            i += i & -i
    return count


def load_tiny(name):
    """data/tiny/<name>.json の整数のリスト（新しいリストを返す）"""
    if name not in TINY_NAMES:
        raise ValueError(f"name は {TINY_NAMES} のどれかにしてください")
    return json.loads((DATA_DIR / f"{name}.json").read_text(encoding="utf-8"))["values"]


@total_ordering
class Record:
    """安定性を確かめるためのレコード。**大小は key だけで比べる**（tag は比べない）

    例：Record(80, "A") と Record(80, "C") は「同じ大きさ」。安定なソートなら、元の順番（A が先）を保つ。
    """

    __slots__ = ("key", "tag")

    def __init__(self, key, tag):
        self.key = key
        self.tag = tag

    def __eq__(self, other):
        return isinstance(other, Record) and self.key == other.key

    def __lt__(self, other):
        return self.key < other.key

    __hash__ = None

    def __repr__(self):
        return f"Record({self.key!r}, {self.tag!r})"


def make_records(n, n_keys=5, seed=0):
    """キーが n_keys 種類しかないレコードを n 個作る（tag は "r0", "r1", ... の元の順番）"""
    _check_n(n)
    rng = random.Random(f"{seed}-records")
    return [Record(rng.randrange(n_keys), f"r{i}") for i in range(n)]


SCORE_RECORDS = [("A", 80), ("B", 60), ("C", 80), ("D", 60), ("E", 90), ("F", 60)]


def score_records():
    """点数（key）と名前（tag）のレコード 6 件。80 点が A・C、60 点が B・D・F"""
    return [Record(score, name) for name, score in SCORE_RECORDS]
