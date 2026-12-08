"""【教員用】E2 の図表（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- すべて**概念図・理論の模式図**。実測値・製品の性能値・perfmodels.VIRTUAL_MACHINES の値は描かない（Roofline は記号だけ）。
  学生の関数・solutions/ は使わない。Reduction は記号 x0〜x7（要素数 8）で描き、テストの入力・期待値を使わない。
- 設計 E2-Tab02（実験条件の記録表・記入用）は作らない：第4.2章（e2-242）と第5章（e2-249）に記入用の表がすでにあり、二重になるため。
- 表 E2-Tab01 は処理の**性質**ごとにまとめ、第4.2章の【記入欄】の個々の計算（課題の名前）の答えは書かない。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の E2（7 件のうち 6 件）。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> e2-computing-performance/figure_sources/make_figures.py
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

FIG = TOPIC / "figures"
TAB = TOPIC / "figure_sources" / "tables"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
GRAY = "#6B7280"


def fig01():
    """CPU と GPU の概念的な構造（特定の製品ではない）"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9))
    ax.text(0.2, 8.7, "(a) CPU：少数の複雑なコア＋大きなキャッシュ", fontsize=S.FS["label"], weight="bold", va="center")
    S.box(ax, 0.3, 5.0, 5.6, 3.3, "", color=S.INPUT, fill_alpha=0.06)
    for k in range(4):
        x = 0.55 + k * 1.35
        S.box(ax, x, 6.9, 1.15, 1.15, "", color=S.INPUT, fill_alpha=0.12)
        S.box(ax, x + 0.08, 7.45, 0.99, 0.5, "Control", color=S.INPUT, fontsize=S.FS["small"], fill_alpha=0.25)
        S.box(ax, x + 0.08, 6.98, 0.99, 0.42, "ALU/SIMD", color=S.PROCESS, fontsize=S.FS["small"], fill_alpha=0.25)
        ax.text(x + 0.575, 6.72, f"Core {k}", ha="center", fontsize=S.FS["small"], color=GRAY)
    S.box(ax, 0.55, 5.85, 5.1, 0.55, "L1 / L2（コアごと）", color=S.MUTED, fontsize=S.FS["small"])
    S.box(ax, 0.55, 5.2, 5.1, 0.55, "L3 cache（共有、大きい）", color=S.MUTED, fontsize=S.FS["small"], fill_alpha=0.3)
    ax.text(6.2, 7.6, "分岐が多い・依存が複雑・\nアクセスが不規則な処理を\n少ないコアで速く進める", fontsize=S.FS["note"], va="center")
    ax.text(6.2, 5.9, "CPU も並列に計算する：\nSIMD・ILP・マルチコア", fontsize=S.FS["note"], va="center", color=S.INPUT)
    ax.text(0.2, 4.45, "(b) GPU：多数の単純な演算器＋高いメモリ帯域（SIMT）", fontsize=S.FS["label"], weight="bold", va="center")
    S.box(ax, 0.3, 1.25, 5.6, 2.85, "", color=S.GOOD, fill_alpha=0.06)
    for k in range(3):
        x = 0.5 + k * 1.82
        S.box(ax, x, 2.15, 1.65, 1.75, "", color=S.GOOD, fill_alpha=0.1)
        ax.text(x + 0.825, 3.68, f"SM {k}", ha="center", fontsize=S.FS["small"], color=GRAY)
        for r in range(3):
            for c in range(6):
                ax.add_patch(__import__("matplotlib").patches.Rectangle((x + 0.12 + c * 0.24, 3.3 - r * 0.24), 0.18, 0.18,
                                                                        facecolor=S._alpha(S.PROCESS, 0.6), edgecolor="none"))
        S.box(ax, x + 0.1, 2.22, 1.45, 0.38, "Shared Mem", color=S.MUTED, fontsize=11)
    S.box(ax, 0.5, 1.4, 5.2, 0.6, "Device Memory（VRAM）：帯域が高い", color=S.MUTED, fontsize=S.FS["small"], fill_alpha=0.3)
    ax.text(6.2, 3.35, "同じ命令を多数のスレッドが\n別々のデータに実行（Warp）。\n独立な要素が多い処理に向く", fontsize=S.FS["note"], va="center")
    ax.text(6.2, 1.85, "CPU のメモリとの間は\n転送（PCIe など）が必要。\n起動・同期にも固定の時間", fontsize=S.FS["note"], va="center", color=S.BAD)
    ax.text(0.3, 0.45, "概念図（特定の製品ではない）。CPU のコアの数と GPU の演算器の数を単純に比べない（1 つ 1 つの能力・役割が違う）",
            fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "E2-Fig01.png")


def fig02():
    """GPU の処理の時間の内訳と、測る範囲（device-resident と end-to-end）"""
    fig = S.figure(1000, 620)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 6.2))
    ax.text(0.2, 5.9, "1 回の GPU の処理の流れ（時間 →）。どこからどこまでを測ったかを必ず書く", fontsize=S.FS["note"], weight="bold", va="center")
    segs = [("転送\nCPU → GPU", 1.7, S.BAD), ("起動\n(launch)", 0.9, S.MUTED), ("計算\n(kernel)", 2.6, S.GOOD), ("同期\n(sync)", 0.9, S.MUTED),
            ("転送\nGPU → CPU", 1.7, S.BAD)]
    x = 0.4
    xs = []
    for t, w, col in segs:
        S.box(ax, x, 3.4, w - 0.05, 1.2, t, color=col, fontsize=S.FS["small"], fill_alpha=0.22)
        xs.append((x, x + w - 0.05))
        x += w

    def bracket(x0, x1, y, text, col):
        ax.plot([x0, x0, x1, x1], [y + 0.18, y, y, y + 0.18], color=col, lw=2)
        ax.text((x0 + x1) / 2, y - 0.3, text, ha="center", va="center", fontsize=S.FS["note"], color=col, weight="bold")

    bracket(xs[1][0], xs[3][1], 2.95, "device-resident（データは最初から GPU。計算だけ）", S.GOOD)
    bracket(xs[0][0], xs[4][1], 2.0, "end-to-end（転送を含む。実際に CPU のデータを処理する時間）", S.INPUT)
    ax.text(0.4, 0.95, "・同期しないで測ると、GPU の時間を短く見積もる（GPU の処理は非同期）\n"
                       "・最初の 1 回（cold start）は別に記録し、warmup の後に複数回測って中央値を代表値にする",
            fontsize=S.FS["small"], va="center")
    ax.text(9.8, 5.3, "幅は模式（実際の割合は入力の大きさで変わる）", ha="right", fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "E2-Fig02.png")


def fig03():
    """逐次処理とデータ並列（要素ごとの演算 y[i] = a·x[i] + y[i]）"""
    fig = S.figure(1000, 700)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7))
    ax.text(0.2, 6.75, "AXPY：y[i] ＝ a·x[i] ＋ y[i]（各要素の計算は互いに独立）", fontsize=S.FS["label"], weight="bold", va="center")
    ax.text(0.3, 6.1, "(a) 逐次：1 つずつ順番に（Pure Python の for ループ）", fontsize=S.FS["note"], weight="bold", va="center")
    for i in range(8):
        S.box(ax, 0.5 + i * 1.12, 4.85, 1.0, 0.75, f"i = {i}", color=S.INPUT, fontsize=S.FS["small"])
        if i < 7:
            S.arrow(ax, 1.5 + i * 1.12, 5.22, 1.62 + i * 1.12, 5.22, color=GRAY, lw=1.4)
    ax.text(0.5, 4.45, "時間 → 8 ステップ（1 ステップに 1 要素）", fontsize=S.FS["small"], color=GRAY, va="center")
    ax.text(0.3, 3.7, "(b) データ並列：同じ命令を、たくさんの要素に同時に（SIMD・マルチコア・GPU）", fontsize=S.FS["note"], weight="bold", va="center")
    for i in range(8):
        S.box(ax, 0.5 + i * 1.12, 2.45, 1.0, 0.75, f"i = {i}", color=S.GOOD, fontsize=S.FS["small"])
    ax.plot([0.5, 9.34], [2.25, 2.25], color=S.GOOD, lw=2.4)
    ax.text(0.5, 1.95, "時間 → 演算器が 8 つあれば 1 ステップ", fontsize=S.FS["small"], color=S.GOOD, va="center")
    ax.text(0.3, 0.85, "1 要素あたり 2 FLOP（掛け算と足し算）に対して、読む 2 つ・書く 1 つ → 多くの場合、速さは\n"
                       "演算器の数ではなくメモリの帯域で決まる（memory-bound、第2.5章）", fontsize=S.FS["small"], va="center")
    return S.save_png(fig, FIG / "E2-Fig03.png")


def fig04():
    """Reduction：逐次（依存の鎖）と木構造（段の数 ⌈log2 N⌉）。N = 8、記号だけ"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9))
    ax.text(0.2, 8.75, "(a) 逐次：前の結果を待って 1 つずつ足す（N ＝ 8）", fontsize=S.FS["label"], weight="bold", va="center")
    for i in range(8):
        S.box(ax, 0.3 + i * 0.95, 7.65, 0.8, 0.6, f"x{i}", color=S.INPUT, fontsize=S.FS["small"])
    prev = (0.7, 7.65)
    for k in range(1, 8):
        y = 7.3 - k * 0.42
        x = 0.7 + k * 0.95
        ax.plot([prev[0], x - 0.2], [prev[1], y], color=S.BAD, lw=1.8)
        ax.plot([x, x - 0.2], [7.65, y], color=GRAY, lw=1.0)
        ax.scatter([x - 0.2], [y], s=110, color=S.BAD, zorder=5)
        prev = (x - 0.2, y)
    ax.text(7.75, 4.75, "依存の鎖の長さ\n（Span）＝ 7", ha="left", va="center", fontsize=S.FS["note"], color=S.BAD, weight="bold")
    ax.text(0.2, 3.95, "(b) 木構造：となりどうしを同時に足す。段の数 ＝ ⌈log2 8⌉ ＝ 3", fontsize=S.FS["label"], weight="bold", va="center")
    xs = [0.7 + i * 0.95 for i in range(8)]
    for i in range(8):
        S.box(ax, xs[i] - 0.4, 3.0, 0.8, 0.6, f"x{i}", color=S.GOOD, fontsize=S.FS["small"])
    level = [(x, 3.0) for x in xs]
    for d in range(3):
        y = 2.35 - d * 0.75
        nxt = []
        for j in range(0, len(level), 2):
            mx = (level[j][0] + level[j + 1][0]) / 2
            for p in (level[j], level[j + 1]):
                ax.plot([p[0], mx], [p[1], y], color=S.GOOD, lw=1.8)
            ax.scatter([mx], [y], s=110, color=S.GOOD, zorder=5)
            nxt.append((mx, y))
        ax.text(7.9, y, f"段 {d + 1}：足し算 {len(nxt)} 回\n（同時に）", ha="left", va="center", fontsize=S.FS["small"], color=S.GOOD)
        level = nxt
    ax.text(0.3, 0.3, "Work（足し算の総数）はどちらも N − 1 ＝ 7。違うのは Span（逐次 N − 1、木 ⌈log2 N⌉）。\n足す順序が違うと、浮動小数点の結果がわずかに違うことがある",
            fontsize=S.FS["small"], va="center")
    return S.save_png(fig, FIG / "E2-Fig04.png")


def fig05():
    """Roofline の読み方（理論の形。値は記号、実測ではない）"""
    import numpy as np
    fig = S.figure(1000, 700)
    ax = fig.add_axes((0.12, 0.2, 0.62, 0.72))
    i = np.logspace(-3, 6, 300, base=2)
    P, B = 2 ** 4.5, 2 ** 2.0
    ridge = P / B
    ax.plot(i[i <= ridge], B * i[i <= ridge], color=S.INPUT, lw=3.2)
    ax.plot(i[i >= ridge], np.full((i >= ridge).sum(), P), color=S.PROCESS, lw=3.2)
    ax.axvline(ridge, color=GRAY, lw=1.2, ls=":")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log", base=2)
    ax.set_xlim(2 ** -3, 2 ** 6)
    ax.set_ylim(2 ** -2.5, 2 ** 6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("Arithmetic Intensity I ＝ FLOP ÷ byte（log）", fontsize=S.FS["label"])
    ax.set_ylabel("到達できる性能 [FLOP/s]（log）", fontsize=S.FS["label"])
    ax.text(2 ** -2.8, 2 ** 2.6, "帯域 × I\n（memory-bound）", fontsize=S.FS["note"], color=S.INPUT)
    ax.text(2 ** 1.9, P * 1.35, "ピーク性能（compute-bound）", fontsize=S.FS["note"], color=S.PROCESS)
    ax.text(ridge * 0.93, 2 ** -2.1, "ridge point\n＝ ピーク ÷ 帯域", fontsize=S.FS["small"], color=GRAY, ha="right")
    for x, lab, col in [(2 ** -1.5, "A：I が小さい\n（AXPY など）", S.INPUT), (2 ** 4.0, "B：I が大きい\n（大きな行列積など）", S.PROCESS)]:
        y = min(P, B * x) / 2.2
        ax.scatter([x], [y], s=90, color=col, zorder=5)
        ax.annotate("", xy=(x, min(P, B * x) * 0.92), xytext=(x, y * 1.12), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4))
        ax.text(x * 1.12, y, lab, fontsize=S.FS["small"], color=col, va="center")
    side = fig.add_axes((0.775, 0.2, 0.22, 0.72))
    side.axis("off")
    side.text(0, 0.95, "性能 ＝\nmin(ピーク,\n　 帯域 × I)", fontsize=S.FS["note"], va="top", weight="bold")
    side.text(0, 0.6, "点：実測の性能\n（線より下に来る）\n矢印：上限までの余地", fontsize=S.FS["small"], va="top")
    side.text(0, 0.25, "理論の形だけ。\n値は記号で、\n実測ではない", fontsize=S.FS["small"], va="top", color=S.BAD)
    return S.save_png(fig, FIG / "E2-Fig05.png")


TAB01 = """| 処理の性質 | GPU に向く | CPU に向く | 理由（本文の章） |
| --- | --- | --- | --- |
| 互いに独立な要素が非常に多い（データ並列） | ✓ | | 同じ命令をたくさんのスレッドで同時に実行できる（第0.5・2.1章） |
| 前の結果を待つ依存の鎖が長い | | ✓ | 並列にできる部分が少ない。木構造に組み替えられるなら GPU も使える（第2.2章） |
| 分岐が多い・アクセスが不規則 | | ✓ | GPU は Warp の中で分岐が分かれると遅く、ばらばらの番地の読み書きも遅い（第0.5章） |
| 入力が小さい | | ✓ | GPU は起動・同期・転送の固定の時間がかかり、計算の時間より大きくなりやすい（第2.6章） |
| Intensity が低い（読み書きが多い） | 条件による | 条件による | 帯域で速さが決まる。GPU の帯域は高いが、転送を含めると差が縮む（第2.5・2.6章） |
| データが CPU にあり、1 回しか使わない | | ✓ になりやすい | end-to-end では転送の時間が加わる（第2.6章） |

GPU が**常に**速いわけではありません。向き・不向きは、**同じ dtype・同じ結果・測った範囲（device-resident か end-to-end か）をそろえて**実測で確かめます（第2.6章）。
"""


def main():
    font = S.setup()
    fs = [fig01(), fig02(), fig03(), fig04(), fig05()]
    TAB.mkdir(parents=True, exist_ok=True)
    (TAB / "E2-Tab01.md").write_text(TAB01, encoding="utf-8")
    nbs = {"main": {"source": "E2_cpu_gpu_computational_complexity_starter.ipynb", "prototype": "E2_cpu_gpu_computational_complexity_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"],
                              "generator_key": None,   # E2 の指紋は文字列（metadata.e2_generator）で、vlbuild の形式と違う。上書きの防止は E2 の build_notebook.py が行う
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    spec = [
        ("E2-Fig02", "e2-010", "GPU の処理の時間の内訳と、測る範囲", "概念図・模式図",
         "転送、起動、計算、同期、戻りの転送の流れと、計算だけの device-resident と転送を含む end-to-end の測る範囲の違い",
         "1 回の GPU の処理の時間の内訳です。**device-resident**（計算だけ）と **end-to-end**（転送を含む）の**どちらを測ったかを必ず書きます**（第2.6章・実験 C10）。\n\n"
         "- 同期しないで測ると、GPU の時間を短く見積もります。最初の 1 回（cold start）は別に記録し、warmup の後に複数回測って中央値を使います（下の説明）。\n"
         "- 幅は模式です（実際の割合は入力の大きさで変わる）。",
         "公平な比較のために「何を測ったか」を図でつかむ", ["第0.3・2.6章の説明と一致しているか"]),
        ("E2-Fig01", "e2-014", "CPU と GPU の概念的な構造", "概念図・模式図",
         "CPU は少数の複雑なコアと大きなキャッシュ、GPU は多数の単純な演算器を持つ SM と帯域の高いデバイスメモリからなり、CPU との間に転送が必要な概念図",
         "CPU と GPU の**概念的な**構造です（特定の製品ではありません。くわしくは下の説明）。\n\n"
         "- CPU も SIMD・マルチコアで並列に計算します。GPU は同じ命令を多数のスレッドが別々のデータに実行します（SIMT）。\n"
         "- CPU のコアの数と GPU の演算器の数を単純に比べません。GPU を使うには転送・起動・同期の固定の時間がかかります。",
         "構造の違いを図でつかむ", ["製品の性能と誤解されないか", "第0.5章の説明と一致しているか"]),
        ("E2-Fig03", "e2-107", "逐次処理とデータ並列（AXPY）", "概念図・模式図",
         "y の i 番目を a 掛ける x の i 番目と y の i 番目の和にする計算を、1 つずつ順番に 8 ステップで行う逐次と、8 つの演算器で 1 ステップで行うデータ並列の比較",
         "要素ごとの演算（AXPY）は各要素が**互いに独立**なので、データ並列にできます。\n\n"
         "- ただし 1 要素あたりの演算が少なく、読み書きが多いので、多くの場合**メモリの帯域**で速さが決まります（第2.5章）。演算器の数だけでは決まりません。",
         "データ並列の考え方を図でつかむ", ["memory-bound の注意が伝わるか"]),
        ("E2-Fig04", "e2-109", "Reduction：逐次と木構造", "概念図・模式図",
         "8 つの要素 x0 から x7 の総和を、前の結果を待って 1 つずつ足す逐次では依存の鎖が 7、となりどうしを同時に足す木構造では段の数が 3 になる様子",
         "8 つの要素の総和の 2 つの方法です（記号だけ。値は使いません）。**Work**（足し算の総数）は同じ N − 1、**Span**（最も長い依存の鎖）が違います。\n\n"
         "- 逐次の Span は N − 1、木は ⌈log2 N⌉ です。要素の数が 2 の累乗でないときの扱いは、上の説明と課題の仕様を見てください。",
         "Work と Span の違いを図でつかむ", ["sequential_reduce・tree_reduce の完成コード・テストの値になっていないか", "奇数の要素の扱いを決めつけていないか"]),
        ("E2-Fig05", "e2-126", "Roofline の読み方（理論の形）", "理論的な関係を示す図",
         "演算強度が小さい範囲では帯域かける演算強度、大きい範囲ではピーク性能が上限になり、その境目が ridge point になる両対数のグラフ。値は記号で実測ではない",
         "**Roofline** の理論の形です（値は記号。実測でも、実在の製品の値でもありません）。到達できる性能は **min(ピーク性能, 帯域 × I)** です。\n\n"
         "- Intensity が ridge point より小さい処理（A）は memory-bound、大きい処理（B）は compute-bound です。実測の点は線より下に来ます（下の説明）。",
         "Roofline の線と点の読み方を、実験 C9 の前に図でつかむ", ["実測値・製品の値と誤解されないか", "A・B の例の置き方が本文と矛盾しないか"]),
    ]
    items = [fig(i, info, anchor_cell_id=a, design_id=i, title=t, kind=k, alt=al, caption=c, purpose=pu, review_points=rp)
             for info, (i, a, t, k, al, c, pu, rp) in zip([fs[1], fs[0], fs[2], fs[3], fs[4]], spec)]
    items.append({"id": "E2-Tab01", "notebook": "main", "type": "table", "markdown_file": "figure_sources/tables/E2-Tab01.md", "generator": gen,
                  "anchor_cell_id": "e2-134", "design_id": "E2-Tab01", "title": "CPU と GPU に向く処理（性質ごと）", "kind": "表",
                  "alt": "処理の性質ごとに GPU と CPU のどちらに向くかと、その理由をまとめた表",
                  "caption": "処理の**性質**ごとの向き・不向きの目安です（本文の第0.5・2.1・2.2・2.5・2.6 章のまとめ）。GPU が常に速いわけではありません。\n\n"
                             "- 第4.2章の統合の表には、自分たちの計算について**実測で**確かめた結果を書きます。",
                  "purpose": "「GPU は常に速い」という誤解を防ぐ", "review_points": ["第4.2章の記入欄の答えになっていないか", "本文の各章と一致しているか"],
                  "data_files": [], "source_license": ""})
    p = vlmanifest.write_manifest(TOPIC, "E2", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図表 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it.get('width', '-')}×{it.get('height', '-')}  {it.get('bytes', 0):,} B  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
