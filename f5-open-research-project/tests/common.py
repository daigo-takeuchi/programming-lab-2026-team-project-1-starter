"""テストで共通に使うもの（【教員提供コード】）。解釈・探索・検証の完成したコードは入れない（期待値は手計算か tests/cases/expected_cases.json）"""

import json
import math
from pathlib import Path

import robotdata
import robotenv

CASES_FILE = Path(__file__).resolve().parent / "cases" / "expected_cases.json"
LEX = robotdata.load_lexicon()
A = robotenv.action


def R(status, tasks=(), reason=None):
    return {"status": status, "tasks": list(tasks), "reason": reason}


def PP(o, d, **kw):
    return dict({"intent": "pick_and_place", "object": o, "destination": d}, **kw)


def load_cases():
    return json.loads(CASES_FILE.read_text(encoding="utf-8"))


def graph_successors(edges):
    """{頂点: [(次, コスト), ...]} → 後者関数（動作は "u->v" の文字列）"""
    return lambda s: [(f"{s}->{v}", v, c) for v, c in edges.get(s, [])]


G1 = graph_successors({"S": [("A", 1.0), ("B", 4.0)], "A": [("B", 1.0), ("G", 5.0)], "B": [("G", 1.0)]})


def plan_reaches(world, start, plan, task):
    """計画を離散モデルで実行して、目標に着くか（評価用の robotbench.simulate_plan と同じ考え方）"""
    state = start
    for act in plan:
        try:
            state, _ = world._apply(state, act)
        except robotenv.ActionRefused:
            return False
    return world.goal_test(task)(state)


def plan_cost(world, start, plan):
    state, total = start, 0.0
    for act in plan:
        state, c = world._apply(state, act)
        total += c
    return total


def close(a, b, tol=1e-9):
    if a is None or b is None:
        return a is b
    if math.isinf(a) or math.isinf(b):
        return a == b
    return abs(a - b) <= tol * max(1.0, abs(b))
