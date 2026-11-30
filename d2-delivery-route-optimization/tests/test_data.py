"""教員提供のデータ・モジュールの確認（学生の実装は使わない）"""

import json
import math
import unittest
from pathlib import Path

import deliveryenv
import roadgraph
import routebench
import routedata

DATA = Path(routedata.__file__).resolve().parent / "data"


class TestData(unittest.TestCase):
    def test_tiny(self):
        self.assertIn("town2", routedata.TINY_NAMES)
        t = routedata.load_tiny("unreachable_matrix")
        self.assertTrue(math.isinf(t["cost"][0][3]))
        with self.assertRaises(KeyError):
            routedata.load_tiny("nothing")

    def test_synthetic_reproducible(self):
        self.assertEqual(routedata.make_points(30, "cluster", 4), routedata.make_points(30, "cluster", 4))
        self.assertNotEqual(routedata.make_points(30, "cluster", 4), routedata.make_points(30, "cluster", 5))
        pts = routedata.make_points(50, "center", 1, size=10.0, depot="corner")
        self.assertEqual(pts[0], (0.0, 0.0))
        self.assertTrue(all(0 <= x <= 10 and 0 <= y <= 10 for x, y in pts))
        with self.assertRaises(ValueError):
            routedata.make_points(3, "spiral")
        o = routedata.make_orders(20, 3)
        self.assertEqual(sorted(o), list(range(1, 21)))
        self.assertTrue(all(v["earliest"] <= v["latest"] for v in o.values()))

    def test_amazon(self):
        meta = routedata.load_amazon_routes()
        self.assertIn("CC BY-NC 4.0", meta["license"])
        for i in range(3):
            inst = routedata.amazon_instance(i)
            n = len(inst["cost"])
            self.assertEqual(sorted(inst["actual_route"]), list(range(1, n)))
            self.assertTrue(all(inst["cost"][k][k] == 0 for k in range(n)))
            self.assertNotEqual(inst["actual_route"], sorted(inst["actual_route"]))   # 番号から実際の順が分からない
            self.assertTrue(any(inst["cost"][a][b] != inst["cost"][b][a] for a in range(5) for b in range(5)))
        small = routedata.amazon_instance(0, 8)
        self.assertEqual(len(small["cost"]), 9)
        self.assertTrue(small["subproblem"])
        for r in meta["routes"]:
            self.assertNotIn("lat", r["stops"][0])                 # 元の緯度経度は同梱しない

    def test_drone(self):
        rows = routedata.load_drone_flights()
        self.assertEqual(len(rows), 30)
        self.assertTrue(all(r["energy_Wh"] > 0 and r["horizontal_distance_m"] > 0 for r in rows))
        self.assertEqual({r["payload_g"] for r in rows}, {0.0, 250.0, 500.0})
        ex = routedata.load_drone_example()
        self.assertGreater(len(ex), 100)

    def test_nihonbashi_graph(self):
        road = roadgraph.load_nihonbashi()
        g, meta = road["graph"], roadgraph.nihonbashi_metadata()
        self.assertEqual(len(g), meta["counts"]["nodes"])
        self.assertEqual(sum(len(v) for v in g.values()), meta["counts"]["edges"])
        self.assertIn("OpenStreetMap", meta["attribution"])
        self.assertIn("ODbL", meta["license"])
        self.assertTrue(all(w > 0 for nbrs in g.values() for _, w in nbrs))
        oneway = [e for e in road["edges"] if e["oneway"] == "True"]
        reverse = {(int(e["from"]), int(e["to"])) for e in road["edges"]}
        self.assertTrue(any((int(e["to"]), int(e["from"])) not in reverse for e in oneway))   # 逆向きの辺がない一方通行がある
        for e in road["edges"][:50]:                       # 長さは直線距離（Haversine）以上
            a, b = road["latlon"][int(e["from"])], road["latlon"][int(e["to"])]
            self.assertGreaterEqual(float(e["length_m"]) + 0.05, roadgraph.haversine_m(*a, *b))
        t = roadgraph.load_nihonbashi("time", "rush")
        self.assertEqual(len(t["graph"]), len(g))
        with self.assertRaises(ValueError):
            roadgraph.load_nihonbashi("speed")

    def test_haversine(self):
        self.assertAlmostEqual(roadgraph.haversine_m(35.0, 139.0, 35.0, 139.0), 0.0)
        self.assertAlmostEqual(roadgraph.haversine_m(0.0, 0.0, 1.0, 0.0) / 1000, 111.19, places=1)

    def test_scenarios(self):
        tc = deliveryenv.make_tokyo_challenge(10, 1)
        self.assertEqual(len(tc["stops"]), 11)
        self.assertEqual(len(set(tc["stops"])), 11)
        self.assertIn("Hybrid", tc["data_type"])
        self.assertEqual(len(deliveryenv.restaurant_orders("lunch")), 30)
        rg = deliveryenv.restaurant_graph("blocked")
        self.assertNotIn(deliveryenv.AISLE_BLOCK[0], rg["graph"])
        city = roadgraph.make_grid_city(6, 6, seed=1)
        self.assertEqual(len(city["graph"]), 36)
        self.assertEqual(routebench.route_problems([2, 1, 1], 4), ["同じ配送先を 2 回以上訪問しています: [1]",
                                                                    "訪問していない配送先があります: [3]"])
        self.assertEqual(routebench.route_problems([0, 1, 2, 3], 4)[0][:5], "拠点がルー")

    def test_licenses_and_sources_present(self):
        text = (DATA / "dataset_sources.md").read_text(encoding="utf-8")
        for word in ["OpenStreetMap", "ODbL", "CC BY-NC 4.0", "CC BY 4.0", "SHA-256"]:
            self.assertIn(word, text)
        self.assertTrue(json.loads((DATA / "tiny" / "tiny_instances.json").read_text(encoding="utf-8"))["instances"])
