"""A-2：Level 1（バブル・選択・挿入ソート）のテスト

実行（a2-sorting-algorithms ディレクトリで）:  python -m unittest tests.test_basic_sorts -v
正解は sorted() で作る（学生の関数の中で sorted() を使うのは禁止。テストで正解を作るのはよい）。
並んでいることだけでなく、要素が増えたり減ったりしていないこと、in-place（戻り値 None）であることも確かめる。
"""

import unittest

import sortbench
import sortdata
from tests.common import cases, run_in_place
from tests.notebook_tasks import student

LEVEL1 = ["bubble_sort", "selection_sort", "insertion_sort"]


class TestLevel1Correct(unittest.TestCase):

    def test_sorts_all_cases(self):
        for name in LEVEL1:
            func = getattr(student, name)
            for label, values in cases():
                with self.subTest(func=name, case=label):
                    returned, data = run_in_place(func, values)
                    self.assertIsNone(returned, "in-place の関数は None を返す")
                    self.assertEqual(data, sorted(values))          # 並び・要素の数・重複の数がすべて一致

    def test_sorts_records_by_key(self):
        for name in LEVEL1:
            with self.subTest(func=name):
                _, data = run_in_place(getattr(student, name), sortdata.make_records(40, 5, seed=3))
                keys = [r.key for r in data]
                self.assertEqual(keys, sorted(keys))
                self.assertEqual(sorted(r.tag for r in data), sorted(f"r{i}" for i in range(40)))


class TestLevel1Counts(unittest.TestCase):
    """比較回数・書き込み回数の定義（sortbench.count_operations）"""

    def test_bubble_counts(self):
        for kind in ["random", "sorted", "reversed", "few_unique"]:
            for n in [0, 1, 2, 7, 40]:
                with self.subTest(kind=kind, n=n):
                    values = sortdata.make_values(n, kind, seed=5)
                    c = sortbench.count_operations(student.bubble_sort, values)
                    self.assertEqual(c["comparisons"], n * (n - 1) // 2)           # 早期終了なし
                    self.assertEqual(c["writes"], 2 * sortdata.inversions(values))   # 交換回数 ＝ 転倒数

    def test_selection_counts(self):
        for kind in ["random", "sorted", "reversed", "all_equal"]:
            for n in [0, 1, 2, 9, 40]:
                with self.subTest(kind=kind, n=n):
                    c = sortbench.count_operations(student.selection_sort, sortdata.make_values(n, kind, seed=6))
                    self.assertEqual(c["comparisons"], n * (n - 1) // 2)
                    self.assertLessEqual(c["writes"], 2 * max(n - 1, 0))
                    self.assertEqual(c["writes"] % 2, 0)                             # 交換だけで並べる
        self.assertEqual(sortbench.count_operations(student.selection_sort, list(range(30)))["writes"] in (0, 58), True)

    def test_insertion_counts(self):
        for kind in ["random", "nearly_sorted", "few_unique", "reversed"]:
            for n in [2, 9, 50]:
                with self.subTest(kind=kind, n=n):
                    values = sortdata.make_values(n, kind, seed=7)
                    inv = sortdata.inversions(values)
                    c = sortbench.count_operations(student.insertion_sort, values)
                    self.assertGreaterEqual(c["comparisons"], inv)
                    self.assertLessEqual(c["comparisons"], inv + n - 1)
                    self.assertGreaterEqual(c["writes"], inv)                       # ずらす回数 ＝ 転倒数
                    self.assertLessEqual(c["writes"], inv + n - 1)
        c = sortbench.count_operations(student.insertion_sort, list(range(100)))
        self.assertEqual(c["comparisons"], 99)                                       # 整列済みは O(N)
        self.assertLessEqual(c["writes"], 99)
        self.assertEqual(sortbench.count_operations(student.insertion_sort, list(range(30, 0, -1)))["comparisons"], 435)


if __name__ == "__main__":
    unittest.main()
