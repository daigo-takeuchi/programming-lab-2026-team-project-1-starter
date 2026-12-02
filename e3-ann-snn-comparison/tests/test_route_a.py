"""Route A（Manifesto 型スパイク計算）の 5 課題のテスト"""

import itertools
import math
import random

from tests.common import E3TestCase, student

LUT1 = {"anchors": [(0, 1)], "table": [[1.0, 0.0], [0.0, 1.0]]}
LUT2 = {"anchors": [(2, 1)], "table": [[0.5, 0.5], [2.0, 3.0]]}
LUT3 = {"anchors": [(0, 2), (1, 2)], "table": [[0.0, 0.0], [0.0, 10.0], [10.0, 0.0], [10.0, 10.0]]}


class TestMultiLutTransform(E3TestCase):
    def test_own_anchors_and_sum(self):
        self.assertClose(self.call_unchanged(student.multi_lut_transform, [0.0, 1.0, 2.0], [LUT1, LUT2]), [3.0, 3.0])
        self.assertClose(student.multi_lut_transform([0.0, 1.0, 2.0], [LUT1, LUT2, LUT3]), [3.0, 3.0])
        self.assertClose(student.multi_lut_transform([3.0, 1.0, 2.0], [LUT1, LUT2, LUT3]), [12.0, 4.0])

    def test_sum_not_mean(self):
        self.assertClose(student.multi_lut_transform([0.0, 1.0, 2.0], [LUT2, LUT2, LUT2]), [6.0, 9.0])

    def test_single_table(self):
        self.assertClose(student.multi_lut_transform([0.0, 1.0, 2.0], [LUT2]), [2.0, 3.0])

    def test_tables_not_modified(self):
        luts = [{"anchors": [(0, 1)], "table": [[1.0, 1.0], [2.0, 2.0]]}, {"anchors": [(1, 0)], "table": [[5.0, 5.0], [7.0, 7.0]]}]
        self.call_unchanged(student.multi_lut_transform, [0.0, 1.0], luts)
        student.multi_lut_transform([0.0, 1.0], luts)
        self.assertEqual(luts[0]["table"], [[1.0, 1.0], [2.0, 2.0]])

    def test_random_against_independent_lookup(self):
        import snndata
        luts = snndata.make_luts(6, 3, 3, 4, seed=5)
        rng = random.Random(6)
        for _ in range(20):
            x = [rng.random() for _ in range(6)]
            want = [0.0] * 4
            for lut in luts:
                j = int("".join("1" if x[a] > x[b] else "0" for a, b in lut["anchors"]), 2)
                want = [w + v for w, v in zip(want, lut["table"][j])]
            self.assertClose(student.multi_lut_transform(x, luts), want)

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.multi_lut_transform([0.0, 1.0], [])
        with self.assertRaises(ValueError):
            student.multi_lut_transform([0.0, 1.0, 2.0], [LUT1, {"anchors": [(2, 1)], "table": [[0.0], [1.0]]}])


class TestQuantize(E3TestCase):
    def test_bins(self):
        for t, want in ((0.0, 0), (1.99, 0), (2.0, 1), (3.5, 1), (4.0, 2), (7.9, 3), (8.0, 3)):
            self.assertEqual(student.quantize_latency(t, 4, 0.0, 8.0), want, t)

    def test_negative_window(self):
        for t, want in ((-4.0, 0), (-2.0, 1), (-0.5, 1), (0.0, 2), (3.99, 3), (4.0, 3)):
            self.assertEqual(student.quantize_latency(t, 4, -4.0, 4.0), want, t)

    def test_single_bin(self):
        self.assertEqual(student.quantize_latency(0.3, 1, 0.0, 1.0), 0)
        self.assertEqual(student.quantize_latency(1.0, 1, 0.0, 1.0), 0)

    def test_errors(self):
        for args in ((8.1, 4, 0.0, 8.0), (-0.1, 4, 0.0, 8.0), (1.0, 0, 0.0, 8.0), (1.0, 2.5, 0.0, 8.0),
                     (1.0, 4, 8.0, 8.0), (1.0, 4, 8.0, 0.0), (float("nan"), 4, 0.0, 8.0)):
            with self.assertRaises(ValueError, msg=args):
                student.quantize_latency(*args)


class TestQuantizedIndex(E3TestCase):
    def test_examples(self):
        x = [0.5, 7.0, 3.0]
        self.assertEqual(self.call_unchanged(student.quantized_lut_index, x, [0, 1, 2], 4, 0.0, 8.0), 13)
        self.assertEqual(student.quantized_lut_index(x, [2, 1, 0], 4, 0.0, 8.0), 28)
        self.assertEqual(student.quantized_lut_index(x, [0, 1, 2], 2, 0.0, 8.0), 2)
        self.assertEqual(student.quantized_lut_index(x, [], 4, 0.0, 8.0), 0)
        self.assertEqual(student.quantized_lut_index(x, [1, 1], 8, 0.0, 8.0), 7 * 8 + 7)

    def test_all_bin_combinations(self):
        # 区間 [0, 3]、M=3 で、潜時 0.5, 1.5, 2.5 は bin 0, 1, 2
        for bins in itertools.product(range(3), repeat=3):
            x = [b + 0.5 for b in bins]
            self.assertEqual(student.quantized_lut_index(x, [0, 1, 2], 3, 0.0, 3.0), int("".join(map(str, bins)), 3))

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.quantized_lut_index([0.5, 7.0], [2], 4, 0.0, 8.0)
        with self.assertRaises(ValueError):
            student.quantized_lut_index([0.5, 7.0], [-1], 4, 0.0, 8.0)
        with self.assertRaises(ValueError):
            student.quantized_lut_index([0.5, 9.0], [1], 4, 0.0, 8.0)


class TestStorage(E3TestCase):
    def test_examples(self):
        self.assertEqual(student.estimate_lut_storage(3, 3, 10), {"rows_per_table": 8, "values": 240, "bytes": 1920, "anchor_entries": 9})
        self.assertEqual(student.estimate_lut_storage(2, 2, 5, 4, 4), {"rows_per_table": 16, "values": 160, "bytes": 640, "anchor_entries": 4})
        self.assertEqual(student.estimate_lut_storage(5, 0, 3)["rows_per_table"], 1)

    def test_exponential_growth_without_building(self):
        a = student.estimate_lut_storage(1, 40, 1)
        self.assertEqual(a["rows_per_table"], 2 ** 40)
        self.assertEqual(a["bytes"], 8 * 2 ** 40)
        for c in range(1, 20):
            self.assertEqual(student.estimate_lut_storage(2, c + 1, 3)["values"], 2 * student.estimate_lut_storage(2, c, 3)["values"])

    def test_errors(self):
        for args in ((-1, 3, 10), (1, -1, 10), (1, 3, -1), (1, 3, 10, 1), (1, 3, 10, 2, 0)):
            with self.assertRaises(ValueError, msg=args):
                student.estimate_lut_storage(*args)


class TestIndexChangeRate(E3TestCase):
    def test_hand_example(self):
        noisy = [[0.0, 1.0, 2.0], [1.5, 1.0, 2.0], [0.0, 2.5, 2.0], [0.1, 1.1, 2.1]]
        r = self.call_unchanged(student.index_change_rate, [0.0, 1.0, 2.0], noisy, [LUT1, LUT2])
        self.assertClose([r["index_changed"], r["output_changed"]], [0.5, 0.5])
        self.assertClose(r["per_table"], [0.25, 0.25])

    def test_index_vs_output(self):
        same_rows = {"anchors": [(0, 1)], "table": [[1.0], [1.0]]}
        r = student.index_change_rate([0.0, 1.0], [[2.0, 1.0], [0.0, 1.0]], [same_rows])
        self.assertClose([r["index_changed"], r["output_changed"], r["per_table"][0]], [0.5, 0.0, 0.5])

    def test_any_table(self):
        r = student.index_change_rate([0.0, 1.0, 2.0], [[1.5, 1.0, 0.5]], [LUT1, LUT2])
        self.assertClose([r["index_changed"]] + list(r["per_table"]), [1.0, 1.0, 1.0])

    def test_order_preserving_noise(self):
        x = [0.0, 1.0, 2.0, 3.0]
        lut = {"anchors": [(0, 1), (3, 2)], "table": [[0.0], [1.0], [2.0], [3.0]]}
        r = student.index_change_rate(x, [[v + 0.3 for v in x], [0.2, 1.1, 2.0, 2.9]], [lut])
        self.assertClose([r["index_changed"], r["output_changed"]], [0.0, 0.0])

    def test_empty(self):
        with self.assertRaises(ValueError):
            student.index_change_rate([0.0, 1.0], [], [LUT1])
