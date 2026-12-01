"""D3：大震災発生時の交通規制（公式の規制の構造化ルール表）を道路網の辺に対応づける（【教員提供コード】このファイルは編集しなくてよい）

  load_rule_table()                         : data/official/keishicho_earthquake_rules.json（警視庁の公表内容を、教材の作成者が構造化したもの）
  map_rules(graph, scenario, national_routes=None) : 規制のシナリオ → 辺の規制のリスト（学生の apply_traffic_restrictions の入力）
      scenario："normal"（規制なし）・"phase1"（第一次交通規制）・"phase2"（第二次交通規制の一部が発動した想定）
      national_routes：第二次で緊急交通路に指定される国道の番号（省略時はルール表の既定。**シナリオの仮定**）
  rule_summary(rules)                       : 規制ごとの辺の数・対象の移動手段・対応づけの信頼度

■ 辺の規制の形（学生の関数と共通）
  {"regulation_id", "phase", "type": "prohibit" | "delay", "edge_ids": [...], "affected_modes": [...],
   "delay_s"（type が delay のとき）, "mapping_confidence", "scenario_assumption"}
  - prohibit：affected_modes の移動手段は、その辺を通れない（通行禁止。非常に大きなコストを付けるのとは違う）
  - delay   ：affected_modes の移動手段は、その辺の所要時間に delay_s を加える（「流入抑制」の教育用の近似）

■ 何を表しているか（docs ではなく README・Notebook 第6章に説明）
  - 環状七号線は**閉鎖しない**。「環七から内側へ流入する辺」だけを一般車両に禁止する（環七に沿った移動・外側へ出る移動は禁止しない）。
  - 環状八号線の「流入抑制」は禁止ではなく、遅れとして近似する（数値は仮定）。
  - 道路の物理的な閉塞（災害シナリオ）と、法的な規制は**別のもの**として扱う（閉塞は緊急自動車も通れない）。
  - 対応づけは、OSM の道路の名前・番号と、環状線からの方位ごとの距離による近似。公式の規制図と完全には一致しない（mapping_confidence）。
"""

import copy
import json
from pathlib import Path

RULE_FILE = Path(__file__).resolve().parent / "data" / "official" / "keishicho_earthquake_rules.json"
INSIDE_RING8 = {"inside7", "ring7", "between7_8", "ring8"}


def load_rule_table():
    return json.loads(RULE_FILE.read_text(encoding="utf-8"))


def _zones(graph, eid):
    e = graph["edges"][eid]
    return graph["nodes"][e["from"]].get("zone", ""), graph["nodes"][e["to"]].get("zone", "")


def _refs(e):
    return set((e.get("ref") or "").split(";")) - {""}


def ring7_inflow_edges(graph):
    return sorted(eid for eid in graph["edges"] if _zones(graph, eid)[1] == "inside7" and _zones(graph, eid)[0] != "inside7")


def ring8_inflow_edges(graph):
    out = []
    for eid in graph["edges"]:
        zf, zt = _zones(graph, eid)
        if zf in ("outside8", "ring8") and zt in ("between7_8", "ring7", "inside7"):
            out.append(eid)
    return sorted(out)


def emergency_only_edges(graph, table):
    rule = next(r for r in table["rules"] if r["regulation_id"] == "P1-EMERGENCY-ONLY")
    refs = {rt["osm"]["ref"] for rt in rule["routes"] if isinstance(rt["osm"], dict) and "ref" in rt["osm"]}
    names = {n for rt in rule["routes"] if isinstance(rt["osm"], dict) for n in rt["osm"].get("name", [])}
    out = []
    for eid, e in graph["edges"].items():
        hit = (e.get("road_type") in ("trunk", "trunk_link") and _refs(e) & refs) or e.get("name") in names
        if hit and _zones(graph, eid)[1] == "inside7":
            out.append(eid)
    return sorted(out)


def emergency_route_edges(graph, national_routes):
    out = []
    for eid, e in graph["edges"].items():
        if e.get("road_type") in ("trunk", "trunk_link") and _refs(e) & set(national_routes) and _zones(graph, eid)[1] in INSIDE_RING8:
            out.append(eid)
    return sorted(out)


def map_rules(graph, scenario="phase1", national_routes=None):
    """規制のシナリオ → 辺の規制のリスト（graph は load_tokyo_roads("drive") の主要道路網。zone・ref・name を使う）"""
    if scenario not in ("normal", "phase1", "phase2"):
        raise ValueError("scenario は 'normal'・'phase1'・'phase2'")
    if scenario == "normal":
        return []
    table = load_rule_table()
    by_id = {r["regulation_id"]: r for r in table["rules"]}

    def rule(rid, typ, edges, modes, **kw):
        src = by_id[rid]
        return dict({"regulation_id": rid, "phase": src["phase"], "type": typ, "edge_ids": edges, "affected_modes": modes,
                     "mapping_confidence": src["mapping_confidence"], "scenario_assumption": src["scenario_assumption"]}, **kw)
    rules = [rule("P1-RING7-INFLOW", "prohibit", ring7_inflow_edges(graph), ["car"]),
             rule("P1-RING8-SUPPRESS", "delay", ring8_inflow_edges(graph), ["car"], delay_s=float(by_id["P1-RING8-SUPPRESS"]["delay_s"]))]
    emergency_only = emergency_only_edges(graph, table)
    if scenario == "phase1":
        rules.append(rule("P1-EMERGENCY-ONLY", "prohibit", emergency_only, ["car", "disaster_response"]))
    else:
        routes = by_id["P2-EMERGENCY-ROUTES"]["scenario_default_routes"] if national_routes is None else list(national_routes)
        edges = sorted(set(emergency_only) | set(emergency_route_edges(graph, routes)))
        rules.append(rule("P2-EMERGENCY-ROUTES", "prohibit", edges, ["car"], national_routes=routes))
    return copy.deepcopy(rules)


def rule_summary(rules):
    return [{"regulation_id": r["regulation_id"], "phase": r["phase"], "type": r["type"], "edges": len(r["edge_ids"]),
             "affected_modes": ",".join(r["affected_modes"]), "delay_s": r.get("delay_s"), "confidence": r["mapping_confidence"]}
            for r in rules]
