"""【教員用・配布しない】実データの小さな抜粋を作る（取得済みの元ファイルを読む。ネットワークには接続しない）

  python3 scripts/prepare_real_data.py rail  <N02 の GeoJSON のフォルダ>
  python3 scripts/prepare_real_data.py roads <Overpass の JSON のフォルダ>（macro.json・detail.json）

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


if __name__ == "__main__":
    {"rail": prepare_rail, "roads": prepare_roads}.get(sys.argv[1], lambda s: sys.exit("rail / roads"))(sys.argv[2])
