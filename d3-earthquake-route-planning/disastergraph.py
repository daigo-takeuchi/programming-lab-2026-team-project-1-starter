"""D3：交通ネットワークの共通の表し方（【教員提供コード】このファイルは編集しなくてよい）

■ グラフ（すべての課題・実験で共通。**有向**グラフ）
  graph = {
    "nodes": {ノードID: {"x_m", "y_m", "lat", "lon", "name", ...}},
    "edges": {辺ID: {"edge_id", "from", "to", "length_m", "time_s", "modes", "risk", "road_type", "name", ...}},
    "out":   {ノードID: [そのノードから出る辺ID, ...]},
  }
  - 一方通行の道路は片方向の辺だけ。両方向に通れる道路は、向きごとに別の辺（別の辺ID）。
  - 同じ 2 つのノードの間に複数の辺（**並列辺**）があってもよい。経路は「辺ID のリスト」で表すので、どの辺を通ったかが分かる。
  - modes：その辺を通れる移動手段（"walk" 徒歩、"car" 一般車両、"emergency" 緊急自動車、
           "disaster_response" 災害応急対策車両（標章を掲示した車両など）、"rail" 鉄道）。**交通規制の前**の状態。
  - time_s：その移動手段の推定所要時間 [s]（速度の仮定から計算。実測ではない）。risk：リスクスコア（確率ではない。Synthetic）。
  - 道路が立体交差していても、OpenStreetMap で同じノードを共有していない限り、つながっていない（平面上の交差を接続とみなさない）。

■ 主な関数
  make_graph(nodes, edges)              : nodes・edges の辞書から graph を作る（edges を変えない。"out" を作り直す）
  path_nodes(graph, path)               : 辺ID のリスト → 通るノードのリスト
  path_problems(graph, path, source, target, forbidden=()) : 経路の問題点（つながっていない・存在しない辺・禁止された辺）
  graph_stats(graph)                    : ノード数・辺数・移動手段ごとの辺数
  haversine_m(lat1, lon1, lat2, lon2)   : 緯度経度の 2 点の大円距離 [m]（緯度経度の差をそのまま m にしない）
  local_xy_m(lat, lon, lat0, lon0)      : 基準点のまわりの局所的な平面座標 [m]（狭い範囲の近似。描画用）

このファイルには、学生が実装する探索（BFS・Dijkstra 法）・閉塞・規制・再計画の処理は書いていない。
"""

import math

EARTH_R = 6_371_008.8   # 平均地球半径 [m]
MODES = ("walk", "car", "emergency", "disaster_response", "rail")


def make_graph(nodes, edges):
    """graph を作る。edges の各辺に "edge_id" を入れ、"out"（出る辺の ID、ID の順）を作る。引数の辞書は変えない"""
    nodes = {k: dict(v) for k, v in nodes.items()}
    new_edges, out = {}, {k: [] for k in nodes}
    for eid in sorted(edges):
        e = dict(edges[eid])
        e["edge_id"] = eid
        if e["from"] not in nodes or e["to"] not in nodes:
            raise ValueError(f"辺 {eid} の端のノードがありません")
        new_edges[eid] = e
        out[e["from"]].append(eid)
    return {"nodes": nodes, "edges": new_edges, "out": out}


def path_nodes(graph, path, source=None):
    """辺ID のリスト → ノードのリスト（path が空なら [source]、None なら None）"""
    if path is None:
        return None
    if not path:
        return [] if source is None else [source]
    return [graph["edges"][path[0]]["from"]] + [graph["edges"][e]["to"] for e in path]


def path_problems(graph, path, source, target, forbidden=()):
    """経路（辺ID のリスト）の問題点のリスト（なければ []）。forbidden は通ってはいけない辺ID の集合"""
    if path is None:
        return ["経路がありません（None）"]
    if not path:
        return [] if source == target else ["空の経路ですが、出発地と目的地が違います"]
    problems = []
    unknown = [e for e in path if e not in graph["edges"]]
    if unknown:
        return [f"存在しない辺（閉塞・規制で除かれた辺など）: {unknown[:3]}"]
    if graph["edges"][path[0]]["from"] != source or graph["edges"][path[-1]]["to"] != target:
        problems.append("経路の始点・終点が出発地・目的地と違います")
    gaps = [(a, b) for a, b in zip(path, path[1:]) if graph["edges"][a]["to"] != graph["edges"][b]["from"]]
    if gaps:
        problems.append(f"つながっていない辺があります: {gaps[:2]}")
    bad = [e for e in path if e in set(forbidden)]
    if bad:
        problems.append(f"通ってはいけない辺（閉塞・規制）を通っています: {bad[:3]}")
    return problems


def graph_stats(graph):
    by_mode = {m: sum(1 for e in graph["edges"].values() if m in e["modes"]) for m in MODES}
    return {"nodes": len(graph["nodes"]), "edges": len(graph["edges"]),
            "edges_by_mode": {m: n for m, n in by_mode.items() if n},
            "total_length_km": round(sum(e["length_m"] for e in graph["edges"].values()) / 1000, 1)}


def haversine_m(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_R * math.asin(math.sqrt(a))


def local_xy_m(lat, lon, lat0, lon0):
    """基準点 (lat0, lon0) のまわりの平面座標 [m]（正距円筒図法の近似。数 km〜数十 km の範囲の描画・直線距離の下限に使う）"""
    x = math.radians(lon - lon0) * EARTH_R * math.cos(math.radians(lat0))
    y = math.radians(lat - lat0) * EARTH_R
    return x, y


def nearest_node(graph, lat, lon, zone=None):
    """緯度経度に最も近いノード（Haversine）。zone を指定すると、その zone のノードだけから選ぶ"""
    cands = [n for n, d in graph["nodes"].items() if d.get("lat") is not None and (zone is None or d.get("zone") == zone)]
    if not cands:
        raise ValueError("候補のノードがありません")
    return min(cands, key=lambda n: (haversine_m(lat, lon, graph["nodes"][n]["lat"], graph["nodes"][n]["lon"]), n))
