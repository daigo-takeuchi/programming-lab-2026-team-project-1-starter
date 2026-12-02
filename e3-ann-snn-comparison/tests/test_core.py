"""共通 Core（Stage 1A・1B）の 9 課題のテスト。期待値は手計算・標準の機能（int(…, 2)・itertools など）・性質で確かめる"""

import itertools
import math
import random

from tests.common import P_UNIT, E3TestCase, student


class TestAnnForward(E3TestCase):
    def test_hand_example(self):
        y = self.call_unchanged(student.ann_forward, [0.2, 0.5, 0.8], [[0.5, -0.2, 0.1], [-0.3, 0.8, -0.6]], [0.1, 0.05])
        self.assertClose(y, [0.18, 0.0])

    def test_rows_are_outputs(self):
        # W は出力 m 行 × 入力 n 列（行と列を逆にすると形が合わない）
        y = student.ann_forward([1.0, 2.0, 3.0], [[1.0, 0.0, 0.0], [0.0, 0.0, 1.0]], [0.0, 0.5])
        self.assertClose(y, [1.0, 3.5])

    def test_relu_and_bias(self):
        self.assertClose(student.ann_forward([2.0], [[1.0], [-1.0], [0.5]], [0.0, 0.0, -1.0]), [2.0, 0.0, 0.0])
        self.assertClose(student.ann_forward([0.0], [[1.0]], [-0.25]), [0.0])
        self.assertClose(student.ann_forward([0.0], [[1.0]], [0.25]), [0.25])

    def test_empty_layer(self):
        self.assertEqual(list(student.ann_forward([1.0], [], [])), [])

    def test_shape_errors(self):
        with self.assertRaises(ValueError):
            student.ann_forward([1.0, 2.0], [[1.0]], [0.0])
        with self.assertRaises(ValueError):
            student.ann_forward([1.0], [[1.0]], [0.0, 0.0])


class TestLifStep(E3TestCase):
    def step(self, v, i, **kw):
        out = self.call_unchanged(student.lif_step, v, i, dict(P_UNIT, **kw))
        self.assertEqual(len(out), 2)
        return out

    def test_integrate(self):
        v, s = self.step(0.0, 1.0)
        self.assertClose(v, 0.5)
        self.assertFalse(s)

    def test_leak_direction(self):
        v, s = self.step(0.8, 0.0)
        self.assertClose(v, 0.4)
        self.assertFalse(s)
        v, _ = self.step(-0.8, 0.0)
        self.assertClose(v, -0.4)

    def test_rest_potential(self):
        v, _ = self.step(-0.5, 0.0, v_rest=-0.5)
        self.assertClose(v, -0.5)
        v, _ = self.step(0.5, 0.0, v_rest=-0.5)
        self.assertClose(v, 0.0)

    def test_dt_and_R(self):
        self.assertClose(self.step(0.0, 1.0, dt=0.5)[0], 0.25)
        self.assertClose(self.step(0.0, 0.5, R=2.0)[0], 0.5)

    def test_threshold_equal_fires_and_resets(self):
        v, s = self.step(0.5, 1.5)
        self.assertTrue(s)
        self.assertClose(v, 0.0)
        v, s = self.step(0.5, 1.5, v_reset=-0.2)
        self.assertTrue(s)
        self.assertClose(v, -0.2)

    def test_threshold_checked_after_update(self):
        # 更新前は閾値以上でも、更新後に下がれば発火しない
        v, s = self.step(1.2, 0.0)
        self.assertFalse(s)
        self.assertClose(v, 0.6)
        v, s = self.step(0.9, 1.2)          # 0.9 + 0.5·(−0.9 + 1.2) = 1.05 ≥ 1
        self.assertTrue(s)

    def test_custom_threshold(self):
        self.assertFalse(self.step(0.0, 3.0, v_th=2.0)[1])
        self.assertTrue(self.step(0.0, 4.0, v_th=2.0)[1])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            student.lif_step(0.0, 1.0, dict(P_UNIT, tau=0.0))
        with self.assertRaises(ValueError):
            student.lif_step(0.0, 1.0, dict(P_UNIT, dt=-1.0))

    def test_spike_times_in_simulation(self):
        import snnmodels
        tr = snnmodels.simulate_lif([1.5] * 30, student.lif_step, dict(P_UNIT))
        # dt/tau = 0.5：v = 0.75, 1.125(発火) → 周期 2。発火は t = 1, 3, 5, …
        self.assertEqual(tr["spike_times"], list(range(1, 30, 2)))


class TestDenseEvents(E3TestCase):
    S0 = [[0, 1, 0], [0, 0, 0], [1, 0, 1]]

    def test_dense_to_events(self):
        self.assertEqual([tuple(e) for e in self.call_unchanged(student.dense_to_events, self.S0)], [(0, 1), (2, 0), (2, 2)])
        self.assertEqual(list(student.dense_to_events([[0, 0], [0, 0]])), [])
        self.assertEqual(list(student.dense_to_events([])), [])

    def test_axes_not_swapped(self):
        # 2 ステップ × 3 ニューロン：時刻 1 にニューロン 2
        self.assertEqual([tuple(e) for e in student.dense_to_events([[0, 0, 0], [0, 0, 1]])], [(1, 2)])

    def test_order_same_time(self):
        self.assertEqual([tuple(e) for e in student.dense_to_events([[1, 1, 1]])], [(0, 0), (0, 1), (0, 2)])

    def test_dense_to_events_errors(self):
        for bad in ([[0, 2]], [[0, -1]], [[0, 1], [1]], [[0.5]]):
            with self.assertRaises(ValueError, msg=bad):
                student.dense_to_events(bad)

    def test_events_to_dense(self):
        self.assertEqual(self.call_unchanged(student.events_to_dense, [(2, 2), (0, 1), (2, 0)], 3, 3), self.S0)
        self.assertEqual(student.events_to_dense([], 2, 3), [[0, 0, 0], [0, 0, 0]])
        self.assertEqual(student.events_to_dense([(0, 0)], 3, 2), [[1, 0], [0, 0], [0, 0]])

    def test_rows_are_independent(self):
        S = student.events_to_dense([], 3, 2)
        S[0][0] = 1
        self.assertEqual(S[1][0], 0, "行のリストが共有されています（[[0] * N] * T の誤り）")

    def test_events_to_dense_errors(self):
        for ev in ([(0, 3)], [(2, 0)], [(-1, 0)], [(0, -1)], [(1, 1), (1, 1)]):
            with self.assertRaises(ValueError, msg=ev):
                student.events_to_dense(ev, 2, 3)

    def test_round_trip_random(self):
        rng = random.Random(1)
        for _ in range(20):
            T, N = rng.randint(1, 8), rng.randint(1, 6)
            cells = {(t, n) for t in range(T) for n in range(N) if rng.random() < 0.3}
            ev = list(cells)
            rng.shuffle(ev)
            S = student.events_to_dense(ev, T, N)
            self.assertEqual({(t, n) for t in range(T) for n in range(N) if S[t][n] == 1}, cells)
            self.assertEqual([tuple(e) for e in student.dense_to_events(S)], sorted(cells))


class TestTemporalSignature(E3TestCase):
    def sig(self, ev, n):
        out = self.call_unchanged(student.temporal_signature, ev, n)
        self.assertIsInstance(out, tuple)
        hash(out)
        return out

    def test_examples(self):
        self.assertEqual(self.sig([(1, 0), (3, 1), (5, 2), (7, 3)], 4), ((0,), (1,), (2,), (3,)))
        self.assertEqual(self.sig([(1, 3), (3, 2), (5, 1), (7, 0)], 4), ((3,), (2,), (1,), (0,)))
        self.assertEqual(self.sig([(2, 1), (4, 0), (4, 2), (8, 3)], 4), ((1,), (0, 2), (3,)))

    def test_simultaneous_group_sorted(self):
        self.assertEqual(self.sig([(0, 3), (0, 1), (0, 2)], 4), ((1, 2, 3),))

    def test_first_spike_only_and_silent(self):
        self.assertEqual(self.sig([(5, 2), (1, 2), (3, 0)], 4), ((2,), (0,)))
        self.assertEqual(self.sig([(1, 0), (2, 0), (3, 0), (2, 1)], 3), ((0,), (1,)))

    def test_same_order_different_intervals(self):
        self.assertEqual(self.sig([(0, 0), (1, 1)], 2), self.sig([(0, 0), (9, 1)], 2))

    def test_empty_and_errors(self):
        self.assertEqual(self.sig([], 3), ())
        with self.assertRaises(ValueError):
            student.temporal_signature([(0, 4)], 4)
        with self.assertRaises(ValueError):
            student.temporal_signature([(0, -1)], 4)

    def test_random_properties(self):
        rng = random.Random(2)
        for _ in range(30):
            ev = [(rng.randint(0, 6), rng.randint(0, 4)) for _ in range(rng.randint(0, 8))]
            sig = student.temporal_signature(ev, 5)
            shuffled = list(ev)
            rng.shuffle(shuffled)
            self.assertEqual(student.temporal_signature(shuffled, 5), sig)
            first = {n: min(t for t, m in ev if m == n) for _, n in ev}
            self.assertEqual(sorted(n for g in sig for n in g), sorted(first))
            times = [first[g[0]] for g in sig]
            self.assertEqual(times, sorted(set(times)))
            for g in sig:
                self.assertEqual(list(g), sorted(g))
                self.assertEqual(len({first[n] for n in g}), 1)


class TestCompareAnchorPairs(E3TestCase):
    X6 = [2.0, 1.0, 3.0, 5.0, 4.0, 0.0, 6.0, 7.5, 7.0, 9.0]

    def test_figure6_like(self):
        self.assertEqual(list(self.call_unchanged(student.compare_anchor_pairs, self.X6, [(0, 1), (1, 2), (2, 4)])), [1, 0, 0])
        self.assertEqual(list(student.compare_anchor_pairs(self.X6, [(1, 0), (2, 1), (4, 2)])), [0, 1, 1])

    def test_strict_and_ties(self):
        self.assertEqual(list(student.compare_anchor_pairs([1.5, 1.5], [(0, 1), (1, 0)])), [0, 0])
        self.assertEqual(list(student.compare_anchor_pairs([1.5, 1.5000001], [(1, 0)])), [1])

    def test_negative_and_infinite(self):
        self.assertEqual(list(student.compare_anchor_pairs([-2.0, -0.5, 0.0], [(1, 0), (0, 2)])), [1, 0])
        self.assertEqual(list(student.compare_anchor_pairs([math.inf, 3.0, math.inf], [(0, 1), (1, 0), (0, 2)])), [1, 0, 0])

    def test_empty(self):
        self.assertEqual(list(student.compare_anchor_pairs([1.0, 2.0], [])), [])

    def test_errors(self):
        for anchors in ([(0, 2)], [(-1, 0)], [(0, -1)], [(1, 1)]):
            with self.assertRaises(ValueError, msg=anchors):
                student.compare_anchor_pairs([1.0, 2.0], anchors)
        with self.assertRaises(ValueError):
            student.compare_anchor_pairs([float("nan"), 2.0], [(0, 1)])
        with self.assertRaises(ValueError):
            student.compare_anchor_pairs([1.0, float("nan")], [(0, 1)])

    def test_rank_oracle(self):
        # 同時発火のない潜時なら「a のほうが遅い」＝並べた順位が後ろ
        rng = random.Random(3)
        for _ in range(20):
            x = [rng.random() for _ in range(6)]
            rank = {n: r for r, n in enumerate(sorted(range(6), key=lambda i: x[i]))}
            pairs = [tuple(rng.sample(range(6), 2)) for _ in range(5)]
            self.assertEqual(list(student.compare_anchor_pairs(x, pairs)), [1 if rank[a] > rank[b] else 0 for a, b in pairs])


class TestBitsToIndex(E3TestCase):
    def test_examples(self):
        self.assertEqual(self.call_unchanged(student.bits_to_index, [0, 1, 1]), 3)
        self.assertEqual(student.bits_to_index([1, 0, 0]), 4)
        self.assertEqual(student.bits_to_index([0, 0, 0, 1]), 1)
        self.assertEqual(student.bits_to_index([1] * 9), 511)
        self.assertEqual(student.bits_to_index([]), 0)

    def test_all_patterns_match_int_base2(self):
        for c in range(1, 7):
            for bits in itertools.product((0, 1), repeat=c):
                self.assertEqual(student.bits_to_index(list(bits)), int("".join(map(str, bits)), 2), bits)

    def test_errors(self):
        for bad in ([1, 2], [-1], [0.5]):
            with self.assertRaises(ValueError, msg=bad):
                student.bits_to_index(bad)


class TestSelectLutRow(E3TestCase):
    T0 = [[0.0, 0.1], [1.0, 1.1], [2.0, 2.1], [3.0, 3.1]]

    def test_select(self):
        self.assertEqual(list(self.call_unchanged(student.select_lut_row, self.T0, 2)), [2.0, 2.1])
        self.assertEqual(list(student.select_lut_row(self.T0, 0)), [0.0, 0.1])

    def test_copy(self):
        table = [[1.0, 2.0], [3.0, 4.0]]
        row = student.select_lut_row(table, 1)
        row[0] = 99.0
        self.assertEqual(table[1], [3.0, 4.0], "戻り値が表の行そのもの（コピーでない）")

    def test_errors(self):
        for idx in (4, -1, 1.0, "1"):
            with self.assertRaises(ValueError, msg=idx):
                student.select_lut_row(self.T0, idx)


class TestLatencyTransform(E3TestCase):
    def test_figure6_like(self):
        import snndata
        ex = snndata.figure6_like_example()
        lut = ex["luts"][0]
        self.assertEqual(list(self.call_unchanged(student.latency_transform, ex["x"], lut["anchors"], lut["table"])), lut["table"][4])

    def test_exhaustive_small(self):
        table = [[float(r), float(10 * r)] for r in range(4)]
        for perm in itertools.permutations(range(4)):
            x = [float(v) for v in perm]
            j = int(f"{int(x[0] > x[1])}{int(x[2] > x[3])}", 2)
            self.assertEqual(list(student.latency_transform(x, [(0, 1), (2, 3)], table)), table[j])

    def test_returns_copy(self):
        table = [[1.0], [2.0]]
        y = student.latency_transform([0.0, 1.0], [(1, 0)], table)
        y[0] = -5.0
        self.assertEqual(table, [[1.0], [2.0]])

    def test_row_count(self):
        with self.assertRaises(ValueError):
            student.latency_transform([0.0, 1.0, 2.0], [(0, 1)], [[0.0], [1.0], [2.0]])
        with self.assertRaises(ValueError):
            student.latency_transform([0.0, 1.0, 2.0], [(0, 1), (1, 2)], [[0.0], [1.0]])
