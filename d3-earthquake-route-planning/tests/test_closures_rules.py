"""道路閉塞・交通規制（D3-L2-1・2）"""

import copy
import math
import unittest

import disasterdata
import disasterrules
from tests.common import TIME, edge, graph, tiny
from tests.notebook_tasks import student


class TestClosures(unittest.TestCase):
    def test_tiny(self):
        b = tiny("basic")
        g = b["graph"]
        before = copy.deepcopy(g)
        g2 = student.apply_road_closures(g, ["e09"])
        self.assertEqual(g, before)
        self.assertNotIn("e09", g2["edges"])
        self.assertEqual(set(g2["nodes"]), set(g["nodes"]))
        self.assertEqual(student.dijkstra(g2, "A", TIME)[0]["F"], b["expected"]["closed_e09_time_A_F"])
        g3 = student.apply_road_closures(g, {"e05", "e09"})
        self.assertEqual(student.dijkstra(g3, "A", TIME)[0]["F"], b["expected"]["closed_e05_e09_time_A_F"])
        self.assertNotIn("e09", g3["out"]["B"])

    def test_closure_applies_to_every_mode_and_restore(self):
        g = graph({"a": edge("s", "t", 5), "b": edge("s", "m", 1), "c": edge("m", "t", 1)})
        closed = student.apply_road_closures(g, ["c"])
        for mode in ["walk", "car", "emergency", "disaster_response"]:
            gm = student.apply_traffic_restrictions(closed, [], mode)
            self.assertEqual(student.dijkstra(gm, "s", TIME)[0]["t"], 5)
        self.assertEqual(student.dijkstra(student.apply_road_closures(g, []), "s", TIME)[0]["t"], 2)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            student.apply_road_closures(tiny("basic")["graph"], ["zzz"])


class TestRestrictions(unittest.TestCase):
    def test_ring_model(self):
        r = tiny("ring")
        before = copy.deepcopy((r["graph"], r["rules"]))
        for mode, exp in r["expected"].items():
            gm = student.apply_traffic_restrictions(r["graph"], r["rules"], mode)
            dist, pred = student.dijkstra(gm, "O1", TIME)
            self.assertEqual(dist["O2"], exp["time_O1_O2"], mode)
            self.assertEqual(student.reconstruct_path(gm, pred, "O1", "O2"), exp["path_O1_O2"], mode)
            self.assertEqual(None if math.isinf(dist["I2"]) else dist["I2"], exp["time_O1_I2"], mode)
            self.assertEqual(len(gm["edges"]), exp["edges"], mode)
        self.assertEqual((r["graph"], r["rules"]), before)

    def test_inflow_vs_along_ring(self):
        r = tiny("ring")
        gc = student.apply_traffic_restrictions(r["graph"], r["rules"], "car")
        self.assertTrue(math.isfinite(student.dijkstra(gc, "R1", TIME)[0]["R3"]))      # 環状線に沿っては移動できる
        self.assertTrue(math.isinf(student.dijkstra(gc, "R1", TIME)[0]["I1"]))          # 内側へは流入できない
        self.assertTrue(math.isfinite(student.dijkstra(gc, "I1", TIME)[0]["O1"]))       # 内側から外へは出られる

    def test_delay_is_not_prohibition(self):
        g = graph({"x": edge("a", "b", 10), "y": edge("b", "c", 10)})
        rules = [{"type": "delay", "edge_ids": ["x"], "affected_modes": ["car"], "delay_s": 100.0},
                 {"type": "delay", "edge_ids": ["x"], "affected_modes": ["car", "emergency"], "delay_s": 5.0}]
        gc = student.apply_traffic_restrictions(g, rules, "car")
        self.assertEqual(gc["edges"]["x"]["time_s"], 115.0)
        self.assertEqual(student.apply_traffic_restrictions(g, rules, "emergency")["edges"]["x"]["time_s"], 15.0)
        self.assertEqual(student.apply_traffic_restrictions(g, rules, "walk")["edges"]["x"]["time_s"], 10)
        self.assertEqual(g["edges"]["x"]["time_s"], 10)

    def test_modes_and_vehicle_classes(self):
        g = graph({"x": edge("a", "b", 1, modes=["walk"]), "y": edge("a", "b", 9)})
        rules = [{"type": "prohibit", "edge_ids": ["y"], "affected_modes": ["car", "disaster_response"]}]
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules, "car")["edges"]), [])
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules, "emergency")["edges"]), ["y"])
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules, "walk")["edges"]), ["x", "y"])
        with self.assertRaises(ValueError):
            student.apply_traffic_restrictions(g, [{"type": "close", "edge_ids": [], "affected_modes": ["car"]}], "car")

    def test_real_phase1_no_inflow_for_cars(self):
        road = disasterdata.load_tokyo_roads("drive")
        rules = disasterrules.map_rules(road, "phase1")
        by_id = {r["regulation_id"]: r for r in rules}                 # リストの位置ではなく ID で特定する
        inflow = set(by_id["P1-RING7-INFLOW"]["edge_ids"])
        emergency_only = set(by_id["P1-EMERGENCY-ONLY"]["edge_ids"])
        gc = student.apply_traffic_restrictions(road, rules, "car")
        self.assertTrue(inflow)
        self.assertFalse(inflow & set(gc["edges"]))
        self.assertFalse(emergency_only & set(gc["edges"]))
        ring = [eid for eid, e in road["edges"].items()
                if road["nodes"][e["from"]]["zone"] == "ring7" and road["nodes"][e["to"]]["zone"] == "ring7"]
        self.assertTrue(set(ring) - emergency_only <= set(gc["edges"]))    # 環七の上の辺は残る（環七全体を閉鎖しない）
        ge = student.apply_traffic_restrictions(road, rules, "emergency")
        self.assertEqual(len(ge["edges"]), len(road["edges"]))             # 緊急自動車はどの規制の対象でもない
        gd = student.apply_traffic_restrictions(road, rules, "disaster_response")
        self.assertTrue(inflow - emergency_only <= set(gd["edges"]))        # 流入禁止は対象外
        self.assertFalse(emergency_only & set(gd["edges"]))                # 流入禁止の対象外でも、専用路の規制は残る（重なり）

    def test_overlapping_rules_all_must_allow(self):
        g = graph({"x": edge("a", "b", 10), "y": edge("b", "c", 10)})
        rules = [{"regulation_id": "R1", "type": "prohibit", "edge_ids": ["x"], "affected_modes": ["car"]},
                 {"regulation_id": "R2", "type": "prohibit", "edge_ids": ["x", "y"], "affected_modes": ["disaster_response"]},
                 {"regulation_id": "R3", "type": "delay", "edge_ids": ["y"], "affected_modes": ["car"], "delay_s": 50.0}]
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules, "car")["edges"]), ["y"])
        self.assertEqual(student.apply_traffic_restrictions(g, rules, "car")["edges"]["y"]["time_s"], 60.0)
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules, "disaster_response")["edges"]), [])
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules[::-1], "disaster_response")["edges"]), [])   # 規則の順番によらない
        self.assertEqual(sorted(student.apply_traffic_restrictions(g, rules, "emergency")["edges"]), ["x", "y"])
        closed = student.apply_road_closures(g, ["y"])                          # 物理的な閉塞は、規制の対象外の移動手段でも通れない
        self.assertEqual(sorted(student.apply_traffic_restrictions(closed, rules, "emergency")["edges"]), ["x"])

    def test_phase2_and_release(self):
        road = disasterdata.load_tokyo_roads("drive")
        p2 = {r["regulation_id"]: r for r in disasterrules.map_rules(road, "phase2")}
        g2 = student.apply_traffic_restrictions(road, list(p2.values()), "disaster_response")
        self.assertTrue(set(p2["P2-EMERGENCY-ROUTES"]["edge_ids"]) <= set(g2["edges"]))   # 緊急交通路は災害応急対策車両は通れる
        released = student.apply_traffic_restrictions(road, disasterrules.map_rules(road, "normal"), "car")
        self.assertEqual(len(released["edges"]), len(road["edges"]))                    # 規制の解除
