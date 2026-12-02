"""E1：図（【教員提供コード】このファイルは編集しなくてよい）

matplotlib は**任意**です。入っていなければ、図の代わりに文字の地図・説明を表示して先へ進みます（エラーにしません）。
    AVAILABLE                         : matplotlib が使えるか
    show_grid(grid, path, marks, title)        : Occupancy Grid と経路（セル）。matplotlib がなければ文字の地図
    show_world(grid, paths, tree, title, radius) : 連続空間の経路（点の列）・RRT の木（nodes, parents）・ロボットの大きさ
    show_trajectory(grid, trajectory, path, title) : 経路の追従の軌跡
    show_series(xs, series, xlabel, ylabel, title, logy) : 実験結果の折れ線（series は {名前: 値のリスト}）
図は results/ に PNG で保存することもできる（save=ファイル名）。日本語のフォントがない環境でも崩れないよう、図の中の文字は英語にしている。
"""

from pathlib import Path

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    AVAILABLE = True
except Exception:          # noqa: BLE001  入っていない・使えない環境では図を省略する
    AVAILABLE = False

RESULTS = Path(__file__).resolve().parent / "results"


def _finish(fig, title, save):
    if title:
        fig.axes[0].set_title(title)
    if save:
        RESULTS.mkdir(exist_ok=True)
        fig.savefig(RESULTS / save, dpi=120, bbox_inches="tight")
    plt.show()
    plt.close(fig)


def _note(title):
    print(f"（matplotlib がないので図「{title or ''}」は省略しました。数値の結果は表で確かめてください）")


def _draw_cells(ax, grid):
    colors = {0: "#ffffff", 1: "#333333", -1: "#b0b0b0"}
    for r in range(grid.height):
        for c in range(grid.width):
            v = grid.cells[r][c]
            if v:
                x0, y0, x1, y1 = grid.cell_box((r, c))
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color=colors[v], linewidth=0))
    b = grid.bounds()
    ax.set_xlim(b[0], b[2])
    ax.set_ylim(b[1], b[3])
    ax.set_aspect("equal")
    ax.set_xlabel("x [m]")
    ax.set_ylabel("y [m]")


def show_grid(grid, path=None, marks=None, title=None, save=None):
    if not AVAILABLE:
        print(title or grid.name)
        print(grid.render(path, marks))
        return
    fig, ax = plt.subplots(figsize=(6, 6 * grid.height / max(grid.width, 1) + 0.5))
    _draw_cells(ax, grid)
    if path:
        pts = grid.cells_to_points(path)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-o", color="tab:blue", markersize=3)
    for ch, cell in (marks or {}).items():
        if cell is not None:
            x, y = grid.cell_to_world(cell)
            ax.plot(x, y, "s", color="tab:green" if ch == "S" else "tab:red", markersize=8)
            ax.annotate(ch, (x, y), color="black", ha="center", va="bottom")
    _finish(fig, title, save)


def show_world(grid, paths=None, tree=None, title=None, radius=None, save=None):
    """paths は {名前: 点のリスト}。tree は (nodes, parents)。radius を与えると経路の上にロボットの大きさの円を描く"""
    if not AVAILABLE:
        _note(title)
        return
    fig, ax = plt.subplots(figsize=(6, 6 * grid.height / max(grid.width, 1) + 0.5))
    _draw_cells(ax, grid)
    if tree:
        nodes, parents = tree
        for i, p in enumerate(parents):
            if p is not None:
                ax.plot([nodes[p][0], nodes[i][0]], [nodes[p][1], nodes[i][1]], "-", color="#9ecae1", linewidth=0.6)
    for k, (name, pts) in enumerate((paths or {}).items()):
        if pts:
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", linewidth=1.8, label=name, color=f"C{k}")
            if radius:
                for p in pts:
                    ax.add_patch(Circle(p, radius, fill=False, color=f"C{k}", alpha=0.4, linewidth=0.6))
    if paths:
        ax.legend(loc="best", fontsize=8)
    _finish(fig, title, save)


def show_trajectory(grid, trajectory, path=None, title=None, save=None):
    if not AVAILABLE:
        _note(title)
        return
    fig, ax = plt.subplots(figsize=(6, 6 * grid.height / max(grid.width, 1) + 0.5))
    _draw_cells(ax, grid)
    if path:
        ax.plot([p[0] for p in path], [p[1] for p in path], "--", color="gray", label="path")
    ax.plot(trajectory["x"], trajectory["y"], "-", color="tab:orange", label="trajectory")
    hits = [k for k, h in enumerate(trajectory["collision"]) if h]
    if hits:
        ax.plot([trajectory["x"][k] for k in hits], [trajectory["y"][k] for k in hits], "x", color="red", label="collision")
    ax.legend(loc="best", fontsize=8)
    _finish(fig, title, save)


def show_series(xs, series, xlabel="", ylabel="", title=None, logy=False, save=None):
    if not AVAILABLE:
        _note(title)
        return
    fig, ax = plt.subplots(figsize=(6, 4))
    for name, ys in series.items():
        ax.plot(xs, ys, "-o", label=name, markersize=3)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if logy:
        ax.set_yscale("log")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    _finish(fig, title, save)
