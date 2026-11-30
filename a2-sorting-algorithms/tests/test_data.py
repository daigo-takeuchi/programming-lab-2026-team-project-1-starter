"""A-2：教員提供のデータ・測定のモジュールのテスト（学生の関数を使わないので、最初から成功する）

実行（a2-sorting-algorithms ディレクトリで）:  python -m unittest tests.test_data -v
"""

import contextlib
import io
import unittest

import sortbench
import sortcheck
import sortdata


def brute_inversions(values):
    return sum(1 for i in range(len(values)) for j in range(i + 1, len(values)) if values[i] > values[j])


class TestData(unittest.TestCase):

    def test_reproducible_and_fresh(self):
        for kind in sortdata.KINDS:
            with self.subTest(kind=kind):
                a = sortdata.make_values(100, kind, seed=3)
                self.assertEqual(a, sortdata.make_values(100, kind, seed=3))
                self.assertIsNot(a, sortdata.make_values(100, kind, seed=3))
                self.assertEqual(len(a), 100)
        self.assertNotEqual(sortdata.make_values(100, "random", 3), sortdata.make_values(100, "random", 4))

    def test_order_kinds_share_multiset(self):
        base = sorted(sortdata.make_values(500, "random", seed=1))
        for kind in sortdata.ORDER_KINDS:
            with self.subTest(kind=kind):
                self.assertEqual(sorted(sortdata.make_values(500, kind, seed=1)), base)
        self.assertEqual(sortdata.make_values(500, "sorted", 1), base)
        self.assertEqual(sortdata.make_values(500, "reversed", 1), base[::-1])

    def test_kinds_properties(self):
        near = sortdata.make_values(1000, "nearly_sorted", seed=2)
        self.assertLessEqual(sortdata.inversions(near), round(1000 * sortdata.NEARLY_SORTED_RATE))
        self.assertGreater(sortdata.inversions(near), 0)
        self.assertLessEqual(len(set(sortdata.make_values(1000, "few_unique", 2))), 100)
        self.assertEqual(set(sortdata.make_values(50, "all_equal", 2)), {7})
        self.assertEqual(sortdata.make_values(0, "random"), [])
        self.assertEqual(sortdata.make_values(1, "nearly_sorted"), sortdata.make_values(1, "sorted"))
        with self.assertRaises(ValueError):
            sortdata.make_values(10, "zigzag")
        with self.assertRaises(ValueError):
            sortdata.make_values(-1)

    def test_inversions(self):
        for values in [[], [1], [2, 1], [3, 1, 2], [1, 1, 1], [5, 3, 5, 1, 3], sortdata.make_values(80, "random", 4),
                       sortdata.make_values(80, "few_unique", 4)]:
            self.assertEqual(sortdata.inversions(values), brute_inversions(values))
        self.assertEqual(sortdata.inversions(list(range(10, 0, -1))), 45)

    def test_tiny_and_records(self):
        self.assertEqual(sortdata.load_tiny("mini_7"), [8, 3, 5, 1, 9, 2, 7])
        for name in sortdata.TINY_NAMES:
            self.assertTrue(all(isinstance(x, int) for x in sortdata.load_tiny(name)))
        a, b, c = sortdata.Record(80, "A"), sortdata.Record(80, "C"), sortdata.Record(60, "B")
        self.assertTrue(a == b and not a < b and c < a)
        self.assertEqual([r.tag for r in sorted(sortdata.score_records())], ["B", "D", "F", "A", "C", "E"])
        self.assertEqual(len(sortdata.make_records(30, seed=1)), 30)


class TestBench(unittest.TestCase):

    def test_time_sort(self):
        r = sortbench.time_sort(sortbench.python_list_sort, [3, 1, 2], repeat=3)
        self.assertTrue(r["correct"])
        self.assertEqual(len(r["times"]), 3)
        self.assertLessEqual(r["min"], r["median"])
        r = sortbench.time_sort(sortbench.python_sorted, [3, 1, 2], repeat=2, in_place=False)
        self.assertTrue(r["correct"])

        def wrong(a):
            a[0] = 99

        self.assertFalse(sortbench.time_sort(wrong, [3, 1, 2], repeat=1)["correct"])

        def deep(a, k=0):
            return deep(a, k + 1)

        r = sortbench.time_sort(deep, [1, 2], repeat=1)
        self.assertIsNone(r["median"])
        self.assertIn("RecursionError", r["error"])

    def test_input_not_changed(self):
        values = [5, 4, 3]
        sortbench.time_sort(sortbench.python_list_sort, values, repeat=2)
        sortbench.count_operations(sortbench.python_sorted, values, in_place=False)
        sortbench.peak_memory(sortbench.python_list_sort, values)
        self.assertEqual(values, [5, 4, 3])

    def test_count_operations_definition(self):
        def one_swap(a):                        # 比較 1 回・交換 1 回（書き込み 2 回）
            if a[0] > a[1]:
                a[0], a[1] = a[1], a[0]

        self.assertEqual(sortbench.count_operations(one_swap, [2, 1]), {"comparisons": 1, "writes": 2, "correct": True})
        self.assertEqual(sortbench.count_operations(one_swap, [1, 2]), {"comparisons": 1, "writes": 0, "correct": True})

        def slice_write(a):                     # スライスへの代入は、その長さの回数
            a[0:3] = [a[2], a[1], a[0]]

        self.assertEqual(sortbench.count_operations(slice_write, [3, 2, 1])["writes"], 3)
        self.assertEqual(sortbench.count_operations(sortbench.python_sorted, [3, 1, 2], in_place=False)["writes"], 0)

    def test_forbidden_list_methods(self):
        for method in ["sort", "insert", "pop", "append"]:
            with self.subTest(method=method):
                with self.assertRaises(TypeError):
                    sortbench.count_operations(lambda a: getattr(a, method)(*([0, 1][:1 if method != "insert" else 2])), [2, 1])

    def test_size_guard(self):
        sortbench.check_size("bubble_sort", 3_000)
        with self.assertRaises(ValueError):
            sortbench.check_size("bubble_sort", 3_001)
        sortbench.check_size("bubble_sort", 10_000, allow_large=True)
        with self.assertRaises(ValueError):
            sortbench.check_size("merge_sort", 30_001)
        sortbench.check_size("merge_sort", 200_000, allow_large=True)

    def test_peak_memory(self):
        self.assertGreater(sortbench.peak_memory(sortbench.python_sorted, list(range(5000)), in_place=False), 0)


class TestCheck(unittest.TestCase):

    def setUp(self):
        self._quiet = contextlib.redirect_stdout(io.StringIO())      # 動作確認の表示をテストの出力に混ぜない
        self._quiet.__enter__()

    def tearDown(self):
        self._quiet.__exit__(None, None, None)

    def test_check_sort_statuses(self):
        sortcheck.reset()
        self.assertEqual(sortcheck.check_sort("ok", sortbench.python_list_sort, [3, 1, 2]), "OK")
        self.assertEqual(sortcheck.check_sort("out", sortbench.python_sorted, [3, 1, 2], in_place=False), "OK")

        def lose(a):                            # 要素を失う
            a[0] = a[1]

        self.assertEqual(sortcheck.check_sort("ng", lose, [3, 1, 2]), "NG")

        def todo(a):
            raise NotImplementedError

        self.assertEqual(sortcheck.check_sort("todo", todo, [1]), "未実装")
        self.assertEqual(sortcheck.check_sort("err", lambda a: 1 / 0, [1]), "エラー")
        self.assertEqual(sortcheck.check_sort("ret", sortbench.python_sorted, [2, 1]), "NG")      # in-place なのに新しいリストを返す
        self.assertEqual(sortcheck.check_stable("stable", sortbench.python_list_sort, sortdata.score_records()), "OK")

        def reverse_ties(a):                    # 同じキーの中の順番を逆にする（安定ではない）
            groups = {}
            for r in a:
                groups.setdefault(r.key, []).append(r)
            a[:] = [r for k in sorted(groups) for r in groups[k][::-1]]

        self.assertEqual(sortcheck.check_stable("unstable", reverse_ties, sortdata.make_records(30, 3, seed=1)), "NG")


if __name__ == "__main__":
    unittest.main()
