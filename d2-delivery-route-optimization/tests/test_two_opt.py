"""2-opt（D2-L2-1）"""

import copy
import random
import unittest

import routedata
from tests.common import euclid_matrix, optimum, random_asymmetric, tiny, tour_cost
from tests.notebook_tasks import student


def is_local_optimum(r, cost):
    c = tour_cost(r, cost)
    return all(tour_cost(r[:i] + r[i:j + 1][::-1] + r[j + 1:], cost) >= c - 1e-9
               for i in range(len(r)) for j in range(i + 1, len(r)))


class TestTwoOpt(unittest.TestCase):
    def test_town2_reaches_optimum(self):
        t = tiny("town2")
        c = euclid_matrix(t["points"])
        nn = t["expected"]["nearest_neighbor"]
        route, evaluated = student.two_opt(nn, c)
        self.assertAlmostEqual(tour_cost(route, c), t["expected"]["optimal_cost"], places=6)
        self.assertGreater(evaluated, 0)

    def test_permutation_local_optimum_and_not_worse(self):
        for seed in range(6):
            pts = routedata.make_points(15, "uniform", seed)
            c = euclid_matrix(pts)
            start = list(range(1, 16))
            random.Random(seed).shuffle(start)
            before = list(start)
            route, evaluated = student.two_opt(start, c)
            self.assertEqual(start, before)                   # 入力を変えない
            self.assertEqual(sorted(route), list(range(1, 16)))
            self.assertLessEqual(tour_cost(route, c), tour_cost(start, c) + 1e-9)
            self.assertTrue(is_local_optimum(route, c))
            self.assertGreaterEqual(evaluated, 105)          # 少なくとも 1 周（15 × 14 / 2 候補）は評価する

    def test_asymmetric(self):
        a = tiny("asymmetric")
        self.assertEqual(tour_cost(student.two_opt([1, 3, 2], a["cost"])[0], a["cost"]), 21)
        for seed in range(6):
            c = random_asymmetric(7, seed)
            route, _ = student.two_opt([1, 2, 3, 4, 5, 6], c)
            self.assertTrue(is_local_optimum(route, c), seed)
            self.assertEqual(sorted(route), [1, 2, 3, 4, 5, 6])

    def test_other_depot(self):
        pts = routedata.make_points(8, "uniform", 3)
        c = euclid_matrix(pts)
        route, _ = student.two_opt([0, 1, 2, 4, 5, 6, 7, 8], c, 3)
        self.assertNotIn(3, route)
        self.assertTrue(is_local_optimum_depot(route, c, 3))

    def test_small(self):
        self.assertEqual(student.two_opt([], [[0.0]])[0], [])
        self.assertEqual(student.two_opt([1], [[0, 1], [1, 0]])[0], [1])
        c = euclid_matrix(tiny("square4")["points"])
        cc = copy.deepcopy(c)
        self.assertAlmostEqual(tour_cost(student.two_opt([1, 3, 2], c)[0], c), optimum(c))
        self.assertEqual(c, cc)


def is_local_optimum_depot(r, cost, depot):
    c = tour_cost(r, cost, depot)
    return all(tour_cost(r[:i] + r[i:j + 1][::-1] + r[j + 1:], cost, depot) >= c - 1e-9
               for i in range(len(r)) for j in range(i + 1, len(r)))
