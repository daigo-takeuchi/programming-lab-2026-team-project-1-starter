"""Route C（Hopfield ネットワーク）の 5 課題のテスト。期待値は手計算と NumPy（外積・二次形式）"""

import random

from tests.common import E3TestCase, student

W2 = [[0.0, 1.0], [1.0, 0.0]]
P1 = [1, -1, 1, 1]
W1 = [[0.0 if i == j else P1[i] * P1[j] / 4 for j in range(4)] for i in range(4)]


class TestWeights(E3TestCase):
    def test_hand(self):
        W = self.call_unchanged(student.build_hopfield_weights, [[1, -1, 1], [1, 1, -1]])
        self.assertClose(W, [[0, 0, 0], [0, 0, -2 / 3], [0, -2 / 3, 0]])

    def test_against_numpy_outer(self):
        import numpy as np
        import snndata
        pats = list(snndata.hopfield_patterns(("T", "L", "X")).values())
        M = sum(np.outer(p, p) for p in pats) / 25.0
        np.fill_diagonal(M, 0.0)
        W = student.build_hopfield_weights(pats)
        self.assertClose(W, M.tolist(), 1e-12, 1e-12)
        self.assertTrue(all(W[i][i] == 0 for i in range(25)))

    def test_errors(self):
        for bad in ([], [[1, 0, -1]], [[1, -1], [1]], [[2, 1]]):
            with self.assertRaises(ValueError, msg=bad):
                student.build_hopfield_weights(bad)


class TestUpdate(E3TestCase):
    def upd(self, s, W, order):
        out = self.call_unchanged(student.hopfield_update, s, W, order)
        return list(out[0]), out[1]

    def test_asynchronous(self):
        self.assertEqual(self.upd([1, -1], W2, [0, 1]), ([-1, -1], 1))
        self.assertEqual(self.upd([1, -1], W2, [1, 0]), ([1, 1], 1))

    def test_zero_field_keeps(self):
        self.assertEqual(self.upd([1, -1], [[0.0, 0.0], [0.0, 0.0]], [0, 1]), ([1, -1], 0))
        self.assertEqual(self.upd([-1, 1, 1], [[0.0, 1.0, -1.0], [1.0, 0.0, 1.0], [-1.0, 1.0, 0.0]], [0]), ([-1, 1, 1], 0))

    def test_partial_order(self):
        self.assertEqual(self.upd([1, 1, 1, 1], W1, [1]), ([1, -1, 1, 1], 1))
        self.assertEqual(self.upd([1, 1, 1, 1], W1, [0]), ([1, 1, 1, 1], 0))

    def test_full_sweep(self):
        self.assertEqual(self.upd([1, 1, 1, 1], W1, [0, 1, 2, 3]), (P1, 1))

    def test_error(self):
        for order in ([2], [-1]):
            with self.assertRaises(ValueError, msg=order):
                student.hopfield_update([1, -1], W2, order)


class TestEnergy(E3TestCase):
    def test_hand(self):
        self.assertClose(student.hopfield_energy([1, -1], W2), 1.0)
        self.assertClose(student.hopfield_energy([1, 1], W2), -1.0)

    def test_against_numpy(self):
        import numpy as np
        rng = random.Random(1)
        W = student.build_hopfield_weights([[rng.choice((1, -1)) for _ in range(9)] for _ in range(3)])
        for _ in range(5):
            s = [rng.choice((1, -1)) for _ in range(9)]
            self.assertClose(student.hopfield_energy(s, W), float(-0.5 * np.array(s) @ np.array(W) @ np.array(s)), 1e-9, 1e-12)

    def test_energy_never_increases_async(self):
        import snndata
        pats = list(snndata.hopfield_patterns(("T", "L", "X", "O")).values())
        W = student.build_hopfield_weights(pats)
        rng = random.Random(4)
        for k in range(5):
            s = [rng.choice((1, -1)) for _ in range(25)]
            e = student.hopfield_energy(s, W)
            for i in snndata.random_order(25, seed=k) * 2:
                s, _ = student.hopfield_update(s, W, [i])
                e2 = student.hopfield_energy(s, W)
                self.assertLessEqual(e2, e + 1e-12)
                e = e2


class TestRecall(E3TestCase):
    def rec(self, *args):
        r = self.call_unchanged(student.recall_pattern, *args)
        return {"state": list(r["state"]), "sweeps": r["sweeps"], "converged": r["converged"]}

    def test_stored_pattern(self):
        self.assertEqual(self.rec(P1, W1, [0, 1, 2, 3]), {"state": P1, "sweeps": 1, "converged": True})

    def test_one_flip(self):
        self.assertEqual(self.rec([1, 1, 1, 1], W1, [0, 1, 2, 3]), {"state": P1, "sweeps": 2, "converged": True})

    def test_limit(self):
        self.assertEqual(self.rec([1, 1, 1, 1], W1, [0, 1, 2, 3], 1), {"state": P1, "sweeps": 1, "converged": False})
        with self.assertRaises(ValueError):
            student.recall_pattern(P1, W1, [0, 1, 2, 3], 0)

    def test_result_is_fixed_point(self):
        import snndata
        pats = list(snndata.hopfield_patterns(("T", "L", "X", "O")).values())
        W = student.build_hopfield_weights(pats)
        r = student.recall_pattern(snndata.flip_noise(pats[0], 0.2, seed=3), W, snndata.random_order(25, seed=3))
        self.assertTrue(r["converged"])
        self.assertEqual(student.hopfield_update(list(r["state"]), W, list(range(25)))[1], 0)


class TestHamming(E3TestCase):
    def test_hamming(self):
        self.assertEqual(student.hamming_distance([1, -1, 1], [1, 1, -1]), 2)
        self.assertEqual(student.hamming_distance([1, -1], [1, -1]), 0)
        self.assertEqual(student.hamming_distance([], []), 0)
        with self.assertRaises(ValueError):
            student.hamming_distance([1, -1], [1])
