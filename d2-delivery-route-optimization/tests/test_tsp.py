"""最近傍法・全探索（D2-L1-4・5）"""

import copy
import itertools
import unittest

from tests.common import euclid_matrix, optimum, random_asymmetric, tiny, tour_cost
from tests.notebook_tasks import student


class TestNearestNeighbor(unittest.TestCase):
    def test_tiny(self):
        for name in ["town1", "town2", "tie_nn", "duplicate", "single", "empty", "square4"]:
            t = tiny(name)
            with self.subTest(name=name):
                self.assertEqual(student.nearest_neighbor(euclid_matrix(t["points"])), t["expected"]["nearest_neighbor"])

    def test_asymmetric_uses_rows_as_origin(self):
        a = tiny("asymmetric")
        self.assertEqual(student.nearest_neighbor(a["cost"]), a["expected"]["nearest_neighbor"])
        c = [[0, 5, 1], [1, 0, 1], [9, 2, 0]]
        self.assertEqual(student.nearest_neighbor(c), [2, 1])

    def test_greedy_property_random(self):
        for seed in range(8):
            c = random_asymmetric(7, seed)
            r = student.nearest_neighbor(c)
            self.assertEqual(sorted(r), [1, 2, 3, 4, 5, 6])
            cur, left = 0, set(r)
            for x in r:
                self.assertEqual(x, min(left, key=lambda j: (c[cur][j], j)))
                left.remove(x)
                cur = x

    def test_customers_and_depot(self):
        c = euclid_matrix(tiny("town1")["points"])
        self.assertEqual(sorted(student.nearest_neighbor(c, 0, [3, 1])), [1, 3])
        r = student.nearest_neighbor(c, 2)
        self.assertEqual(sorted(r), [0, 1, 3, 4, 5])

    def test_unreachable_and_no_modify(self):
        c = tiny("unreachable_matrix")["cost"]
        before = copy.deepcopy(c)
        with self.assertRaises(ValueError):
            student.nearest_neighbor(c)
        self.assertEqual(c, before)


class TestBruteForce(unittest.TestCase):
    def test_tiny_optimum(self):
        for name in ["town1", "town2", "square4", "tie_nn", "duplicate", "single"]:
            t = tiny(name)
            c = euclid_matrix(t["points"])
            with self.subTest(name=name):
                route, cost = student.brute_force_tsp(c)
                self.assertAlmostEqual(cost, t["expected"]["optimal_cost"])
                self.assertEqual(sorted(route), list(range(1, len(c))))
                self.assertAlmostEqual(tour_cost(route, c), cost)

    def test_asymmetric(self):
        a = tiny("asymmetric")
        self.assertEqual(student.brute_force_tsp(a["cost"]), ([2, 3, 1], 21))
        for seed in range(5):
            c = random_asymmetric(6, seed)
            self.assertAlmostEqual(student.brute_force_tsp(c)[1], optimum(c))

    def test_all_permutations_considered(self):
        # 最適解がどの順番にあっても見つける（一部の順列だけを調べる誤りを検出）
        base = euclid_matrix([(0, 0), (0, 1), (1, 1), (1, 0), (2, 0.5)])
        for perm in itertools.permutations(range(1, 5)):
            relabel = [0] + list(perm)
            c = [[base[relabel[i]][relabel[j]] for j in range(5)] for i in range(5)]
            self.assertAlmostEqual(student.brute_force_tsp(c)[1], optimum(c))

    def test_edge_cases(self):
        self.assertEqual(student.brute_force_tsp([[0.0]]), ([], 0.0))
        with self.assertRaises(ValueError):
            student.brute_force_tsp([[0.0] * 10 for _ in range(10)])
        with self.assertRaises(ValueError):
            student.brute_force_tsp(tiny("unreachable_matrix")["cost"])
        self.assertEqual(len(student.brute_force_tsp([[0.0] * 10 for _ in range(10)], 0, 9)[0]), 9)
