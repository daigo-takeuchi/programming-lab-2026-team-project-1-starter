"""Stage 2（全員必須）：Reduction・行列積・演算量とデータ量の見積もり・Roofline"""

import math
import random
import unittest

import numpy as np

import perfdata
from tests.common import E2TestCase, student


class TestReduce(E2TestCase):
    def test_sequential(self):
        self.assertEqual(self.call_unchanged(student.sequential_reduce, [1.0, 2.0, 3.0, 4.0]), (10.0, 3))
        empty = student.sequential_reduce([])
        self.assertEqual(empty, (0.0, 0))
        self.assertIs(type(empty[0]), float, "空のときの total は 0.0（float）。仕様は (0.0, 0)")
        self.assertEqual(student.sequential_reduce([2.5]), (2.5, 0))
        self.assertEqual(student.sequential_reduce(np.array([1, 2, 3])), (6, 2))

    def test_sequential_order(self):
        # 先頭から順に足す（float の丸めで順序が分かる値）
        xs = [1e16, 1.0, -1e16, 1.0]
        self.assertEqual(student.sequential_reduce(xs), ((((1e16 + 1.0) + -1e16) + 1.0), 3))

    def test_tree(self):
        self.assertEqual(self.call_unchanged(student.tree_reduce, [1, 2, 3, 4, 5]), (15, 4, 3))
        self.assertEqual(student.tree_reduce(list(range(8))), (28, 7, 3))
        self.assertEqual(student.tree_reduce([7.5]), (7.5, 0, 0))
        empty = student.tree_reduce([])
        self.assertEqual(empty, (0.0, 0, 0))
        self.assertIs(type(empty[0]), float, "空のときの total は 0.0（float）。仕様は (0.0, 0, 0)")
        self.assertEqual([student.tree_reduce([1.0] * n)[1:] for n in (2, 3, 6, 7, 9)], [(1, 1), (2, 2), (5, 3), (6, 3), (8, 4)])

    def test_tree_pairing_order(self):
        # 隣どうしの組：((a+b)+(c+d))。逐次とは丸めの結果が違う値で順序を確かめる
        xs = [1e16, 1.0, 1.0, -1e16]
        self.assertEqual(student.tree_reduce(xs)[0], (1e16 + 1.0) + (1.0 + -1e16))
        # 隣どうし (0,1),(2,3) と、離れた組 (0,2),(1,3) で結果が違う値
        xs4 = [1e16, 1.0, -1e16, 1.0]
        self.assertEqual(student.tree_reduce(xs4)[0], (1e16 + 1.0) + (-1e16 + 1.0))
        xs3 = [1.0, 1e16, -1e16]
        self.assertEqual(student.tree_reduce(xs3)[0], (1.0 + 1e16) + -1e16)

    def test_random_sums(self):
        rng = random.Random(2)
        for n in range(1, 70):
            xs = [rng.uniform(-1, 1) for _ in range(n)]
            t, add, lev = student.tree_reduce(xs)
            s, add2 = student.sequential_reduce(xs)
            self.assertEqual((add, add2), (n - 1, n - 1))
            self.assertEqual(lev, 0 if n == 1 else math.ceil(math.log2(n)))
            self.assertAlmostEqual(t, math.fsum(xs), places=9)
            self.assertAlmostEqual(s, math.fsum(xs), places=9)


class _TaggedFloat(float):
    """テスト専用：行列の要素の値と位置の名前（例 ("A", i, p)）を持つ float。

    掛け算 x * y が行われるたびに (A の要素の名前, B の要素の名前) を記録し、結果は普通の float を返す。
    観測するのは**積和の論理的な順序**で、CPU の物理的なメモリアクセス・キャッシュミス・実行時間ではない。
    要素を float(...) で普通の float に変えてから掛けた場合は記録されない（そのときは順序を確かめない）。
    """

    def __new__(cls, value, tag, log):
        obj = super().__new__(cls, value)
        obj.tag, obj.log = tag, log
        return obj

    def __mul__(self, other):
        if isinstance(other, _TaggedFloat):
            self.log.append(tuple(sorted((self.tag, other.tag))))
        return float(self) * float(other)

    __rmul__ = __mul__


class TestMatmul(E2TestCase):
    def test_hand(self):
        self.assertEqual(self.call_unchanged(student.matmul_naive, [[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19.0, 22.0], [43.0, 50.0]])
        r = student.matmul_naive([[1, 2, 3]], [[1], [2], [3]])
        self.assertEqual(r, [[14.0]])
        self.assertIsInstance(r[0][0], float)
        with self.assertRaises(ValueError):
            student.matmul_naive([[1, 2]], [[1, 2]])

    def test_product_order_ijp(self):
        """matmul_naive は仕様のループの順序 i → j → p で積和をする：各 C[i][j] について p = 0, 1, …, k−1 の積を続けて足す。

        i → p → j などの別の順序でも C の値は同じになるので、結果だけを見るテストでは区別できない。
        ここでは掛け算の順序を記録して、(i, j) ごとに p が 0〜k−1 と続くこと、(i, j) が i → j の順に進むことを確かめる。
        変数名・一時変数・B の要素の読み方（先に列を取り出す、転置しておくなど）は問わない。
        """
        m, k, n = 2, 3, 4
        log = []
        A = [[_TaggedFloat(1 + i * k + p, ("A", i, p), log) for p in range(k)] for i in range(m)]
        B = [[_TaggedFloat(2 + p * n + j, ("B", p, j), log) for j in range(n)] for p in range(k)]
        C = student.matmul_naive(A, B)
        self.assertEqual(C, [[float(sum((1 + i * k + p) * (2 + p * n + j) for p in range(k))) for j in range(n)] for i in range(m)])
        if log:
            expected = [(("A", i, p), ("B", p, j)) for i in range(m) for j in range(n) for p in range(k)]
            self.assertEqual(
                log, expected,
                "積和の順序が仕様の i → j → p（各 C[i][j] について p を 0〜k−1 と続けて足す）と違います。"
                "C の値が同じでも、ループの順序（メモリの読み方）が違う実装は課題の仕様に合いません")

    def test_vs_numpy(self):
        for m, k, n in ((1, 1, 1), (3, 5, 2), (7, 4, 6), (2, 9, 1)):
            A, B = perfdata.dense_matrix(m, k, m), perfdata.dense_matrix(k, n, n + 10)
            self.assertClose(student.matmul_naive(A, B), (np.array(A) @ np.array(B)).tolist())

    def test_summation_order(self):
        A = [[1e16, 1.0, -1e16]]
        B = [[1.0], [1.0], [1.0]]
        self.assertEqual(student.matmul_naive(A, B), [[((0.0 + 1e16) + 1.0) + -1e16]])


class TestWorkload(E2TestCase):
    def test_axpy(self):
        self.assertEqual(student.estimate_workload("axpy", (1000,)),
                         {"flops": 2000, "input_bytes": 16000, "output_bytes": 8000, "min_bytes": 24000, "intensity": 2000 / 24000})
        self.assertEqual(student.estimate_workload("axpy", (10,), 4)["min_bytes"], 120)

    def test_reduce(self):
        self.assertEqual(student.estimate_workload("reduce", (1000,)),
                         {"flops": 999, "input_bytes": 8000, "output_bytes": 8, "min_bytes": 8008, "intensity": 999 / 8008})
        self.assertEqual(student.estimate_workload("reduce", (1,), 4)["flops"], 0)

    def test_matmul(self):
        self.assertEqual(student.estimate_workload("matmul", (2, 3, 4), 4),
                         {"flops": 48, "input_bytes": 72, "output_bytes": 32, "min_bytes": 104, "intensity": 48 / 104})
        w = student.estimate_workload("matmul", (5, 7, 3))
        self.assertEqual((w["flops"], w["input_bytes"], w["output_bytes"]), (210, (35 + 21) * 8, 15 * 8))
        for n in (8, 64, 512):
            self.assertAlmostEqual(student.estimate_workload("matmul", (n, n, n))["intensity"], n / 12)

    def test_errors(self):
        for args in (("fft", (8,)), ("axpy", (0,)), ("matmul", (2, 0, 2)), ("axpy", (4,), 0), ("reduce", (4,), -8)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.estimate_workload(*args)


class TestRoofline(E2TestCase):
    def test_values(self):
        self.assertEqual(student.roofline_point(1e9, 1e9, 1e12, 1e11), {"intensity": 1.0, "ridge": 10.0, "attainable": 1e11, "bound": "memory"})
        self.assertEqual(student.roofline_point(2e10, 1e9, 1e12, 1e11), {"intensity": 20.0, "ridge": 10.0, "attainable": 1e12, "bound": "compute"})
        self.assertEqual(student.roofline_point(1e10, 1e9, 1e12, 1e11)["bound"], "compute")
        self.assertEqual(student.roofline_point(0.0, 8.0, 100.0, 10.0), {"intensity": 0.0, "ridge": 10.0, "attainable": 0.0, "bound": "memory"})
        r = student.roofline_point(30.0, 4.0, 100.0, 20.0)
        self.assertEqual((r["intensity"], r["ridge"], r["attainable"], r["bound"]), (7.5, 5.0, 100.0, "compute"))
        r = student.roofline_point(9.0, 4.0, 100.0, 20.0)
        self.assertEqual((r["attainable"], r["bound"]), (45.0, "memory"))

    def test_errors(self):
        for args in ((-1.0, 1.0, 1.0, 1.0), (1.0, 0.0, 1.0, 1.0), (1.0, 1.0, 0.0, 1.0), (1.0, 1.0, 1.0, 0.0), (1.0, -2.0, 1.0, 1.0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.roofline_point(*args)


if __name__ == "__main__":
    unittest.main()
