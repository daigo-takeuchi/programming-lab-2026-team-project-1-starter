"""Route B（astar_plan・順序の関数）・Route A の発展（compare_llm_outputs）・発展（pareto_front）。未実装ならスキップ"""

import random
import unittest

import robotbench
import robotenv
from tests.common import G1, PP, R, close, graph_successors, load_cases, plan_reaches
from tests.notebook_tasks import student

S3, C3 = [1.0, 2.0, 5.0], [[0.0, 9.0, 1.0], [3.0, 0.0, 1.0], [1.0, 8.0, 0.0]]
# 4 タスクの手計算の例：最適は [3, 1, 0, 2]（合計 2 + 1 + 1 + 1 = 5）
S4 = [6.0, 9.0, 7.0, 2.0]
C4 = [[0.0, 8.0, 1.0, 9.0], [1.0, 0.0, 7.0, 9.0], [9.0, 9.0, 0.0, 9.0], [5.0, 1.0, 4.0, 0.0]]


class TestAstar(unittest.TestCase):
    def test_zero_heuristic_is_dijkstra(self):
        r = student.astar_plan("S", lambda s: s == "G", G1, lambda s: 0.0)
        self.assertEqual((r["cost"], r["plan"]), (3.0, ["S->A", "A->B", "B->G"]))

    def test_optimal_on_cases(self):
        for c in load_cases()["plans"]:
            w = robotenv.load_world(c["scene"])
            t = c["task"]
            succ = (lambda s, k=t.get("constraints"): w.successors(s, k)) if t.get("constraints") else w.successors
            r = student.astar_plan(w.initial_state(), w.goal_test(t), succ, w.heuristic(t))
            with self.subTest(scene=c["scene"], task=t):
                if c["min_cost"] is None:
                    self.assertFalse(r["found"])
                else:
                    self.assertTrue(close(r["cost"], c["min_cost"]))
                    self.assertTrue(plan_reaches(w, w.initial_state(), r["plan"], t))

    def test_inconsistent_heuristic_still_optimal(self):
        g = graph_successors({"S": [("A", 1.0), ("B", 1.0)], "A": [("C", 1.0)], "B": [("C", 2.0)], "C": [("G", 3.0)]})
        h = {"S": 0.0, "A": 4.0, "B": 0.0, "C": 0.0, "G": 0.0}     # 許容的だが整合的でない
        r = student.astar_plan("S", lambda s: s == "G", g, h.get)
        self.assertEqual(r["cost"], 5.0)

    def test_reopening_improves_another_branch(self):
        """整合的でない h で、一度展開した C を開き直すと、すでに X 経由で見つけた G がより安く更新される"""
        g = graph_successors({"S": [("A", 1.0), ("B", 1.0), ("X", 4.5)], "A": [("C", 1.0)], "B": [("C", 2.0)], "C": [("G", 3.0)], "X": [("G", 1.0)]})
        h = {"S": 0.0, "A": 4.0, "B": 0.0, "C": 0.0, "X": 0.0, "G": 0.0}
        r = student.astar_plan("S", lambda s: s == "G", g, h.get)
        self.assertEqual((r["cost"], r["plan"]), (5.0, ["S->A", "A->C", "C->G"]))

    def test_negative(self):
        with self.assertRaises(ValueError):
            student.astar_plan("S", lambda s: s == "G", graph_successors({"S": [("G", -1.0)]}), lambda s: 0.0)

    def test_fewer_expansions_than_dijkstra(self):
        w = robotenv.load_world("basic")
        t = PP("red_block", "right_bin")
        a = student.astar_plan(w.initial_state(), w.goal_test(t), w.successors, w.heuristic(t))
        d = student.dijkstra_plan(w.initial_state(), w.goal_test(t), w.successors)
        self.assertLessEqual(a["expanded"], d["expanded"])


class TestTaskOrder(unittest.TestCase):
    def test_hand_case_3(self):
        self.assertEqual(student.nearest_neighbor_task_order(S3, C3), [0, 2, 1])
        self.assertEqual(student.exhaustive_task_order(S3, C3), [1, 2, 0])
        self.assertEqual(student.dp_task_order(S3, C3), [1, 2, 0])
        self.assertEqual(student.two_opt_task_order([0, 2, 1], S3, C3), [1, 2, 0])

    def test_hand_case_4(self):
        self.assertEqual(robotbench.order_cost([3, 1, 0, 2], S4, C4), 5.0)
        self.assertEqual(student.exhaustive_task_order(S4, C4), [3, 1, 0, 2])
        self.assertEqual(robotbench.order_cost(student.dp_task_order(S4, C4), S4, C4), 5.0)

    def test_nn_ties_smallest_index(self):
        self.assertEqual(student.nearest_neighbor_task_order([1.0, 1.0, 1.0], [[0, 2, 2], [2, 0, 2], [2, 2, 0]]), [0, 1, 2])

    def test_empty_and_single(self):
        for f in (student.nearest_neighbor_task_order, student.exhaustive_task_order, student.dp_task_order):
            self.assertEqual(f([], []), [])
            self.assertEqual(f([3.0], [[0.0]]), [0])

    def test_limits(self):
        with self.assertRaises(ValueError):
            student.exhaustive_task_order(*robotbench.random_cost_matrix(9, 0))
        with self.assertRaises(ValueError):
            student.dp_task_order(*robotbench.random_cost_matrix(13, 0))

    def test_dp_matches_exhaustive_and_bounds(self):
        for seed in range(8):
            n = 3 + seed % 5
            s, c = robotbench.random_cost_matrix(n, seed)
            best = robotbench.order_cost(student.exhaustive_task_order(s, c), s, c)
            self.assertAlmostEqual(robotbench.order_cost(student.dp_task_order(s, c), s, c), best)
            nn = student.nearest_neighbor_task_order(s, c)
            self.assertEqual(sorted(nn), list(range(n)))
            improved = student.two_opt_task_order(nn, s, c)
            self.assertEqual(sorted(improved), list(range(n)))
            self.assertLessEqual(robotbench.order_cost(improved, s, c), robotbench.order_cost(nn, s, c) + 1e-9)
            self.assertGreaterEqual(robotbench.order_cost(improved, s, c), best - 1e-9)

    def test_two_opt_does_not_modify(self):
        order = [0, 2, 1]
        student.two_opt_task_order(order, S3, C3)
        self.assertEqual(order, [0, 2, 1])

    def test_two_opt_local_optimum(self):
        rng = random.Random(1)
        s, c = robotbench.random_cost_matrix(7, 4)
        order = list(range(7))
        rng.shuffle(order)
        out = student.two_opt_task_order(order, s, c)
        total = robotbench.order_cost(out, s, c)
        for i in range(6):
            for k in range(i + 1, 7):
                cand = out[:i] + out[i:k + 1][::-1] + out[k + 1:]
                self.assertGreaterEqual(robotbench.order_cost(cand, s, c), total - 1e-9)


class TestCompareLLM(unittest.TestCase):
    GB = {"a": R("accept", [{"intent": "home"}]), "b": R("reject", [], "negation")}

    def test_groups_by_mode(self):
        recs = [{"id": "a", "mode": "recorded", "run": 0, "schema_ok": True, "prediction": R("accept", [{"intent": "home"}])},
                {"id": "a", "mode": "recorded", "run": 1, "schema_ok": True, "prediction": R("accept", [{"intent": "home"}])},
                {"id": "b", "mode": "recorded", "run": 0, "schema_ok": False, "prediction": R("reject", [], "invalid_llm_output")},
                {"id": "b", "mode": "live", "run": 0, "schema_ok": True, "prediction": R("accept", [{"intent": "home"}])},
                {"id": "b", "mode": "live", "run": 1, "schema_ok": True, "prediction": R("reject", [], "negation")}]
        out = student.compare_llm_outputs(recs, self.GB)
        self.assertEqual(set(out), {"recorded", "live"})
        self.assertEqual(out["recorded"]["n"], 3)
        self.assertAlmostEqual(out["recorded"]["schema_ok_rate"], 2 / 3)
        self.assertEqual(out["recorded"]["exact_match_rate"], 1.0)
        self.assertEqual(out["recorded"]["reproducibility"], 1.0)
        self.assertEqual((out["live"]["n"], out["live"]["exact_match_rate"], out["live"]["reproducibility"]), (2, 0.5, 0.0))

    def test_reproducibility_none(self):
        out = student.compare_llm_outputs([{"id": "a", "mode": "live", "run": 0, "schema_ok": True, "prediction": self.GB["a"]}], self.GB)
        self.assertIsNone(out["live"]["reproducibility"])

    def test_missing_mode(self):
        with self.assertRaises(ValueError):
            student.compare_llm_outputs([{"id": "a", "run": 0, "schema_ok": True, "prediction": self.GB["a"]}], self.GB)
        with self.assertRaises(ValueError):
            student.compare_llm_outputs([{"id": "a", "mode": "simulated", "run": 0, "schema_ok": True, "prediction": self.GB["a"]}], self.GB)


class TestPareto(unittest.TestCase):
    def test_front(self):
        pts = [{"a": 1, "b": 5}, {"a": 2, "b": 2}, {"a": 3, "b": 3}, {"a": 5, "b": 1}, {"a": 2, "b": 2}]
        self.assertEqual(student.pareto_front(pts, ["a", "b"]), [0, 1, 3, 4])
        self.assertEqual(student.pareto_front(pts, ["a"]), [0])
        self.assertEqual(student.pareto_front([{"a": None}, {"a": 3}], ["a"]), [1])
        self.assertEqual(student.pareto_front([], ["a"]), [])

    def test_against_brute_force_definition(self):
        rng = random.Random(3)
        for _ in range(20):
            pts = [{"x": rng.randint(0, 5), "y": rng.randint(0, 5), "z": rng.randint(0, 5)} for _ in range(12)]
            front = student.pareto_front(pts, ["x", "y", "z"])
            for i, p in enumerate(pts):
                dominated = any(all(q[k] <= p[k] for k in "xyz") and any(q[k] < p[k] for k in "xyz") for q in pts)
                self.assertEqual(i in front, not dominated)


if __name__ == "__main__":
    unittest.main()
