"""E1：シミュレーション（【教員提供コード】このファイルは編集しなくてよい）

学生の関数を**引数で受け取って**動かす（このモジュールに学生課題の完成コードはない）。

■ 動的な環境（Route B）  simulate_dynamic(scenario, planner, update_observed_map, should_replan, replan_route, policy, ...)
    区別するもの：
      真の環境 true_map(t)       … 時刻 t の本当の地図（scenario の events で変わる）。**未来の真の地図は計画器に渡さない**
      観測した地図 known          … ロボットが知っている地図。初めは scenario["initial_known"]（隠れた障害物は FREE に見える）
      現在位置 position・現在の計画 plan・移動した軌跡 trajectory
      検出の時刻 … 計画の上の障害物を観測で見つけた時刻、更新の時刻 … その後に計画を作り直した時刻
    1 ステップ（時刻 t → t+1）：観測（update_observed_map）→ 再計画の判定（should_replan）→ 必要なら**現在位置から**再計画（replan_route）
      → 次のセルへ 1 マス移動。次のセルが観測した地図で通れない・計画がないときは**その場で待つ（安全停止）**。
    衝突：時刻 t+1 の真の地図で、移動した先のセルが障害物なら衝突（同じ時刻に同じセルを占める）。
      移動する障害物とロボットが入れ替わる（すれ違う）場合も衝突とする。
    終了：目標に着いた（reached）・衝突（collision）・待ちが patience ステップ続いた（stopped：安全停止のまま進めない）・
          max_steps に達した（timeout）。
    ⚠ 1 ステップは「1 マス移動する時間」。計算時間とシミュレーションの時間は別に記録する（replan_times は実測の秒）。
■ Oracle（比較用の上限）  oracle_plan(scenario, connectivity) … **未来の真の地図をすべて知っている**時空間 A*（教員提供）。
    通常の計画器には使えない情報を使うので、上限の目安としてだけ使う。
■ 経路の追従（Route C）  simulate_tracking(path, controller, select_lookahead_point, unicycle_step, world, params)
    状態 (x [m], y [m], θ [rad])、入力 (v [m/s], ω [rad/s])。制御周期 dt ごとに、先読み点 → 制御器 → unicycle_step。
    観測ノイズ（位置に正規乱数、seed 固定）、衝突（pathgeometry.clearance ≤ ロボットの半径）を記録する。
"""

import heapq
import math
import random
import time

import pathenv
import pathgeometry


# ----------------------------------------------------------------------
# 動的な環境
# ----------------------------------------------------------------------
def true_map_at(scenario, t):
    """時刻 t の真の地図（events を時刻順に適用）"""
    grid = scenario["true_map"]
    changes = {}
    for ev in scenario["events"]:
        if ev["t"] <= t:
            for cell in ev["cells"]:
                changes[tuple(cell)] = ev["value"]
    return grid.with_cells(changes) if changes else grid


def simulate_dynamic(scenario, planner, update_observed_map, should_replan, replan_route, policy, period=5,
                     connectivity=4, patience=10, max_steps=None):
    start, goal = tuple(scenario["start"]), tuple(scenario["goal"])
    sensor = scenario["sensor_range"]
    max_steps = min(max_steps or scenario.get("max_steps", 400), pathenv.LIMITS["max_sim_steps"])
    known = scenario["initial_known"]
    pos, t = start, 0
    trajectory = [pos]
    replan_times, detections = [], []
    known, _ = update_observed_map(known, true_map_at(scenario, 0), pos, sensor)
    t0 = time.perf_counter()
    plan = replan_route(known, pos, goal, planner, connectivity)
    replan_times.append(time.perf_counter() - t0)
    idx = 0
    waiting = 0
    pending = None                    # 計画の上で障害物を検出した時刻（まだ計画を更新していない）
    status = "timeout"
    for step in range(max_steps):
        if pos == goal:
            status = "reached"
            break
        remaining = plan[idx + 1:] if plan else []
        if plan and pending is None and any(not known.is_free(c) for c in remaining):
            pending = t
        if plan is None or should_replan(policy, step, remaining, known, period):
            t0 = time.perf_counter()
            plan = replan_route(known, pos, goal, planner, connectivity)
            replan_times.append(time.perf_counter() - t0)
            idx = 0
            if pending is not None and plan is not None and all(known.is_free(c) for c in plan[1:]):
                detections.append((pending, t))
                pending = None
        nxt = plan[idx + 1] if plan and idx + 1 < len(plan) else pos
        if nxt != pos and not known.is_free(nxt):
            nxt = pos                 # 安全停止（観測した障害物の中へは進まない）
        true_now, true_next = true_map_at(scenario, t), true_map_at(scenario, t + 1)
        t += 1
        if nxt == pos:
            waiting += 1
        else:
            waiting = 0
            idx += 1
        swapped = nxt != pos and true_now.value(nxt) != pathenv.FREE and true_next.value(pos) != pathenv.FREE
        pos = nxt
        trajectory.append(pos)
        if true_next.value(pos) != pathenv.FREE or swapped:
            status = "collision"
            break
        known, _ = update_observed_map(known, true_next, pos, sensor)
        if waiting >= patience:
            status = "stopped"
            break
    else:
        if pos == goal:
            status = "reached"
    if pending is not None:
        detections.append((pending, None))
    return {"status": status, "trajectory": trajectory, "replan_times": replan_times, "detections": detections,
            "policy": policy, "steps": t}


def oracle_plan(scenario, connectivity=4, max_t=None):
    """未来の真の地図をすべて知っている時空間 A*（状態 (セル, 時刻)、待つ動作を含む）。比較用の上限。経路（各時刻のセル）か None"""
    start, goal = tuple(scenario["start"]), tuple(scenario["goal"])
    max_t = max_t or scenario.get("max_steps", 400)
    moves = (pathenv.NEIGHBORS4 if connectivity == 4 else pathenv.NEIGHBORS8) + [(0, 0)]
    maps = {}

    def free(cell, t):
        if t not in maps:
            maps[t] = true_map_at(scenario, t)
        return maps[t].is_free(cell)
    h = pathenv.h_manhattan if connectivity == 4 else pathenv.h_octile
    heap = [(h(start, goal), 0, start)]
    parent = {(start, 0): None}
    while heap:
        f, t, cell = heapq.heappop(heap)
        if cell == goal:
            path, k = [], (cell, t)
            while k is not None:
                path.append(k[0])
                k = parent[k]
            return path[::-1]
        if t >= max_t:
            continue
        for dr, dc in moves:
            nxt = (cell[0] + dr, cell[1] + dc)
            if not free(nxt, t + 1):
                continue
            if dr and dc and not (free((cell[0] + dr, cell[1]), t + 1) and free((cell[0], cell[1] + dc), t + 1)):
                continue
            if (nxt, t + 1) in parent:
                continue
            parent[(nxt, t + 1)] = (cell, t)
            heapq.heappush(heap, (t + 1 + h(nxt, goal), t + 1, nxt))
    return None


# ----------------------------------------------------------------------
# 経路の追従
# ----------------------------------------------------------------------
def simulate_tracking(path, controller, select_lookahead_point, unicycle_step, boxes, bounds, params, seed=0):
    """params：dt・v_max・omega_max・lookahead・goal_tolerance・max_time・radius・noise_std（位置の観測ノイズ [m]）・
    k_heading（heading_controller 用）・start_heading（省略時は最初の線分の向き）"""
    rng = random.Random(seed)
    dt = params["dt"]
    th0 = params.get("start_heading")
    if th0 is None:
        th0 = math.atan2(path[1][1] - path[0][1], path[1][0] - path[0][0]) if len(path) > 1 else 0.0
    state = (path[0][0], path[0][1], th0)
    limits = {"v_max": params["v_max"], "omega_max": params["omega_max"]}
    tr = {"t": [0.0], "x": [state[0]], "y": [state[1]], "theta": [state[2]], "v": [0.0], "omega": [0.0],
          "collision": [pathgeometry.clearance(state[:2], boxes, bounds) <= params["radius"]], "step_times": []}
    idx = 0
    n_steps = int(params["max_time"] / dt)
    for k in range(min(n_steps, pathenv.LIMITS["max_sim_steps"])):
        if math.dist(state[:2], path[-1]) <= params["goal_tolerance"]:
            break
        noise = params.get("noise_std", 0.0)
        obs = (state[0] + rng.gauss(0, noise), state[1] + rng.gauss(0, noise), state[2]) if noise else state
        t0 = time.perf_counter()
        target, idx = select_lookahead_point(path, obs, params["lookahead"], idx)
        v, w = controller(obs, target, params)
        tr["step_times"].append(time.perf_counter() - t0)
        state = unicycle_step(state, v, w, dt, limits)
        hit = pathgeometry.clearance(state[:2], boxes, bounds) <= params["radius"]
        for key, val in (("t", (k + 1) * dt), ("x", state[0]), ("y", state[1]), ("theta", state[2]),
                         ("v", max(-limits["v_max"], min(limits["v_max"], v))),
                         ("omega", max(-limits["omega_max"], min(limits["omega_max"], w))), ("collision", hit)):
            tr[key].append(val)
        if hit:
            break
    return tr
