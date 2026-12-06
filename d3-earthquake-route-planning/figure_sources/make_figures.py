"""【教員用】D3 の図表（v1.3 Visual Learning Edition、Phase 1 試作）を作り、figure_manifest.json を更新する

Phase 1.2（v1.2-candidate、2026-12-05）：可読性の改訂。画像は幅 1000 px の縦の構成にし、文字を大きくした（vlstyle.FS）。
長い説明・Python の辞書・○×の表は画像から Markdown のキャプションへ移した（コピー・検索ができる）。データと計算は変えていない。

- 学生の関数（solutions/ を含む）は使わない。データの読み込みと交通規制の対応づけは、教員提供のモジュール
  （disasterdata・disasterrules）を使い、Notebook の処理と食い違わないようにする。
- 地図は教材の実データ（OpenStreetMap 由来、緯度経度あり）だけで描く。県境・川・海岸線のデータは教材にないので描かない
  （新しい GIS データは取得しない）。
- 経路の比較（D3-Fig05）は、図を作るための単純な Dijkstra 法（このファイルの中）で計算する。Notebook の実験・動作確認で
  使っていない OD（有明 → 新富町）と、架空の閉塞を使う。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 c1-web-attack-detection/.venv/bin/python d3-earthquake-route-planning/figure_sources/make_figures.py
"""
from __future__ import annotations

import heapq
import math
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.path.insert(0, str(TOPIC))
sys.dont_write_bytecode = True

import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402
import disasterdata  # noqa: E402  教員提供コード
import disasterrules  # noqa: E402  教員提供コード
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib import patheffects as pe  # noqa: E402

NOT_FOR_EVAC_2 = "教材用の図です。実際の避難・通行の\n判断には使わないでください。"

FIG = TOPIC / "figures"
LAT0, LON0 = 35.6812, 139.7671          # 東京駅付近（教材の局所座標の原点と同じ）
KX = 111.32 * math.cos(math.radians(LAT0))
KY = 110.57
OSM = "© OpenStreetMap contributors（ODbL 1.0）"
NOT_FOR_EVAC = "教材用の図です。実際の避難・通行の判断には使わないでください。"


def xy(lat, lon):
    return (lon - LON0) * KX, (lat - LAT0) * KY


def edge_xy(g, e):
    a, b = g["nodes"][e["from"]], g["nodes"][e["to"]]
    return xy(a["lat"], a["lon"]), xy(b["lat"], b["lon"])


def draw_edges(ax, g, eids, color, lw, ls="-", z=1, alpha=1.0):
    from matplotlib.collections import LineCollection
    segs = [edge_xy(g, g["edges"][i]) for i in eids]
    ax.add_collection(LineCollection(segs, colors=color, linewidths=lw, linestyles=ls, zorder=z, alpha=alpha, capstyle="round"))


def draw_casing(ax, g, eids, color, outer=4.6, inner=1.6, z=3):
    """二重線（白抜き）：色だけでなく線の形で区別する。短い辺の集まりでも破線のように途切れない"""
    from matplotlib.collections import LineCollection
    segs = [edge_xy(g, g["edges"][i]) for i in eids]
    lc = LineCollection(segs, colors="white", linewidths=inner, zorder=z, capstyle="round",
                        path_effects=[pe.Stroke(linewidth=outer, foreground=color), pe.Normal()])
    ax.add_collection(lc)


def casing_handle(color, label, outer=4.6, inner=1.6):
    return Line2D([], [], color="white", lw=inner, label=label, path_effects=[pe.Stroke(linewidth=outer, foreground=color), pe.Normal()])


def refs(e):
    return set((e.get("ref") or "").split(";")) - {""}


def stations():
    import csv
    want = ["東京", "新宿", "渋谷", "池袋", "上野", "品川"]
    acc = {}
    with open(TOPIC / "data" / "real" / "tokyo_rail_stations.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["name"] in want:
                acc.setdefault(r["name"], []).append((float(r["lat"]), float(r["lon"])))
    return {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in acc.items()}


def base_map(ax, R, faint=False):
    draw_edges(ax, R, list(R["edges"]), "#B8C2CF" if not faint else "#D5DBE3", 0.6, z=1)
    ax.set_aspect("equal")
    xs = [xy(n["lat"], n["lon"])[0] for n in R["nodes"].values()]
    ys = [xy(n["lat"], n["lon"])[1] for n in R["nodes"].values()]
    ax.set_xlim(min(xs) - 0.5, max(xs) + 0.5)
    ax.set_ylim(min(ys) - 0.5, max(ys) + 0.5)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#CBD5E1")
    return (min(xs), max(xs), min(ys), max(ys))


def scale_bar(ax, x, y, km=5):
    ax.plot([x, x + km], [y, y], color=S.INK, lw=3, solid_capstyle="butt", zorder=6)
    ax.text(x + km / 2, y + 0.4, f"{km} km", ha="center", va="bottom", fontsize=S.FS["label"], zorder=6)


def north_arrow(ax, x, y):
    ax.annotate("", xy=(x, y + 1.8), xytext=(x, y), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=2, mutation_scale=20), zorder=6)
    ax.text(x, y + 2.0, "北", ha="center", va="bottom", fontsize=S.FS["body"], zorder=6)


HALO = [pe.withStroke(linewidth=4, foreground="white")]


def legend_panel(fig, rect, handles, ncol=2, note=None):
    """地図の下の凡例（Phase 1.2：右の細い列から下へ移し、文字を大きくした）"""
    lg = fig.add_axes(rect); lg.axis("off")
    lg.legend(handles=handles, loc="upper left", ncol=ncol, fontsize=S.FS["label"], handlelength=2.6, labelspacing=0.9,
              columnspacing=1.8, borderaxespad=0.2, frameon=False)
    if note:
        lg.text(0.0, 0.0, note, fontsize=S.FS["note"], color=S.BAD, va="bottom", transform=lg.transAxes)
    return lg


# ---------------------------------------------------------------------------------------------
# Phase 1.2：画像は幅 1000 px の縦の構成（地図 → 凡例）。長い説明・辞書・○×の表は Markdown（キャプション）へ移した
# ---------------------------------------------------------------------------------------------
def fig01(R):
    fig = S.figure(1000, 1160)
    ax = fig.add_axes((0.005, 0.175, 0.99, 0.82))
    x0, x1, y0, y1 = base_map(ax, R)
    ring7 = [i for i, e in R["edges"].items() if "318" in refs(e)]
    ring8 = [i for i, e in R["edges"].items() if "311" in refs(e)]
    bridges = [i for i, e in R["edges"].items() if e.get("bridge")]
    draw_edges(ax, R, bridges, S.INPUT, 2.0, z=2)
    draw_casing(ax, R, ring8, "#374151", outer=5.4, inner=2.0, z=3)
    draw_edges(ax, R, ring7, "#374151", 3.4, z=4)
    (wx0, wy0), (wx1, wy1) = xy(35.625, 139.750), xy(35.685, 139.825)
    ax.add_patch(Rectangle((wx0, wy0), wx1 - wx0, wy1 - wy0, fill=False, ec=S.GOOD, lw=2.6, ls="--", zorder=5))
    ax.text(wx1 + 0.3, wy0 - 0.2, "東京湾岸の詳細な道路\n（第7・13章）", color=S.GOOD, fontsize=S.FS["label"], va="top", zorder=6,
            path_effects=HALO)
    for name, (la, lo) in stations().items():
        px, py = xy(la, lo)
        ax.plot(px, py, "s", ms=10, mfc="white", mec=S.INK, mew=2, zorder=7)
        ax.text(px + 0.45, py + 0.3, name, fontsize=S.FS["heading"] + 1, zorder=7, path_effects=HALO)
    kw = dict(fontsize=S.FS["label"], color="#374151", zorder=7, bbox=dict(fc="#F8FAFC", ec="#CBD5E1", pad=3))
    ax.text((x0 + x1) / 2, y1 - 0.2, "↑ 埼玉県方面", ha="center", va="top", **kw)
    ax.text(x1 - 0.2, (y0 + y1) / 2 + 2, "→\n千葉県\n方面", ha="right", va="center", **kw)
    ax.text(x0 + 0.2, y0 + 0.4, "↙ 神奈川県（川崎市）方面", ha="left", va="bottom", **kw)
    bx, by = xy(35.585, 139.855)
    ax.text(bx, by, "東京湾\n（道路データ\nのない範囲）", ha="center", va="center", fontsize=S.FS["label"], color=S.INPUT, zorder=7)
    scale_bar(ax, x0 + 1.0, y0 + 3.2)
    north_arrow(ax, x1 - 1.8, y0 + 1.2)
    ax.text(x1 - 0.1, y0 - 0.35, OSM + "、駅：国土数値情報 N02", ha="right", va="top", fontsize=S.FS["note"], color="#4B5563")
    handles = [Line2D([], [], color="#B8C2CF", lw=2.5, label="主要道路（trunk・primary）"),
               Line2D([], [], color="#374151", lw=3.6, label="環状七号線（環七）"),
               casing_handle("#374151", "環状八号線（環八、白抜きの二重線）", outer=5.4, inner=2.0),
               Line2D([], [], color=S.INPUT, lw=3.4, label="橋・高架（OSM の bridge）"),
               Line2D([], [], color=S.GOOD, lw=2.6, ls="--", label="東京湾岸の詳細データの範囲"),
               Line2D([], [], marker="s", ls="", mfc="white", mec=S.INK, mew=2, ms=10, label="主な駅（国土数値情報 N02）")]
    legend_panel(fig, (0.03, 0.0, 0.95, 0.15), handles, note=NOT_FOR_EVAC)
    return S.save_png(fig, FIG / "D3-Fig01.png")


def fig02(R):
    table = disasterrules.load_rule_table()
    in7 = disasterrules.ring7_inflow_edges(R)
    in8 = disasterrules.ring8_inflow_edges(R)
    emo = disasterrules.emergency_only_edges(R, table)
    fig = S.figure(1000, 1290)
    ax = fig.add_axes((0.005, 0.265, 0.99, 0.73))
    x0, x1, y0, y1 = base_map(ax, R, faint=True)
    inside = [xy(n["lat"], n["lon"]) for n in R["nodes"].values() if n.get("zone") == "inside7"]
    ax.scatter([p[0] for p in inside], [p[1] for p in inside], s=16, color=S.BAD, alpha=0.10, lw=0, zorder=1.5)
    ring7 = [i for i, e in R["edges"].items() if "318" in refs(e)]
    ring8 = [i for i, e in R["edges"].items() if "311" in refs(e)]
    draw_casing(ax, R, ring8, "#6B7280", outer=4.6, inner=1.6, z=2)
    draw_edges(ax, R, ring7, "#374151", 3.0, z=3)
    draw_edges(ax, R, in8, S.PROCESS, 3.4, z=3.5)
    draw_edges(ax, R, emo, S.GOOD, 3.0, z=4)
    cx, cy = xy(LAT0, LON0)
    seen = {}
    for i in in7:
        (ax_, ay_), (bx_, by_) = edge_xy(R, R["edges"][i])
        ang = int(math.degrees(math.atan2(by_ - cy, bx_ - cx)) // 30)
        if ang not in seen and math.hypot(bx_ - ax_, by_ - ay_) > 0.05:
            seen[ang] = ((ax_, ay_), (bx_, by_))
    for (p, q) in seen.values():
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        sx, sy = p[0] - ux * 1.0, p[1] - uy * 1.0
        ax.annotate("", xy=(p[0] + ux * 1.0, p[1] + uy * 1.0), xytext=(sx, sy),
                    arrowprops=dict(arrowstyle="-|>", color=S.BAD, lw=2.8, mutation_scale=22), zorder=6)
        ax.plot(p[0], p[1], marker="X", ms=13, color=S.BAD, mec="white", mew=1.2, zorder=7)
    ax.text(cx, cy - 0.5, "環七の内側", ha="center", va="top", fontsize=S.FS["heading"] + 1, color=S.BAD, zorder=7, path_effects=HALO)
    ax.text(x1 - 0.1, y0 - 0.35, OSM + "、規制：警視庁ホームページ（教材の作成者が構造化）", ha="right", va="top",
            fontsize=S.FS["note"], color="#4B5563")
    handles = [Line2D([], [], marker="X", ls="-", color=S.BAD, mec="white", ms=12, lw=2.8,
                      label=f"環七から内側への流入：一般車両は禁止\n（第一次、辺 {len(in7)} 本）"),
               Line2D([], [], color=S.PROCESS, lw=3.8, label=f"環八から都心方向への流入：抑制\n（教材では遅れで近似、辺 {len(in8)} 本）"),
               Line2D([], [], color=S.GOOD, lw=3.4, label=f"緊急自動車専用路（環七の内側、辺 {len(emo)} 本）"),
               Line2D([], [], color="#374151", lw=3.4, label="環七（閉鎖はしない）"),
               casing_handle("#6B7280", "環八（白抜きの二重線）", outer=4.6, inner=1.6),
               Line2D([], [], marker="o", ls="", color=S.BAD, alpha=0.35, ms=8, label="環七の内側のノード（zone = inside7）")]
    legend_panel(fig, (0.03, 0.03, 0.95, 0.215), handles, ncol=1, note=None)
    fig.text(0.03, 0.008, NOT_FOR_EVAC, fontsize=S.FS["note"], color=S.BAD, ha="left", va="bottom")
    return S.save_png(fig, FIG / "D3-Fig02.png"), {"ring7_inflow": len(in7), "ring8_inflow": len(in8), "emergency_only": len(emo)}


def fig03(W, places):
    toyosu = next(p for p in places if p["place"] == "豊洲")
    la0, lo0 = toyosu["lat"], toyosu["lon"]
    box = (la0 - 0.0045, la0 + 0.0045, lo0 - 0.0055, lo0 + 0.0055)
    inbox = lambda n: box[0] <= n["lat"] <= box[1] and box[2] <= n["lon"] <= box[3]  # noqa: E731
    sub_e = [i for i, e in W["edges"].items() if inbox(W["nodes"][e["from"]]) and inbox(W["nodes"][e["to"]])]
    sub_n = sorted({W["edges"][i]["from"] for i in sub_e} | {W["edges"][i]["to"] for i in sub_e})
    named = [i for i in sub_e if W["edges"][i].get("name") and not W["edges"][i].get("bridge")]
    hi = max(named, key=lambda i: W["edges"][i]["length_m"])
    E = W["edges"][hi]
    fig = S.figure(1000, 600)
    a = fig.add_axes((0.01, 0.12, 0.47, 0.78))
    draw_edges(a, W, list(W["edges"]), "#B8C2CF", 0.5)
    (bx0, by0), (bx1, by1) = xy(box[0], box[2]), xy(box[1], box[3])
    a.add_patch(Rectangle((bx0, by0), bx1 - bx0, by1 - by0, fill=False, ec=S.BAD, lw=2.8, zorder=5))
    a.set_aspect("equal"); a.autoscale(); a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values():
        s.set_color("#CBD5E1")
    a.set_title("(a) 東京湾岸の道路（実データ）", fontsize=S.FS["heading"], loc="left")
    a.text(1.0, -0.03, OSM, transform=a.transAxes, ha="right", va="top", fontsize=S.FS["note"], color="#4B5563")
    b = fig.add_axes((0.52, 0.12, 0.47, 0.78))
    draw_edges(b, W, sub_e, "#9AA5B4", 2.0, z=1)
    draw_edges(b, W, [i for i in sub_e if W["edges"][i].get("bridge")], S.INPUT, 3.6, z=2)
    pts = [xy(W["nodes"][n]["lat"], W["nodes"][n]["lon"]) for n in sub_n]
    b.scatter([p[0] for p in pts], [p[1] for p in pts], s=34, color="white", edgecolor=S.INK, lw=1.4, zorder=3)
    (p, q) = edge_xy(W, E)
    b.plot([p[0], q[0]], [p[1], q[1]], color=S.BAD, lw=5.5, zorder=4, solid_capstyle="round")
    for pt in (p, q):
        b.plot(*pt, "o", ms=12, mfc=S.BAD, mec="white", mew=1.8, zorder=5)
    b.annotate(f"辺 {hi}", xy=((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), xytext=(-110, 34), textcoords="offset points",
               fontsize=S.FS["body"], color=S.BAD, arrowprops=dict(arrowstyle="-", color=S.BAD, lw=1.6), zorder=6, path_effects=HALO)
    b.set_aspect("equal"); b.set_xticks([]); b.set_yticks([])
    for s in b.spines.values():
        s.set_color(S.BAD)
    b.set_title("(b) 交差点＝ノード（○）、道路＝辺（線）", fontsize=S.FS["heading"], loc="left")
    b.text(0.0, -0.03, f"豊洲駅付近の約 1 km 四方：ノード {len(sub_n)}・辺 {len(sub_e)}（青は橋）", transform=b.transAxes,
           va="top", fontsize=S.FS["note"], color="#374151")
    code = (f'graph["edges"]["{hi}"] = {{\n'
            f'    "from": "{E["from"]}",\n'
            f'    "to": "{E["to"]}",\n'
            f'    "length_m": {E["length_m"]},\n'
            f'    "time_s": {round(E["time_s"], 1)},\n'
            f'    "road_type": "{E["road_type"]}",\n'
            f'    "name": "{E["name"]}",\n'
            f'    "bridge": {E["bridge"]},\n'
            f'    "oneway": {E["oneway"]},\n'
            f'    "modes": {sorted(E["modes"])},\n'
            f'    ...\n}}\n\n'
            f'graph["out"]["{E["from"]}"]   # このノードから出る辺 ID のリスト')
    info = {"edge": hi, "nodes": len(sub_n), "edges": len(sub_e), "code": code}
    return S.save_png(fig, FIG / "D3-Fig03.png"), info


def fig04(T):
    nodes, edges = T["nodes"], T["edges"]
    fig = S.figure(1000, 560)
    ax = fig.add_axes((0.01, 0.08, 0.98, 0.90))
    P = {k: (v["x_m"], v["y_m"]) for k, v in nodes.items()}
    pairs = {}
    for eid, e in edges.items():
        pairs.setdefault(frozenset((e["from"], e["to"])), []).append(eid)
    FOCUS = "e09"
    for eid, e in sorted(edges.items()):
        a, b = P[e["from"]], P[e["to"]]
        group = pairs[frozenset((e["from"], e["to"]))]
        k = group.index(eid)
        rad = 0.0 if len(group) == 1 else [0.32, -0.32, 0.5][k % 3]
        if len(group) > 1 and e["from"] > e["to"]:
            rad = -rad
        bridge = e.get("bridge")
        focus = eid == FOCUS
        col = S.INPUT if bridge else "#4B5563"
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=col, lw=4.6 if focus else (3.2 if bridge else 2.0),
                    shrinkA=22, shrinkB=22, connectionstyle=f"arc3,rad={rad}", mutation_scale=22), zorder=2)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        lx, ly = mx + 0.5 * rad * dy, my - 0.5 * rad * dx
        if rad == 0.0:
            t = {"e08": 0.22}.get(eid, 0.42)
            lx, ly = a[0] + t * dx, a[1] + t * dy
        ax.text(lx, ly, f"{eid}\n{e['time_s']} s", ha="center", va="center", fontsize=S.FS["label"], color=col, zorder=4,
                linespacing=1.05, bbox=dict(fc="#EFF6FF" if focus else "white", ec=S.INPUT if focus else "none",
                                            lw=2 if focus else 0, alpha=0.95, pad=1.6 if focus else 0.5))
    for k, (x, y) in P.items():
        ax.plot(x, y, "o", ms=40, mfc="white", mec=S.INK, mew=2.4, zorder=3)
        ax.text(x, y, k, ha="center", va="center", fontsize=S.FS["node"], zorder=4)
    xs = [p[0] for p in P.values()]; ys = [p[1] for p in P.values()]
    ax.set_xlim(min(xs) - 45, max(xs) + 45); ax.set_ylim(min(ys) - 45, max(ys) + 40)
    ax.set_aspect("equal"); ax.axis("off")
    ax.text(0.0, -0.05, "矢印＝通れる向き　各辺の数字＝辺 ID と時間 time_s [s]　青＝橋　枠で囲んだ e09 の辞書は図の下", transform=ax.transAxes,
            fontsize=S.FS["note"], color="#374151", va="top")
    e = edges[FOCUS]
    code = ('graph["edges"]["e09"] = {\n'
            f'    "from": "{e["from"]}",\n    "to": "{e["to"]}",\n'
            f'    "length_m": {e["length_m"]},\n    "time_s": {e["time_s"]},\n    "risk": {e["risk"]},\n'
            f'    "modes": {e["modes"]!r},\n'
            f'    "bridge": {e["bridge"]},\n    ...\n}}')
    return S.save_png(fig, FIG / "D3-Fig04.png"), {"code": code}


def dijkstra_len(g, s, t, closed=frozenset()):
    dist, prev = {s: 0.0}, {}
    pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t:
            break
        if d > dist.get(u, math.inf):
            continue
        for eid in g["out"].get(u, []):
            if eid in closed:
                continue
            e = g["edges"][eid]
            nd = d + e["length_m"]
            if nd < dist.get(e["to"], math.inf):
                dist[e["to"]], prev[e["to"]] = nd, eid
                heapq.heappush(pq, (nd, e["to"]))
    if t not in dist:
        return math.inf, None
    path, v = [], t
    while v != s:
        path.append(prev[v]); v = g["edges"][prev[v]]["from"]
    return dist[t], path[::-1]


def fig05(W, places):
    P = {p["place"]: p for p in places}
    s, t = P["有明"]["drive_node"], P["新富町"]["drive_node"]
    d0, p0 = dijkstra_len(W, s, t)
    import csv
    with open(TOPIC / "data" / "real" / "tokyo_waterfront_bridges.csv", encoding="utf-8") as f:
        labels = {r["bridge_id"]: r["label"] for r in csv.DictReader(f)}
    on_path = {W["edges"][e].get("bridge_id") for e in p0}
    chosen = ["wb056", "wb015"]
    assert set(chosen) <= on_path, "選んだ橋が平常時の経路にない（データが変わった）"
    closed = frozenset(i for i, e in W["edges"].items() if e.get("bridge_id") in chosen)
    d1, p1 = dijkstra_len(W, s, t, closed)
    assert p1 is not None, "閉塞後に到達できない（シナリオを変える）"
    assert not set(p1) & closed
    names = [labels[b] for b in chosen]
    fig = S.figure(1000, 1140)
    ax = fig.add_axes((0.005, 0.235, 0.99, 0.755))
    draw_edges(ax, W, list(W["edges"]), "#C9D1DC", 0.6)
    draw_edges(ax, W, p0, S.INPUT, 5.0, z=3)
    draw_edges(ax, W, p1, S.GOOD, 4.0, ls=(0, (3, 1.6)), z=4)
    draw_edges(ax, W, sorted(closed), S.BAD, 7.0, z=5)
    for b in chosen:
        es = [i for i in closed if W["edges"][i].get("bridge_id") == b]
        mx = sum((edge_xy(W, W["edges"][i])[0][0] + edge_xy(W, W["edges"][i])[1][0]) / 2 for i in es) / len(es)
        my = sum((edge_xy(W, W["edges"][i])[0][1] + edge_xy(W, W["edges"][i])[1][1]) / 2 for i in es) / len(es)
        ax.plot(mx, my, marker="X", ms=22, color=S.BAD, mec="white", mew=1.8, zorder=6)
    for nm, key, mk in (("有明（出発）", s, "o"), ("新富町（目的地）", t, "*")):
        n = W["nodes"][key]; px, py = xy(n["lat"], n["lon"])
        ax.plot(px, py, mk, ms=16 if mk == "o" else 24, mfc="white" if mk == "o" else "#FFD600", mec=S.INK, mew=2.6, zorder=7)
        ax.text(px + 0.14, py + 0.12, nm, fontsize=S.FS["heading"] + 1, zorder=8, path_effects=HALO)
    ax.set_aspect("equal"); ax.autoscale(); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color("#CBD5E1")
    ax.text(1.0, -0.01, OSM, transform=ax.transAxes, ha="right", va="top", fontsize=S.FS["note"], color="#4B5563")
    handles = [Line2D([], [], color=S.INPUT, lw=5, label=f"平常時の最短距離の経路：{d0 / 1000:.2f} km（辺 {len(p0)}）"),
               Line2D([], [], color=S.GOOD, lw=4, ls=(0, (3, 1.6)), label=f"閉塞を反映した最短距離の経路：{d1 / 1000:.2f} km（辺 {len(p1)}、+{(d1 / d0 - 1) * 100:.0f}%）"),
               Line2D([], [], color=S.BAD, lw=7, marker="X", ms=14, mec="white", label="閉塞（架空）：平常時の経路が通る橋のうち 2 か所"),
               Line2D([], [], marker="o", ls="", mfc="white", mec=S.INK, mew=2.6, ms=14, label="出発地（有明）"),
               Line2D([], [], marker="*", ls="", mfc="#FFD600", mec=S.INK, mew=2.0, ms=20, label="目的地（新富町）")]
    legend_panel(fig, (0.03, 0.025, 0.95, 0.19), handles, ncol=1, note=None)
    fig.text(0.97, 0.008, NOT_FOR_EVAC, fontsize=S.FS["note"], color=S.BAD, ha="right", va="bottom")
    info = {"normal_km": round(d0 / 1000, 3), "closed_km": round(d1 / 1000, 3), "closed_bridges": names,
            "closed_bridge_ids": chosen, "normal_edges": len(p0), "closed_edges_in_path": len(p1)}
    return S.save_png(fig, FIG / "D3-Fig05.png", method="fastoctree"), info


def code_block(code):
    return "\n\n```python\n" + code + "\n```\n"


def main():
    font = S.setup()
    R = disasterdata.load_tokyo_roads("drive")
    W = disasterdata.load_waterfront_roads("drive")
    places = disasterdata.load_waterfront_places()
    import json
    T = json.loads((TOPIC / "data" / "tiny" / "tiny_graphs.json").read_text(encoding="utf-8"))["graphs"]["basic"]
    f1 = fig01(R)
    f2, i2 = fig02(R)
    f3, i3 = fig03(W, places)
    f4, i4 = fig04(T)
    f5, i5 = fig05(W, places)
    real_roads = ["data/real/tokyo_major_roads_nodes.csv", "data/real/tokyo_major_roads_edges.csv"]
    wf = ["data/real/tokyo_waterfront_roads_nodes.csv", "data/real/tokyo_waterfront_roads_edges.csv", "data/real/tokyo_waterfront_places.csv"]
    nbs = {"main": {"source": "D3_earthquake_route_planning_starter.ipynb", "prototype": "figure_prototypes/D3_earthquake_route_planning_starter.ipynb"}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen}, **kw)
    lat = [n["lat"] for n in R["nodes"].values()]; lon = [n["lon"] for n in R["nodes"].values()]
    items = [
        fig("D3-Fig01", f1, anchor_cell_id="cell-002", title="この課題で扱う地域：東京都区部の主要道路（実データ）",
            alt="東京都区部とその周辺の主要道路の地図。環七・環八、橋、主な駅、東京湾岸の詳細データの範囲を示す。凡例は地図の下",
            kind="既存の実データから生成した図", data_files=real_roads + ["data/real/tokyo_rail_stations.csv"],
            source_license="© OpenStreetMap contributors（ODbL 1.0）、駅：国土数値情報 N02",
            caption="教材の実道路データ（OpenStreetMap 由来の trunk・primary、緯度経度）をそのまま描いた地図です。"
                    "太い黒線が環七、白抜きの二重線が環八、青が橋・高架、緑の破線の枠が第7・13章で使う東京湾岸の詳細なデータの範囲です。\n\n"
                    f"- **この課題で扱う範囲**：東京都区部とその周辺（南 {min(lat):.2f}°〜北 {max(lat):.2f}°、西 {min(lon):.2f}°〜東 {max(lon):.2f}°）、"
                    f"主要道路 {len(R['nodes']):,} ノード・{len(R['edges']):,} 辺（車両のグラフ）\n"
                    "- **描いていないもの**：県境・川・海岸線（教材のデータに含まれない。方角の注記は目安）、高速道路・首都高速道路、細い道路（湾岸以外）\n\n"
                    "**実際の避難・通行の判断には使わないでください。**",
            purpose="何を扱う課題か（範囲・環状線・湾岸）を数分でつかむ", review_points=["方角の注記・東京湾の位置の表現が誤解を招かないか", "地図の情報量（線の太さ・ラベル）は適切か"]),
        fig("D3-Fig04", f4, anchor_cell_id="cell-009", title="辺の重み・向きと Python の辞書の対応（Tiny の basic、架空）",
            alt="7 つのノードと 11 本の有向の辺のグラフ。各辺に辺 ID と時間。辺 e09 を枠で強調",
            kind="架空データを用いた説明図", data_files=["data/tiny/tiny_graphs.json"], source_license="",
            caption="第1章の Tiny のグラフ `basic`（架空、ノード 7・有向の辺 11）を図にしました。最短経路は図に描いていません（自分の関数で確かめます）。"
                    "図の中で枠で囲んだ辺 **e09**（B→D の青い橋）を、教材の `graph` の辞書で表すと次のとおりです。"
                    + code_block(i4["code"]) +
                    "\n**読み方**\n\n"
                    "- 矢印は通れる向きです。両方向に通れる道路は、向きごとに別の辺（2 本）で表します。\n"
                    "- B→D には並列辺が 2 本あります（e05 と、青い橋 e09）。経路は辺 ID のリストなので、どちらを通ったか分かります。\n"
                    "- 辺の重みは関数で選びます：`TIME = lambda e: e[\"time_s\"]`、`LENGTH = lambda e: e[\"length_m\"]`\n"
                    "- 図の数字は時間 `time_s` です。長さ・リスクは上の辞書や、第1章の表で確かめます。",
            purpose="図・辺のリスト・辞書の対応を理解する", review_points=["並列辺・一方通行の表し方が分かりやすいか", "答え（最短経路）を示していないか"]),
        fig("D3-Fig03", f3, anchor_cell_id="cell-009", title="地図からグラフへ：交差点はノード、道路は辺（東京湾岸の実データ）",
            alt="東京湾岸の道路網の全体と、豊洲駅付近の拡大（ノードと辺）。赤い辺の辞書は図の下",
            kind="既存の実データから生成した図", data_files=wf, source_license="© OpenStreetMap contributors（ODbL 1.0）",
            caption="(a) 東京湾岸の道路（教材の実データ）の中の赤い枠を拡大したのが (b) です。交差点・端点がノード（○）、交差点の間の道路が辺（線）、青は橋です。"
                    f"(b) の赤い辺 {i3['edge']} を、教材の `graph` の辞書で表すと次のとおりです（`load_waterfront_roads('drive')` の値）。"
                    + code_block(i3["code"]) +
                    "\n図では辺を両端のノードを結ぶ直線で描いています（`length_m` は道路の形に沿った長さで、直線距離ではありません）。"
                    "`time_s` は道路種別ごとの速度の仮定から計算した推定値です（実際の所要時間ではありません）。",
            purpose="現実の道路網とグラフ・辞書の対応をつかむ", review_points=["(b) の拡大範囲は適切か", "辞書の項目は第1章の説明と一致しているか"]),
        {"id": "D3-Tab01", "notebook": "main", "type": "table", "anchor_cell_id": "cell-009", "title": "道路ネットワークのデータ構造（CSV の列 → graph の辞書 → 使う場面）",
         "markdown_file": "figure_sources/tables/D3-Tab01.md", "kind": "表", "caption": "", "source_license": "",
         "purpose": "データの読み方を確認する", "review_points": ["列の説明が data_dictionary.md と一致しているか"]},
        {"id": "D3-Tab02", "notebook": "main", "type": "table", "anchor_cell_id": "cell-059", "title": "災害シナリオと評価指標の対応（Stage 3 の見通し）",
         "markdown_file": "figure_sources/tables/D3-Tab02.md", "kind": "表", "caption": "", "source_license": "",
         "purpose": "Stage 3 の各章が何を変え、何で評価するかの見通し", "review_points": ["実験の番号・章との対応が正しいか"]},
        fig("D3-Fig05", f5, anchor_cell_id="cell-059", title="平常時と道路閉塞時の経路の比較（東京湾岸、架空の閉塞）",
            alt="有明から新富町への平常時の最短距離の経路と、橋 2 か所の閉塞を反映した経路の地図。凡例は地図の下",
            kind="シミュレーション結果", data_files=wf, source_license="© OpenStreetMap contributors（ODbL 1.0）",
            caption=f"東京湾岸の車両のグラフで、有明 → 新富町の距離の最短経路を、平常時（青）と、平常時の経路が通る橋 2 か所（{'・'.join(i5['closed_bridges'])}）を"
                    f"架空に閉塞した場合（緑の破線）で比べました（{i5['normal_km']:.2f} km → {i5['closed_km']:.2f} km）。\n\n"
                    "- **条件**：東京湾岸の車両のグラフ（一方通行を守る）、重みは辺の長さ `length_m`（距離の最短）、"
                    "閉塞した橋は両方向の辺をすべて除く（教育用の Synthetic なシナリオで、実際の被害の想定ではない）\n"
                    "- **見るところ**：閉塞で経路が別の橋へ回り込む／距離が延びる（到達できない場合もある）／"
                    "元のグラフは変えず、閉塞を反映した新しいグラフで探索し直す（第8章）\n\n"
                    "図は教員の生成スクリプトで計算したもので、第8章の課題の答えではありません。**実際の避難・通行の判断には使わないでください。**",
            purpose="閉塞で経路が変わり、遠回りになることを先に見る", review_points=["閉塞の置き方（実在の橋の名前を出すこと）が誤解を招かないか", "距離の数値を出すことの是非"],
            computed=i5),
        fig("D3-Fig02", f2, anchor_cell_id="cell-069", title="大震災発生時の交通規制（第一次）の構造：誰がどこを通れないか",
            alt="環七の内側を網かけした地図。環七から内側への流入禁止、環八の流入抑制、緊急自動車専用路。移動手段ごとの通行の可否は図の下の表",
            kind="既存の実データから生成した図", data_files=real_roads + ["data/official/keishicho_earthquake_rules.json"],
            source_license="© OpenStreetMap contributors（ODbL 1.0）、規制：警視庁ホームページ（教材の作成者が構造化）",
            caption="教材のルール表（`data/official/keishicho_earthquake_rules.json`）を、教員提供の `disasterrules` で主要道路に対応づけた結果を描きました。"
                    f"赤の矢印と × は環七から内側へ入る辺の例（全 {i2['ring7_inflow']} 本のうち方位ごとに 1 本）、茶色は環八の流入抑制（{i2['ring8_inflow']} 本）、"
                    f"緑は緊急自動車専用路（{i2['emergency_only']} 本）です。環七そのものは閉鎖しません。\n\n"
                    "**移動手段ごとの通行（第一次交通規制）**　○ 通れる　× 通れない\n\n"
                    "| 移動手段 | 環七の内側への流入 | 緊急自動車専用路 | 物理的な閉塞 |\n| --- | :---: | :---: | :---: |\n"
                    "| 一般車両 | × | × | × |\n| 災害応急対策車両 | ○ | × | × |\n| 緊急自動車 | ○ | ○ | × |\n| 徒歩 | ○ | ○ | × |\n\n"
                    "規制（法的な通行の禁止）は移動手段によって違います。閉塞（倒壊・橋の損傷など）は、すべての移動手段が通れません。"
                    "環七・環八の範囲は教材の近似（方位ごとの距離）で、公式の規制図と完全には一致しません。**実際の避難・通行の判断には使わないでください。**",
            purpose="規制と閉塞の違い、移動手段ごとの違いを理解する", review_points=["○×の表がルール表の affected_modes と一致しているか", "規制の範囲の近似であることが伝わるか"],
            computed=i2),
    ]
    p = vlmanifest.write_manifest(TOPIC, "D3", nbs, items)
    print("font:", font)
    for it in items:
        print(it["id"], it.get("bytes", ""), it.get("width", ""), it.get("height", ""), it.get("computed", ""))
    print("manifest:", p.relative_to(REPO))


if __name__ == "__main__":
    main()
