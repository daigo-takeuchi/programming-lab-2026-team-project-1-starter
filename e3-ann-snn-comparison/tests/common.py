"""テストで共通に使うもの（【教員提供コード】）。課題の完成したコードは入れない。

期待値は (1) 手計算、(2) 課題とは別の単純な方法（標準の機能・集合・総当たり・NumPy など）、(3) 仕様の式から直接求めた値で作る。
"""

import copy
import unittest

from tests.notebook_tasks import student  # noqa: F401  （各テストから使う）


class E3TestCase(unittest.TestCase):
    def call_unchanged(self, func, *args):
        """func(*args) を実行し、引数が変更されていないことも確かめて結果を返す"""
        before = copy.deepcopy(args)
        result = func(*args)
        self.assertEqual(args, before, "関数の中で引数（元のデータ）が書き換えられています")
        return result

    def assertClose(self, a, b, rtol=1e-9, atol=1e-12, msg=None):
        import snncheck
        self.assertTrue(snncheck.close(a, b, rtol, atol), msg or f"{a!r} と {b!r} が誤差の範囲で一致しません")


P_UNIT = {"dt": 1.0, "tau": 2.0, "v_rest": 0.0, "v_reset": 0.0, "v_th": 1.0, "R": 1.0}
