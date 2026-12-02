"""Route E（発展・選択）：apply_single_qubit_gate・lif_event_step。未実装ならスキップ（必須ではない）"""

import cmath
import math
import random
import unittest

import numpy as np

from tests.common import E2TestCase, student

S2 = 1 / math.sqrt(2)
H = ((S2, S2), (S2, -S2))
X = ((0, 1), (1, 0))


def np_gate(state, gate, target, n):
    """NumPy の Kronecker 積による確認（独立した方法。量子ビット 0 が最下位）"""
    ops = [np.eye(2)] * n
    ops[target] = np.array(gate, dtype=complex)
    U = np.array([[1.0]])
    for k in reversed(range(n)):
        U = np.kron(U, ops[k])
    return (U @ np.array(state, dtype=complex)).tolist()


class TestQubit(E2TestCase):
    def test_hand(self):
        new, mults = self.call_unchanged(student.apply_single_qubit_gate, [1, 0, 0, 0], H, 0, 2)
        self.assertClose(new, [S2, S2, 0, 0])
        self.assertEqual(mults, 8)
        self.assertClose(student.apply_single_qubit_gate([1, 0, 0, 0], H, 1, 2)[0], [S2, 0, S2, 0])
        self.assertEqual(student.apply_single_qubit_gate([0, 1, 0, 0, 0, 0, 0, 0], X, 2, 3)[0], [0, 0, 0, 0, 0, 1, 0, 0])
        self.assertEqual(student.apply_single_qubit_gate([1, 0], X, 0, 1), ([0, 1], 4))

    def test_random_vs_kron(self):
        rng = random.Random(7)
        for n in (1, 2, 3, 4):
            state = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(2 ** n)]
            theta = rng.uniform(0, math.pi)
            gate = ((math.cos(theta), -cmath.exp(0.3j) * math.sin(theta)), (math.sin(theta), cmath.exp(0.7j) * math.cos(theta)))
            for t in range(n):
                new, mults = student.apply_single_qubit_gate(state, gate, t, n)
                self.assertClose(new, np_gate(state, gate, t, n), rtol=1e-12, atol=1e-12)
                self.assertEqual(mults, 2 * 2 ** n)

    def test_errors(self):
        for args in (([1, 0, 0], H, 0, 2), ([1, 0, 0, 0], H, 2, 2), ([1, 0, 0, 0], H, -1, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.apply_single_qubit_gate(*args)


class TestLIF(E2TestCase):
    def test_hand(self):
        new, fired, ops = self.call_unchanged(student.lif_event_step, [0.5, 0.2, 0.9], [0], [0, 2, 2, 2], [1, 2], [0.5, 0.8], 1.0, 0.5)
        self.assertClose(new, [0.25, 0.6, 0.0])
        self.assertEqual((fired, ops), ([2], 2))
        new, fired, ops = student.lif_event_step([0.9, 0.0, 0.3, 0.95], [0, 2], [0, 2, 2, 4, 4], [1, 3, 1, 0], [0.6, 0.2, 0.5, 0.1], 1.0, 0.9)
        self.assertClose(new, [0.91, 0.0, 0.27, 0.0])
        self.assertEqual((fired, ops), ([1, 3], 4))
        self.assertEqual(student.lif_event_step([0.4], [], [0, 0], [], [], 1.0, 0.5), ([0.2], [], 0))
        self.assertEqual(student.lif_event_step([2.0], [], [0, 0], [], [], 1.0, 0.5), ([0.0], [0], 0))
        self.assertEqual(student.lif_event_step([0.0, 0.0], [0], [0, 1, 1], [1], [1.0], 1.0, 0.5), ([0.0, 0.0], [1], 1))


if __name__ == "__main__":
    unittest.main()
