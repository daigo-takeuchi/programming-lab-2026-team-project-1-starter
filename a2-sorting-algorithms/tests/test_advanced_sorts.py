"""A-2：Level 2（merge・merge_sort・partition・quick_sort）のテスト

実行（a2-sorting-algorithms ディレクトリで）:  python -m unittest tests.test_advanced_sorts -v
"""

import math
import random
import unittest

import sortbench
import sortdata
from tests.common import cases, run_in_place
from tests.notebook_tasks import student


class TestMerge(unittest.TestCase):

    def test_merge_cases(self):
        rng = random.Random(1)
        pairs = [([], []), ([], [1, 2]), ([1, 2], []), ([1], [2]), ([2], [1]), ([1, 4, 6], [2, 3, 7, 9]),
                 ([5, 6, 7], [1]), ([1], [5, 6, 7]), ([-3, 2, 2], [-3, 0, 2]), ([4, 4], [4, 4, 4])]
        pairs += [(sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 12))),
                   sorted(rng.randint(-9, 9) for _ in range(rng.randint(0, 12)))) for _ in range(30)]
        for left, right in pairs:
            with self.subTest(left=left, right=right):
                l0, r0 = list(left), list(right)
                result = student.merge(left, right)
                self.assertEqual(result, sorted(l0 + r0))
                self.assertEqual((left, right), (l0, r0))                   # 引数を変えない
                self.assertIsNot(result, left)
                self.assertIsNot(result, right)

    def test_merge_stable_and_comparisons(self):
        R = sortdata.Record
        left = [R(1, "L1"), R(2, "L2"), R(2, "L3")]
        right = [R(1, "R1"), R(2, "R2"), R(3, "R3")]
        self.assertEqual([r.tag for r in student.merge(left, right)], ["L1", "R1", "L2", "L3", "R2", "R3"])
        for a, b in [([1, 3, 5, 7], [2, 4, 6, 8]), ([1, 2, 3], [4, 5, 6]), ([], [1, 2])]:
            counted = sortbench.count_operations(lambda data: student.merge(list(data[:len(a)]), list(data[len(a):])), a + b,
                                                 in_place=False)
            self.assertLessEqual(counted["comparisons"], max(len(a) + len(b) - 1, 0))
            self.assertTrue(counted["correct"])


class TestMergeSort(unittest.TestCase):

    def test_sorts_all_cases(self):
        for label, values in cases():
            with self.subTest(case=label):
                returned, data = run_in_place(student.merge_sort, values)
                self.assertIsNone(returned)
                self.assertEqual(data, sorted(values))

    def test_range_only(self):
        rng = random.Random(3)
        for _ in range(40):
            values = [rng.randint(-50, 50) for _ in range(rng.randint(0, 20))]
            lo = rng.randint(0, len(values))
            hi = rng.randint(lo, len(values))
            with self.subTest(values=values, lo=lo, hi=hi):
                data = list(values)
                student.merge_sort(data, lo, hi)
                self.assertEqual(data, values[:lo] + sorted(values[lo:hi]) + values[hi:])

    def test_counts(self):
        for k in range(0, 8):
            n = 2 ** k
            with self.subTest(n=n):
                c = sortbench.count_operations(student.merge_sort, sortdata.make_values(n, "random", seed=k))
                self.assertEqual(c["writes"], n * k)                     # 書き込み ＝ N log2 N（N が 2 のべき乗）
                self.assertLessEqual(c["comparisons"], n * k)
        c = sortbench.count_operations(student.merge_sort, sortdata.make_values(1000, "random", 1))
        self.assertLess(c["comparisons"], 1000 * math.log2(1000))
        c = sortbench.count_operations(student.merge_sort, sortdata.make_values(1000, "sorted", 1))
        self.assertLess(c["comparisons"], 1000 * math.log2(1000))        # 整列済みでも O(N log N)

    def test_deep_inputs_ok(self):
        for kind in ["sorted", "reversed", "all_equal"]:
            with self.subTest(kind=kind):
                values = sortdata.make_values(5000, kind, seed=1)
                _, data = run_in_place(student.merge_sort, values)
                self.assertEqual(data, sorted(values))


class TestPartition(unittest.TestCase):

    def check_partition(self, values, lo, hi):
        data = list(values)
        p = student.partition(data, lo, hi)
        pivot = values[hi - 1]
        self.assertTrue(lo <= p < hi)
        self.assertEqual(data[p], pivot)
        self.assertTrue(all(x < pivot for x in data[lo:p]), f"左側に pivot 以上の値: {data[lo:p]}")
        self.assertTrue(all(x >= pivot for x in data[p + 1:hi]), f"右側に pivot 未満の値: {data[p + 1:hi]}")
        self.assertEqual(sorted(data[lo:hi]), sorted(values[lo:hi]))            # 範囲の要素は同じ
        self.assertEqual(data[:lo] + data[hi:], values[:lo] + values[hi:])      # 範囲の外は変えない
        self.assertEqual(p - lo, sum(1 for x in values[lo:hi - 1] if x < pivot))
        return p

    def test_examples(self):
        self.assertEqual(self.check_partition([7, 2, 9, 1, 5, 4], 0, 6), 2)
        self.assertEqual(self.check_partition([5, 6, 1], 0, 3), 0)
        self.assertEqual(self.check_partition([1, 2, 9], 0, 3), 2)
        self.assertEqual(self.check_partition([3, 3, 3], 0, 3), 0)
        self.assertEqual(self.check_partition([4], 0, 1), 0)
        self.assertEqual(self.check_partition([100, 3, 1, 2, -100], 1, 4), 2)

    def test_random_ranges_and_comparisons(self):
        rng = random.Random(4)
        for _ in range(80):
            values = [rng.randint(-10, 10) for _ in range(rng.randint(1, 25))]
            lo = rng.randint(0, len(values) - 1)
            hi = rng.randint(lo + 1, len(values))
            with self.subTest(values=values, lo=lo, hi=hi):
                self.check_partition(values, lo, hi)
                c = sortbench.count_operations(lambda a: (student.partition(a, lo, hi), None)[1], values)
                self.assertEqual(c["comparisons"], hi - lo - 1)


class TestQuickSort(unittest.TestCase):

    def test_sorts_all_cases(self):
        for label, values in cases():
            with self.subTest(case=label):
                returned, data = run_in_place(student.quick_sort, values)
                self.assertIsNone(returned)
                self.assertEqual(data, sorted(values))

    def test_range_only(self):
        rng = random.Random(5)
        for _ in range(40):
            values = [rng.randint(-50, 50) for _ in range(rng.randint(0, 20))]
            lo = rng.randint(0, len(values))
            hi = rng.randint(lo, len(values))
            with self.subTest(values=values, lo=lo, hi=hi):
                data = list(values)
                student.quick_sort(data, lo, hi)
                self.assertEqual(data, values[:lo] + sorted(values[lo:hi]) + values[hi:])

    def test_worst_case_comparisons(self):
        for n in [1, 2, 10, 100, 300]:
            with self.subTest(n=n):
                c = sortbench.count_operations(student.quick_sort, sortdata.make_values(n, "sorted", 1))
                self.assertEqual(c["comparisons"], n * (n - 1) // 2)              # 末尾 pivot の最悪の場合
        c = sortbench.count_operations(student.quick_sort, sortdata.make_values(1000, "random", 1))
        self.assertLess(c["comparisons"], 3 * 1000 * math.log2(1000))             # ランダムなら O(N log N) 程度


if __name__ == "__main__":
    unittest.main()
