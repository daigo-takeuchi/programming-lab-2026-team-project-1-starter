"""【教員用・配布しない】実データの小さな抜粋を作る（取得済みの元ファイルを読む。ネットワークには接続しない）

  python3 scripts/prepare_real_data.py rail  <N02 の GeoJSON のフォルダ>
  python3 scripts/prepare_real_data.py roads <Overpass の JSON のフォルダ>（macro.json）
  python3 scripts/prepare_real_data.py waterfront <Overpass の JSON のフォルダ>（waterfront.json・q_waterfront.txt）
  python3 scripts/prepare_real_data.py proxy_sidewalks <Overpass の JSON のフォルダ>（waterfront.json。仮想歩道辺の根拠の判定）

元ファイルの取得方法・取得日・SHA-256 は data/dataset_sources.md に記録する。
"""

import collections
import csv
import hashlib
import heapq
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "real"
EARTH_R = 6_371_008.8
BBOX = (35.53, 139.56, 35.82, 139.92)            # 南・西・北・東（東京都区部とその周辺）
ORIGIN = (35.6812, 139.7671)                     # 平面座標の基準（東京駅付近）


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def hav(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * EARTH_R * math.asin(math.sqrt(a))


def xy(lat, lon):
    return (round(math.radians(lon - ORIGIN[1]) * EARTH_R * math.cos(math.radians(ORIGIN[0])), 1),
            round(math.radians(lat - ORIGIN[0]) * EARTH_R, 1))


def inside(lat, lon, pad=0.0):
    s, w, n, e = BBOX
    return s - pad <= lat <= n + pad and w - pad <= lon <= e + pad


# ---------------------------------------------------------------- 鉄道（N02）
def prepare_rail(src):
    src = Path(src)
    secs = json.loads((src / "N02-23_RailroadSection.geojson").read_text(encoding="utf-8"))["features"]
    stas = json.loads((src / "N02-23_Station.geojson").read_text(encoding="utf-8"))["features"]
    lines = collections.defaultdict(list)
    for f in secs:
        p = f["properties"]
        coords = f["geometry"]["coordinates"]
        if any(inside(c[1], c[0], 0.05) for c in coords):
            lines[(p["N02_004"], p["N02_003"])].append(coords)
    stations = []
    for f in stas:
        p = f["properties"]
        c = f["geometry"]["coordinates"]
        mid = c[len(c) // 2]
        if inside(mid[1], mid[0]) and (p["N02_004"], p["N02_003"]) in lines:
            stations.append({"code": p["N02_005c"], "group": p["N02_005g"], "name": p["N02_005"], "operator": p["N02_004"],
                             "line": p["N02_003"], "coords": c})
    links = []
    for key, segs in sorted(lines.items()):
        adj = collections.defaultdict(list)
        for seg in segs:
            pts = [(round(c[0], 6), round(c[1], 6)) for c in seg]
            for a, b in zip(pts, pts[1:]):
                d = hav(a[1], a[0], b[1], b[0])
                adj[a].append((b, d))
                adj[b].append((a, d))
        snap = {}
        for st in [s for s in stations if (s["operator"], s["line"]) == key]:
            cand = [(round(c[0], 6), round(c[1], 6)) for c in st["coords"]]
            on = [c for c in cand if c in adj]
            if on:
                snap[on[len(on) // 2]] = st["code"]
        for start, code in snap.items():           # 線路に沿って、隣の駅まで（ほかの駅に当たったら止める）
            dist, heap, seen = {start: 0.0}, [(0.0, start)], set()
            while heap:
                d, u = heapq.heappop(heap)
                if u in seen:
                    continue
                seen.add(u)
                if u != start and u in snap:
                    if code < snap[u]:
                        links.append({"from": code, "to": snap[u], "operator": key[0], "line": key[1], "length_m": round(d, 1)})
                    continue
                for v, w in adj[u]:
                    if d + w < dist.get(v, math.inf):
                        dist[v] = d + w
                        heapq.heappush(heap, (d + w, v))
    keep = {l["from"] for l in links} | {l["to"] for l in links}
    stations = [s for s in stations if s["code"] in keep]
    with open(OUT / "tokyo_rail_stations.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["station_code", "group_code", "name", "operator", "line", "lat", "lon", "x_m", "y_m"])
        for s in sorted(stations, key=lambda s: s["code"]):
            c = s["coords"][len(s["coords"]) // 2]
            x, y = xy(c[1], c[0])
            w.writerow([s["code"], s["group"], s["name"], s["operator"], s["line"], f"{c[1]:.6f}", f"{c[0]:.6f}", x, y])
    with open(OUT / "tokyo_rail_links.csv", "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=["from", "to", "operator", "line", "length_m"])
        w.writeheader()
        w.writerows(sorted(links, key=lambda l: (l["from"], l["to"])))
    meta = {"source": "国土数値情報（鉄道データ）N02 令和5年度（2023年度）版、国土交通省", "url": "https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2023.html",
            "license": "CC BY 4.0（国土数値情報 利用規約：オープンデータ（CC_BY_4.0））", "data_date": "2023-12-31 時点",
            "bbox_south_west_north_east": list(BBOX),
            "raw_sha256": {"N02-23_RailroadSection.geojson": sha256(src / "N02-23_RailroadSection.geojson"),
                           "N02-23_Station.geojson": sha256(src / "N02-23_Station.geojson")},
            "processing": ["範囲（と 0.05 度の余白）にかかる路線の区間を、事業者・路線ごとに座標のグラフにした",
                           "範囲の中の駅（駅の線形の中央の座標）を、同じ路線の座標のグラフに合わせた",
                           "同じ路線の線路に沿って、隣の駅までの長さ [m]（Haversine の合計）を求め、駅の間のリンクにした",
                           "別の路線の線路が交差していても、つながっているとはみなさない（乗換は同じグループコードの駅だけ）"],
            "counts": {"lines": len({(l["operator"], l["line"]) for l in links}), "stations": len(stations), "links": len(links)}}
    (OUT / "tokyo_rail_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(meta["counts"])

# ---------------------------------------------------------------- 道路（OpenStreetMap）
DRIVE = {"trunk", "trunk_link", "primary", "primary_link", "secondary", "secondary_link", "tertiary", "tertiary_link",
         "unclassified", "residential", "living_street", "service"}
FOOT_ONLY = {"footway", "pedestrian", "path", "steps", "track", "cycleway"}
FORWARD = {"yes", "true", "1"}


def _scc(nodes, adj):
    order, seen = [], set()
    for s in nodes:
        if s in seen:
            continue
        stack = [(s, iter(adj.get(s, ())))]
        seen.add(s)
        while stack:
            u, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                stack.pop(); order.append(u)
            elif nxt not in seen:
                seen.add(nxt); stack.append((nxt, iter(adj.get(nxt, ()))))
    radj = collections.defaultdict(list)
    for u in nodes:
        for v in adj.get(u, ()):
            radj[v].append(u)
    comp, best = set(), set()
    for s in reversed(order):
        if s in comp:
            continue
        cur, stack = {s}, [s]
        comp.add(s)
        while stack:
            u = stack.pop()
            for v in radj.get(u, ()):
                if v not in comp:
                    comp.add(v); cur.add(v); stack.append(v)
        if len(cur) > len(best):
            best = cur
    return best


def build_roads(raw, bbox, highway_ok, keep_scc_mode="drive"):
    """OSM の JSON → (nodes, edges, info)。交差点・端点だけをノードにし、途中の形状点の長さを辺に含める"""
    s, w, n, e = bbox
    pts = {el["id"]: (el["lat"], el["lon"]) for el in raw["elements"] if el["type"] == "node"}
    ways = []
    for el in raw["elements"]:
        if el["type"] != "way" or "highway" not in el.get("tags", {}):
            continue
        t = el["tags"]
        hw = t["highway"]
        if not highway_ok(hw):
            continue
        part = []
        for nd in el["nodes"] + [None]:
            if nd is not None and nd in pts and s <= pts[nd][0] <= n and w <= pts[nd][1] <= e:
                part.append(nd)
            else:
                if len(part) >= 2:
                    ways.append((el["id"], t, part))
                part = []
    use = collections.Counter()
    for _, _, ns in ways:
        for i, nd in enumerate(ns):
            use[nd] += 2 if i in (0, len(ns) - 1) else 1
    key = {nd for nd, c in use.items() if c >= 2}
    edges = []
    for wid, t, ns in ways:
        hw = t["highway"]
        motor = hw in DRIVE and t.get("access") not in ("no", "private") and t.get("motor_vehicle") not in ("no", "private") \
            and t.get("motorcar") not in ("no", "private") and t.get("service") not in ("parking_aisle", "driveway", "drive-through")
        foot = t.get("foot") not in ("no",) and t.get("access") not in ("no", "private") and hw not in ("motorway", "motorway_link")
        ow = t.get("oneway", "no")
        if t.get("junction") == "roundabout" and ow == "no":
            ow = "yes"
        dirs = [1] if ow in FORWARD else [-1] if ow == "-1" else [1, -1]
        seg, length, shape = ns[0], 0.0, []
        for a, b in zip(ns, ns[1:]):
            length += hav(*pts[a], *pts[b])
            if b in key:
                for d in dirs:
                    u, v = (seg, b) if d == 1 else (b, seg)
                    if u != v:
                        edges.append({"from": u, "to": v, "length_m": round(length, 1), "road_type": hw,
                                      "name": t.get("name", ""), "ref": t.get("ref", ""), "oneway": len(dirs) == 1,
                                      "bridge": t.get("bridge") not in (None, "no"), "foot": foot, "motor": motor, "osm_way_id": wid})
                seg, length = b, 0.0
    adj = collections.defaultdict(set)
    for ed in edges:
        if keep_scc_mode == "drive" and ed["motor"]:
            adj[ed["from"]].add(ed["to"])
        elif keep_scc_mode == "walk" and ed["foot"]:
            adj[ed["from"]].add(ed["to"]); adj[ed["to"]].add(ed["from"])
    all_nodes = sorted({ed["from"] for ed in edges} | {ed["to"] for ed in edges})
    comp = _scc(all_nodes, adj)
    kept = [ed for ed in edges if ed["from"] in comp and ed["to"] in comp]
    return pts, kept, {"ways": len(ways), "nodes_before": len(all_nodes), "edges_before": len(edges), "nodes": len(comp), "edges": len(kept)}


def ring_profile(pts, raw, ring_ref, center=ORIGIN, bins=360):
    """環状線の ref のノードについて、中心からの方位（1 度ごと）の距離の中央値。環状線のない方位は None"""
    nodes = set()
    for el in raw["elements"]:
        if el["type"] == "way" and ring_ref in el.get("tags", {}).get("ref", "").split(";"):
            nodes.update(el["nodes"])
    prof = collections.defaultdict(list)
    for nd in nodes:
        if nd in pts:
            x, y = xy(*pts[nd])
            prof[int(math.degrees(math.atan2(y, x)) % 360)].append(math.hypot(x, y))
    return {b: sorted(v)[len(v) // 2] for b, v in prof.items()}, nodes


def ring_radius(profile, angle_deg, max_gap=40):
    """方位 angle の環状線の距離（近くの方位の線形補間）。max_gap 度より離れていれば None（環状線のない方位）"""
    a = angle_deg % 360
    keys = sorted(profile)
    lo = max([k for k in keys if k <= a], default=None)
    hi = min([k for k in keys if k >= a], default=None)
    if lo is None:
        lo = max(keys) - 360
    if hi is None:
        hi = min(keys) + 360
    gap = hi - lo
    if gap > max_gap:
        return None
    r_lo, r_hi = profile[lo % 360], profile[hi % 360]
    return r_lo if gap == 0 else r_lo + (r_hi - r_lo) * (a - lo) / gap


def _write_roads(prefix, pts, edges, info, meta, zone_of=None, extra_meta=None):
    used = sorted({ed["from"] for ed in edges} | {ed["to"] for ed in edges})
    with open(OUT / f"{prefix}_nodes.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.writer(fp)
        wr.writerow(["node_id", "lat", "lon", "x_m", "y_m", "zone"])
        for nd in used:
            la, lo = pts[nd]
            x, y = xy(la, lo)
            wr.writerow([f"n{nd}", f"{la:.7f}", f"{lo:.7f}", x, y, zone_of(nd) if zone_of else ""])
    with open(OUT / f"{prefix}_edges.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=["edge_id", "from", "to", "length_m", "road_type", "name", "ref", "oneway", "bridge", "foot", "motor", "osm_way_id"])
        wr.writeheader()
        for i, ed in enumerate(sorted(edges, key=lambda d: (d["from"], d["to"], d["osm_way_id"], d["length_m"]))):
            wr.writerow(dict(ed, edge_id=f"{prefix[:1]}{i:05d}", **{"from": f"n{ed['from']}", "to": f"n{ed['to']}"}))
    meta = dict(meta, counts=info, **(extra_meta or {}))
    (OUT / f"{prefix}_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(prefix, info)


OSM_META = {"source": "OpenStreetMap（Overpass API、overpass-api.de）", "attribution": "© OpenStreetMap contributors（https://www.openstreetmap.org/copyright）",
            "license": "Open Database License (ODbL) 1.0（https://opendatacommons.org/licenses/odbl/1-0/）",
            "limitations": "OpenStreetMap の情報は、実際の通行の可否・交通規制・災害時の状態を保証しない。右左折の禁止・時間帯の規制・道路の幅は反映していない。"
                           "実際の災害時の案内・安全の判断には使わない。"}


def prepare_roads(src):
    src = Path(src)
    raw = json.loads((src / "macro.json").read_text(encoding="utf-8"))
    major = {"trunk", "trunk_link", "primary", "primary_link"}       # secondary も含めると 1.2 万ノードになるので除いた
    pts, edges, info = build_roads(raw, BBOX, lambda hw: hw in major)
    r7, ring7_nodes = ring_profile(pts, raw, "318")
    r8, ring8_nodes = ring_profile(pts, raw, "311")

    def zone(nd):
        if nd in ring7_nodes:
            return "ring7"
        if nd in ring8_nodes:
            return "ring8"
        x, y = xy(*pts[nd])
        ang, r = math.degrees(math.atan2(y, x)) % 360, math.hypot(x, y)
        R7 = ring_radius(r7, ang, max_gap=90)
        if R7 is not None and r < R7:
            return "inside7"
        R8 = ring_radius(r8, ang)
        if R8 is None:
            return "outside8_undefined"
        return "between7_8" if r < R8 else "outside8"
    meta = dict(OSM_META, area="東京都区部とその周辺の主要道路（南 35.53・西 139.56・北 35.82・東 139.92）",
                retrieved_at_utc=(src / "macro.json.retrieved_at").read_text().strip(), osm_base_timestamp=raw["osm3s"]["timestamp_osm_base"],
                raw_sha256=sha256(src / "macro.json"),
                query_highway_types="取得は trunk・primary・secondary（と各 link）。教材には trunk・primary（と link）だけを使った（規模を 1 万ノード以下にするため）。高速道路・首都高速道路（motorway）は含まない",
                processing=["範囲の外のノードで道路を切った", "交差点・端点だけをノードにし、形状点の間の Haversine 距離の合計を辺の長さ [m] にした",
                            "OSM で同じノードを共有する道路だけを接続した（立体交差・高架・地下の道路は、共有ノードがなければ接続しない）",
                            "oneway=yes/-1・ロータリーを有向の辺で表した。access・motor_vehicle が no / private の道路は車両不可",
                            "車両で互いに行き来できる最大の部分（強連結成分）だけを残した",
                            "zone：環状七号線（ref 318）・環状八号線（ref 311）のノードからの方位ごとの距離（1 度ごとの中央値、近くの方位の線形補間）"
                            "より内側かどうかで判定した近似（湾岸部では、環七の両端を結ぶ線で補間）"],
                ring_coverage_deg={"ring7": len(r7), "ring8": len(r8)})
    _write_roads("tokyo_major_roads", pts, edges, info, meta, zone)
    zc = collections.Counter(zone(nd) for nd in {ed["from"] for ed in edges} | {ed["to"] for ed in edges})
    print("zones", dict(zc))
    raw = json.loads((src / "detail.json").read_text(encoding="utf-8"))
    dbox = (35.6840, 139.7850, 35.7000, 139.8050)
    pts2, edges2, info2 = build_roads(raw, dbox, lambda hw: hw in DRIVE or hw in FOOT_ONLY, keep_scc_mode="walk")
    meta2 = dict(OSM_META, area="両国周辺（墨田区・中央区・江東区、隅田川の両岸。南 35.684・西 139.785・北 35.700・東 139.805）",
                 retrieved_at_utc=(src / "detail.json.retrieved_at").read_text().strip(), osm_base_timestamp=raw["osm3s"]["timestamp_osm_base"],
                 raw_sha256=sha256(src / "detail.json"),
                 query_highway_types="すべての highway（motorway・建設中の道路は除く）と、emergency=assembly_point・leisure=park",
                 processing=["範囲の外のノードで道路を切った", "交差点・端点だけをノードにした", "徒歩で行き来できる最大の部分だけを残した",
                             "歩道・階段などは徒歩だけ（foot）、車道は車両と徒歩。立体交差は共有ノードがなければ接続しない"])
    _write_roads("ryogoku_detail_roads", pts2, edges2, info2, meta2)
    used = {ed["from"] for ed in edges2 if ed["foot"]} | {ed["to"] for ed in edges2 if ed["foot"]}
    fac = []
    for el in raw["elements"]:
        t = el.get("tags", {})
        kind = "assembly_point" if t.get("emergency") == "assembly_point" else "park" if t.get("leisure") == "park" else None
        if kind is None:
            continue
        if el["type"] == "node":
            la, lo = el["lat"], el["lon"]
        else:
            cs = [pts2[nd] for nd in el.get("nodes", []) if nd in pts2]
            if not cs:
                continue
            la, lo = sum(c[0] for c in cs) / len(cs), sum(c[1] for c in cs) / len(cs)
        if not (dbox[0] <= la <= dbox[2] and dbox[1] <= lo <= dbox[3]):
            continue
        best = min(used, key=lambda nd: hav(la, lo, *pts2[nd]))
        fac.append({"facility_id": f"{el['type'][0]}{el['id']}", "kind": kind, "name": t.get("name", ""), "node_id": f"n{best}",
                    "snap_m": round(hav(la, lo, *pts2[best]), 1), "lat": f"{la:.7f}", "lon": f"{lo:.7f}"})
    with open(OUT / "ryogoku_detail_facilities.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=["facility_id", "kind", "name", "node_id", "snap_m", "lat", "lon"])
        wr.writeheader()
        wr.writerows(sorted(fac, key=lambda f: f["facility_id"]))
    print("facilities", collections.Counter(f["kind"] for f in fac))


# ---------------------------------------------------------------- 東京湾岸詳細道路ネットワーク（2026-12-01 追加）
WF_BBOX = (35.625, 139.750, 35.685, 139.825)       # 南・西・北・東（Overpass の bbox (35.625,139.750,35.685,139.825)）
WF_ROADS = {"trunk", "trunk_link", "primary", "primary_link", "secondary", "secondary_link", "tertiary", "tertiary_link",
            "unclassified", "residential", "living_street", "pedestrian"}
# 代表地点：駅は国土数値情報 N02（tokyo_rail_stations.csv）の駅の位置、晴海は駅がないため OSM の公園（晴海第三公園）の重心
WF_PLACES = [("東雲", "江東区", "station", "東雲"), ("豊洲", "江東区", "station", "豊洲"), ("有明", "江東区", "station", "有明"),
             ("辰巳", "江東区", "station", "辰巳"), ("晴海", "中央区", "osm_park", "晴海第三公園（ｻｳｽﾄﾘﾄﾝﾊﾟｰｸ）"),
             ("勝どき", "中央区", "station", "勝どき"), ("月島", "中央区", "station", "月島"), ("築地", "中央区", "station", "築地"),
             ("銀座", "中央区", "station", "銀座"), ("新富町", "中央区", "station", "新富町")]


def _uf_find(parent, x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def _components(nodes, pairs, directed=False):
    """(弱連結の成分のリスト) または directed=True なら強連結の成分のリスト"""
    if not directed:
        parent = {n: n for n in nodes}
        for a, b in pairs:
            ra, rb = _uf_find(parent, a), _uf_find(parent, b)
            if ra != rb:
                parent[ra] = rb
        comps = collections.defaultdict(set)
        for n in nodes:
            comps[_uf_find(parent, n)].add(n)
        return sorted(comps.values(), key=len, reverse=True)
    adj = collections.defaultdict(list)
    for a, b in pairs:
        adj[a].append(b)
    index, low, on, stack, comps, counter = {}, {}, set(), [], [], [0]
    for root in nodes:                                     # Tarjan（反復）
        if root in index:
            continue
        work = [(root, iter(adj[root]))]
        index[root] = low[root] = counter[0]; counter[0] += 1
        stack.append(root); on.add(root)
        while work:
            v, it = work[-1]
            w = next(it, None)
            if w is not None:
                if w not in index:
                    index[w] = low[w] = counter[0]; counter[0] += 1
                    stack.append(w); on.add(w)
                    work.append((w, iter(adj[w])))
                elif w in on:
                    low[v] = min(low[v], index[w])
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = set()
                while True:
                    x = stack.pop(); on.discard(x); comp.add(x)
                    if x == v:
                        break
                comps.append(comp)
    return sorted(comps, key=len, reverse=True)


def build_waterfront(raw, bbox):
    """OSM の JSON → (pts, edges, info)。build_roads と同じ方法（交差点・端点だけをノード、形状点の長さの合計）で、属性を多く残す"""
    s, w, n, e = bbox
    pts = {el["id"]: (el["lat"], el["lon"]) for el in raw["elements"] if el["type"] == "node"}
    ways, excluded = [], collections.Counter()
    for el in raw["elements"]:
        if el["type"] != "way" or "highway" not in el.get("tags", {}):
            continue
        t = el["tags"]
        if t["highway"] not in WF_ROADS:
            excluded[t["highway"]] += 1
            continue
        part = []
        for nd in el["nodes"] + [None]:
            if nd is not None and nd in pts and s <= pts[nd][0] <= n and w <= pts[nd][1] <= e:
                part.append(nd)
            else:
                if len(part) >= 2:
                    ways.append((el["id"], t, part))
                part = []
    use = collections.Counter()
    for _, _, ns in ways:
        for i, nd in enumerate(ns):
            use[nd] += 2 if i in (0, len(ns) - 1) else 1
    key = {nd for nd, c in use.items() if c >= 2}
    edges, shape_points = [], 0
    for wid, t, ns in ways:
        hw = t["highway"]
        no = ("no", "private")
        motor = hw != "pedestrian" and t.get("access") not in no and t.get("motor_vehicle") not in no and t.get("motorcar") not in no
        foot_osm = t.get("foot") != "no" and t.get("access") not in no             # OSM のタグどおり（厳密）
        foot_assumed = t.get("access") not in no                                   # 並行する歩道を歩けるという仮定（foot=no の車道も）
        ow = t.get("oneway", "no")
        if t.get("junction") == "roundabout" and ow == "no":
            ow = "yes"
        if hw == "pedestrian":
            ow = "no"
        dirs = [1] if ow in FORWARD else [-1] if ow == "-1" else [1, -1]
        seg, length = ns[0], 0.0
        for a, b in zip(ns, ns[1:]):
            length += hav(*pts[a], *pts[b])
            if b in key:
                for d in dirs:
                    u, v = (seg, b) if d == 1 else (b, seg)
                    if u != v:
                        edges.append({"from": u, "to": v, "length_m": round(length, 1), "road_type": hw, "name": t.get("name", ""),
                                      "ref": t.get("ref", ""), "oneway": len(dirs) == 1, "bridge": t.get("bridge") not in (None, "no"),
                                      "bridge_name": t.get("bridge:name", ""), "tunnel": t.get("tunnel") not in (None, "no"),
                                      "layer": t.get("layer", ""), "maxspeed": t.get("maxspeed", ""), "access": t.get("access", ""),
                                      "motor_vehicle": t.get("motor_vehicle", ""), "foot_tag": t.get("foot", ""),
                                      "foot_osm": foot_osm, "foot": foot_assumed, "motor": motor, "osm_way_id": wid})
                seg, length = b, 0.0
            else:
                shape_points += 1
    all_nodes = sorted({ed["from"] for ed in edges} | {ed["to"] for ed in edges})
    weak = _components(all_nodes, [(ed["from"], ed["to"]) for ed in edges if ed["motor"] or ed["foot"]])
    keep = weak[0]
    kept = [ed for ed in edges if ed["from"] in keep and ed["to"] in keep]
    used_all = {ed["from"] for ed in edges} | {ed["to"] for ed in edges}
    info = {"ways": len(ways), "nodes_before": len(all_nodes), "edges_before": len(edges), "nodes": len(keep), "edges": len(kept),
            "weak_components_before": len(weak), "largest_weak_component_before": len(weak[0]),
            "isolated_nodes_before": sum(1 for c in weak if len(c) == 1), "shape_points_merged": shape_points,
            "excluded_highway_ways": dict(excluded.most_common())}
    assert used_all >= keep
    return pts, kept, info


def _bridge_groups(raw, pts, edges):
    """橋の辺のグループ（同じ橋の短い辺をまとめる）。名前は bridge:name → 近くの名前のある歩道橋（30 m 以内、同じ橋の歩道）→ 道路の名前"""
    br = [ed for ed in edges if ed["bridge"]]
    key = lambda ed: (ed["bridge_name"] or ed["name"], ed["road_type"].replace("_link", ""))      # noqa: E731
    parent = {i: i for i in range(len(br))}
    by_node = collections.defaultdict(list)
    for i, ed in enumerate(br):
        by_node[ed["from"]].append(i)
        by_node[ed["to"]].append(i)
    for ids in by_node.values():
        for i in ids:
            for j in ids:
                if key(br[i]) == key(br[j]):
                    ri, rj = _uf_find(parent, i), _uf_find(parent, j)
                    if ri != rj:
                        parent[ri] = rj
    groups = collections.defaultdict(list)
    for i in range(len(br)):
        groups[_uf_find(parent, i)].append(br[i])
    named_foot = []                                       # 名前のある歩道の橋（勝鬨橋などは、車道に橋の名前がなく、歩道に付いている）
    for el in raw["elements"]:
        t = el.get("tags", {})
        if el["type"] == "way" and t.get("highway") in ("footway", "path", "pedestrian") and t.get("bridge") not in (None, "no"):
            nm = t.get("bridge:name") or t.get("name", "")
            if nm.endswith("橋") or "橋 (" in nm or "ブリッジ" in nm:
                cs = [pts[x] for x in el["nodes"] if x in pts]
                if cs:
                    named_foot.append((nm, cs))
    out = []
    for k, (gid, eds) in enumerate(sorted(groups.items(), key=lambda kv: min((ed["from"], ed["to"]) for ed in kv[1]))):
        nodes_ = [pts[x] for ed in eds for x in (ed["from"], ed["to"])]
        la, lo = sum(p[0] for p in nodes_) / len(nodes_), sum(p[1] for p in nodes_) / len(nodes_)
        label, source = "", ""
        bn = sorted({ed["bridge_name"] for ed in eds if ed["bridge_name"]})
        if bn:
            label, source = bn[0], "bridge:name"
        else:
            best = None
            for nm, cs in named_foot:
                d = min(min(hav(p[0], p[1], c[0], c[1]) for c in cs) for p in nodes_)
                if d <= 30 and (best is None or d < best[0]):
                    best = (d, nm)
            if best:
                label, source = best[1], f"近くの歩道の橋の名前（{best[0]:.0f} m）"
            else:
                label, source = (eds[0]["name"] or "（名前なし）"), "道路の名前"
        out.append({"bridge_id": f"wb{k:03d}", "label": label.split(" (")[0], "label_source": source,
                    "road_names": ";".join(sorted({ed["name"] for ed in eds if ed["name"]})), "road_types": ";".join(sorted({ed["road_type"] for ed in eds})),
                    "osm_way_ids": ";".join(str(x) for x in sorted({ed["osm_way_id"] for ed in eds})), "n_edges": len(eds),
                    "motor": any(ed["motor"] for ed in eds), "lat": f"{la:.7f}", "lon": f"{lo:.7f}", "_edges": eds})
    return out


def prepare_waterfront(src):
    src = Path(src)
    raw_path = src / "waterfront.json"
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    pts, edges, info = build_waterfront(raw, WF_BBOX)
    prefix = "tokyo_waterfront_roads"
    used = sorted({ed["from"] for ed in edges} | {ed["to"] for ed in edges})
    order = sorted(edges, key=lambda d: (d["from"], d["to"], d["osm_way_id"], d["length_m"]))
    eid_of = {}
    for i, ed in enumerate(order):
        eid_of[id(ed)] = f"w{i:05d}"
    bridges = _bridge_groups(raw, pts, edges)
    bridge_of = {id(ed): b["bridge_id"] for b in bridges for ed in b["_edges"]}
    with open(OUT / f"{prefix}_nodes.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.writer(fp)
        wr.writerow(["node_id", "lat", "lon", "x_m", "y_m"])
        for nd in used:
            la, lo = pts[nd]
            x, y = xy(la, lo)
            wr.writerow([f"n{nd}", f"{la:.7f}", f"{lo:.7f}", x, y])
    cols = ["edge_id", "from", "to", "length_m", "road_type", "name", "ref", "oneway", "bridge", "bridge_id", "tunnel", "layer", "maxspeed",
            "access", "motor_vehicle", "foot_tag", "foot_osm", "foot", "motor", "osm_way_id"]
    with open(OUT / f"{prefix}_edges.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        for ed in order:
            wr.writerow(dict(ed, edge_id=eid_of[id(ed)], bridge_id=bridge_of.get(id(ed), ""),
                             **{"from": f"n{ed['from']}", "to": f"n{ed['to']}"}))
    with open(OUT / "tokyo_waterfront_bridges.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=["bridge_id", "label", "label_source", "road_names", "road_types", "n_edges", "motor", "edge_ids",
                                            "osm_way_ids", "lat", "lon"])
        wr.writeheader()
        for b in bridges:
            wr.writerow(dict({k: v for k, v in b.items() if k != "_edges"}, edge_ids=";".join(sorted(eid_of[id(ed)] for ed in b["_edges"]))))
    # 公園（教育用の仮想的な避難先の候補。公式の指定ではない）
    foot_nodes = sorted({ed["from"] for ed in edges if ed["foot"]} | {ed["to"] for ed in edges if ed["foot"]})
    fac = []
    for el in raw["elements"]:
        t = el.get("tags", {})
        kind = "assembly_point" if t.get("emergency") == "assembly_point" else "park" if t.get("leisure") == "park" else None
        if kind is None:
            continue
        if el["type"] == "node":
            la, lo = el["lat"], el["lon"]
        else:
            cs = [pts[x] for x in el.get("nodes", []) if x in pts]
            if not cs:
                continue
            la, lo = sum(c[0] for c in cs) / len(cs), sum(c[1] for c in cs) / len(cs)
        if not (WF_BBOX[0] <= la <= WF_BBOX[2] and WF_BBOX[1] <= lo <= WF_BBOX[3]):
            continue
        best = min(foot_nodes, key=lambda x: (hav(la, lo, *pts[x]), x))
        fac.append({"facility_id": f"{el['type'][0]}{el['id']}", "kind": kind, "name": t.get("name", ""), "node_id": f"n{best}",
                    "snap_m": round(hav(la, lo, *pts[best]), 1), "lat": f"{la:.7f}", "lon": f"{lo:.7f}"})
    fac = [f for f in fac if f["snap_m"] <= 300]          # 道路網から 300 m 以上離れた公園（島・埋立地の端など）は除く
    with open(OUT / "tokyo_waterfront_facilities.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=["facility_id", "kind", "name", "node_id", "snap_m", "lat", "lon"])
        wr.writeheader()
        wr.writerows(sorted(fac, key=lambda f: f["facility_id"]))
    # 代表地点（地域の名前 → 最も近い車両・徒歩のノード）
    stations = list(csv.DictReader(open(OUT / "tokyo_rail_stations.csv", encoding="utf-8")))
    parks = {f["name"]: f for f in fac}
    motor_nodes = sorted({ed["from"] for ed in edges if ed["motor"]} & {ed["to"] for ed in edges if ed["motor"]})
    places = []
    for name, ward, kind, ref in WF_PLACES:
        if kind == "station":
            cands = [r for r in stations if r["name"] == ref]
            la, lo = sum(float(r["lat"]) for r in cands) / len(cands), sum(float(r["lon"]) for r in cands) / len(cands)
            src_txt = f"国土数値情報 N02 の「{ref}」駅（{len(cands)} 路線の平均）"
        else:
            p = parks[ref]
            la, lo = float(p["lat"]), float(p["lon"])
            src_txt = f"OpenStreetMap の公園「{ref}」の重心（駅がないため）"
        dn = min(motor_nodes, key=lambda x: (hav(la, lo, *pts[x]), x))
        wn = min(foot_nodes, key=lambda x: (hav(la, lo, *pts[x]), x))
        places.append({"place": name, "ward": ward, "lat": f"{la:.6f}", "lon": f"{lo:.6f}", "source": src_txt,
                       "drive_node": f"n{dn}", "drive_snap_m": round(hav(la, lo, *pts[dn]), 1),
                       "walk_node": f"n{wn}", "walk_snap_m": round(hav(la, lo, *pts[wn]), 1)})
    with open(OUT / "tokyo_waterfront_places.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=list(places[0]))
        wr.writeheader()
        wr.writerows(places)
    meta = dict(OSM_META, name="東京湾岸詳細道路ネットワーク（Tokyo Waterfront Road Network）",
                area="江東区（東雲・豊洲・有明・辰巳）と中央区（晴海・勝どき・月島・築地・銀座・新富町）とその周辺。南 35.625・西 139.750・北 35.685・東 139.825",
                bbox_south_west_north_east=list(WF_BBOX), overpass_bbox="(35.625,139.750,35.685,139.825)",
                api=(src / "waterfront.json.endpoint").read_text().strip(),
                query=(src / "q_waterfront.txt").read_text().strip(),
                retrieved_at_utc=(src / "waterfront.json.retrieved_at").read_text().strip(), osm_base_timestamp=raw["osm3s"]["timestamp_osm_base"],
                raw_bytes=raw_path.stat().st_size, raw_sha256=sha256(raw_path),
                query_highway_types="取得はすべての highway と leisure=park・emergency=assembly_point。教材には車道（trunk〜living_street と各 link）と"
                                    "歩行者専用道路（pedestrian）だけを使った。歩道（footway）・敷地内の道路（service）・階段・自転車道・"
                                    "高速道路・首都高速道路（motorway）は含まない（規模を 1 万ノード以下にするため）",
                processing=["範囲の外のノードで道路を切った（行政区の境界では切らない）",
                            "交差点・端点だけをノードにし、途中の形状点の間の Haversine 距離の合計を辺の長さ [m] にした（形状点の座標は残していない）",
                            "OSM で同じノードを共有する道路だけを接続した（橋・トンネル・高架は、共有ノードがなければ接続しない）",
                            "oneway=yes/-1・ロータリーを有向の辺で表した。access・motor_vehicle・motorcar が no / private の道路は車両不可、pedestrian は車両不可",
                            "foot_osm は OSM のタグどおり（foot=no は不可）。foot は「車道に並行する歩道を歩ける」という仮定（foot=no の車道も歩ける。access が no / private なら不可）",
                            "徒歩・車両のどちらかで通れる辺の弱連結の最大の部分だけを残した（災害の後の分断は、閉塞を加えて調べる。閉塞の後に最大の部分だけを残す処理はしない）",
                            "橋の辺は、同じ名前・道路種別で端点を共有する辺を 1 つの橋（bridge_id）にまとめた"],
                counts=info)
    (OUT / f"{prefix}_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(prefix, info)
    print("bridges", len(bridges), "facilities", collections.Counter(f["kind"] for f in fac), "places", len(places))


# ---------------------------------------------------------------- 東京湾岸の仮想歩道辺（2026-12-01 の追加改訂、案 E）
SIDEWALK_HW = {"footway", "path", "pedestrian", "steps", "cycleway"}
PROXY_RADIUS_M = 25.0          # 歩道の線を探す距離
PROXY_ANGLE_DEG = 30.0         # 車道と歩道の線の向きの差の上限（平行であること）
PROXY_STEP_M = 10.0            # 車道に沿って調べる間隔
PROXY_MIN_COVERAGE = 0.9       # 区間に沿って歩道の線がある割合の下限
PROXY_END_RADIUS_M = 30.0      # 両端の交差点の近くに歩道・横断歩道の線があること
# 道路の way に sidewalk=no / sidewalk:both=no があるとき（歩道なしのタグ）は、形状の根拠があっても採用しない（矛盾は保守的に扱う）


def _layer(t):
    try:
        return int(str(t.get("layer", "0")).split(";")[0])
    except ValueError:
        return 0


def evaluate_proxy_sidewalks(raw, edges_csv):
    """foot=no の車道の辺ごとに、並行する歩道の線の根拠を調べる（仮想歩道辺の候補）。採用しない理由も記録する"""
    pts = {el["id"]: (el["lat"], el["lon"]) for el in raw["elements"] if el["type"] == "node"}
    ways = {el["id"]: el for el in raw["elements"] if el["type"] == "way"}
    segs, grid = [], collections.defaultdict(list)
    for w in ways.values():
        t = w.get("tags", {})
        if t.get("highway") not in SIDEWALK_HW:
            continue
        info = {"way": w["id"], "layer": _layer(t), "bridge": t.get("bridge") not in (None, "no"), "tunnel": t.get("tunnel") not in (None, "no"),
                "crossing": t.get("footway") == "crossing", "access_no": t.get("access") in ("no", "private") or t.get("foot") in ("no", "private"),
                "sidewalk": t.get("footway") == "sidewalk"}
        ns_ = [n for n in w["nodes"] if n in pts]
        for a, b in zip(ns_, ns_[1:]):
            p, q = xy(*pts[a]), xy(*pts[b])
            k = len(segs)
            segs.append((p, q, info))
            for cx in range(int(min(p[0], q[0]) // 50) - 1, int(max(p[0], q[0]) // 50) + 2):
                for cy in range(int(min(p[1], q[1]) // 50) - 1, int(max(p[1], q[1]) // 50) + 2):
                    grid[(cx, cy)].append(k)

    def near_segments(x, y, r):
        out = set()
        for cx in range(int((x - r) // 50), int((x + r) // 50) + 1):
            for cy in range(int((y - r) // 50), int((y + r) // 50) + 1):
                out.update(grid.get((cx, cy), ()))
        return out

    def dist_seg(x, y, p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = dx * dx + dy * dy
        u = 0.0 if L == 0 else max(0.0, min(1.0, ((x - p[0]) * dx + (y - p[1]) * dy) / L))
        return math.hypot(x - p[0] - u * dx, y - p[1] - u * dy)

    rows = []
    for e in edges_csv:
        if e["foot_tag"] != "no":
            continue
        w = ways[int(e["osm_way_id"])]
        t = w["tags"]
        base = {"source_edge_id": e["edge_id"], "osm_way_id": e["osm_way_id"], "from": e["from"], "to": e["to"], "length_m": e["length_m"],
                "road_type": e["road_type"], "name": e["name"], "bridge": e["bridge"], "bridge_id": e["bridge_id"], "tunnel": e["tunnel"],
                "layer": t.get("layer", ""), "sidewalk_tags": ";".join(f"{k}={v}" for k, v in sorted(t.items()) if k.startswith("sidewalk"))}
        if e["tunnel"] == "True":
            rows.append(dict(base, coverage="", start_support="", end_support="", evidence_ways="", adopted=False, confidence="", reason="道路トンネル（対象外）"))
            continue
        if t.get("access") in ("no", "private"):
            rows.append(dict(base, coverage="", start_support="", end_support="", evidence_ways="", adopted=False, confidence="", reason="access による立入禁止（対象外）"))
            continue
        no_sidewalk_tag = t.get("sidewalk") in ("no", "none") or t.get("sidewalk:both") in ("no", "none")
        a, b = int(e["from"][1:]), int(e["to"][1:])
        nodes = w["nodes"]
        ia = [i for i, n in enumerate(nodes) if n == a]
        ib = [i for i, n in enumerate(nodes) if n == b]
        i, j = min(((i, j) for i in ia for j in ib), key=lambda p: abs(p[0] - p[1]))
        geom = nodes[i:j + 1] if i <= j else nodes[j:i + 1][::-1]
        P = [xy(*pts[n]) for n in geom if n in pts]
        road_layer, road_bridge = _layer(t), t.get("bridge") not in (None, "no")

        def consistent(info, allow_crossing):
            if info["tunnel"] or info["access_no"] or (info["crossing"] and not allow_crossing):
                return False
            if road_bridge:
                return info["bridge"] or info["layer"] == road_layer and road_layer != 0
            return (not info["bridge"]) and info["layer"] == road_layer
        samples, hit, evidence = 0, 0, collections.Counter()
        for p, q in zip(P, P[1:]):
            L = math.dist(p, q)
            ang = math.atan2(q[1] - p[1], q[0] - p[0])
            n = max(1, int(L // PROXY_STEP_M))
            for k in range(n + 1):
                x, y = p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n
                samples += 1
                best = None
                for s in near_segments(x, y, PROXY_RADIUS_M):
                    sp, sq, info = segs[s]
                    if not consistent(info, False) or dist_seg(x, y, sp, sq) > PROXY_RADIUS_M:
                        continue
                    sang = math.atan2(sq[1] - sp[1], sq[0] - sp[0])
                    diff = abs((math.degrees(ang - sang) + 90) % 180 - 90)
                    if diff <= PROXY_ANGLE_DEG:
                        best = info["way"]
                        break
                if best is not None:
                    hit += 1
                    evidence[best] += 1
        cov = hit / samples if samples else 0.0

        def support(pt):
            return any(consistent(segs[s][2], True) and dist_seg(pt[0], pt[1], segs[s][0], segs[s][1]) <= PROXY_END_RADIUS_M
                       for s in near_segments(pt[0], pt[1], PROXY_END_RADIUS_M))
        s0, s1 = support(P[0]), support(P[-1])
        adopted = cov >= PROXY_MIN_COVERAGE and s0 and s1 and not no_sidewalk_tag
        if no_sidewalk_tag and cov >= PROXY_MIN_COVERAGE and s0 and s1:
            conf, reason = "", "sidewalk タグが歩道なしを示す（形状の根拠と矛盾するため除外）"
        elif adopted:
            conf = "high" if cov >= 0.98 else "medium"
            reason = "採用：区間に沿った並行する歩道の線・両端の接続"
        elif cov == 0:
            conf, reason = "", "近くに並行する歩道の線がない"
        elif cov < PROXY_MIN_COVERAGE:
            conf, reason = "", "一部の区間だけ並行する歩道の線がある"
        else:
            conf, reason = "", "端の交差点の近くに歩道・横断歩道の線がない"
        rows.append(dict(base, coverage=round(cov, 3), start_support=s0, end_support=s1,
                         evidence_ways=";".join(str(x) for x, _ in evidence.most_common(5)), adopted=adopted, confidence=conf, reason=reason))
    return rows


def prepare_proxy_sidewalks(src):
    src = Path(src)
    raw = json.loads((src / "waterfront.json").read_text(encoding="utf-8"))
    edges_csv = list(csv.DictReader(open(OUT / "tokyo_waterfront_roads_edges.csv", encoding="utf-8")))
    rows = evaluate_proxy_sidewalks(raw, edges_csv)
    cols = ["source_edge_id", "osm_way_id", "from", "to", "length_m", "road_type", "name", "bridge", "bridge_id", "tunnel", "layer", "sidewalk_tags",
            "coverage", "start_support", "end_support", "evidence_ways", "adopted", "confidence", "reason"]
    with open(OUT / "tokyo_waterfront_proxy_sidewalks.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=cols)
        wr.writeheader()
        wr.writerows(sorted(rows, key=lambda r: r["source_edge_id"]))
    print("候補", len(rows), collections.Counter(r["reason"] for r in rows), "採用", collections.Counter(r["confidence"] for r in rows if r["adopted"]))


if __name__ == "__main__":
    {"rail": prepare_rail, "roads": prepare_roads, "waterfront": prepare_waterfront, "proxy_sidewalks": prepare_proxy_sidewalks}.get(
        sys.argv[1], lambda s: sys.exit("rail / roads / waterfront / proxy_sidewalks"))(sys.argv[2])
