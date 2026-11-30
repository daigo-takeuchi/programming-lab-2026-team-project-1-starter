"""F-3：イベントの適用（F3-L2-3）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_events -v
"""

import copy
import unittest

import lifeenv
from tests.common import BASE
from tests.notebook_tasks import student


class TestEvents(unittest.TestCase):

    def test_period(self):
        loss = lifeenv.make_event("job_loss_a", 3, 2)
        self.assertEqual([student.apply_life_event(BASE, loss, t)["income_a"] for t in range(7)],
                         [250_000, 250_000, 250_000, 150_000, 150_000, 250_000, 250_000])
        one = lifeenv.make_event("unexpected_expense", 0, 1, size=200_000)
        self.assertEqual([student.apply_life_event(BASE, one, t)["extra_expense"] for t in range(3)], [200_000, 0, 0])
        rise = lifeenv.make_event("price_rise", 2, None)
        self.assertEqual([student.apply_life_event(BASE, rise, t)["essential"] for t in (1, 2, 50)], [150_000, 162_000, 162_000])

    def test_effects_and_types(self):
        ill = lifeenv.make_event("illness_b", 0, 2)
        c = student.apply_life_event(BASE, ill, 1)
        self.assertEqual((c["income_b"], c["free_loss_b"], c["income_a"]), (140_000, 25.0, 250_000))
        self.assertIsInstance(c["income_b"], int)
        c = student.apply_life_event(dict(BASE, task_hours=5.0), {"type": "x", "start": 0, "duration": 1, "multiply": {}, "add": {"task_hours": -10.0}}, 0)
        self.assertEqual(c["task_hours"], 0)
        c = student.apply_life_event(BASE, {"type": "x", "start": 0, "duration": 1, "multiply": {"income_a": 0.0}, "add": {"extra_expense": 1000}}, 0)
        self.assertEqual((c["income_a"], c["extra_expense"]), (0, 1000))

    def test_combined_events(self):
        events = [lifeenv.make_event("job_loss_a", 0, 3), lifeenv.make_event("income_cut_b", 1, 1), lifeenv.make_event("care_burden", 2, None)]
        c = dict(BASE)
        for e in events:
            c = student.apply_life_event(c, e, 2)
        self.assertEqual((c["income_a"], c["income_b"], c["task_hours"]), (150_000, 200_000, 42.0))

    def test_errors_and_unchanged(self):
        before = copy.deepcopy(BASE)
        out = student.apply_life_event(BASE, lifeenv.make_event("job_loss_a", 0, 1), 0)
        self.assertEqual(BASE, before)
        self.assertIsNot(student.apply_life_event(BASE, lifeenv.make_event("job_loss_a", 9, 1), 0), BASE)
        self.assertNotEqual(out, BASE)
        bad = [{"type": "x", "start": -1, "duration": 1, "multiply": {}, "add": {}},
               {"type": "x", "start": 0, "duration": 0, "multiply": {}, "add": {}},
               {"type": "x", "start": 0.5, "duration": 1, "multiply": {}, "add": {}},
               {"type": "x", "start": 0, "duration": 1, "multiply": {"bonus": 2}, "add": {}},
               {"type": "x", "start": 0, "duration": 1, "multiply": {}, "add": {"bonus": 2}}]
        for e in bad:
            with self.subTest(event=e):
                with self.assertRaises(ValueError):
                    student.apply_life_event(BASE, e, 0)


if __name__ == "__main__":
    unittest.main()
