"""【教員用】Tiny のデータ（data/tiny/tiny_graphs.json）を作る。期待値は参照実装（solutions/、Git 管理外）で計算する

  python3 scripts/make_tiny_data.py
"""

import collections
import heapq
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "solutions"))
import disastergraph            # noqa: E402
import reference_solutions as R  # noqa: E402

ns = {"math": math, "heapq": heapq, "collections": collections, "statistics": statistics, "random": random,
      "disastergraph": disastergraph}
for code in R.SOLUTIONS.values():
    exec(code, ns)
ALL = ["walk", "car", "emergency", "disaster_response"]


def node(x, y, name=""):
    return {"x_m": x, "y_m": y, "lat": None, "lon": None, "name": name}


def edge(u, v, length, time, risk=0.0, modes=ALL, **kw):
    return {"from": u, "to": v, "length_m": length, "time_s": time, "risk": risk, "modes": list(modes), "road_type": kw.get("road_type", "road"),
            "name": kw.get("name", ""), "bridge": kw.get("bridge", False)}


def inf_none(d):
    return {k: (None if math.isinf(v) else v) for k, v in sorted(d.items())}


out = {}
# ---- 1. 基本：並列辺・一方通行・到達不能・距離最小と時間最小が違う
nodes = {k: node(x, y, k) for k, x, y in [("A", 0, 0), ("B", 100, 0), ("C", 0, 200), ("D", 300, 100), ("E", 400, 100), ("F", 500, 100), ("G", -100, 0)]}
edges = {"e01": edge("A", "B", 100, 10, 1.0), "e02": edge("B", "A", 100, 10, 1.0), "e03": edge("A", "C", 200, 15, 0.5), "e04": edge("C", "A", 200, 15, 0.5),
         "e05": edge("B", "D", 300, 30, 4.0, name="幹線"), "e06": edge("C", "D", 250, 60, 0.5), "e07": edge("D", "E", 100, 10, 0.2, name="一方通行"),
         "e08": edge("B", "C", 50, 5, 0.1, name="一方通行"), "e09": edge("B", "D", 320, 25, 6.0, name="並列辺（橋）", bridge=True),
         "e10": edge("E", "F", 100, 10, 0.0), "e11": edge("G", "A", 100, 10, 0.0, name="一方通行（G へは行けない）")}
g = disastergraph.make_graph(nodes, edges)
dt, pt = ns["dijkstra"](g, "A", lambda e: e["time_s"])
dl, pl = ns["dijkstra"](g, "A", lambda e: e["length_m"])
dr, pr = ns["dijkstra"](g, "A", lambda e: ns["calculate_risk_adjusted_cost"](e, 10.0))
out["basic"] = {"note": "7 ノード・11 辺の有向グラフ。B→D に並列辺が 2 本（e05：30 秒、e09：25 秒の橋）。B→C・D→E・G→A は一方通行。A から G へは行けない。"
                        "時間の最短（A→B→D→E→F、e09 を使う）と距離の最短は違う。リスクを重く見ると C を通る経路になる",
                "nodes": nodes, "edges": edges, "source": "A",
                "expected": {"reachable_from_A": sorted(ns["bfs_reachable"](g, "A")), "reachable_from_E": sorted(ns["bfs_reachable"](g, "E")),
                             "time_dist": inf_none(dt), "length_dist": inf_none(dl),
                             "time_path_A_F": ns["reconstruct_path"](g, pt, "A", "F"), "length_path_A_F": ns["reconstruct_path"](g, pl, "A", "F"),
                             "risk10_path_A_F": ns["reconstruct_path"](g, pr, "A", "F"), "risk10_cost_A_F": dr["F"],
                             "closed_e09_time_A_F": ns["dijkstra"](ns["apply_road_closures"](g, ["e09"]), "A", lambda e: e["time_s"])[0]["F"],
                             "closed_e05_e09_time_A_F": ns["dijkstra"](ns["apply_road_closures"](g, ["e05", "e09"]), "A", lambda e: e["time_s"])[0]["F"]}}
# ---- 2. 環状線の模型：内側への流入の禁止と、環状線に沿った移動の区別
nodes = {"O1": node(-300, 0, "外側1"), "O2": node(300, 0, "外側2"), "R1": node(-150, 0, "環状線1"), "R2": node(0, 150, "環状線2"),
         "R3": node(150, 0, "環状線3"), "R4": node(0, -150, "環状線4"), "I1": node(-50, 0, "内側1"), "I2": node(50, 0, "内側2")}
E = {}
k = 0
def add(u, v, length, time, both=True, **kw):
    global k
    for a, b in ([(u, v), (v, u)] if both else [(u, v)]):
        k += 1
        E[f"r{k:02d}"] = edge(a, b, length, time, **kw)
add("O1", "R1", 150, 15); add("O2", "R3", 150, 15)
for a, b in [("R1", "R2"), ("R2", "R3"), ("R3", "R4"), ("R4", "R1")]:
    add(a, b, 210, 20, road_type="ring")
add("R1", "I1", 100, 10); add("I1", "I2", 100, 10, name="都心の道路"); add("I2", "R3", 100, 10)
g = disastergraph.make_graph(nodes, E)
inside = {"I1", "I2"}
inflow = sorted(eid for eid, e in E.items() if e["from"] not in inside and e["to"] in inside)
emergency_only = sorted(eid for eid, e in E.items() if e.get("name") == "都心の道路")
rules = [{"regulation_id": "T-RING-INFLOW", "phase": 1, "type": "prohibit", "edge_ids": inflow, "affected_modes": ["car"]},
         {"regulation_id": "T-EMERGENCY-ONLY", "phase": 1, "type": "prohibit", "edge_ids": emergency_only, "affected_modes": ["car", "disaster_response"]},
         {"regulation_id": "T-OUTER-SUPPRESS", "phase": 1, "type": "delay", "delay_s": 300.0, "edge_ids": sorted(eid for eid, e in E.items() if e["from"] == "O1"),
          "affected_modes": ["car"]}]
exp = {}
for mode in ["car", "emergency", "disaster_response", "walk"]:
    gm = ns["apply_traffic_restrictions"](g, rules, mode)
    d, p = ns["dijkstra"](gm, "O1", lambda e: e["time_s"])
    exp[mode] = {"time_O1_O2": d["O2"], "path_O1_O2": ns["reconstruct_path"](gm, p, "O1", "O2"), "time_O1_I2": None if math.isinf(d["I2"]) else d["I2"],
                 "edges": len(gm["edges"])}
out["ring"] = {"note": "環状線（R1〜R4）の模型。I1・I2 が内側（都心）、O1・O2 が外側。一般車両（car）は内側へ流入できないが、環状線に沿って O1 → O2 へは移動できる。"
                       "I1→I2 は緊急自動車だけが通れる道路。O1 から出る辺は流入抑制（一般車両に +300 秒の遅れ、仮定）",
               "nodes": nodes, "edges": E, "inside": sorted(inside), "rules": rules, "expected": exp}
# ---- 3. 動的再計画：出発後に閉塞の情報が届く
nodes = {k2: node(x, y, k2) for k2, x, y in [("S", 0, 0), ("M", 100, 0), ("T", 200, 0), ("U", 100, 100), ("L", 100, -100)]}
edges = {"d1": edge("S", "M", 100, 10), "d2": edge("M", "T", 100, 10, name="閉塞する道路"), "d3": edge("S", "U", 140, 14), "d4": edge("U", "T", 140, 14),
         "d5": edge("M", "U", 100, 10), "d6": edge("S", "L", 140, 20, risk=0.0), "d7": edge("L", "T", 140, 20), "d8": edge("U", "M", 100, 10)}
events = [{"event_id": "ev1", "event_time": 5.0, "known_time": 12.0, "type": "close", "edge_id": "d2"},
          {"event_id": "ev2", "event_time": 30.0, "known_time": 30.0, "type": "close", "edge_id": "d4"},
          {"event_id": "ev3", "event_time": 100.0, "known_time": 100.0, "type": "reopen", "edge_id": "d2"}]
g = disastergraph.make_graph(nodes, edges)
w = lambda e: e["time_s"]   # noqa: E731
out["dynamic"] = {"note": "S から T へ。d2（M→T）は時刻 5 に閉塞し、その情報は時刻 12 に届く。時刻 10 に M にいる車両はまだ知らない。"
                          "d4（U→T）は時刻 30 に閉塞。d2 は時刻 100 に復旧（U からは U→M→T で戻れる）",
                  "nodes": nodes, "edges": edges, "events": events,
                  "expected": {"plan_at_0": ns["replan_route"](g, {"node": "S", "time": 0.0}, "T", events, w),
                               "plan_at_M_time_10": ns["replan_route"](g, {"node": "M", "time": 10.0}, "T", events, w),
                               "plan_at_M_time_12": ns["replan_route"](g, {"node": "M", "time": 12.0}, "T", events, w),
                               "plan_at_U_time_40": ns["replan_route"](g, {"node": "U", "time": 40.0}, "T", events, w),
                               "plan_at_U_time_120": ns["replan_route"](g, {"node": "U", "time": 120.0}, "T", events, w)}}
# ---- 4. 避難先の選択
nodes = {k2: node(x, y, k2) for k2, x, y in [("H", 0, 0), ("P1", 100, 0), ("P2", 0, 300), ("P3", -200, 0), ("X", 50, 0)]}
edges = {"f1": edge("H", "X", 50, 50), "f2": edge("X", "P1", 50, 500, name="狭い道"), "f3": edge("H", "P2", 300, 240), "f4": edge("P3", "H", 200, 160, name="一方通行")}
g = disastergraph.make_graph(nodes, edges)
best = ns["find_best_destination"](g, "H", ["P1", "P2", "P3"], lambda e: e["time_s"])
out["destinations"] = {"note": "H から避難先の候補 P1・P2・P3 へ。直線距離では P1 が最も近いが、時間では P2 が最も早い。P3 へは行けない（一方通行）",
                       "nodes": nodes, "edges": edges, "expected": {"best": list(best), "best_length": list(ns["find_best_destination"](g, "H", ["P1", "P2", "P3"], lambda e: e["length_m"]))}}
path = ROOT / "data" / "tiny" / "tiny_graphs.json"
path.write_text(json.dumps({"description": "D3 の Tiny データ（手で確かめられる小さなグラフと期待値）。すべて架空（Synthetic）", "graphs": out},
                           ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(path)
for k2, v in out.items():
    print(k2, json.dumps(v["expected"], ensure_ascii=False)[:600])
