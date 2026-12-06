"""D3：図の表示（【教員提供コード】このファイルは編集しなくてよい）

  plot_network(graph, layers=None, paths=None, points=None, title="", arrows=False, base_graph=None, node_labels=None)
      交通ネットワーク（局所的な平面座標 x_m・y_m）の上に、次を色と線種で描き分ける
        layers = {"closed": 辺 ID の集合, "restricted": ..., "restored": ..., "delayed": ..., "bridge": ...,
                  "proxy_sidewalk": ..., "emergency_road": ..., "rail": ...}
        paths  = {"凡例": 辺 ID のリスト}（平常時の経路・再計画した経路など。None は「経路なし」として凡例に残す）
        points = {"凡例": ノード ID のリスト}（2 つのときは 1 つ目が出発地 ○、2 つ目が目的地 ★）
      arrows=True なら、paths の向きを矢印で示す（一方通行・流入規制の確認用）
      node_labels=None なら、ノードが 30 個以下の小さなグラフだけノード名を描く（True / False で指定もできる）
  plot_curves(series, ...) / plot_bars(groups, series, ...) / plot_scatter(points_by_name, ...)
  label(ja, en)          日本語フォントが使えれば ja、使えなければ en
  setup_japanese_font()  日本語フォントの準備（visual_style.setup_japanese_font と同じ）

戻り値（matplotlib の Axes、matplotlib がなければ None）・引数の意味は v1.1 と同じ。
座標は緯度経度から作った局所的な平面座標 [m]（狭い範囲の近似）。外部の地図タイルは使わない（インターネット接続なしで描ける）。
matplotlib がない環境では、図の代わりに「[図なし]」と主要な数値を文字で表示する（課題は進められる）。
文字の大きさ・フォントなど課題に依存しない設定は visual_style.py にある。
このファイルには、学生が実装する探索・規制・再計画の処理は書いていない。
"""

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import patheffects as pe
    from matplotlib.collections import LineCollection
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

import visual_style as vs

# ---- 意味の決まった色・線種（図をまたいで同じ意味には同じ表現。色だけで区別しないよう、線種・太さ・記号も変える） ----
BASE_EDGE = "#C4CBD4"                       # 通常の道路
_LAYER_STYLE = {  # 名前: (色, 太さ, 線種, 日本語, 英語)
    "closed": ("#C0392B", 3.2, "solid", "物理的な閉塞", "closed"),
    "restricted": ("#E67E22", 2.4, (0, (5, 2)), "交通規制", "regulated"),
    "delayed": ("#9A7D0A", 2.2, (0, (1.5, 1.5)), "流入抑制（遅れ）", "inflow suppression"),
    "restored": ("#27AE60", 2.8, "solid", "復旧", "restored"),
    "emergency_road": ("#8E44AD", 2.2, (0, (6, 2, 1.5, 2)), "緊急自動車専用路など", "emergency roads"),
    "rail": ("#555555", 1.2, "solid", "鉄道", "rail"),
    "bridge": ("#2E86C1", 2.4, "solid", "橋・高架（OSM の bridge）", "bridges"),
    "proxy_sidewalk": ("#17A589", 1.8, (0, (2, 1.5)), "仮想歩道辺（proxy sidewalk）", "proxy sidewalks"),
}
# 経路：レイヤーの色（赤・橙・紫・青・緑）と重ならない濃い色。線種を変え、太さを段階的に細くして上に重ねるので、
# 同じ辺を通る経路も外側の縁として見分けられる
_PATH_STYLE = [("#1B2631", "solid", 7.0), ("#D81B60", (0, (4, 1.6)), 5.2), ("#00897B", (0, (1.2, 1.4)), 3.6),
               ("#F9A825", (0, (6, 2, 1.5, 2)), 2.2), ("#5D4037", "solid", 1.4), ("#3949AB", (0, (3, 1)), 1.0)]
START = dict(marker="o", s=190, facecolor="white", edgecolor="#1B2631", linewidth=2.8)
GOAL = dict(marker="*", s=420, facecolor="#FFD600", edgecolor="#1B2631", linewidth=1.4)
PLACE = dict(marker="^", s=110, facecolor="#455A64", edgecolor="white", linewidth=1.2)
_COLORS = ["#1F77B4", "#E66100", "#2CA02C", "#9467BD", "#8C564B", "#D81B60", "#5D5D5D", "#BCBD22"]
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_LINESTYLES = ["solid", (0, (5, 2)), (0, (1.5, 1.5)), (0, (6, 2, 1.5, 2)), (0, (3, 1)), "solid", (0, (5, 2)), (0, (1.5, 1.5))]

# 日本語フォントがないときの英語の表記（地名はローマ字）。ここにない日本語は [1]・[2] … とし、図の下に対応を文字で示す
_EN = {"東雲": "Shinonome", "豊洲": "Toyosu", "有明": "Ariake", "辰巳": "Tatsumi", "晴海": "Harumi", "勝どき": "Kachidoki",
       "月島": "Tsukishima", "築地": "Tsukiji", "銀座": "Ginza", "新富町": "Shintomicho", "A→F（時間の最短）": "A→F (shortest time)"}
_JA = {"origin": "出発地", "destination": "目的地"}   # 英語のキーは、日本語が使えるときは日本語を併記する

_JP_FONT = vs.japanese_font()       # v1.1 との互換のため残す（日本語フォントの名前、なければ None）
SIZES = vs.SIZES
FIGSIZE = vs.FIGSIZE


def setup_japanese_font(install="colab", verbose=True):
    """日本語フォントの準備（visual_style.setup_japanese_font の説明を参照）"""
    global _JP_FONT
    st = vs.setup_japanese_font(install=install, verbose=verbose)
    _JP_FONT = st["font"]
    return st


def label(ja, en):
    return ja if vs.japanese_available() else en


class _Text:
    """図に描く文字。日本語フォントがなければ英語に置き換え、元の日本語との対応を記録する"""

    def __init__(self):
        self.notes = []

    def __call__(self, s):
        s = "" if s is None else str(s)
        if vs.japanese_available():
            return f"{_JA[s]}（{s}）" if s in _JA else s
        if vs.displayable(s):
            return s
        if s in _EN:
            return _EN[s]
        if s not in self.notes:
            self.notes.append(s)
        return f"[{self.notes.index(s) + 1}]"

    def report(self):
        if self.notes:
            print("（日本語フォントがないため、図の [番号] は次の意味です）" + "／".join(f"[{k}] {s}" for k, s in enumerate(self.notes, 1)))


def _no_mpl(title):
    print(f"[図なし] matplotlib がないため、文字で表示します：{title}")


def _xy(graph, node):
    n = graph["nodes"][node]
    return n["x_m"], n["y_m"]


def _legend_below(ax):
    handles, _ = ax.get_legend_handles_labels()
    if handles:   # x 軸のラベルの下（約 0.8 インチ）に置く。図の大きさによらず重ならない
        h = ax.get_position().height * ax.figure.get_figheight()
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.8 / h), ncol=1 if len(handles) <= 2 else 2, frameon=True,
                  borderaxespad=0.0, handlelength=3.2, columnspacing=1.6)


def _legend_side(ax, n):
    if not ax.get_legend_handles_labels()[0]:
        return
    if n <= 3:
        ax.legend(loc="best")
    else:   # 凡例が多いときは、線に重ならないよう図の右の外に置く
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), borderaxespad=0.0)


def _axes_text(ax, tx, xlabel, ylabel, title):
    ax.set_xlabel(tx(xlabel))
    ax.set_ylabel(tx(ylabel))
    ax.set_title(vs.wrap_title(tx(title)))


def _finish(fig, tx):
    plt.show()
    tx.report()


def plot_network(graph, layers=None, paths=None, points=None, title="", arrows=False, base_graph=None, node_labels=None):
    """base_graph（省略時は graph）の全辺を薄く描き、その上に layers・paths・points を重ねる"""
    layers, paths, points = layers or {}, paths or {}, points or {}
    base = base_graph or graph
    if not HAS_MPL:
        _no_mpl(title)
        for name, ids in layers.items():
            print(f"  {name}: {len(ids)} 本の辺")
        for name, p in paths.items():
            print(f"  {name}: " + ("経路なし" if p is None else f"{len(p)} 本の辺"))
        for name, nodes in points.items():
            print(f"  {name}: {list(nodes)[:5]}{' …' if len(nodes) > 5 else ''}")
        return None
    small = len(base["nodes"]) <= 30
    if node_labels is None:
        node_labels = small
    tx = _Text()
    with vs.style():
        fig, ax = plt.subplots(figsize=FIGSIZE["tiny_graph" if small else "network"])
        segs = [[_xy(base, e["from"]), _xy(base, e["to"])] for e in base["edges"].values()]
        ax.add_collection(LineCollection(segs, colors="#9AA5B1" if small else BASE_EDGE,
                                         linewidths=vs.LINE["base_edge_small" if small else "base_edge"], zorder=1))
        for name, ids in layers.items():
            color, lw, ls, ja, en = _LAYER_STYLE.get(name, ("#333333", 2.0, "solid", name, name))
            s = [[_xy(base, base["edges"][i]["from"]), _xy(base, base["edges"][i]["to"])] for i in ids if i in base["edges"]]
            if s:
                ax.add_collection(LineCollection(s, colors=color, linewidths=lw, linestyles=ls, zorder=2, capstyle="round"))
                ax.plot([], [], color=color, lw=lw + 0.6, ls=ls, label=tx(label(ja, en)))
        for k, (name, p) in enumerate(paths.items()):
            color, ls, lw = _PATH_STYLE[k % len(_PATH_STYLE)]
            if not p:   # 到達できない（None）も結果なので、凡例に残す
                ax.plot([], [], color=color, lw=lw, ls=ls, alpha=0.35, label=tx(name) + label("：経路なし", ": no path"))
                continue
            pts = [_xy(base, base["edges"][p[0]]["from"])] + [_xy(base, base["edges"][i]["to"]) for i in p]
            ax.plot([q[0] for q in pts], [q[1] for q in pts], color=color, lw=lw, ls=ls, zorder=3 + k * 0.1,
                    solid_capstyle="round", dash_capstyle="round", label=tx(name))
            if arrows:
                for i in p[:: max(1, len(p) // 12)]:
                    a, b = _xy(base, base["edges"][i]["from"]), _xy(base, base["edges"][i]["to"])
                    ax.annotate("", xy=b, xytext=a, zorder=4,
                                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, mutation_scale=22, shrinkA=0,
                                                shrinkB=16 if node_labels else 4))
        many = len(points) > 2
        for k, (name, nodes) in enumerate(points.items()):
            xy = [_xy(base, n) for n in nodes if n in base["nodes"]]
            if not xy:
                continue
            st = PLACE if many else (START if k == 0 else GOAL)
            legend = (label("代表地点", "places") if k == 0 else None) if many else tx(name)
            if node_labels:   # ノード名の円の後ろに大きく描き、円の周りに見えるようにする（凡例は通常の大きさ）
                ax.scatter([q[0] for q in xy], [q[1] for q in xy], zorder=4.5, **dict(st, s=st["s"] * (3.2 if st is GOAL else 7.5)))
                ax.scatter([], [], label=legend, **st)
            else:
                ax.scatter([q[0] for q in xy], [q[1] for q in xy], zorder=6, label=legend, **st)
            if many or not small:   # 地名は凡例だけでなく、図の中にも書く
                ax.annotate(tx(name), xy[0], xytext=(8, 6), textcoords="offset points", fontsize=SIZES["annotation"],
                            zorder=7, path_effects=[pe.withStroke(linewidth=3.5, foreground="white")])
        if node_labels:
            for n in base["nodes"]:
                x, y = _xy(base, n)
                ax.scatter([x], [y], s=560, facecolor="white", edgecolor="#1B2631", linewidth=1.6, zorder=5)
                ax.text(x, y, tx(n), ha="center", va="center", fontsize=SIZES["node_label"], zorder=8)
        ax.autoscale()
        ax.margins(0.10 if small else 0.03)
        ax.set_aspect("equal", adjustable="datalim")
        ax.set_xlabel("x [m]")
        ax.set_ylabel("y [m]")
        ax.set_title(vs.wrap_title(tx(title)))
        _legend_below(ax)
        _finish(fig, tx)
    return ax


def plot_curves(series, xlabel="", ylabel="", title="", logx=False, logy=False):
    """series = {"凡例": (x のリスト, y のリスト)}。y が None の点は描かない"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x}, {y if y is None else round(y, 4)})" for x, y in zip(xs, ys)))
        return None
    tx = _Text()
    with vs.style():
        fig, ax = plt.subplots(figsize=FIGSIZE["curve"])
        for i, (name, (xs, ys)) in enumerate(series.items()):
            pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=_MARKERS[i % len(_MARKERS)], color=_COLORS[i % len(_COLORS)],
                    ls=_LINESTYLES[i % len(_LINESTYLES)], markersize=8, label=tx(name))
        if logx:
            ax.set_xscale("log")
        if logy:
            ax.set_yscale("log")
        _axes_text(ax, tx, xlabel, ylabel, title)
        ax.grid(alpha=0.3)
        _legend_side(ax, len(series))
        _finish(fig, tx)
    return ax


def plot_bars(groups, series, xlabel="", ylabel="", title=""):
    """groups = ["平常時", ...]、series = {"凡例": [groups と同じ順の値]}。値が None の棒は描かない"""
    if not series or not groups:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, values in series.items():
            print(f"  {name}: " + ", ".join(f"{g}={v if v is None else round(v, 4)}" for g, v in zip(groups, values)))
        return None
    tx = _Text()
    hatches = ["", "//", "..", "xx", "\\\\", "++", "oo", "--"]
    with vs.style():
        fig, ax = plt.subplots(figsize=FIGSIZE["bar"])
        width = 0.8 / len(series)
        for i, (name, values) in enumerate(series.items()):
            xs = [g + (i - (len(series) - 1) / 2) * width for g in range(len(groups))]
            pts = [(x, v) for x, v in zip(xs, values) if v is not None]
            ax.bar([p[0] for p in pts], [p[1] for p in pts], width=width, color=_COLORS[i % len(_COLORS)],
                   hatch=hatches[i % len(hatches)], edgecolor="white", label=tx(name))
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([vs.wrap_title(tx(g), 8) for g in groups])
        _axes_text(ax, tx, xlabel, ylabel, title)
        ax.grid(alpha=0.3, axis="y")
        _legend_side(ax, len(series))
        _finish(fig, tx)
    return ax


def plot_scatter(points_by_name, xlabel="", ylabel="", title=""):
    """points_by_name = {"凡例": [(x, y), ...]}（移動時間とリスクなど）"""
    if not points_by_name:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, pts in points_by_name.items():
            print(f"  {name}: " + ", ".join(f"({x:.4g}, {y:.4g})" for x, y in pts))
        return None
    tx = _Text()
    with vs.style():
        fig, ax = plt.subplots(figsize=FIGSIZE["scatter"])
        for i, (name, pts) in enumerate(points_by_name.items()):
            ax.scatter([p[0] for p in pts], [p[1] for p in pts], color=_COLORS[i % len(_COLORS)], marker=_MARKERS[i % len(_MARKERS)],
                       s=70, edgecolors="white", linewidths=0.8, label=tx(name))
        _axes_text(ax, tx, xlabel, ylabel, title)
        ax.grid(alpha=0.3)
        _legend_side(ax, len(points_by_name))
        _finish(fig, tx)
    return ax
