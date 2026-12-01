"""D3：データの読み込みと Synthetic data の生成（【教員提供コード】このファイルは編集しなくてよい）

■ データの区分（data/README.md・data/dataset_sources.md）
  Real network（実在の交通網）   : 東京都区部の主要道路・両国周辺の詳細な道路（OpenStreetMap）、鉄道（国土数値情報 N02）
  Official regulatory（公式規制）: 警視庁「大震災発生時の交通規制」を出典として、教材の作成者が作った**構造化ルール表**
  Hybrid                         : 実在の道路網 ＋ 教育用の閉塞・リスク・需要
  Synthetic                      : Tiny・Small のグラフ、閉塞、リスク（ハザード）、施設の容量、需要
  **過去の災害の観測データ（Historical）は含まれていない**（機械判読できて再配布できるものが見つからなかった）

■ 主な関数
  load_tiny(name) / TINY_NAMES               : 手で確かめられる小さなグラフと期待値
  make_small_city(rows, cols, seed)          : Synthetic な街（川と橋・幹線道路・一方通行。100〜1,000 ノード）
  load_tokyo_roads(profile)                  : 東京都区部の主要道路（profile="drive"：車両、"walk"：徒歩）
  load_detail_roads(profile)                 : 両国周辺（隅田川の両岸）の詳細な道路
  load_detail_facilities()                   : 両国周辺の OpenStreetMap の避難場所・公園（**公式の指定・開設を保証しない**）
  load_rail()                                : 東京都区部の鉄道（駅・駅の間のリンク・乗換）
  SPEED_KMH・WALK_MPS                        : 速度の仮定（実測ではない）

速度・所要時間・リスクはすべて**教育用の仮定**から計算した推定値。
このファイルには、学生が実装する探索・閉塞・規制・再計画の処理は書いていない。
"""

import csv
import json
import math
import random
from pathlib import Path

import disastergraph

DATA_DIR = Path(__file__).resolve().parent / "data"
TINY_FILE = DATA_DIR / "tiny" / "tiny_graphs.json"
HAZARD_FILE = DATA_DIR / "scenarios" / "synthetic_hazard.json"
VEHICLES = ["car", "emergency", "disaster_response"]
# 道路種別ごとの平常時の速度 [km/h]（教育用の仮定。実測の速度ではない）
SPEED_KMH = {"trunk": 30, "trunk_link": 25, "primary": 25, "primary_link": 20, "secondary": 22, "secondary_link": 20,
             "tertiary": 20, "tertiary_link": 18, "unclassified": 15, "residential": 15, "living_street": 10, "service": 10,
             "road": 20}
WALK_MPS = 1.2          # 徒歩の速さ [m/s]（約 4.3 km/h。災害時の混雑は考えない、という仮定）


def _read_csv(path):
    with open(path, encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


# ---------------------------------------------------------------------------
# Tiny・Small（Synthetic）
# ---------------------------------------------------------------------------
def _tiny_all():
    return json.loads(TINY_FILE.read_text(encoding="utf-8"))["graphs"]


TINY_NAMES = tuple(sorted(_tiny_all()))


def load_tiny(name):
    """Tiny のグラフ → {"graph", "note", "expected", ...}（rules・events・inside があるものも）"""
    data = _tiny_all()
    if name not in data:
        raise KeyError(f"Tiny のグラフ {name!r} はありません（{', '.join(sorted(data))}）")
    d = data[name]
    out = {k: v for k, v in d.items() if k not in ("nodes", "edges")}
    out["graph"] = disastergraph.make_graph(d["nodes"], d["edges"])
    return out


def make_small_city(rows=20, cols=20, seed=0, block_m=200.0, oneway_share=0.15):
    """Synthetic な街（**架空**）。碁盤目の道路、南北に流れる川（橋は数本だけ）、幹線道路（5 本ごと）、一方通行

    ノード ID は "r{行}c{列}"。川は列 cols//2 と cols//2+1 の間。橋のある行だけ東西につながる。
    辺の属性：road_type（"primary"・"residential"）、bridge、risk（中心からの距離による Synthetic なリスク）。
    """
    rng = random.Random(f"small-{seed}")
    nodes = {f"r{r}c{c}": {"x_m": c * block_m, "y_m": r * block_m, "lat": None, "lon": None, "name": f"r{r}c{c}"}
             for r in range(rows) for c in range(cols)}
    river = cols // 2
    bridges = {r for r in range(rows) if r % 5 == 2}
    edges, k = {}, 0
    cx, cy = (cols - 1) * block_m * 0.35, (rows - 1) * block_m * 0.6
    for r in range(rows):
        for c in range(cols):
            for dr, dc in ((0, 1), (1, 0)):
                r2, c2 = r + dr, c + dc
                if r2 >= rows or c2 >= cols:
                    continue
                crossing = dc == 1 and c == river
                if crossing and r not in bridges:
                    continue
                major = (dr == 0 and r % 5 == 2) or (dc == 0 and c % 5 == 2)
                rt = "primary" if major else "residential"
                speed = disasterdata_speed(rt)
                length = block_m * rng.uniform(0.95, 1.05)
                mx, my = (c + c2) / 2 * block_m, (r + r2) / 2 * block_m
                hazard = math.exp(-((mx - cx) ** 2 + (my - cy) ** 2) / (2 * (block_m * 4) ** 2))
                one = rt == "residential" and rng.random() < oneway_share
                dirs = [(f"r{r}c{c}", f"r{r2}c{c2}")] if one else [(f"r{r}c{c}", f"r{r2}c{c2}"), (f"r{r2}c{c2}", f"r{r}c{c}")]
                if one and rng.random() < 0.5:
                    dirs = [(f"r{r2}c{c2}", f"r{r}c{c}")]
                for u, v in dirs:
                    k += 1
                    edges[f"s{k:05d}"] = {"from": u, "to": v, "length_m": round(length, 1), "time_s": round(length / (speed / 3.6), 1),
                                          "modes": ["walk"] + VEHICLES, "road_type": rt, "name": f"{'橋' if crossing else rt}",
                                          "bridge": crossing, "oneway": one,
                                          "risk": round((0.2 + 2.0 * hazard) * length / 100, 3)}
    return disastergraph.make_graph(nodes, edges)


def disasterdata_speed(road_type):
    return SPEED_KMH.get(road_type, 15)


# ---------------------------------------------------------------------------
# 実在の道路網（OpenStreetMap）
# ---------------------------------------------------------------------------
def _hazard():
    return json.loads(HAZARD_FILE.read_text(encoding="utf-8"))


def _hazard_at(x, y, hz):
    h = hz["background"]
    for s in hz["hotspots"]:
        h += s["intensity"] * math.exp(-((x - s["x_m"]) ** 2 + (y - s["y_m"]) ** 2) / (2 * s["sigma_m"] ** 2))
    return h


def _road_graph(prefix, profile, respect_foot=True):
    if profile not in ("drive", "walk"):
        raise ValueError("profile は 'drive' か 'walk'")
    nodes_rows = _read_csv(DATA_DIR / "real" / f"{prefix}_nodes.csv")
    edge_rows = _read_csv(DATA_DIR / "real" / f"{prefix}_edges.csv")
    hz = _hazard()
    nodes = {r["node_id"]: {"lat": float(r["lat"]), "lon": float(r["lon"]), "x_m": float(r["x_m"]), "y_m": float(r["y_m"]),
                            "name": r.get("name", ""), "zone": r.get("zone", "")} for r in nodes_rows}
    edges = {}
    for r in edge_rows:
        length = float(r["length_m"])
        a, b = nodes[r["from"]], nodes[r["to"]]
        risk = round(_hazard_at((a["x_m"] + b["x_m"]) / 2, (a["y_m"] + b["y_m"]) / 2, hz) * length / 100, 4)
        base = {"length_m": length, "road_type": r["road_type"], "name": r["name"], "ref": r["ref"],
                "bridge": r["bridge"] == "True", "oneway": r["oneway"] == "True", "osm_way_id": r["osm_way_id"], "risk": risk}
        if profile == "drive":
            if r["motor"] != "True":
                continue
            edges[r["edge_id"]] = dict(base, **{"from": r["from"], "to": r["to"], "modes": list(VEHICLES),
                                                "time_s": round(length / (disasterdata_speed(r["road_type"]) / 3.6), 2)})
        else:
            if respect_foot and r["foot"] != "True":
                continue
            walk = dict(base, modes=["walk"], time_s=round(length / WALK_MPS, 2))
            edges[r["edge_id"]] = dict(walk, **{"from": r["from"], "to": r["to"]})
            if r["oneway"] == "True":                      # 一方通行は車両の規制。歩行者は逆向きにも歩ける
                edges[r["edge_id"] + "w"] = dict(walk, **{"from": r["to"], "to": r["from"]})
    g = disastergraph.make_graph(nodes, edges)
    g["meta"] = json.loads((DATA_DIR / "real" / f"{prefix}_metadata.json").read_text(encoding="utf-8"))
    return g


def load_tokyo_roads(profile="drive"):
    """東京都区部の主要道路（OSM の trunk・primary と link。高速道路・首都高は含まない）

    profile="walk" では、**歩道が並行していると仮定して**すべての辺を徒歩で通れるとする（OSM では幹線道路の歩道が別の線として
    描かれ、車道に foot=no が付いていることが多いが、主要道路網には歩道の線を含めていないため。仮定）。一方通行の逆向きも歩ける。
    """
    return _road_graph("tokyo_major_roads", profile, respect_foot=False)


def load_detail_roads(profile="walk"):
    """両国周辺（墨田区・中央区・江東区の隅田川の両岸）の詳細な道路（OSM の車道・歩道など）"""
    return _road_graph("ryogoku_detail_roads", profile)


def load_detail_facilities():
    """両国周辺の OpenStreetMap の施設（emergency=assembly_point・公園）。**公式の指定・開設・容量を保証しない**

    戻り値：[{"facility_id", "kind", "name", "node_id"（最も近い道路のノード）, "snap_m", "lat", "lon"}]
    """
    return [dict(r, snap_m=float(r["snap_m"]), lat=float(r["lat"]), lon=float(r["lon"]))
            for r in _read_csv(DATA_DIR / "real" / "ryogoku_detail_facilities.csv")]


# ---------------------------------------------------------------------------
# 鉄道（国土数値情報 N02）
# ---------------------------------------------------------------------------
RAIL_KMH = 35.0           # 駅の間の平均速度 [km/h]（加速・減速を含む、という仮定。時刻表ではない）
DWELL_S = 30.0            # 停車時間 [s]（仮定）
TRANSFER_S = 300.0        # 同じグループコードの駅の間の乗換時間 [s]（仮定）


def load_rail(with_access=True):
    """鉄道のグラフ（駅 = ノード "st_{駅コード}"、駅の間 = 鉄道の辺（両方向）、乗換 = 徒歩の辺）

    with_access=True なら、各駅を最も近い主要道路のノード（徒歩のグラフ）と徒歩の辺でつなぎ、
    主要道路の徒歩のグラフと合わせた**複合交通グラフ**を返す（駅と道路の間の徒歩の距離は直線距離 × 1.3、という仮定）。
    辺の "kind"：rail・transfer・access・walk。鉄道の辺は "line"（事業者:路線名）を持つ。
    """
    st = _read_csv(DATA_DIR / "real" / "tokyo_rail_stations.csv")
    links = _read_csv(DATA_DIR / "real" / "tokyo_rail_links.csv")
    nodes = {f"st_{r['station_code']}": {"lat": float(r["lat"]), "lon": float(r["lon"]), "x_m": float(r["x_m"]), "y_m": float(r["y_m"]),
                                         "name": r["name"], "line": f"{r['operator']}:{r['line']}", "group": r["group_code"]} for r in st}
    edges = {}
    for i, l in enumerate(links):
        length = float(l["length_m"])
        line = f"{l['operator']}:{l['line']}"
        for j, (u, v) in enumerate([(l["from"], l["to"]), (l["to"], l["from"])]):
            edges[f"rl{i:04d}{'ab'[j]}"] = {"from": f"st_{u}", "to": f"st_{v}", "length_m": length, "modes": ["rail"], "kind": "rail",
                                            "line": line, "name": line, "road_type": "rail", "bridge": False, "risk": 0.0,
                                            "time_s": round(length / (RAIL_KMH / 3.6) + DWELL_S, 1)}
    by_group = {}
    for r in st:
        by_group.setdefault(r["group_code"], []).append(f"st_{r['station_code']}")
    k = 0
    for grp, members in sorted(by_group.items()):
        for a in members:
            for b in members:
                if a != b:
                    k += 1
                    d = disastergraph.haversine_m(nodes[a]["lat"], nodes[a]["lon"], nodes[b]["lat"], nodes[b]["lon"])
                    edges[f"tr{k:05d}"] = {"from": a, "to": b, "length_m": round(d, 1), "modes": ["walk"], "kind": "transfer",
                                           "name": "乗換", "road_type": "transfer", "bridge": False, "risk": 0.0, "time_s": TRANSFER_S}
    if not with_access:
        return disastergraph.make_graph(nodes, edges)
    roads = load_tokyo_roads("walk")
    for eid, e in roads["edges"].items():
        edges[eid] = dict(e, kind="walk")
    rn = roads["nodes"]
    nodes.update(rn)
    keys = sorted(rn)
    for s in [n for n in list(nodes) if n.startswith("st_")]:
        a = nodes[s]
        best = min(keys, key=lambda n: (rn[n]["x_m"] - a["x_m"]) ** 2 + (rn[n]["y_m"] - a["y_m"]) ** 2)
        d = disastergraph.haversine_m(a["lat"], a["lon"], rn[best]["lat"], rn[best]["lon"]) * 1.3
        for j, (u, v) in enumerate([(s, best), (best, s)]):
            edges[f"ac_{s}_{j}"] = {"from": u, "to": v, "length_m": round(d, 1), "modes": ["walk"], "kind": "access", "name": "駅と道路の間",
                                    "road_type": "access", "bridge": False, "risk": 0.0, "time_s": round(d / WALK_MPS + 60, 1)}
    g = disastergraph.make_graph(nodes, edges)
    g["meta"] = json.loads((DATA_DIR / "real" / "tokyo_rail_metadata.json").read_text(encoding="utf-8"))
    return g


def station_nodes(graph, name):
    """駅名 → その名前の駅のノード（路線ごとに別のノード）"""
    return sorted(n for n, d in graph["nodes"].items() if n.startswith("st_") and d.get("name") == name)
