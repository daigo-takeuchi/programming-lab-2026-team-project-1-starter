"""D3：図の表示（【教員提供コード】このファイルは編集しなくてよい）

  plot_network(graph, layers=None, paths=None, points=None, title="", arrows=False)
      交通ネットワーク（局所的な平面座標 x_m・y_m）の上に、次を色分けして描く
        layers = {"closed": 辺 ID の集合, "restricted": ..., "restored": ..., "delayed": ...}
        paths  = {"凡例": 辺 ID のリスト}（平常時の経路・再計画した経路など）
        points = {"凡例": ノード ID のリスト}（出発地・目的地・避難施設など）
      arrows=True なら、paths の向きを矢印で示す（一方通行・流入規制の確認用）
  plot_curves(series, ...) / plot_bars(groups, series, ...) / plot_scatter(points_by_name, ...)
  label(ja, en)

座標は緯度経度から作った局所的な平面座標 [m]（狭い範囲の近似）。外部の地図タイルは使わない（インターネット接続なしで描ける）。
matplotlib がない環境では、図の代わりに「[図なし]」と主要な数値を文字で表示する（課題は進められる）。
このファイルには、学生が実装する探索・規制・再計画の処理は書いていない。
"""

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.collections import LineCollection
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3", "#937860", "#DA8BC3", "#8C8C8C"]
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_LAYER_STYLE = {"closed": ("#C44E52", 2.2, "物理的な閉塞", "closed"),
                "restricted": ("#DD8452", 1.6, "交通規制", "regulated"),
                "delayed": ("#CCB974", 1.4, "流入抑制（遅れ）", "inflow suppression"),
                "restored": ("#55A868", 2.0, "復旧", "restored"),
                "emergency_road": ("#8172B3", 1.4, "緊急自動車専用路など", "emergency roads"),
                "rail": ("#555555", 1.0, "鉄道", "rail"),
                "bridge": ("#4C9BE8", 1.8, "橋・高架（OSM の bridge）", "bridges")}
_JP_FONT = None
if HAS_MPL:
    _installed = {f.name for f in font_manager.fontManager.ttflist}
    for _name in ["Yu Gothic", "Meiryo", "MS Gothic", "BIZ UDGothic", "Noto Sans CJK JP",
                  "Noto Sans JP", "IPAexGothic", "IPAGothic", "Hiragino Sans", "TakaoGothic"]:
        if _name in _installed:
            _JP_FONT = _name
            matplotlib.rcParams["font.family"] = _name
            break


def label(ja, en):
    return ja if _JP_FONT else en


def _no_mpl(title):
    print(f"[図なし] matplotlib がないため、文字で表示します：{title}")


def _xy(graph, node):
    n = graph["nodes"][node]
    return n["x_m"], n["y_m"]


def plot_network(graph, layers=None, paths=None, points=None, title="", arrows=False, base_graph=None):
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
    _, ax = plt.subplots(figsize=(7, 7))
    segs = [[_xy(base, e["from"]), _xy(base, e["to"])] for e in base["edges"].values()]
    ax.add_collection(LineCollection(segs, colors="#D0D0D0", linewidths=0.6, zorder=1))
    for name, ids in layers.items():
        color, lw, ja, en = _LAYER_STYLE.get(name, ("#333333", 1.5, name, name))
        s = [[_xy(base, base["edges"][i]["from"]), _xy(base, base["edges"][i]["to"])] for i in ids if i in base["edges"]]
        if s:
            ax.add_collection(LineCollection(s, colors=color, linewidths=lw, zorder=2, label=label(ja, en)))
    for k, (name, p) in enumerate(paths.items()):
        if not p:
            continue
        color = _COLORS[k % len(_COLORS)]
        pts = [_xy(base, base["edges"][p[0]]["from"])] + [_xy(base, base["edges"][i]["to"]) for i in p]
        ax.plot([q[0] for q in pts], [q[1] for q in pts], color=color, lw=2.6, alpha=0.85, zorder=3, label=name)
        if arrows:
            for i in p[:: max(1, len(p) // 12)]:
                a, b = _xy(base, base["edges"][i]["from"]), _xy(base, base["edges"][i]["to"])
                ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", color=color, lw=1.2), zorder=4)
    for k, (name, nodes) in enumerate(points.items()):
        xs = [_xy(base, n)[0] for n in nodes if n in base["nodes"]]
        ys = [_xy(base, n)[1] for n in nodes if n in base["nodes"]]
        ax.scatter(xs, ys, s=60, marker=_MARKERS[(k + 1) % len(_MARKERS)], color=_COLORS[(k + 3) % len(_COLORS)],
                   zorder=5, label=name, edgecolors="white")
    ax.autoscale()
    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xlabel("x [m]")
    ax.set_ylabel("y [m]")
    ax.set_title(title)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(fontsize=8, loc="best")
    plt.show()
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
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, (xs, ys)) in enumerate(series.items()):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=_MARKERS[i % len(_MARKERS)], color=_COLORS[i % len(_COLORS)], label=name)
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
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
    _, ax = plt.subplots(figsize=(7.5, 4))
    width = 0.8 / len(series)
    for i, (name, values) in enumerate(series.items()):
        xs = [g + (i - (len(series) - 1) / 2) * width for g in range(len(groups))]
        pts = [(x, v) for x, v in zip(xs, values) if v is not None]
        ax.bar([p[0] for p in pts], [p[1] for p in pts], width=width, color=_COLORS[i % len(_COLORS)], label=name)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups, rotation=20, fontsize=8)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)
    plt.show()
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
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, pts) in enumerate(points_by_name.items()):
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], color=_COLORS[i % len(_COLORS)], marker=_MARKERS[i % len(_MARKERS)], label=name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
    return ax
