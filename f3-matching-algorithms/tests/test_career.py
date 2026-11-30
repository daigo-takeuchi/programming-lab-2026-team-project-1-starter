"""F-3：Career Match（選択）calculate_skill_gap・recommend_jobs・capacity_stable_matching のテスト。未実装ならスキップ

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_career -v
"""

import copy
import unittest

import careerenv
from tests.notebook_tasks import student

JOBS = [{"job_id": "J1", "skills": {"py": 4, "sql": 2}, "required": {"py": 3}, "hours": 40},
        {"job_id": "J2", "skills": {"py": 1, "sql": 4}, "required": {"sql": 3}, "hours": 40},
        {"job_id": "J3", "skills": {"py": 4, "sql": 1}, "required": {"py": 3}, "hours": 50},
        {"job_id": "J4", "skills": {"py": 2}, "required": {}, "hours": 40}]


class TestSkillGap(unittest.TestCase):

    def test_gap(self):
        self.assertEqual(student.calculate_skill_gap({"a": 4.0, "b": 3.0}, {"a": 2.5, "c": 4}), {"a": 1.5, "b": 3.0})
        self.assertEqual(student.calculate_skill_gap({"a": 2.0}, {"a": 5.0}), {"a": 0})
        self.assertEqual(student.calculate_skill_gap({}, {"a": 1}), {})
        with self.assertRaises(ValueError):
            student.calculate_skill_gap({"a": -1}, {})
        with self.assertRaises(ValueError):
            student.calculate_skill_gap({"a": 1}, {"a": -1})


class TestRecommendJobs(unittest.TestCase):

    def test_hard_constraints(self):
        seeker = {"skills": {"py": 4, "sql": 1}, "max_hours": 45}
        self.assertEqual([j for j, _ in student.recommend_jobs(seeker, JOBS, 5)], ["J1", "J4"])
        seeker2 = {"skills": {"py": 4, "sql": 3}, "max_hours": 45}
        self.assertEqual([j for j, _ in student.recommend_jobs(seeker2, JOBS, 5)], ["J1", "J4", "J2"])   # cosine：J4 0.8・J2 0.776
        self.assertEqual(len(student.recommend_jobs(seeker2, JOBS, 1)), 1)
        self.assertEqual(student.recommend_jobs({"skills": {}, "max_hours": 10}, JOBS, 3), [])

    def test_real_profiles(self):
        jobs, seekers = careerenv.make_jobs(24, seed=2), careerenv.make_seekers(15, seed=2)
        before = copy.deepcopy((jobs, seekers))
        for s in seekers:
            recs = student.recommend_jobs(s, jobs, 30)
            ok = {j["job_id"] for j in jobs if careerenv.is_eligible(s, j)}
            self.assertEqual({j for j, _ in recs}, ok)
            self.assertEqual(recs, sorted(recs, key=lambda x: (-x[1], x[0])))
        self.assertEqual((jobs, seekers), before)


class TestCapacityMatching(unittest.TestCase):
    PS = {"s1": ["X", "Y"], "s2": ["X", "Y"], "s3": ["X"], "s4": ["Y"]}
    PJ = {"X": ["s3", "s1", "s2"], "Y": ["s2", "s1", "s4"]}

    def test_examples(self):
        self.assertEqual(student.capacity_stable_matching(self.PS, self.PJ, {"X": 2, "Y": 1})[0], {"X": ["s3", "s1"], "Y": ["s2"]})
        self.assertEqual(student.capacity_stable_matching(self.PS, self.PJ, {"X": 0, "Y": 1})[0], {"X": [], "Y": ["s2"]})
        self.assertEqual(student.capacity_stable_matching(self.PS, self.PJ, {"X": 3, "Y": 3})[0], {"X": ["s3", "s1", "s2"], "Y": ["s4"]})
        with self.assertRaises(ValueError):
            student.capacity_stable_matching(self.PS, self.PJ, {"X": -1, "Y": 1})

    def test_capacity_and_stability(self):
        import random
        for seed in range(25):
            rng = random.Random(seed)
            ss, js = [f"s{i}" for i in range(7)], [f"j{i}" for i in range(3)]
            ps = {s: rng.sample(js, rng.randint(0, 3)) for s in ss}
            pj = {j: rng.sample(ss, rng.randint(0, 7)) for j in js}
            cap = {j: rng.randint(0, 3) for j in js}
            assign, _ = student.capacity_stable_matching(ps, pj, cap)
            with self.subTest(seed=seed):
                placed = [s for lst in assign.values() for s in lst]
                self.assertEqual(len(placed), len(set(placed)))
                for j, lst in assign.items():
                    self.assertLessEqual(len(lst), cap[j])
                    self.assertTrue(all(j in ps[s] and s in pj[j] for s in lst))
                    self.assertEqual(lst, sorted(lst, key=pj[j].index))
                where = {s: j for j, lst in assign.items() for s in lst}
                for s in ss:                                    # Blocking pair がない
                    for j in ps[s]:
                        if where.get(s) == j:
                            break
                        if s in pj[j] and cap[j] > 0:
                            full = len(assign[j]) >= cap[j]
                            worst = assign[j][-1] if assign[j] else None
                            self.assertFalse(not full or pj[j].index(s) < pj[j].index(worst), f"blocking {s}-{j}")


if __name__ == "__main__":
    unittest.main()
