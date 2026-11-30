"""Dijkstra・経路の復元（D2-L2-2・3）"""

import copy
import math
import unittest

import roadgraph
from tests.common import bellman_ford, random_graph, tiny
from tests.notebook_tasks import student


class TestDijkstra(unittest.TestCase):
    def test_tiny(self):
        g = tiny("road_small")["graph"]
        before = copy.deepcopy(g)
        dist, pred = student.dijkstra(g, "A")
        self.assertEqual(g, before)
        self.assertEqual(dist, {"A": 0.0, "B": 2.0, "C": 3.0, "D": 6.0, "E": math.inf})
        self.assertIsNone(pred["A"])
        self.assertIsNone(pred["E"])
        self.assertEqual(pred["D"], "C")

    def test_random_against_bellman_ford(self):
        for seed in range(10):
            g = random_graph(12, seed)
            dist, pred = student.dijkstra(g, 0)
            exp = bellman_ford(g, 0)
            self.assertEqual(set(dist), set(exp))
            for v in exp:
                self.assertAlmostEqual(dist[v], exp[v])
                if v != 0 and not math.isinf(exp[v]):
                    p = student.reconstruct_path(pred, 0, v)
                    self.assertEqual((p[0], p[-1]), (0, v))
                    total = sum(min(w for x, w in g[a] if x == b) for a, b in zip(p, p[1:]))
                    self.assertAlmostEqual(total, exp[v])

    def test_directed_and_target_only_nodes(self):
        dist, _ = student.dijkstra({"s": [("t", 1.5)]}, "s")
        self.assertEqual(dist, {"s": 0.0, "t": 1.5})
        dist, _ = student.dijkstra({"a": [("b", 1)], "b": [], "c": [("a", 1)]}, "b")
        self.assertTrue(math.isinf(dist["a"]))

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.dijkstra({"a": [("b", -1)], "b": []}, "a")
        with self.assertRaises(KeyError):
            student.dijkstra({"a": []}, "z")

    def test_real_road_respects_oneway(self):
        road = roadgraph.load_nihonbashi()
        g = road["graph"]
        src = sorted(g)[0]
        dist, pred = student.dijkstra(g, src)
        oneway = [(int(e["from"]), int(e["to"])) for e in road["edges"] if e["oneway"] == "True"]
        for u, v in oneway[:40]:
            p = student.reconstruct_path(pred, src, v)
            self.assertIsNotNone(p)
            for a, b in zip(p, p[1:]):
                self.assertTrue(any(x == b for x, _ in g[a]), (a, b))   # 逆走していない
        self.assertTrue(all(not math.isinf(d) for d in dist.values()))   # 強連結成分だけを残しているので、すべて到達できる


class TestReconstruct(unittest.TestCase):
    def test_cases(self):
        _, pred = student.dijkstra(tiny("road_small")["graph"], "A")
        self.assertEqual(student.reconstruct_path(pred, "A", "D"), ["A", "B", "C", "D"])
        self.assertIsNone(student.reconstruct_path(pred, "A", "E"))
        self.assertEqual(student.reconstruct_path(pred, "A", "A"), ["A"])
        with self.assertRaises(ValueError):
            student.reconstruct_path({"a": "b", "b": "a", "s": None}, "s", "a")

    def test_grid_obstacle(self):
        t = tiny("grid_obstacle")
        g = roadgraph.grid_to_graph(t["grid"])["graph"]
        s, goal = roadgraph.find_cells(t["grid"], "S")[0], roadgraph.find_cells(t["grid"], "G")[0]
        dist, pred = student.dijkstra(g, s)
        self.assertAlmostEqual(dist[goal], 5.0)
        self.assertEqual(len(student.reconstruct_path(pred, s, goal)) - 1, t["expected"]["steps"])
