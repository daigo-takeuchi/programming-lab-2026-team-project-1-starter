"""D3：災害シナリオと動的な移動のシミュレーション（【教員提供コード】このファイルは編集しなくてよい）

■ 災害イベント（交通ネットワークとは別に持つ。元のグラフは変えない）
  {"event_id", "event_time", "known_time", "type", "edge_id", "source_type"}
    event_time : 実際に起きた時刻 [s]（地震の発生を 0 とする）
    known_time : その情報が経路計画に**届いた**時刻 [s]（event_time 以上）
    type       : "close"（閉塞・通行止め）／"reopen"（復旧）
    source_type: "synthetic"（教育用のシナリオ）など。**実際の災害の記録ではない**

■ 主な関数
  random_closures(graph, n, seed, ...)         : ランダムな閉塞（Synthetic）
  regional_closures(graph, center, radius_m, n, seed) : 地域的に集中した閉塞（Synthetic）
  major_road_closures(graph, n, seed, road_types) : 主要道路の閉塞（Synthetic）
  bridge_closures(graph, names=None)           : 橋の辺（OSM の bridge=yes）の閉塞（Synthetic）
  closures_to_events(edge_ids, event_time, known_time, ...) : 閉塞の集合 → イベントの列
  scale_edge_time(graph, edge_ids, factor)     : 一部の辺の所要時間を factor 倍にした新しいグラフ（混雑・徐行の Synthetic なシナリオ）
  sample_od_pairs(graph, n, seed, min_dist_m)  : 出発地・目的地の組（同じ seed なら同じ組）
  simulate_trip(graph, origin, destination, events, strategy, replan_route, weight, ...) :
      1 台（1 人）の移動のシミュレーション。学生の replan_route を使う。
      strategy："fixed"（平常時の計画を使い続ける。閉塞に当たったら止まる＝失敗）、
                "replan"（新しい情報が届くたびに、または閉塞に当たったら再計画）、
                "oracle"（**未来の閉塞をすべて知っている**計画。実際には使えない。上限の目安）

このファイルには、学生が実装する探索・閉塞の適用・再計画の処理は書いていない（学生の関数は引数で受け取る）。
"""

import math
import random

import disastergraph


# ---------------------------------------------------------------------------
# Synthetic な閉塞
# ---------------------------------------------------------------------------
def _pairs(graph):
    """同じ道路の向きの違う辺をまとめる（片方向だけの閉塞にならないように）"""
    groups = {}
    for eid, e in graph["edges"].items():
        key = tuple(sorted((e["from"], e["to"]))) + (e.get("name", ""), round(e["length_m"]))
        groups.setdefault(key, []).append(eid)
    return [sorted(v) for _, v in sorted(groups.items())]


def random_closures(graph, n, seed=0, road_types=None):
    """道路を n 本ランダムに閉塞する（両方向とも）。辺ID の集合を返す"""
    groups = [g for g in _pairs(graph) if road_types is None or graph["edges"][g[0]].get("road_type") in road_types]
    rng = random.Random(f"random-{seed}")
    chosen = rng.sample(groups, min(n, len(groups)))
    return {eid for g in chosen for eid in g}


def regional_closures(graph, center, radius_m, n, seed=0):
    """center = (x_m, y_m) から radius_m 以内の道路を n 本ランダムに閉塞する（地域的に集中した被害の想定）"""
    def mid(g):
        e = graph["edges"][g[0]]
        a, b = graph["nodes"][e["from"]], graph["nodes"][e["to"]]
        return ((a["x_m"] + b["x_m"]) / 2, (a["y_m"] + b["y_m"]) / 2)
    groups = [g for g in _pairs(graph) if math.dist(mid(g), center) <= radius_m]
    rng = random.Random(f"regional-{seed}")
    chosen = rng.sample(groups, min(n, len(groups)))
    return {eid for g in chosen for eid in g}


def major_road_closures(graph, n, seed=0, road_types=("trunk", "primary")):
    return random_closures(graph, n, seed, set(road_types))


def bridge_closures(graph, names=None):
    """橋の辺を閉塞する（names を指定すると、名前にその語を含む橋だけ）"""
    return {eid for eid, e in graph["edges"].items()
            if e.get("bridge") and (names is None or any(nm in (e.get("name") or "") for nm in names))}


def scale_edge_time(graph, edge_ids, factor):
    """edge_ids の辺の所要時間 time_s を factor 倍にした**新しい**グラフ（混雑・徐行の Synthetic なシナリオ。元のグラフは変えない）"""
    ids = set(edge_ids)
    edges = {eid: (dict(e, time_s=round(e["time_s"] * factor, 2)) if eid in ids else dict(e)) for eid, e in graph["edges"].items()}
    g = disastergraph.make_graph(graph["nodes"], edges)
    if "meta" in graph:
        g["meta"] = graph["meta"]
    return g


def closures_to_events(edge_ids, event_time=0.0, known_time=None, reopen_time=None, source_type="synthetic", prefix="ev"):
    """閉塞の集合 → イベントの列（known_time を省略すると event_time と同じ。reopen_time を指定すると復旧のイベントも作る）"""
    known = event_time if known_time is None else known_time
    events = []
    for i, eid in enumerate(sorted(edge_ids)):
        events.append({"event_id": f"{prefix}{i:04d}c", "event_time": event_time, "known_time": known, "type": "close",
                       "edge_id": eid, "source_type": source_type})
        if reopen_time is not None:
            events.append({"event_id": f"{prefix}{i:04d}r", "event_time": reopen_time, "known_time": reopen_time, "type": "reopen",
                           "edge_id": eid, "source_type": source_type})
    return events


def sample_od_pairs(graph, n, seed=0, min_dist_m=0.0, nodes=None):
    """出発地・目的地の組を n 個（直線距離 min_dist_m 以上）。同じ seed なら同じ組"""
    pool = sorted(nodes if nodes is not None else graph["nodes"])
    rng = random.Random(f"od-{seed}")
    pairs, tries = [], 0
    while len(pairs) < n and tries < 100 * n + 1000:
        tries += 1
        s, t = rng.sample(pool, 2)
        a, b = graph["nodes"][s], graph["nodes"][t]
        if math.dist((a["x_m"], a["y_m"]), (b["x_m"], b["y_m"])) >= min_dist_m:
            pairs.append((s, t))
    return pairs


# ---------------------------------------------------------------------------
# 動的な移動のシミュレーション
# ---------------------------------------------------------------------------
def _closed_at(events, t):
    """時刻 t に**実際に**閉塞している辺の集合（現実の状態。辺ごとに、event_time が t 以下の最新のイベントで決める）"""
    latest = {}
    for ev in events:
        key = (ev["event_time"], ev["event_id"])
        if ev["event_time"] <= t and key > latest.get(ev["edge_id"], ((-math.inf, ""), None))[0]:
            latest[ev["edge_id"]] = (key, ev["type"])
    return {eid for eid, (_, kind) in latest.items() if kind == "close"}


def simulate_trip(graph, origin, destination, events, strategy, replan_route, weight, horizon_s=7200.0, risk_of=None):
    """1 台（1 人）の移動。戻り値：{"reached", "time_s", "traveled_m", "wait_s", "replans", "risk", "violations", "path", "status"}

    - 辺に入る直前に、その辺が**実際に**閉塞しているかを確かめる（閉塞した道路は通らない。違反の数は常に 0 のはず）。
      閉塞に当たったら、その場で閉塞を知る（局所的な観測。known_time = その時刻のイベントとして加える）。
    - 移動した時間・距離は再計画でリセットしない。経路が見つからなければ、次の情報が届くまで待つ（horizon_s まで）。
    - "fixed" は閉塞に当たったら止まる（失敗）。"replan" は情報が届くたびに再計画する。
      "oracle" は最初から**すべての**イベント（未来の閉塞を含む）を知っている計画で、実際には使えない（上限の目安）。
    """
    risk_of = risk_of or (lambda e: e.get("risk", 0.0))
    t, node, traveled, wait, replans, risk, violations = 0.0, origin, 0.0, 0.0, 0, 0.0, 0
    observed = []                                                  # その場で見た閉塞（局所的な観測）
    taken = []
    if strategy == "oracle":
        visible = [dict(ev, known_time=0.0, event_id="o" + ev["event_id"]) for ev in events if ev["type"] == "close"]
        path = replan_route(graph, {"node": node, "time": 0.0}, destination, visible, weight)
    elif strategy in ("fixed", "replan"):
        path = replan_route(graph, {"node": node, "time": 0.0}, destination, events, weight)
    else:
        raise ValueError("strategy は 'fixed'・'replan'・'oracle'")
    last_known = 0.0
    while node != destination:
        if t > horizon_s:
            return _result(False, t, traveled, wait, replans, risk, violations, taken, "時間切れ")
        if path is None or not path:
            if strategy == "fixed":
                return _result(False, t, traveled, wait, replans, risk, violations, taken, "経路なし")
            nxt = [ev["known_time"] for ev in events if ev["known_time"] > t]
            if not nxt:
                return _result(False, t, traveled, wait, replans, risk, violations, taken, "経路なし")
            dt = min(nxt) - t
            wait += dt
            t += dt
            path = replan_route(graph, {"node": node, "time": t}, destination, events + observed, weight)
            replans += 1
            continue
        eid = path[0]
        e = graph["edges"][eid]
        if e["from"] != node:
            raise ValueError("経路が現在地から始まっていません（replan_route の結果を確かめる）")
        if eid in _closed_at(events, t):                          # その場で閉塞を見つけた
            if strategy == "fixed":
                return _result(False, t, traveled, wait, replans, risk, violations, taken, "閉塞で停止")
            observed.append({"event_id": f"obs{len(observed):04d}", "event_time": t, "known_time": t, "type": "close",
                             "edge_id": eid, "source_type": "observed"})
            path = replan_route(graph, {"node": node, "time": t}, destination, events + observed, weight)
            replans += 1
            continue
        if eid in _closed_at(events, t):
            violations += 1
        t += e["time_s"]
        traveled += e["length_m"]
        risk += risk_of(e)
        taken.append(eid)
        node = e["to"]
        path = path[1:]
        if strategy == "replan" and node != destination:
            new_info = [ev for ev in events if last_known < ev["known_time"] <= t]
            if new_info:
                path = replan_route(graph, {"node": node, "time": t}, destination, events + observed, weight)
                replans += 1
        last_known = t
    return _result(True, t, traveled, wait, replans, risk, violations, taken, "到着")


def _result(reached, t, traveled, wait, replans, risk, violations, taken, status):
    return {"reached": reached, "time_s": t, "traveled_m": traveled, "wait_s": wait, "replans": replans, "risk": risk,
            "violations": violations, "path": taken, "status": status}


def check_violations(graph, path, forbidden):
    """経路の中の、通ってはいけない辺の数（正しい実装では 0）"""
    return sum(1 for eid in path or () if eid in set(forbidden))


__all__ = ["random_closures", "regional_closures", "major_road_closures", "bridge_closures", "closures_to_events", "scale_edge_time",
           "sample_od_pairs", "simulate_trip", "check_violations", "disastergraph"]
