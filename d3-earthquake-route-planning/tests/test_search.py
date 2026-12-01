"""BFS・Dijkstra 法・経路の復元・経路のコスト（D3-L1-1〜4）"""

import copy
import math
import unittest

from tests.common import LENGTH, TIME, case_graph, edge, graph, inf, load_cases, random_graph, tiny
from tests.notebook_tasks import student

CASES = load_cases()


def valid_pred(test, g, dist, pred, source, weight=None):
    """pred の辺が向き・距離と矛盾しないこと（weight が None なら BFS のホップ数）"""
    for v in g["nodes"]:
        if v == source or math.isinf(dist[v]):
            test.assertIsNone(pred[v], v)
            continue
        e = g["edges"][pred[v]]
        test.assertEqual(e["to"], v)
        step = 1 if weight is None else weight(e)
        test.assertAlmostEqual(dist[e["from"]] + step, dist[v])


class TestBFS(unittest.TestCase):
    def test_tiny(self):
        b = tiny("basic")
        hops, pred = student.bfs(b["graph"], "A")
        self.assertEqual(hops, inf(b["expected"]["hops_from_A"]))
        self.assertEqual(sorted(v for v, h in student.bfs(b["graph"], "E")[0].items() if h != math.inf), b["expected"]["reachable_from_E"])
        self.assertEqual((pred["A"], pred["G"], pred["B"]), (None, None, "e01"))
        h = tiny("hops")
        self.assertEqual(student.bfs(h["graph"], "S")[0], inf(h["expected"]["hops_from_S"]))
        self.assertEqual(student.bfs(h["graph"], "S")[1]["T"], "h1")                  # 最小ホップ（重みは見ない）

    def test_against_enumeration(self):
        for case in CASES["nonneg"]:
            g = case_graph(case)
            before = copy.deepcopy(g)
            for s in case["sources"]:
                hops, pred = student.bfs(g, s)
                self.assertEqual(hops, inf(case["hops"][s]), (case["seed"], s))
                valid_pred(self, g, hops, pred, s)
            self.assertEqual(g, before)

    def test_fifo_order(self):
        g = graph({"e1": edge("S", "X", 1), "e2": edge("S", "A", 1), "e3": edge("A", "B", 1), "e4": edge("B", "T", 1), "e5": edge("X", "T", 1)})
        self.assertEqual(student.bfs(g, "S")[0]["T"], 2)

    def test_cycle_terminates_and_missing_source(self):
        g = graph({"a": edge("x", "y", 1), "b": edge("y", "x", 1), "c": edge("y", "z", 1), "d": edge("z", "y", 1)})
        self.assertEqual(student.bfs(g, "x")[0], {"x": 0, "y": 1, "z": 2})
        with self.assertRaises(KeyError):
            student.bfs(tiny("basic")["graph"], "Z")


class TestDijkstra(unittest.TestCase):
    def test_tiny(self):
        b = tiny("basic")
        dist, pred = student.dijkstra(b["graph"], "A", TIME)
        self.assertEqual(dist, inf(b["expected"]["time_dist"]))
        self.assertIsNone(pred["A"])
        self.assertIsNone(pred["G"])
        self.assertEqual(pred["D"], "e09")                 # 並列辺のうち速い方
        self.assertEqual(student.dijkstra(b["graph"], "A", LENGTH)[0]["F"], 600.0)

    def test_against_enumeration(self):
        for case in CASES["nonneg"]:
            g = case_graph(case)
            for s in case["sources"]:
                for key, w in (("time", TIME), ("mix", lambda e: e["time_s"] + 3 * e["risk"])):
                    dist, pred = student.dijkstra(g, s, w)
                    exp = inf(case[key][s])
                    self.assertEqual(set(dist), set(g["nodes"]))
                    for v in g["nodes"]:
                        self.assertAlmostEqual(dist[v], exp[v]) if math.isfinite(exp[v]) else self.assertEqual(dist[v], math.inf)
                    valid_pred(self, g, dist, pred, s, w)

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
        with self.assertRaises(ValueError):
            student.dijkstra(tiny("negative")["graph"], "S", TIME)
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
        h = tiny("hops")
        self.assertEqual(student.reconstruct_path(h["graph"], student.bfs(h["graph"], "S")[1], "S", "T"), h["expected"]["bfs_path_S_T"])
        self.assertIn(student.reconstruct_path(h["graph"], student.dijkstra(h["graph"], "S", TIME)[1], "S", "T"), h["expected"]["optimal_paths_S_T"])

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
