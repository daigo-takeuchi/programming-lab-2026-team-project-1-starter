"""動的な再計画・戦略の評価（D3-L2-5・6）。未来の情報を使わないこと、到達できない試行を除かないこと"""

import copy
import unittest

import disasterdata
import disasterenv
from tests.common import TIME, edge, graph, tiny
from tests.notebook_tasks import student


class TestReplan(unittest.TestCase):
    def test_tiny(self):
        dy = tiny("dynamic")
        before = copy.deepcopy((dy["graph"], dy["events"]))
        for key, node, t in [("plan_at_0", "S", 0.0), ("plan_at_M_time_10", "M", 10.0), ("plan_at_M_time_12", "M", 12.0),
                             ("plan_at_U_time_40", "U", 40.0), ("plan_at_U_time_120", "U", 120.0)]:
            self.assertEqual(student.replan_route(dy["graph"], {"node": node, "time": t}, "T", dy["events"], TIME), dy["expected"][key], key)
        self.assertEqual((dy["graph"], dy["events"]), before)

    def test_no_future_information_and_order(self):
        g = graph({"a": edge("s", "t", 1), "b": edge("s", "m", 2), "c": edge("m", "t", 2)})
        ev = [{"event_id": "1", "event_time": 0, "known_time": 50, "type": "close", "edge_id": "a"}]
        self.assertEqual(student.replan_route(g, {"node": "s", "time": 49.9}, "t", ev, TIME), ["a"])
        self.assertEqual(student.replan_route(g, {"node": "s", "time": 50}, "t", ev, TIME), ["b", "c"])
        ev2 = ev + [{"event_id": "2", "event_time": 60, "known_time": 70, "type": "reopen", "edge_id": "a"}]
        self.assertEqual(student.replan_route(g, {"node": "s", "time": 65}, "t", ev2, TIME), ["b", "c"])
        self.assertEqual(student.replan_route(g, {"node": "s", "time": 70}, "t", ev2, TIME), ["a"])
        ev3 = [{"event_id": "x", "event_time": 0, "known_time": 0, "type": "close", "edge_id": "zz"}]     # graph にない辺は無視
        self.assertEqual(student.replan_route(g, {"node": "m", "time": 0}, "t", ev3, TIME), ["c"])

    def test_planner_argument(self):
        dy = tiny("dynamic")
        calls = []

        def planner(g, s, t, w):
            calls.append((s, t, sorted(g["edges"])))
            return ["fake"]
        self.assertEqual(student.replan_route(dy["graph"], {"node": "M", "time": 12.0}, "T", dy["events"], TIME, planner=planner), ["fake"])
        self.assertEqual(calls[0][:2], ("M", "T"))
        self.assertNotIn("d2", calls[0][2])                 # planner には閉塞を反映したグラフを渡す
        self.assertIn("d4", calls[0][2])                    # 未来の閉塞（d4 は時刻 30）は反映しない
        bfs_planner = lambda g, s, t, w: student.reconstruct_path(g, student.bfs(g, s)[1], s, t)      # noqa: E731
        self.assertEqual(student.replan_route(dy["graph"], {"node": "S", "time": 0.0}, "T", dy["events"], TIME, planner=bfs_planner), ["d1", "d2"])
        self.assertEqual(student.replan_route(dy["graph"], {"node": "M", "time": 12.0}, "T", dy["events"], TIME), dy["expected"]["plan_at_M_time_12"])

    def test_actual_closure_blocks_even_if_unknown(self):
        g = graph({"a": edge("s", "m", 1), "b": edge("m", "t", 1), "c": edge("s", "t", 10), "d": edge("m", "s", 1)})
        ev = [{"event_id": "1", "event_time": 0.0, "known_time": 999.0, "type": "close", "edge_id": "b"}]
        trip = disasterenv.simulate_trip(g, "s", "t", ev, "replan", student.replan_route, TIME)
        self.assertNotIn("b", trip["path"])                 # 情報が届く前でも、実際に閉塞した道路は通らない
        self.assertEqual((trip["reached"], trip["violations"], trip["time_s"], trip["path"]), (True, 0, 12.0, ["a", "d", "c"]))   # 移動した時間はリセットしない
        self.assertEqual(trip["traveled_m"], 120.0)

    def test_simulation_strategies(self):
        dy = tiny("dynamic")
        fixed = disasterenv.simulate_trip(dy["graph"], "S", "T", dy["events"], "fixed", student.replan_route, TIME)
        replan = disasterenv.simulate_trip(dy["graph"], "S", "T", dy["events"], "replan", student.replan_route, TIME)
        self.assertFalse(fixed["reached"])
        self.assertEqual((replan["reached"], replan["path"], replan["time_s"]), (True, ["d1", "d5", "d4"], 34.0))
        self.assertGreater(replan["traveled_m"], 0)

    def test_common_events_fair_and_violation_free(self):
        city = disasterdata.make_small_city(10, 10, seed=1)
        pairs = disasterenv.sample_od_pairs(city, 8, 2, min_dist_m=800)
        events = disasterenv.closures_to_events(disasterenv.random_closures(city, 15, 3), event_time=30.0, known_time=60.0)
        before = copy.deepcopy(events)
        for strategy in ["fixed", "replan", "oracle"]:
            trips = [disasterenv.simulate_trip(city, s, t, events, strategy, student.replan_route, TIME) for s, t in pairs]
            self.assertTrue(all(tr["violations"] == 0 for tr in trips))
        self.assertEqual(events, before)


class TestEvaluate(unittest.TestCase):
    TR = [{"reached": True, "time_s": 100.0, "traveled_m": 1000.0, "wait_s": 0.0, "replans": 1, "violations": 0},
          {"reached": False, "time_s": 50.0, "traveled_m": 400.0, "wait_s": 10.0, "replans": 2, "violations": 0},
          {"reached": True, "time_s": 300.0, "traveled_m": 1600.0, "wait_s": 0.0, "replans": 0, "violations": 1}]

    def test_values(self):
        r = student.evaluate_routing_strategy(self.TR)
        self.assertEqual((r["n"], r["reached"]), (3, 2))
        self.assertAlmostEqual(r["reach_rate"], 2 / 3)
        self.assertEqual(r["mean_time_s_reached"], 200.0)
        self.assertEqual(r["mean_traveled_m"], 1000.0)
        self.assertEqual((r["total_wait_s"], r["total_replans"], r["total_violations"]), (10.0, 3, 1))

    def test_unreached_not_excluded(self):
        r = student.evaluate_routing_strategy([self.TR[1]])
        self.assertEqual((r["n"], r["reached"], r["reach_rate"], r["mean_time_s_reached"]), (1, 0, 0.0, None))
        self.assertEqual(r["mean_traveled_m"], 400.0)
