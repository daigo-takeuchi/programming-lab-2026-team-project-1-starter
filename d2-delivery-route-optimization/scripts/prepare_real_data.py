"""【教員用・配布しない】実データの小規模な抜粋を作る（ネットワークには接続しない。取得済みの元ファイルを読む）

  python3 scripts/prepare_real_data.py amazon <元ファイルのフォルダ>
  python3 scripts/prepare_real_data.py drone  <元ファイルのフォルダ>   （parameters.csv と flights/<n>.csv）
  python3 scripts/prepare_real_data.py osm    <元ファイルのフォルダ>   （Overpass の JSON と retrieved_at.txt）

元ファイルの取得方法・取得日・SHA-256 は data/dataset_sources.md に記録する。
"""

import csv
import datetime
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EARTH_R = 6_371_008.8   # 平均地球半径 [m]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def haversine_m(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_R * math.asin(math.sqrt(a))


def local_xy_m(lat, lon, lat0, lon0):
    """基準点 (lat0, lon0) のまわりの平面座標（正距円筒図法の近似、狭い範囲だけで使う）[m]"""
    x = math.radians(lon - lon0) * EARTH_R * math.cos(math.radians(lat0))
    y = math.radians(lat - lat0) * EARTH_R
    return x, y


# ---------------------------------------------------------------- Amazon
AMAZON_ROUTES = ["RouteID_e6687a05", "RouteID_a8f0009d", "RouteID_d1a8c3dd"]   # 先頭の一致で選ぶ（DSE4・DLA8・DBO2）


def _utc_seconds(date, hms):
    return datetime.datetime.fromisoformat(f"{date}T{hms}").replace(tzinfo=datetime.timezone.utc).timestamp()


def prepare_amazon(src):
    src = Path(src)
    routes = json.loads((src / "new_route_data.json").read_text())
    packages = json.loads((src / "new_package_data.json").read_text())
    times = json.loads((src / "new_travel_times.json").read_text())
    actual = json.loads((src / "new_actual_sequences.json").read_text())
    out = []
    for prefix in AMAZON_ROUTES:
        rid = next(k for k in routes if k.startswith(prefix))
        r = routes[rid]
        stops = r["stops"]
        station = next(s for s, v in stops.items() if v["type"] == "Station")
        lat0, lon0 = stops[station]["lat"], stops[station]["lng"]
        order = sorted(stops, key=lambda s: (s != station, s))          # 拠点を先頭、ほかは ID の昇順
        depart = _utc_seconds(r["date_YYYY_MM_DD"], r["departure_time_utc"])
        rows = []
        for s in order:
            v = stops[s]
            x, y = local_xy_m(v["lat"], v["lng"], lat0, lon0)
            pk = packages[rid].get(s, {})
            starts, ends, service, volume = [], [], 0.0, 0.0
            for p in pk.values():
                tw = p["time_window"]
                if isinstance(tw.get("start_time_utc"), str) and isinstance(tw.get("end_time_utc"), str):
                    starts.append(_utc_seconds(*tw["start_time_utc"].split(" ")) - depart)
                    ends.append(_utc_seconds(*tw["end_time_utc"].split(" ")) - depart)
                service += p["planned_service_time_seconds"]
                d = p["dimensions"]
                volume += d["depth_cm"] * d["height_cm"] * d["width_cm"]
            rows.append({"stop_id": s, "type": v["type"], "zone_id": v["zone_id"] if isinstance(v["zone_id"], str) else None,
                         "x_km": round(x / 1000, 4), "y_km": round(y / 1000, 4), "n_packages": len(pk),
                         "volume_cm3": round(volume, 1), "service_time_s": round(service, 1),
                         "earliest_s": round(max(starts), 1) if starts else None,
                         "latest_s": round(min(ends), 1) if ends else None})
        idx = {s: i for i, s in enumerate(order)}
        matrix = [[round(times[rid][a][b], 1) for b in order] for a in order]
        seq = sorted(actual[rid]["actual"], key=lambda s: actual[rid]["actual"][s])
        out.append({"route_id": rid, "station_code": r["station_code"], "date": r["date_YYYY_MM_DD"],
                    "departure_time_utc": r["departure_time_utc"], "executor_capacity_cm3": r["executor_capacity_cm3"],
                    "route_score": r.get("route_score"), "stops": rows,
                    "actual_sequence": [idx[s] for s in seq], "travel_time_s": matrix})
    meta = {"dataset": "Amazon Last Mile Routing Research Challenge (2021) — 小規模な抜粋",
            "license": "CC BY-NC 4.0（https://creativecommons.org/licenses/by-nc/4.0/）",
            "source_files": {f: sha256(src / f) for f in ["new_route_data.json", "new_package_data.json",
                                                         "new_travel_times.json", "new_actual_sequences.json"]},
            "changes": "3 ルートを抜き出し、緯度経度を拠点からの相対的な平面座標 [km] に変換して元の緯度経度を削除、"
                       "荷物を地点ごとに集計（個数・体積・計画サービス時間の合計、時間帯は全荷物の共通部分）、"
                       "時刻を出発時刻からの秒に変換、移動時間を 0.1 秒に丸めた",
            "routes": out}
    path = DATA / "real" / "amazon" / "amazon_routes_small.json"
    path.write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(path, path.stat().st_size, "bytes", [len(r["stops"]) for r in out])


# ---------------------------------------------------------------- Drone
def prepare_drone(src):
    src = Path(src)
    params = {int(r["flight"]): r for r in csv.DictReader(open(src / "parameters.csv"))}
    rows = []
    for f in sorted(int(p.stem) for p in (src / "flights").glob("*.csv")):
        data = list(csv.DictReader(open(src / "flights" / f"{f}.csv")))
        t = [float(r["time"]) for r in data]
        p = [float(r["battery_voltage"]) * float(r["battery_current"]) for r in data]   # 電力 [W] = 電圧 [V] × 電流 [A]
        energy_j = sum((t[i + 1] - t[i]) * (p[i] + p[i + 1]) / 2 for i in range(len(t) - 1))   # 台形則で時間積分 [J]
        dist = sum(haversine_m(float(a["position_y"]), float(a["position_x"]), float(b["position_y"]), float(b["position_x"]))
                   for a, b in zip(data, data[1:]))
        pr = params[f]
        rows.append({"flight": f, "route": pr["route"], "speed_mps": float(pr["speed"]), "payload_g": float(pr["payload"]),
                     "altitude_m": int(pr["altitude"]), "date": pr["date"], "duration_s": round(t[-1] - t[0], 1),
                     "horizontal_distance_m": round(dist, 1), "energy_Wh": round(energy_j / 3600, 3),
                     "mean_power_W": round(energy_j / (t[-1] - t[0]), 1),
                     "mean_wind_mps": round(statistics.mean(float(r["wind_speed"]) for r in data), 2), "samples": len(data)})
    path = DATA / "real" / "drone" / "drone_flights_summary.csv"
    with open(path, "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(path, len(rows), "flights")
    ex = 148
    data = list(csv.DictReader(open(src / "flights" / f"{ex}.csv")))
    path2 = DATA / "real" / "drone" / f"drone_flight_{ex}_1hz.csv"
    with open(path2, "w", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp)
        w.writerow(["time_s", "battery_voltage_V", "battery_current_A", "altitude_m_rel", "wind_speed_mps"])
        z0, nxt = float(data[0]["position_z"]), 0.0
        for r in data:
            if float(r["time"]) + 1e-9 >= nxt:
                w.writerow([round(float(r["time"]), 2), round(float(r["battery_voltage"]), 3), round(float(r["battery_current"]), 3),
                            round(float(r["position_z"]) - z0, 2), round(float(r["wind_speed"]), 2)])
                nxt += 1.0
    print(path2, "flight", ex)
    print({f: sha256(src / "flights" / f"{f}.csv")[:12] for f in sorted(int(p.stem) for p in (src / "flights").glob("*.csv"))})
    print("parameters.csv", sha256(src / "parameters.csv"))

# ---------------------------------------------------------------- OpenStreetMap（日本橋周辺の車道）
OSM_BBOX = (35.6800, 139.7720, 35.6880, 139.7820)     # 南・西・北・東（Overpass の問い合わせと同じ）
EXCLUDE_SERVICE = {"parking_aisle", "driveway", "drive-through"}
FORWARD = {"yes", "true", "1"}


def _strongly_connected(nodes, adj):
    """Kosaraju 法（反復）で、最大の強連結成分のノード集合を返す"""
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
    radj = {}
    for u in nodes:
        for v in adj.get(u, ()):
            radj.setdefault(v, []).append(u)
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


def prepare_osm(src):
    src = Path(src)
    raw = json.loads((src / "nihonbashi.json").read_text(encoding="utf-8"))
    retrieved = (src / "retrieved_at.txt").read_text().strip()
    s, w, n, e = OSM_BBOX
    lat0, lon0 = (s + n) / 2, (w + e) / 2
    nodes = {el["id"]: (el["lat"], el["lon"]) for el in raw["elements"] if el["type"] == "node"}
    inside = {k for k, (la, lo) in nodes.items() if s <= la <= n and w <= lo <= e}
    ways, excluded = [], {"access": 0, "service": 0}
    for el in raw["elements"]:
        if el["type"] != "way":
            continue
        t = el["tags"]
        if t.get("access") in ("private", "no") or t.get("motor_vehicle") in ("private", "no"):
            excluded["access"] += 1; continue
        if t.get("service") in EXCLUDE_SERVICE:
            excluded["service"] += 1; continue
        # 範囲の外のノードで道路を切る（範囲の中の連続した部分だけを使う）
        part = []
        for nd in el["nodes"] + [None]:
            if nd is not None and nd in inside:
                part.append(nd)
            else:
                if len(part) >= 2:
                    ways.append((el["id"], t, part))
                part = []
    use = {}
    for _, _, ns in ways:
        for i, nd in enumerate(ns):
            use[nd] = use.get(nd, 0) + (2 if i in (0, len(ns) - 1) else 1)
    key = {nd for nd, c in use.items() if c >= 2}          # 交差点・端点（道路の途中の形状点は辺の長さに含める）
    edges, parallel = {}, 0
    for wid, t, ns in ways:
        hw = t.get("highway") + ("_alley" if t.get("service") == "alley" else "")
        ow = t.get("oneway", "no")
        directions = [1] if ow in FORWARD else [-1] if ow == "-1" else [1, -1]
        seg_start, length = ns[0], 0.0
        for a, b in zip(ns, ns[1:]):
            length += haversine_m(*nodes[a], *nodes[b])
            if b in key:
                for d in directions:
                    u, v = (seg_start, b) if d == 1 else (b, seg_start)
                    if u == v:
                        continue
                    rec = {"from": u, "to": v, "length_m": round(length, 2), "highway": hw,
                           "oneway": len(directions) == 1, "osm_way_id": wid, "name": t.get("name", "")}
                    if (u, v) in edges:
                        parallel += 1
                        if rec["length_m"] >= edges[(u, v)]["length_m"]:
                            continue          # 同じ 2 つの交差点を結ぶ道路が複数あれば、短い方を使う（定義）
                    edges[(u, v)] = rec
                seg_start, length = b, 0.0
    adj = {}
    for (u, v) in edges:
        adj.setdefault(u, []).append(v)
    all_nodes = sorted({u for u, _ in edges} | {v for _, v in edges})
    scc = _strongly_connected(all_nodes, adj)
    kept = {k: r for k, r in edges.items() if k[0] in scc and k[1] in scc}
    out = DATA / "real" / "japan"
    with open(out / "nihonbashi_nodes.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.writer(fp)
        wr.writerow(["node_id", "lat", "lon", "x_m", "y_m"])
        for nd in sorted(scc):
            la, lo = nodes[nd]
            x, y = local_xy_m(la, lo, lat0, lon0)
            wr.writerow([nd, f"{la:.7f}", f"{lo:.7f}", round(x, 2), round(y, 2)])
    with open(out / "nihonbashi_edges.csv", "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=["from", "to", "length_m", "highway", "oneway", "osm_way_id", "name"])
        wr.writeheader()
        for k in sorted(kept):
            wr.writerow(kept[k])
    meta = {"area": "東京都中央区 日本橋周辺（約 0.9 km × 0.9 km）", "bbox_south_west_north_east": list(OSM_BBOX),
            "projection_origin_lat_lon": [lat0, lon0],
            "retrieved_at_utc": retrieved, "osm_base_timestamp": raw.get("osm3s", {}).get("timestamp_osm_base"),
            "source": "OpenStreetMap（Overpass API、overpass-api.de）",
            "attribution": "© OpenStreetMap contributors（https://www.openstreetmap.org/copyright）",
            "license": "Open Database License (ODbL) 1.0（https://opendatacommons.org/licenses/odbl/1-0/）",
            "query_highway_types": "trunk, trunk_link, primary, primary_link, secondary, secondary_link, tertiary, tertiary_link, "
                                   "unclassified, residential, living_street, service",
            "raw_sha256": sha256(src / "nihonbashi.json"),
            "processing": ["範囲の外のノードで道路を切った（範囲の境界の外を通る迂回路は含まれない）",
                           "access・motor_vehicle が private / no の道路、service が parking_aisle / driveway / drive-through の道路を除いた",
                           "交差点・端点だけをノードにし、途中の形状点の間の Haversine 距離の合計を辺の長さ [m] にした",
                           "oneway=yes/true/1 は順方向だけ、oneway=-1 は逆方向だけ、それ以外は両方向の辺にした",
                           "同じ 2 つのノードを同じ向きに結ぶ辺が複数あれば、短い方を残した",
                           "互いに行き来できる最大の部分（強連結成分）だけを残した"],
            "counts": {"ways_used": len(ways), "excluded_ways": excluded, "parallel_edges_merged": parallel,
                       "nodes_before_scc": len(all_nodes), "edges_before_scc": len(edges),
                       "nodes": len(scc), "edges": len(kept), "oneway_edges": sum(r["oneway"] for r in kept.values())},
            "limitations": "OpenStreetMap の情報は、実際の通行の可否・交通規制・道路の現状を保証しない。右左折の禁止・時間帯の規制・"
                           "道路の幅は反映していない。実際の車両やロボットの案内・安全制御には使わない。"}
    (out / "nihonbashi_metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(meta["counts"])


if __name__ == "__main__":
    {"amazon": prepare_amazon, "drone": prepare_drone, "osm": prepare_osm}.get(sys.argv[1], lambda s: sys.exit("amazon / drone / osm"))(sys.argv[2])
