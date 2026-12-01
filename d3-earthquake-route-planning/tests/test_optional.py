"""選択課題（ルート A・B・C・D・共通）。未実装ならスキップされる"""

import copy
import math
import unittest

import disasterdata
import disastergraph
from tests.common import LENGTH, TIME, bellman_ford, edge, graph, random_graph, tiny
from tests.notebook_tasks import student


class TestRouteA(unittest.TestCase):
    def test_astar_matches_dijkstra(self):
        b = tiny("basic")
        self.assertEqual(student.a_star(b["graph"], "A", "F", TIME, lambda n: 0.0)[:2], (b["expected"]["time_path_A_F"], 55.0))
        self.assertEqual(student.a_star(b["graph"], "A", "G", TIME, lambda n: 0.0)[:2], (None, math.inf))
        g = graph({"x1": edge("s", "g", 10), "x2": edge("s", "a", 1), "x3": edge("a", "g", 1)})
        self.assertEqual(student.a_star(g, "s", "g", TIME, lambda n: 0.0)[:2], (["x2", "x3"], 2.0))
        with self.assertRaises(KeyError):
            student.a_star(g, "z", "g", TIME, lambda n: 0.0)
        for seed in range(6):
            rg = random_graph(14, seed)
            exp = bellman_ford(rg, "v0")
            for t in ["v5", "v9"]:
                p, c, _ = student.a_star(rg, "v0", t, TIME, lambda n: 0.0)
                self.assertEqual(c, exp[t]) if math.isinf(exp[t]) else self.assertAlmostEqual(c, exp[t])

    def test_astar_real_admissible(self):
        road = disasterdata.load_tokyo_roads("drive")
        vmax = max(disasterdata.SPEED_KMH.values()) / 3.6
        nodes = sorted(road["nodes"])
        s, t = nodes[10], nodes[5000]
        tn = road["nodes"][t]
        h = lambda n: disastergraph.haversine_m(road["nodes"][n]["lat"], road["nodes"][n]["lon"], tn["lat"], tn["lon"]) / vmax   # noqa: E731
        p0, c0, x0 = student.a_star(road, s, t, TIME, lambda n: 0.0)
        p1, c1, x1 = student.a_star(road, s, t, TIME, h)
        self.assertAlmostEqual(c0, c1)
        self.assertLessEqual(x1, x0)

    def test_alternatives(self):
        b = tiny("basic")
        rs = student.find_alternative_routes(b["graph"], "A", "F", TIME, 3)
        self.assertEqual(rs[0], b["expected"]["time_path_A_F"])
        self.assertEqual(len(rs), len({tuple(r) for r in rs}))
        self.assertGreaterEqual(len(rs), 2)
        self.assertEqual(student.find_alternative_routes(b["graph"], "A", "G", TIME), [])
        self.assertEqual(len(student.find_alternative_routes(b["graph"], "A", "F", TIME, 1)), 1)

    def test_partial_observation(self):
        ev = tiny("dynamic")["events"]
        before = copy.deepcopy(ev)
        out = student.simulate_partial_observation(ev, 30.0, 0.0)
        self.assertEqual([e["known_time"] for e in out], [42.0, 60.0, 130.0])
        self.assertEqual(ev, before)
        self.assertEqual(student.simulate_partial_observation(ev, 0.0, 1.0), [])
        a = student.simulate_partial_observation(ev * 1, 0.0, 0.5, seed=3)
        self.assertEqual(a, student.simulate_partial_observation(ev, 0.0, 0.5, seed=3))


class TestRouteB(unittest.TestCase):
    MM = {"r1": dict(edge("a", "b", 240, modes=["rail"]), kind="rail", line="X線"),
          "w1": dict(edge("a", "b", 1700, modes=["walk"]), kind="walk"),
          "w2": dict(edge("b", "c", 250, modes=["walk"]), kind="walk")}

    def test_multimodal(self):
        g = graph(self.MM)
        self.assertEqual(student.multimodal_shortest_path(g, "a", "c"), (["r1", "w2"], 490, {"rail": 240, "walk": 250}))
        self.assertEqual(student.multimodal_shortest_path(g, "a", "c", ["X線"]), (["w1", "w2"], 1950, {"walk": 1950}))
        self.assertEqual(student.multimodal_shortest_path(g, "a", "c", ["Y線"])[1], 490)
        self.assertEqual(student.multimodal_shortest_path(g, "a", "c", walk_only=True)[1], 1950)
        self.assertEqual(student.multimodal_shortest_path(g, "c", "a"), (None, math.inf, {}))


class TestRouteC(unittest.TestCase):
    def test_assign(self):
        d = tiny("destinations")
        self.assertEqual(student.assign_evacuation_destinations(d["graph"], {"H": 50}, {"P1": 30, "P2": 30}, LENGTH),
                         ({"H": [("P1", 30), ("P2", 20)]}, {}))
        self.assertEqual(student.assign_evacuation_destinations(d["graph"], {"H": 50}, {"P3": 100, "P2": 10}, TIME),
                         ({"H": [("P2", 10)]}, {"H": 40}))
        g = graph({"a": edge("o1", "f", 1), "b": edge("o2", "f", 1)})
        assign, un = student.assign_evacuation_destinations(g, {"o2": 5, "o1": 5}, {"f": 6}, TIME)
        self.assertEqual((assign, un), ({"o1": [("f", 5)], "o2": [("f", 1)]}, {"o2": 4}))


class TestRouteD(unittest.TestCase):
    def test_restoration(self):
        b = tiny("basic")
        self.assertEqual(student.evaluate_restoration_priority(b["graph"], ["e05", "e09", "e06"], ["e06", "e09", "e05"], [("A", "F"), ("A", "D")]),
                         [0.0, 1.0, 1.0, 1.0])
        self.assertEqual(student.evaluate_restoration_priority(b["graph"], ["e05", "e09", "e06", "e07"], ["e06", "e07", "e05", "e09"],
                                                               [("A", "D"), ("A", "F")]), [0.0, 0.5, 1.0, 1.0, 1.0])
        self.assertEqual(student.evaluate_restoration_priority(b["graph"], ["e05"], ["e05"], []), [None, None])


class TestCommon(unittest.TestCase):
    def test_pareto(self):
        self.assertEqual(student.pareto_front([(1, 3), (2, 2), (3, 1), (3, 3)]), [0, 1, 2])
        self.assertEqual(student.pareto_front([(1, 1), (1, 1), (2, 2)]), [0, 1])
        self.assertEqual(student.pareto_front([]), [])
