"""D2：配送の応用シナリオ（【教員提供コード】このファイルは編集しなくてよい）

  make_tokyo_challenge(n_stops, seed, band)  : Tokyo Delivery Challenge。日本橋周辺の**実道路**（OpenStreetMap）の交差点に、
                                               **架空の**拠点・配送地点・注文を置く（Hybrid data。実在の住所・人物ではない）
  submatrix(cost, nodes)                     : コスト行列から一部の地点だけを取り出す（番号を 0.. に振り直す）
  simulate_dynamic(cost, depot, initial_route, events, strategy, evaluate_schedule, orders) :
                                               配送の途中で注文が入る動的配送。**実行済み・移動中の部分は変えられない**
  STRATEGY_APPEND / strategy_replan_nn(nearest_neighbor) : 再計画の戦略の例（最後に追加 / 残りを最近傍法で作り直す）
  make_food_orders(n, seed) / evaluate_pickup_delivery(tokens, orders, cost, depot, capacity) :
                                               フードデリバリー（店で集荷 → 客へ配達。集荷が配達より前）
  RESTAURANT_MAP / restaurant_orders(scenario, seed) / simulate_restaurant(...) : レストランの配膳ロボット（架空の店）
  drone_energy_wh(distance_m, payload_g, model) : 学生が当てはめた線形モデルによるエネルギーの見積もり [Wh]
  fleet_summary(routes, cost, depot, route_cost) : 複数車両の総コスト・最大コスト（最後に戻る車両）

時間の単位は、コスト行列の単位にそろえる（Synthetic は分、Tokyo は秒、レストランは秒）。
このファイルには、学生が実装する距離・ルート評価・探索・スケジュール評価の処理は書いていない（学生の関数は引数で受け取る）。
"""

import copy
import math
import random

import roadgraph

# ---------------------------------------------------------------------------
# Tokyo Delivery Challenge（実道路 ＋ 架空の注文 = Hybrid data）
# ---------------------------------------------------------------------------
TOKYO_DEPOT_NODE = None     # make_tokyo_challenge で、範囲の中心に最も近い交差点を拠点にする


def make_tokyo_challenge(n_stops=12, seed=0, band="night", weight="length", min_gap_m=60.0):
    """日本橋周辺の実道路の交差点に、架空の拠点と配送地点 n_stops 件を置く → 辞書

    戻り値：{"road", "graph", "coords", "stops"（0 番が拠点のノード）, "orders"（地点番号 → 注文）, "data_type": "Hybrid"}
    - 拠点：範囲の中心に最も近い交差点（架空の配送拠点）
    - 配送地点：交差点から乱数で選ぶ（互いに min_gap_m 以上離す）。**実在の住所・建物・人物に対応しない**
    - 注文：Synthetic（時間帯は 3 割の注文だけ、サービス時間 60〜180 秒、需要 1〜3 個）
    """
    road = roadgraph.load_nihonbashi(weight=weight, band=band)
    coords = road["coords"]
    nodes = sorted(coords)
    depot = min(nodes, key=lambda n: (coords[n][0] ** 2 + coords[n][1] ** 2, n))
    rng = random.Random(f"tokyo-{seed}")
    stops = [depot]
    candidates = [n for n in nodes if n != depot]
    rng.shuffle(candidates)
    for n in candidates:
        if len(stops) > n_stops:
            break
        if all(math.dist(coords[n], coords[s]) >= min_gap_m for s in stops):
            stops.append(n)
    if len(stops) <= n_stops:
        raise ValueError("条件を満たす配送地点が足りません（n_stops か min_gap_m を小さくする）")
    orders = {}
    for i in range(1, len(stops)):
        o = {"service": float(rng.randint(60, 180)), "demand": rng.randint(1, 3), "earliest": 0.0, "latest": math.inf}
        if rng.random() < 0.3:
            start = float(rng.randint(0, 900))
            o.update(earliest=start, latest=start + 900.0)
        orders[i] = o
    return {"road": road, "graph": road["graph"], "coords": coords, "stops": stops, "orders": orders,
            "data_type": "Hybrid（実道路：OpenStreetMap ／ 拠点・配送地点・注文：架空）"}


def submatrix(cost, nodes):
    """cost の中の nodes（元の番号のリスト）だけを取り出した行列。新しい番号は nodes の並びの順（0, 1, ...）"""
    return [[cost[a][b] for b in nodes] for a in nodes]


# ---------------------------------------------------------------------------
# 動的配送（途中で注文が入る）
# ---------------------------------------------------------------------------
def STRATEGY_APPEND(route, new, cost, depot=0, fixed_len=0):     # noqa: N802  戦略の名前として大文字にしている
    """最初のルートを保ち、新しい注文を最後に追加する（再計画しないベースライン）"""
    return list(route) + [new]


def strategy_replan_nn(nearest_neighbor):
    """「まだ向かっていない部分を、最近傍法で作り直す」戦略を作る（学生の nearest_neighbor を使う）

    最近傍法は、最後に確定した地点（なければ拠点）から出発するように、部分行列で呼ぶ。拠点へ戻る移動は考えない近似。
    """
    def strategy(route, new, cost, depot=0, fixed_len=0):
        fixed = list(route[:fixed_len])
        rest = [c for c in route[fixed_len:]] + [new]
        start = fixed[-1] if fixed else depot
        nodes = [start] + rest
        order = nearest_neighbor(submatrix(cost, nodes), 0)
        return fixed + [nodes[i] for i in order]
    strategy.__name__ = "replan_nn"
    return strategy


def simulate_dynamic(cost, depot, initial_route, events, strategy, evaluate_schedule, orders=None):
    """動的配送のシミュレーション（車両 1 台）

    initial_route : 出発前に分かっている配送先の訪問順
    events        : [(注文が入った時刻, 配送先の番号), ...]（時刻はコスト行列と同じ単位。全戦略で同じ列を使う）
    strategy      : strategy(route, new, cost, depot, fixed_len) → 新しいルート（学生の insert_new_order と同じ引数の順）
                    route[:fixed_len] は**配送済み、または今向かっている地点**で、変えてはいけない
    evaluate_schedule : 学生の関数（最後のルートの時刻・遅れの計算に使う）
    戻り値：{"route", "schedule", "replans", "delays"（各注文の 配送開始 − 注文の時刻）}。実行済みの部分を変えたら ValueError
    """
    orders = copy.deepcopy(orders) if orders else {}
    route, t_now = list(initial_route), 0.0
    known = set(route)
    for t_event, new in sorted(events, key=lambda e: (e[0], e[1])):
        if new in known or new == depot:
            raise ValueError(f"注文 {new} はすでにあります")
        # t_event の時点で、どこまで進んだか（サービス時間は orders の service。到着が t_event 以前の地点は確定）
        sched = evaluate_schedule(route, cost, orders, depot)
        done = sum(1 for c in route if sched["start"][c] <= t_event)
        fixed_len = min(len(route), done + 1) if done < len(route) else len(route)
        new_route = strategy(list(route), new, cost, depot, fixed_len)
        if list(new_route[:fixed_len]) != list(route[:fixed_len]):
            raise ValueError("実行済み・移動中の部分を変更しています（過去にさかのぼってルートを変えることはできない）")
        if sorted(new_route) != sorted(list(route) + [new]):
            raise ValueError("新しいルートに、配送先の重複・欠落があります")
        route = list(new_route)
        known.add(new)
        o = orders.setdefault(new, {})
        o["earliest"] = max(o.get("earliest", 0.0), t_event)     # 注文が入る前には配送できない
        t_now = t_event
    final = evaluate_schedule(route, cost, orders, depot)
    release = {c: t for t, c in events}
    delays = {c: final["start"][c] - release.get(c, 0.0) for c in route}
    return {"route": route, "schedule": final, "delays": delays, "last_event_time": t_now}


def make_dynamic_events(n_customers, n_new, seed=0, horizon=120.0):
    """配送先 1..n_customers のうち、最後の n_new 件を「途中で入る注文」にする → (最初から分かっている配送先, events)"""
    rng = random.Random(f"dynamic-{seed}")
    customers = list(range(1, n_customers + 1))
    late = customers[-n_new:] if n_new else []
    events = sorted((round(rng.uniform(0.1 * horizon, 0.7 * horizon), 1), c) for c in late)
    return customers[:n_customers - n_new], events


# ---------------------------------------------------------------------------
# フードデリバリー（集荷と配達）
# ---------------------------------------------------------------------------
def make_food_orders(n_orders=6, n_restaurants=3, seed=0, size=4.0):
    """架空の店と客 → {"points", "orders": [{"id", "pickup", "delivery", "ready"}], "depot": 0}

    points の 0 番は配送員の出発地点、1..n_restaurants が店、その後が客。ready は料理ができる時刻（分）。
    """
    rng = random.Random(f"food-{seed}")
    pts = [(size / 2, size / 2)]
    pts += [(round(rng.uniform(0, size), 3), round(rng.uniform(0, size), 3)) for _ in range(n_restaurants)]
    orders = []
    for k in range(n_orders):
        pts.append((round(rng.uniform(0, size), 3), round(rng.uniform(0, size), 3)))
        orders.append({"id": k, "pickup": 1 + rng.randrange(n_restaurants), "delivery": len(pts) - 1,
                       "ready": round(rng.uniform(0, 20), 1)})
    return {"points": pts, "orders": orders, "depot": 0}


def evaluate_pickup_delivery(tokens, orders, cost, depot=0, capacity=None, pickup_service=1.0, drop_service=1.0):
    """tokens = [("P", 注文ID), ("D", 注文ID), ...] の順に回ったときの評価 → {"problems", "finish", "delivery_minutes", ...}

    集荷（P）は料理ができる時刻 ready まで待つ。配達（D）は、その注文を集荷した後でなければならない。
    capacity を指定すると、同時に運べる注文の数の上限を確かめる。delivery_minutes は「ready から配達まで」の時間（品質の**代理指標**）。
    """
    by_id = {o["id"]: o for o in orders}
    problems, carried, picked, done = [], set(), set(), {}
    t, pos, max_load = 0.0, depot, 0
    for kind, oid in tokens:
        if oid not in by_id:
            problems.append(f"存在しない注文 {oid}")
            continue
        o = by_id[oid]
        node = o["pickup"] if kind == "P" else o["delivery"]
        t += cost[pos][node]
        pos = node
        if kind == "P":
            if oid in picked:
                problems.append(f"注文 {oid} を 2 回集荷しています")
            t = max(t, o["ready"]) + pickup_service
            picked.add(oid)
            carried.add(oid)
            max_load = max(max_load, len(carried))
        elif kind == "D":
            if oid not in carried:
                problems.append(f"注文 {oid} を集荷する前に配達しています（または 2 回配達）")
                continue
            t += drop_service
            carried.discard(oid)
            done[oid] = t
        else:
            problems.append(f"不明な種類 {kind!r}")
    missing = sorted(set(by_id) - set(done))
    if missing:
        problems.append(f"配達していない注文: {missing}")
    if capacity is not None and max_load > capacity:
        problems.append(f"同時に {max_load} 件運んでいます（上限 {capacity}）")
    t += cost[pos][depot]
    minutes = {oid: done[oid] - by_id[oid]["ready"] for oid in done}
    return {"problems": problems, "finish": t, "delivery_minutes": minutes,
            "mean_delivery_minutes": sum(minutes.values()) / len(minutes) if minutes else None,
            "max_delivery_minutes": max(minutes.values()) if minutes else None, "max_load": max_load}


def food_one_by_one(orders):
    """ベースライン：料理ができる順に、1 件ずつ「集荷 → 配達」する"""
    tokens = []
    for o in sorted(orders, key=lambda o: (o["ready"], o["id"])):
        tokens += [("P", o["id"]), ("D", o["id"])]
    return tokens


# ---------------------------------------------------------------------------
# レストランの配膳ロボット（架空の店。実機は使わない）
# ---------------------------------------------------------------------------
RESTAURANT_MAP = [
    "####################",
    "#K.....#...........#",
    "#......#..A....B...#",
    "#..##..#...........#",
    "#..##......C....D..#",
    "#..................#",
    "#C.###.###.........#",
    "#..#E....#..F....G.#",
    "#..#.....#.........#",
    "#.....H......I.....#",
    "#..................#",
    "####################",
]
CELL_M = 0.5                  # 1 マス = 0.5 m（仮定）
ROBOT_SPEED_MPS = 0.6         # 配膳ロボットの速度 [m/s]（仮定）
TABLES = "ABCDEFGHI"
AISLE_BLOCK = [(4, 7), (5, 7)]     # 通路の閉塞シナリオでふさぐマス（厨房側から客席への出入り口。台車・荷物など、仮定）


def restaurant_orders(scenario="normal", seed=0):
    """配膳の注文 [{"table", "ready", "deadline"}]（時刻は秒。料理ができる時刻 ready、配膳の期限 deadline）

    scenario：normal（10 分に 14 件）、lunch（10 分に 30 件・期限が短い）、blocked（normal と同じ注文で、厨房側の出入り口がふさがる）
    """
    if scenario not in ("normal", "lunch", "blocked"):
        raise ValueError("scenario は 'normal'・'lunch'・'blocked'")
    rng = random.Random(f"restaurant-{'normal' if scenario == 'blocked' else scenario}-{seed}")
    n, limit = (30, 240) if scenario == "lunch" else (14, 360)
    orders = []
    for _ in range(n):
        ready = round(rng.uniform(0, 600), 1)
        orders.append({"table": rng.choice(TABLES), "ready": ready, "deadline": ready + limit})
    return sorted(orders, key=lambda o: (o["ready"], o["table"]))


def restaurant_graph(scenario="normal"):
    """配膳の通路のグラフ（重みは移動時間 [s]）と、厨房・テーブルのマス"""
    blocked = AISLE_BLOCK if scenario == "blocked" else ()
    g = roadgraph.grid_to_graph(RESTAURANT_MAP, cell_m=CELL_M, blocked=blocked)
    graph = {u: [(v, w / ROBOT_SPEED_MPS) for v, w in nbrs] for u, nbrs in g["graph"].items()}
    cells = {ch: roadgraph.find_cells(RESTAURANT_MAP, ch)[0] for ch in "K" + TABLES}
    return {"graph": graph, "coords": g["coords"], "cells": cells}


def simulate_restaurant(orders, cost, plan_route, evaluate_schedule, capacity=3, serve_s=15.0):
    """ロボット 1 台が、できた料理を最大 capacity 皿ずつ運ぶ（厨房 = 地点 0、テーブル A.. = 地点 1..）

    cost        : 厨房とテーブルの間の移動時間 [s] の行列（学生の dijkstra で作る）
    plan_route  : plan_route(cost, depot, customers) → 訪問順（学生の最近傍法・2-opt、またはベースライン）
    evaluate_schedule : 学生の関数（各便の到着・遅れの計算に使う）
    戻り値：{"served", "late", "total_late_s", "waits"（料理ができてから配膳まで [s]）, "trips", "finish"}
    同じテーブルへの複数の皿は、1 回の訪問でまとめて配る（仮定）。
    """
    idx = {ch: i + 1 for i, ch in enumerate(TABLES)}
    queue = sorted(orders, key=lambda o: (o["ready"], o["table"]))
    t, trips, waits, late, total_late = 0.0, 0, [], 0, 0.0
    while queue:
        t = max(t, queue[0]["ready"])
        batch = [o for o in queue if o["ready"] <= t][:capacity]
        queue = [o for o in queue if o not in batch]
        stops = sorted({idx[o["table"]] for o in batch})
        route = plan_route(cost, 0, stops)
        orders_sched = {s: {"service": serve_s, "earliest": 0.0, "latest": math.inf} for s in stops}
        sched = evaluate_schedule(route, cost, orders_sched, 0, t)
        for o in batch:
            served = sched["start"][idx[o["table"]]]
            waits.append(served - o["ready"])
            if served > o["deadline"]:
                late += 1
                total_late += served - o["deadline"]
        t = sched["finish"]
        trips += 1
    return {"served": len(waits), "late": late, "total_late_s": total_late, "waits": waits, "trips": trips, "finish": t}


# ---------------------------------------------------------------------------
# ドローン・複数車両
# ---------------------------------------------------------------------------
def drone_energy_wh(distance_m, payload_g, model):
    """学生の fit_energy_model の結果 model = {"a", "b"}（1 m あたりのエネルギー [Wh/m] = a + b × 積載 [kg]）で見積もる"""
    return distance_m * (model["a"] + model["b"] * payload_g / 1000.0)


def fleet_summary(routes, cost, depot, route_cost):
    """複数車両のルートの評価（route_cost は学生の関数）。最大値（最後に戻る車両）は、全体の作業の終わりの目安"""
    costs = [route_cost(r, cost, depot) for r in routes]
    return {"vehicles": len(routes), "total": sum(costs), "max": max(costs) if costs else 0.0,
            "stops_per_vehicle": [len(r) for r in routes]}
