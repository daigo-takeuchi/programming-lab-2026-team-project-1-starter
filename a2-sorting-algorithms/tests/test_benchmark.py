"""A-2：性能評価の方法のテスト（学生の関数を、教員提供の測定の関数で使う）

実行（a2-sorting-algorithms ディレクトリで）:  python -m unittest tests.test_benchmark -v
時間の大小は環境によって違うので比べない。測定が正しい手順で行われること（同じ入力・入力を変えない・正しさの確認）を確かめる。
"""

import sys
import unittest

import sortbench
import sortdata
from tests.notebook_tasks import student

REQUIRED_SORTS = ["bubble_sort", "selection_sort", "insertion_sort", "merge_sort", "quick_sort"]


class TestBenchmarkWithStudentSorts(unittest.TestCase):

    def test_time_sort_correct_and_input_unchanged(self):
        values = sortdata.make_values(300, "random", seed=1)
        before = list(values)
        for name in REQUIRED_SORTS:
            with self.subTest(func=name):
                r = sortbench.time_sort(getattr(student, name), values, repeat=2)
                self.assertTrue(r["correct"])
                self.assertIsNone(r["error"])
                self.assertEqual(len(r["times"]), 2)
                self.assertEqual(values, before)

    def test_quick_sort_recursion_is_not_a_measurement(self):
        limit = sys.getrecursionlimit()
        values = sortdata.make_values(limit + 500, "sorted", seed=1)
        r = sortbench.time_sort(student.quick_sort, values, repeat=1, warmup=False)
        self.assertIsNone(r["median"])                 # 末尾 pivot・整列済みでは再帰が深くなり、測定値なし
        self.assertIn("RecursionError", r["error"])
        self.assertEqual(sys.getrecursionlimit(), limit)

    def test_counts_are_deterministic(self):
        values = sortdata.make_values(200, "few_unique", seed=2)
        for name in REQUIRED_SORTS:
            with self.subTest(func=name):
                a = sortbench.count_operations(getattr(student, name), values)
                b = sortbench.count_operations(getattr(student, name), values)
                self.assertEqual(a, b)
                self.assertTrue(a["correct"])

    def test_order_kinds_same_result(self):
        for kind in sortdata.ORDER_KINDS:
            values = sortdata.make_values(150, kind, seed=3)
            for name in REQUIRED_SORTS:
                with self.subTest(kind=kind, func=name):
                    data = list(values)
                    getattr(student, name)(data)
                    self.assertEqual(data, sortdata.make_values(150, "sorted", seed=3))

    def test_memory_merge_uses_auxiliary_list(self):
        values = sortdata.make_values(4000, "random", seed=4)
        merge_peak = sortbench.peak_memory(student.merge_sort, values)
        insertion_peak = sortbench.peak_memory(student.insertion_sort, sortdata.make_values(300, "random", seed=4))
        self.assertGreater(merge_peak, 4000 * 8)        # 補助リスト（O(N)）を使う
        self.assertLess(insertion_peak, 4000 * 8)       # 補助領域 O(1)


if __name__ == "__main__":
    unittest.main()
