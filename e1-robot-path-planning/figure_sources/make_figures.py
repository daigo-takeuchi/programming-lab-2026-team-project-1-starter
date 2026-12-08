"""【教員用】E1 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。円は scatter か、縦横比をそろえた軸に描く。
- 地図・経路・木は図のための**架空の小さな例**。data/ の地図（tiny_wall・room など）と学生の関数・solutions/ は使わない
  （【動作確認】の期待値と実験 C1〜C5・A・B・C の結果を図で見せないため）。膨張・衝突・先読み点は、本文の定義どおりに**手で求めた値**を描く。
- 第3.6章の理論計算量の表（設計 E1-Tab01）は作らない：同じ章の【記入欄】（学生が計算量を書く表）の答えになるため。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の E1（9 件のうち図 8 件）。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> e1-robot-path-planning/figure_sources/make_figures.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.dont_write_bytecode = True

import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle, Wedge  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"
GRAY = "#6B7280"
OCC = "#374151"
INFL = "#9CA3AF"


def grid_axes(fig, rect, w, h):
    """セル 1 つ = 1 単位の、縦横比をそろえた軸（y は上向き。行 0 が上）"""
    ax = fig.add_axes(rect)
    ax.set_xlim(-0.05, w + 0.05)
    ax.set_ylim(-0.05, h + 0.05)
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def cell(ax, h, r, c, color="white", text=None, fs=None, tc=None, ec="#D1D5DB", lw=0.8):
    ax.add_patch(Rectangle((c, h - r - 1), 1, 1, facecolor=color, edgecolor=ec, lw=lw))
    if text is not None:
        ax.text(c + 0.5, h - r - 0.5, text, ha="center", va="center", fontsize=fs or S.FS["note"], color=tc or S.INK, weight="bold")


def fig01():
    """架空の倉庫の見取り図 → Occupancy Grid → 2 次元のリスト"""
    fig = S.figure(1000, 1180)
    top = S.blank_axes(fig, rect=(0, 0.58, 1, 0.42), xlim=(0, 10), ylim=(0, 4.9))
    top.text(0.2, 4.6, "① 架空の倉庫の見取り図（10 m × 6 m）", fontsize=S.FS["label"], weight="bold", va="center")
    ax = fig.add_axes((0.04, 0.6, 0.5, 0.34))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color(GRAY)
    for x, y, w, h in [(2, 1, 1, 4), (5, 2, 1, 4), (7.6, 0, 0.8, 2.2)]:
        ax.add_patch(Rectangle((x, y), w, h, facecolor="#C9A66B", edgecolor="#8B6B3A", lw=1.5))
    ax.add_patch(Circle((0.8, 0.8), 0.35, facecolor=S.INPUT, edgecolor="white", lw=1.5))
    ax.text(0.8, 0.8, "R", ha="center", va="center", color="white", fontsize=S.FS["small"], weight="bold")
    ax.add_patch(Rectangle((8.7, 4.6), 0.9, 0.9, facecolor=S._alpha(S.GOOD, 0.25), edgecolor=S.GOOD, lw=2))
    ax.text(9.15, 5.05, "G", ha="center", va="center", color=S.GOOD, fontsize=S.FS["small"], weight="bold")
    top.text(5.75, 3.7, "茶色：棚（通れない）", fontsize=S.FS["note"], va="center")
    top.text(5.75, 3.1, "R：ロボット（大きさがある）", fontsize=S.FS["note"], va="center", color=S.INPUT)
    top.text(5.75, 2.5, "G：目的地", fontsize=S.FS["note"], va="center", color=S.GOOD)
    top.text(5.75, 1.6, "迷路の最短路との違い：ロボットの大きさ・\n連続した動き・地図にない障害物・\nセンサーで見える範囲（第0章）", fontsize=S.FS["note"], va="center", color=GRAY)
    mid = S.blank_axes(fig, rect=(0, 0.25, 1, 0.33), xlim=(0, 10), ylim=(0, 3.9))
    mid.text(0.2, 3.6, "② 1 m ごとのセルに分けた Occupancy Grid（6 行 × 10 列、解像度 1 m）", fontsize=S.FS["label"], weight="bold", va="center")
    occ = set()
    for x, y, w, h in [(2, 1, 1, 4), (5, 2, 1, 4), (7.6, 0, 0.8, 2.2)]:
        for c in range(10):
            for r in range(6):
                cx, cy = c + 0.5, 6 - r - 0.5
                if x <= cx <= x + w and y <= cy <= y + h:
                    occ.add((r, c))
    g = grid_axes(fig, (0.04, 0.265, 0.5, 0.29), 10, 6)
    for r in range(6):
        for c in range(10):
            cell(g, 6, r, c, OCC if (r, c) in occ else "white")
    cell(g, 6, 5, 0, S._alpha(S.INPUT, 0.35), "S", fs=S.FS["small"])
    cell(g, 6, 0, 9, S._alpha(S.GOOD, 0.35), "G", fs=S.FS["small"])
    mid.text(5.75, 2.6, "黒：OCCUPIED（1）\n白：FREE（0）\n灰：UNKNOWN（−1、まだ見ていない）", fontsize=S.FS["note"], va="center")
    mid.text(5.75, 1.1, "棚の端がセルの中心にかからないところは\nFREE になる（格子は近似。第1.2・1.3章）", fontsize=S.FS["small"], va="center", color=GRAY)
    bot = S.blank_axes(fig, rect=(0, 0, 1, 0.25), xlim=(0, 10), ylim=(0, 2.95))
    bot.text(0.2, 2.65, "③ プログラムの中では 2 次元のリスト（cells[行][列]）", fontsize=S.FS["label"], weight="bold", va="center")
    rows = ["".join("1 " if (r, c) in occ else "0 " for c in range(10)) for r in range(6)]
    bot.text(0.5, 1.2, "\n".join(f"row {r}:  " + rows[r] for r in range(6)), fontsize=S.FS["small"], family="monospace", va="center")
    bot.text(5.75, 1.6, "セル (行, 列) ↔ 中心の座標 (x, y) [m]\nは grid.cell_to_world・world_to_cell\nで変換する（第0.2章）", fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "E1-Fig01.png")


def fig02():
    """4 近傍・8 近傍と、角のすり抜けの禁止"""
    fig = S.figure(1000, 760)
    S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7.6)).text(0.2, 7.3, "隣のセルへの移動と、そのコスト", fontsize=S.FS["label"], weight="bold", va="center")
    for k, (title, diag) in enumerate([("(a) 4 近傍：上・右・下・左", False), ("(b) 8 近傍：斜めの 4 方向を加える", True)]):
        g = grid_axes(fig, (0.05 + k * 0.48, 0.42, 0.4, 0.45), 3, 3)
        for r in range(3):
            for c in range(3):
                cell(g, 3, r, c)
        cell(g, 3, 1, 1, S._alpha(S.INPUT, 0.35), "現在", fs=S.FS["small"])
        for dr, dc in [(-1, 0), (0, 1), (1, 0), (0, -1)] + ([(-1, -1), (-1, 1), (1, 1), (1, -1)] if diag else []):
            d = abs(dr) + abs(dc) == 2
            g.annotate("", xy=(1.5 + dc * 0.62, 1.5 - dr * 0.62), xytext=(1.5 + dc * 0.3, 1.5 - dr * 0.3),
                       arrowprops=dict(arrowstyle="-|>", color=S.PROCESS if d else S.GOOD, lw=2.2, mutation_scale=16))
            g.text(1.5 + dc * 1.05, 1.5 - dr * 1.05, "√2" if d else "1", ha="center", va="center", fontsize=S.FS["small"], color=S.PROCESS if d else S.GOOD)
        fig.text(0.05 + k * 0.48, 0.9, title, fontsize=S.FS["note"], weight="bold")
    lab = S.blank_axes(fig, rect=(0, 0, 1, 0.4), xlim=(0, 10), ylim=(0, 3.0))
    lab.text(0.2, 2.75, "(c) 斜めの移動は、横に並ぶ 2 つのセルが両方とも自由なときだけ（角のすり抜けの禁止）", fontsize=S.FS["note"], weight="bold", va="center")
    for k, (blocked, ok) in enumerate([(None, True), ((0, 0), False)]):
        g = grid_axes(fig, (0.08 + k * 0.48, 0.03, 0.17, 0.28), 2, 2)
        for r in range(2):
            for c in range(2):
                cell(g, 2, r, c, OCC if (r, c) == blocked else "white")
        cell(g, 2, 1, 0, S._alpha(S.INPUT, 0.35), "S", fs=S.FS["small"])
        cell(g, 2, 0, 1, S._alpha(S.GOOD, 0.35), "G", fs=S.FS["small"])
        g.annotate("", xy=(1.5, 1.5), xytext=(0.5, 0.5), arrowprops=dict(arrowstyle="-|>", color=S.GOOD if ok else S.BAD, lw=2.6, mutation_scale=18,
                                                                         linestyle="-" if ok else "--"))
        lab.text(2.8 + k * 4.8, 1.25, "2 つとも自由 → 斜めに進める\n（コスト √2）" if ok else "片方が障害物 → 斜めは禁止\n（角をかすめて体が当たる）\n→ 右に進んでから上へ",
                 fontsize=S.FS["note"], va="center", color=S.GOOD if ok else S.BAD)
    return S.save_png(fig, FIG / "E1-Fig02.png")


def fig03():
    """ロボットの大きさと、障害物の膨張（C 空間）。R = radius 0.5 + margin 0.1 = 0.6、解像度 1 m"""
    fig = S.figure(1000, 820)
    S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.2)).text(0.2, 7.9, "半径 0.5 m のロボット、margin 0.1 m → R ＝ 0.6 m（解像度 1 m の 5 × 5 の地図）",
                                                       fontsize=S.FS["note"], weight="bold", va="center")
    obst = {(2, 2)}
    R = 0.6

    def dist_to_box(r, c, br, bc):
        cx, cy = c + 0.5, r + 0.5
        dx = max(bc - cx, 0, cx - (bc + 1))
        dy = max(br - cy, 0, cy - (br + 1))
        return math.hypot(dx, dy)

    infl = set()
    for r in range(5):
        for c in range(5):
            edge = min(c + 0.5, 5 - (c + 0.5), r + 0.5, 5 - (r + 0.5))
            if any(dist_to_box(r, c, br, bc) <= R for br, bc in obst) or edge <= R:
                infl.add((r, c))
    for k, (title, inflated) in enumerate([("(a) 元の地図：ロボットは円", False), ("(b) 膨張した地図（C 空間）：ロボットは点", True)]):
        g = grid_axes(fig, (0.05 + k * 0.48, 0.2, 0.42, 0.62), 5, 5)
        for r in range(5):
            for c in range(5):
                col = OCC if (r, c) in obst else (INFL if inflated and (r, c) in infl else "white")
                cell(g, 5, r, c, col)
        if not inflated:
            for (x, y), ok in [((1.5, 1.5), True), ((2.5, 3.6), False)]:
                g.add_patch(Circle((x, y), 0.5, facecolor=S._alpha(S.GOOD if ok else S.BAD, 0.25), edgecolor=S.GOOD if ok else S.BAD, lw=2))
                g.plot([x], [y], "o", color=S.GOOD if ok else S.BAD, ms=5)
        else:
            g.plot([1.5], [1.5], "o", color=S.GOOD, ms=9)
            g.plot([2.5, 2.5], [3.5, 3.5], "o", color=S.BAD, ms=9)
        fig.text(0.05 + k * 0.48, 0.85, title, fontsize=S.FS["note"], weight="bold")
    fig.text(0.05, 0.12, "濃い灰：元の障害物　薄い灰：膨張で障害物にしたセル（セルの中心から障害物・地図の辺までの距離が R 以下）", fontsize=S.FS["small"])
    fig.text(0.05, 0.07, "上下左右の隣：中心から障害物まで 0.5 ≤ 0.6 → 障害物。斜めの隣：√(0.5²＋0.5²) ≈ 0.71 > 0.6 → 自由", fontsize=S.FS["small"])
    fig.text(0.05, 0.02, "地図の外周のセル：中心から辺まで 0.5 ≤ 0.6 → 障害物（地図の外は障害物）。値は図のための例", fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "E1-Fig03.png")


def fig04():
    """線分の上の点だけを調べると、細い障害物をすり抜ける"""
    fig = S.figure(1000, 700)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7))
    ax.set_aspect("equal")
    ax.text(0.2, 6.7, "p → q の線分に沿って半径 r の円（ロボット）が動く", fontsize=S.FS["label"], weight="bold", va="center")
    p, q = (1.0, 2.2), (8.6, 4.6)
    ax.add_patch(Rectangle((3.75, 1.8), 0.2, 3.0, facecolor=OCC, edgecolor=OCC))
    ax.text(3.85, 5.05, "細い障害物（box）", ha="center", fontsize=S.FS["small"])
    ux, uy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(ux, uy)
    nx, ny = -uy / L * 0.45, ux / L * 0.45
    ax.add_patch(Polygon([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)],
                         facecolor=S._alpha(S.BAD, 0.12), edgecolor="none"))
    for e in (p, q):
        ax.add_patch(Circle(e, 0.45, facecolor=S._alpha(S.BAD, 0.12), edgecolor="none"))
    ax.plot([p[0], q[0]], [p[1], q[1]], color=S.INPUT, lw=2.4)
    for t in [0, 0.25, 0.5, 0.75, 1.0]:
        x, y = p[0] + ux * t, p[1] + uy * t
        ax.add_patch(Circle((x, y), 0.45, fill=False, edgecolor=S.GOOD, lw=1.6, ls="--"))
        ax.plot([x], [y], "o", color=S.GOOD, ms=6)
    ax.text(p[0] - 0.2, p[1] - 0.75, "p", fontsize=S.FS["label"], weight="bold", ha="center")
    ax.text(q[0] + 0.2, q[1] + 0.6, "q", fontsize=S.FS["label"], weight="bold", ha="center")
    ax.text(0.3, 1.0, "緑の破線の円：線分の上の 5 点だけを調べる方法（サンプリング）→ どの円も障害物に当たらない（誤り）",
            fontsize=S.FS["small"], color=S.GOOD)
    ax.text(0.3, 0.45, "赤い帯：線分全体を動く円が通る範囲 → 障害物と重なる。第1.3章は、線分と長方形の交差と距離で正確に判定する",
            fontsize=S.FS["small"], color=S.BAD)
    return S.save_png(fig, FIG / "E1-Fig04.png")


def fig05():
    """BFS・Dijkstra・A* が展開する範囲の違い（模式図。実測ではない）"""
    fig = S.figure(1000, 560)
    S.blank_axes(fig, xlim=(0, 10), ylim=(0, 5.6)).text(0.2, 5.3, "同じ障害物のない地図で、S から G まで探すときに展開する範囲（模式図）",
                                                       fontsize=S.FS["note"], weight="bold", va="center")
    W, H = 11, 7
    s, gl = (3, 1), (3, 9)
    panels = [("(a) BFS（手数の順）", lambda r, c: abs(r - s[0]) + abs(c - s[1]) <= 7),
              ("(b) Dijkstra（g の小さい順）", lambda r, c: math.hypot(r - s[0], c - s[1]) <= 7.3),
              ("(c) A*（f ＝ g ＋ h の小さい順）", lambda r, c: math.hypot(r - s[0], c - s[1]) + math.hypot(r - gl[0], c - gl[1]) <= 9.2)]
    for k, (title, inside) in enumerate(panels):
        g = grid_axes(fig, (0.02 + k * 0.33, 0.12, 0.3, 0.68), W, H)
        for r in range(H):
            for c in range(W):
                cell(g, H, r, c, S._alpha(S.PROCESS, 0.45) if inside(r, c) else "white", ec="#E5E7EB", lw=0.5)
        cell(g, H, s[0], s[1], S.INPUT, "S", fs=S.FS["small"], tc="white")
        cell(g, H, gl[0], gl[1], S.GOOD, "G", fs=S.FS["small"], tc="white")
        fig.text(0.02 + k * 0.33, 0.83, title, fontsize=S.FS["small"], weight="bold")
    fig.text(0.02, 0.04, "茶色：展開したセル（形の違いを示す模式図。セルの数は実験 C1・C2 で自分の実装を使って数える）", fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "E1-Fig05.png")


def fig06():
    """RRT の 1 回の拡張：サンプル → 最も近いノード → steer → 衝突判定"""
    fig = S.figure(1000, 700)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7))
    ax.set_aspect("equal")
    nodes = [(1.0, 1.2), (2.4, 1.8), (2.0, 3.1), (3.6, 2.6), (3.2, 4.2)]
    parents = [None, 0, 0, 1, 2]
    for i, pp in enumerate(parents):
        if pp is not None:
            ax.plot([nodes[pp][0], nodes[i][0]], [nodes[pp][1], nodes[i][1]], color="#60A5FA", lw=2)
    ax.scatter([n[0] for n in nodes], [n[1] for n in nodes], s=90, color=S.INPUT, zorder=5)
    ax.text(nodes[0][0], nodes[0][1] - 0.45, "start（木の根）", ha="center", fontsize=S.FS["small"])
    rand, near = (7.6, 3.6), nodes[3]
    step = 1.2
    d = math.hypot(rand[0] - near[0], rand[1] - near[1])
    new = (near[0] + (rand[0] - near[0]) * step / d, near[1] + (rand[1] - near[1]) * step / d)
    ax.plot([near[0], rand[0]], [near[1], rand[1]], color=GRAY, lw=1.4, ls=":")
    ax.scatter([rand[0]], [rand[1]], s=140, marker="X", color=S.PROCESS, zorder=6)
    ax.text(rand[0] + 0.2, rand[1] + 0.25, "① x_rand（乱数のサンプル）", fontsize=S.FS["small"], color=S.PROCESS)
    ax.scatter([near[0]], [near[1]], s=260, facecolor="none", edgecolor=S.AI, lw=2.4, zorder=6)
    ax.text(near[0] - 0.1, near[1] - 0.6, "② 最も近いノード\n（nearest_node）", fontsize=S.FS["small"], color=S.AI, ha="center", va="top")
    ax.plot([near[0], new[0]], [near[1], new[1]], color=S.GOOD, lw=3)
    ax.scatter([new[0]], [new[1]], s=120, color=S.GOOD, zorder=6)
    ax.text(new[0] + 0.15, new[1] - 0.6, "③ x_new（steer：最大 step_size だけ進む）", fontsize=S.FS["small"], color=S.GOOD)
    ax.add_patch(Rectangle((5.8, 0.6), 1.4, 1.4, facecolor=OCC))
    ax.text(6.5, 0.3, "障害物", ha="center", fontsize=S.FS["small"])
    ax.text(0.3, 6.6, "④ near → x_new の線分が衝突しなければ、x_new を木に加える（親は near）。衝突するなら捨てて、次のサンプルへ",
            fontsize=S.FS["small"], weight="bold")
    ax.text(0.3, 6.1, "ゴールの近くに届くまで、①〜④ をくり返す。乱数の seed を固定すると、同じ木ができる（再現できる）", fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "E1-Fig06.png")


def fig07():
    """動的な環境：観測 → 地図の更新 → 再計画の判定 → 移動（pathsim.simulate_dynamic の 1 ステップ）"""
    fig = S.figure(1000, 820)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.2))
    S.box(ax, 0.3, 6.6, 4.2, 1.2, "真の環境（シミュレータだけが使う）\npathsim.true_map_at(scenario, t)", color=S.BAD, fontsize=S.FS["small"])
    S.box(ax, 5.5, 6.6, 4.2, 1.2, "観測した地図 known\n（計画器が使ってよいのはこちらだけ）", color=S.INPUT, fontsize=S.FS["small"])
    steps = [("① 観測", "センサーの範囲のセルだけ、\n真の環境の値を見る"), ("② 地図の更新", "見えたセルの値を known に書く\n（update_observed_map）"),
             ("③ 再計画の判定", "should_replan：fixed・on_change・periodic"), ("④ 必要なら再計画", "現在位置から known の上で\n経路を作り直す"),
             ("⑤ 1 マス移動", "次のセルが known で通れないなら\nその場で待つ（安全停止）")]
    for k, (t, sub) in enumerate(steps):
        y = 5.2 - k * 1.15
        S.box(ax, 1.6, y, 2.6, 0.9, t, color=STUDENT if k in (1, 2) else S.PROCESS, ls="--" if k in (1, 2) else "-", fontsize=S.FS["note"], weight="bold")
        ax.text(4.45, y + 0.45, sub, fontsize=S.FS["small"], va="center")
        if k < 4:
            S.arrow(ax, 2.9, y - 0.02, 2.9, y - 0.22, color=GRAY, lw=1.4)
    ax.annotate("", xy=(1.55, 5.65), xytext=(1.55, 0.6), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.4, connectionstyle="bar,fraction=-0.25"))
    ax.text(0.45, 3.0, "次の\nステップ", fontsize=S.FS["small"], color=GRAY, ha="left", va="center")
    S.arrow(ax, 2.4, 6.55, 2.4, 6.15, color=S.BAD, lw=1.6)
    ax.text(9.8, 0.15, "破線の枠：学生が実装する関数（Route B）", ha="right", fontsize=S.FS["small"], color=STUDENT)
    return S.save_png(fig, FIG / "E1-Fig07.png")


def fig08():
    """Pure Pursuit：最も近い点から経路に沿って lookahead 先の目標点と、向きの誤差 α"""
    fig = S.figure(1000, 720)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7.2))
    ax.set_aspect("equal")
    path = [(0.6, 1.0), (4.0, 1.0), (6.0, 3.0), (6.0, 6.2)]
    ax.plot([p[0] for p in path], [p[1] for p in path], color=GRAY, lw=2.2, ls="--")
    ax.text(0.6, 0.55, "経路（点の列）", fontsize=S.FS["small"], color=GRAY)
    rob, th = (2.2, 1.9), math.radians(-10)
    near = (2.2, 1.0)
    tgt = (4.0 + 1.2 / math.sqrt(2), 1.0 + 1.2 / math.sqrt(2))     # 最も近い点から経路に沿って 1.8 + 1.2 = 3.0 m 先
    ax.add_patch(Circle(rob, 0.32, facecolor=S.INPUT, edgecolor="white", lw=1.5, zorder=5))
    ax.annotate("", xy=(rob[0] + 1.3 * math.cos(th), rob[1] + 1.3 * math.sin(th)), xytext=rob,
                arrowprops=dict(arrowstyle="-|>", color=S.INPUT, lw=2.4, mutation_scale=18))
    ax.text(rob[0] - 0.4, rob[1] + 0.55, "ロボット (x, y, θ)", fontsize=S.FS["small"], color=S.INPUT)
    ax.plot([rob[0], near[0]], [rob[1], near[1]], color=S.AI, lw=1.4, ls=":")
    ax.scatter([near[0]], [near[1]], s=80, color=S.AI, zorder=6)
    ax.text(near[0] + 0.1, near[1] - 0.45, "最も近い点", fontsize=S.FS["small"], color=S.AI)
    ax.plot([near[0], 4.0, tgt[0]], [1.0, 1.0, tgt[1]], color=S.PROCESS, lw=4, alpha=0.6)
    ax.text(4.3, 0.45, "経路に沿って lookahead [m]", fontsize=S.FS["small"], color=S.PROCESS)
    ax.scatter([tgt[0]], [tgt[1]], s=160, marker="*", color=S.BAD, zorder=6)
    ax.text(tgt[0] + 0.2, tgt[1] - 0.1, "先読み点（目標点）", fontsize=S.FS["small"], color=S.BAD)
    ax.plot([rob[0], tgt[0]], [rob[1], tgt[1]], color=S.BAD, lw=1.6)
    a_t = math.degrees(math.atan2(tgt[1] - rob[1], tgt[0] - rob[0]))
    ax.add_patch(Wedge(rob, 0.9, math.degrees(th), a_t, facecolor=S._alpha(S.BAD, 0.2), edgecolor=S.BAD))
    ax.text(rob[0] + 1.0, rob[1] + 0.05, "α", fontsize=S.FS["label"], color=S.BAD, weight="bold")
    ax.text((rob[0] + tgt[0]) / 2 + 0.3, (rob[1] + tgt[1]) / 2 + 0.15, "L_d", fontsize=S.FS["note"], color=S.BAD)
    ax.text(6.6, 5.6, "向きの制御：\nω ＝ k_heading · e\nv ＝ v_max · max(0, cos e)", fontsize=S.FS["small"], va="center")
    ax.text(6.6, 3.9, "Pure Pursuit：\nv ＝ v_max\nω ＝ v · 2 sin α ／ L_d", fontsize=S.FS["small"], va="center")
    ax.text(0.3, 6.7, "lookahead が小さい → 経路に忠実だが振動しやすい。大きい → 滑らかだが角を内側に切る", fontsize=S.FS["small"], weight="bold")
    return S.save_png(fig, FIG / "E1-Fig08.png")


def main():
    font = S.setup()
    fs = [fig01(), fig02(), fig03(), fig04(), fig05(), fig06(), fig07(), fig08()]
    nbs = {"main": {"source": "E1_robot_path_planning_starter.ipynb", "prototype": "E1_robot_path_planning_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": None,   # E1 の指紋は文字列（metadata.e1_generator）で、vlbuild の形式（source_fingerprint の辞書）と違う。上書きの防止は E1 の build_notebook.py が行う
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    spec = [
        ("E1-Fig01", "e1-002", "実環境から Occupancy Grid へ（架空の倉庫）", "概念図・模式図",
         "架空の倉庫の見取り図を 1 m ごとのセルに分け、棚のセルを OCCUPIED、通れるセルを FREE とした Occupancy Grid と、プログラムの中の 2 次元のリスト",
         "架空の倉庫（10 m × 6 m）を 1 m ごとのセルに分けた **Occupancy Grid** と、プログラムの中の表し方です。\n\n"
         "- ロボットの経路計画は、迷路の最短路に加えて、**ロボットの大きさ・連続した動き・地図にない障害物・見える範囲**を扱います（第0章）。\n"
         "- 棚の端がセルの中心にかからないところは FREE になります。格子は近似で、第1.2・1.3 章で補います。地図は図のための架空の例です。",
         "課題の全体像（実環境 → グリッド → データ）を数分でつかむ", ["第0.2 章の座標系・セルの記法と一致しているか"]),
        ("E1-Fig02", "e1-013", "4 近傍・8 近傍と、角のすり抜けの禁止", "概念図・模式図",
         "4 近傍の上下左右の移動はコスト 1、8 近傍の斜めの移動はコスト √2 で、斜めは横に並ぶ 2 つのセルが両方とも自由なときだけ許す様子",
         "`get_valid_neighbors` の仕様を図にしたものです。4 近傍は上・右・下・左（コスト 1）、8 近傍は斜めの 4 方向（コスト √2）を加えます。\n\n"
         "- 斜めの移動は、**横に並ぶ 2 つのセルの両方が自由なときだけ**許します（角のすり抜けの禁止）。",
         "近傍とコスト、斜めの条件を図でつかむ", ["第1.1 章の仕様と一致しているか", "近傍の順番など【動作確認】の期待値を示していないか"]),
        ("E1-Fig03", "e1-020", "ロボットの大きさと障害物の膨張（C 空間）", "概念図・模式図",
         "半径 0.5 m のロボットと margin 0.1 m で R 0.6 m とし、5 × 5 の地図で障害物の上下左右の隣と外周のセルを障害物にした膨張した地図と、斜めの隣は自由のまま残る様子",
         "`inflate_obstacles` の考え方です。障害物を R ＝ radius ＋ margin だけ膨らませれば、ロボットを**点**として探索できます。\n\n"
         "- 判定はセルの**中心**から障害物（正方形）・地図の辺までの距離が R **以下**かどうかです（接するときも障害物）。\n"
         "- この例では上下左右の隣（0.5）は障害物、斜めの隣（約 0.71）は自由です。値は図のための例で、【動作確認】の地図とは別です。",
         "C 空間と、膨張の判定の基準（中心からの距離）を図でつかむ", ["第1.2 章の定義（以下・中心・外周）と一致しているか", "inflate_obstacles の完成コードになっていないか"]),
        ("E1-Fig04", "e1-029", "線分の上の点だけを調べると、細い障害物をすり抜ける", "概念図・模式図",
         "p から q への線分の上の 5 点にロボットの円を置いて調べる方法では細い障害物に当たらないが、線分全体を動く円の通る帯は障害物と重なる様子",
         "線分の上の何点かだけを調べる方法（サンプリング）は、間隔より細い障害物を**すり抜けます**。`is_collision_free` は線分全体を正確に判定します。\n\n"
         "- 条件は、両端が地図の辺から radius より離れていること、どの障害物とも線分が交わらず、距離が radius より大きいことです（上の説明）。",
         "正確な衝突判定が必要な理由を図でつかむ", ["第1.3 章の条件と一致しているか"]),
        ("E1-Fig05", "e1-053", "BFS・Dijkstra・A* が展開する範囲の違い（模式図）", "概念図・模式図",
         "障害物のない地図で S から G まで探すとき、BFS は手数の菱形、Dijkstra は距離の円、A* は S と G を焦点とする細長い範囲を展開する模式図",
         "3 つの探索が**どちらの方向に広がるか**の模式図です（実測ではありません）。A* は f ＝ g ＋ h の小さい順に展開するので、ゴールの方向に偏ります。\n\n"
         "- 展開したセルの数は、実験 C1・C2 で自分の実装を使って数えます。障害物がある地図では形が変わります。",
         "f ＝ g ＋ h の効果の見通しを、実験の前に図でつかむ", ["実測値と誤解されないか", "実験 C1・C2 の結果の答えになりすぎていないか"]),
        ("E1-Fig06", "e1-081", "RRT の 1 回の拡張（サンプル・最も近いノード・steer・衝突判定）", "概念図・模式図",
         "乱数のサンプル x_rand に最も近い木のノードから step_size だけ進んだ x_new を作り、線分が衝突しなければ木に加える RRT の 1 ステップ",
         "Route A の `rrt_plan` の 1 回の拡張です。①サンプル → ②最も近いノード（`nearest_node`）→ ③`steer` → ④衝突判定、をくり返して木を伸ばします。\n\n"
         "- 乱数の seed を固定すると同じ木ができ、結果を再現できます。木と点の位置は図のための架空の例です。",
         "RRT の部品（nearest_node・steer・衝突判定）の役割を図でつかむ", ["第2A 章の仕様と一致しているか", "rrt_plan の完成コードの代わりになっていないか"]),
        ("E1-Fig07", "e1-100", "動的な環境：観測 → 地図の更新 → 再計画の判定 → 移動", "概念図・模式図",
         "真の環境と観測した地図を区別し、観測、地図の更新、再計画の判定、必要なら現在位置からの再計画、1 マス移動または安全停止をくり返す流れ",
         "Route B のシミュレータ（`pathsim.simulate_dynamic`）の 1 ステップです。計画器が使ってよいのは**観測した地図 known だけ**です（上の表）。\n\n"
         "- 破線の枠（地図の更新・再計画の判定）が学生の実装です。再計画の方式は上の表の 3 つです。",
         "真の環境と観測の区別、再計画の判定の位置づけを図でつかむ", ["第2B.1 章の表と一致しているか"]),
        ("E1-Fig08", "e1-124", "Pure Pursuit：先読み点と向きの誤差 α", "概念図・模式図",
         "経路の上でロボットに最も近い点から経路に沿って lookahead 先の先読み点と、ロボットの向きと先読み点への向きの差 α、距離 L_d、2 つの追従の方法の式",
         "Route C の先読み点（`select_lookahead_point`）と、2 つの追従の方法の入力です（式は上の表と同じ）。\n\n"
         "- lookahead が小さいと経路に忠実だが振動しやすく、大きいと滑らかだが角を内側に切ります。経路とロボットの位置は図のための例です。",
         "先読み点・α・L_d の意味を図でつかむ", ["第2C.2 章の定義と一致しているか"]),
    ]
    items = [fig(i, info, anchor_cell_id=a, design_id=i, title=t, kind=k, alt=al, caption=c, purpose=pu, review_points=rp)
             for info, (i, a, t, k, al, c, pu, rp) in zip(fs, spec)]
    p = vlmanifest.write_manifest(TOPIC, "E1", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
