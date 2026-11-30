"""【教員用】Tiny のデータ（data/tiny/tiny_instances.json）を作る。期待値は参照実装（solutions/、Git 管理外）で計算して確かめる

  python3 scripts/make_tiny_data.py
"""

import heapq
import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "solutions"))
import reference_solutions as R    # noqa: E402

ns = {"math": math, "itertools": itertools, "heapq": heapq}
for code in R.SOLUTIONS.values():
    exec(code, ns)


def jcost(matrix):
    return [[None if math.isinf(v) else v for v in row] for row in matrix]


inst = {}
# 旧 D2 の Town 1・Town 2（座標は同じ。地点 0 が拠点、1..が A..）
town1 = [(0, 0), (2, 3), (5, 1), (6, 4), (1, 6), (4, 7)]
town2 = [(0, 0), (-3, -8), (0, -4), (2, -7), (2, 8), (6, -6), (6, 3)]
for name, pts, note in [("town1", town1, "旧 D2 の Town 1（最近傍法が最適解を見つける）。1..5 が A..E"),
                        ("town2", town2, "旧 D2 の Town 2（最近傍法が最適解を見つけられない）。1..6 が A..F"),
                        ("square4", [(0, 0), (0, 1), (1, 1), (1, 0)], "正方形の 4 点。最適な総距離 4（向きが違う 2 つの最適解）"),
                        ("duplicate", [(0, 0), (2, 0), (2, 0), (0, 2)], "1 と 2 が同じ座標（距離 0 の移動がある）"),
                        ("tie_nn", [(0, 0), (1, 0), (-1, 0), (0, 3)], "拠点から 1 と 2 が同じ距離（番号の小さい 1 を選ぶ）")]:
    cost = ns["build_cost_matrix"](pts)
    nn = ns["nearest_neighbor"](cost)
    opt_route, opt = ns["brute_force_tsp"](cost)
    inst[name] = {"note": note, "depot": 0, "points": pts, "expected": {
        "nearest_neighbor": nn, "nearest_neighbor_cost": round(ns["route_cost"](nn, cost), 9),
        "optimal_cost": round(opt, 9), "brute_force_route": opt_route}}
inst["empty"] = {"note": "配送先 0 件（拠点だけ）", "depot": 0, "points": [(0, 0)],
                 "expected": {"nearest_neighbor": [], "nearest_neighbor_cost": 0.0, "optimal_cost": 0.0, "brute_force_route": []}}
inst["single"] = {"note": "配送先 1 件（3-4-5 の直角三角形で往復 10）", "depot": 0, "points": [(0, 0), (3, 4)],
                  "expected": {"nearest_neighbor": [1], "nearest_neighbor_cost": 10.0, "optimal_cost": 10.0, "brute_force_route": [1]}}
asym = [[0, 2, 9, 10], [1, 0, 6, 4], [15, 7, 0, 8], [6, 3, 12, 0]]
r, c = ns["brute_force_tsp"](asym)
inst["asymmetric"] = {"note": "非対称なコスト（一方通行のような）。逆向きのルートはコストが違う", "depot": 0, "cost": asym,
                      "expected": {"brute_force_route": r, "optimal_cost": c,
                                   "reverse_cost": ns["route_cost"](r[::-1], asym),
                                   "nearest_neighbor": ns["nearest_neighbor"](asym),
                                   "nearest_neighbor_cost": ns["route_cost"](ns["nearest_neighbor"](asym), asym)}}
unreach = [[0, 1, 2, math.inf], [1, 0, 1, math.inf], [2, 1, 0, math.inf], [math.inf, math.inf, math.inf, 0]]
inst["unreachable_matrix"] = {"note": "地点 3 へはどこからも行けない（inf）。最近傍法は ValueError、ルートのコストは inf",
                              "depot": 0, "cost": jcost(unreach), "expected": {"route_cost_123": None}}
graph = {"A": [["B", 2], ["C", 5]], "B": [["C", 1], ["D", 7]], "C": [["D", 3]], "D": [], "E": [["A", 1]]}
g = {u: [tuple(e) for e in v] for u, v in graph.items()}
dist, pred = ns["dijkstra"](g, "A")
inst["road_small"] = {"note": "有向グラフ。A から E へは行けない（E → A の一方通行だけ）", "graph": graph, "source": "A",
                      "expected": {"dist": {k: (None if math.isinf(v) else v) for k, v in sorted(dist.items())},
                                   "path_A_D": ns["reconstruct_path"](pred, "A", "D"),
                                   "path_A_E": ns["reconstruct_path"](pred, "A", "E")}}
demands = {1: 2, 2: 3, 3: 4, 4: 6, 5: 1}
trips, un = ns["split_by_capacity"]([1, 2, 3, 4, 5], demands, 5)
inst["capacity"] = {"note": "容量 5。地点 4 の需要 6 は 1 台に載らない（未割当として残す）", "route": [1, 2, 3, 4, 5],
                    "demands": demands, "capacity": 5, "expected": {"trips": trips, "unassigned": un}}
line = [(0, 0), (10, 0), (20, 0), (30, 0)]
orders = {1: {"earliest": 15, "latest": 30, "service": 5}, 2: {"earliest": 0, "latest": 25, "service": 2},
          3: {"earliest": 0, "latest": 40, "service": 0}}
sched = ns["evaluate_schedule"]([1, 2, 3], ns["build_cost_matrix"](line), orders)
inst["deadline"] = {"note": "直線上の 3 地点（速さ 1：距離 = 時間）。1 は 15 まで待つ。2 は期限 25 に 5、3 は期限 40 に 2 遅れる。期限はサービス開始の期限",
                    "depot": 0, "points": line, "orders": orders, "route": [1, 2, 3],
                    "expected": {k: sched[k] for k in ("arrival", "start", "wait", "lateness", "finish", "travel",
                                                       "total_wait", "total_lateness", "late_count")}}
inst["grid_obstacle"] = {"note": "壁（#）を回り込む。S から G へは上下左右の移動で最短 10 マス（直線距離では 4）",
                         "grid": ["#######", "#S.#.G#", "#..#..#", "#..#..#", "#.....#", "#######"],
                         "expected": {"steps": 10}}
out = {"description": "D2 の Tiny データ（手で確かめられる小さな問題と期待値）。地点・グラフはすべて架空", "instances": inst}
path = ROOT / "data" / "tiny" / "tiny_instances.json"
text = json.dumps(out, ensure_ascii=False, indent=1, default=str)
path.write_text(text + "\n", encoding="utf-8")
print(path, len(inst), "instances")
for k, v in inst.items():
    print(k, v.get("expected"))
