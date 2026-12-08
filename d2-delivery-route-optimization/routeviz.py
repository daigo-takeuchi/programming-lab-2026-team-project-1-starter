"""D2：図の表示（【教員提供コード】このファイルは編集しなくてよい）

  plot_route(points, route, depot=0, title, labels=None)  : 配送地点と訪問順（矢印）。直線で結んだ「訪問順の概念図」
  plot_routes(points, routes, depot=0, title)             : 複数のルート（車両ごと・改善の前後など）を色分けして表示
  plot_graph_path(coords, graph, paths, stops, title)     : 道路・通路のグラフの上に、実際に通る経路（ノードの列）を描く
  plot_grid(grid, paths, title)                           : グリッド（壁・障害物）と経路
  plot_curves(series, ...) / plot_bars(groups, series, ...) / plot_hist(values, ...)
  label(ja, en)                                           : 日本語フォントがあれば日本語、なければ英語のラベル
  setup_japanese_font()                                   : 図の日本語フォントの準備（visual_style.setup_japanese_font と同じ）

matplotlib がない環境では、図の代わりに「[図なし]」と主要な数値を文字で表示する（課題は進められる）。
「直線で結んだ訪問順の図」と「道路の上を走る経路の図」は別物なので、タイトルで区別する。
このファイルには、学生が実装する距離・ルート・探索の処理は書いていない。
文字の大きさ・日本語フォントなど課題に依存しない設定は visual_style.py にある（v1.2 Visual Learning Edition）。
"""

try:
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

import visual_style as vs

_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#1F77B4", "#E66100", "#2CA02C", "#9467BD", "#8C564B", "#D81B60", "#5D5D5D", "#BCBD22"]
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
    """日本語フォントがあれば ja、なければ en を返す（図の文字化けを防ぐ）"""
    return ja if vs.japanese_available() else en


class _Text:
    """図に描く文字。日本語フォントがなく英語の表記もない文字は [1]・[2] … とし、図の下に対応を文字で示す"""

    def __init__(self):
        self.notes = []

    def __call__(self, s):
        s = "" if s is None else str(s)
        if vs.displayable(s):
            return s
        if s not in self.notes:
            self.notes.append(s)
        return f"[{self.notes.index(s) + 1}]"

    def report(self):
        if self.notes:
            print("（日本語フォントがないため、図の [番号] は次の意味です）" + "／".join(f"[{k}] {s}" for k, s in enumerate(self.notes, 1)))


def _legend(ax, n):
    """凡例は図の下に置く（線・点・棒と重ならないように）"""
    h = ax.get_position().height * ax.figure.get_figheight()
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.85 / h), ncol=min(n, 4), frameon=True, borderaxespad=0.0, handlelength=3.0)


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
    tx = _Text()
    styles = ["-", "--", ":", "-."]                    # 色だけに頼らない
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["tiny_graph"])
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        ax.scatter(xs, ys, s=40, color="#555555", zorder=3)
        ax.scatter([points[depot][0]], [points[depot][1]], s=180, marker="s", color="#C44E52", zorder=4,
                   label=tx(label("拠点", "depot")))
        for k, (name, r) in enumerate(routes.items()):
            seq = [depot] + list(r) + [depot]
            color = _COLORS[k % len(_COLORS)]
            ls = styles[k % len(styles)]
            for a, b in zip(seq, seq[1:]):
                ax.annotate("", xy=points[b], xytext=points[a],
                            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8, alpha=0.9, linestyle=ls, shrinkA=4, shrinkB=4, mutation_scale=14))
            ax.plot([], [], color=color, linestyle=ls, lw=1.8, label=tx(name))
        if labels:
            for i, text in labels.items():
                ax.annotate(tx(text), points[i], fontsize=SIZES["tick"] - 1, xytext=(5, 5), textcoords="offset points")
        ax.set_title(vs.wrap_title(tx(title)))
        ax.set_aspect("equal", adjustable="datalim")
        ax.grid(alpha=0.3)
        _legend(ax, 1 + len(routes))
        plt.show()
        tx.report()
    return ax


def plot_graph_path(coords, graph, paths=None, stops=None, title="", depot=None):
    """coords = {ノード: (x, y)}、graph = {ノード: [(隣, 重み), ...]}、paths = {"凡例": ノードの列}、stops = 配送地点のノード"""
    paths = paths or {}
    if not HAS_MPL:
        _no_mpl(title)
        for name, p in paths.items():
            print(f"  {name}: {len(p)} ノードを通る経路" if p else f"  {name}: 経路なし")
        return None
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["tiny_graph"])
        for u, nbrs in graph.items():
            for v, _w in nbrs:
                if u in coords and v in coords:
                    ax.plot([coords[u][0], coords[v][0]], [coords[u][1], coords[v][1]], color="#C8C8C8", lw=0.9, zorder=1)
        n = 0
        for k, (name, p) in enumerate(paths.items()):
            if p:
                ax.plot([coords[q][0] for q in p], [coords[q][1] for q in p], color=_COLORS[k % len(_COLORS)],
                        lw=2.8, alpha=0.9, label=tx(name), zorder=2)
                n += 1
        if stops:
            ax.scatter([coords[s][0] for s in stops], [coords[s][1] for s in stops], s=50, color="#333333", zorder=3,
                       label=tx(label("配送地点", "stops")))
            n += 1
        if depot is not None:
            ax.scatter([coords[depot][0]], [coords[depot][1]], s=180, marker="s", color="#C44E52", zorder=4,
                       label=tx(label("拠点", "depot")))
            n += 1
        ax.set_title(vs.wrap_title(tx(title)))
        ax.set_aspect("equal", adjustable="datalim")
        if n:
            _legend(ax, n)
        plt.show()
        tx.report()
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
    tx = _Text()
    with vs.style():
        w = 8.0
        h = min(9.0, max(3.0, w * len(grid) / max(1, len(grid[0])))) + 0.9
        _, ax = plt.subplots(figsize=(w, h))
        for r, row in enumerate(grid):
            for c, ch in enumerate(row):
                if ch == "#":
                    ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, color="#444444"))
                elif ch not in ".":
                    ax.text(c, r, tx(ch), ha="center", va="center", fontsize=SIZES["tick"], color="#C44E52", weight="bold")
        for k, (name, p) in enumerate(paths.items()):
            if p:
                ax.plot([q[1] for q in p], [q[0] for q in p], color=_COLORS[k % len(_COLORS)], lw=2.8, label=tx(name))
        ax.set_xlim(-0.5, len(grid[0]) - 0.5)
        ax.set_ylim(len(grid) - 0.5, -0.5)
        ax.set_aspect("equal")
        ax.set_title(vs.wrap_title(tx(title)))
        if paths:
            _legend(ax, len(paths))
        plt.show()
        tx.report()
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
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["curve"])
        for i, (name, (xs, ys)) in enumerate(series.items()):
            pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
            style = "--" if any(w in name for w in ("理論", "参考", "theory", "reference")) else "-"
            ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                    color=_COLORS[i % len(_COLORS)], markersize=7, label=tx(name))
        if logx:
            ax.set_xscale("log")
        if logy:
            ax.set_yscale("log")
        ax.set_xlabel(tx(xlabel))
        ax.set_ylabel(tx(ylabel))
        ax.set_title(vs.wrap_title(tx(title)))
        ax.grid(alpha=0.3)
        _legend(ax, len(series))
        plt.show()
        tx.report()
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
    tx = _Text()
    hatches = ["", "//", "..", "xx", "oo"]
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["bar"])
        width = 0.8 / len(series)
        for i, (name, values) in enumerate(series.items()):
            xs = [g + (i - (len(series) - 1) / 2) * width for g in range(len(groups))]
            pts = [(x, v) for x, v in zip(xs, values) if v is not None]
            ax.bar([p[0] for p in pts], [p[1] for p in pts], width=width, color=_COLORS[i % len(_COLORS)],
                   hatch=hatches[i % len(hatches)], edgecolor="white", label=tx(name))
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([tx(g) for g in groups], rotation=20, ha="right")
        ax.set_xlabel(tx(xlabel))
        ax.set_ylabel(tx(ylabel))
        ax.set_title(vs.wrap_title(tx(title)))
        ax.grid(alpha=0.3, axis="y")
        _legend(ax, len(series))
        plt.show()
        tx.report()
    return ax


def plot_hist(values_by_name, xlabel="", title="", bins=20):
    """values_by_name = {"凡例": 値のリスト}（待ち時間の分布など）"""
    if not values_by_name:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        _no_mpl(title)
        for name, vs_ in values_by_name.items():
            vs_ = sorted(vs_)
            if vs_:
                print(f"  {name}: n={len(vs_)} 最小 {vs_[0]:.3g} 中央値 {vs_[len(vs_) // 2]:.3g} 最大 {vs_[-1]:.3g}")
        return None
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["curve"])
        for i, (name, vals) in enumerate(values_by_name.items()):
            ax.hist(vals, bins=bins, alpha=0.55, color=_COLORS[i % len(_COLORS)], label=tx(name), edgecolor="white")
        ax.set_xlabel(tx(xlabel))
        ax.set_title(vs.wrap_title(tx(title)))
        _legend(ax, len(values_by_name))
        plt.show()
        tx.report()
    return ax
