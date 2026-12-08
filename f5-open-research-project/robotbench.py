"""F5：実験と計算性能の計測（【教員提供コード】このファイルは編集しなくてよい）

学生が実装したアルゴリズムは**引数で受け取ります**（このモジュールには解釈・探索・検証の完成コードはありません）。

■ 時間の計測
    measure(func, *args, repeat=5, warmup=1) : time.perf_counter で repeat 回測り、中央値・最小・最大を返す
    失敗した実行（例外）を 0 秒として扱わない（例外はそのまま出す）。
■ 言語の解釈
    run_interpreter(interpret, items)          : 予測のリストと、1 件ずつの時間
    evaluate_groups(evaluate, items, preds, key) : category・lang などのグループごとの評価
    synthetic_candidates(n, seed)              : 命令候補の数を変える実験（実験 3）用の人工の候補
    synthetic_command(length, seed)            : 命令の長さを変える実験用の文
■ 動作計画
    run_planner(planner, world, task, ...)     : 計画の結果と時間（planner は bfs_plan・dijkstra_plan など）
    simulate_plan(world, state, plan)          : 評価用：計画を離散モデルで実行して、目標に着いたか（学生の検証とは別）
    STATE_LIMIT                                 : 実験 5 で探索する状態の数の上限（メモリを使い切らないため）
■ 統合（実験 7）
    run_end_to_end(item, interpret, planner, validate, ...) : 失敗の原因を層ごとに分類する
■ 複数タスクの順序（選択ルート C）
    order_cost, task_costs, execute_in_order, EXHAUSTIVE_LIMIT(8), DP_LIMIT(12)
"""

import copy
import math
import random
import statistics
import time

import robotbackend
import robotenv

STATE_LIMIT = 200_000
EXHAUSTIVE_LIMIT = 8
DP_LIMIT = 12


# ----------------------------------------------------------------------
# 計測
# ----------------------------------------------------------------------
def measure(func, *args, repeat=5, warmup=1, **kwargs):
    """func(*args) を warmup 回実行してから repeat 回測る。{"median", "min", "max", "repeat", "result"}"""
    result = None
    for _ in range(warmup):
        result = func(*args, **kwargs)
    times = []
    for _ in range(repeat):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        times.append(time.perf_counter() - start)
    return {"median": statistics.median(times), "min": min(times), "max": max(times), "repeat": repeat, "result": result}


def _in_notebook():
    try:
        from IPython import get_ipython
        ip = get_ipython()
        return ip is not None and "IPKernelApp" in ip.config
    except Exception:          # noqa: BLE001
        return False


def _html_table(cells, columns, title):
    """Notebook の中の表（HTML。数値は右寄せ）。表示だけで、値は文字の表と同じ"""
    import html
    from IPython.display import HTML, display

    def num(v):
        try:
            float(v)
            return True
        except ValueError:
            return v in ("inf", "-inf")
    th = "".join(f'<th style="text-align:center;padding:4px 10px;border-bottom:2px solid #555">{html.escape(str(c))}</th>' for c in columns)
    body = "".join("<tr>" + "".join(f'<td style="text-align:{"right" if num(v) else "left"};padding:3px 10px;border-bottom:1px solid #ddd">{html.escape(v)}</td>'
                                    for v in x) + "</tr>" for x in cells)
    cap = f'<caption style="caption-side:top;text-align:left;font-weight:bold;padding:4px 0">{html.escape(str(title))}</caption>' if title else ""
    display(HTML(f'<table style="border-collapse:collapse;font-size:14px;margin:6px 0">{cap}<thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'))


def table(rows, columns, title=None, digits=4):
    """dict のリストを文字の表にして表示する（matplotlib がなくても結果を確認できる）"""
    def fmt(v):
        if isinstance(v, float):
            return "inf" if math.isinf(v) else f"{v:.{digits}g}"
        return "-" if v is None else str(v)
    cells = [[fmt(r.get(c)) for c in columns] for r in rows]
    if _in_notebook():          # v1.2：Notebook の中では HTML の表（値・列は文字の表と同じ）
        return _html_table(cells, columns, title)
    widths = [max(len(str(c)), *(len(x[i]) for x in cells)) if cells else len(str(c)) for i, c in enumerate(columns)]
    if title:
        print(title)
    print("  ".join(str(c).ljust(w) for c, w in zip(columns, widths)))
    for x in cells:
        print("  ".join(v.ljust(w) for v, w in zip(x, widths)))


# ----------------------------------------------------------------------
# 言語の解釈
# ----------------------------------------------------------------------
def run_interpreter(interpret, items):
    """interpret(text) → 解釈の結果。(予測のリスト, 1 件ずつの秒数のリスト)"""
    preds, times = [], []
    for it in items:
        start = time.perf_counter()
        p = interpret(it["text"])
        times.append(time.perf_counter() - start)
        preds.append({"status": p["status"], "tasks": p["tasks"], "reason": p.get("reason")})
    return preds, times


def evaluate_groups(evaluate, items, preds, key):
    """グループ（items の key の値）ごとに evaluate(予測, 正解) を計算する"""
    groups = {}
    for it, p in zip(items, preds):
        groups.setdefault(it.get(key), ([], []))
        groups[it.get(key)][0].append(p)
        groups[it.get(key)][1].append(it["expected"])
    return {g: evaluate(ps, gs) for g, (ps, gs) in sorted(groups.items(), key=lambda kv: str(kv[0]))}


def errors(items, preds, limit=8):
    """誤認識の例（正解と予測が違うもの）"""
    out = []
    for it, p in zip(items, preds):
        exp = it["expected"]
        if p["status"] != exp["status"] or (exp["status"] == "accept" and p["tasks"] != exp["tasks"]):
            out.append({"id": it["id"], "category": it.get("category"), "text": it["text"], "expected": exp["status"],
                        "predicted": p["status"], "pred_tasks": p["tasks"], "pred_reason": p.get("reason")})
    return out[:limit] if limit else out


_COLORS = ["red", "blue", "green", "yellow", "white", "black", "orange", "pink", "gray", "brown", "purple", "cyan"]
_SHAPES = ["block", "cube", "ball", "cup", "box", "ring", "plate", "can", "stick", "card"]
_DESTS = ["left bin", "right bin", "center bin", "tray", "shelf", "rack", "drawer", "basket"]
_VERBS = ["put", "move", "place", "bring", "transfer", "carry"]


def synthetic_candidates(n, seed=0):
    """命令候補の数 n を変える実験用：英語の人工の候補（タスクの中身は計算量の実験用で、意味の評価には使わない）"""
    rng = random.Random(seed)
    rows, seen = [], set()
    while len(rows) < n:
        text = f"{rng.choice(_VERBS)} the {rng.choice(_COLORS)} {rng.choice(_SHAPES)} in the {rng.choice(_DESTS)} {rng.randint(0, 10**6)}"
        if text in seen:
            continue
        seen.add(text)
        rows.append({"id": f"X{len(rows):05d}", "text": text, "status": "accept",
                     "tasks": [{"intent": "pick_and_place", "object": "red_block", "destination": "right_bin"}], "reason": None})
    return rows


def synthetic_command(length, seed=0):
    """長さ length（文字）の英語の命令"""
    rng = random.Random(seed)
    words = []
    while len(" ".join(words)) < length:
        words.append(rng.choice(_VERBS + _COLORS + _SHAPES + ["the", "please", "now", "carefully"]))
    return " ".join(words)[:length]


# ----------------------------------------------------------------------
# 動作計画
# ----------------------------------------------------------------------
def simulate_plan(world, state, plan):
    """【評価用】計画を離散モデルで先頭から実行する。{"ok", "steps", "final_state", "cost"}（ok は全動作を実行できたか）
    比較の公平性のため、どの手法の計画も同じこの関数で評価する（学生の validate_action_sequence とは別）。"""
    cur, total = state, 0.0
    for i, act in enumerate(plan):
        try:
            cur, c = world._apply(cur, act)
        except robotenv.ActionRefused:
            return {"ok": False, "steps": i, "final_state": cur, "cost": total}
        total += c
    return {"ok": True, "steps": len(plan), "final_state": cur, "cost": total}


def run_planner(planner, world, task, start=None, max_expansions=100_000, heuristic=None, repeat=3):
    """planner(start, is_goal, successors, [heuristic,] max_expansions) を実行して、結果と時間（中央値）を返す"""
    start = world.initial_state() if start is None else start
    is_goal = world.goal_test(task)
    constraints = task.get("constraints")
    successors = (lambda s: world.successors(s, constraints)) if constraints else world.successors
    args = (start, is_goal, successors) + ((heuristic,) if heuristic is not None else ())
    m = measure(planner, *args, repeat=repeat, warmup=0, max_expansions=max_expansions)
    r = dict(m["result"])
    r["time_s"] = m["median"]
    if r["found"]:
        sim = simulate_plan(world, start, r["plan"])
        r["reaches_goal"] = sim["ok"] and is_goal(sim["final_state"])
    else:
        r["reaches_goal"] = False
    return r


def run_template(template, world, task, start=None, repeat=3):
    """テンプレートの計画：計画を作り、simulate_plan で目標に着くかを確かめる（Template は探索しないので expanded は 0）"""
    start = world.initial_state() if start is None else start
    m = measure(template, task, start, world, repeat=repeat, warmup=0)
    plan = m["result"]
    sim = simulate_plan(world, start, plan)
    ok = sim["ok"] and world.goal_test(task)(sim["final_state"])
    return {"found": ok, "plan": plan, "cost": sim["cost"] if ok else math.inf, "n_actions": len(plan) if ok else None,
            "expanded": 0, "generated": 0, "max_frontier": 0, "stopped": False, "time_s": m["median"], "reaches_goal": ok,
            "failed_at": None if ok else sim["steps"]}


def check_state_limit(world, limit=STATE_LIMIT):
    """実験 5：状態の数の見積もりが上限を超える規模は実行しない"""
    est = robotenv.estimate_state_count(world)
    if est > limit:
        raise ValueError(f"状態の数の見積もり {est:,} が上限 {limit:,} を超えます（規模を小さくしてください）")
    return est


# ----------------------------------------------------------------------
# 統合（実験 7）
# ----------------------------------------------------------------------
LAYERS = ("success", "correct_refusal", "language_failure", "unsafe_acceptance", "plan_failure", "validation_rejected",
          "safety_rejected", "backend_failure", "goal_not_reached")


def run_end_to_end(item, interpret, planner, validate, world, backend_factory=None, failure_rate=0.0, seed=0):
    """自然言語 → 解釈 → タスク → 計画 → 学生の検証 → Backend（強制チェック）→ 目標の判定。失敗の原因を 1 つの層に分類する

    分類：
      success            : 正しく解釈して、実行して目標に着いた
      correct_refusal    : 拒否・確認要求が正解で、実行しなかった
      language_failure   : 解釈の誤り（正解は実行なのに拒否した・タスクが違う・拒否が正解なのに別のタスクを受理して止まった）
      unsafe_acceptance  : 拒否が正解なのに、受理して実行まで進んだ（最も危険）
      plan_failure       : 計画が見つからない（到達不能・探索の上限）
      validation_rejected: 学生の検証が拒否した
      safety_rejected    : Backend の強制チェックが拒否した
      backend_failure    : 実行中の失敗・拒否
      goal_not_reached   : 実行したが、目標に着いていない
    """
    t0 = time.perf_counter()
    exp = item["expected"]
    pred = interpret(item["text"])
    row = {"id": item["id"], "scene": world.name, "pred_status": pred["status"], "expected_status": exp["status"]}
    if pred["status"] != "accept":
        row["layer"] = "correct_refusal" if exp["status"] != "accept" else "language_failure"
        row["time_s"] = time.perf_counter() - t0
        return row
    wrong_language = exp["status"] != "accept" or pred["tasks"] != exp["tasks"]
    backend = (backend_factory or (lambda w: robotbackend.MockBackend(w, failure_rate, seed)))(world)
    state = backend.state if hasattr(backend, "state") else world.initial_state()
    full_plan = []
    for task in pred["tasks"]:
        try:
            is_goal = world.goal_test(task)
        except (KeyError, ValueError):
            row.update(layer="language_failure", time_s=time.perf_counter() - t0)
            return row
        constraints = task.get("constraints")
        successors = (lambda s, c=constraints: world.successors(s, c)) if constraints else world.successors
        result = planner(state, is_goal, successors)
        if not result["found"]:
            row.update(layer="language_failure" if wrong_language else "plan_failure", time_s=time.perf_counter() - t0)
            return row
        check = validate(result["plan"], state, world)
        if not check["valid"]:
            row.update(layer="validation_rejected", reason=check["reason"], time_s=time.perf_counter() - t0)
            return row
        full_plan += result["plan"]
        state = check["final_state"]
    out = backend.execute_plan(copy.deepcopy(full_plan))
    row["n_actions"] = len(full_plan)
    if out["status"] == robotbackend.REJECTED:
        layer = "safety_rejected"
    elif out["status"] != robotbackend.SUCCESS:
        layer = "backend_failure"
    else:
        final = backend.state if hasattr(backend, "state") else None
        goals = [t for t in pred["tasks"] if t["intent"] == "pick_and_place"] + pred["tasks"][-1:]   # 配置のタスクと最後のタスク
        reached = final is not None and all(world.goal_test(t)(final) for t in goals)
        if exp["status"] != "accept":
            layer = "unsafe_acceptance"
        elif wrong_language:
            layer = "language_failure"
        else:
            layer = "success" if reached else "goal_not_reached"
    row.update(layer=layer, backend_status=out["status"], time_s=time.perf_counter() - t0)
    return row


# ----------------------------------------------------------------------
# 複数タスクの順序（選択ルート C）
# ----------------------------------------------------------------------
def order_cost(order, start_cost, cost):
    """順序の合計コスト（開始 → order[0] → order[1] → …）"""
    if sorted(order) != list(range(len(start_cost))):
        raise ValueError("order が 0〜n-1 の並べ替えではありません")
    if not order:
        return 0.0
    return start_cost[order[0]] + sum(cost[order[k]][order[k + 1]] for k in range(len(order) - 1))


def task_costs(world, tasks, planner, start=None):
    """タスク間のコストを**事前計算**する（近似）。start_cost[j]：開始状態から j を完了するコスト。
    cost[i][j]：「i の配置先の接近位置にいて何も持たず、物体は開始時の位置」から j を完了するコスト。
    実際には前のタスクで物体の位置が変わるので、execute_in_order の実際のコストとは違うことがある。
    計画の回数は n + n(n-1) 回（n はタスクの数）。"""
    start = world.initial_state() if start is None else start
    n = len(tasks)
    start_cost = [planner(start, world.goal_test(t), world.successors)["cost"] for t in tasks]
    cost = [[0.0] * n for _ in range(n)]
    for i in range(n):
        s = start._replace(robot=world.approach(tasks[i]["destination"]), holding=None, lowered_at=None)
        for j in range(n):
            if i != j:
                cost[i][j] = planner(s, world.goal_test(tasks[j]), world.successors)["cost"]
    return start_cost, cost


def execute_in_order(world, tasks, order, planner, start=None):
    """順序どおりに毎回計画して実行したときの実際の合計コスト（計画の回数は n 回）"""
    state = world.initial_state() if start is None else start
    total = 0.0
    for j in order:
        r = planner(state, world.goal_test(tasks[j]), world.successors)
        if not r["found"]:
            return math.inf
        sim = simulate_plan(world, state, r["plan"])
        state, total = sim["final_state"], total + sim["cost"]
    return total


def random_cost_matrix(n, seed=0, low=1.0, high=10.0):
    """順序の計算量の実験用：非対称の人工のコスト行列"""
    rng = random.Random(seed)
    start = [round(rng.uniform(low, high), 2) for _ in range(n)]
    cost = [[0.0 if i == j else round(rng.uniform(low, high), 2) for j in range(n)] for i in range(n)]
    return start, cost
