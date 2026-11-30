"""テストで共通に使うデータ（【教員提供コード】）"""

import itertools
import random

import lifeenv
import matchbench
import matchdata


def tiny():
    return matchdata.load_participants()


BASE = {"income_a": 250_000, "income_b": 200_000, "essential": 150_000, "discretionary": 60_000, "extra_expense": 0,
        "work_a": 45.0, "work_b": 40.0, "free_loss_a": 0.0, "free_loss_b": 0.0, "task_hours": 30.0, "rest_target": 13.65}


def household(savings=100_000, **changes):
    return {"base": {**BASE, **changes}, "savings": savings, "members": ("A", "B")}


def budget(savings=0, total=0):
    return {"savings": savings, "shortfall_total": total, "month_balance": 0, "month_shortfall": 0}


def random_prefs(n_a, n_b, seed, accept=0.8):
    """不完全な希望順位を乱数で作る（テスト用）"""
    rng = random.Random(seed)
    a_ids = [f"a{i}" for i in range(n_a)]
    b_ids = [f"b{j}" for j in range(n_b)]
    prefs_a = {}
    for a in a_ids:
        lst = [b for b in b_ids if rng.random() < accept]
        rng.shuffle(lst)
        prefs_a[a] = lst
    prefs_b = {}
    for b in b_ids:
        lst = [a for a in a_ids if rng.random() < accept]
        rng.shuffle(lst)
        prefs_b[b] = lst
    return prefs_a, prefs_b


def all_stable_matchings(prefs_a, prefs_b):
    """（小さな問題だけ）すべての一対一マッチングを列挙し、Blocking pair のないものを返す"""
    a_ids = sorted(prefs_a)
    options = {a: [None] + [b for b in prefs_a[a] if a in prefs_b.get(b, ())] for a in a_ids}
    result = []
    for choice in itertools.product(*(options[a] for a in a_ids)):
        bs = [b for b in choice if b is not None]
        if len(bs) != len(set(bs)):
            continue
        m = {a: b for a, b in zip(a_ids, choice) if b is not None}
        if not matchbench.blocking_pairs(m, prefs_a, prefs_b):
            result.append(m)
    return result


def scenarios(n=6, months=24, seed=3):
    return lifeenv.make_scenarios(n, months, seed=seed)
