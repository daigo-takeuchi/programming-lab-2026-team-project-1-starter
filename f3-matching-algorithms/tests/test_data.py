"""F-3：教員提供のデータ・評価・環境のテスト（学生の関数を使わないので、最初から成功する）

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_data -v
"""

import unittest

import careerenv
import lifeenv
import matchbench
import matchdata
import socialenv


class TestData(unittest.TestCase):

    def test_tiny_and_population(self):
        a, b = matchdata.load_participants()
        self.assertEqual([p["id"] for p in a], ["A1", "A2", "A3", "A4", "A5"])
        self.assertEqual(matchdata.validate_participants(a + b), [])
        ga, gb = matchdata.generate_population(30, 20, seed=1)
        self.assertEqual((len(ga), len(gb)), (30, 20))
        self.assertEqual(matchdata.validate_participants(ga + gb), [])
        self.assertEqual(matchdata.generate_population(5, 5, seed=2), matchdata.generate_population(5, 5, seed=2))
        self.assertNotEqual(matchdata.generate_population(5, 5, seed=2), matchdata.generate_population(5, 5, seed=3))
        self.assertTrue(all("gender" not in p and "sex" not in p for p in ga + gb))

    def test_public_tables(self):
        tu = {r["activity_code"]: r["minutes_per_day"] for r in matchdata.load_public_table("time_use_2021")}
        self.assertEqual(tu["primary"] + tu["secondary"] + tu["tertiary"], 24 * 60)
        self.assertEqual(tu["sleep"], 474)
        self.assertEqual(matchdata.wage_reference(28), 27.94)
        self.assertEqual(len(matchdata.load_public_table("household_expenses_2025")), 33)
        with self.assertRaises(ValueError):
            matchdata.load_public_table("secret")

    def test_choice_data(self):
        rows = matchdata.generate_choice_data(30, seed=1)
        self.assertEqual(rows, matchdata.generate_choice_data(30, seed=1))
        self.assertTrue(all(r["liked"] in (0, 1) for r in rows))
        with self.assertRaises(FileNotFoundError):
            matchdata.load_speed_dating_csv("data/optional/not_here.csv")


class TestBench(unittest.TestCase):

    def test_blocking_and_metrics(self):
        pa = {"a1": ["b1", "b2"], "a2": ["b1"]}
        pb = {"b1": ["a2", "a1"], "b2": ["a1"]}
        self.assertEqual(matchbench.blocking_pairs({"a1": "b1"}, pa, pb), [("a2", "b1")])
        self.assertEqual(matchbench.blocking_pairs({"a1": "b2", "a2": "b1"}, pa, pb), [])
        m = matchbench.matching_metrics({"a1": "b2", "a2": "b1"}, pa, pb)
        self.assertEqual((m["pairs"], m["match_rate_all"], m["mean_rank_a"], m["blocking_pairs"]), (2, 1.0, 1.5, 0))
        self.assertEqual(matchbench.check_one_to_one({"a1": "b1", "a2": "b1"}, pa, pb)[:1], ["同じ b が 2 人以上の a とマッチングしています"])
        self.assertEqual(matchbench.random_matching(pa, pb, 3), matchbench.random_matching(pa, pb, 3))

    def test_quantile_and_size(self):
        self.assertEqual(matchbench.quantile([1, 2, 3, 4, 5], 0.5), 3)
        self.assertAlmostEqual(matchbench.quantile([0, 10], 0.9), 9.0)
        with self.assertRaises(ValueError):
            matchbench.check_size(301)
        matchbench.check_size(1000, allow_large=True)


class TestEnvironments(unittest.TestCase):

    def test_lifeenv(self):
        self.assertAlmostEqual(lifeenv.SLEEP_H, 55.3)
        hh = lifeenv.make_household(*[g[0] for g in matchdata.load_participants()])
        fa, fb = lifeenv.free_hours(hh["base"])
        self.assertGreater(fa, 0)
        e1 = lifeenv.generate_events(1, 36)
        self.assertEqual(e1, lifeenv.generate_events(1, 36))
        self.assertTrue(6 <= lifeenv.first_event_start(e1) <= 18)
        sc = lifeenv.make_scenarios(4, 24, seed=1)
        self.assertEqual(sc, lifeenv.make_scenarios(4, 24, seed=1))
        self.assertIsNone(lifeenv.first_event_start([]))
        cond, info = lifeenv.apply_strategy({**hh["base"], "task_hours": 200.0}, hh["base"], lifeenv.STRATEGIES["external_support"])
        self.assertEqual(info["support_hours"], 10.0)
        self.assertGreater(cond["extra_expense"], 0)
        self.assertEqual(lifeenv.choose_policy({"allocation": "adaptive"}, 30, 5), "time_aware")

    def test_career_and_social(self):
        jobs = careerenv.make_jobs(12, seed=1)
        self.assertEqual(len({j["soc_code"] for j in jobs}), 12)
        self.assertTrue(all(len(j["required"]) == 3 for j in jobs))
        s = careerenv.make_seekers(1, seed=1)[0]
        self.assertEqual(careerenv.learn_skill(s, "Programming", 9)["skills"]["Programming"], 7.0)
        g, f, c = socialenv.make_social_graph(30, seed=1)
        self.assertTrue(all(u not in vs and all(u in g[v] for v in vs) for u, vs in g.items()))
        g2 = {k: set(v) for k, v in socialenv.TINY_GRAPH.items()}
        self.assertFalse(socialenv.add_edge(g2, "u1", "u1"))
        self.assertFalse(socialenv.add_edge(g2, "u1", "u2"))


if __name__ == "__main__":
    unittest.main()
