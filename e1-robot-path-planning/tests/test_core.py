"""共通必須コア（Stage 1）のテスト。期待値は手計算と tests/common.py の独立した確認"""

import math
import random
import unittest

import pathdata
import pathenv
import pathgeometry
from tests.common import (SQ2, close, grid, moves_allowed, path_cost, path_is_valid, relaxed_costs,
                          sampled_segment_clearance)
from tests.notebook_tasks import student

R2 = SQ2


class TestNeighbors(unittest.TestCase):
    def test_order_and_cost(self):
        g, _, _ = grid(["...", "...", "..."])
        self.assertEqual(student.get_valid_neighbors(g, (1, 1), 4), [((0, 1), 1.0), ((1, 2), 1.0), ((2, 1), 1.0), ((1, 0), 1.0)])
        self.assertEqual(student.get_valid_neighbors(g, (1, 1), 8),
                         [((0, 1), 1.0), ((1, 2), 1.0), ((2, 1), 1.0), ((1, 0), 1.0), ((0, 2), R2), ((2, 2), R2), ((2, 0), R2), ((0, 0), R2)])

    def test_corner_cutting(self):
        g, _, _ = grid(["..#", ".#.", "..."])
        # (0,1) から：右 (0,2) は障害物、下 (1,1) は障害物、左 (0,0)。斜め：右下 (1,2) は (1,1) が障害物なので禁止、左下 (1,0) は (1,1) が障害物なので禁止
        self.assertEqual(student.get_valid_neighbors(g, (0, 1), 8), [((0, 0), 1.0)])
        g2, _, _ = grid(["#.", ".."])
        self.assertEqual(student.get_valid_neighbors(g2, (1, 0), 8), [((1, 1), 1.0)])   # 右上 (0,1) は上 (0,0) が障害物

    def test_unknown_and_outside(self):
        g, _, _ = grid(["?.", ".."])
        self.assertEqual(student.get_valid_neighbors(g, (0, 1), 8), [((1, 1), 1.0)])
        self.assertEqual(student.get_valid_neighbors(g, (1, 1), 4), [((0, 1), 1.0), ((1, 0), 1.0)])

    def test_bad_connectivity(self):
        g, _, _ = grid([".."])
        for conn in (0, 6, "8"):
            with self.assertRaises(ValueError):
                student.get_valid_neighbors(g, (0, 0), conn)

    def test_matches_rule_on_random_maps(self):
        rng = random.Random(3)
        for _ in range(30):
            g, _, _ = pathdata.make_random_map(7, 8, 0.3, seed=rng.randrange(10 ** 6), resolution=1.0)
            for cell in g.free_cells():
                for conn in (4, 8):
                    got = student.get_valid_neighbors(g, cell, conn)
                    want = [(b, 1.0 if a == 0 or c == 0 else R2) for a, c in pathenv.NEIGHBORS8[: conn]
                            for b in [(cell[0] + a, cell[1] + c)] if moves_allowed(g, cell, b, conn)]
                    self.assertEqual(got, want)


class TestInflate(unittest.TestCase):
    def brute(self, g, R):
        """すべての障害物のセルとの距離を調べる（範囲を絞らない独立の確認）"""
        occ = g.occupied_cells()
        out = set()
        for cell in g.free_cells():
            p = g.cell_to_world(cell)
            if pathgeometry.point_bounds_clearance(p, g.bounds()) <= R or any(
                    pathgeometry.point_box_distance(p, g.cell_box(o)) <= R for o in occ):
                out.add(cell)
        return out

    def test_narrow(self):
        g, s, t, _ = pathdata.load_map("tiny_narrow")
        self.assertEqual(student.inflate_obstacles(g, 0.0), g)
        self.assertEqual(student.inflate_obstacles(g, 0.049), g)
        self.assertEqual(student.inflate_obstacles(g, 0.05).free_cells(), [])
        self.assertEqual(student.inflate_obstacles(g, 0.02, 0.03).free_cells(), [])

    def test_boundary(self):
        g = pathenv.GridMap([[0] * 3 for _ in range(3)], resolution=1.0)
        self.assertEqual(student.inflate_obstacles(g, 0.6).free_cells(), [(1, 1)])
        self.assertEqual(student.inflate_obstacles(g, 0.5).free_cells(), [(1, 1)])     # 辺から 0.5 ちょうど → 障害物
        self.assertEqual(student.inflate_obstacles(g, 0.49).free_cells(), g.free_cells())
        self.assertEqual(student.inflate_obstacles(g, 1.5).free_cells(), [])

    def test_exact_boundary(self):
        """距離がちょうど R（2 進数で正確な 0.5）のセルは障害物（接するのも衝突）"""
        g = pathenv.GridMap([[0] * 5 for _ in range(5)], resolution=1.0).with_cells({(2, 2): pathenv.OCCUPIED})
        out = student.inflate_obstacles(g, 0.5)
        for cell in ((2, 1), (1, 2), (2, 3), (3, 2)):
            self.assertEqual(out.value(cell), pathenv.OCCUPIED, cell)
        self.assertEqual(student.inflate_obstacles(g, 0.4375).value((2, 1)), pathenv.FREE)

    def test_diagonal_distance(self):
        # 障害物 (0,0)、セル (1,1) の中心 (1.5, 1.5)・障害物の正方形 [0,1]×[2,3]（3 行の地図）→ 角までの距離 √0.5 ≈ 0.707
        g = pathenv.GridMap([[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], resolution=1.0)
        self.assertNotIn((1, 1), student.inflate_obstacles(g, 0.70).occupied_cells())
        self.assertIn((1, 1), student.inflate_obstacles(g, 0.71).occupied_cells())

    def test_unknown_kept(self):
        g = pathenv.GridMap([[-1, 0, 0, 0, 0]] + [[0] * 5 for _ in range(4)], resolution=1.0)
        out = student.inflate_obstacles(g, 0.4)
        self.assertEqual(out.value((0, 0)), pathenv.UNKNOWN)
        self.assertEqual(out.value((2, 2)), pathenv.FREE)

    def test_matches_brute_force(self):
        for seed in range(6):
            g, _, _ = pathdata.make_random_map(12, 15, 0.15, seed=seed, resolution=0.1)
            for R in (0.0, 0.05, 0.12, 0.2, 0.31):
                out = student.inflate_obstacles(g, R)
                self.assertEqual(set(g.free_cells()) - set(out.free_cells()), self.brute(g, R), (seed, R))
                self.assertEqual(set(out.free_cells()) | self.brute(g, R), set(g.free_cells()))

    def test_original_unchanged_and_negative(self):
        g, _, _, _ = pathdata.load_map("room")
        before = g.cells
        student.inflate_obstacles(g, 0.1)
        self.assertIs(g.cells, before)
        with self.assertRaises(ValueError):
            student.inflate_obstacles(g, 0.1, -0.2)


class TestCollision(unittest.TestCase):
    BOX = [(1.0, 1.0, 2.0, 2.0)]
    BD = (0.0, 0.0, 4.0, 4.0)

    def cf(self, p, q, r=0.0, boxes=None):
        return student.is_collision_free(p, q, self.BOX if boxes is None else boxes, self.BD, r)

    def test_hand_cases(self):
        self.assertTrue(self.cf((0.5, 0.5), (3.5, 0.5)))
        self.assertTrue(self.cf((0.5, 0.5), (3.5, 0.5), 0.49))
        self.assertFalse(self.cf((0.5, 0.5), (3.5, 0.5), 0.5))
        self.assertFalse(self.cf((0.5, 1.5), (3.5, 1.5)))
        self.assertFalse(self.cf((1.5, 0.5), (1.5, 3.5)))           # 縦に横切る
        self.assertFalse(self.cf((0.5, 1.0), (3.5, 1.0)))           # 辺の上をなぞる（触れる）
        self.assertFalse(self.cf((0.5, 0.5), (1.0, 1.0)))           # 角に触れて止まる
        self.assertFalse(self.cf((1.2, 1.2), (1.8, 1.8)))           # 全体が中
        self.assertTrue(self.cf((1.2, 3.0), (3.0, 1.2), 0.14))
        self.assertFalse(self.cf((1.2, 3.0), (3.0, 1.2), 0.15))
        self.assertTrue(self.cf((0.5, 0.5), (0.5, 0.5), 0.1))
        self.assertFalse(self.cf((1.5, 1.5), (1.5, 1.5)))
        self.assertFalse(self.cf((0.0, 3.0), (0.5, 3.0)))
        self.assertFalse(self.cf((0.05, 3.0), (0.5, 3.0), 0.05))    # 地図の辺に接する
        self.assertTrue(self.cf((3.5, 3.5), (0.5, 3.5), 0.4))
        self.assertTrue(self.cf((3.9, 0.5), (3.9, 3.5), 0.0))
        self.assertFalse(self.cf((0.5, 3.5), (3.5, 3.5), 0.0, [(2.0, 2.5, 2.001, 3.6)]))   # 細い壁をすり抜けない
        self.assertFalse(self.cf((3.5, 3.5), (0.5, 3.5), 0.0, [(2.0, 2.5, 2.001, 3.6)]))   # 逆向き

    def test_endpoint_distances(self):
        # 線分の端が箱の近く（角ではなく辺の正面）。浮動小数点の誤差がない値（2 進数で正確な 0.125 など）を使う
        self.assertTrue(self.cf((0.5, 1.5), (0.75, 1.5), 0.125))
        self.assertFalse(self.cf((0.5, 1.5), (0.875, 1.5), 0.125))
        self.assertFalse(self.cf((2.125, 1.5), (3.0, 1.5), 0.125))
        self.assertTrue(self.cf((2.25, 1.5), (3.0, 1.5), 0.125))

    def test_random_against_sampling(self):
        rng = random.Random(11)
        boxes = [(0.8, 0.6, 1.4, 1.1), (2.0, 2.0, 2.3, 3.5), (3.1, 0.3, 3.4, 0.9)]
        n_true = n_false = 0
        for _ in range(400):
            p = (rng.uniform(0.2, 3.8), rng.uniform(0.2, 3.8))
            q = (rng.uniform(0.2, 3.8), rng.uniform(0.2, 3.8))
            r = rng.choice([0.0, 0.05, 0.15])
            d = sampled_segment_clearance(p, q, boxes, self.BD)
            got = student.is_collision_free(p, q, boxes, self.BD, r)
            if d > r + 2e-3:
                self.assertTrue(got, (p, q, r, d))
                n_true += 1
            elif d < r - 1e-9:
                self.assertFalse(got, (p, q, r, d))
                n_false += 1
        self.assertGreater(n_true, 50)
        self.assertGreater(n_false, 50)

    def test_symmetric(self):
        rng = random.Random(5)
        for _ in range(200):
            p = (rng.uniform(0, 4), rng.uniform(0, 4))
            q = (rng.uniform(0, 4), rng.uniform(0, 4))
            r = rng.choice([0.0, 0.1])
            self.assertEqual(self.cf(p, q, r), self.cf(q, p, r))


class TestReconstruct(unittest.TestCase):
    def test_cases(self):
        P = {(0, 0): None, (0, 1): (0, 0), (1, 1): (0, 1)}
        self.assertEqual(student.reconstruct_path(P, (1, 1)), [(0, 0), (0, 1), (1, 1)])
        self.assertEqual(student.reconstruct_path(P, (0, 0)), [(0, 0)])
        with self.assertRaises(KeyError):
            student.reconstruct_path(P, (3, 3))
        with self.assertRaises(ValueError):
            student.reconstruct_path({(0, 0): (0, 1), (0, 1): (0, 0)}, (0, 0))
        self.assertEqual(P, {(0, 0): None, (0, 1): (0, 0), (1, 1): (0, 1)})


KEYS = {"found", "path", "cost", "steps", "expanded", "generated", "max_frontier"}


class SearchMixin:
    """bfs・dijkstra・A* の共通の確認"""

    def run_search(self, g, s, t, conn):
        raise NotImplementedError

    def optimal_kind(self, conn):
        return "cost"

    def test_keys_and_invalid(self):
        g, s, t, _ = pathdata.load_map("tiny_wall")
        r = self.run_search(g, s, t, 4)
        self.assertEqual(set(r), KEYS)
        for bad in ((0, 2), (-1, 0), (3, 0), (0, 5)):
            with self.assertRaises(ValueError):
                self.run_search(g, bad, t, 4)
            with self.assertRaises(ValueError):
                self.run_search(g, s, bad, 4)
        g2, s2, t2 = grid(["S?G"])
        with self.assertRaises(ValueError):
            self.run_search(g2, s2, (0, 1), 4)

    def test_unreachable(self):
        for name in ("tiny_blocked", "tiny_corner", "legacy_blocked"):
            g, s, t, _ = pathdata.load_map(name)
            for conn in (4, 8):
                r = self.run_search(g, s, t, conn)
                self.assertEqual((r["found"], r["path"], r["cost"], r["steps"]), (False, None, math.inf, None), name)
                reach = relaxed_costs(g, s, conn)
                self.assertEqual(r["expanded"], len(reach), name)       # 到達できるすべてのセルを展開する
                self.assertEqual(r["generated"], len(reach), name)

    def test_start_equals_goal(self):
        g, s, t, _ = pathdata.load_map("tiny_wall")
        r = self.run_search(g, s, s, 8)
        self.assertEqual((r["path"], r["cost"], r["steps"], r["expanded"], r["generated"], r["max_frontier"]), ([s], 0.0, 0, 0, 1, 1))

    def test_optimal_on_maps(self):
        names = pathdata.list_maps("tiny") + pathdata.list_maps("small") + pathdata.list_maps("legacy")
        for name in names:
            g, s, t, _ = pathdata.load_map(name)
            for conn in (4, 8):
                r = self.run_search(g, s, t, conn)
                ref = relaxed_costs(g, s, conn, unit=(self.optimal_kind(conn) == "steps"))
                if t not in ref:
                    self.assertFalse(r["found"])
                    continue
                self.assertTrue(path_is_valid(g, r["path"], s, t, conn), (name, conn))
                self.assertEqual(r["steps"], len(r["path"]) - 1)
                self.assertTrue(close(r["cost"], path_cost(r["path"])), (name, conn))
                if self.optimal_kind(conn) == "steps":
                    self.assertEqual(r["steps"], ref[t], (name, conn))
                else:
                    self.assertTrue(close(r["cost"], ref[t]), (name, conn, r["cost"], ref[t]))
                self.assertLessEqual(r["expanded"], len(g.free_cells()))
                self.assertLessEqual(r["generated"], len(g.free_cells()))
                self.assertGreaterEqual(r["max_frontier"], 1)

    def test_does_not_modify_grid(self):
        g, s, t, _ = pathdata.load_map("room")
        cells = g.cells
        self.run_search(g, s, t, 8)
        self.assertIs(g.cells, cells)


class TestBFS(SearchMixin, unittest.TestCase):
    def run_search(self, g, s, t, conn):
        return student.bfs_path(g, s, t, conn)

    def optimal_kind(self, conn):
        return "steps"

    def test_hand_counts(self):
        g, s, t, _ = pathdata.load_map("tiny_wall")
        r = student.bfs_path(g, s, t, 4)
        # 手数 6 未満のセル 8 個を展開し、手数 6 の (1,3) を (2,4) より先に取り出す → 9
        self.assertEqual((r["steps"], r["cost"], r["expanded"]), (6, 6.0, 9))
        # (1,1) は先に展開する (0,1) から見つかる（上・右・下・左の順）
        self.assertEqual(r["path"], [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (2, 3), (2, 4)])

    def test_weighted_not_cost_optimal(self):
        g, s, t, _ = pathdata.load_map("tiny_weighted")
        r = student.bfs_path(g, s, t, 8)
        self.assertEqual(r["steps"], 5)
        self.assertTrue(close(r["cost"], 3 + 2 * SQ2))
        self.assertEqual(r["path"], [(1, 0), (0, 0), (0, 1), (0, 2), (1, 3), (2, 4)])

    def test_open_counts(self):
        g, s, t, _ = pathdata.load_map("tiny_open")
        r = student.bfs_path(g, s, t, 4)
        # 3×3：手数 4 の目標の前に、手数 0〜3 の 8 セルを展開する
        self.assertEqual((r["expanded"], r["generated"]), (8, 9))
        # キューの長さ：1 → 2 → 3（(0,1) を展開した後）→ … 最大 3
        self.assertEqual(r["max_frontier"], 3)
        self.assertEqual(r["path"], [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)])


class TestDijkstra(SearchMixin, unittest.TestCase):
    def run_search(self, g, s, t, conn):
        return student.dijkstra_path(g, s, t, conn)

    def test_weighted(self):
        g, s, t, _ = pathdata.load_map("tiny_weighted")
        r = student.dijkstra_path(g, s, t, 8)
        self.assertTrue(close(r["cost"], 5.0))
        self.assertEqual(r["steps"], 5)
        self.assertTrue(path_is_valid(g, r["path"], s, t, 8))

    def test_hand_counts(self):
        g, s, t, _ = pathdata.load_map("tiny_wall")
        r = student.dijkstra_path(g, s, t, 4)
        self.assertEqual((r["cost"], r["expanded"]), (6.0, 9))

    def test_equal_cost_not_reinserted(self):
        """同じコストで届いたセルは更新しない（ng < dist。仕様の第1.5章）。tiny_open・4 近傍・(0,0) → (2,2)、手で数えた値
        ヒープの長さ（取り出し・隣の追加の後）：1 → 2 → 3（(0,1) の後）→ 3（(1,0) の後：(1,1) は既にコスト 2 なので入れない）→ … 最大 3。
        同じコストでも入れ直すと、(1,1)・(1,2)・(2,1) が重なってヒープが長くなる。経路は最短であれば形は問わない"""
        g, s, t, _ = pathdata.load_map("tiny_open")
        r = student.dijkstra_path(g, (0, 0), (2, 2), 4)
        self.assertEqual((r["cost"], r["expanded"], r["generated"]), (4.0, 8, 9))
        self.assertEqual(r["max_frontier"], 3)
        self.assertTrue(path_is_valid(g, r["path"], (0, 0), (2, 2), 4))
        self.assertTrue(close(path_cost(r["path"]), 4.0))

    def test_realistic(self):
        for name in pathdata.list_maps("realistic"):
            g, _, _, meta = pathdata.load_map(name)
            s, t = meta["queries"][0]
            ref = relaxed_costs(g, s, 8)
            self.assertTrue(close(student.dijkstra_path(g, s, t, 8)["cost"], ref[t]), name)


class TestAStar(SearchMixin, unittest.TestCase):
    def run_search(self, g, s, t, conn):
        return student.astar_path(g, s, t, conn, "manhattan" if conn == 4 else "octile")

    def test_heuristics_admissible_are_optimal(self):
        for name in ("room", "warehouse", "multi_obstacle", "legacy_maze"):
            g, s, t, _ = pathdata.load_map(name)
            ref8 = relaxed_costs(g, s, 8)
            ref4 = relaxed_costs(g, s, 4)
            for h in ("zero", "euclidean", "octile"):
                self.assertTrue(close(student.astar_path(g, s, t, 8, h)["cost"], ref8[t]), (name, h))
            for h in ("zero", "manhattan", "euclidean", "octile"):
                self.assertTrue(close(student.astar_path(g, s, t, 4, h)["cost"], ref4[t]), (name, h))

    def test_fewer_expansions(self):
        for name in ("room", "warehouse", "multi_obstacle"):
            g, s, t, _ = pathdata.load_map(name)
            for conn, h in ((4, "manhattan"), (8, "octile")):
                a = student.astar_path(g, s, t, conn, h)
                d = student.dijkstra_path(g, s, t, conn)
                self.assertLess(a["expanded"], d["expanded"], (name, conn))
                z = student.astar_path(g, s, t, conn, "zero")
                self.assertEqual((z["cost"], z["expanded"]), (d["cost"], d["expanded"]), (name, conn))

    def test_heuristic_function(self):
        g, s, t, _ = pathdata.load_map("tiny_wall")
        calls = []
        r = student.astar_path(g, s, t, 4, lambda a, b: calls.append((a, b)) or 0.0)
        self.assertEqual(r["cost"], 6.0)
        self.assertTrue(calls and all(b == t for _, b in calls))

    def test_inadmissible_can_be_suboptimal(self):
        # 8 近傍でマンハッタン距離（許容的でない）を使う：コストは最適以上（等しいとは限らない）
        worse = 0
        for name in pathdata.list_maps("realistic"):
            g, _, _, meta = pathdata.load_map(name)
            for s, t in meta["queries"]:
                ref = relaxed_costs(g, s, 8)[t]
                c = student.astar_path(g, s, t, 8, "manhattan")["cost"]
                self.assertGreaterEqual(c, ref - 1e-9)
                worse += c > ref + 1e-9
        self.assertGreater(worse, 0)

    def test_tie_break_by_h(self):
        g, s, t, _ = pathdata.load_map("tiny_open")
        r = student.astar_path(g, s, t, 4, "manhattan")
        self.assertEqual(r["expanded"], 4)     # f がすべて 4。h の小さい順に取り出すので、目標へまっすぐ進む


class TestMetrics(unittest.TestCase):
    def test_cases(self):
        H = math.pi / 2
        self.assertEqual(student.calculate_path_metrics([(0, 0), (1, 0), (1, 1)]),
                         {"length": 2.0, "n_points": 3, "n_turns": 1, "total_turn": H, "max_turn": H, "min_clearance": None})
        m = student.calculate_path_metrics([(0, 0), (0, 0), (3, 4), (3, 4)])
        self.assertEqual((m["length"], m["n_points"], m["n_turns"], m["max_turn"]), (5.0, 2, 0, 0.0))
        m = student.calculate_path_metrics([(0, 0), (1, 0), (2, 0), (3, 0)])
        self.assertEqual((m["n_turns"], m["total_turn"], m["max_turn"]), (0, 0.0, 0.0))
        m = student.calculate_path_metrics([(0, 0)])
        self.assertEqual((m["length"], m["n_points"], m["total_turn"]), (0.0, 1, 0.0))
        m = student.calculate_path_metrics([(0, 0), (1, 0), (2, 1), (3, 1), (3, 0)], lambda p: p[0] + 1)
        self.assertEqual(m["n_turns"], 3)
        self.assertTrue(close(m["total_turn"], math.pi / 4 + math.pi / 4 + math.pi / 2))
        self.assertTrue(close(m["max_turn"], math.pi / 2))
        self.assertEqual(m["min_clearance"], 1)
        m = student.calculate_path_metrics([(0, 0), (1, 0), (0, 0)])
        self.assertTrue(close(m["max_turn"], math.pi))
        m = student.calculate_path_metrics([(0, 0), (-1, 1), (-2, 0)])          # 向き 3π/4 → −3π/4：曲がる角度は π/2（−3π/2 ではない）
        self.assertTrue(close(m["total_turn"], math.pi / 2))
        for bad in ([], None):
            with self.assertRaises(ValueError):
                student.calculate_path_metrics(bad)

    def test_turn_sign_independent(self):
        a = student.calculate_path_metrics([(0, 0), (1, 0), (1, 1)])
        b = student.calculate_path_metrics([(0, 0), (1, 0), (1, -1)])
        self.assertEqual(a["total_turn"], b["total_turn"])


class TestIntegration(unittest.TestCase):
    def test_cspace_path_is_safe(self):
        for name in ("room", "office", "hospital"):
            g, s, t, meta = pathdata.load_map(name)
            for rad in (0.05, 0.1):
                gi = student.inflate_obstacles(g, rad)
                if not (gi.is_free(s) and gi.is_free(t)):
                    continue
                r = student.astar_path(gi, s, t, 8, "octile")
                self.assertTrue(r["found"], (name, rad))
                pts = g.cells_to_points(r["path"])
                ver = pathgeometry.verify_path(pts, g.boxes(), g.bounds(), rad, resolution=g.resolution)
                self.assertTrue(ver["ok"], (name, rad))
                self.assertTrue(all(student.is_collision_free(a, b, g.boxes(), g.bounds(), rad) for a, b in zip(pts, pts[1:])))


if __name__ == "__main__":
    unittest.main()
