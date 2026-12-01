"""リスク調整つきコスト・目的地の選択（D3-L2-3・4）"""

import math
import unittest

from tests.common import LENGTH, TIME, edge, graph, tiny
from tests.notebook_tasks import student


class TestRisk(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(student.calculate_risk_adjusted_cost({"time_s": 30.0, "risk": 4.0}, 2.5), 40.0)
        self.assertEqual(student.calculate_risk_adjusted_cost({"time_s": 30.0, "risk": 4.0}, 0), 30.0)
        self.assertEqual(student.calculate_risk_adjusted_cost({"time_s": 7.0, "risk": 0.0}, 100), 7.0)
        with self.assertRaises(ValueError):
            student.calculate_risk_adjusted_cost({"time_s": 1.0, "risk": 1.0}, -0.1)

    def test_route_changes_with_weight(self):
        b = tiny("basic")
        g = b["graph"]
        _, p = student.dijkstra(g, "A", lambda e: student.calculate_risk_adjusted_cost(e, 10.0))
        self.assertEqual(student.reconstruct_path(g, p, "A", "F"), b["expected"]["risk10_path_A_F"])
        self.assertEqual(student.dijkstra(g, "A", lambda e: student.calculate_risk_adjusted_cost(e, 10.0))[0]["F"], b["expected"]["risk10_cost_A_F"])
        times, risks = [], []
        for w in [0, 1, 5, 10, 50]:
            _, p = student.dijkstra(g, "A", lambda e, w=w: student.calculate_risk_adjusted_cost(e, w))
            path = student.reconstruct_path(g, p, "A", "F")
            times.append(sum(g["edges"][x]["time_s"] for x in path))
            risks.append(sum(g["edges"][x]["risk"] for x in path))
        self.assertEqual(times, sorted(times))                      # 重みを大きくすると時間は増え、
        self.assertEqual(risks, sorted(risks, reverse=True))        # リスクは減る（このグラフでは）


class TestDestination(unittest.TestCase):
    def test_tiny(self):
        d = tiny("destinations")
        self.assertEqual(student.find_best_destination(d["graph"], "H", ["P1", "P2", "P3"], TIME), tuple(d["expected"]["best"]))
        self.assertEqual(student.find_best_destination(d["graph"], "H", ["P3", "P2", "P1"], LENGTH), tuple(d["expected"]["best_length"]))
        self.assertEqual(student.find_best_destination(d["graph"], "H", ["P3"], TIME), (None, math.inf, None))
        self.assertEqual(student.find_best_destination(d["graph"], "H", [], TIME), (None, math.inf, None))
        self.assertEqual(student.find_best_destination(d["graph"], "H", ["H", "P2"], TIME), ("H", 0.0, []))
        self.assertEqual(student.find_best_destination(d["graph"], "H", ["NOPE", "P2"], TIME)[0], "P2")

    def test_tie_by_id(self):
        g = graph({"a": edge("s", "y", 5), "b": edge("s", "x", 5)})
        self.assertEqual(student.find_best_destination(g, "s", ["y", "x"], TIME), ("x", 5, ["b"]))
