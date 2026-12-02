"""発展（Route D・平滑化・Pareto）のテスト"""

import math
import unittest

import pathdata
import pathgeometry
from tests.notebook_tasks import student


def near_pts(a, b, tol=1e-12):
    return len(a) == len(b) and all(math.dist(p, q) <= tol for p, q in zip(a, b))


class TestArm(unittest.TestCase):
    def setUp(self):
        self.g, _, _, _ = pathdata.load_map("arm_cell")
        self.arm = pathdata.ARM

    def test_fk(self):
        self.assertEqual(student.forward_kinematics((0.0, 0.0), [1.0, 1.0]), [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)])
        self.assertTrue(near_pts(student.forward_kinematics((math.pi / 2, -math.pi / 2), [1.0, 1.0]), [(0, 0), (0, 1), (1, 1)]))
        self.assertTrue(near_pts(student.forward_kinematics((math.pi / 2, math.pi / 2), [1.0, 2.0], (1.0, 1.0)), [(1, 1), (1, 2), (-1, 2)]))
        self.assertTrue(near_pts(student.forward_kinematics((0.3, 0.2, 0.1), [1.0, 1.0, 1.0]),
                                 [(0, 0), (math.cos(0.3), math.sin(0.3)), (math.cos(0.3) + math.cos(0.5), math.sin(0.3) + math.sin(0.5)),
                                  (math.cos(0.3) + math.cos(0.5) + math.cos(0.6), math.sin(0.3) + math.sin(0.5) + math.sin(0.6))]))
        with self.assertRaises(ValueError):
            student.forward_kinematics((0.0,), [1.0, 1.0])

    def test_configuration_free(self):
        bx, bd = self.g.boxes(), self.g.bounds()
        cf = student.is_collision_free
        self.assertTrue(student.arm_configuration_free((math.pi / 2, 0.0), self.arm, bx, bd, cf))
        self.assertFalse(student.arm_configuration_free((2.15, 0.0), self.arm, bx, bd, cf))
        self.assertFalse(student.arm_configuration_free((1.15, 0.0), self.arm, bx, bd, cf))
        self.assertFalse(student.arm_configuration_free((math.pi / 2, 2.7), self.arm, bx, bd, cf))     # 関節の範囲の外
        self.assertFalse(student.arm_configuration_free((-0.3, 0.0), self.arm, bx, bd, cf))
        seen = []
        student.arm_configuration_free((0.5, 0.5), self.arm, bx, bd, lambda p, q, b, d, r: seen.append(r) or True)
        self.assertEqual(seen, [self.arm["link_radius"]] * 2)

    def test_joint_plan(self):
        bx, bd = self.g.boxes(), self.g.bounds()
        planner = lambda g, a, b, conn: student.astar_path(g, a, b, conn, "octile")
        r = student.joint_space_plan((0.3, 0.5), (2.6, -0.5), self.arm, bx, bd, student.is_collision_free, planner, n_bins=24)
        self.assertTrue(r["found"])
        self.assertEqual((r["cspace"].height, r["cspace"].width), (24, 24))
        (lo1, hi1), (lo2, hi2) = self.arm["limits"]
        s1, s2 = (hi1 - lo1) / 23, (hi2 - lo2) / 23
        self.assertEqual(r["start_cell"], (round((0.3 - lo1) / s1), round((0.5 - lo2) / s2)))
        for q in r["path_q"]:
            self.assertTrue(student.arm_configuration_free(q, self.arm, bx, bd, student.is_collision_free))
        self.assertTrue(math.dist(r["path_q"][0], (0.3, 0.5)) <= math.hypot(s1, s2))
        blocked = student.joint_space_plan((1.15, 0.0), (2.6, -0.5), self.arm, bx, bd, student.is_collision_free, planner, n_bins=24)
        self.assertEqual((blocked["found"], blocked["path_q"]), (False, None))


class TestShortcut(unittest.TestCase):
    SP = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (2.0, 1.0)]

    def test_cases(self):
        self.assertEqual(student.shortcut_path(self.SP, lambda p, q: True), [(0.0, 0.0), (2.0, 1.0)])
        self.assertEqual(student.shortcut_path(self.SP, lambda p, q: not (p == (0.0, 0.0) and q == (2.0, 1.0))),
                         [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0)])
        self.assertEqual(student.shortcut_path(self.SP, lambda p, q: math.dist(p, q) <= 1.0 + 1e-9), self.SP)
        self.assertEqual(student.shortcut_path([(1.0, 1.0)], lambda p, q: True), [(1.0, 1.0)])
        before = list(self.SP)
        student.shortcut_path(self.SP, lambda p, q: True)
        self.assertEqual(self.SP, before)
        with self.assertRaises(ValueError):
            student.shortcut_path([], lambda p, q: True)

    def test_safe_on_maps(self):
        for name in ("room", "office"):
            g, s, t, _ = pathdata.load_map(name)
            gi = student.inflate_obstacles(g, 0.1)
            pts = g.cells_to_points(student.astar_path(gi, s, t, 8, "octile")["path"])
            cf = lambda p, q: student.is_collision_free(p, q, g.boxes(), g.bounds(), 0.1)
            sp = student.shortcut_path(pts, cf)
            self.assertEqual((sp[0], sp[-1]), (pts[0], pts[-1]))
            self.assertLessEqual(pathgeometry.path_length(sp), pathgeometry.path_length(pts) + 1e-9)
            self.assertTrue(pathgeometry.verify_path(sp, g.boxes(), g.bounds(), 0.1, resolution=g.resolution)["ok"])
            self.assertTrue(set(sp) <= set(pts))


class TestPareto(unittest.TestCase):
    def test_cases(self):
        pts = [{"a": 1, "b": 3}, {"a": 2, "b": 2}, {"a": 3, "b": 3}, {"a": 1, "b": 3}, {"a": 0, "b": None}]
        self.assertEqual(student.pareto_front(pts, ["a", "b"]), [0, 1, 3, 4])
        self.assertEqual(student.pareto_front(pts[:4], ["a"]), [0, 3])
        self.assertEqual(student.pareto_front([], ["a"]), [])
        self.assertEqual(student.pareto_front([{"a": 2, "b": 1}, {"a": 1, "b": 2}, {"a": 2, "b": 2}], ["a", "b"]), [0, 1])
        self.assertEqual(student.pareto_front([{"a": None}, {"a": None}], ["a"]), [0, 1])
        self.assertEqual(student.pareto_front([{"a": 1.0, "b": 5.0}, {"a": 1.0, "b": 4.0}], ["a", "b"]), [1])


if __name__ == "__main__":
    unittest.main()
