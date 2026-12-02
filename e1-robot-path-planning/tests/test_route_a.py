"""Route A（RRT・RRT*）のテスト。決められた値を返す乱数（ScriptedRNG）で、木の形を手計算と比べる"""

import math
import random
import unittest

import pathdata
import pathgeometry
from tests.common import ScriptedRNG, close
from tests.notebook_tasks import student

FREE = lambda p, q: True


def room_world(radius=0.1, name="room"):
    g, s, t, _ = pathdata.load_map(name)
    bx, bd = g.boxes(), g.bounds()
    return g, g.cell_to_world(s), g.cell_to_world(t), bx, bd, (lambda p, q: student.is_collision_free(p, q, bx, bd, radius))


def tree_consistent(nodes, parents, costs=None):
    n = len(nodes)
    for i, p in enumerate(parents):
        if p is None:
            if i != 0:
                return False
            continue
        if not 0 <= p < n:
            return False
        k, steps = i, 0
        while k is not None:
            k, steps = parents[k], steps + 1
            if steps > n:
                return False
        if costs is not None and not close(costs[i], costs[p] + math.dist(nodes[i], nodes[p])):
            return False
    return True


class TestParts(unittest.TestCase):
    def test_nearest(self):
        self.assertEqual(student.nearest_node([(0, 0), (2, 0), (1, 1)], (1.8, 0.1)), 1)
        self.assertEqual(student.nearest_node([(0, 0), (2, 0)], (1, 0)), 0)
        self.assertEqual(student.nearest_node([(5, 5)], (0, 0)), 0)
        self.assertEqual(student.nearest_node([(3, 0), (0, 0), (0, 0)], (0.1, 0)), 1)
        with self.assertRaises(ValueError):
            student.nearest_node([], (0, 0))

    def test_steer(self):
        p = student.steer((0.0, 0.0), (3.0, 4.0), 1.0)
        self.assertTrue(math.dist(p, (0.6, 0.8)) < 1e-12)
        self.assertEqual(student.steer((0.0, 0.0), (0.3, 0.4), 1.0), (0.3, 0.4))
        self.assertEqual(student.steer((1.0, 1.0), (1.0, 3.0), 2.0), (1.0, 3.0))       # ちょうど step
        p = student.steer((1.0, 1.0), (-2.0, 5.0), 2.5)
        self.assertTrue(close(math.dist((1.0, 1.0), p), 2.5))
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                student.steer((0, 0), (1, 1), bad)


class TestRRT(unittest.TestCase):
    P = {"max_iter": 3, "goal_bias": 0.5, "step": 1.0, "goal_tolerance": 0.5}

    def test_scripted_tree_and_call_order(self):
        rng = ScriptedRNG([0.9, 0.9, 0.1], [1.0, 4.0, 4.0, 1.0])
        r = student.rrt_plan((1.0, 1.0), (9.0, 1.0), (0.0, 0.0, 10.0, 8.0), FREE, self.P, rng)
        self.assertEqual(r["nodes"], [(1.0, 1.0), (1.0, 2.0), (2.0, 1.0), (3.0, 1.0)])
        self.assertEqual(r["parents"], [None, 0, 0, 2])
        self.assertEqual((r["found"], r["path"], r["cost"], r["iterations"], r["n_nodes"]), (False, None, math.inf, 3, 4))
        self.assertEqual(rng.calls, [("random",), ("uniform", 0.0, 10.0), ("uniform", 0.0, 8.0),
                                     ("random",), ("uniform", 0.0, 10.0), ("uniform", 0.0, 8.0), ("random",)])

    def test_goal_within_tolerance(self):
        P = {"max_iter": 5, "goal_bias": 1.0, "step": 1.0, "goal_tolerance": 0.75}
        r = student.rrt_plan((0.5, 0.5), (2.2, 0.5), (0, 0, 4, 4), FREE, P, random.Random(0))
        self.assertTrue(r["found"])
        self.assertEqual(r["path"], [(0.5, 0.5), (1.5, 0.5), (2.2, 0.5)])
        self.assertTrue(close(r["cost"], 1.7))
        self.assertEqual((r["iterations"], r["n_nodes"], r["parents"]), (1, 3, [None, 0, 1]))

    def test_goal_link_must_be_free(self):
        P = {"max_iter": 5, "goal_bias": 1.0, "step": 1.0, "goal_tolerance": 0.75}
        cf = lambda p, q: not (p == (1.5, 0.5) and q == (2.2, 0.5))
        r = student.rrt_plan((0.5, 0.5), (2.2, 0.5), (0, 0, 4, 4), cf, P, random.Random(0))
        self.assertFalse(r["found"])
        self.assertEqual((r["n_nodes"], r["iterations"]), (2, 5))

    def test_straight(self):
        P = {"max_iter": 50, "goal_bias": 1.0, "step": 1.0, "goal_tolerance": 0.5}
        r = student.rrt_plan((0.5, 0.5), (3.5, 0.5), (0, 0, 4, 4), FREE, P, random.Random(0))
        self.assertEqual(r["path"], [(0.5, 0.5), (1.5, 0.5), (2.5, 0.5), (3.5, 0.5)])
        self.assertEqual((r["iterations"], r["n_nodes"]), (3, 4))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            student.rrt_plan((0.5, 0.5), (3.5, 0.5), (0, 0, 4, 4), lambda p, q: p != (0.5, 0.5), self.P, random.Random(0))
        with self.assertRaises(ValueError):
            student.rrt_plan((0.5, 0.5), (3.5, 0.5), (0, 0, 4, 4), lambda p, q: p != (3.5, 0.5), self.P, random.Random(0))

    def test_room_properties(self):
        g, s, t, bx, bd, cf = room_world()
        P = {"max_iter": 3000, "goal_bias": 0.05, "step": 0.3, "goal_tolerance": 0.3}
        found = 0
        for seed in range(4):
            r1 = student.rrt_plan(s, t, bd, cf, P, random.Random(seed))
            r2 = student.rrt_plan(s, t, bd, cf, P, random.Random(seed))
            self.assertEqual(r1["nodes"], r2["nodes"])
            self.assertTrue(tree_consistent(r1["nodes"], r1["parents"]))
            self.assertTrue(all(math.dist(r1["nodes"][i], r1["nodes"][p]) <= 0.3 + 1e-9 or r1["nodes"][i] == t
                                for i, p in enumerate(r1["parents"]) if p is not None))
            if r1["found"]:
                found += 1
                self.assertEqual((r1["path"][0], r1["path"][-1]), (s, t))
                self.assertTrue(close(r1["cost"], pathgeometry.path_length(r1["path"])))
                self.assertTrue(pathgeometry.verify_path(r1["path"], bx, bd, 0.1, resolution=g.resolution)["ok"])
                self.assertEqual(r1["n_nodes"], len(r1["nodes"]))
        self.assertGreaterEqual(found, 3)

    def test_unreachable(self):
        g, s, t, bx, bd, _ = room_world()
        P = {"max_iter": 200, "goal_bias": 0.1, "step": 0.3, "goal_tolerance": 0.3}
        cf = lambda p, q: p == q or (p[0] < 1.0 and q[0] < 1.0)      # x < 1 の範囲から出られない
        r = student.rrt_plan(s, t, bd, cf, P, random.Random(0))
        self.assertFalse(r["found"])
        self.assertTrue(all(x < 1.0 for x, _ in r["nodes"]))


class TestChooseRewire(unittest.TestCase):
    NODES = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    def test_choose(self):
        r = student.choose_parent(self.NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), FREE)
        self.assertEqual(r[0], 0)
        self.assertTrue(close(r[1], math.sqrt(2)))
        self.assertEqual(student.choose_parent(self.NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), lambda p, q: p != (0.0, 0.0)), (1, 2.0))
        self.assertEqual(student.choose_parent(self.NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), lambda p, q: False), (None, math.inf))
        self.assertEqual(student.choose_parent(self.NODES, [0.0, 1.0, 5.0], [], (1.0, 1.0), FREE), (None, math.inf))
        self.assertEqual(student.choose_parent(self.NODES, [0.0, 0.0, 0.0], [2, 1], (1.0, 1.0), FREE), (2, 1.0))   # 同じコストは先のもの

    def test_choose_checks_only_better(self):
        calls = []
        cf = lambda p, q: calls.append(p) or True
        student.choose_parent(self.NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), cf)
        self.assertEqual(calls, [(0.0, 0.0)])

    def test_rewire_propagates(self):
        nodes = [(0.0, 0.0), (2.0, 0.0), (3.0, 0.0), (1.0, 0.0), (3.0, 1.0)]
        parents = [None, 0, 1, 0, 2]
        costs = [0.0, 5.0, 6.0, 1.0, 7.0]
        n = student.rewire(nodes, parents, costs, [0, 1, 2], 3, FREE)
        self.assertEqual(n, 1)
        self.assertEqual(parents, [None, 3, 1, 0, 2])
        self.assertEqual(costs, [0.0, 2.0, 3.0, 1.0, 4.0])

    def test_rewire_no_cycle(self):
        nodes = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)]
        parents, costs = [None, 0, 1], [0.0, 1.0, 2.0]
        self.assertEqual(student.rewire(nodes, parents, costs, [0, 1, 2], 2, FREE), 0)
        self.assertEqual((parents, costs), ([None, 0, 1], [0.0, 1.0, 2.0]))
        nodes = [(0.0, 0.0), (5.0, 0.0), (1.0, 0.0)]
        parents, costs = [None, 0, 1], [0.0, 10.0, 0.5]           # わざと整合していないコスト：祖先 1 をつなぎ直すと循環する
        self.assertEqual(student.rewire(nodes, parents, costs, [0, 1], 2, FREE), 0)
        self.assertEqual(parents, [None, 0, 1])

    def test_rewire_collision(self):
        nodes = [(0.0, 0.0), (2.0, 0.0), (1.0, 0.0)]
        parents, costs = [None, 0, 0], [0.0, 5.0, 1.0]
        self.assertEqual(student.rewire(nodes, parents, costs, [1], 2, lambda p, q: False), 0)
        self.assertEqual(parents, [None, 0, 0])
        self.assertEqual(student.rewire(nodes, parents, costs, [1], 2, FREE), 1)
        self.assertEqual(costs, [0.0, 2.0, 1.0])


class TestRRTStar(unittest.TestCase):
    def test_scripted_rewire(self):
        rng = ScriptedRNG([0.9, 0.9, 0.9], [2.0, 0.0, 2.0, 2.0, 0.9, 1.6])
        P = {"max_iter": 3, "goal_bias": 0.05, "step": 2.0, "goal_tolerance": 0.3, "gamma": 100.0}
        r = student.rrt_star_plan((0.0, 0.0), (9.0, 9.0), (0.0, 0.0, 10.0, 10.0), FREE, P, rng)
        self.assertEqual(r["nodes"], [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.9, 1.6)])
        self.assertEqual(r["parents"], [None, 0, 3, 0])
        d3 = math.hypot(0.9, 1.6)
        self.assertTrue(all(close(a, b) for a, b in zip(r["costs"], [0.0, 2.0, d3 + math.hypot(1.1, 0.4), d3])))
        self.assertEqual((r["rewires"], r["found"], r["path"], r["cost"], r["iterations"], r["n_nodes"]), (1, False, None, math.inf, 3, 4))
        self.assertEqual((r["first_solution_iteration"], r["first_solution_cost"]), (None, None))

    def test_best_goal_link(self):
        """最初に目標につながったノード（コスト 3.99）より、後でつながったノード（コスト 3.0）を選ぶ"""
        rng = ScriptedRNG([0.9, 0.9, 0.9], [1.6, 1.2, 2.4, 1.0, 1.9, 0.0])
        P = {"max_iter": 3, "goal_bias": 0.05, "step": 2.0, "goal_tolerance": 1.5, "gamma": 100.0}
        r = student.rrt_star_plan((0.0, 0.0), (3.0, 0.0), (0.0, 0.0, 4.0, 4.0), FREE, P, rng)
        self.assertEqual(r["nodes"], [(0.0, 0.0), (1.6, 1.2), (2.4, 1.0), (1.9, 0.0)])
        self.assertEqual(r["parents"], [None, 0, 1, 0])
        self.assertEqual(r["path"], [(0.0, 0.0), (1.9, 0.0), (3.0, 0.0)])
        self.assertTrue(close(r["cost"], 3.0))
        self.assertEqual(r["first_solution_iteration"], 2)
        self.assertTrue(close(r["first_solution_cost"], 2.0 + math.hypot(0.8, 0.2) + math.hypot(0.6, 1.0)))
        self.assertEqual(r["rewires"], 0)

    def test_straight(self):
        P = {"max_iter": 10, "goal_bias": 1.0, "step": 1.0, "goal_tolerance": 0.5, "gamma": 2.0}
        r = student.rrt_star_plan((0.5, 0.5), (3.5, 0.5), (0, 0, 4, 4), FREE, P, random.Random(0))
        self.assertTrue(r["found"])
        self.assertTrue(close(r["cost"], 3.0))
        self.assertEqual((r["path"][0], r["path"][-1], r["iterations"], r["first_solution_iteration"]), ((0.5, 0.5), (3.5, 0.5), 10, 3))
        self.assertTrue(close(r["first_solution_cost"], 3.0))

    def test_goal_appended(self):
        P = {"max_iter": 4, "goal_bias": 1.0, "step": 1.0, "goal_tolerance": 0.75, "gamma": 2.0}
        r = student.rrt_star_plan((0.5, 0.5), (2.2, 0.5), (0, 0, 4, 4), FREE, P, random.Random(0))
        self.assertEqual(r["path"][-1], (2.2, 0.5))
        self.assertTrue(close(r["cost"], pathgeometry.path_length(r["path"])))
        self.assertEqual(r["first_solution_iteration"], 1)

    def test_room_properties(self):
        g, s, t, bx, bd, cf = room_world()
        P = {"max_iter": 500, "goal_bias": 0.05, "step": 0.3, "goal_tolerance": 0.3, "gamma": 2.0}
        for seed in range(2):
            r = student.rrt_star_plan(s, t, bd, cf, P, random.Random(seed))
            self.assertTrue(tree_consistent(r["nodes"], r["parents"], r["costs"]))
            self.assertEqual((r["iterations"], r["n_nodes"]), (500, len(r["nodes"])))
            if r["found"]:
                self.assertEqual((r["path"][0], r["path"][-1]), (s, t))
                self.assertTrue(close(r["cost"], pathgeometry.path_length(r["path"])))
                self.assertLessEqual(r["cost"], r["first_solution_cost"] + 1e-9)
                self.assertTrue(pathgeometry.verify_path(r["path"], bx, bd, 0.1, resolution=g.resolution)["ok"])
            r2 = student.rrt_star_plan(s, t, bd, cf, P, random.Random(seed))
            self.assertEqual(r["nodes"], r2["nodes"])

    def test_same_samples_as_rrt(self):
        """RRT* と RRT は、最初に目標に届くまで同じ乱数の使い方なので、同じ点を木に加える"""
        g, s, t, bx, bd, cf = room_world()
        P = {"max_iter": 300, "goal_bias": 0.05, "step": 0.3, "goal_tolerance": 0.3, "gamma": 2.0}
        a = student.rrt_plan(s, t, bd, cf, P, random.Random(3))
        b = student.rrt_star_plan(s, t, bd, cf, P, random.Random(3))
        k = len(a["nodes"]) - (1 if a["found"] and a["nodes"][-1] == t else 0)
        self.assertEqual(b["nodes"][:k], a["nodes"][:k])


if __name__ == "__main__":
    unittest.main()
