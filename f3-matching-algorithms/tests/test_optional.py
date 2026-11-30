"""F-3：Life ルートと共通（選択）predict_mutual_choice・adaptive_cooperation・pareto_front のテスト。未実装ならスキップ

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_optional -v
"""

import unittest

import matchdata
from tests.notebook_tasks import student


class TestPrediction(unittest.TestCase):

    def test_simple_and_split(self):
        rows = [{"x": 0.0, "liked": 0}, {"x": 0.1, "liked": 0}, {"x": 0.9, "liked": 1}, {"x": 1.0, "liked": 1}]
        p = student.predict_mutual_choice(rows, [{"x": 0.0}, {"x": 1.0}], ["x"])
        self.assertTrue(0 < p[0] < 0.5 < p[1] < 1)
        self.assertEqual(student.predict_mutual_choice(rows, [], ["x"]), [])
        data = matchdata.generate_choice_data(80, seed=5)
        people = sorted({r["person_id"] for r in data})
        test_people = set(people[::4])
        train = [r for r in data if r["person_id"] not in test_people]
        test = [r for r in data if r["person_id"] in test_people]
        probs = student.predict_mutual_choice(train, test, ["interest_sim", "value_sim", "age_gap"])
        pos = [q for q, r in zip(probs, test) if r["liked"] == 1]
        neg = [q for q, r in zip(probs, test) if r["liked"] == 0]
        auc = sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))
        self.assertGreater(auc, 0.6)
        self.assertEqual(probs, student.predict_mutual_choice(train, test, ["interest_sim", "value_sim", "age_gap"]))


class TestCooperation(unittest.TestCase):

    def test_rules(self):
        self.assertTrue(student.adaptive_cooperation([], []))
        self.assertTrue(student.adaptive_cooperation([False], [0.9]))
        self.assertTrue(student.adaptive_cooperation([True, False, False], [1.0, 0.2, 0.1]))
        self.assertFalse(student.adaptive_cooperation([True, False, False], [1.0, 0.9, 0.8]))
        self.assertTrue(student.adaptive_cooperation([False, False, True], [0.9, 0.9, 0.9]))
        self.assertTrue(student.adaptive_cooperation([False, False], [0.9, 0.4]))
        self.assertFalse(student.adaptive_cooperation([False, False], [0.6, 0.6], capacity_threshold=0.6))
        with self.assertRaises(ValueError):
            student.adaptive_cooperation([True], [])


class TestPareto(unittest.TestCase):

    def test_front(self):
        self.assertEqual(student.pareto_front([(1, 5), (2, 4), (2, 2), (0, 6), (1, 5)]), [0, 1, 3, 4])
        self.assertEqual(student.pareto_front([]), [])
        self.assertEqual(student.pareto_front([(1, 1, 1)]), [0])
        self.assertEqual(student.pareto_front([(1, 2), (2, 1), (0, 0)]), [0, 1])


if __name__ == "__main__":
    unittest.main()
