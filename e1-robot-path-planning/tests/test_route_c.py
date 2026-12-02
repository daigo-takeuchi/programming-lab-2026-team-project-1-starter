"""Route C（ユニサイクルモデル・経路の追従）のテスト"""

import math
import unittest

import pathdata
import pathsim
from tests.common import close
from tests.notebook_tasks import student

LIM = {"v_max": 2.0, "omega_max": 1.0}


def near(a, b, tol=1e-12):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


class TestUnicycle(unittest.TestCase):
    def test_motion(self):
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, 0.0), 1.0, 0.0, 0.1, LIM), (0.1, 0.0, 0.0)))
        self.assertTrue(near(student.unicycle_step((1.0, 1.0, math.pi / 2), 1.0, 0.0, 0.5, LIM), (1.0, 1.5, math.pi / 2)))
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, math.pi / 4), 1.0, 0.5, 0.2, LIM),
                             (0.2 * math.cos(math.pi / 4), 0.2 * math.sin(math.pi / 4), math.pi / 4 + 0.1)))   # 位置は古い θ で進める
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, 0.0), -1.0, 0.0, 0.1, LIM), (-0.1, 0.0, 0.0)))

    def test_limits(self):
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, 0.0), 5.0, 0.0, 0.1, LIM), (0.2, 0.0, 0.0)))
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, 0.0), -5.0, 0.0, 0.1, LIM), (-0.2, 0.0, 0.0)))
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, 0.0), 0.0, 10.0, 0.1, LIM), (0.0, 0.0, 0.1)))
        self.assertTrue(near(student.unicycle_step((0.0, 0.0, 0.0), 0.0, -10.0, 0.1, LIM), (0.0, 0.0, -0.1)))

    def test_wrap(self):
        s = student.unicycle_step((0.0, 0.0, math.pi - 0.05), 0.0, 1.0, 0.1, LIM)
        self.assertTrue(close(s[2], -math.pi + 0.05))
        s = student.unicycle_step((0.0, 0.0, -math.pi + 0.05), 0.0, -1.0, 0.1, LIM)
        self.assertTrue(close(s[2], math.pi - 0.05))

    def test_invalid(self):
        for args in (((0, 0, 0), 1, 0, 0), ((0, 0, 0), 1, 0, -0.1), ((0, 0, 0), float("nan"), 0, 0.1),
                     ((0, 0, 0), 1, float("inf"), 0.1), ((0, float("nan"), 0), 1, 0, 0.1)):
            with self.assertRaises(ValueError):
                student.unicycle_step(*args, LIM)


class TestLookahead(unittest.TestCase):
    P = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]

    def la(self, *args):
        pt, i = student.select_lookahead_point(*args)
        return (round(pt[0], 12), round(pt[1], 12)), i

    def test_cases(self):
        self.assertEqual(self.la(self.P, (0.0, 0.0, 0.0), 0.5), ((0.5, 0.0), 0))
        self.assertEqual(self.la(self.P, (0.8, 0.1, 0.0), 0.5), ((1.0, 0.3), 0))
        self.assertEqual(self.la(self.P, (1.0, 0.9, 0.0), 0.5), ((1.0, 1.0), 1))
        self.assertEqual(self.la(self.P, (1.1, 0.4), 0.25), ((1.0, 0.65), 1))
        self.assertEqual(self.la(self.P, (-1.0, 0.0), 0.5), ((0.5, 0.0), 0))         # 経路の前（射影は t = 0）
        self.assertEqual(self.la(self.P, (0.3, 0.0), 0.3), ((0.6, 0.0), 0))          # ロボットが L ちょうど進んだ位置でも前へ

    def test_start_index(self):
        loop = [(0.0, 0.0), (2.0, 0.0), (0.0, 0.0)]
        self.assertEqual(self.la(loop, (0.5, 0.1), 0.2, 0), ((0.7, 0.0), 0))
        self.assertEqual(self.la(loop, (0.5, 0.1), 0.2, 1), ((0.3, 0.0), 1))
        self.assertEqual(self.la(loop, (0.5, 0.1), 0.2, 2), ((0.0, 0.0), 2))

    def test_special(self):
        self.assertEqual(self.la([(2.0, 3.0)], (0.0, 0.0), 1.0), ((2.0, 3.0), 0))
        with self.assertRaises(ValueError):
            student.select_lookahead_point(self.P, (0, 0), 0.0)
        with self.assertRaises(ValueError):
            student.select_lookahead_point([], (0, 0), 1.0)
        pt, i = student.select_lookahead_point([(0, 0), (0, 0), (1, 0)], (0, 0), 0.5)   # 長さ 0 の線分
        self.assertTrue(near(pt, (0.5, 0.0)))


class TestControllers(unittest.TestCase):
    PC = {"v_max": 0.5, "k_heading": 2.0}

    def test_heading(self):
        self.assertTrue(near(student.heading_controller((0.0, 0.0, 0.0), (1.0, 0.0), self.PC), (0.5, 0.0)))
        self.assertTrue(near(student.heading_controller((0.0, 0.0, 0.0), (0.0, 1.0), self.PC), (0.0, math.pi)))
        self.assertTrue(near(student.heading_controller((0.0, 0.0, 0.0), (-1.0, 0.0), self.PC), (0.0, 2 * math.pi)))
        v, w = student.heading_controller((0.0, 0.0, 0.0), (1.0, -1.0), self.PC)
        self.assertTrue(close(v, 0.5 * math.cos(math.pi / 4)) and close(w, -math.pi / 2))
        v, w = student.heading_controller((0.0, 0.0, 3.0), (-1.0, -0.1), self.PC)       # 角度の差は正規化する
        self.assertLess(abs(w), 2 * 0.3)

    def test_pure_pursuit(self):
        self.assertTrue(near(student.pure_pursuit((0.0, 0.0, 0.0), (1.0, 0.0), self.PC), (0.5, 0.0)))
        self.assertTrue(near(student.pure_pursuit((0.0, 0.0, 0.0), (1.0, 1.0), self.PC), (0.5, 0.5)))
        self.assertTrue(near(student.pure_pursuit((0.0, 0.0, 0.0), (1.0, -1.0), self.PC), (0.5, -0.5)))
        self.assertEqual(student.pure_pursuit((1.0, 1.0, 0.3), (1.0, 1.0), self.PC), (0.0, 0.0))
        v, w = student.pure_pursuit((0.0, 0.0, math.pi / 2), (0.0, 2.0), self.PC)
        self.assertTrue(close(v, 0.5) and abs(w) < 1e-12)
        v, w = student.pure_pursuit((0.0, 0.0, 0.0), (0.0, 0.5), self.PC)               # 真横：半径 0.25 の円
        self.assertTrue(close(w, 0.5 * 2 / 0.5))


class TestEvaluate(unittest.TestCase):
    TR = {"t": [0.0, 0.1, 0.2], "x": [0.0, 0.5, 1.0], "y": [0.0, 0.1, 0.0], "theta": [0.0] * 3, "v": [0.0] * 3,
          "omega": [0.0, 0.5, -0.7], "collision": [False] * 3}

    def test_hand(self):
        e = student.evaluate_path_tracking(self.TR, [(0.0, 0.0), (1.0, 0.0)], 0.05)
        exp = {"reached": True, "final_error": 0.0, "mean_cte": 0.1 / 3, "max_cte": 0.1, "rms_cte": math.sqrt(0.01 / 3), "time": 0.2,
               "distance": 2 * math.sqrt(0.26), "max_abs_omega": 0.7, "collided": False}
        self.assertEqual(set(e), set(exp))
        for k, v in exp.items():
            self.assertTrue(close(e[k], v) if isinstance(v, float) else e[k] == v, k)

    def test_segments_and_goal(self):
        tr = dict(self.TR, x=[0.0, 1.2, 1.1], y=[0.0, 0.5, 0.8])
        e = student.evaluate_path_tracking(tr, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)], 0.3)
        self.assertTrue(close(e["max_cte"], 0.2) and close(e["final_error"], math.hypot(0.1, 0.2)))
        self.assertTrue(e["reached"])
        e = student.evaluate_path_tracking(tr, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)], 0.1)
        self.assertFalse(e["reached"])
        e = student.evaluate_path_tracking(dict(self.TR, collision=[False, True, False]), [(0.0, 0.0), (1.0, 0.0)], 0.05)
        self.assertEqual((e["reached"], e["collided"]), (False, True))
        e = student.evaluate_path_tracking(self.TR, [(1.0, 0.0)], 0.05)
        self.assertTrue(close(e["max_cte"], 1.0))
        with self.assertRaises(ValueError):
            student.evaluate_path_tracking(dict(self.TR, x=[], y=[]), [(0, 0)], 0.1)
        with self.assertRaises(ValueError):
            student.evaluate_path_tracking(self.TR, [], 0.1)


class TestTracking(unittest.TestCase):
    def test_room(self):
        g, s, t, _ = pathdata.load_map("room")
        gi = student.inflate_obstacles(g, 0.1)
        path = g.cells_to_points(student.astar_path(gi, s, t, 8, "octile")["path"])
        TP = {"dt": 0.05, "v_max": 0.5, "omega_max": 2.0, "lookahead": 0.3, "goal_tolerance": 0.1, "max_time": 60.0,
              "radius": 0.05, "noise_std": 0.0, "k_heading": 2.0}
        for ctl in (student.heading_controller, student.pure_pursuit):
            tr = pathsim.simulate_tracking(path, ctl, student.select_lookahead_point, student.unicycle_step, g.boxes(), g.bounds(), TP)
            e = student.evaluate_path_tracking(tr, path, 0.1)
            self.assertTrue(e["reached"] and not e["collided"])
            self.assertLess(e["max_cte"], 0.1)
            self.assertLessEqual(e["max_abs_omega"], 2.0)


if __name__ == "__main__":
    unittest.main()
