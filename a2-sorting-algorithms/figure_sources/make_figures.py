"""【教員用】A2 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 架空の配列は、Notebook の例・動作確認・tests・data/tiny で使っていない値を使う。
- 学生の関数・solutions/ は使わない。ソートの手順は**手で求めた値**を書く（公開するコードにソートの完成コードを書かない。A1 の教訓）。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の A2（9 件）。
採用 7 件：A2-Fig01〜Fig07（設計と同じ ID）。設計 A2-Tab01（比較表）は第5章 5.1（cell-044）に同じ内容の表が既にあるため作らない。
設計 A2-Tab02（実験の計画表）は、第5章の各実験の本文（変える条件・測る量・RQ）と重なるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> a2-sorting-algorithms/figure_sources/make_figures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.dont_write_bytecode = True

import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"   # 学生が実装する部分（PROCESS と同じ色。破線の枠で区別する）
GRAY = "#6B7280"

# 架空の配列（Notebook の例・tests・data/tiny の配列と重ならない値）
A6 = [47, 12, 85, 30, 61, 9]
A8 = [47, 12, 85, 30, 61, 9, 74, 26]

# ---- 手で求めた手順（ソートのコードは書かない） ----
# バブルソートの 1 パス目（左から隣どうしを比べ、左が大きいときだけ交換）：A6 = [47, 12, 85, 30, 61, 9]
BUBBLE_PASS1 = [  # (比べる位置 j, 交換したか, 比べた後の配列)
    (0, True, [12, 47, 85, 30, 61, 9]),
    (1, False, [12, 47, 85, 30, 61, 9]),
    (2, True, [12, 47, 30, 85, 61, 9]),
    (3, True, [12, 47, 30, 61, 85, 9]),
    (4, True, [12, 47, 30, 61, 9, 85]),
]
# 選択ソートの 1 回目：未整列の部分（全体）の最小値 9（添字 5）を先頭（添字 0）と交換
SELECTION_1 = {"min_index": 5, "after": [9, 12, 85, 30, 61, 47]}
# 挿入ソートの途中：整列済み [12, 30, 47, 85] に 61 を挿入（85 を右へ 1 つずらし、空いた位置に 61）
INSERTION = {"before": [12, 30, 47, 85, 61, 9], "sorted_len": 4, "after": [12, 30, 47, 61, 85, 9], "insert_at": 3}
# マージソートの分割と統合（A8、mid = (lo + hi) // 2）
MERGE_SPLIT = [[A8], [[47, 12, 85, 30], [61, 9, 74, 26]], [[47, 12], [85, 30], [61, 9], [74, 26]], [[47], [12], [85], [30], [61], [9], [74], [26]]]
MERGE_JOIN = [[[12, 47], [30, 85], [9, 61], [26, 74]], [[12, 30, 47, 85], [9, 26, 61, 74]], [[9, 12, 26, 30, 47, 61, 74, 85]]]
# partition（Lomuto、pivot は末尾の 26）：分割の後は [pivot 未満 | pivot | pivot 以上]、p = 2
PARTITION = {"before": A8, "after": [12, 9, 26, 30, 61, 47, 74, 85], "p": 2}


def cells_row(ax, x0, y, values, w=0.9, h=0.8, fills=None, edges=None, lws=None, idx=True, fs=None, dim=None):
    """配列のマス。fills・edges は添字ごとの色（None なら既定）。dim の添字は文字を薄くする"""
    fs = fs or S.FS["node"]
    for i, v in enumerate(values):
        fc = (fills or {}).get(i, "white")
        ec = (edges or {}).get(i, GRAY)
        ax.add_patch(Rectangle((x0 + i * w, y), w, h, facecolor=fc, edgecolor=ec, lw=(lws or {}).get(i, 1.4)))
        ax.text(x0 + i * w + w / 2, y + h / 2, str(v), ha="center", va="center", fontsize=fs,
                color=S.MUTED if dim and i in dim else S.INK)
        if idx:
            ax.text(x0 + i * w + w / 2, y + h + 0.1, str(i), ha="center", va="bottom", fontsize=S.FS["note"], color=GRAY)


def fig01():
    """課題の全体像"""
    fig = S.figure(1000, 1000)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10))
    ax.text(0.2, 9.65, "並べ替えが使われる場面（例）", fontsize=S.FS["heading"], weight="bold", va="center")
    for k, t in enumerate(["成績順・\n売上順位の表示", "価格順の\n商品一覧", "二分探索の\n前処理"]):
        S.box(ax, 0.2 + k * 3.27, 8.1, 3.0, 1.15, t, color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 5.0, 8.05, 5.0, 7.6)
    S.box(ax, 0.2, 6.7, 9.6, 0.85, "入力：リスト a（データ数 N、並び方 6 種類、重複の有無）", color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 2.6, 6.65, 2.6, 6.15)
    S.arrow(ax, 7.4, 6.65, 7.4, 6.15)
    ax.text(5.0, 6.1, "学生が実装（必須 7 関数）", ha="center", va="bottom", fontsize=S.FS["label"], color=STUDENT, weight="bold")
    S.box(ax, 0.2, 4.45, 4.6, 1.55, "第3章 Level 1\nbubble_sort\nselection_sort・insertion_sort", color=STUDENT, ls="--", lw=2.2, fontsize=S.FS["body"])
    S.box(ax, 5.2, 4.45, 4.6, 1.55, "第4章 Level 2（分割統治）\nmerge・merge_sort\npartition・quick_sort", color=STUDENT, ls="--", lw=2.2, fontsize=S.FS["body"])
    S.arrow(ax, 2.6, 4.4, 2.6, 3.95)
    S.arrow(ax, 7.4, 4.4, 7.4, 3.95)
    S.box(ax, 0.2, 2.25, 9.6, 1.6, "第5章 実験 1〜5（教員提供のコードが、あなたの関数で測る）\n実行時間・比較回数・書き込み回数・安定性・補助メモリ\nN の増加（RQ1）・入力の特性（RQ2）・理論と実測（RQ3）",
          color=S.GOOD, fontsize=S.FS["body"])
    S.arrow(ax, 5.0, 2.2, 5.0, 1.75)
    S.box(ax, 0.2, 0.25, 9.6, 1.4, "どんな条件で、どのアルゴリズムを選ぶか（RQ4）\n第6章 Level 3（選択）・第7章 チーム独自研究", color=S.AI, fontsize=S.FS["body"])
    return S.save_png(fig, FIG / "A2-Fig01.png")


# 入力の 6 種類（架空の 20 個。値の集まりは random〜nearly_sorted で同じ）
R20 = [14, 3, 18, 7, 11, 1, 20, 9, 16, 5, 12, 19, 2, 15, 8, 17, 4, 13, 10, 6]
KINDS6 = [
    ("random", "ランダム", R20),
    ("sorted", "昇順（整列済み）", sorted(R20)),
    ("reversed", "降順（逆順）", sorted(R20, reverse=True)),
    ("nearly_sorted", "ほぼ整列済み（隣どうしの交換を数回）", [1, 2, 4, 3, 5, 6, 7, 8, 10, 9, 11, 12, 13, 14, 15, 17, 16, 18, 19, 20]),
    ("few_unique", "重複が多い（値が 4 種類）", [v * 5 for v in [3, 1, 4, 2, 4, 1, 3, 3, 2, 4, 1, 2, 4, 3, 1, 2, 3, 4, 1, 2]]),
    ("all_equal", "すべて同じ値", [11] * 20),
]


def fig02():
    """入力データの 6 種類の並び方"""
    fig = S.figure(1000, 1080)
    colors = [S.INPUT, S.GOOD, S.BAD, S.PROCESS, S.AI, GRAY]
    for k, (kind, ja, vals) in enumerate(KINDS6):
        ax = fig.add_axes((0.07, 0.86 - k * 0.162, 0.9, 0.095))
        ax.bar(range(len(vals)), vals, width=0.8, color=colors[k])
        ax.set_xlim(-0.7, 19.7)
        ax.set_ylim(0, 21)
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.text(-0.7, 23.5, f"{kind}：{ja}", fontsize=S.FS["label"], weight="bold", va="bottom")
    fig.text(0.07, 0.012, "横：位置（添字 0〜19）　縦：値。random・sorted・reversed・nearly_sorted は同じ値の集まり", fontsize=S.FS["note"], color=GRAY)
    return S.save_png(fig, FIG / "A2-Fig02.png")


def fig03():
    """バブルソートの 1 パス目"""
    fig = S.figure(1000, 1060)
    H = 10.6
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, H))
    x0, w = 1.35, 0.9
    y = H - 1.3
    ax.text(0.1, y + 0.4, "はじめ", fontsize=S.FS["body"], weight="bold", va="center")
    cells_row(ax, x0, y, A6, w=w)
    prev = A6
    for k, (j, swapped, after) in enumerate(BUBBLE_PASS1, start=1):
        y -= 1.55
        fills = {j: S._alpha(S.PROCESS, 0.35), j + 1: S._alpha(S.PROCESS, 0.35)}
        if k == len(BUBBLE_PASS1):
            fills[len(A6) - 1] = S._alpha(S.GOOD, 0.4)
        cells_row(ax, x0, y, after, w=w, fills=fills, edges={j: S.PROCESS, j + 1: S.PROCESS}, lws={j: 2.6, j + 1: 2.6}, idx=False)
        ax.text(0.1, y + 0.4, f"比較 {k}", fontsize=S.FS["body"], weight="bold", va="center")
        a, b = prev[j], prev[j + 1]
        msg = f"{a} > {b} → 交換" if swapped else f"{a} ≦ {b} → そのまま"
        ax.text(x0 + len(A6) * w + 0.25, y + 0.4, msg, fontsize=S.FS["body"], va="center", color=S.BAD if swapped else S.GOOD)
        prev = after
    ax.text(0.1, 0.35, f"1 パス目の後：最大値 {max(A6)} が右端に確定（緑）。比較 {len(BUBBLE_PASS1)} 回、交換 {sum(s for _, s, _ in BUBBLE_PASS1)} 回",
            fontsize=S.FS["body"], va="center", color=S.GOOD, weight="bold")
    return S.save_png(fig, FIG / "A2-Fig03.png")


def fig04():
    """選択ソートの 1 回目"""
    fig = S.figure(1000, 560)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 5.6))
    x0, w = 1.5, 0.9
    m = SELECTION_1["min_index"]
    ax.text(0.1, 4.75, "はじめ", fontsize=S.FS["body"], weight="bold", va="center")
    cells_row(ax, x0, 4.35, A6, w=w, fills={i: S._alpha(S.INPUT, 0.15) for i in range(len(A6))} | {m: S._alpha(S.PROCESS, 0.45)},
              edges={m: S.PROCESS, 0: S.BAD}, lws={m: 3.0, 0: 3.0})
    ax.text(x0 + m * w + w / 2, 3.95, "最小値", ha="center", fontsize=S.FS["label"], color=S.PROCESS, weight="bold")
    ax.text(x0 + w / 2, 3.95, "先頭", ha="center", fontsize=S.FS["label"], color=S.BAD, weight="bold")
    S.arrow(ax, x0 + m * w + w / 2, 3.55, x0 + w / 2, 3.55, color=S.PROCESS, rad=0.25)
    ax.text(x0 + 3 * w, 2.75, "未整列の部分（青）から最小値を探し、先頭と交換", ha="center", fontsize=S.FS["body"])
    ax.text(0.1, 1.15, "1 回目の後", fontsize=S.FS["body"], weight="bold", va="center")
    cells_row(ax, x0, 0.75, SELECTION_1["after"], w=w, idx=False,
              fills={0: S._alpha(S.GOOD, 0.4)} | {i: S._alpha(S.INPUT, 0.15) for i in range(1, len(A6))})
    ax.text(x0 + len(A6) * w + 0.25, 1.15, "先頭が確定（緑）。\n残り（青）で\n同じことをくり返す", fontsize=S.FS["body"], va="center")
    return S.save_png(fig, FIG / "A2-Fig04.png")


def fig05():
    """挿入ソートの 1 要素の挿入"""
    fig = S.figure(1000, 620)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 6.2))
    x0, w = 2.2, 1.0
    b, n, t = INSERTION["before"], INSERTION["sorted_len"], INSERTION["insert_at"]
    ax.text(0.1, 5.35, "挿入の前", fontsize=S.FS["body"], weight="bold", va="center")
    cells_row(ax, x0, 4.95, b, w=w, fills={i: S._alpha(S.GOOD, 0.3) for i in range(n)} | {n: S._alpha(S.PROCESS, 0.45)},
              edges={n: S.PROCESS}, lws={n: 3.0}, dim=[n + 1])
    ax.plot([x0 + n * w, x0 + n * w], [4.75, 6.0], color=S.INK, lw=2.4, ls="--")
    ax.text(x0 + n * w / 2, 4.55, "整列済みの部分", ha="center", fontsize=S.FS["label"], color=S.GOOD, weight="bold")
    ax.text(x0 + n * w + w / 2, 4.55, "次の要素", ha="center", fontsize=S.FS["label"], color=S.PROCESS, weight="bold")
    ax.text(x0 + 3 * w, 3.55, f"{b[n]} より大きい要素（{b[n - 1]}）を右へ 1 つずらし、空いた位置に {b[n]} を入れる",
            ha="center", fontsize=S.FS["body"])
    ax.text(0.1, 1.55, "挿入の後", fontsize=S.FS["body"], weight="bold", va="center")
    cells_row(ax, x0, 1.15, INSERTION["after"], w=w, idx=False,
              fills={i: S._alpha(S.GOOD, 0.3) for i in range(n + 1)} | {t: S._alpha(S.PROCESS, 0.45)}, edges={t: S.PROCESS}, lws={t: 3.0}, dim=[n + 1])
    ax.plot([x0 + (n + 1) * w, x0 + (n + 1) * w], [0.95, 2.2], color=S.INK, lw=2.4, ls="--")
    ax.text(x0 + 3 * w, 0.45, "整列済みの部分が 1 つ増える。ほぼ整列済みの入力では、ずらす回数が少ない", ha="center", fontsize=S.FS["body"], color=S.GOOD)
    return S.save_png(fig, FIG / "A2-Fig05.png")


def _groups_row(ax, y, groups, total_w=9.4, x_left=0.3, cell=0.55, color=S.INPUT, alpha=0.15):
    """同じ段に複数のリストを並べる（中心の x の一覧を返す）"""
    n = len(groups)
    slot = total_w / n
    centers = []
    for g_i, g in enumerate(groups):
        cx = x_left + slot * (g_i + 0.5)
        x0 = cx - len(g) * cell / 2
        for i, v in enumerate(g):
            ax.add_patch(Rectangle((x0 + i * cell, y), cell, 0.62, facecolor=S._alpha(color, alpha), edgecolor=GRAY, lw=1.2))
            ax.text(x0 + i * cell + cell / 2, y + 0.31, str(v), ha="center", va="center", fontsize=S.FS["label"])
        centers.append(cx)
    return centers


def fig06():
    """マージソートの分割と統合"""
    fig = S.figure(1000, 1180)
    H = 11.8
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, H))
    ax.text(0.1, H - 0.35, "分割（範囲を中央で 2 つに分ける。要素が 1 個になったら終了）", fontsize=S.FS["heading"], weight="bold", va="center")
    ys = [H - 1.45, H - 2.75, H - 4.05, H - 5.35]
    prev = None
    for lvl, groups in enumerate(MERGE_SPLIT):
        cs = _groups_row(ax, ys[lvl], groups, color=S.INPUT)
        if prev:
            for k, c in enumerate(cs):
                S.arrow(ax, prev[k // 2], ys[lvl - 1] - 0.05, c, ys[lvl] + 0.68, color=GRAY, lw=1.4)
        prev = cs
    ax.text(0.1, H - 6.05, "統合（merge：昇順の 2 つのリストを 1 つの昇順のリストにする）", fontsize=S.FS["heading"], weight="bold", va="center")
    yj = [H - 7.55, H - 8.85, H - 10.15]
    prev, prev_y = prev, H - 6.35     # 統合の矢印は見出しの下から（1 個ずつの要素から統合する）
    for lvl, groups in enumerate(MERGE_JOIN):
        cs = _groups_row(ax, yj[lvl], groups, color=S.GOOD, alpha=0.25)
        for k, c in enumerate(cs):
            for src in (prev[2 * k], prev[2 * k + 1]):
                S.arrow(ax, src, prev_y - 0.05, c, yj[lvl] + 0.68, color=S.GOOD, lw=1.4)
        prev, prev_y = cs, yj[lvl]
    ax.text(0.1, 0.3, "分割の段数は log₂8 = 3。各段の merge で全体を 1 回ずつ書き戻す → O(N log N)", fontsize=S.FS["body"], va="center")
    return S.save_png(fig, FIG / "A2-Fig06.png")


def fig07():
    """partition（Lomuto、末尾の pivot）の前後"""
    fig = S.figure(1000, 700)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7.0))
    x0, w = 1.6, 0.95
    b, a, p = PARTITION["before"], PARTITION["after"], PARTITION["p"]
    piv = b[-1]
    ax.text(0.1, 6.15, "分割の前", fontsize=S.FS["body"], weight="bold", va="center")
    cells_row(ax, x0, 5.75, b, w=w, fills={len(b) - 1: S._alpha(S.PROCESS, 0.5)}, edges={len(b) - 1: S.PROCESS}, lws={len(b) - 1: 3.0})
    ax.text(x0 + (len(b) - 0.5) * w, 5.35, "pivot（末尾）", ha="center", fontsize=S.FS["label"], color=S.PROCESS, weight="bold")
    S.arrow(ax, 0.6, 4.85, 0.6, 3.75)
    ax.text(0.95, 4.3, f"pivot = {piv} より小さい要素を左側に集め、最後に pivot をその直後へ置く", fontsize=S.FS["body"], va="center")
    ax.text(0.1, 3.0, "分割の後", fontsize=S.FS["body"], weight="bold", va="center")
    fills = {i: S._alpha(S.INPUT, 0.25) for i in range(p)} | {p: S._alpha(S.PROCESS, 0.5)} | {i: S._alpha(S.GOOD, 0.25) for i in range(p + 1, len(a))}
    cells_row(ax, x0, 2.6, a, w=w, fills=fills, edges={p: S.PROCESS}, lws={p: 3.0})
    for (lo, hi, t, c) in [(0, p, f"pivot 未満\na[lo:p]", S.INPUT), (p, p + 1, f"pivot\np = {p}", S.PROCESS), (p + 1, len(a), "pivot 以上\na[p+1:hi]", S.GOOD)]:
        ax.plot([x0 + lo * w + 0.06, x0 + hi * w - 0.06], [2.35, 2.35], color=c, lw=3)
        ax.text(x0 + (lo + hi) * w / 2, 2.15, t, ha="center", va="top", fontsize=S.FS["label"], color=c, weight="bold")
    ax.text(0.1, 0.35, "左右の部分の中の並び順は決まらない（それぞれを quick_sort で並べる）", fontsize=S.FS["body"], va="center")
    return S.save_png(fig, FIG / "A2-Fig07.png")


def main():
    font = S.setup()
    infos = [fig01(), fig02(), fig03(), fig04(), fig05(), fig06(), fig07()]
    nbs = {"main": {"source": "A2_sorting_algorithms_starter.ipynb", "prototype": "A2_sorting_algorithms_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "a2_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    f1, f2, f3, f4, f5, f6, f7 = infos
    items = [
        fig("A2-Fig01", f1, anchor_cell_id="cell-002", design_id="A2-Fig01", title="この課題の全体像：並べ替えの場面から、アルゴリズムの選択まで",
            alt="上から順に、並べ替えの場面の例、入力のリスト、学生が実装する Level 1 と Level 2 の関数、第5章の実験 1〜5、RQ4 のアルゴリズムの選択をつないだ流れ図",
            kind="概念図・模式図",
            caption="この課題の流れです。破線の枠（茶色）が**学生が実装する関数**（必須 7 関数）で、第5章では教員提供のコードがその関数を使って"
                    "実行時間・操作回数・安定性・メモリを測ります。最後に「どんな条件で、どのアルゴリズムを選ぶか」（RQ4）をまとめます。\n\n"
                    "- Level 3（第6章）は選択、チーム独自研究（第7章）は必須です。",
            purpose="課題全体の像（何を作り、何を調べるか）を数分でつかむ", review_points=["RQ と章の対応が 0.2 の表と一致しているか", "学生が実装する範囲が誤解されないか"]),
        fig("A2-Fig02", f2, anchor_cell_id="cell-014", design_id="A2-Fig02", title="入力データの 6 種類の並び方（架空の 20 個）",
            alt="random・sorted・reversed・nearly_sorted・few_unique・all_equal の 6 種類の並び方を、20 個の値の棒グラフで縦に並べた図",
            kind="架空データを用いた説明図",
            caption="入力の並び方（`kind`）を棒の高さで表した**架空の例**です（`sortdata.make_values` の出力ではありません）。\n\n"
                    "- 上の 4 つ（random・sorted・reversed・nearly_sorted）は**同じ値の集まり**を並べ替えたものなので、並び方の影響だけを比べられます。\n"
                    "- few_unique・all_equal は値の集まりが違います（重複の影響を見る実験）。\n"
                    "- 実際のデータは下のセルで表示します（`show_array`）。",
            purpose="入力の特性（RQ2）を目で区別する", review_points=["表の説明（kind の定義）と食い違わないか", "nearly_sorted の例が「隣どうしの交換」に見えるか"]),
        fig("A2-Fig03", f3, anchor_cell_id="cell-017", design_id="A2-Fig03", title="バブルソートの 1 パス目（架空の 6 個の配列）",
            alt="6 個の配列（47・12・85・30・61・9）で、隣どうしを左から 5 回比べ、左が大きいときだけ交換する様子。最後に最大値 85 が右端に確定",
            kind="架空データを用いた説明図",
            caption=f"架空の配列 `{A6}` で、左から隣どうしを比べ、**左のほうが大きいときだけ交換**します（茶色の枠が比べている 2 つ）。\n\n"
                    "- 1 パスで、未整列の部分の最大値が右端に移って確定します。2 パス目は確定した右端を除いて同じことをくり返します。\n"
                    "- この課題の `bubble_sort` は早期終了をしないので、比較回数は並び方によらず N(N−1)/2 です。\n"
                    "- 動作確認・tests の配列とは別の配列です。",
            purpose="bubble_sort の着手を助ける（比較と交換の単位、パスの意味）",
            review_points=["手順が実装の答え（コード）になりすぎていないか", "パスの向き（右端に最大値）が本文の説明と矛盾しないか"], computed={"pass1": BUBBLE_PASS1}),
        fig("A2-Fig04", f4, anchor_cell_id="cell-020", design_id="A2-Fig04", title="選択ソート：最小値を選んで先頭と交換（1 回目）",
            alt="6 個の配列（47・12・85・30・61・9）の未整列の部分から最小値 9 を探し、先頭の 47 と交換して先頭を確定する様子",
            kind="架空データを用いた説明図",
            caption="未整列の部分（青）の**最小値の位置**を探し、未整列の部分の先頭と交換します。交換の後、先頭（緑）が確定します。\n\n"
                    "- 最小値を探すために未整列の部分をすべて比べるので、比較回数は並び方によらず N(N−1)/2 です。\n"
                    "- 離れた位置どうしを交換するので、安定ではありません（同じ値の順序が入れ替わることがある）。",
            purpose="selection_sort の処理（探す・交換）を理解する", review_points=["min() を使わない実装の誘導として適切か"]),
        fig("A2-Fig05", f5, anchor_cell_id="cell-023", design_id="A2-Fig05", title="挿入ソート：整列済みの部分への 1 要素の挿入",
            alt="整列済みの部分（12・30・47・85）の次の要素 61 を、85 を右へずらして空いた位置に入れる様子。整列済みの部分が 1 つ増える",
            kind="架空データを用いた説明図",
            caption="破線の左が**整列済みの部分**（緑）、茶色が次に挿入する要素です。挿入する値より大きい要素を右へ 1 つずつずらし、空いた位置に入れます。\n\n"
                    "- ずらす回数は、挿入する値より大きい要素の数です。ほぼ整列済みの入力では少ないので速くなります（実験 2）。\n"
                    "- `list.insert`・`list.pop` は使いません（代入でずらす）。",
            purpose="insertion_sort の処理と、ほぼ整列済みで速い理由", review_points=["ずらす向き・終了の位置が本文と一致しているか"]),
        fig("A2-Fig06", f6, anchor_cell_id="cell-030", design_id="A2-Fig06", title="マージソートの分割と統合（8 個の配列）",
            alt="8 個の配列を中央で 2 つずつに分けて 1 個ずつになるまで分割し、merge で 2 つずつ昇順に統合して最後に全体が昇順になる様子",
            kind="架空データを用いた説明図",
            caption=f"架空の配列 `{A8}` を、範囲の中央 `mid = (lo + hi) // 2` で分けていきます（上）。要素が 1 個になったら、それ以上分けません（再帰の終了条件）。"
                    "下では、昇順の 2 つのリストを `merge` で 1 つにまとめていきます。\n\n"
                    "- 分割の段数は約 log₂N、各段の統合で全体を 1 回ずつ書き戻すので、O(N log N) になります。\n"
                    "- merge のために補助のリスト（O(N)）を使います。",
            purpose="分割統治と O(N log N) の由来", review_points=["範囲 [lo, hi) の扱いとの対応が分かるか"]),
        fig("A2-Fig07", f7, anchor_cell_id="cell-035", design_id="A2-Fig07", title="partition（Lomuto 方式）：pivot による分割の前と後",
            alt="配列の末尾 26 を pivot とし、分割の後に pivot 未満・pivot・pivot 以上の 3 つの部分に分かれ、pivot の位置 p = 2 が決まる様子",
            kind="架空データを用いた説明図",
            caption=f"範囲の**末尾の要素**（{A8[-1]}）を pivot にして分割した前と後です。分割の後は、`a[lo:p]` が pivot 未満、`a[p]` が pivot、"
                    "`a[p+1:hi]` が pivot 以上になります（本文の約束）。\n\n"
                    "- 途中の交換の手順は示していません（本文の Lomuto 方式の説明に従って実装します）。\n"
                    "- 左右の部分の中の並び順は決まりません。それぞれを `quick_sort` で並べます。",
            purpose="partition の約束（3 つの部分と戻り値 p）を、実装の前に図でつかむ",
            review_points=["分割の後の配列を示すことが答えの開示になりすぎないか", "Lomuto 方式の結果と一致しているか（手で確認）"], computed=PARTITION),
    ]
    p = vlmanifest.write_manifest(TOPIC, "A2", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
