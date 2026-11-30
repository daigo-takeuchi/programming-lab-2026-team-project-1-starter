"""F-3：Level 1 の類似度・適合性・Top-K 推薦（F3-L1-1〜3）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_similarity -v
"""

import math
import unittest

import matchdata
from tests.common import tiny
from tests.notebook_tasks import student


class TestSimilarity(unittest.TestCase):

    def test_jaccard(self):
        self.assertAlmostEqual(student.similarity_score({"a", "b"}, {"b", "c"}), 1 / 3)
        self.assertAlmostEqual(student.similarity_score(["a", "b"], ["a", "b"]), 1.0)
        self.assertEqual(student.similarity_score(set(), set()), 0.0)
        self.assertEqual(student.similarity_score({"a"}, set()), 0.0)
        self.assertAlmostEqual(student.similarity_score({"a", "b", "c", "d"}, {"a"}), 0.25)   # 分母は和集合

    def test_cosine(self):
        self.assertAlmostEqual(student.similarity_score({"x": 1, "y": 0}, {"x": 1, "y": 1}, "cosine"), 1 / math.sqrt(2))
        self.assertAlmostEqual(student.similarity_score({"x": 2}, {"x": 5}, "cosine"), 1.0)
        self.assertEqual(student.similarity_score({"x": 0, "y": 0}, {"x": 1}, "cosine"), 0.0)
        self.assertEqual(student.similarity_score({"x": 1}, {"y": 1}, "cosine"), 0.0)
        self.assertAlmostEqual(student.similarity_score({"x": 3, "y": 4}, {"x": 4, "y": 3}, "cosine"), 24 / 25)

    def test_profile_and_errors(self):
        self.assertAlmostEqual(student.similarity_score({"m": 0.8, "s": 0.5}, {"m": 0.6, "s": 0.5, "t": 1.0}, "profile"), 0.9)
        self.assertEqual(student.similarity_score({"m": 1.0}, {"s": 1.0}, "profile"), 0.0)
        with self.assertRaises(ValueError):
            student.similarity_score({"a"}, {"a"}, "euclid")
        x = {"a", "b"}
        student.similarity_score(x, {"c"})
        self.assertEqual(x, {"a", "b"})


class TestCompatibility(unittest.TestCase):

    def test_tiny_values(self):
        a, b = tiny()
        self.assertAlmostEqual(student.compatibility_score(a[0], b[0]), 0.905)
        self.assertAlmostEqual(student.compatibility_score(a[0], b[0], {"interest": 1, "lifestyle": 0, "values": 0, "age": 0}), 0.75)
        self.assertAlmostEqual(student.compatibility_score(a[0], b[0], {"interest": 0, "lifestyle": 0, "values": 0, "age": 1}), 1.0)
        self.assertAlmostEqual(student.compatibility_score(a[0], b[4], {"interest": 0, "lifestyle": 0, "values": 0, "age": 1}), 0.4)  # 38 歳は 32 から 6 歳

    def test_asymmetric_and_range(self):
        ga, gb = matchdata.generate_population(15, 15, seed=4)
        diffs = 0
        for p in ga:
            for q in gb:
                s = student.compatibility_score(p, q)
                self.assertTrue(0 <= s <= 1 + 1e-12)
                diffs += abs(s - student.compatibility_score(q, p)) > 1e-9
        self.assertGreater(diffs, 0)


class TestTopK(unittest.TestCase):

    def test_order_ties_exclude(self):
        scores = {"B1": 0.9, "B2": 0.9, "B3": 0.5, "B4": 0.95, "B5": 0.1}
        self.assertEqual(student.recommend_top_k(scores, 3), [("B4", 0.95), ("B1", 0.9), ("B2", 0.9)])
        self.assertEqual(student.recommend_top_k(scores, 2, exclude={"B4", "B1"}), [("B2", 0.9), ("B3", 0.5)])
        self.assertEqual(student.recommend_top_k(scores, 99), sorted(scores.items(), key=lambda cs: (-cs[1], cs[0])))
        self.assertEqual(student.recommend_top_k(scores, 0), [])
        self.assertEqual(student.recommend_top_k({}, 3), [])
        self.assertEqual(student.recommend_top_k({"x": 1}, 1, exclude={"x"}), [])
        with self.assertRaises(ValueError):
            student.recommend_top_k(scores, 2.0)
        self.assertEqual(scores["B5"], 0.1)


if __name__ == "__main__":
    unittest.main()
