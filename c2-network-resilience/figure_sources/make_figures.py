"""【教員用】C2 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- グラフはすべて**手で書いた架空の小さなグラフ**（ノード・エッジ・座標をこのファイルに直接書く）。netdata のデータセット、
  学生の関数・solutions/ は使わない。連結成分・障害後の島の数などは**手で数えた値**を書く（BFS・DFS の完成コードを書かない）。
- 曲線の図（C2-Fig06）は数値のない模式図。実際の曲線は学生の実験（第5・6章）で求める。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の C2（8 件）。
採用 7 件：C2-Fig01〜Fig07（設計と同じ ID）。設計 C2-Tab01（構造の比較表）は第2章 2.2（cell-017）の表と重なるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> c2-network-resilience/figure_sources/make_figures.py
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
from matplotlib.patches import Circle, Rectangle  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"
GRAY = "#6B7280"
COMP_COLORS = [S.INPUT, S.PROCESS, S.AI, S.GOOD]
COMP_MARKS = ["●", "■", "▲", "◆"]


def solid(c, a):
    """白と混ぜた不透明の色（エッジがノードの下に透けないように）"""
    r, g, b, _ = S._alpha(c, 1.0)
    return (1 - a + a * r, 1 - a + a * g, 1 - a + a * b)


def draw(ax, pos, edges, r=0.32, fills=None, removed=(), removed_edges=(), labels=True, fs=None, lw=2.0, ecolors=None, ewidths=None):
    """小さなグラフ。pos = {ノード: (x, y)}。removed のノードは × と灰色、removed_edges は灰色の点線"""
    fs = fs or S.FS["label"]
    for u, v in removed_edges:
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=S.MUTED, ls=":", lw=2.4, zorder=1)
    for k, (u, v) in enumerate(edges):
        c = (ecolors or {}).get((u, v), (ecolors or {}).get((v, u), "#4B5563"))
        w = (ewidths or {}).get((u, v), (ewidths or {}).get((v, u), lw))
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=c, lw=w, zorder=1)
    for n, (x, y) in pos.items():
        if n in removed:
            ax.add_patch(Circle((x, y), r, facecolor="#E5E7EB", edgecolor=GRAY, lw=1.5, ls="--", zorder=2))
            ax.text(x, y, "×", ha="center", va="center", fontsize=fs + 4, color=S.BAD, zorder=3)
            continue
        fc = (fills or {}).get(n, solid(S.INPUT, 0.25))
        if isinstance(fc, tuple) and len(fc) == 4:     # 半透明の指定は白と混ぜた不透明の色にする
            r_, g_, b_, a_ = fc
            fc = (1 - a_ + a_ * r_, 1 - a_ + a_ * g_, 1 - a_ + a_ * b_)
        ax.add_patch(Circle((x, y), r, facecolor=fc, edgecolor=S.INK, lw=1.4, zorder=2))
        if labels:
            ax.text(x, y, str(n), ha="center", va="center", fontsize=fs, zorder=3)


def fig01():
    """課題の全体像：表す → 調べる → 障害 → 比べる → 回復、と性能の時間変化の模式図"""
    fig = S.figure(1000, 1180)
    ax = S.blank_axes(fig, rect=(0, 0.33, 1, 0.67), xlim=(0, 10), ylim=(0, 7.9))
    steps = [("第2〜3章　ネットワークを表す", "ノードとエッジ → 隣接リスト（dict）、次数", S.INPUT),
             ("第4章　つながりを調べる", "BFS・DFS、連結成分、最大連結成分", S.INPUT),
             ("第5章　障害を起こす", "ノード障害・エッジ障害、ランダム障害と次数の大きいノードの障害", S.BAD),
             ("第6章　構造を比べる", "リング・スター・メッシュ・ランダム・スモールワールド・スケールフリー", S.GOOD),
             ("第7章　回復・改善する", "復旧の順番、エッジの追加と費用", S.AI)]
    y = 7.85
    for k, (t1, t2, c) in enumerate(steps):
        y -= 1.5
        S.box(ax, 0.2, y, 9.6, 1.22, f"{t1}\n{t2}", color=c, fontsize=S.FS["body"], ls="--" if k < 3 else "-", lw=2.2 if k < 3 else 1.6)
        if k:
            S.arrow(ax, 5.0, y + 1.5, 5.0, y + 1.25)
    ax.text(9.75, 7.7, "破線の枠：学生が実装する関数が中心の章", ha="right", fontsize=S.FS["note"], color=STUDENT)
    # 下：機能（最大連結成分の割合など）の時間変化の模式図
    a2 = fig.add_axes((0.1, 0.07, 0.84, 0.22))
    t = [0, 1, 1.0001, 2.2, 3.4, 4.6, 6]
    s = [1, 1, 0.42, 0.42, 0.7, 0.92, 0.92]
    a2.plot(t, s, color=S.INK, lw=2.6)
    a2.set_xlim(0, 6)
    a2.set_ylim(0, 1.15)
    a2.set_xticks([])
    a2.set_yticks([])
    a2.set_xlabel("時間（障害の発生 → 復旧の操作）", fontsize=S.FS["label"])
    a2.set_ylabel("つながりの指標", fontsize=S.FS["label"])
    for sp in ("top", "right"):
        a2.spines[sp].set_visible(False)
    a2.annotate("", xy=(1.15, 0.44), xytext=(1.15, 0.98), arrowprops=dict(arrowstyle="<->", color=S.BAD, lw=1.8))
    a2.text(1.3, 0.72, "Robustness（頑健性）\n低下がどれだけ小さいか", fontsize=S.FS["note"], color=S.BAD, va="center")
    a2.text(3.3, 0.28, "Recovery（回復）\n復旧でどれだけ戻るか", fontsize=S.FS["note"], color=S.AI, va="center")
    a2.annotate("", xy=(4.4, 0.86), xytext=(2.6, 0.45), arrowprops=dict(arrowstyle="->", color=S.AI, lw=1.8))
    a2.text(5.95, 1.07, "Resilience：抵抗・維持・回復を含む考え方", fontsize=S.FS["note"], color=S.GOOD, ha="right")
    return S.save_png(fig, FIG / "C2-Fig01.png")


# ---- 架空の 12 ノードの構造（座標・エッジを手で書く） ----
def ring_pos(n, cx, cy, r):
    return {i: (cx + r * math.cos(math.pi / 2 - 2 * math.pi * i / n), cy + r * math.sin(math.pi / 2 - 2 * math.pi * i / n)) for i in range(n)}


N12 = 12
STRUCTS = {
    "ring": ("リング型", [(i, (i + 1) % N12) for i in range(N12)]),
    "star": ("スター型（中心 0）", [(0, i) for i in range(1, N12)]),
    "mesh": ("メッシュ型（3×4 の格子）", [(r * 4 + c, r * 4 + c + 1) for r in range(3) for c in range(3)] + [(r * 4 + c, (r + 1) * 4 + c) for r in range(2) for c in range(4)]),
    "random": ("ランダム型", [(0, 5), (0, 9), (1, 4), (1, 7), (2, 6), (2, 11), (3, 8), (3, 10), (4, 9), (5, 7), (6, 10), (7, 11), (8, 2), (9, 3), (10, 1), (11, 4), (6, 0)]),
    "small": ("スモールワールド型（リング＋近道）", [(i, (i + 1) % N12) for i in range(N12)] + [(i, (i + 2) % N12) for i in range(0, N12, 2)] + [(0, 6), (3, 9)]),
    "scale": ("スケールフリー型（ハブあり）", [(0, i) for i in (1, 2, 3, 4, 5, 6)] + [(1, 7), (1, 8), (1, 2), (2, 9), (3, 10), (5, 11), (7, 8), (0, 9)]),
}


def fig02():
    """6 つの構造（同じ 12 ノード）"""
    fig = S.figure(1000, 1560)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 15.6))
    keys = list(STRUCTS)
    for k, key in enumerate(keys):
        name, edges = STRUCTS[key]
        col, row = k % 2, k // 2
        cx, cy = 2.5 + col * 5.0, 13.2 - row * 4.9
        if key == "mesh":
            pos = {r * 4 + c: (cx - 1.65 + c * 1.1, cy + 1.1 - r * 1.1) for r in range(3) for c in range(4)}
        elif key in ("star", "scale"):
            pos = {0: (cx, cy)}
            pos |= {i + 1: (cx + 1.75 * math.cos(math.pi / 2 - 2 * math.pi * i / 11), cy + 1.75 * math.sin(math.pi / 2 - 2 * math.pi * i / 11)) for i in range(11)}
        else:
            pos = ring_pos(N12, cx, cy, 1.75)
        deg = {}
        for u, v in edges:
            deg[u] = deg.get(u, 0) + 1
            deg[v] = deg.get(v, 0) + 1
        hub = max(deg.values())
        fills = {n: S._alpha(S.BAD, 0.45) for n, d in deg.items() if d == hub and key in ("star", "scale")}
        draw(ax, pos, edges, r=0.27, fills=fills, fs=S.FS["small"], lw=1.6)
        ax.text(cx, cy - 2.25, f"{name}\nエッジ {len(edges)} 本", ha="center", va="top", fontsize=S.FS["label"])
    ax.text(0.1, 0.25, "どれもノードは 12 個。赤はハブ（次数が最大のノード）", fontsize=S.FS["note"], color=GRAY)
    return S.save_png(fig, FIG / "C2-Fig02.png")


# 3.1 の本文と同じ 4 ノードのグラフ（A–B、A–C、B–D、C–D）
G4 = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]}


def fig03():
    """図・隣接リスト・隣接行列の対応"""
    fig = S.figure(1000, 1160)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(-0.8, 10.8))
    ax.text(0.1, 10.45, "(1) 図", fontsize=S.FS["heading"], weight="bold", va="center")
    pos = {"A": (3.0, 9.3), "B": (6.8, 9.3), "C": (3.0, 7.3), "D": (6.8, 7.3)}
    edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]
    draw(ax, pos, edges, r=0.42, fs=S.FS["node"], ecolors={("A", "B"): S.BAD}, ewidths={("A", "B"): 3.6})
    ax.text(4.9, 9.55, "エッジ A–B", ha="center", fontsize=S.FS["note"], color=S.BAD)
    ax.text(0.1, 6.25, "(2) 隣接リスト（dict：ノード → 隣接ノードの list、小さい順）", fontsize=S.FS["heading"], weight="bold", va="center")
    for k, (n, nb) in enumerate(G4.items()):
        y = 5.55 - k * 0.6
        txt = ", ".join(f'"{x}"' for x in nb)
        ax.text(1.0, y, f'"{n}": [{txt}]', fontsize=S.FS["body"], family="monospace", va="center",
                color=S.BAD if n in ("A", "B") else S.INK)
    ax.text(5.6, 4.85, "A–B は A の行と B の行の両方に入る（無向）", fontsize=S.FS["note"], color=S.BAD, va="center")
    ax.text(0.1, 2.85, "(3) 隣接行列（つながっていれば 1）", fontsize=S.FS["heading"], weight="bold", va="center")
    names = list(G4)
    x0, y0, w = 2.0, 2.0, 0.62
    for j, n in enumerate(names):
        ax.text(x0 + j * w + w / 2, y0 + 0.35, n, ha="center", fontsize=S.FS["label"], weight="bold")
    for i, a in enumerate(names):
        ax.text(x0 - 0.3, y0 - i * w - w / 2 + 0.02, a, ha="center", va="center", fontsize=S.FS["label"], weight="bold")
        for j, b in enumerate(names):
            hl = {a, b} == {"A", "B"}
            ax.add_patch(Rectangle((x0 + j * w, y0 - (i + 1) * w), w, w, facecolor=S._alpha(S.BAD, 0.3) if hl else "white", edgecolor=GRAY))
            ax.text(x0 + j * w + w / 2, y0 - i * w - w / 2, "1" if b in G4[a] else "0", ha="center", va="center", fontsize=S.FS["body"])
    ax.text(5.0, 0.9, "ノード数 n なら n × n マス\n（1 万ノードで 1 億マス）", fontsize=S.FS["body"], va="center")
    return S.save_png(fig, FIG / "C2-Fig03.png")


# 架空の 9 ノードのグラフ（3 つの連結成分。手で数えた）
CC_POS = {"H": (1.2, 3.2), "I": (2.6, 3.9), "J": (2.6, 2.4), "K": (4.0, 3.2), "L": (5.6, 3.9), "M": (7.0, 3.9), "N": (6.3, 2.5), "P": (8.8, 3.2), "Q": (8.8, 1.5)}
CC_EDGES = [("H", "I"), ("H", "J"), ("I", "K"), ("J", "K"), ("L", "M"), ("L", "N"), ("M", "N"), ("P", "Q")]
CC_COMPONENTS = [["H", "I", "J", "K"], ["L", "M", "N"], ["P", "Q"]]


def fig04():
    """連結成分と最大連結成分"""
    fig = S.figure(1000, 640)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 6.4))
    fills = {n: S._alpha(COMP_COLORS[k], 0.45) for k, comp in enumerate(CC_COMPONENTS) for n in comp}
    pos = {n: (x, y + 1.1) for n, (x, y) in CC_POS.items()}
    draw(ax, pos, CC_EDGES, r=0.36, fills=fills, fs=S.FS["label"])
    for k, comp in enumerate(CC_COMPONENTS):
        xs = [pos[n][0] for n in comp]
        ys = [pos[n][1] for n in comp]
        ax.add_patch(Rectangle((min(xs) - 0.6, min(ys) - 0.6), max(xs) - min(xs) + 1.2, max(ys) - min(ys) + 1.2, facecolor="none",
                               edgecolor=COMP_COLORS[k], lw=2.4 if k == 0 else 1.4, ls="-" if k == 0 else "--"))
        ax.text((min(xs) + max(xs)) / 2, max(ys) + 0.78, f"{COMP_MARKS[k]} 成分 {k + 1}：{len(comp)} ノード", ha="center", fontsize=S.FS["label"], color=COMP_COLORS[k], weight="bold")
    ax.text(0.2, 1.05, "連結成分は 3 つ。最大連結成分は成分 1（4 ノード、実線の枠）", fontsize=S.FS["body"], va="center")
    ax.text(0.2, 0.4, "同じ成分の中は互いに行き来できる。違う成分の間には経路がない", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C2-Fig04.png")


# 架空の 7 ノードのグラフ（障害の前後。島の数は手で数えた）
F_POS = {"R": (1.0, 1.0), "S": (2.6, 1.8), "T": (2.6, 0.2), "U": (4.4, 1.0), "V": (6.2, 1.0), "W": (7.8, 1.8), "X": (7.8, 0.2)}
F_EDGES = [("R", "S"), ("R", "T"), ("S", "U"), ("T", "U"), ("U", "V"), ("V", "W"), ("V", "X"), ("W", "X")]


def fig05():
    """ノード障害とリンク（エッジ）障害"""
    fig = S.figure(1000, 1180)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 11.8))
    panels = [("(a) 障害の前：7 ノード・8 エッジ、連結成分 1", {}, (), ()),
              ("(b) ノード障害：U が故障 → U と、U につながる 3 本のエッジが使えない", {}, ("U",), [("S", "U"), ("T", "U"), ("U", "V")]),
              ("(c) エッジ障害：U–V のエッジだけが切れる → ノードはすべて残る", {}, (), [("U", "V")])]
    results = ["", "残り 6 ノード・5 エッジ、連結成分 2（R・S・T と V・W・X）", "7 ノード・7 エッジ、連結成分 2（R・S・T・U と V・W・X）"]
    for k, (title, fills, removed, rem_e) in enumerate(panels):
        y0 = 11.8 - (k + 1) * 3.9 + 0.6
        ax.text(0.1, y0 + 3.0, title, fontsize=S.FS["body"], weight="bold", va="center")
        pos = {n: (x + 0.5, y + y0 + 0.55) for n, (x, y) in F_POS.items()}
        edges = [e for e in F_EDGES if e not in rem_e]
        draw(ax, pos, edges, r=0.33, removed=removed, removed_edges=rem_e, fs=S.FS["label"])
        if results[k]:
            ax.text(9.9, y0 + 0.05, results[k], ha="right", fontsize=S.FS["note"], color=S.BAD, va="center")
    return S.save_png(fig, FIG / "C2-Fig05.png")


def fig06():
    """ランダム障害と次数の大きいノードの障害（模式図、数値なし）"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, rect=(0, 0.52, 1, 0.48), xlim=(0, 10), ylim=(0, 4.8))
    cx, cy = 2.4, 2.3
    pos = {0: (cx, cy)} | {i + 1: (cx + 1.6 * math.cos(2 * math.pi * i / 7), cy + 1.6 * math.sin(2 * math.pi * i / 7)) for i in range(7)}
    pos |= {8: (cx + 2.9, cy + 1.2), 9: (cx + 2.9, cy - 1.2)}
    edges = [(0, i) for i in range(1, 8)] + [(1, 8), (8, 9), (7, 9), (2, 3)]
    draw(ax, pos, edges, r=0.27, fills={0: S._alpha(S.BAD, 0.5)}, labels=False)
    ax.text(cx, 4.45, "ハブ（赤）を持つネットワーク", ha="center", fontsize=S.FS["label"])
    ax.text(5.8, 3.5, "ランダム障害：\n選ばれるのは多くが次数の小さいノード\n→ つながりはゆっくり下がる", fontsize=S.FS["label"], va="center", color=S.INPUT)
    ax.text(5.8, 1.3, "次数の大きいノードの障害：\nハブから除く\n→ 早く分断される", fontsize=S.FS["label"], va="center", color=S.BAD)
    a2 = fig.add_axes((0.12, 0.09, 0.82, 0.37))
    xs = [i / 50 for i in range(51)]
    a2.plot(xs, [max(0.0, 1 - x) ** 1.15 for x in xs], color=S.INPUT, lw=2.8, label="ランダム障害（何回かの平均）")
    a2.plot(xs, [max(0.0, 1 - 3.2 * x) ** 1.4 if x < 0.31 else 0.02 for x in xs], color=S.BAD, lw=2.8, ls="--", label="次数の大きい順の障害")
    a2.set_xlim(0, 1)
    a2.set_ylim(0, 1.05)
    a2.set_xticks([])
    a2.set_yticks([])
    a2.set_xlabel("ノードの除去率（0 → 1）", fontsize=S.FS["label"])
    a2.set_ylabel("S_initial", fontsize=S.FS["label"])
    for sp in ("top", "right"):
        a2.spines[sp].set_visible(False)
    a2.legend(loc="upper right", fontsize=S.FS["note"], frameon=False)
    a2.text(0.99, 0.55, "模式図（目盛の数値なし）", ha="right", fontsize=S.FS["note"], color=GRAY)
    return S.save_png(fig, FIG / "C2-Fig06.png")


# 迂回路（2×4 の格子に近い架空のグラフ）。経路は手で選んだ
D_POS = {"S": (0.8, 2.4), "a": (2.8, 2.4), "b": (4.8, 2.4), "c": (6.8, 2.4), "d": (2.8, 0.4), "e": (4.8, 0.4), "f": (6.8, 0.4), "T": (8.8, 1.4)}
D_EDGES = [("S", "a"), ("a", "b"), ("b", "c"), ("c", "T"), ("d", "e"), ("e", "f"), ("f", "T"), ("a", "d"), ("b", "e"), ("c", "f")]
PATH_BEFORE = ["S", "a", "b", "c", "T"]
FAILED = "b"
PATH_AFTER = ["S", "a", "d", "e", "f", "T"]


def fig07():
    """代替経路（迂回路）による通信の回復"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.0))
    for k, (title, path, removed) in enumerate([("(a) 障害の前：S から T への経路（4 本のエッジ）", PATH_BEFORE, ()),
                                                ("(b) ノード b の障害の後：迂回路（5 本のエッジ）で T に届く", PATH_AFTER, (FAILED,))]):
        y0 = 9.0 - (k + 1) * 4.3 + 0.3
        ax.text(0.1, y0 + 3.55, title, fontsize=S.FS["body"], weight="bold", va="center")
        pos = {n: (x, y + y0 + 0.45) for n, (x, y) in D_POS.items()}
        pe = set(zip(path, path[1:]))
        edges = [e for e in D_EDGES if not (set(e) & set(removed))]
        rem = [e for e in D_EDGES if set(e) & set(removed)]
        col = S.GOOD if k == 0 else S.AI
        draw(ax, pos, edges, r=0.36, removed=removed, removed_edges=rem, fs=S.FS["label"],
             ecolors={e: col for e in pe}, ewidths={e: 5.0 for e in pe},
             fills={"S": S._alpha(S.INPUT, 0.55), "T": S._alpha(S.INPUT, 0.55)})
    ax.text(0.1, 0.3, "迂回路があるのは閉路（サイクル）があるから。木の形（閉路なし）では 1 か所の障害で分断される", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C2-Fig07.png")


def main():
    font = S.setup()
    f1, f2, f3, f4, f5, f6, f7 = fig01(), fig02(), fig03(), fig04(), fig05(), fig06(), fig07()
    nbs = {"main": {"source": "C2_network_resilience_starter.ipynb", "prototype": "C2_network_resilience_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "c2_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    items = [
        fig("C2-Fig01", f1, anchor_cell_id="cell-002", design_id="C2-Fig01", title="この課題の全体像：ネットワークを表し、障害を起こし、回復させる",
            alt="上に第2〜7章の流れ（表す・調べる・障害・比べる・回復）、下に障害で指標が下がり復旧で戻る模式図と、Robustness・Recovery・Resilience の位置",
            kind="概念図・模式図",
            caption="上はこの課題の流れです。破線の枠の章（第2〜5章）は、学生が実装する関数（隣接リスト・BFS・DFS・連結成分・障害の関数）が中心です。"
                    "下は、障害が起きてから復旧するまでの「つながりの指標」の変化の**模式図**です（数値はありません）。\n\n"
                    "- **Robustness**：障害で指標がどれだけ下がらずに済むか。**Recovery**：復旧の操作でどれだけ戻るか。**Resilience**：両方を含む広い考え方（0.3 の表）。\n"
                    "- この課題の指標は**構造的な接続性**（最大連結成分など）で、通信の速さ・供給量そのものではありません。",
            purpose="課題全体の像と、Robustness・Recovery・Resilience の違いを数分でつかむ", review_points=["0.3 の表の定義と一致しているか", "模式図が実測のように見えないか"]),
        fig("C2-Fig02", f2, anchor_cell_id="cell-017", design_id="C2-Fig02", title="典型的なネットワーク構造（同じ 12 ノード、6 種類）",
            alt="12 ノードのリング型・スター型・メッシュ型（3×4 の格子）・ランダム型・スモールワールド型・スケールフリー型を 2 列 3 段に並べた図。各構造のエッジの本数とハブ",
            kind="架空データを用いた説明図",
            caption="同じ 12 ノードで、つなぎ方だけを変えた**架空の例**です（`netdata` の生成関数の出力ではありません。ランダム型・スケールフリー型のエッジは手で選んだもの）。\n\n"
                    "- スター型の中心、スケールフリー型のハブ（赤）は、次数が大きく、**単一障害点**になりやすいノードです。\n"
                    "- リング型・メッシュ型・スモールワールド型には閉路があり、1 か所の障害で迂回できることがあります。\n"
                    "- ランダム型・スモールワールド型・スケールフリー型の詳しい作り方は第6章で扱います。",
            purpose="構造の違いを目で比べる", review_points=["スモールワールド型・スケールフリー型の例として妥当か", "2.2 の表の定義（メッシュ型＝格子）と一致しているか"]),
        fig("C2-Fig03", f3, anchor_cell_id="cell-021", design_id="C2-Fig03", title="同じグラフの 3 つの表現：図・隣接リスト・隣接行列",
            alt="4 ノード A・B・C・D のグラフの図、隣接リスト（dict）、4×4 の隣接行列を上から並べ、エッジ A–B がそれぞれのどこに対応するかを赤で示した図",
            kind="概念図・模式図",
            caption="3.1 の本文と同じ 4 ノードのグラフです。赤のエッジ **A–B** が、隣接リストでは A と B の**両方の行**に、隣接行列では **2 つのマス**（A 行 B 列と B 行 A 列）に現れます（無向グラフ）。\n\n"
                    "- この教材は隣接リスト（隣接ノードは小さい順の list）を使います（3.2 の約束）。",
            purpose="データ構造の対応を理解してから build_adjacency_list を実装する", review_points=["本文の例と一致しているか"]),
        fig("C2-Fig04", f4, anchor_cell_id="cell-056", design_id="C2-Fig04", title="連結成分と最大連結成分（架空の 9 ノード）",
            alt="9 ノード 8 エッジの架空のグラフが 3 つの連結成分（4・3・2 ノード）に分かれ、それぞれを色・記号・枠で示し、最大連結成分を実線の枠で示した図",
            kind="架空データを用いた説明図",
            caption="**架空の** 9 ノードのグラフです（本文の例 islands とは別のグラフ）。色・記号・枠で連結成分を分けています。\n\n"
                    "- **連結成分**：互いに行き来できるノードの、それ以上広げられない集まり。ここでは 3 つ（4・3・2 ノード）。\n"
                    "- **最大連結成分**：ノード数が最も多い成分（4 ノード）。障害の実験では、これが障害の前のノード数に対してどれだけ残るか（S_initial）を見ます。\n"
                    "- 成分の並び順・各成分のノードの並び順は、関数の約束（4.4）に従います。",
            purpose="connected_components・largest_component_size の意味", review_points=["本文の例・tests の答えを示していないか"]),
        fig("C2-Fig05", f5, anchor_cell_id="cell-067", design_id="C2-Fig05", title="ノード障害とエッジ障害の違い（架空の 7 ノード）",
            alt="7 ノード 8 エッジのグラフで、(a) 障害の前、(b) ノード U の障害で U と 3 本のエッジが使えなくなる、(c) エッジ U–V だけが切れる、の 3 段の図",
            kind="架空データを用いた説明図",
            caption="同じグラフで、**ノード障害**（ノードと、そのノードにつながるエッジがすべて使えない）と**エッジ障害**（エッジだけが切れ、ノードは残る）を比べます。"
                    "灰色の × が除いたノード、灰色の点線が使えなくなったエッジです。\n\n"
                    "- どちらも島（連結成分）は 2 つになりますが、ノード障害ではノードの数も減ります。S_initial（障害の前のノード数で割る）と S_remaining（残ったノード数で割る）の違いは 5.2 で扱います。\n"
                    "- `remove_nodes`・`remove_edges` は元のグラフを変えず、新しいグラフを返します（5.1 の約束）。",
            purpose="障害の種類の区別", review_points=["島の数・本数の数え方が正しいか（手で確認）"]),
        fig("C2-Fig06", f6, anchor_cell_id="cell-081", design_id="C2-Fig06", title="ランダム障害と次数の大きいノードの障害（模式図）",
            alt="上はハブを持つ小さなネットワーク。下は、ノードの除去率に対して S_initial がランダム障害ではゆっくり、次数の大きい順の障害では早く下がる模式的な 2 本の曲線（目盛の数値なし）",
            kind="概念図・模式図",
            caption="**模式図**です（目盛の数値はなく、実験の結果ではありません）。ハブのあるネットワークでは、ランダムに選ぶと次数の小さいノードが多く選ばれ、"
                    "つながりはゆっくり下がります。次数の大きいノードから除くと、早く分断されることがあります。\n\n"
                    "- 実際の曲線の形は、構造・大きさ・試行の回数で変わります。第5章の【実験】（BA 型 30 ノード）と第6章（400 ノード）で、自分の関数で確かめます。\n"
                    "- ランダム障害は 1 回だけでは偶然に左右されるので、複数回の平均で比べます。",
            purpose="実験の見通しを持ってから、障害系列と曲線を実装する", review_points=["曲線が実験の答えになっていないか（形の傾向だけか）", "スケールフリー型以外にも同じ傾向だと誤解されないか"]),
        fig("C2-Fig07", f7, anchor_cell_id="cell-121", design_id="C2-Fig07", title="代替経路（迂回路）による通信の回復（架空の 8 ノード）",
            alt="8 ノードのはしご形のグラフで、(a) S から T への上側の経路、(b) ノード b の障害の後に下側を通る迂回路で T に届く様子",
            kind="架空データを用いた説明図",
            caption="**架空の** 8 ノードのグラフです。(a) S から T へ上側を通る経路、(b) 途中のノード b が故障しても、下側を通る**迂回路**で T に届きます（経路は長くなる）。\n\n"
                    "- 迂回路があるのは閉路があるからです。冗長なエッジ（第7章のエッジの追加）は、このような迂回路を増やします。\n"
                    "- この教材の基本演習は重みなしのグラフなので、経路の長さはエッジの本数で数えます。",
            purpose="回復と冗長性の理解", review_points=["7.1 の復旧のルールと矛盾しないか"]),
    ]
    p = vlmanifest.write_manifest(TOPIC, "C2", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
