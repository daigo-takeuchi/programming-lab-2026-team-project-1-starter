"""Route D（Reservoir computing）の 5 課題のテスト。期待値は手計算と NumPy（独立した計算）"""

import math
import random

from tests.common import E3TestCase, student


def _np_states(inputs, W, w_in, alpha, bias, reset=False):
    import numpy as np
    W, w_in, bias = np.array(W, dtype=float), np.array(w_in, dtype=float), np.array(bias, dtype=float)
    x = np.zeros(len(w_in))
    out = []
    for u in inputs:
        prev = np.zeros(len(w_in)) if reset else x
        x = (1 - alpha) * prev + alpha * np.tanh(W @ prev + w_in * u + bias)
        out.append(x.tolist())
    return out


class TestReservoirStep(E3TestCase):
    def test_no_recurrence(self):
        r = self.call_unchanged(student.reservoir_step, [0.0, 0.0], 1.0, [[0.0, 0.0], [0.0, 0.0]], [1.0, -1.0], 1.0, [0.0, 0.0])
        self.assertClose(r, [math.tanh(1.0), math.tanh(-1.0)])

    def test_orientation_and_leak(self):
        r = student.reservoir_step([1.0, 2.0], 0.0, [[0.0, 0.5], [0.0, 0.0]], [0.0, 0.0], 0.5, [0.0, 0.0])
        self.assertClose(r, [0.5 + 0.5 * math.tanh(1.0), 1.0])

    def test_bias(self):
        self.assertClose(student.reservoir_step([0.0], 0.0, [[0.0]], [0.0], 1.0, [0.3]), [math.tanh(0.3)])

    def test_against_numpy(self):
        import snndata
        p = snndata.reservoir_parameters(8, spectral_radius=0.9, seed=1)
        rng = random.Random(2)
        x = [rng.uniform(-1, 1) for _ in range(8)]
        for alpha in (1.0, 0.3):
            got = student.reservoir_step(x, 0.7, p["W_res"], p["w_in"], alpha, p["bias"])
            import numpy as np
            want = ((1 - alpha) * np.array(x) + alpha * np.tanh(np.array(p["W_res"]) @ np.array(x) + np.array(p["w_in"]) * 0.7 + np.array(p["bias"]))).tolist()
            self.assertClose(got, want, 1e-9, 1e-12)

    def test_errors(self):
        for alpha in (0.0, -0.5, 1.5):
            with self.assertRaises(ValueError, msg=alpha):
                student.reservoir_step([0.0], 1.0, [[0.0]], [1.0], alpha, [0.0])
        with self.assertRaises(ValueError):
            student.reservoir_step([0.0, 0.0], 1.0, [[0.0]], [1.0, 1.0], 1.0, [0.0, 0.0])


class TestCollect(E3TestCase):
    def test_one_neuron(self):
        x0 = math.tanh(1.0)
        x1 = math.tanh(0.5 * x0)
        r = self.call_unchanged(student.collect_reservoir_states, [1.0, 0.0, 0.0], [[0.5]], [1.0], 1.0, [0.0])
        self.assertClose(r, [[x0], [x1], [math.tanh(0.5 * x1)]])

    def test_reset(self):
        r = student.collect_reservoir_states([1.0, 0.0, 0.0], [[0.5]], [1.0], 1.0, [0.0], True)
        self.assertClose(r, [[math.tanh(1.0)], [0.0], [0.0]])

    def test_time_alignment(self):
        # 再帰なし・alpha=1：x(t) は u(t) だけで決まる（1 つずれていない）
        r = student.collect_reservoir_states([0.1, 0.2, 0.3], [[0.0]], [1.0], 1.0, [0.0])
        self.assertClose(r, [[math.tanh(0.1)], [math.tanh(0.2)], [math.tanh(0.3)]])

    def test_against_numpy(self):
        import snndata
        p = snndata.reservoir_parameters(6, spectral_radius=0.8, seed=3)
        u = snndata.delay_task_series(30, seed=4)
        for reset in (False, True):
            got = student.collect_reservoir_states(u, p["W_res"], p["w_in"], 0.6, p["bias"], reset)
            self.assertEqual(len(got), 30)
            self.assertClose(got, _np_states(u, p["W_res"], p["w_in"], 0.6, p["bias"], reset), 1e-9, 1e-12)

    def test_states_are_separate_lists(self):
        r = student.collect_reservoir_states([1.0, 0.0], [[0.5]], [1.0], 1.0, [0.0])
        r[0][0] = 99.0
        self.assertNotEqual(r[1][0], 99.0)


class TestTargetsSplitReadout(E3TestCase):
    def test_targets(self):
        self.assertEqual(list(self.call_unchanged(student.build_delay_targets, [10, 20, 30, 40], 2)), [None, None, 10, 20])
        self.assertEqual(list(student.build_delay_targets([10, 20], 0)), [10, 20])
        self.assertEqual(list(student.build_delay_targets([10, 20], 5)), [None, None])
        for bad in (-1, 1.5):
            with self.assertRaises(ValueError, msg=bad):
                student.build_delay_targets([10, 20], bad)

    def test_split(self):
        tr, te = student.split_train_test(10, 2, 3, 4)
        self.assertEqual((list(tr), list(te)), ([3, 4, 5, 6], [7, 8, 9]))
        tr, te = student.split_train_test(10, 5, 1, 2)
        self.assertEqual((list(tr), list(te)), ([5, 6], [7, 8, 9]))

    def test_split_no_leak_properties(self):
        for n, w, d, k in ((100, 10, 3, 40), (50, 0, 7, 10), (30, 29, 0, 0)):
            if k < 1:
                with self.assertRaises(ValueError):
                    student.split_train_test(n, w, d, k)
                continue
            tr, te = student.split_train_test(n, w, d, k)
            self.assertEqual(len(tr), k)
            self.assertFalse(set(tr) & set(te))
            self.assertGreaterEqual(min(tr), max(w, d))
            self.assertLess(max(tr), min(te))
            self.assertEqual(sorted(set(tr) | set(te)), list(range(max(w, d), n)))

    def test_split_errors(self):
        with self.assertRaises(ValueError):
            student.split_train_test(10, 2, 3, 7)
        with self.assertRaises(ValueError):
            student.split_train_test(10, 2, 3, 0)

    def test_readout(self):
        self.assertClose(self.call_unchanged(student.predict_readout, [[1.0, 2.0], [0.0, 1.0]], [0.5, -1.0], 0.25), [-1.25, -0.75])
        with self.assertRaises(ValueError):
            student.predict_readout([[1.0, 2.0]], [0.5], 0.0)

    def test_delay_task_end_to_end(self):
        import snndata
        import snnmodels
        u = snndata.delay_task_series(300, seed=5)
        r = snnmodels.run_delay_task([[v] for v in u], u, 0, 10, 150, student.build_delay_targets, student.split_train_test, student.predict_readout)
        self.assertGreater(r["r2_test"], 0.999)            # 遅延 0 は現在の入力で完全に当たる
        r = snnmodels.run_delay_task([[v] for v in u], u, 3, 10, 150, student.build_delay_targets, student.split_train_test, student.predict_readout)
        self.assertLess(r["r2_test"], 0.2)                 # 現在の入力だけでは 3 ステップ前は当たらない
        self.assertEqual((r["n_train"], r["n_test"]), (150, 300 - 10 - 150))
