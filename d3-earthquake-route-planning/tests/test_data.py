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
        self.assertEqual(disasterdata.TINY_NAMES, ("basic", "chain", "chain_reversed", "destinations", "dynamic", "hops", "negative", "negcycle", "ring"))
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
        self.assertGreater(len(walk["edges"]), len(road["edges"]))        # 一方通行の逆向きも歩ける（徒歩は Strict）
        self.assertEqual({z for n in road["nodes"].values() for z in [n["zone"]]} >= {"inside7", "ring7", "ring8", "outside8"}, True)

    def test_waterfront(self):
        g = disasterdata.load_waterfront_roads("drive")
        w = disasterdata.load_waterfront_roads("walk")
        meta = g["meta"]
        self.assertIn("OpenStreetMap", meta["attribution"])
        self.assertIn("ODbL", meta["license"])
        self.assertEqual(meta["bbox_south_west_north_east"], [35.625, 139.75, 35.685, 139.825])
        self.assertEqual(len(g["nodes"]), meta["counts"]["nodes"])
        self.assertTrue(3000 <= len(g["nodes"]) <= 10000 and 8000 <= len(w["edges"]) <= 30000)
        self.assertTrue(all(e["length_m"] > 0 and e["time_s"] > 0 for e in g["edges"].values()))
        for e in list(g["edges"].values())[:300]:                        # 道路の長さは直線距離（Haversine）以上
            a, b = g["nodes"][e["from"]], g["nodes"][e["to"]]
            self.assertGreaterEqual(e["length_m"] + 0.2, disastergraph.haversine_m(a["lat"], a["lon"], b["lat"], b["lon"]))
        oneway = [e for e in g["edges"].values() if e["oneway"]]
        self.assertTrue(oneway)
        pairs = {(e["from"], e["to"], e["osm_way_id"]) for e in g["edges"].values()}
        self.assertTrue(all((e["to"], e["from"], e["osm_way_id"]) not in pairs for e in oneway[:500]))   # 一方通行は逆向きの辺がない（車両）
        self.assertTrue(all({"bridge_id", "tunnel", "layer", "maxspeed"} <= set(e) for e in list(g["edges"].values())[:50]))
        self.assertGreater(len(w["edges"]), len(g["edges"]))
        strict = disasterdata.load_waterfront_roads("walk", walk_model="strict")
        self.assertLess(len(strict["edges"]), len(w["edges"]))           # Proxy は Strict ＋ 仮想歩道辺

    def test_waterfront_bridges_places_facilities(self):
        g = disasterdata.load_waterfront_roads("drive")
        w = disasterdata.load_waterfront_roads("walk")
        bridges = disasterdata.load_waterfront_bridges()
        labels = {b["label"] for b in bridges}
        for name in ["晴海大橋", "豊洲大橋", "東雲橋", "勝鬨橋", "木遣り橋", "黎明橋", "相生橋"]:
            self.assertIn(name, labels)
        self.assertNotIn("築地大橋", labels)                             # 取得した OSM のデータに名前がない橋は使わない
        ids = disasterdata.bridge_edges(g, bridges, ["晴海大橋"])
        self.assertTrue(ids and all(g["edges"][e]["bridge"] for e in ids))
        self.assertTrue(all(e in w["edges"] for e in disasterdata.bridge_edges(w, bridges, ["晴海大橋"])))
        with self.assertRaises(ValueError):
            disasterdata.bridge_edges(g, bridges, ["存在しない橋"])
        places = disasterdata.load_waterfront_places()
        self.assertEqual([p["place"] for p in places], ["東雲", "豊洲", "有明", "辰巳", "晴海", "勝どき", "月島", "築地", "銀座", "新富町"])
        self.assertTrue(all(p["drive_node"] in g["nodes"] and p["walk_node"] in w["nodes"] and p["drive_snap_m"] < 150 for p in places))
        fac = disasterdata.load_waterfront_facilities()
        self.assertTrue(len(fac) > 100 and all(f["node_id"] in w["nodes"] and f["kind"] in ("park", "assembly_point") for f in fac))

    def test_scaling_graphs(self):
        for structure in ("grid", "random"):
            g = disasterdata.make_scaling_graph(50, seed=1, structure=structure)
            self.assertEqual(g, disasterdata.make_scaling_graph(50, seed=1, structure=structure))
            self.assertLessEqual(len(g["nodes"]), 50)
            self.assertLessEqual(len(g["edges"]), 500)
            self.assertTrue(all(e["time_s"] > 0 for e in g["edges"].values()))
        with self.assertRaises(ValueError):
            disasterdata.make_scaling_graph(10, structure="hex")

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
        p2 = {r["regulation_id"]: r for r in disasterrules.map_rules(road, "phase2", ["1"])}
        self.assertEqual(p2["P2-EMERGENCY-ROUTES"]["national_routes"], ["1"])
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
