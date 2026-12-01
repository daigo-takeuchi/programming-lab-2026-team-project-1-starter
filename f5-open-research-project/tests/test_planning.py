"""動作計画（必須：template_plan・reconstruct_plan・bfs_plan・dijkstra_plan）。期待値は tests/cases（別の方法で計算）と手計算"""

import copy
import math
import unittest

import robotenv
from tests.common import A, G1, PP, close, graph_successors, load_cases, plan_cost, plan_reaches
from tests.notebook_tasks import student

KEYS = {"found", "plan", "cost", "n_actions", "expanded", "generated", "max_frontier", "stopped"}
isG = lambda s: s == "G"  # noqa: E731


def successors_for(world, task):
    c = task.get("constraints")
    return (lambda s: world.successors(s, c)) if c else world.successors


class TestTemplate(unittest.TestCase):
    def test_tiny(self):
        w = robotenv.load_world("tiny")
        self.assertEqual(student.template_plan(PP("red_block", "right_bin"), w.initial_state(), w),
                         [A("MOVE", "hub"), A("MOVE", "wp_slot1"), A("GRASP", "red_block"), A("LIFT", "red_block"),
                          A("MOVE", "hub"), A("MOVE", "wp_right_bin"), A("PLACE", "right_bin"), A("RELEASE")])

    def test_home_and_pick(self):
        w = robotenv.load_world("tiny")
        s = w.initial_state()
        self.assertEqual(student.template_plan({"intent": "home"}, s, w), [])
        self.assertEqual(student.template_plan({"intent": "home"}, s._replace(robot="hub"), w), [A("HOME")])
        self.assertEqual(student.template_plan({"intent": "pick", "object": "red_block"}, s, w),
                         [A("MOVE", "hub"), A("MOVE", "wp_slot1"), A("GRASP", "red_block")])

    def test_already_done(self):
        w = robotenv.load_world("tiny")
        s = robotenv.move_object(w.initial_state(), "red_block", "right_bin")
        self.assertEqual(student.template_plan(PP("red_block", "right_bin"), s, w), [])

    def test_holding(self):
        w = robotenv.load_world("holding")
        s = w.initial_state()
        self.assertEqual(student.template_plan(PP("blue_block", "left_bin"), s, w),
                         [A("MOVE", "wp_left_bin"), A("PLACE", "left_bin"), A("RELEASE")])
        plan = student.template_plan(PP("red_block", "left_bin"), s, w)
        self.assertEqual(plan[:2], [A("MOVE", "wp_slot1"), A("GRASP", "red_block")])
        self.assertFalse(plan_reaches(w, s, plan, PP("red_block", "left_bin")))
        lowered = s._replace(robot="wp_slot2", lowered_at="slot_2")
        self.assertEqual(student.template_plan(PP("blue_block", "right_bin"), lowered, w),
                         [A("LIFT", "blue_block"), A("MOVE", "via_high"), A("MOVE", "wp_right_bin"), A("PLACE", "right_bin"), A("RELEASE")])

    def test_template_succeeds_basic_fails_obstacle(self):
        for scene, ok in (("basic", True), ("obstacle", False), ("narrow", False)):
            w = robotenv.load_world(scene)
            t = PP("red_block", "right_bin")
            self.assertEqual(plan_reaches(w, w.initial_state(), student.template_plan(t, w.initial_state(), w), t), ok, scene)

    def test_unknown_intent(self):
        w = robotenv.load_world("tiny")
        with self.assertRaises(ValueError):
            student.template_plan({"intent": "dance"}, w.initial_state(), w)


class TestReconstruct(unittest.TestCase):
    PAR = {"S": None, "A": ("S", "S->A", 2.0), "G": ("A", "A->G", 3.0)}

    def test_basic(self):
        self.assertEqual(student.reconstruct_plan(self.PAR, "G"), (["S->A", "A->G"], 5.0))
        self.assertEqual(student.reconstruct_plan(self.PAR, "S"), ([], 0.0))

    def test_errors(self):
        with self.assertRaises(KeyError):
            student.reconstruct_plan(self.PAR, "Z")
        with self.assertRaises(ValueError):
            student.reconstruct_plan({"A": ("B", "x", 1.0), "B": ("A", "y", 1.0)}, "A")

    def test_does_not_modify(self):
        par = copy.deepcopy(self.PAR)
        student.reconstruct_plan(par, "G")
        self.assertEqual(par, self.PAR)


class TestSearch(unittest.TestCase):
    START_GOAL = {"found": True, "plan": [], "cost": 0.0, "n_actions": 0, "expanded": 0, "generated": 1, "max_frontier": 1, "stopped": False}

    def test_g1_exact(self):
        self.assertEqual(student.bfs_plan("S", isG, G1),
                         {"found": True, "plan": ["S->A", "A->G"], "cost": 6.0, "n_actions": 2, "expanded": 2, "generated": 4,
                          "max_frontier": 2, "stopped": False})
        self.assertEqual(student.dijkstra_plan("S", isG, G1),
                         {"found": True, "plan": ["S->A", "A->B", "B->G"], "cost": 3.0, "n_actions": 3, "expanded": 3, "generated": 4,
                          "max_frontier": 3, "stopped": False})

    def test_start_is_goal(self):
        self.assertEqual(student.bfs_plan("G", isG, G1), self.START_GOAL)
        self.assertEqual(student.dijkstra_plan("G", isG, G1), self.START_GOAL)

    def test_unreachable(self):
        for f in (student.bfs_plan, student.dijkstra_plan):
            r = f("S", lambda s: s == "Z", G1)
            self.assertEqual(set(r), KEYS)
            self.assertEqual((r["found"], r["plan"], r["cost"], r["n_actions"], r["stopped"]), (False, None, math.inf, None, False))
            self.assertEqual((r["expanded"], r["generated"]), (4, 4))

    def test_cycle_terminates(self):
        cyc = graph_successors({"S": [("A", 1.0)], "A": [("S", 1.0), ("B", 1.0)], "B": [("A", 1.0)]})
        for f in (student.bfs_plan, student.dijkstra_plan):
            r = f("S", lambda s: s == "Z", cyc)
            self.assertEqual((r["found"], r["expanded"], r["generated"]), (False, 3, 3))

    def test_limit(self):
        for f in (student.bfs_plan, student.dijkstra_plan):
            r = f("S", isG, G1, 1)
            self.assertEqual((r["found"], r["stopped"], r["plan"], r["expanded"]), (False, True, None, 1))

    def test_negative_cost(self):
        with self.assertRaises(ValueError):
            student.dijkstra_plan("S", isG, graph_successors({"S": [("G", -1.0)]}))

    def test_weighted_vs_hops(self):
        g = graph_successors({"S": [("G", 10.0), ("A", 1.0)], "A": [("B", 1.0)], "B": [("G", 1.0)]})
        self.assertEqual(student.bfs_plan("S", isG, g)["plan"], ["S->G"])
        self.assertEqual(student.dijkstra_plan("S", isG, g)["cost"], 3.0)

    def test_multiple_optimal(self):
        tie = graph_successors({"S": [("A", 1.0), ("B", 1.0)], "A": [("G", 1.0)], "B": [("G", 1.0)]})
        for f in (student.bfs_plan, student.dijkstra_plan):
            r = f("S", isG, tie)
            self.assertEqual((r["cost"], r["n_actions"]), (2.0, 2))
            self.assertIn(r["plan"], (["S->A", "A->G"], ["S->B", "B->G"]))

    def test_lazy_deletion_counts(self):
        # S→B(4)、S→A(1)、A→B(1)：B はヒープに 2 回入る。古い記録は展開しない
        g = graph_successors({"S": [("B", 4.0), ("A", 1.0)], "A": [("B", 1.0)], "B": [("C", 1.0)]})
        r = student.dijkstra_plan("S", lambda s: s == "Z", g)
        self.assertEqual((r["expanded"], r["generated"]), (4, 4))

    def test_against_independent_cases(self):
        for c in load_cases()["plans"]:
            w = robotenv.load_world(c["scene"])
            t = c["task"]
            s = w.initial_state()
            for name, f, key in (("bfs", student.bfs_plan, "min_actions"), ("dijkstra", student.dijkstra_plan, "min_cost")):
                with self.subTest(scene=c["scene"], task=t, method=name):
                    r = f(s, w.goal_test(t), successors_for(w, t))
                    self.assertEqual(set(r), KEYS)
                    if c[key] is None:
                        self.assertFalse(r["found"])
                        self.assertIsNone(r["plan"])
                        self.assertEqual(r["expanded"], c["reachable_states"])
                        continue
                    self.assertTrue(r["found"])
                    self.assertTrue(plan_reaches(w, s, r["plan"], t))
                    self.assertTrue(close(r["cost"], plan_cost(w, s, r["plan"])))
                    self.assertEqual(r["n_actions"], len(r["plan"]))
                    if name == "bfs":
                        self.assertEqual(r["n_actions"], c["min_actions"])
                    else:
                        self.assertTrue(close(r["cost"], c["min_cost"]))
                    self.assertLessEqual(r["expanded"], c["reachable_states"])
                    self.assertLessEqual(r["generated"], c["reachable_states"])

    def test_does_not_modify_state(self):
        w = robotenv.load_world("basic")
        s = w.initial_state()
        before = copy.deepcopy(s)
        student.dijkstra_plan(s, w.goal_test(PP("red_block", "right_bin")), w.successors)
        self.assertEqual(s, before)


if __name__ == "__main__":
    unittest.main()
