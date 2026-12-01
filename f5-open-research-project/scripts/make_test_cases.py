"""【教員用】テストの期待値を、学生の課題とは**別の方法**で計算して tests/cases/expected_cases.json に保存する

- 動作計画：到達できる状態をすべて列挙し（集合の閉包）、Bellman–Ford 型の緩和（|V| 回のくり返し）で、
  最小の動作数（重み 1）と最小のコストを求める。学生の課題（BFS・Dijkstra 法）とは別のアルゴリズム。
- 編集距離：短い文字列について、「1 回の編集（挿入・削除・置換）でつながる文字列」のグラフを、目標の文字列に着くまで
  広げて数える（学生の課題の動的計画法とは別の方法）。
- TF-IDF・検証の理由コード・評価の指標は、テストの中に手計算の値を直接書く（このスクリプトでは計算しない）。

使い方（f5-open-research-project ディレクトリで）: python3 scripts/make_test_cases.py [--check]
"""

import argparse
import json
import math
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
import robotenv  # noqa: E402

OUT = PROJECT_DIR / "tests" / "cases" / "expected_cases.json"
PLAN_CASES = [
    ("tiny", {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}),
    ("tiny", {"intent": "pick", "object": "red_block"}),
    ("tiny", {"intent": "home"}),
    ("basic", {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}),
    ("basic", {"intent": "pick_and_place", "object": "green_block", "destination": "left_bin"}),
    ("basic", {"intent": "pick_and_place", "object": "blue_block", "destination": "center_bin"}),
    ("obstacle", {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}),
    ("obstacle", {"intent": "pick_and_place", "object": "blue_block", "destination": "left_bin"}),
    ("unreachable", {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}),
    ("holding", {"intent": "pick_and_place", "object": "red_block", "destination": "left_bin"}),
    ("holding", {"intent": "home"}),
    ("narrow", {"intent": "pick_and_place", "object": "green_block", "destination": "center_bin"}),
    ("basic", {"intent": "pick_and_place", "object": "red_block", "destination": "right_bin", "constraints": {"avoid": ["blue_block"]}}),
]
EDIT_PAIRS = [("kitten", "sitting"), ("", "abc"), ("ab", "ba"), ("flaw", "lawn"), ("赤を右へ", "青を左へ"), ("abc", "abc"),
              ("intent", "intern"), ("ロボット", "ロボ"), ("put", "pull"), ("右の箱", "左の箱へ")]


def enumerate_states(world, start, constraints):
    """到達できる状態と、すべての遷移 (u, v, コスト) を列挙する"""
    seen, stack, edges = {start}, [start], []
    while stack:
        s = stack.pop()
        for _, nxt, cost in world.successors(s, constraints):
            edges.append((s, nxt, cost))
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen, edges


def relax(states, edges, start, unit):
    """Bellman–Ford 型の緩和で、start からの最小値（unit=True なら動作数）"""
    dist = {s: math.inf for s in states}
    dist[start] = 0.0
    for _ in range(len(states)):
        changed = False
        for u, v, c in edges:
            w = 1.0 if unit else c
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    return dist


def plan_case(scene, task):
    world = robotenv.load_world(scene)
    start = world.initial_state()
    goal = world.goal_test(task)
    states, edges = enumerate_states(world, start, task.get("constraints"))
    hops = relax(states, edges, start, True)
    cost = relax(states, edges, start, False)
    goals = [s for s in states if goal(s)]
    best_hops = min((hops[s] for s in goals), default=math.inf)
    best_cost = min((cost[s] for s in goals), default=math.inf)
    return {"scene": scene, "task": task, "reachable_states": len(states), "transitions": len(edges),
            "min_actions": None if math.isinf(best_hops) else int(best_hops),
            "min_cost": None if math.isinf(best_cost) else best_cost}


def edit_by_graph(a, b):
    """a から 1 回の編集でつながる文字列を広げていき、b に着いた回数（文字は a・b に出るものだけを使う）"""
    alphabet = sorted(set(a) | set(b))
    frontier, seen, d = {a}, {a}, 0
    while b not in frontier:
        nxt = set()
        for s in frontier:
            for i in range(len(s) + 1):
                for c in alphabet:
                    nxt.add(s[:i] + c + s[i:])
                if i < len(s):
                    nxt.add(s[:i] + s[i + 1:])
                    for c in alphabet:
                        nxt.add(s[:i] + c + s[i + 1:])
        frontier = {s for s in nxt if s not in seen and len(s) <= max(len(a), len(b)) + 1}
        seen |= frontier
        d += 1
    return d


def build():
    return {"note": "教員用のスクリプトが、学生の課題とは別の方法（状態の列挙と Bellman–Ford 型の緩和・編集のグラフの探索）で計算した期待値（None は到達できない）",
            "plans": [plan_case(s, t) for s, t in PLAN_CASES],
            "edit_distance": [{"a": a, "b": b, "distance": edit_by_graph(a, b)} for a, b in EDIT_PAIRS]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = (json.dumps(build(), ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if args.check:
        same = OUT.exists() and OUT.read_bytes() == data
        print("一致" if same else "違います")
        return 0 if same else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    for p in json.loads(data)["plans"]:
        print(p["scene"], p["task"].get("object", "home"), p["task"].get("destination", "-"), "states", p["reachable_states"],
              "min_actions", p["min_actions"], "min_cost", p["min_cost"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
