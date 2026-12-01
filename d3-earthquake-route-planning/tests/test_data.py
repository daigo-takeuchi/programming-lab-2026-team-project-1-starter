"""教員提供のデータ・モジュールの確認（学生の実装は使わない）"""

import json
import math
import unittest
from pathlib import Path

import disasterbench
import disasterdata
import disasterenv
import disastergraph
import disasterrules

DATA = Path(disasterdata.__file__).resolve().parent / "data"


class TestData(unittest.TestCase):
    def test_tiny(self):
        self.assertEqual(disasterdata.TINY_NAMES, ("basic", "destinations", "dynamic", "ring"))
        with self.assertRaises(KeyError):
            disasterdata.load_tiny("nothing")

    def test_small_city(self):
        c = disasterdata.make_small_city()
        self.assertEqual(len(c["nodes"]), 400)
        self.assertEqual(c, disasterdata.make_small_city())
        self.assertTrue(any(e["bridge"] for e in c["edges"].values()))

    def test_tokyo_roads(self):
        road = disasterdata.load_tokyo_roads("drive")
        meta = road["meta"]
        self.assertIn("OpenStreetMap", meta["attribution"])
        self.assertIn("ODbL", meta["license"])
        self.assertEqual(len(road["nodes"]), meta["counts"]["nodes"])
        self.assertTrue(all(e["length_m"] > 0 and e["time_s"] > 0 for e in road["edges"].values()))
        self.assertTrue(any(e["oneway"] for e in road["edges"].values()))
        for e in list(road["edges"].values())[:200]:                     # 道路の長さは直線距離（Haversine）以上
            a, b = road["nodes"][e["from"]], road["nodes"][e["to"]]
            self.assertGreaterEqual(e["length_m"] + 0.2, disastergraph.haversine_m(a["lat"], a["lon"], b["lat"], b["lon"]))
        walk = disasterdata.load_tokyo_roads("walk")
        self.assertGreater(len(walk["edges"]), len(road["edges"]))        # 一方通行の逆向きも歩ける
        self.assertEqual({z for n in road["nodes"].values() for z in [n["zone"]]} >= {"inside7", "ring7", "ring8", "outside8"}, True)

    def test_detail_and_facilities(self):
        walk = disasterdata.load_detail_roads("walk")
        fac = disasterdata.load_detail_facilities()
        self.assertTrue(fac)
        self.assertTrue(all(f["node_id"] in walk["nodes"] for f in fac))

    def test_rail(self):
        rail = disasterdata.load_rail(with_access=False)
        self.assertIn("CC BY 4.0", rail["meta"]["license"] if "meta" in rail else disasterdata.load_rail()["meta"]["license"])
        lines = {e["line"] for e in rail["edges"].values() if e["kind"] == "rail"}
        self.assertGreater(len(lines), 30)
        tr = [e for e in rail["edges"].values() if e["kind"] == "transfer"]
        self.assertTrue(all(rail["nodes"][e["from"]]["group"] == rail["nodes"][e["to"]]["group"] for e in tr))
        self.assertTrue(disasterdata.station_nodes(rail, "新宿"))

    def test_rules(self):
        table = disasterrules.load_rule_table()
        self.assertEqual({r["regulation_id"] for r in table["rules"]},
                         {"P1-RING7-INFLOW", "P1-RING8-SUPPRESS", "P1-EMERGENCY-ONLY", "P2-EMERGENCY-ROUTES"})
        road = disasterdata.load_tokyo_roads("drive")
        self.assertEqual(disasterrules.map_rules(road, "normal"), [])
        p1 = {r["regulation_id"]: r for r in disasterrules.map_rules(road, "phase1")}
        self.assertEqual(p1["P1-RING8-SUPPRESS"]["type"], "delay")             # 流入抑制は禁止ではない
        for eid in p1["P1-RING7-INFLOW"]["edge_ids"]:
            e = road["edges"][eid]
            self.assertEqual(road["nodes"][e["to"]]["zone"], "inside7")
            self.assertNotEqual(road["nodes"][e["from"]]["zone"], "inside7")
        p2 = disasterrules.map_rules(road, "phase2", ["1"])
        self.assertEqual(p2[2]["national_routes"], ["1"])
        with self.assertRaises(ValueError):
            disasterrules.map_rules(road, "phase3")

    def test_env_and_bench(self):
        c = disasterdata.make_small_city()
        a = disasterenv.random_closures(c, 10, 1)
        self.assertEqual(a, disasterenv.random_closures(c, 10, 1))
        ev = disasterenv.closures_to_events(a, 5.0, 9.0, reopen_time=20.0)
        self.assertTrue(all(e["known_time"] >= e["event_time"] or e["type"] == "reopen" for e in ev))
        self.assertEqual(disasterbench.path_change(["a", "b"], ["b", "c"]), 1 - 1 / 3)
        self.assertIsNone(disasterbench.path_change(None, []))

    def test_sources_and_licenses(self):
        text = (DATA / "dataset_sources.md").read_text(encoding="utf-8") + (DATA / "licenses" / "README.md").read_text(encoding="utf-8")
        for word in ["OpenStreetMap contributors", "ODbL", "CC BY 4.0", "国土数値情報", "警視庁", "SHA-256"]:
            self.assertIn(word, text)
        self.assertTrue(json.loads((DATA / "tiny" / "tiny_graphs.json").read_text(encoding="utf-8"))["graphs"])
        self.assertTrue(math.isfinite(1.0))
