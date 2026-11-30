"""F-3：作業の時間の配分（F3-L2-2）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_allocation -v
"""

import random
import unittest

from tests.notebook_tasks import student

POLICIES = ["equal", "time_aware", "fairness"]


def close(d, a, b, unmet):
    return abs(d["a"] - a) < 1e-9 and abs(d["b"] - b) < 1e-9 and abs(d["unmet"] - unmet) < 1e-9


class TestAllocation(unittest.TestCase):

    def test_examples(self):
        self.assertTrue(close(student.allocate_household_tasks(20, 30, 4, "equal"), 10, 4, 6))
        self.assertTrue(close(student.allocate_household_tasks(12, 30, 10, "time_aware"), 9, 3, 0))
        self.assertTrue(close(student.allocate_household_tasks(20, 30, 10, "fairness"), 20, 0, 0))
        self.assertTrue(close(student.allocate_household_tasks(10, 20, 20, "fairness"), 5, 5, 0))
        self.assertTrue(close(student.allocate_household_tasks(50, 20, 10, "fairness"), 20, 10, 20))
        self.assertTrue(close(student.allocate_household_tasks(50, 20, 10, "time_aware"), 20, 10, 20))
        self.assertTrue(close(student.allocate_household_tasks(10, 0, 0, "time_aware"), 0, 0, 10))
        self.assertTrue(close(student.allocate_household_tasks(0, 5, 5, "equal"), 0, 0, 0))

    def test_invariants(self):
        rng = random.Random(1)
        for _ in range(200):
            task, fa, fb = rng.uniform(0, 60), rng.uniform(0, 40), rng.uniform(0, 40)
            for policy in POLICIES:
                r = student.allocate_household_tasks(task, fa, fb, policy)
                with self.subTest(task=task, fa=fa, fb=fb, policy=policy):
                    self.assertTrue(-1e-9 <= r["a"] <= fa + 1e-9 and -1e-9 <= r["b"] <= fb + 1e-9)
                    self.assertGreaterEqual(r["unmet"], -1e-9)
                    self.assertAlmostEqual(r["a"] + r["b"] + r["unmet"], task)
                    if policy != "equal":
                        self.assertAlmostEqual(r["unmet"], max(0.0, task - fa - fb))
                    if policy == "fairness" and task < fa + fb:
                        la, lb = fa - r["a"], fb - r["b"]
                        self.assertTrue(abs(la - lb) < 1e-9 or min(r["a"], r["b"]) < 1e-9)

    def test_errors(self):
        for args in [(10, -1, 5, "equal"), (-1, 5, 5, "equal"), (10, 5, 5, "random")]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    student.allocate_household_tasks(*args)


if __name__ == "__main__":
    unittest.main()
