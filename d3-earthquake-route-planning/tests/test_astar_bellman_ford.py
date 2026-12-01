"""A*（D3-L1-5）・Bellman–Ford 法（D3-L1-6）。期待値は単純経路の全列挙などで計算したもの（tests/cases）"""

import copy
import math
import unittest

import disasterbench
import disasterdata
from tests.common import TIME, case_graph, edge, graph, inf, load_cases, random_graph, tiny
from tests.notebook_tasks import student

CASES = load_cases()


class TestAStar(unittest.TestCase):
    def test_tiny_and_basic_cases(self):
        b = tiny("basic")
        self.assertEqual(student.a_star(b["graph"], "A", "F", TIME, lambda n: 0.0)[:2], (b["expected"]["time_path_A_F"], 55.0))
        self.assertEqual(student.a_star(b["graph"], "A", "G", TIME, lambda n: 0.0)[:2], (None, math.inf))
        self.assertEqual(student.a_star(b["graph"], "A", "A", TIME, lambda n: 0.0), ([], 0.0, 1))
        g = graph({"x1": edge("s", "g", 10), "x2": edge("s", "a", 1), "x3": edge("a", "g", 1)})
        self.assertEqual(student.a_star(g, "s", "g", TIME, lambda n: 0.0)[:2], (["x2", "x3"], 2.0))     # 取り出した時点で終える
        with self.assertRaises(KeyError):
            student.a_star(g, "z", "g", TIME, lambda n: 0.0)
        with self.assertRaises(ValueError):
            student.a_star(g, "s", "g", lambda e: -1.0, lambda n: 0.0)

    def test_inconsistent_admissible_heuristic_reopens(self):
        g = graph({"i1": edge("S", "A", 1.0), "i2": edge("S", "B", 1.0), "i3": edge("B", "C", 1.5), "i4": edge("A", "C", 1.0), "i5": edge("C", "G", 1.0)})
        h = {"S": 0.0, "A": 2.0, "B": 0.0, "C": 0.0, "G": 0.0}
        path, cost, expanded = student.a_star(g, "S", "G", TIME, h.get)
        self.assertEqual((path, cost), (["i1", "i4", "i5"], 3.0))
        self.assertEqual(expanded, 6)                       # S・B・C（g=2.5）・A・C（g=2、取り出し直し）・G

    def test_stale_entries_are_not_counted(self):
        g = graph({"a": edge("S", "X", 10), "b": edge("S", "Y", 1), "c": edge("Y", "X", 1), "d": edge("X", "T", 20)})
        self.assertEqual(student.a_star(g, "S", "T", TIME, lambda n: 0.0), (["b", "c", "d"], 22.0, 4))   # S・Y・X（g=2）・T。古い X（g=10）は数えない

    def test_against_enumeration_h0(self):
        for case in CASES["nonneg"]:
            g = case_graph(case)
            before = copy.deepcopy(g)
            for s in case["sources"]:
                exp = inf(case["time"][s])
                for t in case["nodes"]:
                    p, c, x = student.a_star(g, s, t, TIME, lambda n: 0.0)
                    if math.isinf(exp[t]):
                        self.assertEqual((p, c), (None, math.inf))
                    else:
                        self.assertAlmostEqual(c, exp[t])
                        self.assertAlmostEqual(sum(g["edges"][e]["time_s"] for e in p), exp[t])
                        self.assertTrue(x >= 1)
            self.assertEqual(g, before)

    def test_admissible_heuristic_real_roads(self):
        for item in [r for r in CASES["real"] if r["scenario"] == "normal"][:4]:
            road = disasterdata.load_waterfront_roads("drive") if item["network"] == "waterfront_drive" else disasterdata.load_tokyo_roads("drive")
            vmax = max(disasterdata.SPEED_KMH.values()) / 3.6
            h = disasterbench.lower_bound_heuristic(road, item["target"], vmax)
            p0, c0, x0 = student.a_star(road, item["source"], item["target"], TIME, lambda n: 0.0)
            p1, c1, x1 = student.a_star(road, item["source"], item["target"], TIME, h)
            self.assertAlmostEqual(c0, item["time_s"])
            self.assertAlmostEqual(c1, item["time_s"])
            self.assertLessEqual(x1, x0)


class TestBellmanFord(unittest.TestCase):
    def test_tiny_negative(self):
        n = tiny("negative")
        dist, pred, info = student.bellman_ford(n["graph"], "S", TIME)
        self.assertEqual(dist, inf(n["expected"]["dist_from_S"]))
        self.assertEqual(student.reconstruct_path(n["graph"], pred, "S", "G"), n["expected"]["path_S_G"])
        self.assertEqual(info, {"iterations": n["expected"]["iterations"], "relaxations": n["expected"]["relaxations"], "negative_cycle": False})
        trace = []
        student.bellman_ford(n["graph"], "S", TIME, trace=trace)
        self.assertEqual(trace, [inf(t) for t in n["expected"]["trace"]])

    def test_early_stop_and_order(self):
        for name in ("chain", "chain_reversed"):
            c = tiny(name)
            d, _, info = student.bellman_ford(c["graph"], "P0", TIME)
            self.assertEqual((d["P9"], info["iterations"], info["relaxations"]), (90.0, c["expected"]["iterations"], c["expected"]["relaxations"]))
            d2, _, info2 = student.bellman_ford(c["graph"], "P0", TIME, early_stop=False)
            self.assertEqual((d2, info2["iterations"]), (d, 9))
        self.assertEqual(student.bellman_ford(tiny("chain")["graph"], "P0", TIME)[2]["iterations"], 2)

    def test_negative_cycles(self):
        nc = tiny("negcycle")
        r = student.bellman_ford(nc["graph"], "S", TIME)
        self.assertEqual((r[0], r[1], r[2]["negative_cycle"]), (None, None, True))
        r = student.bellman_ford(nc["graph"], "Q", TIME)
        self.assertFalse(r[2]["negative_cycle"])
        self.assertEqual(r[0], inf(nc["expected"]["dist_from_Q"]))
        for case in CASES["negcycle"]:
            g = case_graph(case)
            for s, flag in case["negative_cycle"].items():
                d, p, info = student.bellman_ford(g, s, TIME)
                self.assertEqual(info["negative_cycle"], flag, (case["seed"], s))
                if flag:
                    self.assertEqual((d, p), (None, None))

    def test_against_enumeration(self):
        for kind in ("nonneg", "negative"):
            for case in CASES[kind]:
                g = case_graph(case)
                before = copy.deepcopy(g)
                for s in case["sources"]:
                    dist, pred, info = student.bellman_ford(g, s, TIME)
                    exp = inf(case["time"][s])
                    self.assertFalse(info["negative_cycle"])
                    self.assertLessEqual(info["iterations"], len(g["nodes"]) - 1)
                    for v in g["nodes"]:
                        self.assertAlmostEqual(dist[v], exp[v]) if math.isfinite(exp[v]) else self.assertEqual(dist[v], math.inf)
                        if v != s and math.isfinite(exp[v]):
                            path = student.reconstruct_path(g, pred, s, v)
                            self.assertAlmostEqual(sum(g["edges"][e]["time_s"] for e in path), exp[v])
                self.assertEqual(g, before)

    def test_parallel_direction_unreachable_source(self):
        g = graph({"slow": edge("a", "b", 10), "fast": edge("a", "b", 3), "back": edge("c", "a", 1)})
        d, p, info = student.bellman_ford(g, "a", TIME)
        self.assertEqual((d, p["b"]), ({"a": 0.0, "b": 3, "c": math.inf}, "fast"))
        self.assertEqual(student.bellman_ford(g, "b", TIME)[0], {"a": math.inf, "b": 0.0, "c": math.inf})
        with self.assertRaises(KeyError):
            student.bellman_ford(g, "z", TIME)

    def test_matches_dijkstra_random(self):
        for seed in range(6):
            g = random_graph(12, seed)
            for s in ("v0", "v4"):
                bd = student.bellman_ford(g, s, TIME)[0]
                dd = student.dijkstra(g, s, TIME)[0]
                for v in g["nodes"]:
                    self.assertAlmostEqual(bd[v], dd[v]) if math.isfinite(dd[v]) else self.assertEqual(bd[v], math.inf)

    def test_closure_and_restoration(self):
        b = tiny("basic")
        g = b["graph"]
        self.assertEqual(student.bellman_ford(student.apply_road_closures(g, ["e09"]), "A", TIME)[0]["F"], b["expected"]["closed_e09_time_A_F"])
        closed = student.apply_road_closures(g, ["e05", "e06", "e09"])
        self.assertEqual(student.bellman_ford(closed, "A", TIME)[0]["D"], math.inf)
        restored = student.apply_road_closures(g, ["e05", "e06"])
        self.assertEqual(student.bellman_ford(restored, "A", TIME)[0]["F"], 55.0)
        self.assertNotIn("e09", student.reconstruct_path(student.apply_road_closures(g, ["e09"]),
                                                         student.bellman_ford(student.apply_road_closures(g, ["e09"]), "A", TIME)[1], "A", "F"))
