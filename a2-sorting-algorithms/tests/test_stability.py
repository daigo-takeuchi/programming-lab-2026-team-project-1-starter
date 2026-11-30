"""A-2：安定性のテスト（bubble・insertion・merge・merge_sort は安定であること）

実行（a2-sorting-algorithms ディレクトリで）:  python -m unittest tests.test_stability -v
sortdata.Record はキーだけで大小を比べるので、同じキーの要素の元の順番（tag）で安定かどうかが分かる。
整数だけの結果からは安定性を判定できない。選択ソート・クイックソートは安定である必要はない。
"""

import unittest

import sortdata
from tests.common import run_in_place
from tests.notebook_tasks import student

STABLE = ["bubble_sort", "insertion_sort", "merge_sort"]


def expected_tags(records):
    return [r.tag for r in sorted(records)]          # Python の sorted は安定


class TestStability(unittest.TestCase):

    def test_score_records(self):
        for name in STABLE:
            with self.subTest(func=name):
                _, data = run_in_place(getattr(student, name), sortdata.score_records())
                self.assertEqual([r.tag for r in data], ["B", "D", "F", "A", "C", "E"])

    def test_many_ties(self):
        for name in STABLE:
            for seed in range(8):
                for n_keys in (1, 2, 5):
                    with self.subTest(func=name, seed=seed, n_keys=n_keys):
                        records = sortdata.make_records(50, n_keys, seed=seed)
                        _, data = run_in_place(getattr(student, name), records)
                        self.assertEqual([r.tag for r in data], expected_tags(records))

    def test_unstable_ones_still_sort_records(self):
        for name in ["selection_sort", "quick_sort"]:
            with self.subTest(func=name):
                records = sortdata.make_records(50, 4, seed=1)
                _, data = run_in_place(getattr(student, name), records)
                self.assertEqual([r.key for r in data], sorted(r.key for r in records))
                self.assertEqual(sorted(r.tag for r in data), sorted(r.tag for r in records))


if __name__ == "__main__":
    unittest.main()
