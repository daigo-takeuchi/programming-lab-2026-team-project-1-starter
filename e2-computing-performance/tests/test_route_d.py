"""Route D（Memory Hierarchy and Data Layout）：axis_sums・gather・aos_to_soa・tiled_transpose"""

import random
import unittest

import numpy as np

from tests.common import E2TestCase, student


class TestAxis(E2TestCase):
    def test_hand(self):
        self.assertEqual(self.call_unchanged(student.axis_sums, [1, 2, 3, 4, 5, 6], 2, 3, 1), ([6.0, 15.0], 0))
        self.assertEqual(student.axis_sums([1, 2, 3, 4, 5, 6], 2, 3, 0), ([5.0, 7.0, 9.0], 5))
        self.assertEqual(student.axis_sums(list(range(12)), 3, 4, 0), ([12.0, 15.0, 18.0, 21.0], 11))
        self.assertEqual(student.axis_sums(list(range(12)), 3, 4, 1), ([6.0, 22.0, 38.0], 0))
        self.assertEqual(student.axis_sums([4], 1, 1, 0), ([4.0], 0))
        self.assertEqual(student.axis_sums([1, 2, 3], 3, 1, 0), ([6.0], 0))
        self.assertEqual(student.axis_sums([1, 2, 3], 1, 3, 0), ([1.0, 2.0, 3.0], 0))

    def test_random_vs_numpy(self):
        rng = random.Random(3)
        for r, c in ((4, 5), (1, 6), (6, 1), (7, 3)):
            flat = [rng.uniform(-1, 1) for _ in range(r * c)]
            M = np.array(flat).reshape(r, c)
            s1, j1 = student.axis_sums(flat, r, c, 1)
            s0, j0 = student.axis_sums(flat, r, c, 0)
            self.assertClose(s1, M.sum(axis=1).tolist(), rtol=1e-12)
            self.assertClose(s0, M.sum(axis=0).tolist(), rtol=1e-12)
            self.assertEqual(j1, 0)
            self.assertEqual(j0, 0 if c == 1 or r == 1 else r * c - 1)

    def test_errors(self):
        for args in (([1, 2, 3], 2, 2, 0), ([1, 2, 3, 4], 2, 2, 2), ([], 0, 0, 0), ([1, 2], 2, 1, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.axis_sums(*args)


class TestGather(E2TestCase):
    def test_hand(self):
        self.assertEqual(self.call_unchanged(student.gather, [10, 20, 30, 40], [0, 1, 3, 2]), ([10, 20, 40, 30], 2))
        self.assertEqual(student.gather([5, 6, 7, 8, 9], [4, 3, 2, 1, 0]), ([9, 8, 7, 6, 5], 4))
        self.assertEqual(student.gather([5, 6, 7], []), ([], 0))
        self.assertEqual(student.gather([5, 6, 7], [0, 1, 2]), ([5, 6, 7], 0))
        self.assertEqual(student.gather([5, 6, 7], [2, 2, 2]), ([7, 7, 7], 2))
        self.assertEqual(student.gather([5, 6, 7], [1, 2]), ([6, 7], 0))

    def test_errors(self):
        for idx in ([0, -1], [3], [0, 1, 5]):
            with self.subTest(idx=idx), self.assertRaises(IndexError):
                student.gather([10, 20, 30], idx)

    def test_random(self):
        rng = random.Random(4)
        vals = list(range(100, 150))
        idx = [rng.randrange(50) for _ in range(200)]
        out, jumps = student.gather(vals, idx)
        self.assertEqual(out, [vals[i] for i in idx])
        self.assertEqual(jumps, sum(1 for t in range(1, len(idx)) if idx[t] != idx[t - 1] + 1))


class TestLayout(E2TestCase):
    def test_aos_to_soa(self):
        recs = [{"x": 1, "y": 2, "z": 0}, {"x": 3, "y": 4, "z": 0}]
        self.assertEqual(self.call_unchanged(student.aos_to_soa, recs, ["x", "y"]), {"x": [1, 3], "y": [2, 4]})
        self.assertEqual(list(student.aos_to_soa(recs, ["z", "x"]).keys()), ["z", "x"])
        self.assertEqual(student.aos_to_soa([], ["x", "y"]), {"x": [], "y": []})
        self.assertEqual(student.aos_to_soa(recs, []), {})

    def test_transpose(self):
        self.assertEqual(self.call_unchanged(student.tiled_transpose, [1, 2, 3, 4, 5, 6], 2, 3, 2), ([1, 4, 2, 5, 3, 6], 2))
        self.assertEqual(student.tiled_transpose(list(range(12)), 3, 4, 2), ([0, 4, 8, 1, 5, 9, 2, 6, 10, 3, 7, 11], 4))
        self.assertEqual(student.tiled_transpose(list(range(12)), 3, 4, 1)[1], 12)
        self.assertEqual(student.tiled_transpose(list(range(12)), 3, 4, 5)[1], 1)
        for r, c, t in ((7, 5, 3), (1, 9, 4), (9, 1, 2), (8, 8, 8)):
            out, tiles = student.tiled_transpose(list(range(r * c)), r, c, t)
            self.assertEqual(out, np.arange(r * c).reshape(r, c).T.ravel().tolist())
            self.assertEqual(tiles, -(-r // t) * -(-c // t))

    def test_transpose_errors(self):
        for args in (([1, 2, 3, 4, 5, 6], 2, 3, 0), ([1, 2, 3, 4, 5, 6], 2, 3, -2), ([1, 2, 3], 2, 2, 1), ([], 0, 0, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.tiled_transpose(*args)


if __name__ == "__main__":
    unittest.main()
