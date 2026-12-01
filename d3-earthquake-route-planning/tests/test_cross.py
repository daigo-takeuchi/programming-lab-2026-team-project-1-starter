"""4 手法の相互検証（RQ9・RQ10）。小さいグラフでは 4 手法、実道路では BFS・Dijkstra 法・A*（Bellman–Ford 法は使わない）

相互の一致だけを正しさの根拠にしない：期待値（単純経路の全列挙・参照の値。tests/cases）とも比べる。
"""

import math
import unittest

import disasterbench
import disasterdata
import disastergraph
import disasterrules
from tests.common import TIME, case_graph, inf, load_cases
from tests.notebook_tasks import student

CASES = load_cases()


def funcs():
    return {name: getattr(student, name) for name in ("bfs", "dijkstra", "a_star", "bellman_ford", "reconstruct_path", "calculate_path_cost")}


class TestCrossSmall(unittest.TestCase):
    def test_four_algorithms_small_graphs(self):
        for case in CASES["nonneg"][:6]:
            g = case_graph(case)
            for s in case["sources"]:
                exp, hops = inf(case["time"][s]), inf(case["hops"][s])
                for t in case["nodes"]:
                    recs = {alg: disasterbench.run_search(alg, g, s, t, TIME, funcs(), repeat=1) for alg in disasterbench.ALGORITHMS}
                    reach = {alg: r["reachable"] for alg, r in recs.items()}
                    self.assertEqual(set(reach.values()), {math.isfinite(exp[t])}, (case["seed"], s, t))
                    if not math.isfinite(exp[t]):
                        self.assertTrue(all(r["status"] == "unreachable" and r["total_travel_time"] is None for r in recs.values()))
                        continue
                    for alg in ("dijkstra", "a_star", "bellman_ford"):
                        self.assertAlmostEqual(recs[alg]["objective_cost"], exp[t])
                        self.assertFalse(disastergraph.path_problems(g, recs[alg]["path"], s, t))
                    self.assertEqual(recs["bfs"]["hop_count"], hops[t])
                    self.assertFalse(disastergraph.path_problems(g, recs["bfs"]["path"], s, t))

    def test_synthetic_grid_four_algorithms(self):
        g = disasterdata.make_scaling_graph(49, seed=3, structure="grid")
        vmax = max(e["length_m"] / e["time_s"] for e in g["edges"].values())
        for s, t in [("g0_0", "g6_6"), ("g3_1", "g0_5"), ("g6_0", "g2_2")]:
            h = disasterbench.lower_bound_heuristic(g, t, vmax)
            costs = [student.dijkstra(g, s, TIME)[0][t], student.a_star(g, s, t, TIME, h)[1], student.bellman_ford(g, s, TIME)[0][t]]
            self.assertTrue(max(costs) - min(costs) < 1e-6, costs)


class TestCrossReal(unittest.TestCase):
    def test_waterfront_and_major_roads(self):
        wf = disasterdata.load_waterfront_roads("drive")
        closed = student.apply_road_closures(wf, CASES["real_closed_edges"])
        major = disasterdata.load_tokyo_roads("drive")
        nets = {("waterfront_drive", "normal"): wf, ("waterfront_drive", "bridges_closed"): closed, ("tokyo_major_drive", "normal"): major}
        vmax = max(disasterdata.SPEED_KMH.values()) / 3.6
        for item in CASES["real"]:
            g = nets[(item["network"], item["scenario"])]
            s, t = item["source"], item["target"]
            d, p = student.dijkstra(g, s, TIME)
            self.assertAlmostEqual(d[t], item["time_s"])
            path = student.reconstruct_path(g, p, s, t)
            forbidden = CASES["real_closed_edges"] if item["scenario"] == "bridges_closed" else ()
            self.assertFalse(disastergraph.path_problems(g, path, s, t, forbidden=forbidden))
            pa, ca, _ = student.a_star(g, s, t, TIME, disasterbench.lower_bound_heuristic(g, t, vmax))
            self.assertAlmostEqual(ca, item["time_s"])
            self.assertEqual(student.bfs(g, s)[0][t], item["hops"])
            with self.assertRaises(ValueError):                       # 実道路に Bellman–Ford 法を使わない（上限のガード）
                disasterbench.run_search("bellman_ford", g, s, t, TIME, funcs())

    def test_same_restricted_graph_for_all_algorithms(self):
        road = disasterdata.load_tokyo_roads("drive")
        rules = disasterrules.map_rules(road, "phase1")
        forbidden = {e for r in rules if r["type"] == "prohibit" and "car" in r["affected_modes"] for e in r["edge_ids"]}
        gc = student.apply_traffic_restrictions(road, rules, "car")
        nodes = sorted(road["nodes"])
        outside = [n for n in nodes if road["nodes"][n]["zone"] == "outside8"][:3]
        inside = [n for n in nodes if road["nodes"][n]["zone"] == "inside7"][:2]
        vmax = max(disasterdata.SPEED_KMH.values()) / 3.6
        for s in outside:
            d, p = student.dijkstra(gc, s, TIME)
            hops = student.bfs(gc, s)[0]
            for t in inside + outside:
                c = student.a_star(gc, s, t, TIME, disasterbench.lower_bound_heuristic(gc, t, vmax))[1]
                self.assertEqual(math.isinf(d[t]), math.isinf(c))
                self.assertEqual(math.isinf(d[t]), math.isinf(hops[t]))
                if math.isfinite(d[t]):
                    self.assertAlmostEqual(c, d[t])
                    self.assertFalse(set(student.reconstruct_path(gc, p, s, t)) & forbidden)
            for t in inside:
                self.assertEqual(d[t], math.inf)                      # 環七の外側から内側へは、一般車両は流入できない
