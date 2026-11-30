"""F-3：レジリエンスの評価（F3-L2-4）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_resilience -v
"""

import unittest

from tests.notebook_tasks import student


class TestResilience(unittest.TestCase):

    def test_cases(self):
        r = student.calculate_resilience([1.0, 1.0, 0.7, 0.8, 0.96, 1.0], 1.0, 2)
        self.assertEqual((r["recovered"], r["recovery_time"]), (True, 2))
        self.assertAlmostEqual(r["cumulative_loss"], 0.54)
        self.assertAlmostEqual(r["max_drop"], 0.3)
        self.assertAlmostEqual(r["min_value"], 0.7)
        r = student.calculate_resilience([1.0, 0.99, 1.0], 1.0, 1)                      # 低下なし（基準の線より上）
        self.assertEqual((r["recovered"], r["recovery_time"]), (True, 0))
        self.assertAlmostEqual(r["cumulative_loss"], 0.01)
        r = student.calculate_resilience([1.0, 0.5, 0.96], 1.0, 1)                      # すぐ回復
        self.assertEqual((r["recovered"], r["recovery_time"]), (True, 1))
        r = student.calculate_resilience([1.0, 0.5, 0.6, 0.7], 1.0, 1)                  # 未回復
        self.assertEqual((r["recovered"], r["recovery_time"]), (False, None))
        r = student.calculate_resilience([1.0, 0.5, 1.0, 0.5, 0.5], 1.0, 1)             # 2 回下がる
        self.assertEqual(r["recovery_time"], 1)
        self.assertAlmostEqual(r["cumulative_loss"], 1.5)
        r = student.calculate_resilience([1.0, 0.8, 1.2], 1.0, 1)                       # 上回った月で打ち消さない
        self.assertAlmostEqual(r["cumulative_loss"], 0.2)
        r = student.calculate_resilience([0.8, 0.76, 0.8], 0.8, 1, threshold=0.9)       # 基準値と threshold
        self.assertEqual(r["recovery_time"], 0)
        r = student.calculate_resilience([1.0, 0.9, 0.9], 1.0, 0, threshold=0.92)       # start = 0
        self.assertEqual((r["recovered"], r["recovery_time"]), (False, None))

    def test_errors(self):
        for args in [([1.0], 1.0, 1), ([1.0], 1.0, -1), ([1.0], 0.0, 0), ([], 1.0, 0)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    student.calculate_resilience(*args)


if __name__ == "__main__":
    unittest.main()
