"""【教員用】A1 の図（v1.2 Visual Learning Edition、Phase 2.1 パイロット）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版（Phase 1.2・1.5 の可読性の改訂後）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 架空の値は、Notebook の例・動作確認・tests で使っていない配列と探索値を使う（期待値の答えを図で示さない）。
- 学生の関数・solutions/ は使わない。理論値の図は、Notebook の本文にある式（第2章の表、第5・6章）だけから描く。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の A1（7 件）。
採用した 5 件の対応：A1-Fig01＝設計 A1-Fig01、A1-Fig02＝設計 A1-Fig02 と A1-Fig03 を統合、A1-Fig03＝設計 A1-Fig04、
A1-Fig04＝設計 A1-Fig05、A1-Fig05＝設計 A1-Fig06。設計 A1-Tab01（探索方法の比較表）は、第2章（cell-010）と
第7章（cell-059）に同じ内容の表が既にあるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> a1-search-algorithms/figure_sources/make_figures.py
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
from matplotlib.patches import Rectangle  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.1 A1 パイロット候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"   # 学生が実装する部分（PROCESS と同じ色。破線の枠で区別する）

# 架空の配列（Notebook の例 [7, 3, 9, 3, 5, 1, 8]・[4, 9, 13, …, 56]、tests の配列と重ならない）
LIN = [12, 5, 31, 8, 26, 17, 3, 40]
SORTED = sorted(LIN)          # [3, 5, 8, 12, 17, 26, 31, 40]


def cells_row(ax, x0, y, values, w=0.9, h=0.8, fills=None, edges=None, lws=None, idx=True, fs=None, dim=None):
    """配列のマス。fills・edges は添字ごとの色（None なら既定）。dim の添字は文字を薄くする"""
    fs = fs or S.FS["node"]
    for i, v in enumerate(values):
        fc = (fills or {}).get(i, "white")
        ec = (edges or {}).get(i, "#6B7280")
        ax.add_patch(Rectangle((x0 + i * w, y), w, h, facecolor=fc, edgecolor=ec, lw=(lws or {}).get(i, 1.4)))
        ax.text(x0 + i * w + w / 2, y + h / 2, str(v), ha="center", va="center", fontsize=fs,
                color=S.MUTED if dim and i in dim else S.INK)
        if idx:
            ax.text(x0 + i * w + w / 2, y + h + 0.12, str(i), ha="center", va="bottom", fontsize=S.FS["note"], color="#6B7280")


def fig01():
    """課題の全体像：探索の場面 → データ → 学生が作る関数 → 実験（第4〜6章）→ 探索方法の選択"""
    fig = S.figure(1000, 960)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.6))
    ax.text(0.2, 9.25, "探索が使われる場面（例）", fontsize=S.FS["heading"], weight="bold", va="center")
    for k, t in enumerate(["名簿から\n学籍番号を探す", "商品コードで\n在庫を探す", "辞書で\n単語を引く"]):
        S.box(ax, 0.2 + k * 3.27, 7.65, 3.0, 1.15, t, color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 5.0, 7.6, 5.0, 7.15)
    S.box(ax, 0.2, 6.25, 9.6, 0.85, "データ：リスト a（未整列、または昇順に整列済み）と 探索値 key", color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 2.6, 6.2, 2.6, 5.65)
    S.arrow(ax, 7.4, 6.2, 7.4, 5.65)
    ax.text(5.0, 5.6, "学生が実装（第3章、Level 1・必須）", ha="center", va="bottom", fontsize=S.FS["label"], color=STUDENT, weight="bold")
    S.box(ax, 0.2, 4.05, 4.6, 1.45, "線形探索\nseq_search_count(a, key)\n→ (添字, 探索回数)", color=STUDENT, ls="--", lw=2.2, fontsize=S.FS["body"])
    S.box(ax, 5.2, 4.05, 4.6, 1.45, "二分探索（昇順が前提）\nbin_search_count(a, key)\n→ (添字, 探索回数)", color=STUDENT, ls="--", lw=2.2, fontsize=S.FS["body"])
    for x in (1.7, 5.0, 8.3):
        S.arrow(ax, x, 4.0, x, 3.45)
    for k, t in enumerate(["第4章\nデータ条件と\n探索性能（RQ3）", "第5章\n理論値と\n実測値（RQ2）", "第6章\nソートを含めた戦略\n損益分岐点（RQ4）"]):
        S.box(ax, 0.2 + k * 3.27, 1.85, 3.0, 1.55, t, color=S.GOOD, fontsize=S.FS["body"])
    S.arrow(ax, 5.0, 1.8, 5.0, 1.3)
    S.box(ax, 0.2, 0.2, 9.6, 1.05, "第7〜9章：どの条件で、どの探索方法を選ぶか（RQ5）\n拡張（選択）・Benchmark・チーム独自開発",
          color=S.AI, fontsize=S.FS["body"])
    return S.save_png(fig, FIG / "A1-Fig01.png")


def fig02():
    """探索回数の数え方（線形探索・成功と失敗）"""
    fig = S.figure(1000, 620)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 6.2))
    x0, w = 0.8, 0.85
    for (key, hit), y in zip(LINEAR_CASES, [3.35, 0.15]):
        n = hit + 1 if hit >= 0 else len(LIN)
        title = f"(a) 線形探索・見つかる場合：key = {key}" if hit >= 0 else f"(b) 線形探索・見つからない場合：key = {key}"
        ax.text(0.1, y + 2.4, title, fontsize=S.FS["heading"], weight="bold", va="center")
        fills = {i: S._alpha(S.INPUT, 0.18) for i in range(n)}
        edges = {}
        if hit >= 0:
            fills[hit] = S._alpha(S.GOOD, 0.35)
            edges[hit] = S.GOOD
        cells_row(ax, x0, y + 0.6, LIN, w=w, fills=fills, edges=edges, lws={hit: 3.0} if hit >= 0 else None)
        ax.text(x0 - 0.05, y + 1.55, "添字", ha="right", va="bottom", fontsize=S.FS["note"], color="#6B7280")
        for i in range(n):
            ax.text(x0 + i * w + w / 2, y + 0.38, f"{i + 1}", ha="center", va="center", fontsize=S.FS["label"], color=S.INPUT, weight="bold")
        ax.text(x0 - 0.05, y + 0.38, "回", ha="right", va="center", fontsize=S.FS["note"], color=S.INPUT)
        res = f"探索回数 {n}\n戻り値 ({hit}, {n})"
        S.box(ax, x0 + len(LIN) * w + 0.3, y + 0.5, 1.95, 1.1, res, color=S.GOOD if hit >= 0 else S.BAD, fontsize=S.FS["body"])
    return S.save_png(fig, FIG / "A1-Fig02.png")


# 図の手順は手で求めた値（A1 の規則：公開するコードに探索アルゴリズムの完成コードを書かない。Notebook の show_range_steps と同じ考え方）
# SORTED = [3, 5, 8, 12, 17, 26, 31, 40] で key = 10：pc=3（12 > 10）→ pc=1（5 < 10）→ pc=2（8 < 10）→ 範囲が空
BINARY_STEPS = {"key": 10, "steps": [(0, 3, 7), (0, 1, 2), (2, 2, 2)]}
# LIN = [12, 5, 31, 8, 26, 17, 3, 40]：key = 26 は添字 4（5 個目）、key = 9 は配列にない（8 個すべて）
LINEAR_CASES = [(26, 4), (9, -1)]


def fig03():
    """二分探索の探索範囲の縮小（見つからない場合。昇順の配列）"""
    key, steps = BINARY_STEPS["key"], BINARY_STEPS["steps"]
    assert all(SORTED[pc] != key for _, pc, _ in steps) and key not in SORTED
    fig = S.figure(1000, 1060)
    H = 10.6
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, H))
    x0, w = 1.4, 1.05
    ax.text(0.1, H - 0.35, f"昇順の配列で key = {key} を探す（見つからない場合）", fontsize=S.FS["heading"], weight="bold", va="center")
    y = H - 1.85
    for k, (pl, pc, pr) in enumerate(steps, start=1):
        fills = {i: S._alpha(S.INPUT, 0.18) for i in range(pl, pr + 1)}
        fills[pc] = S._alpha(S.PROCESS, 0.45)
        dim = [i for i in range(len(SORTED)) if not pl <= i <= pr]
        cells_row(ax, x0, y, SORTED, w=w, fills=fills, edges={pc: S.PROCESS}, lws={pc: 3.0}, idx=(k == 1), dim=dim)
        ax.text(0.1, y + 0.4, f"{k} 回目", va="center", fontsize=S.FS["body"], weight="bold")
        marks = {}
        for name, i in (("pl", pl), ("pc", pc), ("pr", pr)):
            marks.setdefault(i, []).append(name)
        for i, names in marks.items():
            ax.text(x0 + i * w + w / 2, y - 0.3, "・".join(names), ha="center", va="center", fontsize=S.FS["label"],
                    color=S.PROCESS if "pc" in names else S.INPUT, weight="bold")
        v = SORTED[pc]
        rel, side = ("大きい", "pc から右") if v > key else ("小さい", "pc から左")
        ax.text(x0, y - 0.85, f"a[pc] = {v} は key = {key} より{rel} → {side}を探索範囲から外す",
                va="center", fontsize=S.FS["body"])
        y -= 2.55
    ax.text(0.1, y + 0.85, "終了", va="center", fontsize=S.FS["body"], weight="bold")
    ax.text(x0, y + 0.85, f"探索範囲が空になった（pl > pr）→ 見つからない。探索回数 {len(steps)}、戻り値 (-1, {len(steps)})",
            va="center", fontsize=S.FS["body"], color=S.BAD)
    ax.add_patch(Rectangle((x0, y - 0.05), 0.45, 0.35, facecolor=S._alpha(S.INPUT, 0.18), edgecolor="#6B7280"))
    ax.text(x0 + 0.6, y + 0.12, "探索範囲 [pl, pr]", va="center", fontsize=S.FS["note"])
    ax.add_patch(Rectangle((x0 + 3.2, y - 0.05), 0.45, 0.35, facecolor=S._alpha(S.PROCESS, 0.45), edgecolor=S.PROCESS, lw=2.4))
    ax.text(x0 + 3.8, y + 0.12, "調べる中央 pc = (pl + pr) // 2", va="center", fontsize=S.FS["note"])
    return S.save_png(fig, FIG / "A1-Fig03.png"), {"key": key, "steps": steps}


def worst_binary(n):
    return 0 if n == 0 else n.bit_length()     # ⌊log2 n⌋ + 1（第2章の表の式。n ≥ 1）


def fig04():
    """理論値：線形探索（最悪 N・平均 (3N+1)/4）と二分探索（最悪 ⌊log2 N⌋ + 1）"""
    fig = S.figure(1000, 1120)
    L = dict(lw=2.6)
    for k, (rect, ns, log) in enumerate([((0.11, 0.585, 0.85, 0.37), list(range(1, 65)), False),
                                         ((0.11, 0.085, 0.85, 0.37), [round(10 ** (e / 4)) for e in range(4, 25)], True)]):
        ax = fig.add_axes(rect)
        ax.plot(ns, ns, "-", color=S.BAD, label="線形探索：最悪 N", **L)
        ax.plot(ns, [(3 * n + 1) / 4 for n in ns], "--", color=S.BAD, label="線形探索：平均 (3N+1)/4（成功率 50%）", **L)
        ax.step(ns, [worst_binary(n) for n in ns], where="post", color=S.INPUT, label="二分探索：最悪 ⌊log₂N⌋ + 1", **L)
        if log:
            ax.set_xscale("log")
            ax.set_yscale("log")
        ax.set_xlabel("データ件数 N" + ("（対数目盛）" if log else ""))
        ax.set_ylabel("探索回数" + ("（対数目盛）" if log else ""))
        ax.grid(alpha=0.35)
        ax.text(0.0, 1.04, "(a) N = 1〜64（普通の目盛）" if not log else "(b) N = 10〜1,000,000（両対数の目盛）", transform=ax.transAxes,
                fontsize=S.FS["heading"], weight="bold", va="bottom")
        if not log:
            ax.legend(loc="upper left", frameon=True)
    return S.save_png(fig, FIG / "A1-Fig04.png")


def fig05():
    """損益分岐点の考え方（係数は記号。数値の答えを出さない）"""
    fig = S.figure(1000, 780)
    ax = fig.add_axes((0.08, 0.09, 0.89, 0.88))
    t_sort, t_lin, t_bin = 4.0, 1.0, 0.2          # 形を示すための記号的な値（目盛は表示しない）
    qmax = 9.0
    qs = [0, qmax]
    qstar = t_sort / (t_lin - t_bin)
    ax.axvspan(0, qstar, color=S._alpha(S.BAD, 0.07))
    ax.axvspan(qstar, qmax, color=S._alpha(S.GOOD, 0.08))
    ax.plot(qs, [q * t_lin for q in qs], "-", color=S.BAD, lw=3.0)
    ax.plot(qs, [t_sort + q * t_bin for q in qs], "--", color=S.GOOD, lw=3.0)
    ax.axvline(qstar, color="#4B5563", ls=":", lw=2.0)
    ax.plot([qstar], [qstar * t_lin], "o", color=S.INK, ms=9)
    ax.text(7.5, 8.75, "A：線形探索を Q 回\n傾き t_linear", ha="right", va="top", fontsize=S.FS["body"], color=S.BAD)
    ax.text(8.85, 3.9, "B：ソート＋二分探索を Q 回\n傾き t_binary", ha="right", va="top", fontsize=S.FS["body"], color=S.GOOD)
    ax.annotate("t_sort（ソートの時間）", xy=(0, t_sort), xytext=(0.35, t_sort + 1.55), fontsize=S.FS["body"],
                arrowprops=dict(arrowstyle="-|>", color="#4B5563", lw=1.6))
    ax.text(qstar + 0.12, 1.45, "Q*", fontsize=S.FS["node"], weight="bold", va="bottom")
    ax.text(qstar / 2, 0.45, "A が速い", ha="center", fontsize=S.FS["heading"], color=S.BAD, weight="bold")
    ax.text((qstar + qmax) / 2, 0.45, "B が速い", ha="center", fontsize=S.FS["heading"], color=S.GOOD, weight="bold")
    ax.set_xlim(0, qmax)
    ax.set_ylim(0, 9.2)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("探索要求の数 Q")
    ax.set_ylabel("総時間")
    return S.save_png(fig, FIG / "A1-Fig05.png")


def main():
    font = S.setup()
    f1, f2 = fig01(), fig02()
    f3, i3 = fig03()
    f4, f5 = fig04(), fig05()
    nbs = {"main": {"source": "A1_search_algorithms_starter.ipynb", "prototype": "A1_search_algorithms_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "a1_generator",
                              "cell_edition": "1.2-visual-learning-a1-pilot"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen}, **kw)
    items = [
        fig("A1-Fig01", f1, anchor_cell_id="cell-002", design_id="A1-Fig01", title="この課題の全体像：探索の場面から、探索方法の選択まで",
            alt="上から順に、探索が使われる場面の例、データ（リストと探索値）、学生が実装する線形探索と二分探索の関数、第4〜6章の実験、第7〜9章の探索方法の選択をつないだ流れ図",
            kind="概念図・模式図", data_files=[], source_license="",
            caption="この課題の流れです。破線の枠（茶色）が**学生が実装する関数**（第3章の必須 3 関数のうち 2 つ）で、"
                    "その関数を使って第4〜6章の実験を行い、第7〜9章で「どの条件で、どの探索方法を選ぶか」（RQ5）をまとめます。\n\n"
                    "- 関数は**探索回数も返す**ので、実験では探索回数（理論と比べやすい）と実行時間（環境に左右される）の両方を測ります。\n"
                    "- Level 2 の 3 関数（`search_stats`・`strategy_total_times`・`break_even_queries`）は第4・6章で実装します。",
            purpose="課題全体の像（何を作り、何を調べるか）を数分でつかむ", review_points=["RQ と章の対応が 0.2 の表と一致しているか", "学生が実装する範囲が誤解されないか"]),
        fig("A1-Fig02", f2, anchor_cell_id="cell-010", design_id="A1-Fig02＋A1-Fig03", title="探索回数の数え方（線形探索、架空の 8 個の配列）",
            alt="8 個の配列で、(a) key = 26 を探すと先頭から 5 個を調べて見つかる、(b) key = 9 を探すと 8 個すべてを調べて見つからない様子。調べた要素に 1 から順に番号",
            kind="架空データを用いた説明図", data_files=[], source_license="",
            caption=f"架空の配列 `{LIN}`（未整列）での線形探索です。上の数字が添字、マスの下の青い数字が「何個目に調べたか」です。\n\n"
                    "- **探索回数 ＝ 探索値と比べるために調べた要素の個数**です。見つかったら、そこで終わります（(a) は 5 個）。\n"
                    "- 見つからないときは、すべての要素を調べます（(b) は 8 個）。戻り値の添字は `-1` です。\n"
                    "- 二分探索でも、中央の要素を 1 個調べるごとに 1 回と数えます（図 A1-Fig03）。比較演算子の回数ではありません。\n\n"
                    "第2章の【予測してから実行】の配列とは別の配列です。",
            purpose="探索回数の定義（調べた要素の個数）を誤解しない", review_points=["(a)(b) の数え方が 2.1 の定義と一致しているか", "動作確認・tests の答えを示していないか"]),
        fig("A1-Fig03", f3, anchor_cell_id="cell-021", design_id="A1-Fig04", title="二分探索の探索範囲の縮小（昇順の配列、見つからない場合）",
            alt="昇順の 8 個の配列で key = 10 を探す 3 回の手順。各回の探索範囲 pl〜pr、調べる中央 pc、範囲から外す側。最後に範囲が空になって終了",
            kind="架空データを用いた説明図", data_files=[], source_license="",
            caption=f"架空の昇順の配列 `{SORTED}` で、配列にない値 key = {i3['key']} を探します。"
                    "青い範囲が探索範囲 `[pl, pr]`、茶色の太枠が調べる中央 `pc` です（灰色の文字は範囲から外れた要素）。\n\n"
                    "- 1 回調べるごとに、探索範囲がおよそ半分になります。**配列が昇順に整列していること**が前提です（未整列では使えません）。\n"
                    "- 範囲が空になったら（pl > pr）、見つからないと判断して終わります。調べた要素は 3 個なので、探索回数は 3 です。\n"
                    "- 見つかる場合の例は、第2章の【予測してから実行】（35 を探す）で確かめます。",
            purpose="二分探索の前提条件と、範囲の縮小・終了条件を理解してから実装する",
            review_points=["範囲の更新の説明が、実装の答え（コード）になりすぎていないか", "第2章の例（35）と重ならないか"], computed={"steps_pl_pc_pr": i3["steps"]}),
        fig("A1-Fig04", f4, anchor_cell_id="cell-043", design_id="A1-Fig05", title="探索回数の理論値：O(N) と O(log N) の増え方",
            alt="(a) N = 1〜64 の普通の目盛、(b) N = 10〜1,000,000 の両対数の目盛で、線形探索の最悪 N と平均 (3N+1)/4、二分探索の最悪 ⌊log₂N⌋ + 1 の理論曲線",
            kind="理論的な関係を示す図", data_files=[], source_license="",
            caption="第2章の表と第5章の本文の式から描いた**理論値**です（実測ではありません）。"
                    "赤の実線が線形探索の最悪 N、赤の破線が成功率 50% のときの平均 (3N+1)/4、青の階段が二分探索の最悪 ⌊log₂N⌋ + 1 です。\n\n"
                    "- (a) 普通の目盛では、N が小さいうちは差が小さく、N が増えると線形探索だけが大きく伸びます。\n"
                    "- (b) 両対数の目盛では、N に比例する量は傾き 1 の直線になり、log N はほとんど平らに見えます。"
                    "第5章の実験のグラフ（両対数）と見比べてください。\n"
                    "- 実行時間は探索回数に比例するとは限りません（1 回あたりの処理の重さ、Python の実行のしくみ）。",
            purpose="理論値の形を知ってから、実測と比べる", review_points=["理論値であることが明確か", "第5章のグラフ（両対数）との対応が分かるか"]),
        fig("A1-Fig05", f5, anchor_cell_id="cell-048", design_id="A1-Fig06", title="前処理（ソート）を含めた探索戦略の総時間と損益分岐点（模式図）",
            alt="横軸が探索要求の数 Q、縦軸が総時間。原点を通る急な直線 A（線形探索）と、t_sort から始まる緩やかな直線 B（ソート＋二分探索）が Q* で交わる模式図。目盛の数値なし",
            kind="理論的な関係を示す図", data_files=[], source_license="",
            caption="上の表の T_A(N, Q) = Q × t_linear と T_B(N, Q) = t_sort + Q × t_binary を、N を固定して Q の関数として描いた**模式図**です"
                    "（係数は記号で、目盛の数値はありません）。\n\n"
                    "- B は最初にソートの時間 t_sort がかかりますが、1 回あたりの探索が速いので傾きが小さくなります。\n"
                    "- 2 本の直線が交わる Q\\* より Q が小さいと A、大きいと B が速くなります（t_linear > t_binary のとき）。\n"
                    "- t_linear ≤ t_binary なら 2 本は交わらず、有限の損益分岐点はありません。\n"
                    "- 実際の Q\\* の値は、第6章の実験で、自分の環境で測った時間から求めます。",
            purpose="break_even_queries の意味（交点）を、実装の前に図でつかむ", review_points=["数値の答えを出していないか", "Q* の整数の扱い（⌊Q*⌋ + 1）との関係が誤解されないか"]),
    ]
    p = vlmanifest.write_manifest(TOPIC, "A1", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
