"""発展（Appendix）の 4 課題のテスト（必修ではない。未実装ならスキップ）"""

import math

from tests.common import E3TestCase, student


class TestIzhikevich(E3TestCase):
    def test_no_spike(self):
        v, u, s = student.izhikevich_step(-65.0, -13.0, 10.0, 0.02, 0.2, -65.0, 8.0)
        dv1 = 0.04 * 65 ** 2 - 5 * 65 + 140 + 13 + 10           # 7.0
        v1 = -65.0 + 0.5 * dv1
        v2 = v1 + 0.5 * (0.04 * v1 * v1 + 5 * v1 + 140 + 13 + 10)
        self.assertClose(v, v2)
        self.assertClose(u, -13.0 + 0.02 * (0.2 * v2 + 13.0))
        self.assertFalse(s)

    def test_spike_reset(self):
        v, u, s = student.izhikevich_step(29.0, 0.0, 0.0, 0.02, 0.2, -65.0, 8.0)
        self.assertTrue(s)
        self.assertEqual(v, -65.0)
        self.assertGreater(u, 8.0)

    def test_regular_spiking_fires(self):
        import snnmodels
        tr = snnmodels.simulate_izhikevich([10.0] * 200, student.izhikevich_step, 0.02, 0.2, -65.0, 8.0)
        self.assertGreater(len(tr["spike_times"]), 2)


class TestStdp(E3TestCase):
    def test_signs(self):
        self.assertClose(student.stdp_weight_change(10.0), 0.01 * math.exp(-0.5))
        self.assertClose(student.stdp_weight_change(-10.0), -0.012 * math.exp(-0.5))
        self.assertEqual(student.stdp_weight_change(0.0), 0.0)
        self.assertClose(student.stdp_weight_change(5.0, 0.1, 0.1, 5.0, 5.0), 0.1 * math.exp(-1.0))
        self.assertClose(student.stdp_weight_change(-5.0, 0.1, 0.2, 5.0, 10.0), -0.2 * math.exp(-0.5))


class TestArrival(E3TestCase):
    def test_arrivals(self):
        got = self.call_unchanged(student.compute_arrival_times, [(0, 0), (2, 1), (5, 0), (1, 2)], {0: 3, 1: 1})
        self.assertEqual([tuple(a) for a in got], [(3, 0), (3, 1), (8, 0)])
        self.assertEqual(list(student.compute_arrival_times([], {0: 1})), [])
        got = student.compute_arrival_times([(5, 0), (0, 1), (2, 2)], {0: 0, 1: 1, 2: 1})
        self.assertEqual([tuple(a) for a in got], [(1, 1), (3, 2), (5, 0)])
        with self.assertRaises(ValueError):
            student.compute_arrival_times([(0, 0)], {0: -1})


class TestRecurrentLut(E3TestCase):
    def test_two_steps(self):
        lut = {"anchors": [(0, 1)], "table": [[1.0, 0.0], [0.0, 1.0]]}
        got = self.call_unchanged(student.recurrent_lut_run, [0.0, 1.0], [[0.0, 0.0], [0.5, 0.0]], [lut])
        self.assertClose(got, [[0.0, 1.0], [1.0, 0.0], [0.5, 1.0]])
        self.assertClose(student.recurrent_lut_run([0.0, 1.0], [], [lut]), [[0.0, 1.0]])
        with self.assertRaises(ValueError):
            student.recurrent_lut_run([0.0, 1.0], [[0.0]], [lut])
