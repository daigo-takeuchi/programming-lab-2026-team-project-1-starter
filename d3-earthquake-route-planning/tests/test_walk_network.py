"""徒歩のネットワーク（Strict Pedestrian Network・Proxy Sidewalk Network）の確認（教員提供のモジュール。2026-12-01 の改訂、案 E）

foot=no の車道を徒歩の辺として直接使わないこと、仮想歩道辺が根拠のある区間だけにあること、閉塞・規制との関係、車両のグラフが変わらないことを確かめる。
"""

import csv
import hashlib
import json
import math
import unittest
from pathlib import Path

import disasterdata
from tests.common import TIME
from tests.notebook_tasks import student

EDGES = list(csv.DictReader(open(Path(disasterdata.DATA_DIR) / "real" / "tokyo_waterfront_roads_edges.csv", encoding="utf-8")))
BY_ID = {r["edge_id"]: r for r in EDGES}


def drive_hash(g):
    return hashlib.sha256(json.dumps(sorted((k, v["from"], v["to"], v["time_s"], v["length_m"], v["risk"], sorted(v["modes"]))
                                            for k, v in g["edges"].items()), ensure_ascii=False).encode()).hexdigest()[:16]


class TestWalkNetworks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.strict = disasterdata.load_waterfront_roads("walk", walk_model="strict")
        cls.proxy = disasterdata.load_waterfront_roads("walk", walk_model="proxy")
        cls.rows = disasterdata.load_waterfront_proxy_sidewalks()

    def road_edges(self, g):
        return {eid: e for eid, e in g["edges"].items() if e.get("walk_kind") == "road"}

    def test_foot_no_road_edges_are_not_walk_edges(self):
        denied = {r["edge_id"] for r in EDGES if r["foot_tag"] in ("no", "private", "use_sidepath")}
        self.assertTrue(denied)
        for g in (self.strict, self.proxy):
            used = {eid[:-1] if eid.endswith("w") else eid for eid in self.road_edges(g)}
            self.assertFalse(used & denied)

    def test_tunnels_motorways_and_access_restrictions(self):
        for g in (self.strict, self.proxy):
            for eid in self.road_edges(g):
                r = BY_ID[eid[:-1] if eid.endswith("w") else eid]
                self.assertNotIn(r["road_type"], ("motorway", "motorway_link"))
                if r["tunnel"] == "True" or r["access"] in ("no", "private"):
                    self.assertIn(r["foot_tag"], disasterdata.FOOT_ALLOWED, eid)
        tunnel_rows = [r for r in self.rows if r["tunnel"] == "True"]
        self.assertEqual(len(tunnel_rows), 20)
        self.assertFalse(any(r["adopted"] for r in tunnel_rows))
        self.assertTrue(disasterdata.waterfront_strict_walkable({"foot_tag": "yes", "access": "no", "tunnel": "True"}))
        self.assertFalse(disasterdata.waterfront_strict_walkable({"foot_tag": "no", "access": "yes", "tunnel": "False"}))
        self.assertFalse(disasterdata.waterfront_strict_walkable({"foot_tag": "", "access": "", "tunnel": "True"}))
        self.assertFalse(disasterdata.waterfront_strict_walkable({"foot_tag": "", "access": "private", "tunnel": "False"}))
        self.assertTrue(disasterdata.waterfront_strict_walkable({"foot_tag": "", "access": "", "tunnel": "False"}))

    def test_proxy_edges_have_evidence_and_are_traceable(self):
        adopted = {r["source_edge_id"]: r for r in self.rows if r["adopted"]}
        proxies = {eid: e for eid, e in self.proxy["edges"].items() if e.get("walk_kind") == "proxy_sidewalk"}
        self.assertEqual(len(proxies), 2 * len(adopted))
        for eid, e in proxies.items():
            self.assertTrue(eid.startswith("ps_"))
            r = adopted[e["source_edge_id"]]                              # 採用した根拠の行がある
            self.assertGreaterEqual(float(r["coverage"]), 0.9)
            self.assertTrue(r["start_support"] and r["end_support"])
            self.assertNotEqual(r["tunnel"], "True")
            self.assertNotIn("sidewalk=no", r["sidewalk_tags"].split(";"))
            self.assertEqual(e["osm_way_id"], BY_ID[e["source_edge_id"]]["osm_way_id"])
            self.assertEqual(BY_ID[e["source_edge_id"]]["foot_tag"], "no")
            self.assertIn(e["proxy_confidence"], ("high", "medium"))
            self.assertEqual(e["modes"], ["walk"])
            self.assertEqual({e["from"], e["to"]}, {r["from"], r["to"]})

    def test_partial_and_missing_evidence_are_not_adopted(self):
        proxy_src = {e["source_edge_id"] for e in self.proxy["edges"].values() if e.get("walk_kind") == "proxy_sidewalk"}
        rejected = [r for r in self.rows if not r["adopted"]]
        self.assertTrue(any(r["reason"].startswith("一部") for r in rejected))
        self.assertFalse({r["source_edge_id"] for r in rejected} & proxy_src)
        by_way = {}
        for r in self.rows:
            by_way.setdefault(r["osm_way_id"], []).append(r)
        mixed = [w for w, rs in by_way.items() if any(r["adopted"] for r in rs) and not all(r["adopted"] for r in rs)]
        self.assertTrue(mixed)                                          # 一部の区間だけ採用した way がある（全区間を通れる扱いにしない）

    def test_strict_has_no_proxy_edges(self):
        self.assertFalse(any(e.get("walk_kind") == "proxy_sidewalk" or eid.startswith("ps_") for eid, e in self.strict["edges"].items()))
        self.assertEqual(self.strict["meta"]["walk_model"], "strict")
        with self.assertRaises(ValueError):
            disasterdata.load_waterfront_roads("walk", walk_model="assumed")

    def test_bridge_closure_closes_proxy_sidewalks(self):
        bridges = disasterdata.load_waterfront_bridges()
        ids = disasterdata.bridge_edges(self.proxy, bridges, ["晴海大橋", "東雲橋", "豊洲大橋"])
        self.assertTrue(any(eid.startswith("ps_") for eid in ids))
        drive_ids = disasterdata.bridge_edges(disasterdata.load_waterfront_roads("drive"), bridges, ["晴海大橋", "東雲橋", "豊洲大橋"])
        closed = disasterdata.walk_edges_for(self.proxy, drive_ids)
        left = [e for eid, e in self.proxy["edges"].items() if eid not in closed and e.get("source_edge_id") in drive_ids]
        self.assertEqual(left, [])

    def test_vehicle_only_rules_do_not_affect_walking(self):
        some = sorted(e for e in self.proxy["edges"] if e.startswith("ps_"))[:20]
        rules = [{"regulation_id": "V", "type": "prohibit", "edge_ids": some, "affected_modes": ["car"]}]
        g = student.apply_traffic_restrictions(self.proxy, rules, "walk")
        self.assertTrue(set(some) <= set(g["edges"]))
        closed = student.apply_road_closures(self.proxy, disasterdata.walk_edges_for(self.proxy, [self.proxy["edges"][some[0]]["source_edge_id"]]))
        self.assertNotIn(some[0], closed["edges"])                     # 物理的な閉塞は徒歩にも及ぶ

    def test_drive_graphs_unchanged(self):
        self.assertEqual(drive_hash(disasterdata.load_waterfront_roads("drive")), "dced51124011a344")   # 改訂の前（1ce55ba）の値と同じ
        self.assertEqual(drive_hash(disasterdata.load_tokyo_roads("drive")), "4c2f4bbf1663f84f")
        self.assertFalse(any("walk" in e["modes"] for e in disasterdata.load_waterfront_roads("drive")["edges"].values()))

    def test_major_roads_walk_is_strict(self):
        rows = list(csv.DictReader(open(Path(disasterdata.DATA_DIR) / "real" / "tokyo_major_roads_edges.csv", encoding="utf-8")))
        denied = {r["edge_id"] for r in rows if r["foot"] != "True"}
        w = disasterdata.load_tokyo_roads("walk")
        self.assertFalse({eid[:-1] if eid.endswith("w") else eid for eid in w["edges"]} & denied)
        self.assertFalse(any(e.get("walk_kind") == "proxy_sidewalk" for e in w["edges"].values()))

    def test_waterfront_rail_access(self):
        for model in ("strict", "proxy"):
            mm = disasterdata.load_rail(network="waterfront", walk_model=model)
            s_, w_, n_, e_ = disasterdata.WATERFRONT_BBOX
            st = [n for n in mm["nodes"] if n.startswith("st_")]
            self.assertTrue(st and all(s_ <= mm["nodes"][n]["lat"] <= n_ and w_ <= mm["nodes"][n]["lon"] <= e_ for n in st))
            acc = [e for e in mm["edges"].values() if e["kind"] == "access"]
            self.assertTrue(acc and all(e["length_m"] <= disasterdata.WATERFRONT_ACCESS_MAX_M * 1.3 + 0.1 for e in acc))
            for s in mm["meta"]["access_skipped"]:
                self.assertFalse(any(e["kind"] == "access" and s in (e["from"], e["to"]) for e in mm["edges"].values()))
            self.assertTrue(all(e["modes"] == ["rail"] for e in mm["edges"].values() if e["kind"] == "rail"))


if __name__ == "__main__":
    unittest.main()
