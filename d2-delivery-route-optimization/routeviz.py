"""D2：図の表示（【教員提供コード】このファイルは編集しなくてよい）

  plot_route(points, route, depot=0, title, labels=None)  : 配送地点と訪問順（矢印）。直線で結んだ「訪問順の概念図」
  plot_routes(points, routes, depot=0, title)             : 複数のルート（車両ごと・改善の前後など）を色分けして表示
  plot_graph_path(coords, graph, paths, stops, title)     : 道路・通路のグラフの上に、実際に通る経路（ノードの列）を描く
  plot_grid(grid, paths, title)                           : グリッド（壁・障害物）と経路
  plot_curves(series, ...) / plot_bars(groups, series, ...) / plot_hist(values, ...)
  label(ja, en)                                           : 日本語フォントがあれば日本語、なければ英語のラベル

matplotlib がない環境では、図の代わりに「[図なし]」と主要な数値を文字で表示する（課題は進められる）。
「直線で結んだ訪問順の図」と「道路の上を走る経路の図」は別物なので、タイトルで区別する。
このファイルには、学生が実装する距離・ルート・探索の処理は書いていない。
"""

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3", "#937860", "#DA8BC3", "#8C8C8C"]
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


def plot_route(points, route, depot=0, title="", labels=None):
    """points = [(x, y), ...]（index が地点番号）、route = 配送先の訪問順（拠点を含めない）。拠点から出て拠点へ戻る"""
    return plot_routes(points, {"route": route} if route is not None else {}, depot, title, labels)


def plot_routes(points, routes, depot=0, title="", labels=None):
    """routes = {"凡例": 訪問順のリスト}。直線で結んだ訪問順の概念図（道路の形ではない）"""
    if not HAS_MPL:
        _no_mpl(title)
        for name, r in routes.items():
            print(f"  {name}: {[depot] + list(r) + [depot]}")
        return None
    _, ax = plt.subplots(figsize=(5.5, 5))
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    ax.scatter(xs, ys, s=18, color="#555555", zorder=3)
    ax.scatter([points[depot][0]], [points[depot][1]], s=120, marker="s", color="#C44E52", zorder=4,
               label=label("拠点", "depot"))
    for k, (name, r) in enumerate(routes.items()):
        seq = [depot] + list(r) + [depot]
        color = _COLORS[k % len(_COLORS)]
        for a, b in zip(seq, seq[1:]):
            ax.annotate("", xy=points[b], xytext=points[a],
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.2, alpha=0.85))
        ax.plot([], [], color=color, label=name)
    if labels:
        for i, text in labels.items():
            ax.annotate(str(text), points[i], fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_title(title)
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
    return ax


def plot_graph_path(coords, graph, paths=None, stops=None, title="", depot=None):
    """coords = {ノード: (x, y)}、graph = {ノード: [(隣, 重み), ...]}、paths = {"凡例": ノードの列}、stops = 配送地点のノード"""
    paths = paths or {}
    if not HAS_MPL:
        _no_mpl(title)
        for name, p in paths.items():
            print(f"  {name}: {len(p)} ノードを通る経路" if p else f"  {name}: 経路なし")
        return None
    _, ax = plt.subplots(figsize=(6, 6))
    for u, nbrs in graph.items():
        for v, _w in nbrs:
            if u in coords and v in coords:
                ax.plot([coords[u][0], coords[v][0]], [coords[u][1], coords[v][1]], color="#CCCCCC", lw=0.8, zorder=1)
    for k, (name, p) in enumerate(paths.items()):
        if p:
            ax.plot([coords[n][0] for n in p], [coords[n][1] for n in p], color=_COLORS[k % len(_COLORS)],
                    lw=2.2, alpha=0.85, label=name, zorder=2)
    if stops:
        ax.scatter([coords[s][0] for s in stops], [coords[s][1] for s in stops], s=30, color="#333333", zorder=3,
                   label=label("配送地点", "stops"))
    if depot is not None:
        ax.scatter([coords[depot][0]], [coords[depot][1]], s=120, marker="s", color="#C44E52", zorder=4,
                   label=label("拠点", "depot"))
    ax.set_title(title)
    ax.set_aspect("equal", adjustable="datalim")
    ax.legend(fontsize=8)
    plt.show()
    return ax


def plot_grid(grid, paths=None, title=""):
    """grid = 文字列のリスト（# は壁）。paths = {"凡例": [(行, 列), ...]}"""
    paths = paths or {}
    if not HAS_MPL:
        _no_mpl(title)
        rows = [list(r) for r in grid]
        for p in paths.values():
            for (r, c) in (p or [])[1:-1]:
                if rows[r][c] == ".":
                    rows[r][c] = "*"
        print("\n".join("  " + "".join(r) for r in rows))
        return None
    _, ax = plt.subplots(figsize=(6, 6 * len(grid) / max(1, len(grid[0]))))
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, color="#444444"))
            elif ch not in ".":
                ax.text(c, r, ch, ha="center", va="center", fontsize=8, color="#C44E52")
    for k, (name, p) in enumerate(paths.items()):
        if p:
            ax.plot([q[1] for q in p], [q[0] for q in p], color=_COLORS[k % len(_COLORS)], lw=2, label=name)
    ax.set_xlim(-0.5, len(grid[0]) - 0.5)
    ax.set_ylim(len(grid) - 0.5, -0.5)
    ax.set_aspect("equal")
    ax.set_title(title)
    if paths:
        ax.legend(fontsize=8)
    plt.show()
    return ax


def plot_curves(series, xlabel="", ylabel="", title="", logx=False, logy=False):
    """series = {"凡例": (x のリスト, y のリスト)}。y が None の点は描かない。凡例に「理論」「参考」を含む系列は破線"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x}, {y if y is None else round(y, 6)})" for x, y in zip(xs, ys)))
        return None
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, (xs, ys)) in enumerate(series.items()):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        style = "--" if any(w in name for w in ("理論", "参考", "theory", "reference")) else "-"
        ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                color=_COLORS[i % len(_COLORS)], label=name)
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
    """groups = ["uniform", ...]、series = {"凡例": [groups と同じ順の値]}。値が None の棒は描かない"""
    if not series or not groups:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, values in series.items():
            print(f"  {name}: " + ", ".join(f"{g}={v if v is None else round(v, 6)}" for g, v in zip(groups, values)))
        return None
    _, ax = plt.subplots(figsize=(7, 4))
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


def plot_hist(values_by_name, xlabel="", title="", bins=20):
    """values_by_name = {"凡例": 値のリスト}（待ち時間の分布など）"""
    if not values_by_name:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, vs in values_by_name.items():
            vs = sorted(vs)
            if vs:
                print(f"  {name}: n={len(vs)} 最小 {vs[0]:.3g} 中央値 {vs[len(vs) // 2]:.3g} 最大 {vs[-1]:.3g}")
        return None
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, vs) in enumerate(values_by_name.items()):
        ax.hist(vs, bins=bins, alpha=0.5, color=_COLORS[i % len(_COLORS)], label=name)
    ax.set_xlabel(xlabel)
    ax.set_title(title)
    ax.legend(fontsize=8)
    plt.show()
    return ax
