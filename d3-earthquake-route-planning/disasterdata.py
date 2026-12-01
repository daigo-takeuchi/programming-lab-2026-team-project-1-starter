"""D3：データの読み込みと Synthetic data の生成（【教員提供コード】このファイルは編集しなくてよい）

■ データの区分（data/README.md・data/dataset_sources.md）
  Real network（実在の交通網）   : 東京都区部の主要道路・東京湾岸詳細道路ネットワーク（OpenStreetMap）、鉄道（国土数値情報 N02）
  Official regulatory（公式規制）: 警視庁「大震災発生時の交通規制」を出典として、教材の作成者が作った**構造化ルール表**
  Hybrid                         : 実在の道路網 ＋ 教育用の閉塞・リスク・需要
  Synthetic                      : Tiny・Small のグラフ、閉塞、リスク（ハザード）、施設の容量、需要
  **過去の災害の観測データ（Historical）は含まれていない**（機械判読できて再配布できるものが見つからなかった）

■ 主な関数
  load_tiny(name) / TINY_NAMES               : 手で確かめられる小さなグラフと期待値
  make_small_city(rows, cols, seed)          : Synthetic な街（川と橋・幹線道路・一方通行。100〜1,000 ノード）
  make_scaling_graph(n, seed, structure)     : 規模の比較用の Synthetic な道路網（碁盤目・ランダム、約 n ノード）
  load_tokyo_roads(profile)                  : 東京都区部の主要道路（profile="drive"：車両、"walk"：徒歩）
  load_waterfront_roads(profile, walk_model) : 東京湾岸詳細道路ネットワーク（江東区湾岸部・中央区南部。橋・運河・細街路を含む）。
                                               徒歩は Strict Pedestrian Network と Proxy Sidewalk Network（仮想歩道辺）の 2 種類
  load_waterfront_proxy_sidewalks()          : 仮想歩道辺の判定の記録（根拠・信頼度・採用しなかった理由）
  walk_edges_for(graph, road_edge_ids)       : 車道の閉塞 → 徒歩のグラフで閉塞する辺（逆向き・仮想歩道辺を含む）
  load_waterfront_bridges()                  : 東京湾岸の橋（同じ橋の短い辺をまとめたもの。名前は OSM のタグから）
  load_waterfront_places()                   : 東京湾岸の地域の代表地点（東雲・豊洲・…・銀座。研究のための代表地点）
  load_waterfront_facilities()               : 東京湾岸の OpenStreetMap の公園（**教育用の仮想的な避難先の候補。公式の指定・開設を保証しない**）
  load_rail(network, walk_model)             : 鉄道（駅・駅の間のリンク・乗換）と徒歩の複合交通グラフ（東京都区部の主要道路／東京湾岸）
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


def make_scaling_graph(n, seed=0, structure="grid", degree=4, oneway_share=0.15, spacing_m=200.0):
    """規模の比較用の Synthetic な道路網（**架空**。約 n ノード）。同じ引数なら同じグラフ

    structure="grid"   : 碁盤目（一辺 round(√n)）。隣どうしを結ぶ
    structure="random" : 正方形の中にランダムに置いた点を、近い degree 個の点と結ぶ（疎・密を degree で変える）
    道路の長さは点の間の距離 × 1.0〜1.3、速度は 15〜40 km/h のランダム（重みにばらつきを持たせる）。oneway_share の割合は一方通行。
    辺の属性は実道路と同じ（length_m・time_s・modes・risk・road_type・name・bridge）。緯度経度は持たない（x_m・y_m だけ）。
    """
    rng = random.Random(f"scale-{structure}-{n}-{seed}-{degree}")
    if structure == "grid":
        side = max(2, round(math.sqrt(n)))
        pts = {f"g{r}_{c}": (c * spacing_m, r * spacing_m) for r in range(side) for c in range(side)}
        pairs = [(f"g{r}_{c}", f"g{r + dr}_{c + dc}") for r in range(side) for c in range(side) for dr, dc in ((0, 1), (1, 0))
                 if r + dr < side and c + dc < side]
    elif structure == "random":
        size = spacing_m * math.sqrt(n)
        pts = {f"v{i}": (rng.uniform(0, size), rng.uniform(0, size)) for i in range(n)}
        keys = sorted(pts)
        pairs = set()
        for a in keys:
            near = sorted((math.dist(pts[a], pts[b]), b) for b in keys if b != a)[:degree]
            pairs.update(tuple(sorted((a, b))) for _, b in near)
        pairs = sorted(pairs)
    else:
        raise ValueError("structure は 'grid' か 'random'")
    nodes = {k: {"x_m": x, "y_m": y, "lat": None, "lon": None, "name": k} for k, (x, y) in pts.items()}
    edges, k = {}, 0
    for a, b in pairs:
        length = math.dist(pts[a], pts[b]) * rng.uniform(1.0, 1.3)
        speed = rng.uniform(15, 40) / 3.6
        dirs = [(a, b), (b, a)]
        if rng.random() < oneway_share:
            dirs = [dirs[rng.randrange(2)]]
        for u, v in dirs:
            k += 1
            edges[f"s{k:05d}"] = {"from": u, "to": v, "length_m": round(length, 1), "time_s": round(length / speed, 1), "modes": ["walk"] + VEHICLES,
                                  "road_type": "synthetic", "name": "", "bridge": False, "risk": round(rng.uniform(0, 2) * length / 100, 3)}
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


FOOT_ALLOWED = ("yes", "designated", "permissive", "official")
FOOT_DENIED = ("no", "private", "use_sidepath")


def waterfront_strict_walkable(row):
    """東京湾岸の Strict Pedestrian Network の判定（OSM のタグだけから。不明なときは保守的に「歩けない」）

    foot=yes・designated・permissive・official → 歩ける（交通手段ごとの指定は access より優先）
    foot=no・private・use_sidepath → 歩けない（foot=no の車道を徒歩の辺にしない）
    access=no・private（foot の指定なし）→ 歩けない
    道路トンネル（foot の指定なし）→ 歩けない（歩行者が通れるかをタグで確かめられないため）
    それ以外（foot の指定なし）→ 歩ける
    """
    foot = row.get("foot_tag", "")
    if foot in FOOT_ALLOWED:
        return True
    if foot in FOOT_DENIED:
        return False
    if row.get("access", "") in ("no", "private"):
        return False
    if row.get("tunnel") == "True":
        return False
    return True


def _road_graph(prefix, profile, respect_foot=True, foot_column="foot", walk_rule=None):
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
        for extra in ("bridge_id", "layer", "maxspeed", "foot_tag"):           # 東京湾岸のデータだけにある列
            if extra in r:
                base[extra] = r[extra]
        if "tunnel" in r:
            base["tunnel"] = r["tunnel"] == "True"
        if profile == "drive":
            if r["motor"] != "True":
                continue
            edges[r["edge_id"]] = dict(base, **{"from": r["from"], "to": r["to"], "modes": list(VEHICLES),
                                                "time_s": round(length / (disasterdata_speed(r["road_type"]) / 3.6), 2)})
        else:
            if walk_rule is not None:
                if not walk_rule(r):
                    continue
            elif respect_foot and r[foot_column] != "True":
                continue
            walk = dict(base, modes=["walk"], time_s=round(length / WALK_MPS, 2), walk_kind="road")
            edges[r["edge_id"]] = dict(walk, **{"from": r["from"], "to": r["to"]})
            if r["oneway"] == "True":                      # 一方通行は車両の規制。歩行者は逆向きにも歩ける
                edges[r["edge_id"] + "w"] = dict(walk, **{"from": r["to"], "to": r["from"]})
    g = disastergraph.make_graph(nodes, edges)
    g["meta"] = json.loads((DATA_DIR / "real" / f"{prefix}_metadata.json").read_text(encoding="utf-8"))
    return g


def load_tokyo_roads(profile="drive"):
    """東京都区部の主要道路（OSM の trunk・primary と link。高速道路・首都高は含まない）

    profile="walk" は **Strict**（2026-12-01 の改訂）：OSM で歩けない車道（foot=no、access=no / private）を徒歩の辺にしない。
    幹線道路の歩道は OSM で別の線として描かれることが多いが、主要道路網には歩道・生活道路の線を含めていないので、
    **徒歩の経路は現実より大きく遠回り・到達できないことがある**（モデルの制約。徒歩の詳しい分析は東京湾岸のネットワークで行う）。
    道路トンネルの列がないため、foot の指定のないトンネルは除けていない（既知の制約）。一方通行の逆向きは歩ける。
    """
    return _road_graph("tokyo_major_roads", profile, respect_foot=True)


def load_waterfront_roads(profile="drive", walk_model="proxy"):
    """東京湾岸詳細道路ネットワーク（Tokyo Waterfront Road Network。江東区の東雲・豊洲・有明・辰巳、中央区の晴海・勝どき・月島・築地・銀座・新富町）

    OSM の車道（trunk〜living_street）と歩行者専用道路（pedestrian）。歩道（footway）・敷地内の道路・高速道路は含まない。
    profile="drive"：車両が通れる辺（一方通行は片方向）。徒歩のモデルを変えても、車両のグラフは変わらない。
    profile="walk"：徒歩で通れる辺（一方通行の逆向きも歩ける）。walk_model で 2 種類から選ぶ（2026-12-01 の改訂、案 E）。
      "strict"：Strict Pedestrian Network。foot=no の車道・歩行者の通行が確かめられない道路トンネル・access=no の道路を使わない
                （waterfront_strict_walkable）。**歩道の線を含めていないので、現実より遠回り・到達できないことがある**。
      "proxy" ：Proxy Sidewalk Network。Strict に、**仮想歩道辺**（walk_kind="proxy_sidewalk"、辺 ID "ps_<元の車道の辺 ID>"・逆向きは末尾 "r"）を加える。
                foot=no の車道そのものは使わない。並行する歩道の線が区間に沿ってある（9 割以上・向きがそろう・layer と橋が一致・両端の
                交差点の近くに歩道の線がある）車道の区間だけに、車道とは別の辺として加える（load_waterfront_proxy_sidewalks の adopted）。
                **仮想歩道辺は、実際の歩道の位置・幅・連続性・通行の可否を保証しない教育用の近似**。道路トンネルには作らない。
    辺の属性：bridge（橋・高架）・bridge_id・tunnel・layer・maxspeed（OSM のタグ。速度の計算には使わない）、徒歩では walk_kind（"road" / "proxy_sidewalk"）。
    """
    if walk_model not in ("strict", "proxy"):
        raise ValueError("walk_model は 'strict' か 'proxy'")
    if profile == "drive":
        return _road_graph("tokyo_waterfront_roads", "drive")
    g = _road_graph("tokyo_waterfront_roads", "walk", walk_rule=waterfront_strict_walkable)
    g["meta"] = dict(g["meta"], walk_model=walk_model)
    if walk_model == "strict":
        return g
    edges = dict(g["edges"])
    hz = _hazard()
    for r in load_waterfront_proxy_sidewalks():
        if not r["adopted"]:
            continue
        a, b = g["nodes"][r["from"]], g["nodes"][r["to"]]
        length = float(r["length_m"])
        risk = round(_hazard_at((a["x_m"] + b["x_m"]) / 2, (a["y_m"] + b["y_m"]) / 2, hz) * length / 100, 4)
        base = {"length_m": length, "time_s": round(length / WALK_MPS, 2), "modes": ["walk"], "road_type": "proxy_sidewalk",
                "name": (r["name"] or "道路") + "（仮想歩道）", "ref": "", "bridge": r["bridge"] == "True", "bridge_id": r["bridge_id"],
                "tunnel": False, "oneway": False, "osm_way_id": r["osm_way_id"], "risk": risk, "walk_kind": "proxy_sidewalk",
                "source_edge_id": r["source_edge_id"], "proxy_confidence": r["confidence"], "proxy_coverage": float(r["coverage"])}
        edges["ps_" + r["source_edge_id"]] = dict(base, **{"from": r["from"], "to": r["to"]})
        edges["ps_" + r["source_edge_id"] + "r"] = dict(base, **{"from": r["to"], "to": r["from"]})
    out = disastergraph.make_graph(g["nodes"], edges)
    out["meta"] = g["meta"]
    return out


def load_waterfront_proxy_sidewalks():
    """仮想歩道辺の判定の記録（foot=no の車道の辺ごと。採用しなかった辺と理由も含む）

    [{"source_edge_id", "osm_way_id", "from", "to", "length_m", "name", "bridge", "bridge_id", "tunnel", "layer", "sidewalk_tags",
      "coverage"（区間に沿って並行する歩道の線がある割合）, "start_support"・"end_support"（端の交差点の近くの歩道・横断歩道の線）,
      "evidence_ways"（根拠の歩道の OSM way）, "adopted", "confidence"（high / medium）, "reason"}]
    """
    out = []
    for r in _read_csv(DATA_DIR / "real" / "tokyo_waterfront_proxy_sidewalks.csv"):
        out.append(dict(r, adopted=r["adopted"] == "True", start_support=r["start_support"] == "True", end_support=r["end_support"] == "True"))
    return out


def walk_edges_for(graph, road_edge_ids):
    """車道の辺 ID の集合 → そのグラフで同じ道路に当たる辺 ID の集合（その辺・徒歩の逆向き（＋"w"）・仮想歩道辺（ps_…））。

    物理的な閉塞は道路の全幅（車道と歩道）に及ぶ、という教育用の仮定で、徒歩のグラフの閉塞に使う。
    車両だけの交通規制には使わない（規制は apply_traffic_restrictions の affected_modes で移動手段ごとに分ける）。
    """
    ids = set(road_edge_ids)
    return {eid for eid, e in graph["edges"].items()
            if eid in ids or (eid.endswith("w") and eid[:-1] in ids) or e.get("source_edge_id") in ids}


def load_waterfront_bridges():
    """東京湾岸の橋：[{"bridge_id", "label"（橋の名前。OSM の bridge:name → 近くの歩道の橋の名前 → 道路の名前）, "label_source",
    "road_names", "road_types", "edge_ids"（車両・徒歩のグラフの辺ID。徒歩のグラフでは逆向きの辺 ＋ "w" もある）, "motor", "lat", "lon"}]

    同じ名前の橋でも、上りと下りが別の bridge_id になることがある（OSM で別の道路として描かれているため）。
    """
    out = []
    for r in _read_csv(DATA_DIR / "real" / "tokyo_waterfront_bridges.csv"):
        out.append(dict(r, edge_ids=r["edge_ids"].split(";"), osm_way_ids=r["osm_way_ids"].split(";"), n_edges=int(r["n_edges"]),
                        motor=r["motor"] == "True", lat=float(r["lat"]), lon=float(r["lon"])))
    return out


def bridge_edges(graph, bridges, labels):
    """橋の名前（label）のリスト → そのグラフにある辺ID の集合（徒歩のグラフの逆向きの辺・その橋の仮想歩道辺も含む。橋全体の閉塞に使う）。
    名前が見つからなければ ValueError"""
    found = [b for b in bridges if b["label"] in set(labels)]
    missing = set(labels) - {b["label"] for b in found}
    if missing:
        raise ValueError(f"橋が見つかりません: {sorted(missing)}")
    return walk_edges_for(graph, {e for b in found for e in b["edge_ids"]})


def load_waterfront_places():
    """東京湾岸の地域の代表地点：[{"place", "ward", "lat", "lon", "source", "drive_node", "walk_node", ...}]

    駅は国土数値情報 N02 の駅の位置（複数の路線は平均）、晴海は駅がないため OSM の公園の重心。**研究のための代表地点**で、
    その地域の中心・特定の施設を表すものではない。drive_node・walk_node はそれぞれ車両・徒歩のグラフで最も近いノード。
    """
    return [dict(r, lat=float(r["lat"]), lon=float(r["lon"]), drive_snap_m=float(r["drive_snap_m"]), walk_snap_m=float(r["walk_snap_m"]))
            for r in _read_csv(DATA_DIR / "real" / "tokyo_waterfront_places.csv")]


def load_waterfront_facilities():
    """東京湾岸の OpenStreetMap の公園（leisure=park）。**教育用の仮想的な避難先の候補**で、行政が指定する避難場所・避難所ではない。
    開設状況・対象とする災害・収容人数は保証しない（使う場合は Synthetic な値を与える）。

    戻り値：[{"facility_id", "kind", "name", "node_id"（最も近い徒歩のノード）, "snap_m", "lat", "lon"}]
    """
    return [dict(r, snap_m=float(r["snap_m"]), lat=float(r["lat"]), lon=float(r["lon"]))
            for r in _read_csv(DATA_DIR / "real" / "tokyo_waterfront_facilities.csv")]


# ---------------------------------------------------------------------------
# 鉄道（国土数値情報 N02）
# ---------------------------------------------------------------------------
RAIL_KMH = 35.0           # 駅の間の平均速度 [km/h]（加速・減速を含む、という仮定。時刻表ではない）
DWELL_S = 30.0            # 停車時間 [s]（仮定）
TRANSFER_S = 300.0        # 同じグループコードの駅の間の乗換時間 [s]（仮定）


WATERFRONT_BBOX = (35.625, 139.750, 35.685, 139.825)
WATERFRONT_ACCESS_MAX_M = 150.0     # 東京湾岸で駅と道路をつなぐ直線距離の上限（それより遠い駅はつながない）


def load_rail(with_access=True, network="major", walk_model="proxy"):
    """鉄道のグラフ（駅 = ノード "st_{駅コード}"、駅の間 = 鉄道の辺（両方向）、乗換 = 徒歩の辺）

    with_access=True なら、各駅を最も近い道路のノード（徒歩の辺があるノード）と徒歩の辺（access）でつなぎ、
    徒歩のグラフと合わせた**複合交通グラフ**を返す（駅と道路の間の徒歩の距離は直線距離 × 1.3 ＋ 60 秒、という仮定。
    駅の出入口・地下の通路の位置は表していない）。辺の "kind"：rail・transfer・access・walk。鉄道の辺は "line"（事業者:路線名）を持つ。
    network="major"     ：東京都区部の駅と主要道路（徒歩は Strict。**歩道・生活道路を含まないので、徒歩だけの経路は大きく遠回り・到達できないことがある**）。
    network="waterfront"：東京湾岸の範囲の中の駅と、その間の駅の間のリンクだけ（範囲の外へ出る区間は含まない）、東京湾岸の徒歩のグラフ
                          （walk_model="strict" / "proxy"）。駅から 150 m 以内に徒歩の辺のあるノードがなければ、その駅はつながない
                          （運河の向こう側などへの誤った接続を避けるため。meta["access_skipped"]）。
    """
    if network not in ("major", "waterfront"):
        raise ValueError("network は 'major' か 'waterfront'")
    st = _read_csv(DATA_DIR / "real" / "tokyo_rail_stations.csv")
    links = _read_csv(DATA_DIR / "real" / "tokyo_rail_links.csv")
    if network == "waterfront":
        s_, w_, n_, e_ = WATERFRONT_BBOX
        st = [r for r in st if s_ <= float(r["lat"]) <= n_ and w_ <= float(r["lon"]) <= e_]
        inside = {r["station_code"] for r in st}
        links = [l for l in links if l["from"] in inside and l["to"] in inside]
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
    roads = load_tokyo_roads("walk") if network == "major" else load_waterfront_roads("walk", walk_model=walk_model)
    for eid, e in roads["edges"].items():
        edges[eid] = dict(e, kind="walk")
    rn = roads["nodes"]
    nodes.update(rn)
    keys = sorted(n for n in rn if roads["out"].get(n))           # 徒歩の辺があるノードだけにつなぐ
    skipped = []
    for s in [n for n in list(nodes) if n.startswith("st_")]:
        a = nodes[s]
        best = min(keys, key=lambda n: (rn[n]["x_m"] - a["x_m"]) ** 2 + (rn[n]["y_m"] - a["y_m"]) ** 2)
        straight = disastergraph.haversine_m(a["lat"], a["lon"], rn[best]["lat"], rn[best]["lon"])
        if network == "waterfront" and straight > WATERFRONT_ACCESS_MAX_M:
            skipped.append(s)
            continue
        d = straight * 1.3
        for j, (u, v) in enumerate([(s, best), (best, s)]):
            edges[f"ac_{s}_{j}"] = {"from": u, "to": v, "length_m": round(d, 1), "modes": ["walk"], "kind": "access", "name": "駅と道路の間",
                                    "road_type": "access", "bridge": False, "risk": 0.0, "time_s": round(d / WALK_MPS + 60, 1)}
    g = disastergraph.make_graph(nodes, edges)
    g["meta"] = dict(json.loads((DATA_DIR / "real" / "tokyo_rail_metadata.json").read_text(encoding="utf-8")),
                     network=network, walk_model=walk_model if network == "waterfront" else "strict", access_skipped=skipped)
    return g


def station_nodes(graph, name):
    """駅名 → その名前の駅のノード（路線ごとに別のノード）"""
    return sorted(n for n, d in graph["nodes"].items() if n.startswith("st_") and d.get("name") == name)
