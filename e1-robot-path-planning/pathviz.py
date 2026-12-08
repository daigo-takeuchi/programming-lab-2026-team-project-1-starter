"""E1：図（【教員提供コード】このファイルは編集しなくてよい）

matplotlib は**任意**です。入っていなければ、図の代わりに文字の地図・説明を表示して先へ進みます（エラーにしません）。
    AVAILABLE                         : matplotlib が使えるか
    show_grid(grid, path, marks, title)        : Occupancy Grid と経路（セル）。matplotlib がなければ文字の地図
    show_world(grid, paths, tree, title, radius) : 連続空間の経路（点の列）・RRT の木（nodes, parents）・ロボットの大きさ
    show_trajectory(grid, trajectory, path, title) : 経路の追従の軌跡
    show_series(xs, series, xlabel, ylabel, title, logy) : 実験結果の折れ線（series は {名前: 値のリスト}）
図は results/ に PNG で保存することもできる（save=ファイル名）。日本語のフォントがない環境でも崩れないよう、図の中の文字は英語にしている。
文字の大きさ・線の太さは、ほかの課題の visual_style.py（v1.2 Visual Learning Edition）と同じ値を _RC に持つ。
E1 は図の文字が英語なので、日本語フォントの導入は行わない（このファイルは OS のコマンドを実行しない）。描く内容・関数の引数は v1.1 と同じ。
"""

from pathlib import Path

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    AVAILABLE = True
except Exception:          # noqa: BLE001  入っていない・使えない環境では図を省略する
    AVAILABLE = False

# visual_style.SIZES・rc_params と同じ値（文字 14・題 17・軸のラベル 15・目盛 13・凡例 13、DPI 100）
_RC = {"font.size": 14, "axes.titlesize": 17, "axes.labelsize": 15, "xtick.labelsize": 13, "ytick.labelsize": 13,
       "legend.fontsize": 13, "legend.title_fontsize": 14, "figure.dpi": 100, "savefig.dpi": 100, "lines.linewidth": 2.5,
       "lines.markersize": 8, "axes.unicode_minus": False, "axes.titlepad": 10, "legend.framealpha": 0.92,
       "figure.facecolor": "white", "savefig.facecolor": "white"}

RESULTS = Path(__file__).resolve().parent / "results"


def _style():
    """共通スタイルの文脈（with の中だけ。matplotlib の既定は変えない）"""
    return matplotlib.rc_context(_RC)


def _legend(ax, n):
    """凡例は図の下に置く（経路・木・障害物と重ならないように）"""
    h = ax.get_position().height * ax.figure.get_figheight()
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.9 / h), ncol=min(n, 4), frameon=True, borderaxespad=0.0, handlelength=2.5)


def _size(grid):
    """地図の縦横比に合わせた図の大きさ（横 8 インチを基準に、縦は 3〜9 インチ）"""
    return (8.0, min(9.0, max(3.0, 8.0 * grid.height / max(grid.width, 1) + 0.8)))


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
    with _style():
        fig, ax = plt.subplots(figsize=_size(grid))
        _draw_cells(ax, grid)
        if path:
            pts = grid.cells_to_points(path)
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "-o", color="tab:blue", markersize=4, linewidth=2)
        for ch, cell in (marks or {}).items():
            if cell is not None:
                x, y = grid.cell_to_world(cell)
                ax.plot(x, y, "s", color="tab:green" if ch == "S" else "tab:red", markersize=10)
                ax.annotate(ch, (x, y), color="black", ha="center", va="bottom", fontsize=13, weight="bold",
                            xytext=(0, 5), textcoords="offset points")
        _finish(fig, title, save)


def show_world(grid, paths=None, tree=None, title=None, radius=None, save=None):
    """paths は {名前: 点のリスト}。tree は (nodes, parents)。radius を与えると経路の上にロボットの大きさの円を描く"""
    if not AVAILABLE:
        _note(title)
        return
    with _style():
        fig, ax = plt.subplots(figsize=_size(grid))
        _draw_cells(ax, grid)
        if tree:
            nodes, parents = tree
            for i, p in enumerate(parents):
                if p is not None:
                    ax.plot([nodes[p][0], nodes[i][0]], [nodes[p][1], nodes[i][1]], "-", color="#9ecae1", linewidth=0.8)
        for k, (name, pts) in enumerate((paths or {}).items()):
            if pts:
                ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", linewidth=2.4, label=name, color=f"C{k}")
                if radius:
                    for p in pts:
                        ax.add_patch(Circle(p, radius, fill=False, color=f"C{k}", alpha=0.4, linewidth=0.8))
        if paths:
            _legend(ax, len(paths))
        _finish(fig, title, save)


def show_trajectory(grid, trajectory, path=None, title=None, save=None):
    if not AVAILABLE:
        _note(title)
        return
    with _style():
        fig, ax = plt.subplots(figsize=_size(grid))
        _draw_cells(ax, grid)
        n = 1
        if path:
            ax.plot([p[0] for p in path], [p[1] for p in path], "--", color="gray", label="path", linewidth=1.8)
            n += 1
        ax.plot(trajectory["x"], trajectory["y"], "-", color="tab:orange", label="trajectory", linewidth=2.4)
        hits = [k for k, h in enumerate(trajectory["collision"]) if h]
        if hits:
            ax.plot([trajectory["x"][k] for k in hits], [trajectory["y"][k] for k in hits], "x", color="red", label="collision", markersize=9)
            n += 1
        _legend(ax, n)
        _finish(fig, title, save)


def show_series(xs, series, xlabel="", ylabel="", title=None, logy=False, save=None):
    if not AVAILABLE:
        _note(title)
        return
    markers = ["o", "s", "^", "D", "v", "P", "X", "*"]
    with _style():
        fig, ax = plt.subplots(figsize=(8.0, 5.0))
        for k, (name, ys) in enumerate(series.items()):
            ax.plot(xs, ys, "-", marker=markers[k % len(markers)], label=name, markersize=7, linewidth=2)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        if logy:
            ax.set_yscale("log")
        _legend(ax, len(series))
        ax.grid(alpha=0.3)
        _finish(fig, title, save)
