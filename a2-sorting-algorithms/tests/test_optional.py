"""A-2：Level 3（選択）heap_sort・shell_sort・counting_sort・quick_sort_3way のテスト。未実装ならスキップ（選択課題なので、スキップのままでよい）

実行（a2-sorting-algorithms ディレクトリで）:  python -m unittest tests.test_optional -v
"""

import unittest

import sortbench
import sortdata
from tests.common import cases, run_in_place
from tests.notebook_tasks import student


class TestInPlaceOptional(unittest.TestCase):

    def test_sorts_all_cases(self):
        for name in ["heap_sort", "shell_sort", "quick_sort_3way"]:
            func = getattr(student, name)
            for label, values in cases():
                with self.subTest(func=name, case=label):
                    returned, data = run_in_place(func, values)
                    self.assertIsNone(returned)
                    self.assertEqual(data, sorted(values))

    def test_heap_sort_n_log_n(self):
        for kind in ["random", "sorted", "reversed"]:
            with self.subTest(kind=kind):
                c = sortbench.count_operations(student.heap_sort, sortdata.make_values(1024, kind, seed=1))
                self.assertLessEqual(c["comparisons"], 3 * 1024 * 10)

    def test_shell_sort_records(self):
        _, data = run_in_place(student.shell_sort, sortdata.make_records(80, 5, seed=2))
        self.assertEqual([r.key for r in data], sorted(r.key for r in data))

    def test_quick_sort_3way_duplicates(self):
        for kind in ["all_equal", "few_unique"]:
            with self.subTest(kind=kind):
                values = sortdata.make_values(5000, kind, seed=3)
                _, data = run_in_place(student.quick_sort_3way, values)
                self.assertEqual(data, sorted(values))
        c = sortbench.count_operations(student.quick_sort_3way, sortdata.make_values(2000, "all_equal", 1))
        self.assertLessEqual(c["comparisons"], 4 * 2000)                         # 同じ値だけなら O(N)
        data = [9, 5, 1, 5, 3, 0]
        student.quick_sort_3way(data, 1, 5)
        self.assertEqual(data, [9, 1, 3, 5, 5, 0])


class TestCountingSort(unittest.TestCase):

    def test_out_of_place(self):
        for label, values in cases():
            if not all(isinstance(v, int) for v in values) or (values and max(values) - min(values) > 10 ** 6):
                continue
            with self.subTest(case=label):
                before = list(values)
                result = student.counting_sort(values)
                self.assertEqual(result, sorted(before))
                self.assertEqual(values, before)
                self.assertIsNot(result, values)

    def test_errors_and_range(self):
        for bad in ([1, 2.5], [1, "2"], [True, 1]):
            with self.subTest(values=bad):
                with self.assertRaises(ValueError):
                    student.counting_sort(bad)
        self.assertEqual(student.counting_sort([]), [])
        self.assertEqual(student.counting_sort([-3, 7, -3, 0]), [-3, -3, 0, 7])
        self.assertEqual(student.counting_sort([5]), [5])
        self.assertEqual(student.counting_sort(list(range(1000, 0, -1))), list(range(1, 1001)))


if __name__ == "__main__":
    unittest.main()
