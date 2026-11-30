"""F-3：家計の更新（F3-L2-1）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_budget -v
"""

import unittest

from tests.common import budget
from tests.notebook_tasks import student


class TestBudget(unittest.TestCase):

    def test_surplus_and_deficits(self):
        self.assertEqual(student.update_household_budget(budget(100_000), 300_000, 150_000, 50_000),
                         {"savings": 200_000, "shortfall_total": 0, "month_balance": 100_000, "month_shortfall": 0})
        self.assertEqual(student.update_household_budget(budget(100_000), 100_000, 150_000, 30_000),
                         {"savings": 20_000, "shortfall_total": 0, "month_balance": -80_000, "month_shortfall": 0})
        self.assertEqual(student.update_household_budget(budget(50_000, 10_000), 0, 120_000, 0, 30_000),
                         {"savings": 0, "shortfall_total": 110_000, "month_balance": -150_000, "month_shortfall": 100_000})
        self.assertEqual(student.update_household_budget(budget(0), 0, 0, 0),
                         {"savings": 0, "shortfall_total": 0, "month_balance": 0, "month_shortfall": 0})
        self.assertEqual(student.update_household_budget(budget(30_000), 0, 30_000, 0)["month_shortfall"], 0)   # ちょうど使い切る

    def test_sequence_never_loses_deficit(self):
        b = budget(20_000)
        flows = [(100_000, 150_000), (100_000, 150_000), (300_000, 100_000), (0, 50_000)]
        shortfalls = []
        for income, spend in flows:
            b = student.update_household_budget(b, income, spend, 0)
            shortfalls.append(b["month_shortfall"])
            self.assertGreaterEqual(b["savings"], 0)
        self.assertEqual(shortfalls, [30_000, 50_000, 0, 0])
        self.assertEqual(b["shortfall_total"], 80_000)
        self.assertEqual(b["savings"], 150_000)

    def test_invalid_and_unchanged(self):
        b = budget(10_000)
        for args in [(-1, 0, 0), (0, -1, 0), (0, 0, -1), (100.5, 0, 0), (True, 0, 0)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    student.update_household_budget(b, *args)
        with self.assertRaises(ValueError):
            student.update_household_budget(b, 0, 0, 0, -5)
        with self.assertRaises(ValueError):
            student.update_household_budget(budget(-1), 0, 0, 0)
        student.update_household_budget(b, 0, 50_000, 0)
        self.assertEqual(b, budget(10_000))


if __name__ == "__main__":
    unittest.main()
