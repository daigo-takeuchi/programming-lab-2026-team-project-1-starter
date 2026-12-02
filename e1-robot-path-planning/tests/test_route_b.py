"""Route B（動的な環境・再計画）のテスト"""

import math
import unittest

import pathdata
import pathenv
import pathsim
from tests.common import close
from tests.notebook_tasks import student

FREE, OCC, UNK = pathenv.FREE, pathenv.OCCUPIED, pathenv.UNKNOWN
G5 = pathenv.GridMap([[0] * 5 for _ in range(5)], resolution=1.0)


def planner(g, a, b, conn):
    return student.astar_path(g, a, b, conn, "manhattan" if conn == 4 else "octile")


class TestObserve(unittest.TestCase):
    def test_range(self):
        true = G5.with_cells({(2, 3): OCC, (0, 0): OCC, (3, 3): OCC})
        known, changed = student.update_observed_map(G5, true, (2, 2), 1.0)
        self.assertEqual(changed, [(2, 3)])
        self.assertEqual((known.value((2, 3)), known.value((0, 0)), known.value((3, 3))), (OCC, FREE, FREE))
        known, changed = student.update_observed_map(G5, true, (2, 2), math.sqrt(2))     # 斜めの (3,3) も見える（距離 √2 以下）
        self.assertEqual(changed, [(2, 3), (3, 3)])
        known, changed = student.update_observed_map(G5, true, (2, 2), 0.5)
        self.assertEqual((changed, known), ([], G5))

    def test_unknown_and_disappear(self):
        known0 = G5.with_cells({(0, 1): UNK, (1, 1): OCC})
        true = G5.with_cells({(0, 1): OCC})
        known, changed = student.update_observed_map(known0, true, (0, 0), 1.5)
        self.assertEqual(changed, [(0, 1), (1, 1)])
        self.assertEqual((known.value((0, 1)), known.value((1, 1))), (OCC, FREE))

    def test_edge_and_sorted(self):
        true = G5.with_cells({(4, 4): OCC, (4, 3): OCC, (3, 4): OCC})
        known, changed = student.update_observed_map(G5, true, (4, 4), 2.0)
        self.assertEqual(changed, [(3, 4), (4, 3), (4, 4)])
        self.assertEqual(known.value((4, 4)), OCC)

    def test_inputs_unchanged_and_invalid(self):
        true = G5.with_cells({(2, 3): OCC})
        known0 = G5.with_cells({})
        student.update_observed_map(known0, true, (2, 2), 3)
        self.assertEqual(known0, G5)
        with self.assertRaises(ValueError):
            student.update_observed_map(G5, true, (2, 2), -0.1)


class TestReplanPolicy(unittest.TestCase):
    K = G5.with_cells({(0, 2): OCC, (1, 2): UNK})

    def test_policies(self):
        self.assertFalse(student.should_replan("fixed", 3, [(0, 1), (0, 2)], self.K))
        self.assertTrue(student.should_replan("on_change", 0, [(0, 1), (0, 2)], self.K))
        self.assertTrue(student.should_replan("on_change", 3, [(1, 2)], self.K))           # 不明も「FREE でない」
        self.assertFalse(student.should_replan("on_change", 3, [(1, 1), (2, 2)], self.K))
        self.assertFalse(student.should_replan("on_change", 3, [], self.K))
        self.assertFalse(student.should_replan("periodic", 0, [], self.K, 5))
        self.assertTrue(student.should_replan("periodic", 10, [], self.K, 5))
        self.assertFalse(student.should_replan("periodic", 6, [], self.K, 5))
        self.assertTrue(student.should_replan("periodic", 3, [], self.K, 1))
        self.assertTrue(student.should_replan("periodic", 5, [], self.K))                  # 既定の period = 5
        for bad in ("magic", None):
            with self.assertRaises(ValueError):
                student.should_replan(bad, 1, [], self.K)
        with self.assertRaises(ValueError):
            student.should_replan("periodic", 1, [], self.K, 0)

    def test_replan(self):
        K = G5.with_cells({(0, 2): OCC})
        p = student.replan_route(K, (0, 1), (0, 3), planner)
        self.assertEqual((p[0], p[-1], len(p)), ((0, 1), (0, 3), 5))
        self.assertNotIn((0, 2), p)
        self.assertEqual(student.replan_route(K, (4, 4), (4, 4), planner), [(4, 4)])
        self.assertIsNone(student.replan_route(K, (0, 1), (0, 2), planner))
        self.assertIsNone(student.replan_route(K, (0, 2), (4, 4), planner))
        walled = G5.with_cells({(r, 2): OCC for r in range(5)})
        self.assertIsNone(student.replan_route(walled, (0, 0), (0, 4), planner))
        seen = []
        student.replan_route(K, (3, 3), (4, 4), lambda g, a, b, conn: seen.append((a, b, conn)) or planner(g, a, b, conn), 8)
        self.assertEqual(seen, [((3, 3), (4, 4), 8)])


class TestEvaluate(unittest.TestCase):
    def test_hand(self):
        log = {"status": "reached", "trajectory": [(0, 0), (0, 1), (0, 1), (1, 2)], "replan_times": [0.1, 0.3, 0.2],
               "detections": [(2, 4), (5, None)]}
        e = student.evaluate_dynamic_planner(log)
        self.assertEqual(set(e), {"reached", "collided", "safe_stop", "time_steps", "distance", "replans", "replan_time_median",
                                  "replan_time_max", "detection_latency_mean", "missed_updates"})
        self.assertEqual((e["reached"], e["collided"], e["safe_stop"], e["time_steps"], e["replans"], e["missed_updates"]),
                         (True, False, False, 3, 3, 1))
        self.assertTrue(close(e["distance"], 1 + math.sqrt(2)))
        self.assertEqual((e["replan_time_median"], e["replan_time_max"], e["detection_latency_mean"]), (0.2, 0.3, 2.0))

    def test_other(self):
        e = student.evaluate_dynamic_planner({"status": "stopped", "trajectory": [(1, 1), (1, 1)], "replan_times": [0.1, 0.2, 0.3, 0.4],
                                              "detections": [(1, 2), (3, 7)]})
        self.assertEqual((e["safe_stop"], e["reached"], e["time_steps"], e["distance"]), (True, False, 1, 0.0))
        self.assertTrue(close(e["replan_time_median"], 0.25))
        self.assertEqual((e["detection_latency_mean"], e["missed_updates"]), (2.5, 0))     # 遅れ 1 と 4 の平均
        e = student.evaluate_dynamic_planner({"status": "timeout", "trajectory": [(0, 0)], "replan_times": [], "detections": []})
        self.assertEqual((e["replan_time_median"], e["replan_time_max"], e["detection_latency_mean"], e["replans"]), (None, None, None, 0))
        self.assertFalse(e["reached"] or e["collided"] or e["safe_stop"])


class TestSimulation(unittest.TestCase):
    def run_sc(self, name, policy, conn=4):
        sc = pathdata.load_scenario(name)
        return sc, pathsim.simulate_dynamic(sc, planner, student.update_observed_map, student.should_replan, student.replan_route, policy,
                                            connectivity=conn)

    def test_never_collides(self):
        for name in pathdata.list_scenarios():
            for pol in ("fixed", "on_change", "periodic"):
                for conn in (4, 8):
                    _, log = self.run_sc(name, pol, conn)
                    self.assertNotEqual(log["status"], "collision", (name, pol, conn))

    def test_expected_outcomes(self):
        for name in ("dyn_appear", "dyn_closure", "dyn_hidden", "dyn_moving"):
            sc, log = self.run_sc(name, "on_change")
            self.assertEqual(log["status"], "reached", name)
            oracle = pathsim.oracle_plan(sc)
            self.assertGreaterEqual(len(log["trajectory"]) - 1, len(oracle) - 1, name)
        for name in ("dyn_appear", "dyn_closure", "dyn_hidden"):
            self.assertEqual(self.run_sc(name, "fixed")[1]["status"], "stopped", name)
        self.assertEqual(self.run_sc("dyn_dead_end", "on_change")[1]["status"], "stopped")

    def test_trajectory_moves_one_cell(self):
        sc, log = self.run_sc("dyn_hidden", "periodic")
        for a, b in zip(log["trajectory"], log["trajectory"][1:]):
            self.assertLessEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
        self.assertEqual(log["trajectory"][0], sc["start"])


if __name__ == "__main__":
    unittest.main()
