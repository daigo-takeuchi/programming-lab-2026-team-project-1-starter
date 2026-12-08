"""【教員用】B1 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。
- キューブの状態は**教員提供の cube.py**（solved_state・labeled_state・apply_move・sticker_index・face_rows）で計算する。
  学生の関数（search.py・advanced_search.py）・solutions/ は使わない。探索の結果（展開数・生成数・深さごとの状態数・解）は図に書かない。
  深さごとの状態数は count_states_by_depth の期待値、木の上限の数値（1, 18, 324, …）は cell-099 の TODO の答えなので、記号（18^d）だけで示す。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の B1（7 件）。
採用 6 件：B1-Fig01〜Fig06（設計と同じ ID）。
- Fig04 の挿入位置は設計の cell-018 ではなく cell-024 の後：cell-018・cell-023 は【予測してから実行】で、R の後の U 面の右の列・F3 の行き先を
  予測させる。図を先に見せると予測の答えになるため、名札の状態で R を実行した後（cell-024）に置く。
- 設計 B1-Tab01（探索方法の比較表）は、第6章の cell-070 に BFS と深さ制限 DFS の比較表が既にあり、残りの行（DFS の最短性など）は
  cell-093 の【考察課題】の答えになるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> b1-rubiks-cube-solving/figure_sources/make_figures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.path.insert(0, str(TOPIC))
sys.dont_write_bytecode = True

import cube  # noqa: E402  教員提供コード（状態表現と回転）
import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"   # 学生が実装する部分（PROCESS と同じ色。破線の枠で区別する）
GRAY = "#6B7280"
# visualization.py の _HTML_COLORS と同じ色（Notebook の色付きの表示と合わせる）
COLORS = {"W": "#ffffff", "Y": "#ffd500", "G": "#009b48", "B": "#0046ad", "R": "#b71234", "O": "#ff5800"}
DARK = {"G", "B", "R"}
NET_POS = {"U": (1, 0), "L": (0, 1), "F": (1, 1), "R": (2, 1), "B": (3, 1), "D": (1, 2)}   # 展開図の面の位置（列, 行）


def color_of(sticker):
    return sticker if sticker in COLORS else cube.FACE_COLORS[sticker[0]]


def draw_net(ax, state, x0, y0, s, text=None, fs=11, edge=None, face_labels=True, alpha=1.0):
    """展開図（左上が (x0, y0)、y は下向きに増える座標で描く）。text(face, r, c, sticker) -> 文字"""
    n = cube.cube_size(state)
    for face, (fc, fr) in NET_POS.items():
        rows = cube.face_rows(state, face)
        for r in range(n):
            for c in range(n):
                st = rows[r][c]
                col = color_of(st)
                x, y = x0 + (fc * n + c) * s, y0 + (fr * n + r) * s
                e = edge(face, r, c, st) if edge else None
                ax.add_patch(Rectangle((x, -y - s), s, s, facecolor=S._alpha(COLORS[col], alpha) if alpha < 1 else COLORS[col],
                                       edgecolor=e[0] if e else "#333333", lw=e[1] if e else 1.0, zorder=2 if not e else 3))
                t = text(face, r, c, st) if text else None
                if t:
                    ax.text(x + s / 2, -y - s / 2, t, ha="center", va="center", fontsize=fs, zorder=4,
                            color="white" if (col in DARK and alpha >= 1) else S.INK)
        if face_labels:   # 面の名前：U・D は左、L・R・B は上、F は面の左上の角（ほかの面と重ならない位置）
            fx, fy = x0 + fc * n * s, -(y0 + fr * n * s)
            if face in "UD":
                ax.text(fx - 0.12 * s, fy - n * s / 2, face, ha="right", va="center", fontsize=S.FS["label"], weight="bold", color=S.INK)
            elif face in "LRB":
                ax.text(fx + n * s / 2, fy + 0.08 * s, face, ha="center", va="bottom", fontsize=S.FS["label"], weight="bold", color=S.INK)
            else:
                ax.text(fx + 0.06 * s, fy - 0.06 * s, face, ha="left", va="top", fontsize=S.FS["small"], weight="bold", color=S.INK, zorder=5)


def fig01():
    """課題の全体像"""
    fig = S.figure(1000, 1000)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10))
    S.box(ax, 0.2, 8.55, 9.6, 1.2, "完成状態 → スクランブル（例：R U F'）→ スクランブル後の状態\n探索関数には操作列ではなく「状態」だけを渡す",
          color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 5.0, 8.5, 5.0, 8.05)
    S.box(ax, 0.2, 6.85, 9.6, 1.15, "第2〜4章 Level 0（教員提供の cube.py）\n状態＝54 個のタプル、回転＝新しいタプルを返す、状態空間＝グラフ",
          color=S.GOOD, fontsize=S.FS["body"])
    S.arrow(ax, 2.6, 6.8, 2.6, 6.3)
    S.arrow(ax, 7.4, 6.8, 7.4, 6.3)
    ax.text(5.0, 6.25, "学生が実装（search.py）", ha="center", va="bottom", fontsize=S.FS["label"], color=STUDENT, weight="bold")
    S.box(ax, 0.2, 4.3, 4.6, 1.85, "第5章 Level 1（必須 5 関数）\nis_solved・state_key\nsuccessors・reconstruct_path\nbfs（キュー FIFO）",
          color=STUDENT, ls="--", lw=2.2, fontsize=S.FS["body"])
    S.box(ax, 5.2, 4.3, 4.6, 1.85, "第6章 Level 2\ndepth_limited_dfs（スタック LIFO）\ncount_states_by_depth\nbidirectional_bfs（選択）",
          color=STUDENT, ls="--", lw=2.2, fontsize=S.FS["body"])
    S.arrow(ax, 2.6, 4.25, 2.6, 3.8)
    S.arrow(ax, 7.4, 4.25, 7.4, 3.8)
    S.box(ax, 0.2, 2.35, 9.6, 1.35, "第7章 探索性能の測定（教員提供の benchmark.py が、あなたの関数で測る）\n解の長さ・展開／生成／重複の数・探索候補の最大数・時間・メモリ",
          color=S.GOOD, fontsize=S.FS["body"])
    S.arrow(ax, 5.0, 2.3, 5.0, 1.85)
    S.box(ax, 0.2, 0.3, 9.6, 1.45, "第8章 状態数と計算量（2×2×2・3×3×3・4×4×4）\n第9章 Level 3（IDDFS・A*・IDA* など、選択）とチーム独自開発",
          color=S.AI, fontsize=S.FS["body"])
    return S.save_png(fig, FIG / "B1-Fig01.png")


def fig02():
    """展開図と面・色の名前（3×3×3 と 2×2×2）"""
    fig = S.figure(1000, 1000)
    s = 0.62
    ax = S.blank_axes(fig, xlim=(-0.3, 9.7), ylim=(-10.0, 0.0))
    centers = lambda f, r, c, st: (f"{st}\n{f}" if (r, c) == (1, 1) else st)   # noqa: E731
    draw_net(ax, cube.solved_state(3), 0.3, 0.55, s, text=centers, fs=11, face_labels=False)
    ax.text(0.3, -0.25, "3×3×3（54 マス）：マスの文字は色、中央の下の文字は面の名前", fontsize=S.FS["label"], va="center")
    legend = [("U", "上 Up", "W 白"), ("D", "下 Down", "Y 黄"), ("F", "前 Front", "G 緑"),
              ("B", "後 Back", "B 青"), ("R", "右 Right", "R 赤"), ("L", "左 Left", "O 橙")]
    for k, (f, name, col) in enumerate(legend):
        y = -6.35 - k * 0.5
        ax.add_patch(Rectangle((0.3, y - 0.18), 0.36, 0.36, facecolor=COLORS[col[0]], edgecolor="#333333"))
        ax.text(0.85, y, f"{f}：{name}　完成状態の色 {col}", fontsize=S.FS["note"], va="center")
    ax.text(0.3, -9.5, "B は面の名前では「後」、色の文字では「青」", fontsize=S.FS["note"], va="center", color=S.BAD)
    s2 = 0.42
    draw_net(ax, cube.solved_state(2), 5.6, 6.0, s2, text=lambda f, r, c, st: st, fs=10, face_labels=False)
    ax.text(5.6, -5.6, "2×2×2（24 マス、センターなし）\n面の配置は 3×3×3 と同じ", fontsize=S.FS["label"], va="center")
    ax.text(5.6, -9.25, "左・下・後ろのコーナーを動かさない約束で、\nR・U・F 系の 9 種類の操作だけを使う", fontsize=S.FS["note"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "B1-Fig02.png")


def fig03():
    """展開図のマスと状態タプルの添字"""
    fig = S.figure(1000, 900)
    s = 0.62
    ax = S.blank_axes(fig, xlim=(-0.2, 9.8), ylim=(-8.82, 0.0))
    hi = cube.sticker_index("F", 0, 2)
    idx = lambda f, r, c, st: str(cube.sticker_index(f, r, c))   # noqa: E731
    edge = lambda f, r, c, st: ("#111111", 3.2) if cube.sticker_index(f, r, c) == hi else None   # noqa: E731
    draw_net(ax, cube.solved_state(3), 0.9, 0.35, s, text=idx, fs=12, edge=edge, alpha=0.35)
    # 状態タプルの帯（U, R, F, D, L, B の順に 9 個ずつ）
    y = -7.2
    w = 9.2 / 54
    for i in range(54):
        f = cube.FACES[i // 9]
        ax.add_patch(Rectangle((0.3 + i * w, y), w, 0.42, facecolor=S._alpha(COLORS[cube.FACE_COLORS[f]], 0.55),
                               edgecolor="#111111" if i == hi else "#666666", lw=2.6 if i == hi else 0.5))
    for k, f in enumerate(cube.FACES):
        ax.text(0.3 + (k * 9 + 4.5) * w, y + 0.62, f"{f}：{k * 9}〜{k * 9 + 8}", ha="center", fontsize=S.FS["note"])
    ax.text(0.3, y - 0.35, "0", fontsize=S.FS["small"], ha="center", va="top")
    ax.text(0.3 + 54 * w, y - 0.35, "53", fontsize=S.FS["small"], ha="center", va="top")
    ax.text(0.3, y - 1.05, f"例：F 面の 0 行 2 列（右上）→ cube.sticker_index(\"F\", 0, 2) = 2 × 9 + 0 × 3 + 2 = {hi}（太い枠）",
            fontsize=S.FS["label"], va="center")
    ax.text(0.3, y - 1.5, "添字 ＝ 面の順番（U R F D L B の 0〜5）× 9 ＋ 行 × 3 ＋ 列", fontsize=S.FS["note"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "B1-Fig03.png")


R_BEFORE = cube.labeled_state()
R_AFTER = cube.apply_move(R_BEFORE, "R")     # 教員提供の cube.apply_move で計算
R_MOVED = [i for i in range(54) if R_BEFORE[i] != R_AFTER[i]]


def fig04():
    """R の前後（名札の状態）"""
    fig = S.figure(1000, 1300)
    s = 0.55
    ax = S.blank_axes(fig, xlim=(-0.2, 9.8), ylim=(-13.0, 0.0))
    face_idx = lambda f, r, c: cube.sticker_index(f, r, c)   # noqa: E731
    name = lambda f, r, c, st: st   # noqa: E731
    edge_b = lambda f, r, c, st: (S.BAD, 2.6) if face_idx(f, r, c) in R_MOVED and f != "R" else None   # noqa: E731
    edge_a = lambda f, r, c, st: (S.BAD, 2.6) if face_idx(f, r, c) in R_MOVED and f != "R" else ((S.PROCESS, 2.6) if f == "R" else None)   # noqa: E731
    ax.text(0.2, -0.25, "回す前（名札を付けた完成状態）", fontsize=S.FS["label"], va="center", weight="bold")
    draw_net(ax, R_BEFORE, 0.4, 0.55, s, text=name, fs=10, edge=edge_b, alpha=0.45, face_labels=False)
    ax.text(0.2, -5.85, "R を 1 回（右面を、右から見て時計回りに 90 度）", fontsize=S.FS["label"], va="center", weight="bold")
    draw_net(ax, R_AFTER, 0.4, 6.15, s, text=name, fs=10, edge=edge_a, alpha=0.45, face_labels=False)
    notes = [("赤い枠：U・F・D の右の列と B の左の列が、F → U → B → D → F の順に隣の面へ移る", S.BAD),
             ("例：F3 は U3 の位置へ、U3 は B7 の位置へ（B は向こう側から見た向きなので上下が逆）", S.BAD),
             ("茶色の枠：R 面の 9 マスは面の中で回る（センター R5 は動かない）", S.PROCESS),
             ("L 面と、ほかのマスは動かない。名札の最初の文字が、もとの面の名前", GRAY)]
    for k, (t, c) in enumerate(notes):
        ax.text(0.2, -11.55 - k * 0.38, t, fontsize=S.FS["note"], va="center", color=c)
    return S.save_png(fig, FIG / "B1-Fig04.png")


def fig05():
    """状態空間はグラフ（模式図）"""
    fig = S.figure(1000, 820)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.2))
    S.box(ax, 4.0, 6.7, 2.0, 0.9, "完成状態", color=S.GOOD, fontsize=S.FS["body"], weight="bold")
    kids = [("R", 0.3), ("R'", 2.3), ("R2", 4.3), ("U", 6.3)]
    for t, x in kids:
        S.box(ax, x, 4.4, 1.6, 0.85, f"{t} の後", color=S.INPUT, fontsize=S.FS["body"])
        S.arrow(ax, 5.0, 6.65, x + 0.8, 5.3, text=t, fontsize=S.FS["note"])
    S.box(ax, 8.2, 4.4, 1.6, 0.85, "ほか 14", color=S.MUTED, fontsize=S.FS["body"], ls="--")
    S.arrow(ax, 5.0, 6.65, 9.0, 5.3, color=S.MUTED)
    ax.text(9.0, 6.15, "1 手で 18 通り（HTM）", ha="center", fontsize=S.FS["note"], color=GRAY)
    # 同じ状態に着く別の道・元に戻る道
    S.arrow(ax, 1.1, 4.35, 4.6, 4.35, color=S.BAD, lw=2.0, rad=0.35, text="もう一度 R（R R ＝ R2）", fontsize=S.FS["note"], text_offset=(0, -1.05))
    S.arrow(ax, 0.6, 5.3, 4.1, 7.0, color=S.BAD, lw=2.0, rad=-0.25, text="R'（元に戻る）", fontsize=S.FS["note"], text_offset=(-1.2, 0.35))
    S.box(ax, 0.3, 1.2, 1.9, 0.85, "R U の後", color=S.INPUT, fontsize=S.FS["body"])
    S.box(ax, 6.3, 1.2, 1.9, 0.85, "U R の後", color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 0.9, 4.35, 1.2, 2.1, text="U", fontsize=S.FS["note"], text_offset=(-0.25, 0))
    S.arrow(ax, 7.1, 4.35, 7.2, 2.1, text="R", fontsize=S.FS["note"], text_offset=(0.25, 0))
    ax.text(4.25, 1.62, "別の状態\n（R と U は\n入れ替えられない）", ha="center", va="center", fontsize=S.FS["note"], color=GRAY)
    ax.text(0.3, 0.4, "ノード＝状態、エッジ＝1 回の回転。木ではなく、閉路と「同じ状態に着く別の道」があるグラフ\n"
            "（だから、訪問済みの状態 visited を覚える）", fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "B1-Fig05.png")


def fig06():
    """BFS のキューと深さごとの広がり（記号だけ）"""
    fig = S.figure(1000, 860)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.6))
    ax.text(0.2, 8.2, "(a) キュー（FIFO）：先に入れた状態から取り出す", fontsize=S.FS["label"], va="center", weight="bold")
    q = ["深さ 1", "深さ 1", "深さ 1", "…", "深さ 2", "深さ 2"]
    for k, t in enumerate(q):
        col = S.INPUT if "1" in t else (S.AI if "2" in t else S.MUTED)
        S.box(ax, 1.9 + k * 1.05, 6.65, 0.95, 0.8, t, color=col, fontsize=S.FS["small"])
    S.arrow(ax, 1.85, 7.05, 0.75, 7.05, text="popleft()", fontsize=S.FS["note"], text_offset=(0, 0.3))
    S.arrow(ax, 9.35, 7.05, 8.25, 7.05, text="append()", fontsize=S.FS["note"], text_offset=(0, 0.3))
    ax.text(0.2, 6.2, "先頭（左）から取り出して展開し、新しい状態を末尾（右）に入れる。深さ 1 をすべて取り出してから深さ 2 に進む",
            fontsize=S.FS["small"], va="center", color=GRAY)
    ax.text(0.2, 5.5, "(b) 深さごとの広がり（3×3×3、1 手 18 通り）", fontsize=S.FS["label"], va="center", weight="bold")
    rows = [("深さ 0", "1", 0.35), ("深さ 1", "18 まで", 1.6), ("深さ 2", "18² まで", 4.0), ("深さ d", "18ᵈ まで（木の上限）", 7.6)]
    for k, (d, t, w) in enumerate(rows):
        y = 4.55 - k * 0.95
        ax.text(0.3, y, d, fontsize=S.FS["body"], va="center")
        ax.add_patch(Rectangle((1.5, y - 0.3), w, 0.6, facecolor=S._alpha(S.INPUT, 0.25), edgecolor=S.INPUT))
        ax.text(1.6 + w, y, t, fontsize=S.FS["note"], va="center", ha="left" if w < 7 else "right", color=S.INK)
        if k == 2:
            ax.text(1.5, y - 0.5, "", fontsize=1)
    ax.text(0.3, 0.75, "横の長さは模式（目盛りなし）。visited で重複を除くと、実際の数は上限より少なくなる。\n"
            "深さごとの実際の数は、count_states_by_depth（第6章）と第7・8章の実験で求める",
            fontsize=S.FS["note"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "B1-Fig06.png")


def main():
    font = S.setup()
    infos = [fig01(), fig02(), fig03(), fig04(), fig05(), fig06()]
    nbs = {"main": {"source": "B1_rubiks_cube_starter.ipynb", "prototype": "B1_rubiks_cube_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "b1_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    f1, f2, f3, f4, f5, f6 = infos
    items = [
        fig("B1-Fig01", f1, anchor_cell_id="cell-002", design_id="B1-Fig01", title="この課題の全体像：スクランブルされた状態から、探索と計算量の比較まで",
            alt="上から順に、スクランブル後の状態、Level 0 の状態表現、学生が実装する Level 1 と Level 2 の関数、第7章の測定、第8・9章の状態数と発展課題をつないだ流れ図",
            kind="概念図・模式図",
            caption="この課題の流れです。破線の枠（茶色）が**学生が `search.py` に実装する関数**で、第7章では教員提供の `benchmark.py` がその関数を使って"
                    "探索の性能を測ります。\n\n"
                    "- 探索関数に渡すのは**スクランブル後の状態**だけです（スクランブルを逆にした手順は探索の結果ではありません）。\n"
                    "- 完全なソルバーを作ることは目的ではありません。状態空間の大きさと計算量を調べることが目的です。",
            purpose="課題全体の像（何を作り、何を調べるか）を数分でつかむ", review_points=["RQ・章・関数の対応が 0.2 と第5・6章の表と一致しているか"]),
        fig("B1-Fig02", f2, anchor_cell_id="cell-008", design_id="B1-Fig02", title="6 面の展開図と、面・色の名前（3×3×3 と 2×2×2）",
            alt="完成状態の 3×3×3 の展開図（U を上、L・F・R・B を横に並べ、D を下）と、面の名前と色の文字の対応、2×2×2 の展開図",
            kind="概念図・模式図",
            caption="完成状態の展開図です（`cube.solved_state` で作った状態を、`visualization.show_cube` と同じ色で描いたもの）。"
                    "各マスの文字は**色の文字**、中央のマスの下の文字は**面の名前**です。\n\n"
                    "- 各面は、その面を正面から見た向きです（U は上から見て後ろが上、D は下から見て前が上）。\n"
                    "- 色が見分けにくい場合も、マスの文字で確認できます。",
            purpose="面の配置と記号（面の名前・色の文字）を対応付ける", review_points=["面の配置と色が visualization.show_cube の表示と一致しているか"]),
        fig("B1-Fig03", f3, anchor_cell_id="cell-015", design_id="B1-Fig03", title="展開図のマスと、状態タプルの添字の対応",
            alt="3×3×3 の展開図の各マスに状態タプルの添字 0〜53 を書いた図と、U・R・F・D・L・B の順に 9 個ずつ並んだ長さ 54 のタプルの帯。F 面の右上（添字 20）を太い枠で示す",
            kind="概念図・模式図",
            caption="展開図の各マスが、状態のタプルの**何番目**に入っているかを示します（教員提供の `cube.sticker_index` で求めた値）。\n\n"
                    "- タプルの中の面の順番は **U, R, F, D, L, B**（展開図の並び U, L F R B, D とは違う）です。\n"
                    "- 各面の中は、展開図で「左上から右へ、上の行から下の行へ」の順です。",
            purpose="データ構造（1 次元のタプル）と実物（展開図）の対応をつかむ", review_points=["添字が cube.sticker_index と一致しているか（生成時に同じ関数で計算）"]),
        fig("B1-Fig04", f4, anchor_cell_id="cell-024", design_id="B1-Fig04", title="R を 1 回回すと、どのステッカーがどこへ動くか（名札の状態）",
            alt="名札 U1〜B9 を付けた完成状態の展開図と、R を 1 回回した後の展開図。U・F・D の右の列と B の左の列が赤い枠、R 面の 9 マスが茶色の枠",
            kind="シミュレーション結果",
            caption="上のセルの結果を、色と枠で整理した図です（教員提供の `cube.apply_move` で計算）。\n\n"
                    "- 赤い枠：右の列のステッカーが **F → U → B → D → F** の順に隣の面へ移ります。B 面は向こう側から見た向きなので、左の列が動き、上下が逆になります。\n"
                    "- 茶色の枠：R 面の 9 マスは面の中で時計回りに回ります（センター R5 は動きません）。\n"
                    "- 回す前に**予測**してから見てください（3.2・3.3 の予測と比べる）。",
            purpose="1 回の回転の効果（どのステッカーが動き、どこへ行くか）を追えるようにする",
            review_points=["物理的に正しいか（R で前面の右の列が上面へ行く）", "予測の課題の答えを先に見せていないか（cell-024 の後に置く）"],
            computed={"moved_indices": R_MOVED}),
        fig("B1-Fig05", f5, anchor_cell_id="cell-034", design_id="B1-Fig05", title="状態空間はグラフ：元に戻る道と、同じ状態に着く別の道",
            alt="完成状態から R・R'・R2・U などの 1 手の状態へ枝が出る図。R の後にもう一度 R で R2 の状態に着き、R の後に R' で完成状態に戻る。R U と U R は別の状態",
            kind="概念図・模式図",
            caption="完成状態から 1 手で行ける状態の一部と、そこからの枝を描いた**模式図**です（状態の数は数えていません）。\n\n"
                    "- `R` の後にもう一度 `R` を回すと、`R2` の状態と**同じ状態**に着きます（別の道で同じ状態）。\n"
                    "- `R` の後に `R'` を回すと、完成状態に**戻ります**（閉路）。\n"
                    "- `R U` と `U R` は別の状態です（第3章 (4)）。\n"
                    "- 同じ状態を何度も調べないために、探索では訪問済みの状態（visited）を覚えます。",
            purpose="状態空間（グラフ）と探索木の違い、visited が必要な理由", review_points=["第3章の (1)〜(5) の結果と矛盾しないか", "successors の答え（18 個の列挙）を示していないか"]),
        fig("B1-Fig06", f6, anchor_cell_id="cell-055", design_id="B1-Fig06", title="BFS のキュー（FIFO）と、深さごとの広がり",
            alt="deque の先頭から popleft で取り出し、末尾に append で入れる様子。深さ 1 の状態をすべて取り出してから深さ 2 に進む。下に深さ 0・1・2・d の上限 1・18・18²・18ᵈ を模式の帯で示す",
            kind="理論的な関係を示す図",
            caption="(a) BFS のキューは、先に入れた状態から取り出します（`deque` の `append` と `popleft`）。浅い状態から順に調べるので、"
                    "最初に見つけた完成状態までの手数が最短になります（5.5 の説明）。\n\n"
                    "(b) 1 手で 18 通りに分かれるので、木として数えると深さ d の状態は最大 18ᵈ 個です（帯の長さは模式で、目盛りはありません）。\n\n"
                    "- 同じ状態を除くと、実際の数は上限より少なくなります。**実際の数は、`count_states_by_depth` と第7・8章の実験で求めます。**",
            purpose="組合せ爆発と、キュー・重複除去の役割", review_points=["深さごとの実際の状態数（count_states_by_depth の期待値）や cell-099 の数値を出していないか"]),
    ]
    p = vlmanifest.write_manifest(TOPIC, "B1", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
