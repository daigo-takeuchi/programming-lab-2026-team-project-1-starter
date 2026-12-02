"""テストで共通に使うもの（【教員提供コード】）。課題の完成したコードは入れない。

期待値は (1) 手計算、(2) 課題とは別の単純な方法（list・collections.deque・bisect・sorted・NumPy などの標準の機能）、
(3) 仕様の手順で数えた回数（教材の作成時に手計算と照合した値）で作る。
"""

import copy
import unittest

from tests.notebook_tasks import student  # noqa: F401  （各テストから使う）


class E2TestCase(unittest.TestCase):
    def call_unchanged(self, func, *args):
        """func(*args) を実行し、引数が変更されていないことも確かめて結果を返す"""
        before = copy.deepcopy(args)
        result = func(*args)
        self.assertEqual(args, before, "関数の中で引数（元のデータ）が書き換えられています")
        return result

    def assertClose(self, a, b, rtol=1e-9, atol=1e-12, msg=None):
        import perfcheck
        self.assertTrue(perfcheck.close(a, b, rtol, atol), msg or f"{a!r} と {b!r} が誤差の範囲で一致しません")


def inversions(a):
    """転倒数（i < j で a[i] > a[j] の組の数）。O(N²) の単純な数え方（バブル・挿入ソートの交換・ずらしの回数と等しい）"""
    return sum(1 for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] > a[j])
