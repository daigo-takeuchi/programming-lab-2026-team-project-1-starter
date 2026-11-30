"""配送スケジュール・容量（D2-L2-4・5）"""

import copy
import math
import unittest

import routedata
from tests.common import euclid_matrix, tiny
from tests.notebook_tasks import student


class TestSchedule(unittest.TestCase):
    def test_tiny_deadline(self):
        t = tiny("deadline")
        orders = copy.deepcopy(t["orders"])
        s = student.evaluate_schedule(t["route"], euclid_matrix(t["points"]), orders)
        self.assertEqual(orders, t["orders"])
        e = t["expected"]
        for key in ("finish", "travel", "total_wait", "total_lateness", "late_count"):
            self.assertAlmostEqual(s[key], e[key], msg=key)
        for c in t["route"]:
            for key in ("arrival", "start", "wait", "lateness"):
                self.assertAlmostEqual(s[key][c], e[key][str(c)], msg=(key, c))

    def test_no_orders_and_service(self):
        s = student.evaluate_schedule([1, 2], [[0, 2, 9], [2, 0, 3], [9, 3, 0]])
        self.assertEqual((s["finish"], s["travel"], s["total_wait"], s["late_count"]), (14, 14, 0, 0))
        self.assertEqual(s["arrival"], {1: 2, 2: 5})
        s = student.evaluate_schedule([1], [[0, 10], [10, 0]], {1: {"service": 5}}, 0, 100.0)
        self.assertEqual((s["start"][1], s["finish"], s["travel"]), (110, 125, 20))

    def test_wait_is_not_lateness(self):
        s = student.evaluate_schedule([1, 2], [[0, 1, 1], [1, 0, 1], [1, 1, 0]], {1: {"earliest": 10}, 2: {"latest": 11}})
        self.assertEqual((s["wait"][1], s["start"][2], s["lateness"][2], s["late_count"]), (9, 11, 0, 0))
        s = student.evaluate_schedule([1, 2], [[0, 1, 1], [1, 0, 1], [1, 1, 0]], {1: {"earliest": 10, "service": 1}, 2: {"latest": 11}})
        self.assertEqual((s["start"][2], s["lateness"][2], s["late_count"], s["total_lateness"]), (12, 1, 1, 1))

    def test_empty_and_unreachable(self):
        s = student.evaluate_schedule([], [[0.0]], None, 0, 30.0)
        self.assertEqual((s["finish"], s["travel"], s["late_count"]), (30.0, 0, 0))
        with self.assertRaises(ValueError):
            student.evaluate_schedule([3], tiny("unreachable_matrix")["cost"])
        with self.assertRaises(ValueError):                        # 行きだけが到達できない（帰りは行ける）
            student.evaluate_schedule([1], [[0, math.inf], [1, 0]])

    def test_synthetic_consistency(self):
        pts = routedata.make_points(10, seed=2)
        c = euclid_matrix(pts)
        orders = routedata.make_orders(10, 2)
        s = student.evaluate_schedule(list(range(1, 11)), c, orders, 0, 5.0)
        t, prev = 5.0, 0
        for x in range(1, 11):
            t += c[prev][x]
            self.assertAlmostEqual(s["arrival"][x], t)
            t = max(t, orders[x]["earliest"])
            self.assertAlmostEqual(s["start"][x], t)
            self.assertAlmostEqual(s["lateness"][x], max(0.0, t - orders[x]["latest"]))
            t += orders[x]["service"]
            prev = x
        self.assertAlmostEqual(s["finish"], t + c[prev][0])
        self.assertEqual(s["late_count"], sum(1 for v in s["lateness"].values() if v > 0))


class TestCapacity(unittest.TestCase):
    def test_tiny(self):
        t = tiny("capacity")
        demands = copy.deepcopy(t["demands"])
        self.assertEqual(student.split_by_capacity(t["route"], demands, 5), ([[1, 2], [3, 5]], [4]))
        self.assertEqual(demands, t["demands"])

    def test_rules(self):
        self.assertEqual(student.split_by_capacity([1, 2, 3], {1: 2, 2: 3, 3: 5}, 5), ([[1, 2], [3]], []))
        self.assertEqual(student.split_by_capacity([], {}, 3), ([], []))
        self.assertEqual(student.split_by_capacity([1, 2], {}, 3), ([[1, 2]], []))
        self.assertEqual(student.split_by_capacity([1, 2, 3], {1: 9, 2: 9, 3: 9}, 5), ([], [1, 2, 3]))
        with self.assertRaises(ValueError):
            student.split_by_capacity([1], {1: 1}, 0)

    def test_every_trip_fits_and_order_kept(self):
        orders = routedata.make_orders(30, 1, demand=(1, 6))
        demands = {c: o["demand"] for c, o in orders.items()}
        route = list(range(30, 0, -1))
        trips, un = student.split_by_capacity(route, demands, 7)
        self.assertEqual([c for t in trips for c in t], [c for c in route if c not in un])
        self.assertTrue(all(sum(demands[c] for c in t) <= 7 for t in trips))
        self.assertTrue(all(t for t in trips))
