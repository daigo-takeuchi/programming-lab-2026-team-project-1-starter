"""テストで共通に使う入力（【教員提供コード】）"""

import random

import sortdata


def cases():
    """(名前, 入力) のリスト：境界・並び方・重複・負の数など"""
    rng = random.Random(2026)
    result = [("空", []), ("1 件", [42]), ("2 件（整列）", [1, 2]), ("2 件（逆）", [2, 1]), ("2 件（同じ）", [5, 5]),
              ("3 件", [3, 1, 2]), ("負の数", [3, -1, 0, -7, 12, -1, 5]), ("大小の混在", [10 ** 9, -10 ** 9, 0, 999, -1]),
              ("すべて同じ", [4] * 9)]
    result += [(name, sortdata.load_tiny(name)) for name in sortdata.TINY_NAMES]
    for kind in sortdata.KINDS:
        for n in (17, 64):
            result.append((f"{kind}-{n}", sortdata.make_values(n, kind, seed=n)))
    result += [(f"乱数-{i}", [rng.randint(-20, 20) for _ in range(rng.randint(0, 40))]) for i in range(20)]
    return result


def run_in_place(func, values):
    """values のコピーを func で並べ、(戻り値, 並べた後のリスト) を返す"""
    data = list(values)
    returned = func(data)
    return returned, data
