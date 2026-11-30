"""F-3：Level 1 の希望順位・Greedy・Gale–Shapley（F3-L1-4〜6）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_matching -v
安定性は matchbench.blocking_pairs で、提案側最適は「すべての安定マッチングを列挙して比べる」方法（小さな問題だけ）で確かめる。
"""

import copy
import unittest

import matchbench
import matchdata
from tests.common import all_stable_matchings, random_prefs, tiny
from tests.notebook_tasks import student


class TestPreferences(unittest.TestCase):

    def test_tiny(self):
        a, b = tiny()
        pa, pb = student.build_preference_lists(a, b)
        self.assertEqual(pa["A1"], ["B1", "B4", "B2", "B3", "B5"])
        self.assertEqual(pa["A5"], [])
        self.assertEqual(pb["B2"], ["A3", "A2", "A5", "A1", "A4"])
        self.assertEqual(sorted(pa), ["A1", "A2", "A3", "A4", "A5"])

    def test_hard_constraints_and_order(self):
        ga, gb = matchdata.generate_population(12, 12, seed=5, acceptable_rate=0.5)
        pa, pb = student.build_preference_lists(ga, gb)
        by_id = {p["id"]: p for p in ga + gb}
        for pid, lst in list(pa.items()) + list(pb.items()):
            p = by_id[pid]
            self.assertTrue(set(lst) <= set(p["acceptable_candidates"]))
            scores = [student.compatibility_score(p, by_id[c]) for c in lst]
            self.assertTrue(all(s >= p["preferences"]["min_score"] for s in scores))
            self.assertTrue(all((-scores[i], lst[i]) < (-scores[i + 1], lst[i + 1]) for i in range(len(lst) - 1)))
            others = gb if p["group"] == "A" else ga
            missing = [q["id"] for q in others if q["id"] in p["acceptable_candidates"] and q["id"] not in lst
                       and student.compatibility_score(p, q) >= p["preferences"]["min_score"]]
            self.assertEqual(missing, [])

    def test_errors_and_inputs_unchanged(self):
        a, b = tiny()
        before = copy.deepcopy((a, b))
        student.build_preference_lists(a, b)
        self.assertEqual((a, b), before)
        with self.assertRaises(ValueError):
            student.build_preference_lists([a[0], a[0]], b)
        pa, _ = student.build_preference_lists([dict(a[0], acceptable_candidates=["B2"])], b)
        self.assertEqual(pa["A1"], ["B2"])


class TestGreedy(unittest.TestCase):

    def test_tiny(self):
        pa, pb = student.build_preference_lists(*tiny())
        self.assertEqual(student.greedy_matching(pa, pb), {"A1": "B1", "A2": "B2", "A3": "B3", "A4": "B4"})
        self.assertEqual(student.greedy_matching(pa, pb, order=["A3", "A2", "A1", "A4", "A5"])["A3"], "B2")

    def test_properties(self):
        for seed in range(30):
            pa, pb = random_prefs(6, 5, seed)
            m = student.greedy_matching(pa, pb)
            with self.subTest(seed=seed):
                self.assertEqual(matchbench.check_one_to_one(m, pa, pb), [])
                used = set(m.values())
                for a in pa:                            # 未成立の a には、空いていて相互に受け入れ可能な b が残っていない
                    if a not in m:
                        self.assertFalse(any(b not in used and a in pb[b] for b in pa[a]))
        self.assertEqual(student.greedy_matching({}, {}), {})


class TestStable(unittest.TestCase):

    def test_tiny(self):
        pa, pb = student.build_preference_lists(*tiny())
        m, proposals = student.stable_matching(pa, pb)
        self.assertEqual(m, {"A1": "B1", "A2": "B3", "A3": "B2", "A4": "B4"})
        self.assertEqual(proposals, 5)
        self.assertEqual(student.stable_matching(pb, pa), ({"B1": "A1", "B2": "A3", "B3": "A2", "B4": "A4"}, 9))

    def test_stable_and_proposer_optimal(self):
        for seed in range(40):
            pa, pb = random_prefs(5, 5, seed, accept=0.7)
            before = copy.deepcopy((pa, pb))
            m, proposals = student.stable_matching(pa, pb)
            with self.subTest(seed=seed):
                self.assertEqual((pa, pb), before)
                self.assertEqual(matchbench.check_one_to_one(m, pa, pb), [])
                self.assertEqual(matchbench.blocking_pairs(m, pa, pb), [])
                self.assertLessEqual(proposals, sum(len(v) for v in pa.values()))
                stable = all_stable_matchings(pa, pb)
                rank = matchbench.rank_index(pa)
                for a in pa:                              # 提案側にとって、すべての安定マッチングの中で最良
                    best = min((s[a] for s in stable if a in s), key=lambda b: rank[a][b], default=None)
                    self.assertEqual(m.get(a), best)

    def test_unbalanced_and_empty(self):
        pa, pb = random_prefs(8, 3, 1, accept=1.0)
        m, _ = student.stable_matching(pa, pb)
        self.assertEqual(len(m), 3)
        self.assertEqual(student.stable_matching({"a": []}, {"b": ["a"]}), ({}, 0))
        self.assertEqual(student.stable_matching({}, {}), ({}, 0))


if __name__ == "__main__":
    unittest.main()
