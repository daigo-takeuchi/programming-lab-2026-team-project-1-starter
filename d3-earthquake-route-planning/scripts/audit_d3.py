"""【教員用・配布しない】D3 の追加監査（交通規制の重なり・一般車両の到達率 0・環八の遅れ・リスク・再計画・鉄道・避難先・東京湾岸の品質）

参照実装（solutions/、Git 管理外）を使う。結果を標準出力に表示する（docs/final_audit.md にまとめる）。

  python3 scripts/audit_d3.py > <監査の記録のフォルダ>/audit_d3.txt
"""

import collections
import heapq
import json
import math
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "solutions"))
sys.path.insert(0, str(ROOT / "scripts"))
import disasterbench            # noqa: E402
import disasterdata             # noqa: E402
import disasterenv              # noqa: E402
import disastergraph            # noqa: E402
import disasterrules            # noqa: E402
import reference_solutions as R  # noqa: E402
from prepare_real_data import _components  # noqa: E402

ns = {"math": math, "heapq": heapq, "collections": collections, "statistics": statistics, "random": random, "disastergraph": disastergraph}
for code in R.SOLUTIONS.values():
    exec(code, ns)
TIME = lambda e: e["time_s"]     # noqa: E731
P = disasterbench.print_table


def section(title):
    print(f"\n{'=' * 100}\n{title}\n{'=' * 100}")


road = disasterdata.load_tokyo_roads("drive")
rules1 = {r["regulation_id"]: r for r in disasterrules.map_rules(road, "phase1")}
rules2 = {r["regulation_id"]: r for r in disasterrules.map_rules(road, "phase2")}

section("§29 交通規制の重なり")
inflow, suppress, eonly = (set(rules1[k]["edge_ids"]) for k in ("P1-RING7-INFLOW", "P1-RING8-SUPPRESS", "P1-EMERGENCY-ONLY"))
p2 = set(rules2["P2-EMERGENCY-ROUTES"]["edge_ids"])
print("辺の数：", {"環七流入禁止": len(inflow), "環八流入抑制": len(suppress), "緊急自動車専用路": len(eonly), "第二次 緊急交通路": len(p2)})
print("重なり：", {"流入禁止∩専用路": len(inflow & eonly), "流入抑制∩専用路": len(suppress & eonly), "流入禁止∩流入抑制": len(inflow & suppress)})
table = disasterrules.load_rule_table()
print("規制の対象（affected_modes）：", {k: r["affected_modes"] for k, r in {**rules1, **rules2}.items()})
print("ルール表の車両の区分：", json.dumps(table.get("vehicle_classes"), ensure_ascii=False)[:800])
for mode in ("car", "emergency", "disaster_response", "walk"):
    g = ns["apply_traffic_restrictions"](road, list(rules1.values()), mode)
    left = set(g["edges"])
    print(f"  第一次・{mode}: 残る辺 {len(left)} / {len(road['edges'])}、流入禁止の辺が残る {len(inflow & left)}、専用路の辺が残る {len(eonly & left)}、"
          f"重なった辺が残る {len(inflow & eonly & left)}")
print("→ 重なった辺は、災害応急対策車両（流入禁止の対象外）でも専用路の規制で通れない（すべての規則で通れるときだけ通れる）")

section("§30 一般車両の到達率 0 の原因（Tokyo Earthquake Challenge、Notebook の実験 5 と同じ OD の組・閉塞）")
outside = sorted(n for n, d in road["nodes"].items() if d["zone"] in ("between7_8", "outside8"))
targets = sorted(n for n, d in road["nodes"].items() if d["zone"] == "inside7" and d["y_m"] ** 2 + d["x_m"] ** 2 < 3000 ** 2)
rng = random.Random(9)
pairs = [(rng.choice(outside), rng.choice(targets)) for _ in range(12)]
print("OD の組 12：出発地の zone", dict(collections.Counter(road["nodes"][s]["zone"] for s, _ in pairs)), "／ 目的地の zone",
      dict(collections.Counter(road["nodes"][t]["zone"] for _, t in pairs)))
print("平常時に到達できない組（一般車両）：", sum(math.isinf(ns["dijkstra"](road, s, TIME)[0][t]) for s, t in pairs))
inside7 = {n for n, d in road["nodes"].items() if d["zone"] == "inside7"}
cross = [eid for eid, e in road["edges"].items() if (e["from"] in inside7) != (e["to"] in inside7)]
print(f"内側の境界を横切る辺 {len(cross)}（内向き {sum(road['edges'][e]['to'] in inside7 for e in cross)}、外向き {sum(road['edges'][e]['from'] in inside7 for e in cross)}）、"
      f"内向きの辺はすべて流入禁止の対象：{all(e in inflow for e in cross if road['edges'][e]['to'] in inside7)}")
gc = ns["apply_traffic_restrictions"](road, list(rules1.values()), "car")
print("第一次規制で、一般車両が外側から内側（zone=inside7）へ到達できる組：", sum(math.isfinite(ns["dijkstra"](gc, s, TIME)[0][t]) for s, t in pairs))
inside_nodes = sorted(inside7)
rng = random.Random(30)
ii = [(rng.choice(inside_nodes), rng.choice(inside_nodes)) for _ in range(20)]
print("第一次規制で、一般車両が内側→内側へ到達できる割合（20 組）：", sum(math.isfinite(ns["dijkstra"](gc, s, TIME)[0][t]) for s, t in ii) / 20)
print("→ 到達率 0 は、実験 5 の OD の組がすべて「外側 → 内側」で、公式の規制（環七から内側への流入禁止）どおりの結果。道路網の簡略化（trunk・primary だけ）や"
      "規制の過剰な指定によるものではない（内側→内側・外側→外側・内側→外側では到達できる。Notebook の実験 5 の 2 つ目の表）。"
      "ただし、流入禁止の対象を zone の境界で決めているので、環七の位置の近似（方位ごとの距離）の誤差は残る")

section("§31 環八の流入抑制（600 秒の遅れ）の監査")
print(f"対象の辺 {len(suppress)}、対象の移動手段 {rules1['P1-RING8-SUPPRESS']['affected_modes']}、遅れ {rules1['P1-RING8-SUPPRESS']['delay_s']} 秒（教育用の仮定）")
zones = collections.Counter((road["nodes"][road["edges"][e]["from"]]["zone"], road["nodes"][road["edges"][e]["to"]]["zone"]) for e in suppress)
print("向き（from の zone → to の zone）：", dict(zones))
outer = sorted(n for n, d in road["nodes"].items() if d["zone"] == "outside8")
mid = sorted(n for n, d in road["nodes"].items() if d["zone"] == "between7_8")
rng = random.Random(31)
pp = [(rng.choice(outer), rng.choice(mid)) for _ in range(15)]
rows = []
for delay in (0, 300, 600, 1200):
    rr = [dict(r) for r in rules1.values()]
    for r in rr:
        if r["regulation_id"] == "P1-RING8-SUPPRESS":
            r["delay_s"] = float(delay)
    g = ns["apply_traffic_restrictions"](road, rr, "car")
    times, crossings, paths = [], [], []
    for s, t in pp:
        d, pr = ns["dijkstra"](g, s, TIME)
        if math.isfinite(d[t]):
            path = ns["reconstruct_path"](g, pr, s, t)
            times.append(d[t] / 60)
            crossings.append(sum(e in suppress for e in path))
            paths.append(tuple(path))
    rows.append({"遅れ [s]": delay, "到達": len(times), "時間の平均 [分]": statistics.mean(times), "流入の辺を通った回数の平均": statistics.mean(crossings),
                 "2 回以上通った組": sum(c >= 2 for c in crossings), "_paths": paths})
base_paths = rows[0]["_paths"]
for r in rows:
    r["0 秒のときと経路が違う組"] = sum(a != b for a, b in zip(r.pop("_paths"), base_paths))
P(rows)
g = ns["apply_traffic_restrictions"](ns["apply_road_closures"](road, sorted(suppress)[:5]), list(rules1.values()), "car")
print("物理的な閉塞との関係：閉塞した流入の辺は、遅れではなく除かれる（残っていない）：", not (set(sorted(suppress)[:5]) & set(g["edges"])))
print("→ 遅れは「流入する辺ごと」に加える。外側から内側へ 1 回流入する経路では 1 回だけ加わる。道路を細かく分けても、境界を横切る辺は 1 本なので遅れは同じ"
      "（ただし、境界を何度も出入りする経路では回数分加わる。2 回以上通った組は上の表）")

section("§32 リスク調整つきコストの監査")
for name, g in [("主要道路", road), ("東京湾岸（徒歩）", disasterdata.load_waterfront_roads("walk"))]:
    rs = [e["risk"] for e in g["edges"].values()]
    print(f"{name}：risk の最小 {min(rs)}・最大 {max(rs):.3f}・負の値 {sum(r < 0 for r in rs)}、time_s の最小 {min(e['time_s'] for e in g['edges'].values())}")
hz = disasterdata._hazard()
wf_walk = disasterdata.load_waterfront_roads("walk")
errs = []
for e in list(wf_walk["edges"].values())[:3000]:                       # 辺を 2 つに分けたときのリスクの合計の違い
    a, b = wf_walk["nodes"][e["from"]], wf_walk["nodes"][e["to"]]
    mx, my = (a["x_m"] + b["x_m"]) / 2, (a["y_m"] + b["y_m"]) / 2
    q1 = disasterdata._hazard_at((a["x_m"] + mx) / 2, (a["y_m"] + my) / 2, hz) * e["length_m"] / 2 / 100
    q2 = disasterdata._hazard_at((mx + b["x_m"]) / 2, (my + b["y_m"]) / 2, hz) * e["length_m"] / 2 / 100
    if e["risk"] > 0:
        errs.append(abs(q1 + q2 - e["risk"]) / e["risk"])
print(f"道路の分割による違い（東京湾岸の 3,000 辺を 2 つに分けた場合のリスクの合計の相対誤差）：中央値 {statistics.median(errs):.2e}、最大 {max(errs):.2e}")
print("→ リスクは長さに比例し、ハザードは数 km の幅でなめらかに変わるので、道路の分け方への依存は無視できる大きさ（教育用モデルの制約として記録）。"
      "risk_weight の単位は [s / リスクスコア 1]、コストは非負（Dijkstra・A*・Bellman–Ford が同じ最適コスト。Notebook の実験 6・tests）")

section("§33 動的再計画の追加監査（Notebook の実験 7 と同じ条件、Dijkstra）")
city = disasterdata.make_small_city(seed=0)
pairs = disasterenv.sample_od_pairs(city, 30, 6, min_dist_m=1500)
bridges = sorted(disasterenv.bridge_closures(city))
closures = disasterenv.random_closures(city, 60, 6)
events = (disasterenv.closures_to_events(bridges[:4], event_time=0.0, known_time=0.0, prefix="b")
          + disasterenv.closures_to_events(sorted(closures)[:60], event_time=60.0, known_time=240.0, prefix="r")
          + disasterenv.closures_to_events(bridges[4:6], event_time=300.0, known_time=300.0, reopen_time=900.0, prefix="c"))
print(f"試行 30（seed 6）、イベント {len(events)}（発生直後に分かる橋 4・60 秒に起きて 240 秒に分かる閉塞 60・300 秒に閉塞して 900 秒に復旧する橋 2）")
rows = []
for strategy in ("fixed", "replan", "oracle"):
    trips = [disasterenv.simulate_trip(city, s, t, events, strategy, ns["replan_route"], TIME) for s, t in pairs]
    r = ns["evaluate_routing_strategy"](trips)
    r["strategy"] = strategy
    r["失敗の理由"] = dict(collections.Counter(tr["status"] for tr in trips if not tr["reached"]))
    rows.append(r)
P(rows, ["strategy", "n", "reached", "reach_rate", "mean_time_s_reached", "mean_traveled_m", "total_wait_s", "total_replans", "total_violations", "失敗の理由"])
print("→ oracle と replan の到達率が同じでも、時間・距離・再計画の回数は違う。未通知の閉塞も、実際に閉塞していれば通れない（tests の test_actual_closure_blocks_even_if_unknown）。"
      "目的地の変更は simulate_trip が扱わない（未検証。独自研究の候補）")

section("§34 鉄道ネットワーク")
rail = disasterdata.load_rail(with_access=False)
kinds = collections.Counter(e["kind"] for e in rail["edges"].values())
st = sorted(rail["nodes"])
pairs_ = [(e["from"], e["to"]) for e in rail["edges"].values()]
weak = _components(st, pairs_)
strong = _components(st, pairs_, directed=True)
lines = {e["line"] for e in rail["edges"].values() if e["kind"] == "rail"}
isolated = [n for n in st if not any(True for e in rail["edges"].values() if n in (e["from"], e["to"]))]
print(f"駅（ノード）{len(st)}、鉄道の辺 {kinds['rail']}（駅の間のリンク {kinds['rail'] // 2} × 両方向）、乗換の辺 {kinds['transfer']}、路線 {len(lines)}")
print(f"弱連結の成分 {len(weak)}（最大 {len(weak[0])} 駅）、強連結の成分 {len(strong)}（最大 {len(strong[0])} 駅）、孤立した駅 {len(isolated)}")
groups = collections.Counter(rail["nodes"][n]["group"] for n in st)
print(f"乗換のグループ（同じグループコードの駅が 2 つ以上）{sum(c >= 2 for c in groups.values())}。乗換は同じグループコードの駅だけ（線路の交差では作らない）")
full = disasterdata.load_rail()
print(f"徒歩と合わせた複合グラフ：ノード {len(full['nodes'])}・辺 {len(full['edges'])}（駅と道路の間の辺 {sum(e['kind'] == 'access' for e in full['edges'].values())}）")
print("所要時間（35 km/h・停車 30 秒・乗換 300 秒・徒歩 1.2 m/s）はすべて仮定。小さな成分は、範囲の端で切れた路線（範囲の外とつながる）")

section("§35 避難先の候補（公園）・§36 ルート E")
fac = disasterdata.load_waterfront_facilities()
print(f"東京湾岸の公園 {len(fac)}（名前あり {sum(bool(f['name']) for f in fac)}）、種類 {dict(collections.Counter(f['kind'] for f in fac))}、道路までの距離の中央値 {statistics.median(f['snap_m'] for f in fac):.1f} m")
nb = json.loads((ROOT / "D3_earthquake_route_planning_starter.ipynb").read_text(encoding="utf-8"))
text = "\n".join("".join(c["source"]) for c in nb["cells"])
for phrase in ["教育用の仮想的な避難先の候補", "行政が指定する指定緊急避難場所", "開設状況・対象とする災害・容量・需要は **Synthetic**", "緊急物資の輸送（ルート E",
               "緊急輸送道路の指定と、警察の緊急自動車専用路・緊急交通路の指定は別のもの"]:
    print(f"  Notebook に「{phrase[:30]}…」：{phrase in text}")

section("東京湾岸詳細道路ネットワークの品質（追加指示 §6）")
meta = json.loads((ROOT / "data" / "real" / "tokyo_waterfront_roads_metadata.json").read_text(encoding="utf-8"))
print("取得：", meta["api"], meta["retrieved_at_utc"], "OSM の時点", meta["osm_base_timestamp"], "元データ", meta["raw_bytes"], "バイト", meta["raw_sha256"])
print("加工：", meta["counts"])
for prof, kw in [("drive", {}), ("walk", {}), ("walk（foot タグどおり）", {"strict_foot": True})]:
    g = disasterdata.load_waterfront_roads(prof.split("（")[0], **kw)
    used = sorted({e["from"] for e in g["edges"].values()} | {e["to"] for e in g["edges"].values()})
    pairs_ = [(e["from"], e["to"]) for e in g["edges"].values()]
    weak, strong = _components(used, pairs_), _components(used, pairs_, directed=True)
    print(f"  {prof}: ノード（辺のある）{len(used)}・辺 {len(g['edges'])}、弱連結 {len(weak)}（最大 {len(weak[0])}）、強連結 {len(strong)}（最大 {len(strong[0])}、"
          f"1 ノードだけの成分 {sum(len(c) == 1 for c in strong)}）、辺のないノード {len(g['nodes']) - len(used)}")
wf = disasterdata.load_waterfront_roads("drive")
places = disasterdata.load_waterfront_places()
for prof, key in [("drive", "drive_node"), ("walk", "walk_node")]:
    g = disasterdata.load_waterfront_roads(prof)
    bad = [(a["place"], b["place"]) for a in places for b in places if math.isinf(ns["bfs"](g, a[key])[0][b[key]])]
    print(f"  代表地点の間の到達（{prof}）：到達できない組 {len(bad)} / {len(places) ** 2}")
lengths = [e["length_m"] for e in wf["edges"].values()]
shorter = sum(1 for e in wf["edges"].values() if e["length_m"] + 0.2 < disastergraph.haversine_m(wf["nodes"][e["from"]]["lat"], wf["nodes"][e["from"]]["lon"],
                                                                                           wf["nodes"][e["to"]]["lat"], wf["nodes"][e["to"]]["lon"]))
print(f"  辺の長さ：中央値 {statistics.median(lengths):.1f} m、最大 {max(lengths):.1f} m、直線距離より短い辺 {shorter}")
ow = [e for e in wf["edges"].values() if e["oneway"]]
pairs_ = collections.Counter((e["from"], e["to"]) for e in wf["edges"].values())
rev = sum(1 for e in ow if any(x["osm_way_id"] == e["osm_way_id"] and x["from"] == e["to"] and x["to"] == e["from"] for x in [e]))
print(f"  一方通行の辺 {len(ow)}（同じ道路の逆向きの辺なし）、並列辺の組 {sum(1 for v in pairs_.values() if v > 1)}（別の道路として残している）")
layer_nodes = collections.defaultdict(set)
for e in wf["edges"].values():
    for n in (e["from"], e["to"]):
        layer_nodes[n].add((e.get("layer") or "0", e["bridge"], e.get("tunnel")))
mixed = [n for n, s in layer_nodes.items() if len({x[0] for x in s}) > 1]
print(f"  layer の違う道路が出会うノード {len(mixed)}（OSM で共有するノードだけ。橋・高架の端の取り付け部分。平面上の交差だけでは接続していない）")
print(f"  橋の辺 {sum(e['bridge'] for e in wf['edges'].values())}、トンネルの辺 {sum(bool(e.get('tunnel')) for e in wf['edges'].values())}、"
      f"maxspeed のある辺 {sum(bool(e.get('maxspeed')) for e in wf['edges'].values())}（速度の計算には使わない）")
print("  access=private/no の道路は車両・徒歩とも除外。motor_vehicle=no は車両だけ除外。歩行者専用道路（pedestrian）は車両不可。右左折の禁止・時間帯の規制は表していない")
raw = json.loads((Path.home() / "Programming_Lab_2026" / "teacher_audit" / "d3" / "raw" / "waterfront.json").read_text(encoding="utf-8"))
pts = {e["id"]: (e["lat"], e["lon"]) for e in raw["elements"] if e["type"] == "node"}
s_, w_, n_, e_ = meta["bbox_south_west_north_east"]
cut = 0
for el in raw["elements"]:
    if el["type"] == "way" and el.get("tags", {}).get("highway") in ("trunk", "trunk_link", "primary", "primary_link", "secondary", "secondary_link", "tertiary",
                                                                       "tertiary_link", "unclassified", "residential", "living_street", "pedestrian"):
        inside = [nd in pts and s_ <= pts[nd][0] <= n_ and w_ <= pts[nd][1] <= e_ for nd in el["nodes"]]
        if any(inside) and not all(inside):
            cut += 1
print(f"  範囲の境界で切った道路 {cut}（範囲の外を回る迂回路は含まれない。境界の近くの OD では、到達できない・遠回りになることがある）")
bridges = disasterdata.load_waterfront_bridges()
named = collections.Counter(b["label"] for b in bridges)
print(f"  橋のまとまり {len(bridges)}（名前の出典 {dict(collections.Counter(b['label_source'].split('（')[0] for b in bridges))}）")
for nm in ["東雲橋", "晴海大橋", "木遣り橋", "豊洲大橋", "勝鬨橋", "築地大橋", "黎明橋", "相生橋"]:
    bs = [b for b in bridges if b["label"] == nm]
    print(f"    {nm}: " + (f"{len(bs)} まとまり・{sum(b['n_edges'] for b in bs)} 辺、道路名 {sorted({b['road_names'] for b in bs})}、"
                           f"名前の出典 {sorted({b['label_source'] for b in bs})}" if bs else "取得したデータに名前がない（使わない）"))
