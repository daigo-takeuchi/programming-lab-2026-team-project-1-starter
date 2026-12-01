"""BFS・Dijkstra 法・経路の復元・経路のコスト（D3-L1-1〜4）"""

import copy
import math
import unittest

from tests.common import LENGTH, TIME, bellman_ford, edge, graph, random_graph, reachable, tiny
from tests.notebook_tasks import student


class TestBFS(unittest.TestCase):
    def test_tiny(self):
        b = tiny("basic")
        self.assertEqual(sorted(student.bfs_reachable(b["graph"], "A")), b["expected"]["reachable_from_A"])
        self.assertEqual(sorted(student.bfs_reachable(b["graph"], "E")), b["expected"]["reachable_from_E"])
        self.assertEqual(student.bfs_reachable(b["graph"], "F"), {"F"})

    def test_directed_random(self):
        for seed in range(10):
            g = random_graph(15, seed, p=0.12)
            before = copy.deepcopy(g)
            for s in ["v0", "v3", "v7"]:
                self.assertEqual(student.bfs_reachable(g, s), reachable(g, s))
            self.assertEqual(g, before)

    def test_missing_source(self):
        with self.assertRaises(KeyError):
            student.bfs_reachable(tiny("basic")["graph"], "Z")


class TestDijkstra(unittest.TestCase):
    def test_tiny(self):
        b = tiny("basic")
        dist, pred = student.dijkstra(b["graph"], "A", TIME)
        self.assertEqual(dist, {k: (math.inf if v is None else v) for k, v in b["expected"]["time_dist"].items()})
        self.assertIsNone(pred["A"])
        self.assertIsNone(pred["G"])
        self.assertEqual(pred["D"], "e09")                 # 並列辺のうち速い方
        self.assertEqual(student.dijkstra(b["graph"], "A", LENGTH)[0]["F"], 600.0)

    def test_random_against_bellman_ford(self):
        for seed in range(12):
            g = random_graph(14, seed)
            for w in (TIME, lambda e: e["time_s"] + 3 * e["risk"]):
                dist, pred = student.dijkstra(g, "v0", w)
                exp = bellman_ford(g, "v0", w)
                self.assertEqual(set(dist), set(g["nodes"]))
                for v in g["nodes"]:
                    self.assertAlmostEqual(dist[v], exp[v])
                    if v != "v0" and math.isfinite(exp[v]):
                        self.assertEqual(g["edges"][pred[v]]["to"], v)
                        self.assertAlmostEqual(dist[g["edges"][pred[v]]["from"]] + w(g["edges"][pred[v]]), dist[v])

    def test_parallel_edges_and_source(self):
        g = graph({"slow": edge("a", "b", 10), "fast": edge("a", "b", 3), "back": edge("b", "a", 1)})
        dist, pred = student.dijkstra(g, "a", TIME)
        self.assertEqual((dist["b"], pred["b"]), (3, "fast"))
        self.assertEqual(student.dijkstra(g, "b", TIME)[0]["a"], 1)

    def test_errors_and_no_modify(self):
        b = tiny("basic")
        before = copy.deepcopy(b["graph"])
        student.dijkstra(b["graph"], "C", TIME)
        self.assertEqual(b["graph"], before)
        with self.assertRaises(ValueError):
            student.dijkstra(b["graph"], "A", lambda e: -1.0)
        with self.assertRaises(KeyError):
            student.dijkstra(b["graph"], "Z", TIME)


class TestPath(unittest.TestCase):
    def test_reconstruct(self):
        b = tiny("basic")
        g = b["graph"]
        _, pt = student.dijkstra(g, "A", TIME)
        self.assertEqual(student.reconstruct_path(g, pt, "A", "F"), b["expected"]["time_path_A_F"])
        self.assertIsNone(student.reconstruct_path(g, pt, "A", "G"))
        self.assertEqual(student.reconstruct_path(g, pt, "A", "A"), [])
        with self.assertRaises(ValueError):
            student.reconstruct_path(g, {"A": "e02", "B": "e01", "C": None}, "C", "A")

    def test_paths_are_valid_random(self):
        for seed in range(8):
            g = random_graph(14, seed)
            dist, pred = student.dijkstra(g, "v1", TIME)
            for v in g["nodes"]:
                p = student.reconstruct_path(g, pred, "v1", v)
                if math.isinf(dist[v]):
                    self.assertIsNone(p)
                    continue
                self.assertTrue(all(g["edges"][a]["to"] == g["edges"][c]["from"] for a, c in zip(p, p[1:])))
                if p:
                    self.assertEqual((g["edges"][p[0]]["from"], g["edges"][p[-1]]["to"]), ("v1", v))
                self.assertAlmostEqual(sum(g["edges"][e]["time_s"] for e in p), dist[v])

    def test_path_cost(self):
        g = tiny("basic")["graph"]
        self.assertEqual(student.calculate_path_cost(g, ["e01", "e09", "e07", "e10"], TIME), 55)
        self.assertEqual(student.calculate_path_cost(g, ["e01", "e09", "e07", "e10"], LENGTH), 620)
        self.assertEqual(student.calculate_path_cost(g, [], TIME), 0)
        with self.assertRaises(ValueError):
            student.calculate_path_cost(g, ["e01", "e07"], TIME)
        with self.assertRaises(KeyError):
            student.calculate_path_cost(g, ["nope"], TIME)
