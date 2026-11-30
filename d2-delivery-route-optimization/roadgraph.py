"""D2：道路・通路のグラフ（【教員提供コード】このファイルは編集しなくてよい）

■ グラフの表し方（学生の dijkstra と共通）
  graph = {ノード: [(隣のノード, 重み), ...]}  … **有向**グラフ（一方通行は片方向の辺だけ）。重みは 0 以上
  coords = {ノード: (x, y)}                    … 描画・直線距離用の平面座標

■ 主な関数
  load_nihonbashi(weight="length")    : 東京都中央区 日本橋周辺の実道路（OpenStreetMap、ODbL）。
                                         weight="length"（m）または "time"（秒、道路種別ごとの速度の**仮定**、時間帯 band を指定）
  nihonbashi_metadata()                : 出典・取得日・加工方法・件数
  haversine_m(lat1, lon1, lat2, lon2)  : 緯度経度の 2 点の間の大円距離（m）。緯度経度の差をそのまま m にしない
  ignore_oneway(graph)                 : 一方通行を無視した比較用のグラフ（**実際には通れない**経路を含む。比較実験専用）
  make_grid_city(rows, cols, block_km, seed, closed_share, oneway_share) : Synthetic な碁盤目の街（通行止め・一方通行あり）
  grid_to_graph(grid, cell_m=0.5)      : 文字のグリッド（# は壁）を 4 方向に移動するグラフにする（レストランの通路など）
  find_cells(grid, ch)                 : グリッドの中の文字 ch の位置

このファイルには、学生が実装する最短経路（Dijkstra・A*）の処理は書いていない。
"""

import csv
import json
import math
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data" / "real" / "japan"
EARTH_R = 6_371_008.8   # 平均地球半径 [m]

# 道路種別ごとの速度 [km/h] と時間帯ごとの係数：**教育用の仮定**（実測の交通データではない）
SPEED_KMH = {"trunk": 30, "trunk_link": 25, "primary": 25, "primary_link": 20, "secondary": 22, "secondary_link": 20,
             "tertiary": 20, "tertiary_link": 18, "unclassified": 15, "residential": 15, "living_street": 10,
             "service": 10, "service_alley": 8}
CONGESTION = {"night": {"trunk": 1.0, "primary": 1.0, "other": 1.0},
              "daytime": {"trunk": 0.7, "primary": 0.75, "other": 0.9},
              "rush": {"trunk": 0.45, "primary": 0.5, "other": 0.8}}
BANDS = tuple(CONGESTION)


def haversine_m(lat1, lon1, lat2, lon2):
    """緯度経度（度）の 2 点の間の大円距離 [m]（地球を半径 6,371 km の球とみなす近似）"""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_R * math.asin(math.sqrt(a))


def _read_csv(name):
    with open(DATA_DIR / name, encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def nihonbashi_metadata():
    return json.loads((DATA_DIR / "nihonbashi_metadata.json").read_text(encoding="utf-8"))


def _edge_seconds(row, band):
    hw = row["highway"]
    base = SPEED_KMH.get(hw, 15)
    group = "trunk" if hw.startswith("trunk") else "primary" if hw.startswith("primary") else "other"
    speed = base * CONGESTION[band][group]
    return float(row["length_m"]) / (speed * 1000 / 3600)


def load_nihonbashi(weight="length", band="night"):
    """日本橋周辺の車道のグラフ → {"graph", "coords", "latlon", "edges", "nodes"}

    weight="length" : 辺の重み = 道路の長さ [m]（OpenStreetMap の形状から Haversine で計算）
    weight="time"   : 辺の重み = 走行時間 [s] = 長さ ÷（道路種別の速度 × 時間帯 band の係数）。速度と係数は**仮定**
    ノードは OpenStreetMap のノード ID（整数）。coords は局所的な平面座標 [m]（描画用）。
    """
    if weight not in ("length", "time"):
        raise ValueError("weight は 'length' か 'time'")
    if band not in CONGESTION:
        raise ValueError(f"band は {BANDS} のどれか")
    nodes, edges = _read_csv("nihonbashi_nodes.csv"), _read_csv("nihonbashi_edges.csv")
    graph = {int(n["node_id"]): [] for n in nodes}
    for e in edges:
        w = float(e["length_m"]) if weight == "length" else _edge_seconds(e, band)
        graph[int(e["from"])].append((int(e["to"]), w))
    coords = {int(n["node_id"]): (float(n["x_m"]), float(n["y_m"])) for n in nodes}
    latlon = {int(n["node_id"]): (float(n["lat"]), float(n["lon"])) for n in nodes}
    return {"graph": graph, "coords": coords, "latlon": latlon, "edges": edges, "nodes": nodes,
            "weight": weight, "band": band}


def ignore_oneway(graph):
    """一方通行を無視した比較用のグラフ（逆向きの辺を同じ重みで足す）。**実際には通れない経路**を含むので、比較実験だけに使う"""
    out = {u: list(nbrs) for u, nbrs in graph.items()}
    have = {(u, v) for u, nbrs in graph.items() for v, _ in nbrs}
    for u, nbrs in graph.items():
        for v, w in nbrs:
            if (v, u) not in have:
                out.setdefault(v, []).append((u, w))
                have.add((v, u))
    return out


def make_grid_city(rows=8, cols=8, block_km=0.25, seed=0, closed_share=0.1, oneway_share=0.2):
    """Synthetic な碁盤目の街（**架空**。実在の道路ではない）→ {"graph", "coords", "closed", "oneway"}

    ノード (r, c) は交差点（座標は km）。隣の交差点との道路の長さは block_km。
    closed_share の割合の道路は通行止め（辺なし）、oneway_share の割合は一方通行（片方向だけ）。
    通行止めの結果、到達できない交差点ができることもある（Dijkstra の到達不能の練習になる）。
    """
    rng = random.Random(f"grid-city-{seed}")
    graph = {(r, c): [] for r in range(rows) for c in range(cols)}
    coords = {(r, c): (c * block_km, r * block_km) for r in range(rows) for c in range(cols)}
    closed, oneway = [], []
    for r in range(rows):
        for c in range(cols):
            for dr, dc in ((0, 1), (1, 0)):
                v = (r + dr, c + dc)
                if v not in graph:
                    continue
                x = rng.random()
                if x < closed_share:
                    closed.append(((r, c), v))
                elif x < closed_share + oneway_share:
                    a, b = ((r, c), v) if rng.random() < 0.5 else (v, (r, c))
                    graph[a].append((b, block_km))
                    oneway.append((a, b))
                else:
                    graph[(r, c)].append((v, block_km))
                    graph[v].append(((r, c), block_km))
    return {"graph": graph, "coords": coords, "closed": closed, "oneway": oneway}


def find_cells(grid, ch):
    """grid の中で文字 ch がある (行, 列) のリスト（上から、左から）"""
    return [(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == ch]


def grid_to_graph(grid, cell_m=0.5, blocked=()):
    """文字のグリッド → {"graph", "coords"}。# と blocked のマスは通れない。上下左右に 1 マス cell_m [m] で移動できる"""
    blocked = set(blocked)
    free = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x != "#" and (r, c) not in blocked}
    graph = {u: [] for u in sorted(free)}
    for (r, c) in graph:
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            v = (r + dr, c + dc)
            if v in free:
                graph[(r, c)].append((v, cell_m))
    coords = {(r, c): (c * cell_m, -r * cell_m) for (r, c) in graph}
    return {"graph": graph, "coords": coords}
