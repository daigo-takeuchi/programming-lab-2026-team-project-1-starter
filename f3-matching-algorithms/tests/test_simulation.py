"""F-3：Life Quest の統合（F3-L3-1 simulate_household・F3-L3-2 compare_strategies）のテスト

実行（f3-matching-algorithms ディレクトリで）:  python -m unittest tests.test_simulation -v
"""

import copy
import statistics
import unittest

import lifeenv
from tests.common import household, scenarios
from tests.notebook_tasks import student

NP = lifeenv.STRATEGIES["no_preparation"]


class TestSimulateHousehold(unittest.TestCase):

    def test_basic_flow(self):
        rec = student.simulate_household(household(), [], 3, NP)
        self.assertEqual([r["t"] for r in rec], [0, 1, 2])
        self.assertEqual([r["savings"] for r in rec], [340_000, 580_000, 820_000])
        self.assertTrue(all(r["life_function"] == 1.0 for r in rec))
        rec = student.simulate_household(household(), [lifeenv.make_event("job_loss_a", 1, 2)], 4, NP)
        self.assertEqual([r["income_total"] for r in rec], [450_000, 350_000, 350_000, 450_000])
        self.assertEqual(student.simulate_household(household(), [], 0, NP), [])

    def test_shortfall_and_unmet_recorded(self):
        hh = household(savings=0, income_a=100_000, income_b=0, work_a=60.0, work_b=60.0, task_hours=40.0)
        rec = student.simulate_household(hh, [lifeenv.make_event("unexpected_expense", 1, 1, size=200_000)], 3, NP)
        self.assertEqual(rec[0]["month_shortfall"], 110_000)
        self.assertEqual(rec[1]["month_shortfall"], 310_000)
        self.assertEqual(rec[-1]["shortfall_total"], 530_000)
        fa, fb = lifeenv.free_hours(hh["base"])
        self.assertAlmostEqual(rec[0]["unmet_hours"], max(0.0, 40.0 - min(20.0, fa) - min(20.0, fb)))

    def test_strategy_matches_teacher_pipeline(self):
        sc = scenarios(3, 24, seed=8)
        for s in sc:
            for name, strat in lifeenv.STRATEGIES.items():
                rec = student.simulate_household(s["household"], s["events"], 24, strat)
                with self.subTest(strategy=name):
                    self.assertEqual(len(rec), 24)
                    self.assertTrue(all(0.0 <= r["life_function"] <= 1.0 for r in rec))
                    self.assertTrue(all(r["savings"] >= 0 and r["unmet_hours"] >= -1e-9 for r in rec))
                    if name == "external_support":
                        self.assertLessEqual(statistics.mean(r["unmet_hours"] for r in rec),
                                             statistics.mean(r["unmet_hours"] for r in student.simulate_household(s["household"], s["events"], 24, NP)) + 1e-9)

    def test_inputs_unchanged(self):
        hh = household()
        events = [lifeenv.make_event("care_burden", 0, 2)]
        before = copy.deepcopy((hh, events))
        student.simulate_household(hh, events, 5, lifeenv.STRATEGIES["combined"])
        self.assertEqual((hh, events), before)


class TestCompareStrategies(unittest.TestCase):

    def test_keys_and_ranges(self):
        sc = scenarios(5, 24, seed=9)
        res = student.compare_strategies(sc, lifeenv.STRATEGIES, 24)
        self.assertEqual(set(res), set(lifeenv.STRATEGIES))
        keys = {"n", "mean_life", "mean_loss", "median_loss", "p90_loss", "shortfall_rate", "unrecovered_rate", "mean_unmet_hours", "mean_final_savings"}
        for name, v in res.items():
            with self.subTest(strategy=name):
                self.assertEqual(set(v), keys)
                self.assertEqual(v["n"], 5)
                self.assertTrue(0 <= v["shortfall_rate"] <= 1 and 0 <= v["unrecovered_rate"] <= 1)
                self.assertLessEqual(v["median_loss"], v["p90_loss"] + 1e-12)

    def test_matches_individual_runs(self):
        sc = scenarios(4, 24, seed=10)
        res = student.compare_strategies(sc, {"np": NP}, 24)["np"]
        losses, finals = [], []
        for s in sc:
            rec = student.simulate_household(s["household"], s["events"], 24, NP)
            w = [r["life_function"] for r in rec]
            start = lifeenv.first_event_start(s["events"])
            losses.append(student.calculate_resilience(w, statistics.mean(w[:start]), start)["cumulative_loss"])
            finals.append(rec[-1]["savings"])
        self.assertAlmostEqual(res["mean_loss"], statistics.mean(losses))
        self.assertAlmostEqual(res["mean_final_savings"], statistics.mean(finals))

    def test_common_random_numbers_and_independence(self):
        sc = scenarios(4, 24, seed=11)
        before = copy.deepcopy(sc)
        a = student.compare_strategies(sc, {"x": NP, "y": NP}, 24)
        self.assertEqual(a["x"], a["y"])                    # 同じ戦略なら、順番に関係なく同じ結果（状態を共有しない）
        self.assertEqual(sc, before)                        # シナリオ（世帯・イベントの列）を変えない
        b = student.compare_strategies(sc, {"y": NP}, 24)
        self.assertEqual(a["y"], b["y"])

    def test_rates_use_number_of_scenarios(self):
        poor = household(savings=0, income_a=50_000, income_b=0)
        sc = [{"household": poor, "events": [lifeenv.make_event("care_burden", 2, None)]} for _ in range(3)]
        r = student.compare_strategies(sc, {"np": NP}, 6)["np"]
        self.assertEqual(r["n"], 3)
        self.assertEqual(r["shortfall_rate"], 1.0)
        self.assertTrue(0.0 <= r["unrecovered_rate"] <= 1.0)

    def test_no_events(self):
        sc = [{"household": household(), "events": []}]
        r = student.compare_strategies(sc, {"np": NP}, 12)["np"]
        self.assertEqual((r["mean_loss"], r["unrecovered_rate"]), (0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
