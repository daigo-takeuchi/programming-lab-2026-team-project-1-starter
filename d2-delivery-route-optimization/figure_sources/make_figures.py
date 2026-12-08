"""【教員用】D2 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 地点はすべて図のための**架空の配置**。data/（Tiny の Town 1・Town 2、Amazon、日本橋の道路）は使わない
  （cell-023 の【予測してから実行】「Town 2 で最近傍法は最適解を見つけるか」の答えを図で見せないため）。
- 学生の関数・solutions/ は使わない。距離行列の値は座標から math.hypot で求めた値（本文 2.1 の定義どおり）、
  2-opt の図は手で決めたルート、組合せの数は N! の式だけから描く。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の D2（7 件）。
採用 6 件：D2-Fig01〜Fig06（設計と同じ ID）。
設計 D2-Tab01（配送先データの構造表）は 1.1（cell-009）の表し方と 6.1（cell-052）の仕様に同じ内容があるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> d2-delivery-route-optimization/figure_sources/make_figures.py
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
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
GRAY = "#6B7280"
DEPOT = "#C44E52"

# 図のための架空の地点（km）。0 が拠点
PTS = [(5.0, 4.6), (1.4, 7.6), (3.2, 8.8), (7.4, 8.4), (8.8, 6.0), (8.2, 2.2), (5.6, 1.2), (2.0, 2.4), (1.0, 4.8)]


def _disc(ax, x, y, r, facecolor, edgecolor, lw, zorder):
    """円（軸の縦横比に関係なく真円）。半径 r は x 方向のデータ単位。scatter の点の大きさに換算する"""
    p0 = ax.transData.transform((x, y))
    p1 = ax.transData.transform((x + r, y))
    rpt = abs(p1[0] - p0[0]) * 72 / ax.figure.dpi
    ax.scatter([x], [y], s=(2 * rpt) ** 2, facecolor=facecolor, edgecolor=edgecolor, linewidths=lw, zorder=zorder)


def _arrow_between(ax, p, q, gap=0.5, **kw):
    """点 p から q への矢印。両端を gap だけ縮めて、矢印の先端が円に隠れないようにする"""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    S.arrow(ax, p[0] + ux * gap, p[1] + uy * gap, q[0] - ux * gap, q[1] - uy * gap, **kw)


def _point(ax, x, y, k, r=0.33, fs=None):
    if k == 0:
        ax.add_patch(Rectangle((x - 0.42, y - 0.42), 0.84, 0.84, facecolor=DEPOT, edgecolor="white", lw=1.5, zorder=4))
        ax.text(x, y, "0", ha="center", va="center", color="white", fontsize=fs or S.FS["label"], weight="bold", zorder=5)
    else:
        _disc(ax, x, y, r, "white", S.INPUT, 2, 4)
        ax.text(x, y, str(k), ha="center", va="center", fontsize=fs or S.FS["label"], zorder=5)


def fig01():
    """配送拠点と 8 か所の配送先（架空の地図）"""
    fig = S.figure(1000, 860)
    ax = S.blank_axes(fig, rect=(0.04, 0.14, 0.92, 0.84), xlim=(0, 10), ylim=(0, 10))
    ax.add_patch(Rectangle((0, 0), 10, 10, facecolor="#F6F8FA", edgecolor=S.MUTED, lw=1))
    ax.plot([0, 10], [3.6, 3.6], color="#D9DEE5", lw=7, zorder=1, solid_capstyle="butt")
    ax.plot([4.2, 4.2], [0, 10], color="#D9DEE5", lw=7, zorder=1, solid_capstyle="butt")
    ax.plot([0, 10], [6.8, 6.8], color="#E6EAEF", lw=4, zorder=1)
    ax.plot([6.6, 6.6], [0, 10], color="#E6EAEF", lw=4, zorder=1)
    for k, (x, y) in enumerate(PTS):
        _point(ax, x, y, k)
    fig.text(0.04, 0.085, "■ 0：配送拠点（depot）　○ 1〜8：配送先。灰色の帯は道路の模式（架空）", fontsize=S.FS["note"], va="center")
    fig.text(0.04, 0.035, "どの順番で回れば、拠点に戻るまでの距離・時間が最も短くなるか？", fontsize=S.FS["body"], weight="bold", va="center")
    return S.save_png(fig, FIG / "D2-Fig01.png")


def fig02():
    """2 地点の最短経路（上）と、複数地点の巡回順序（下）"""
    fig = S.figure(1000, 1160)
    # (a) 最短経路
    ax = S.blank_axes(fig, rect=(0.04, 0.53, 0.92, 0.44), xlim=(-0.6, 8.6), ylim=(-1.4, 4.6))
    ax.text(-0.5, 4.3, "(a) 最短経路問題：道路網の上で、2 地点 A → B の経路を求める", fontsize=S.FS["label"], weight="bold", va="center")
    nodes = {(i, j): (i * 2.0, j * 1.6) for i in range(5) for j in range(3)}
    for (i, j), (x, y) in nodes.items():
        for di, dj in ((1, 0), (0, 1)):
            if (i + di, j + dj) in nodes:
                x2, y2 = nodes[(i + di, j + dj)]
                ax.plot([x, x2], [y, y2], color=S.MUTED, lw=2.2, zorder=1)
    path = [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (4, 1), (4, 2)]
    ax.plot([nodes[n][0] for n in path], [nodes[n][1] for n in path], color=S.GOOD, lw=5, zorder=2, solid_capstyle="round")
    for (x, y) in nodes.values():
        _disc(ax, x, y, 0.14, "white", GRAY, 1.2, 3)
    for n, t in (((0, 0), "A"), ((4, 2), "B")):
        x, y = nodes[n]
        _disc(ax, x, y, 0.34, S.GOOD, "white", 1.5, 4)
        ax.text(x, y, t, ha="center", va="center", color="white", fontsize=S.FS["label"], weight="bold", zorder=5)
    ax.text(-0.5, -0.95, "入力：交差点と道路（グラフ）。出力：A から B へ通る交差点の列（第5章 Dijkstra）", fontsize=S.FS["note"], va="center")
    # (b) 巡回順序
    ax = S.blank_axes(fig, rect=(0.04, 0.02, 0.92, 0.49), xlim=(-0.4, 10.4), ylim=(-0.9, 10.4))
    ax.text(-0.3, 10.0, "(b) 巡回セールスマン問題：すべての配送先を 1 回ずつ回って拠点に戻る順番を求める", fontsize=S.FS["label"], weight="bold", va="center")
    order = [0, 8, 1, 2, 3, 4, 5, 6, 7, 0]
    for a, b in zip(order, order[1:]):
        _arrow_between(ax, PTS[a], PTS[b], gap=0.5, color=S.PROCESS, lw=2.2)
    for k, (x, y) in enumerate(PTS):
        _point(ax, x, y, k, r=0.36)
    ax.text(-0.3, -0.45, "入力：地点の間のコスト行列。出力：訪問の順番（例：0 → 8 → 1 → 2 → … → 7 → 0）。\n矢印は「順番」を表し、道路の形ではない",
            fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "D2-Fig02.png")


def fig03():
    """地点（左）と距離行列（右）の対応"""
    pts = [(1.0, 1.0), (4.0, 1.0), (4.0, 5.0), (1.0, 4.0)]
    n = len(pts)
    D = [[math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) for j in range(n)] for i in range(n)]
    fig = S.figure(1000, 720)
    ax = S.blank_axes(fig, rect=(0.03, 0.17, 0.40, 0.76), xlim=(0, 5.4), ylim=(0, 6.0))
    for i in range(n):
        for j in range(i + 1, n):
            ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], color=S.MUTED, lw=1.4, zorder=1)
    ax.plot([pts[0][0], pts[2][0]], [pts[0][1], pts[2][1]], color=S.PROCESS, lw=3.5, zorder=2)
    ax.text(2.2, 3.3, f"{D[0][2]:.1f} km", fontsize=S.FS["label"], color=S.PROCESS, weight="bold", ha="right", va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=3)
    for k, (x, y) in enumerate(pts):
        _point(ax, x, y, k, r=0.3)
    ax.text(0.1, 5.65, "地点（km、架空）", fontsize=S.FS["label"], weight="bold", va="center")
    ax2 = fig.add_axes((0.55, 0.17, 0.41, 0.62))
    ax2.set_xlim(-0.5, n - 0.5)
    ax2.set_ylim(n - 0.5, -0.5)
    for i in range(n):
        for j in range(n):
            hl = (i, j) in ((0, 2), (2, 0))
            fc = S._alpha(S.PROCESS, 0.35) if hl else ("#EEF0F3" if i == j else "white")
            ax2.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=fc, edgecolor=S.PROCESS if hl else S.MUTED, lw=3 if hl else 1, zorder=2 if hl else 1))
            ax2.text(j, i, f"{D[i][j]:.1f}", ha="center", va="center", fontsize=S.FS["label"], weight="bold" if hl else "normal", color=S.INK, zorder=3)
    ax2.set_xticks(range(n))
    ax2.set_yticks(range(n))
    ax2.tick_params(labelsize=S.FS["label"], length=0)
    for sp in ax2.spines.values():
        sp.set_visible(False)
    ax2.xaxis.set_ticks_position("top")
    ax2.set_xlabel("到着 j（列）", fontsize=S.FS["label"])
    ax2.xaxis.set_label_position("top")
    ax2.set_ylabel("出発 i（行）", fontsize=S.FS["label"])
    fig.text(0.55, 0.95, "距離行列 cost[i][j]（km）", fontsize=S.FS["label"], weight="bold", va="center")
    fig.text(0.03, 0.09, "茶色：地点 0 と 2 の直線距離 5.0 km は、行列の (0, 2) と (2, 0) に入る。対角（灰色）は 0。",
             fontsize=S.FS["note"], va="center")
    fig.text(0.03, 0.04, "直線距離では対称だが、道路の距離・時間（一方通行など）では非対称になることもある",
             fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "D2-Fig03.png")


def fig04():
    """訪問順の数 N! の増え方（対数の目盛）"""
    fig = S.figure(1000, 700)
    ax = fig.add_axes((0.13, 0.15, 0.82, 0.78))
    ns = list(range(1, 16))
    ax.plot(ns, [math.factorial(k) for k in ns], "o--", color=S.PROCESS, lw=2.6, markersize=7, label="訪問順の数 N!（理論）")
    ax.set_yscale("log")
    ax.set_xticks(ns)
    ax.set_xlabel("配送先の数 N（拠点を除く）", fontsize=S.FS["label"])
    ax.set_ylabel("訪問順の数（対数の目盛）", fontsize=S.FS["label"])
    ax.tick_params(labelsize=S.FS["note"])
    ax.grid(alpha=0.3)
    for k in (8, 10, 15):
        v = math.factorial(k)
        txt = f"{v:,}" if k < 15 else "約 1.3 × 10¹²"
        ax.annotate(f"N = {k}：{txt}", (k, v), textcoords="offset points", xytext=(-14, 4), ha="right", va="bottom", fontsize=S.FS["note"])
    ax.axvspan(0.5, 8.5, color=S._alpha(S.GOOD, 0.12))
    ax.text(4.5, 3e11, "全探索を使う範囲\n（max_customers = 8）", ha="center", va="center", fontsize=S.FS["note"], color=S.GOOD)
    ax.set_xlim(0.5, 15.5)
    ax.set_ylim(0.5, 1e14)
    ax.legend(loc="lower right", fontsize=S.FS["note"])
    return S.save_png(fig, FIG / "D2-Fig04.png")


def fig05():
    """2-opt：交差する 2 本の辺を付け替えて、部分を逆順にする"""
    P = {"拠点": (1.0, 4.0), "A": (3.0, 7.0), "B": (7.0, 7.0), "C": (8.6, 4.0), "D": (7.0, 1.0), "E": (3.0, 1.0)}
    before = ["拠点", "A", "D", "C", "B", "E", "拠点"]
    after = ["拠点", "A", "B", "C", "D", "E", "拠点"]

    def length(seq):
        return sum(math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]) for a, b in zip(seq, seq[1:]))

    fig = S.figure(1000, 1160)
    for k, (seq, rect, head, bad) in enumerate([(before, (0.04, 0.53, 0.92, 0.44), "変更前：拠点 → A → [D → C → B] → E → 拠点", ("A", "D", "B", "E")),
                                                 (after, (0.04, 0.07, 0.92, 0.44), "変更後：拠点 → A → [B → C → D] → E → 拠点（[ ] の部分を逆順）", ("A", "B", "D", "E"))]):
        ax = S.blank_axes(fig, rect=rect, xlim=(0, 10), ylim=(-0.6, 8.6))
        ax.text(0.1, 8.3, head, fontsize=S.FS["label"], weight="bold", va="center")
        hl = {(bad[0], bad[1]), (bad[2], bad[3])}
        for a, b in zip(seq, seq[1:]):
            on = (a, b) in hl or (b, a) in hl
            _arrow_between(ax, P[a], P[b], gap=0.55, color=(S.BAD if k == 0 else S.GOOD) if on else GRAY, lw=3.2 if on else 1.8)
        for name, (x, y) in P.items():
            depot = name == "拠点"
            _disc(ax, x, y, 0.42 if depot else 0.36, DEPOT if depot else "white", "white" if depot else S.INPUT, 2, 4)
            ax.text(x, y, name, ha="center", va="center", fontsize=S.FS["small"] if depot else S.FS["label"], color="white" if depot else S.INK, zorder=5)
        ax.text(9.9, 0.0, f"総距離 {length(seq):.1f}", ha="right", fontsize=S.FS["label"], color=S.BAD if k == 0 else S.GOOD, weight="bold")
        if k == 0:
            ax.text(5.0, 6.75, "辺 A–D と B–E が交差", ha="center", va="center", fontsize=S.FS["label"], color=S.BAD, weight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=2))
        else:
            ax.text(5.0, 4.0, "A–B と D–E に付け替え\n交差がなくなった", ha="center", va="center", fontsize=S.FS["label"], color=S.GOOD, weight="bold")
    fig.text(0.04, 0.03, "地点と距離は図のための架空の値（直線距離）。2-opt は、このような付け替えで短くなる限りくり返す（第4章 4.1）",
             fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "D2-Fig05.png")


def fig06():
    """直線距離と道路の距離（通行止めがある架空の碁盤目）"""
    fig = S.figure(1000, 800)
    ax = S.blank_axes(fig, rect=(0.04, 0.13, 0.92, 0.85), xlim=(-0.7, 8.7), ylim=(-1.0, 7.0))
    step = 2.0
    nodes = {(i, j): (i * step, j * step) for i in range(5) for j in range(4)}
    blocked = {((1, 0), (2, 0)), ((1, 1), (2, 1)), ((1, 2), (2, 2))}
    for (i, j), (x, y) in nodes.items():
        for di, dj in ((1, 0), (0, 1)):
            m = (i + di, j + dj)
            if m not in nodes:
                continue
            x2, y2 = nodes[m]
            if ((i, j), m) in blocked:
                ax.plot([x, x2], [y, y2], color=S.BAD, lw=2, ls=":", zorder=1)
                ax.text((x + x2) / 2, y + 0.28, "×", ha="center", va="center", color=S.BAD, fontsize=S.FS["label"], weight="bold")
            else:
                ax.plot([x, x2], [y, y2], color=S.MUTED, lw=2.4, zorder=1)
    road = [(1, 1), (1, 2), (1, 3), (2, 3), (2, 2), (2, 1)]
    ax.plot([nodes[n][0] for n in road], [nodes[n][1] for n in road], color=S.GOOD, lw=5, zorder=2, solid_capstyle="round", alpha=0.9)
    A, B = nodes[(1, 1)], nodes[(2, 1)]
    ax.plot([A[0], B[0]], [A[1], B[1]], color=S.PROCESS, lw=3, ls="--", zorder=2)
    for (x, y) in nodes.values():
        _disc(ax, x, y, 0.13, "white", GRAY, 1.2, 3)
    for (x, y), t in ((A, "A"), (B, "B")):
        _disc(ax, x, y, 0.36, S.INPUT, "white", 1.5, 4)
        ax.text(x, y, t, ha="center", va="center", color="white", fontsize=S.FS["label"], weight="bold", zorder=5)
    ax.text(3.0, 1.55, f"直線距離 {step:.0f} km", ha="center", fontsize=S.FS["label"], color=S.PROCESS, weight="bold")
    ax.text(3.0, 6.45, f"道路の距離 {step * 5:.0f} km（上の段まで回る）", ha="center", fontsize=S.FS["label"], color=S.GOOD, weight="bold")
    fig.text(0.04, 0.075, "灰色：道路（1 区間 2 km）、赤い点線 ×：通行止め（川・線路などの模式）、緑：A から B へ道路で行く最短経路", fontsize=S.FS["note"], va="center")
    fig.text(0.04, 0.03, "地図の上で近い 2 地点でも、道路では遠回りになることがある（架空の街。第5章・実験 3a）", fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "D2-Fig06.png")


def main():
    font = S.setup()
    f1, f2, f3, f4, f5, f6 = fig01(), fig02(), fig03(), fig04(), fig05(), fig06()
    nbs = {"main": {"source": "D2_delivery_route_optimization_starter.ipynb", "prototype": "D2_delivery_route_optimization_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "d2_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    items = [
        fig("D2-Fig01", f1, anchor_cell_id="cell-002", design_id="D2-Fig01", title="配送拠点と 8 か所の配送先（架空の地図）",
            alt="架空の地図の上に、四角の配送拠点 0 と、丸の配送先 1〜8 を配置した図。灰色の帯は道路の模式",
            kind="架空データを用いた説明図",
            caption="配送拠点（0）から出て 8 か所の配送先を回り、拠点に戻ります。**どの順番で回れば**最も短くなるでしょうか。\n\n"
                    "- 地点の配置は図のための**架空のもの**です（本文の Tiny データとは別）。\n"
                    "- 0.3 の表のとおり、「2 地点の間の道」を求める問題と「回る順番」を求める問題は別の問題です（次の図）。",
            purpose="課題の入口の問いを、地図で直感的につかむ", review_points=["Tiny の Town 2 の答えを示していないか"]),
        fig("D2-Fig02", f2, anchor_cell_id="cell-002", design_id="D2-Fig02", title="最短経路問題と巡回セールスマン問題の違い",
            alt="上は碁盤目の道路網の上で A から B への経路を緑で示した最短経路問題、下は 8 か所の配送先を 1 回ずつ回って拠点に戻る順番を矢印で示した巡回セールスマン問題",
            kind="概念図・模式図",
            caption="(a) **最短経路問題**は、道路網（グラフ）の上で **2 地点の間**の道を求めます（第5章 Dijkstra 法）。"
                    "(b) **巡回セールスマン問題（TSP）**は、**複数の地点を回る順番**を求めます（第3・4章）。\n\n"
                    "- (b) の矢印は「順番」を表し、道路の形ではありません。道路の上では、各区間を (a) の最短経路で走ります。\n"
                    "- (b) の順番は例で、最適とは限りません。地点は架空の配置です。",
            purpose="0.3 の表の 2 つの問題（Shortest Path と TSP）を混同しない", review_points=["0.3 の表の定義と一致しているか", "(b) が最適解と誤解されないか"]),
        fig("D2-Fig03", f3, anchor_cell_id="cell-012", design_id="D2-Fig03", title="地点と距離行列の対応",
            alt="左に架空の 4 地点（0〜3）と地点の間の線、右に 4 行 4 列の距離行列。地点 0 と 2 の直線距離 5.0 が行列の (0, 2) と (2, 0) に入ることを茶色で強調",
            kind="架空データを用いた説明図",
            caption="地点（左）の間の距離を、**行 = 出発 i、列 = 到着 j** の表（距離行列 `cost[i][j]`）にまとめます。"
                    "茶色は、地点 0 と 2 の直線距離 5.0 が `cost[0][2]` と `cost[2][0]` に入ることを示しています。\n\n"
                    "- 対角（自分から自分）は 0 です。直線距離では対称ですが、道路の距離・時間（一方通行など）では非対称になることがあります。\n"
                    "- 座標は図のための架空の値です。",
            purpose="build_cost_matrix・route_cost の行と列の意味を、実装の前に図でつかむ", review_points=["2.1 の仕様（行 = 出発、列 = 到着）と一致しているか"]),
        fig("D2-Fig04", f4, anchor_cell_id="cell-022", design_id="D2-Fig04", title="訪問順の数 N! の増え方（理論値）",
            alt="横軸が配送先の数 N（1〜15）、縦軸が対数の目盛の訪問順の数で、N の階乗が急に増える様子。N = 8 で 40,320、N = 10 で 3,628,800、N = 15 で約 1.3 × 10 の 12 乗",
            kind="理論的な関係を示す図",
            caption="配送先が N か所のとき、訪問順は **N! 通り**あります（3.1 の表）。縦軸は対数の目盛なので、直線より速く曲がって増えることは、"
                    "指数関数よりも速く増えることを表します。\n\n"
                    "- N = 8 で 40,320 通り、N = 10 で約 363 万通り、N = 15 で約 1.3 × 10¹² 通りです。全探索は N が小さいとき（max_customers = 8）だけ使います。\n"
                    "- 実際の計算時間は、第7章の実験 1 で測ります。",
            purpose="全探索が N の小さいときしか使えない理由（組合せ爆発）を理論で知る", review_points=["理論値であることが明確か", "実験 1 の答え（計算時間）を示していないか"]),
        fig("D2-Fig05", f5, anchor_cell_id="cell-034", design_id="D2-Fig05", title="2-opt による交差の解消（架空の 5 地点）",
            alt="上は、辺 A–D と B–E が交差するルート（総距離が長い）。下は、D から B の部分を逆順にして A–B と D–E に付け替え、交差がなくなったルート（総距離が短い）",
            kind="架空データを用いた説明図",
            caption="上のルートでは、辺 A–D と B–E が**交差**しています。[D → C → B] の部分を**逆順**にすると、辺が A–B と D–E に付け替わり、交差がなくなって総距離が短くなります。"
                    "これが 2-opt の 1 回の改善です（本文の「変更前・変更後」と同じ形）。\n\n"
                    "- 地点は図のための架空の配置、距離は直線距離です。\n"
                    "- 2-opt は、どの部分を逆順にしても改善しなくなるまで、これをくり返します（4.1 の手順）。",
            purpose="two_opt の「部分の反転＝2 本の辺の付け替え」を図でつかむ", review_points=["two_opt の完成コードになっていないか", "本文の例（A〜E）と矛盾しないか"]),
        fig("D2-Fig06", f6, anchor_cell_id="cell-040", design_id="D2-Fig06", title="直線距離と道路の距離（架空の碁盤目の街）",
            alt="碁盤目の道路で、隣り合う A と B の間が通行止めのため、直線距離 2 km に対して、道路では上の段まで回って 10 km になる様子",
            kind="架空データを用いた説明図",
            caption="地図の上で近い A と B（直線距離 2 km）でも、間の道が**通行止め**（川・線路などの模式）だと、道路では上の段まで回って 10 km になります。"
                    "道路の上の距離は、グラフの**最短経路**（Dijkstra 法）で求めます。\n\n"
                    "- 架空の街です。実験 3a（Synthetic の街）・3b（日本橋の実道路）で、直線距離と道路の距離の違いを確かめます。",
            purpose="直線距離（コスト行列の近似）と道路の距離の違い、Dijkstra を学ぶ理由を図でつかむ", review_points=["実験 3a の結果（比の値）を示していないか"]),
    ]
    p = vlmanifest.write_manifest(TOPIC, "D2", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
