"""教員提供のモジュール（地図・座標・幾何・計測・シミュレータ）とデータのテスト。学生の実装がなくても実行される"""

import hashlib
import json
import math
import random
import unittest

import pathbench
import pathdata
import pathenv
import pathgeometry
import pathsim
from tests.common import close, moves_allowed, path_cost, path_is_valid, relaxed_costs


class TestData(unittest.TestCase):
    def test_manifest(self):
        man = json.loads((pathdata.DATA / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(set(man["maps"]), {p.stem for p in (pathdata.DATA / "maps").glob("*.json")})
        self.assertEqual(set(man["scenarios"]), set(pathdata.list_scenarios()))
        for name, m in man["maps"].items():
            data = (pathdata.DATA / "maps" / f"{name}.json").read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), m["sha256"], name)
            g, s, t, meta = pathdata.load_map(name)
            self.assertEqual((g.height, g.width, g.resolution), (m["height"], m["width"], m["resolution_m"]))
            self.assertIn("synthetic", meta["source"])
            if m["kind"] != "arm":
                self.assertTrue(g.is_free(s) and g.is_free(t), name)
            for a, b in meta["queries"]:
                self.assertTrue(g.is_free(a) and g.is_free(b), (name, a, b))
        for name, m in man["scenarios"].items():
            data = (pathdata.DATA / "scenarios" / f"{name}.json").read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), m["sha256"], name)

    def test_kinds_and_sizes(self):
        self.assertEqual(len(pathdata.list_maps("tiny")), 7)
        self.assertGreaterEqual(len(pathdata.list_maps("small")), 4)
        self.assertEqual(len(pathdata.list_maps("realistic")), 3)
        self.assertEqual(len(pathdata.list_maps("legacy")), 3)
        self.assertEqual(len(pathdata.list_scenarios()), 5)
        for name in pathdata.list_maps():
            g, *_ = pathdata.load_map(name)
            self.assertLessEqual(g.height * g.width, 5000)

    def test_legacy_costs(self):
        """旧 E1 の地図の最短の手数（旧 README：simple 9・maze 50・blocked 到達不能）"""
        for name, steps in (("legacy_simple", 9), ("legacy_maze", 50), ("legacy_blocked", None)):
            g, s, t, _ = pathdata.load_map(name)
            d = relaxed_costs(g, s, 4, unit=True)
            self.assertEqual(d.get(t), None if steps is None else float(steps), name)

    def test_tiny_expectations(self):
        cases = {"tiny_open": (4, 2 * math.sqrt(2)), "tiny_wall": (6, 4 + math.sqrt(2)), "tiny_blocked": (None, None),
                 "tiny_corner": (None, None), "tiny_corner_side": (2, 2.0), "tiny_weighted": (5, 5.0), "tiny_narrow": (4, 4.0)}
        for name, (c4, c8) in cases.items():
            g, s, t, _ = pathdata.load_map(name)
            self.assertEqual(relaxed_costs(g, s, 4).get(t), None if c4 is None else float(c4), name)
            got8 = relaxed_costs(g, s, 8).get(t)
            self.assertTrue((got8 is None and c8 is None) or close(got8, c8), (name, got8))

    def test_random_and_corridor(self):
        a = pathdata.make_random_map(15, 20, 0.3, seed=4)
        b = pathdata.make_random_map(15, 20, 0.3, seed=4)
        self.assertEqual(a[0], b[0])
        g, s, t = a
        self.assertTrue(g.is_free(s) and g.is_free(t))
        self.assertTrue(all(g.value((0, c)) == pathenv.OCCUPIED for c in range(20)))
        for w in range(1, 10):
            g, s, t = pathdata.make_corridor_map(w)
            mid = g.width // 2
            self.assertEqual(sum(g.is_free((r, mid)) for r in range(g.height)), w)
            self.assertIsNotNone(relaxed_costs(g, s, 4).get(t))
            for p in (s, t):                        # 開始・目標は部屋の中央（壁から 0.45 m）
                self.assertTrue(close(pathgeometry.clearance(g.cell_to_world(p), g.boxes(), g.bounds()), 0.45))
        for bad in ((2, 5, 0.1), (5, 5, 1.0), (5, 5, -0.1)):
            with self.assertRaises(ValueError):
                pathdata.make_random_map(*bad)
        for bad in (0, 10):
            with self.assertRaises(ValueError):
                pathdata.make_corridor_map(bad)

    def test_scenarios(self):
        for name in pathdata.list_scenarios():
            sc = pathdata.load_scenario(name)
            self.assertTrue(sc["true_map"].is_free(sc["start"]) and sc["true_map"].is_free(sc["goal"]))
            for c in sc["hidden"]:
                self.assertEqual((sc["true_map"].value(c), sc["initial_known"].value(c)), (pathenv.OCCUPIED, pathenv.FREE))
            for ev in sc["events"]:
                self.assertNotIn(list(sc["start"]), ev["cells"] if ev["value"] else [])


class TestGrid(unittest.TestCase):
    def test_coordinates(self):
        g = pathenv.GridMap([[0] * 5 for _ in range(3)], resolution=0.5, origin=(1.0, -2.0))
        self.assertEqual(g.cell_to_world((0, 0)), (1.25, -0.75))
        self.assertEqual(g.cell_to_world((2, 4)), (3.25, -1.75))
        self.assertEqual(g.bounds(), (1.0, -2.0, 3.5, -0.5))
        self.assertEqual(g.cell_box((2, 0)), (1.0, -2.0, 1.5, -1.5))
        for r in range(3):
            for c in range(5):
                self.assertEqual(g.world_to_cell(g.cell_to_world((r, c))), (r, c))
        self.assertEqual(g.world_to_cell((1.0, -2.0)), (2, 0))
        with self.assertRaises(ValueError):
            g.world_to_cell((0.9, -1.0))
        with self.assertRaises(ValueError):
            g.world_to_cell((3.5, -1.0))

    def test_values_and_render(self):
        g, s, t = pathenv.parse_rows(["S.#", "?.G"], 1.0)
        self.assertEqual((s, t), ((0, 0), (1, 2)))
        self.assertEqual(g.value((0, 2)), pathenv.OCCUPIED)
        self.assertEqual(g.value((1, 0)), pathenv.UNKNOWN)
        self.assertEqual(g.value((5, 5)), pathenv.OCCUPIED)
        self.assertFalse(g.is_free((1, 0)) or g.is_free((-1, 0)))
        self.assertEqual(g.render([(0, 1)], {"S": s}), "S*#\n?..")
        self.assertEqual(len(g.boxes()), 1)
        self.assertEqual(len(g.boxes(include_unknown=True)), 2)
        g2 = g.with_cells({(0, 1): pathenv.OCCUPIED})
        self.assertEqual(g.value((0, 1)), pathenv.FREE)
        self.assertEqual(g2.value((0, 1)), pathenv.OCCUPIED)
        for bad in ([], [[0, 0], [0]], [[2]]):
            with self.assertRaises(ValueError):
                pathenv.GridMap(bad)
        with self.assertRaises(ValueError):
            pathenv.parse_rows(["S.x"])
        self.assertEqual(json.loads(pathenv.to_json(g))["rows"], ["..#", "?.."])

    def test_heuristics(self):
        a, b = (0, 0), (3, 5)
        self.assertEqual(pathenv.h_zero(a, b), 0.0)
        self.assertEqual(pathenv.h_manhattan(a, b), 8.0)
        self.assertTrue(close(pathenv.h_euclidean(a, b), math.sqrt(34)))
        self.assertTrue(close(pathenv.h_octile(a, b), 2 + 3 * math.sqrt(2)))
        g = pathenv.GridMap([[0] * 7 for _ in range(6)], resolution=1.0)
        d8 = relaxed_costs(g, (0, 0), 8)
        for cell, cost in d8.items():
            self.assertTrue(close(pathenv.h_octile((0, 0), cell), cost))
            self.assertLessEqual(pathenv.h_euclidean((0, 0), cell), cost + 1e-9)
        d4 = relaxed_costs(g, (0, 0), 4)
        for cell, cost in d4.items():
            self.assertEqual(pathenv.h_manhattan((0, 0), cell), cost)

    def test_rrt_radius(self):
        self.assertEqual(pathenv.rrt_star_radius(1, 5.0, 0.3), 0.3)
        self.assertTrue(close(pathenv.rrt_star_radius(100, 1.0, 10.0), math.sqrt(math.log(100) / 100)))
        self.assertEqual(pathenv.rrt_star_radius(100, 100.0, 0.5), 0.5)


class TestGeometry(unittest.TestCase):
    def test_distances(self):
        box = (1.0, 1.0, 2.0, 2.0)
        self.assertEqual(pathgeometry.point_box_distance((1.5, 1.5), box), 0.0)
        self.assertEqual(pathgeometry.point_box_distance((1.0, 1.5), box), 0.0)
        self.assertEqual(pathgeometry.point_box_distance((3.0, 1.5), box), 1.0)
        self.assertTrue(close(pathgeometry.point_box_distance((0.0, 0.0), box), math.sqrt(2)))
        self.assertEqual(pathgeometry.point_bounds_clearance((1.0, 3.0), (0, 0, 4, 4)), 1.0)
        self.assertEqual(pathgeometry.point_bounds_clearance((5.0, 1.0), (0, 0, 4, 4)), -1.0)
        self.assertEqual(pathgeometry.clearance((0.5, 0.5), [box], (0, 0, 4, 4)), 0.5)

    def test_verify(self):
        boxes, bd = [(1.0, 1.0, 2.0, 2.0)], (0.0, 0.0, 4.0, 4.0)
        self.assertTrue(pathgeometry.verify_path([(0.5, 0.5), (3.5, 0.5)], boxes, bd, 0.4)["ok"])
        r = pathgeometry.verify_path([(0.5, 0.5), (3.5, 0.5), (3.5, 3.5), (0.5, 3.5), (0.5, 1.5), (3.5, 1.5)], boxes, bd, 0.1)
        self.assertEqual((r["ok"], r["first_bad_segment"]), (False, 4))
        self.assertFalse(pathgeometry.verify_path([(0.5, 0.5), (3.5, 0.5)], boxes, bd, 0.5)["ok"])
        self.assertFalse(pathgeometry.verify_path([], boxes, bd)["ok"])
        self.assertFalse(pathgeometry.verify_path(None, boxes, bd)["ok"])
        self.assertTrue(pathgeometry.verify_path([(0.5, 0.5)], boxes, bd, 0.1)["ok"])

    def test_misc(self):
        self.assertEqual(pathgeometry.path_length([(0, 0), (3, 4), (3, 5)]), 6.0)
        self.assertEqual(pathgeometry.path_length([]), math.inf)
        for a, w in ((0.0, 0.0), (math.pi, math.pi), (-math.pi, math.pi), (3 * math.pi, math.pi), (1.5 * math.pi, -0.5 * math.pi)):
            self.assertTrue(close(pathgeometry.angle_wrap(a), w), a)


class TestBench(unittest.TestCase):
    def test_stats(self):
        self.assertEqual(pathbench.percentile([3, 1, 2], 50), 2)
        self.assertTrue(close(pathbench.percentile([1, 2, 3, 4], 50), 2.5))
        self.assertTrue(close(pathbench.percentile(list(range(101)), 95), 95))
        self.assertIsNone(pathbench.percentile([], 50))
        s = pathbench.summarize([1.0, None, 3.0])
        self.assertEqual((s["n"], s["median"], s["max"], s["mean"]), (2, 2.0, 3.0, 2.0))
        self.assertEqual(pathbench.summarize([])["n"], 0)

    def test_measure(self):
        calls = []
        m = pathbench.measure(lambda x: calls.append(x) or x * 2, 5, repeats=3, warmup=2, memory=True)
        self.assertEqual((m["result"], len(calls), m["repeats"], m["wall_s"]["n"]), (10, 6, 3, 3))
        self.assertGreaterEqual(m["peak_kib"], 0)
        with self.assertRaises(ValueError):
            pathbench.measure(lambda: 0, repeats=0)

    def test_dfs(self):
        for name in pathdata.list_maps("small") + pathdata.list_maps("tiny"):
            g, s, t, _ = pathdata.load_map(name)
            for conn in (4, 8):
                r = pathbench.dfs_path(g, s, t, conn)
                ref = relaxed_costs(g, s, conn)
                self.assertEqual(r["found"], t in ref, name)
                if r["found"]:
                    self.assertTrue(path_is_valid(g, r["path"], s, t, conn))
                    self.assertTrue(close(r["cost"], path_cost(r["path"])))
                    self.assertGreaterEqual(r["cost"], ref[t] - 1e-9)

    def test_counting_and_table(self):
        c = pathbench.CountingCollision(lambda p, q: p < q)
        self.assertEqual((c(1, 2), c(3, 2), c.calls), (True, False, 2))
        text = pathbench.table([{"a": 1, "b": 0.5}, {"a": None, "b": math.inf}])
        self.assertIn("inf", text)
        self.assertEqual(len(text.splitlines()), 4)


class TestSimulators(unittest.TestCase):
    def test_true_map_at(self):
        sc = pathdata.load_scenario("dyn_appear")
        self.assertTrue(pathsim.true_map_at(sc, 5).is_free((4, 10)))
        self.assertFalse(pathsim.true_map_at(sc, 6).is_free((4, 10)))

    def test_oracle(self):
        for name in pathdata.list_scenarios():
            sc = pathdata.load_scenario(name)
            p = pathsim.oracle_plan(sc)
            if name == "dyn_dead_end":
                self.assertIsNone(p)
                continue
            self.assertEqual((p[0], p[-1]), (sc["start"], sc["goal"]))
            for t, (a, b) in enumerate(zip(p, p[1:])):
                self.assertTrue(pathsim.true_map_at(sc, t + 1).is_free(b), (name, t))
                self.assertLessEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)

    def test_dynamic_with_omniscient_parts(self):
        """観測で真の地図をすべて写す・毎回再計画する部品（学生の課題とは違う簡単なもの）で、シミュレータの約束を確かめる"""
        def observe_all(known, true, pos, rng_):
            ch = {(r, c): true.value((r, c)) for r in range(true.height) for c in range(true.width) if known.value((r, c)) != true.value((r, c))}
            return known.with_cells(ch), sorted(ch)

        def replan_dfs(known, cur, goal, planner, conn=4):
            if cur == goal:
                return [cur]
            if not (known.is_free(cur) and known.is_free(goal)):
                return None
            r = planner(known, cur, goal, conn)
            return r["path"] if r["found"] else None
        blocked = lambda policy, step, remaining, known, period=5: any(not known.is_free(c) for c in remaining)
        always = lambda policy, step, remaining, known, period=5: True
        sc = pathdata.load_scenario("dyn_hidden")
        log = pathsim.simulate_dynamic(sc, pathbench.dfs_path, observe_all, blocked, replan_dfs, "blocked", max_steps=2000)
        self.assertEqual(log["status"], "reached")
        self.assertEqual((log["trajectory"][0], log["trajectory"][-1]), (sc["start"], sc["goal"]))
        self.assertEqual(len(log["replan_times"]), 1)          # 初めから真の地図を知っているので、再計画しない
        self.assertEqual(log["detections"], [])
        log = pathsim.simulate_dynamic(sc, pathbench.dfs_path, observe_all, always, replan_dfs, "always", max_steps=40)
        self.assertEqual(len(log["replan_times"]), log["steps"] + 1)   # 毎ステップ再計画（最初の計画 ＋ 各ステップ）
        log = pathsim.simulate_dynamic(pathdata.load_scenario("dyn_dead_end"), pathbench.dfs_path, observe_all, blocked, replan_dfs, "blocked")
        self.assertEqual(log["status"], "stopped")

    def test_collision_is_detected(self):
        """観測しない・地図にない障害物へ進む部品で、シミュレータが衝突を記録するか"""
        true = pathenv.GridMap([[1] * 5, [0, 0, 1, 0, 0], [1] * 5], resolution=1.0)
        sc = {"true_map": true, "initial_known": true.with_cells({(1, 2): pathenv.FREE}), "start": (1, 0), "goal": (1, 4),
              "events": [], "sensor_range": 0.0, "max_steps": 20}
        blind = lambda known, t, pos, r: (known, [])
        straight = lambda known, cur, goal, planner, conn=4: [(1, c) for c in range(cur[1], 5)]
        never = lambda policy, step, remaining, known, period=5: False
        log = pathsim.simulate_dynamic(sc, None, blind, never, straight, "never")
        self.assertEqual(log["status"], "collision")
        self.assertEqual(log["trajectory"][-1], (1, 2))
        self.assertEqual(log["steps"], 2)

    def test_tracking_with_simple_parts(self):
        def step(state, v, w, dt, lim):
            x, y, th = state
            return (x + dt * v * math.cos(th), y + dt * v * math.sin(th), pathgeometry.angle_wrap(th + dt * w))
        last_point = lambda path, pos, L, i: (path[-1], len(path) - 1)
        straight = lambda state, target, p: (p["v_max"], 0.0)
        P = {"dt": 0.1, "v_max": 1.0, "omega_max": 1.0, "lookahead": 0.3, "goal_tolerance": 0.05, "max_time": 10.0, "radius": 0.1}
        tr = pathsim.simulate_tracking([(0.5, 0.5), (2.5, 0.5)], straight, last_point, step, [], (0, 0, 3, 1), P)
        self.assertTrue(close(tr["x"][-1], 2.5) or abs(tr["x"][-1] - 2.5) <= 0.05 + 1e-9)
        self.assertFalse(any(tr["collision"]))
        self.assertEqual(len(tr["t"]), len(tr["x"]))
        tr = pathsim.simulate_tracking([(0.5, 0.5), (2.5, 0.5)], straight, last_point, step, [(1.0, 0.0, 1.2, 1.0)], (0, 0, 3, 1), P)
        self.assertTrue(tr["collision"][-1])


if __name__ == "__main__":
    unittest.main()
