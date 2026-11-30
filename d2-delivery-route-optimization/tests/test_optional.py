"""選択課題（ルート A・B・C・共通）。未実装ならスキップされる"""

import copy
import math
import unittest

import deliveryenv
import roadgraph
import routedata
from tests.common import euclid_matrix, tiny, tour_cost
from tests.notebook_tasks import student

LINE = [[abs(i - j) for j in range(5)] for i in range(5)]


class TestRouteA(unittest.TestCase):
    def test_insert(self):
        self.assertEqual(student.insert_new_order([1, 3], 2, LINE), [1, 2, 3])
        route = [3, 1]
        r = student.insert_new_order(route, 2, LINE, 0, 2)
        self.assertEqual(route, [3, 1])
        self.assertEqual(r, [3, 1, 2])
        r = student.insert_new_order([4, 1], 3, LINE, 0, 1)
        self.assertEqual(r[:1], [4])
        self.assertEqual(tour_cost(r, LINE), min(tour_cost(c, LINE) for c in ([4, 3, 1], [4, 1, 3])))
        with self.assertRaises(ValueError):
            student.insert_new_order([1, 2], 2, LINE)

    def test_insert_in_dynamic_sim_keeps_prefix(self):
        pts = routedata.make_points(12, seed=3)
        cost = euclid_matrix(pts)
        known, events = deliveryenv.make_dynamic_events(12, 4, seed=3, horizon=30)
        start = list(known)

        def schedule(route, travel, orders=None, depot=0, start_time=0.0):     # テスト用の簡単な時刻表（サービス時間 0）
            t, prev, st = start_time, depot, {}
            for c in route:
                t += travel[prev][c]
                t = max(t, (orders or {}).get(c, {}).get("earliest", 0.0))
                st[c] = t
                prev = c
            return {"start": st, "finish": t + travel[prev][depot]}

        res = deliveryenv.simulate_dynamic(cost, 0, start, events, student.insert_new_order, schedule)
        self.assertEqual(sorted(res["route"]), list(range(1, 13)))

    def test_pickup_delivery(self):
        fo = deliveryenv.make_food_orders(5, 2, seed=2)
        cost = euclid_matrix(fo["points"])
        before = copy.deepcopy(fo["orders"])
        tokens = student.pickup_delivery_route(fo["orders"], cost)
        self.assertEqual(fo["orders"], before)
        self.assertEqual(deliveryenv.evaluate_pickup_delivery(tokens, fo["orders"], cost)["problems"], [])
        tokens = student.pickup_delivery_route(fo["orders"], cost, 0, 1)
        ev = deliveryenv.evaluate_pickup_delivery(tokens, fo["orders"], cost, 0, 1)
        self.assertEqual((ev["problems"], ev["max_load"]), ([], 1))
        orders = [{"id": 0, "pickup": 1, "delivery": 2, "ready": 0}, {"id": 1, "pickup": 3, "delivery": 4, "ready": 0}]
        self.assertEqual(student.pickup_delivery_route(orders, LINE), [("P", 0), ("D", 0), ("P", 1), ("D", 1)])


class TestRouteB(unittest.TestCase):
    def test_fit(self):
        rows = [{"payload_g": p, "energy_Wh": 10 + 4 * p / 1000, "horizontal_distance_m": 100} for p in (0, 500, 1000)]
        m = student.fit_energy_model(rows)
        self.assertAlmostEqual(m["a"], 0.1)
        self.assertAlmostEqual(m["b"], 0.04)
        real = student.fit_energy_model(routedata.load_drone_flights())
        self.assertGreater(real["a"], 0)
        with self.assertRaises(ValueError):
            student.fit_energy_model(rows[:1])
        with self.assertRaises(ValueError):
            student.fit_energy_model([rows[0]] * 3)

    def test_trips(self):
        dm = [[0, 100, 300], [100, 0, 250], [300, 250, 0]]
        ok, ng = student.plan_drone_trips([1, 2], dm, {1: 500, 2: 500}, {"a": 0.05, "b": 0.02}, 30.0, 0.2)
        self.assertEqual([c for c, _ in ok], [1])
        self.assertAlmostEqual(ok[0][1], 100 * (0.05 + 0.01) + 100 * 0.05)
        self.assertEqual(ng, [2])
        ok, ng = student.plan_drone_trips([1], dm, {1: 500}, {"a": 0.05, "b": 0.02}, 13.0, 0.2)    # 11 Wh > 13 × 0.8
        self.assertEqual((ok, ng), ([], [1]))
        ok, ng = student.plan_drone_trips([2, 1], dm, {1: 0, 2: 0}, {"a": 0.05, "b": 0.02}, 100.0, 0.0)
        self.assertEqual([c for c, _ in ok], [1, 2])
        self.assertEqual(ng, [])


class TestRouteC(unittest.TestCase):
    def test_astar(self):
        t = tiny("grid_obstacle")
        g = roadgraph.grid_to_graph(t["grid"])["graph"]
        s, goal = roadgraph.find_cells(t["grid"], "S")[0], roadgraph.find_cells(t["grid"], "G")[0]
        path, cost, expanded0 = student.astar_path(g, s, goal, lambda u: 0.0)
        path2, cost2, expanded1 = student.astar_path(g, s, goal, lambda u: 0.5 * (abs(u[0] - goal[0]) + abs(u[1] - goal[1])))
        self.assertAlmostEqual(cost, 5.0)
        self.assertAlmostEqual(cost2, 5.0)
        self.assertEqual((path[0], path[-1], len(path) - 1), (s, goal, 10))
        self.assertLessEqual(expanded1, expanded0)
        self.assertEqual(student.astar_path({"a": [], "b": []}, "a", "b", lambda u: 0)[:2], (None, math.inf))
        g2 = {"s": [("g", 10), ("a", 1)], "a": [("g", 1)], "g": []}        # 先に見つかる経路が最短とは限らない
        self.assertEqual(student.astar_path(g2, "s", "g", lambda u: 0)[:2], (["s", "a", "g"], 2))
        with self.assertRaises(KeyError):
            student.astar_path({"a": []}, "z", "a", lambda u: 0)

    def test_assign(self):
        c = euclid_matrix(routedata.make_points(11, seed=6))
        rs = student.assign_orders_to_vehicles(c, 3)
        self.assertEqual(len(rs), 3)
        self.assertEqual(sorted(len(r) for r in rs), [3, 4, 4])            # 順番に 1 件ずつ取るので、件数の差は 1 以下
        self.assertEqual(sorted(x for r in rs for x in r), list(range(1, 12)))
        self.assertEqual(student.assign_orders_to_vehicles(c, 1), [student_nn(c)])
        with self.assertRaises(ValueError):
            student.assign_orders_to_vehicles(c, 0)


def student_nn(c):
    cur, left, out = 0, list(range(1, len(c))), []
    while left:
        nxt = min(left, key=lambda j: (c[cur][j], j))
        out.append(nxt)
        left.remove(nxt)
        cur = nxt
    return out


class TestCommon(unittest.TestCase):
    def test_pareto(self):
        self.assertEqual(student.pareto_front([(1, 3), (2, 2), (3, 1), (3, 3)]), [0, 1, 2])
        self.assertEqual(student.pareto_front([(1, 1), (1, 1), (2, 2)]), [0, 1])
        self.assertEqual(student.pareto_front([(1, 2), (1, 3)]), [0])
        self.assertEqual(student.pareto_front([]), [])
