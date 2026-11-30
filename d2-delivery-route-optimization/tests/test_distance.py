"""距離・コスト行列・ルートのコスト（D2-L1-1〜3）"""

import copy
import math
import unittest

from tests.common import euclid_matrix, random_asymmetric, tiny, tour_cost
from tests.notebook_tasks import student


class TestEuclidean(unittest.TestCase):
    def test_values(self):
        self.assertAlmostEqual(student.euclidean_distance((0, 0), (3, 4)), 5.0)
        self.assertAlmostEqual(student.euclidean_distance((1.5, -2), (1.5, -2)), 0.0)
        self.assertAlmostEqual(student.euclidean_distance((-1, -1), (2, 3)), 5.0)
        self.assertAlmostEqual(student.euclidean_distance((0.1, 0.2), (0.4, 0.6)), 0.5)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            student.euclidean_distance((0, 0, 0), (1, 1))


class TestCostMatrix(unittest.TestCase):
    def test_euclidean(self):
        pts = tiny("town2")["points"]
        before = copy.deepcopy(pts)
        m = student.build_cost_matrix(pts)
        self.assertEqual(pts, before)
        exp = euclid_matrix(pts)
        self.assertEqual(len(m), len(pts))
        for i in range(len(pts)):
            self.assertEqual(len(m[i]), len(pts))
            for j in range(len(pts)):
                self.assertAlmostEqual(m[i][j], exp[i][j])

    def test_manhattan_and_rows_are_separate(self):
        m = student.build_cost_matrix([(0, 0), (3, 4), (1, 1)], "manhattan")
        self.assertEqual(m[0][1], 7.0)
        self.assertEqual(m[2][1], 5.0)
        m[0][1] = 99
        self.assertNotEqual(m[1][0], 99)
        self.assertNotEqual(m[2][1], 99)

    def test_edge_cases(self):
        self.assertEqual(student.build_cost_matrix([]), [])
        self.assertEqual(student.build_cost_matrix([(1, 2)]), [[0.0]])
        with self.assertRaises(ValueError):
            student.build_cost_matrix([(0, 0)], "chebyshev")


class TestRouteCost(unittest.TestCase):
    def test_includes_return(self):
        self.assertEqual(student.route_cost([1], [[0, 3], [4, 0]]), 7)
        self.assertEqual(student.route_cost([], [[0.0]]), 0)
        self.assertAlmostEqual(student.route_cost([1], euclid_matrix(tiny("single")["points"])), 10.0)

    def test_direction_matters(self):
        a = tiny("asymmetric")
        r = a["expected"]["brute_force_route"]
        self.assertEqual(student.route_cost(r, a["cost"]), 21)
        self.assertEqual(student.route_cost(r[::-1], a["cost"]), 33)
        for seed in range(5):
            c = random_asymmetric(6, seed)
            for route in ([1, 2, 3, 4, 5], [5, 3, 1, 2, 4]):
                self.assertAlmostEqual(student.route_cost(route, c), tour_cost(route, c))

    def test_other_depot_and_inf(self):
        self.assertEqual(student.route_cost([0, 1], [[0, 1, 5], [1, 0, 2], [5, 2, 0]], 2), 8)
        self.assertTrue(math.isinf(student.route_cost([1, 2, 3], tiny("unreachable_matrix")["cost"])))

    def test_does_not_modify(self):
        route, cost = [2, 1], [[0, 1, 2], [1, 0, 3], [2, 3, 0]]
        before = copy.deepcopy((route, cost))
        student.route_cost(route, cost)
        self.assertEqual((route, cost), before)
