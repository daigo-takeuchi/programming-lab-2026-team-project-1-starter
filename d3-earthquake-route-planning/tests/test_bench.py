"""教員提供の比較・測定のモジュール（disasterbench）の確認。学生の実装は使わない（探索の代わりに、決まった答えを返す仮の関数を使う）"""

import math
import time
import unittest

import disasterbench
import disasterdata
from tests.common import TIME, edge, graph


def fake_funcs(path=("a", "b"), negative=False, sleep=0.0):
    """探索をしない仮の関数（数え上げ・記録の形・状態の判定を確かめるため）"""
    def walk_all(g):
        for u in g["nodes"]:
            for eid in g["out"][u]:
                g["edges"][eid]
    def bfs(g, s):
        walk_all(g)
        return {v: 0 for v in g["nodes"]}, {}
    def dijkstra(g, s, w):
        walk_all(g)
        for e in g["edges"].values():
            w(e)
        return {}, {}
    def a_star(g, s, t, w, h):
        time.sleep(sleep)
        return (list(path) if path else None), 2.0, 3
    def bellman_ford(g, s, w, early_stop=True, trace=None):
        for _ in range(2):
            for eid, e in g["edges"].items():
                w(e)
        if negative:
            return None, None, {"iterations": 2, "relaxations": 5, "negative_cycle": True}
        return {}, {}, {"iterations": 2, "relaxations": 1, "negative_cycle": False}
    def reconstruct_path(g, pred, s, t):
        return list(path) if path else None
    def calculate_path_cost(g, p, w):
        return sum(w(g["edges"][e]) for e in p)
    return {"bfs": bfs, "dijkstra": dijkstra, "a_star": a_star, "bellman_ford": bellman_ford,
            "reconstruct_path": reconstruct_path, "calculate_path_cost": calculate_path_cost}


G = graph({"a": edge("s", "m", 1), "b": edge("m", "t", 2), "c": edge("s", "t", 9)})


class TestRunSearch(unittest.TestCase):
    def test_counts_and_none_for_not_applicable(self):
        r = disasterbench.run_search("dijkstra", G, "s", "t", TIME, fake_funcs(), repeat=1)
        self.assertEqual((r["expanded_nodes"], r["edge_examinations"], r["relaxation_attempts"]), (3, 3, 3))
        self.assertEqual((r["iterations"], r["successful_relaxations"], r["negative_cycle"]), (None, None, None))
        self.assertEqual((r["status"], r["hop_count"], r["total_travel_time"], r["objective_cost"]), ("ok", 2, 3.0, 3.0))
        b = disasterbench.run_search("bfs", G, "s", "t", TIME, fake_funcs(), repeat=1)
        self.assertEqual((b["relaxation_attempts"], b["objective_cost"]), (None, 2))        # BFS の目的は辺の数
        bf = disasterbench.run_search("bellman_ford", G, "s", "t", TIME, fake_funcs(), repeat=1)
        self.assertEqual((bf["expanded_nodes"], bf["edge_examinations"], bf["relaxation_attempts"], bf["iterations"]), (None, 6, 6, 2))

    def test_unreachable_and_negative_cycle_status(self):
        r = disasterbench.run_search("dijkstra", G, "s", "t", TIME, fake_funcs(path=None), repeat=1)
        self.assertEqual((r["status"], r["reachable"], r["total_travel_time"], r["hop_count"]), ("unreachable", False, None, None))
        r = disasterbench.run_search("bellman_ford", G, "s", "t", TIME, fake_funcs(negative=True), repeat=1)
        self.assertEqual((r["status"], r["path"], r["negative_cycle"]), ("negative_cycle", None, True))

    def test_time_limit_is_not_a_normal_result(self):
        r = disasterbench.run_search("a_star", G, "s", "t", TIME, fake_funcs(sleep=0.02), repeat=1, time_limit_s=0.005)
        self.assertEqual(r["status"], "time_limit_exceeded")
        ok = disasterbench.run_search("a_star", G, "s", "t", TIME, fake_funcs(), repeat=1)
        summary = {s["algorithm"]: s for s in disasterbench.summarize([r, ok])}["a_star"]
        self.assertEqual((summary["trials"], summary["reached"], summary["time_limit_exceeded"]), (2, 1, 1))
        self.assertAlmostEqual(summary["reach_rate"], 0.5)                     # 分母はすべての試行
        self.assertLess(summary["median_runtime_ms"], 15)                     # 上限を超えた試行の時間は中央値に入れない

    def test_runtime_excludes_preparation(self):
        slow = fake_funcs()
        orig = slow["calculate_path_cost"]
        slow["calculate_path_cost"] = lambda g, p, w: (time.sleep(0.02), orig(g, p, w))[1]
        r = disasterbench.run_search("a_star", G, "s", "t", TIME, slow, repeat=1)
        self.assertLess(r["runtime_s"], 0.01)                                   # 経路のコストの計算は探索の時間に含めない

    def test_bellman_ford_size_guard(self):
        big = disasterdata.make_scaling_graph(100, seed=0)
        with self.assertRaises(ValueError):
            disasterbench.run_search("bellman_ford", big, "g0_0", "g1_1", TIME, fake_funcs(), repeat=1)
        small = disasterdata.make_scaling_graph(49, seed=0)
        disasterbench.check_bellman_ford_size(small)
        self.assertEqual((disasterbench.BF_MAX_NODES, disasterbench.BF_MAX_EDGES), (50, 500))

    def test_instrument_and_heuristic(self):
        view, counter = disasterbench.instrument(G)
        self.assertEqual(dict(view["edges"]), G["edges"])
        list(view["out"]["s"])
        list(view["edges"].items())
        self.assertEqual((counter["expanded_nodes"], counter["edge_examinations"], counter["edge_scans"]), (1, 2, 3))
        wf = disasterdata.load_waterfront_roads("drive")
        nodes = sorted(wf["nodes"])
        h = disasterbench.lower_bound_heuristic(wf, nodes[0], 10.0)
        self.assertEqual(h(nodes[0]), 0.0)
        self.assertGreater(h(nodes[100]), 0.0)


if __name__ == "__main__":
    unittest.main()
