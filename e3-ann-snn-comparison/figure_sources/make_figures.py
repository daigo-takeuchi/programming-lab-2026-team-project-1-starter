"""【教員用】E3 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 学生の関数・solutions/ は使わない。LIF は**連続時間の模式の曲線**（離散時間の更新 lif_step の計算はしない。テストの条件も使わない）。
  人工ニューロン・anchor pair の比較・LUT は、本文の定義どおりに**手で求めた値**（本文・テストの例とは別の値）を描く。
- 設計 E3-Tab01（言えること・言えないこと）・E3-Tab02（データ構造）は作らない：第4.4 章（e3-283）・Route B（e3-152）・第1.3 章（e3-036）に
  同じ内容の表がすでにあり、二重になるため。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の E3（8 件のうち図 6 件）。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> e3-ann-snn-comparison/figure_sources/make_figures.py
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
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
GRAY = "#6B7280"


def fig01():
    """3 つの計算方式（A：ANN、B：SNN のシミュレーション、C：潜時ベクトルと LUT）"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9))
    rows = [("A. 従来の ANN", S.INPUT, ["活性値の\nベクトル x", "積和\nW·x ＋ b", "ReLU", "次の\nベクトル y"], "主な演算：乗算と加算"),
            ("B. SNN のシミュレーション", S.GOOD, ["膜電位 v と\nスパイク", "時間を dt\nずつ進める", "閾値で発火\n・リセット", "シナプスで\n伝達"], "主な演算：加算・比較（ステップごと）"),
            ("C. 潜時ベクトルと LUT（Manifesto 型）", S.PROCESS, ["潜時の\nベクトル x", "anchor pair\nの大小比較", "ビット → 番号 j", "LUT の j 行目\nを足す"], "主な演算：比較・表の参照・加算（乗算なし）")]
    for k, (name, col, steps, note) in enumerate(rows):
        y = 6.6 - k * 2.9
        ax.text(0.2, y + 1.75, name, fontsize=S.FS["label"], weight="bold", color=col, va="center")
        for i, t in enumerate(steps):
            S.box(ax, 0.3 + i * 2.45, y, 2.0, 1.25, t, color=col, fontsize=S.FS["small"])
            if i < 3:
                S.arrow(ax, 2.33 + i * 2.45, y + 0.62, 2.72 + i * 2.45, y + 0.62, color=GRAY, lw=1.6)
        ax.text(0.3, y - 0.35, note, fontsize=S.FS["small"], color=GRAY, va="center")
    ax.text(9.8, 0.05, "C は SNN 一般の定義ではない（B と C は計算の仕方が違う）", ha="right", fontsize=S.FS["small"], color=S.BAD)
    return S.save_png(fig, FIG / "E3-Fig01.png")


def fig02():
    """人工ニューロン 1 個：重み付き和＋バイアス → ReLU（手で求めた例）"""
    fig = S.figure(1000, 640)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 6.4))
    xs, ws, b = [1.0, 0.0, 2.0], [0.5, -1.0, 0.25], 0.1
    for j, (x, w) in enumerate(zip(xs, ws)):
        y = 4.9 - j * 1.5
        ax.scatter([1.0], [y], s=1500, color=S._alpha(S.INPUT, 0.25), edgecolor=S.INPUT, lw=2, zorder=3)
        ax.text(1.0, y, f"x{j}\n{x:g}", ha="center", va="center", fontsize=S.FS["small"], zorder=4)
        ax.annotate("", xy=(4.35, 3.4), xytext=(1.45, y), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.6))
        ax.text(1.75, y + (3.4 - y) * 0.1 + (0.3 if j < 2 else -0.55), f"w{j} ＝ {w:g}", fontsize=S.FS["small"], color=S.INPUT)
    ax.scatter([5.0], [3.4], s=4200, color=S._alpha(S.PROCESS, 0.2), edgecolor=S.PROCESS, lw=2, zorder=3)
    ax.text(5.0, 3.4, "Σ ＋ b", ha="center", va="center", fontsize=S.FS["label"], weight="bold", zorder=4)
    ax.text(5.0, 2.45, "b ＝ 0.1", ha="center", fontsize=S.FS["small"], color=S.PROCESS)
    S.arrow(ax, 5.7, 3.4, 6.6, 3.4, color=GRAY, lw=1.8)
    S.box(ax, 6.65, 2.85, 1.4, 1.1, "ReLU\nmax(0, z)", color=S.GOOD, fontsize=S.FS["small"])
    S.arrow(ax, 8.1, 3.4, 8.8, 3.4, color=GRAY, lw=1.8)
    ax.text(9.25, 3.4, "y", fontsize=S.FS["label"], weight="bold", va="center", ha="center")
    ax.text(0.3, 0.95, "z ＝ 0.5·1 ＋ (−1)·0 ＋ 0.25·2 ＋ 0.1 ＝ 1.1　→　y ＝ max(0, 1.1) ＝ 1.1", fontsize=S.FS["note"], va="center")
    ax.text(0.3, 0.35, "z が負なら y ＝ 0（例：x ＝ (0, 1, 0) なら z ＝ −0.9 → y ＝ 0）。値は図のための例", fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "E3-Fig02.png")


def fig03():
    """LIF ニューロンの模式図：積分 → 閾値で発火 → リセット → 漏れ（連続時間の模式の曲線。実際の更新式の計算ではない）"""
    import numpy as np
    fig = S.figure(1000, 700)
    ax = fig.add_axes((0.1, 0.36, 0.86, 0.58))
    v_th, v_inf = 1.0, 1.5
    t_spike = -math.log(1 - v_th / v_inf)   # 模式：v(t) ＝ v_inf·(1 − e^(−t)) が閾値に届く時刻
    ts, vs, spikes = [], [], []
    t0 = 0.0
    while t0 + t_spike < 3.4:
        seg = np.linspace(0, t_spike, 60)
        ts += list(t0 + seg)
        vs += list(v_inf * (1 - np.exp(-seg)))
        spikes.append(t0 + t_spike)
        ts.append(t0 + t_spike)
        vs.append(0.0)
        t0 += t_spike
    seg = np.linspace(0, 3.4 - t0, 40)
    ts += list(t0 + seg)
    vs += list(v_inf * (1 - np.exp(-seg)))
    t_off = ts[-1]
    seg = np.linspace(0, 2.0, 50)
    v_last = vs[-1]
    ts += list(t_off + seg)
    vs += list(v_last * np.exp(-seg))
    ax.plot(ts, vs, color=S.INPUT, lw=2.8)
    ax.axhline(v_th, color=S.BAD, ls="--", lw=1.8)
    ax.text(5.35, v_th + 0.04, "閾値 v_th", color=S.BAD, fontsize=S.FS["small"], ha="right", va="bottom")
    for s in spikes:
        ax.plot([s, s], [1.08, 1.4], color=S.PROCESS, lw=3)
    ax.text(spikes[0], 1.47, "発火（スパイク）", ha="center", fontsize=S.FS["small"], color=S.PROCESS)
    ax.annotate("リセット（v_reset へ）", xy=(spikes[1] + 0.02, 0.04), xytext=(spikes[1] + 0.35, 0.45), fontsize=S.FS["small"],
                arrowprops=dict(arrowstyle="-|>", color=GRAY))
    ax.annotate("入力を積分して\n上がる", xy=(0.45, 0.55), xytext=(0.55, 0.12), fontsize=S.FS["small"], arrowprops=dict(arrowstyle="-|>", color=GRAY))
    ax.annotate("入力が止まると\n漏れで v_rest へ戻る", xy=(t_off + 0.6, v_last * math.exp(-0.6)), xytext=(t_off + 0.55, 1.15), fontsize=S.FS["small"],
                arrowprops=dict(arrowstyle="-|>", color=GRAY))
    ax.axvspan(0, t_off, color=S._alpha(S.GOOD, 0.08))
    ax.text(t_off / 2, -0.17, "一定の入力がある区間", ha="center", fontsize=S.FS["small"], color=S.GOOD)
    ax.set_xlim(0, ts[-1])
    ax.set_ylim(-0.25, 1.65)
    ax.set_xticks([])
    ax.set_yticks([0, v_th])
    ax.set_yticklabels(["v_rest", "v_th"])
    ax.set_xlabel("時間 →", fontsize=S.FS["label"])
    ax.set_ylabel("膜電位 v", fontsize=S.FS["label"])
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    note = S.blank_axes(fig, rect=(0, 0, 1, 0.22), xlim=(0, 10), ylim=(0, 2.2))
    note.text(0.3, 1.5, "1 ステップの更新（第1.2 章の仕様）：① 漏れと入力で v を更新 →\n② 更新した後の v が v_th 以上（等しい場合も）なら発火して v_reset へ",
              fontsize=S.FS["small"], va="center")
    note.text(0.3, 0.75, "形を示す模式図（連続時間の曲線）。値・発火の時刻は、lif_step と第1.2 章の【動作確認】で確かめる", fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "E3-Fig03.png")


def fig04():
    """スパイク列の 2 つの表現：密な表 S[t][n] と疎なイベント列 (t, n)（6 ステップ × 4 ニューロンの架空の例）"""
    fig = S.figure(1000, 760)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7.6))
    T, N = 6, 4
    events = [(0, 2), (1, 0), (3, 1), (3, 3), (5, 2)]
    ax.text(0.2, 7.3, "(a) 密な表現 S[t][n]（行：時刻 t、列：ニューロン n）", fontsize=S.FS["note"], weight="bold", va="center")
    cw, ch, x0, y0 = 0.62, 0.62, 1.1, 6.35
    for n in range(N):
        ax.text(x0 + n * cw + cw / 2, y0 + 0.3, f"n{n}", ha="center", fontsize=S.FS["small"], color=GRAY)
    for t in range(T):
        ax.text(x0 - 0.3, y0 - t * ch - ch / 2, f"t{t}", ha="center", va="center", fontsize=S.FS["small"], color=GRAY)
        for n in range(N):
            on = (t, n) in events
            ax.add_patch(Rectangle((x0 + n * cw, y0 - (t + 1) * ch), cw, ch, facecolor=S._alpha(S.PROCESS, 0.6) if on else "white", edgecolor="#9CA3AF"))
            ax.text(x0 + n * cw + cw / 2, y0 - t * ch - ch / 2, "1" if on else "0", ha="center", va="center", fontsize=S.FS["small"])
    ax.text(x0, y0 - T * ch - 0.35, f"T × N ＝ {T} × {N} ＝ {T * N} 個の値", fontsize=S.FS["small"], va="center")
    ax.text(5.2, 7.3, "(b) 疎なイベント列（t, n）", fontsize=S.FS["note"], weight="bold", va="center")
    for k, (t, n) in enumerate(events):
        S.box(ax, 5.5, 6.0 - k * 0.68, 1.6, 0.52, f"({t}, {n})", color=S.PROCESS, fontsize=S.FS["small"])
    ax.text(7.35, 4.9, "時刻の小さい順、\n同じ時刻はニューロン\n番号の小さい順", fontsize=S.FS["small"], va="center")
    ax.text(5.5, 2.3, f"2 × K ＝ 2 × {len(events)} ＝ {2 * len(events)} 個の値（K：イベントの数）", fontsize=S.FS["small"], va="center")
    ax.text(0.3, 1.25, "発火が少ない（疎な）ほど、イベント列のほうが記憶する値が少ない。イベント列だけからは T・N が分からないので、\n"
                       "表に戻すときは T と N を別に渡す（第1.3 章の約束）。値は図のための架空の例", fontsize=S.FS["small"], va="center")
    return S.save_png(fig, FIG / "E3-Fig04.png")


def fig05():
    """anchor pair の比較 → ビット → 番号 j → LUT の j 行目（手で求めた例。本文の例とは別の値）"""
    fig = S.figure(1000, 860)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.6))
    x = [3.0, 1.0, 4.0, 2.0]
    anchors = [(0, 1), (2, 3), (1, 3)]
    ax.text(0.2, 8.3, "潜時ベクトル x（ニューロン i の発火時刻）", fontsize=S.FS["note"], weight="bold", va="center")
    for i, v in enumerate(x):
        S.box(ax, 0.5 + i * 1.25, 7.15, 1.05, 0.75, f"x{i} ＝ {v:g}", color=S.INPUT, fontsize=S.FS["small"])
    ax.text(5.75, 7.52, "① 比較：x_a > x_b なら 1、\nそれ以外（等しいときも）0", fontsize=S.FS["small"], va="center")
    bits = []
    for k, (a, b) in enumerate(anchors):
        bit = 1 if x[a] > x[b] else 0
        bits.append(bit)
        y = 6.1 - k * 0.85
        ax.text(0.5, y, f"組 {k + 1}：(a, b) ＝ ({a}, {b})", fontsize=S.FS["small"], va="center")
        ax.text(3.6, y, f"x{a} ＝ {x[a]:g} > x{b} ＝ {x[b]:g} ？", fontsize=S.FS["small"], va="center")
        S.box(ax, 6.6, y - 0.3, 0.7, 0.6, str(bit), color=S.GOOD if bit else S.MUTED, fontsize=S.FS["note"], weight="bold")
        ax.text(7.5, y, "→ " + ("真" if bit else "偽") + ("（最上位ビット）" if k == 0 else ""), fontsize=S.FS["small"], va="center")
    j = int("".join(map(str, bits)), 2)
    ax.text(0.5, 3.25, f"② 連結：ビット {bits} → {''.join(map(str, bits))}₂", fontsize=S.FS["note"], va="center")
    ax.text(0.5, 2.65, f"③ 番号：j ＝ 1·4 ＋ 1·2 ＋ 0·1 ＝ {j}", fontsize=S.FS["note"], va="center")
    ax.text(5.6, 3.7, "④ LUT（2³ ＝ 8 行 × D 列）の j 行目を選ぶ", fontsize=S.FS["small"], va="center")
    for r in range(8):
        sel = r == j
        ax.add_patch(Rectangle((5.9, 3.2 - (r + 1) * 0.36), 3.4, 0.36, facecolor=S._alpha(S.PROCESS, 0.55) if sel else "white", edgecolor="#9CA3AF"))
        ax.text(5.75, 3.2 - r * 0.36 - 0.18, str(r), ha="right", va="center", fontsize=12, color=S.PROCESS if sel else GRAY, weight="bold" if sel else "normal")
    ax.text(7.6, 3.2 - j * 0.36 - 0.18, "← 選ぶ行（出力に足す）", ha="center", va="center", fontsize=12, weight="bold")
    ax.text(0.5, 1.6, "乗算はしない（比較・表の参照・加算だけ）。", fontsize=S.FS["small"], va="center")
    ax.text(0.5, 0.9, "x、anchor pair、LUT は図のための例\n（第1.6 章の例・【動作確認】とは別）", fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "E3-Fig05.png")


def fig06():
    """時間ステップの全走査と、イベント駆動（発火した送り手の結合だけを処理）"""
    fig = S.figure(1000, 760)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7.6))
    T, N = 5, 6
    fired = {(0, 1), (2, 4), (3, 1)}
    for k, (title, col) in enumerate([("(a) 密な行列を毎ステップ全部走査：O(T·N²)", S.BAD), ("(b) イベント駆動：発火した送り手の結合だけ：Σ d_out", S.GOOD)]):
        x0 = 0.4 + k * 5.0
        ax.text(x0 - 0.2, 7.3, title, fontsize=S.FS["small"], weight="bold", va="center", color=col)
        cw, ch, y0 = 0.6, 0.6, 6.5
        for n in range(N):
            ax.text(x0 + 0.6 + n * cw + cw / 2, y0 + 0.25, f"n{n}", ha="center", fontsize=11, color=GRAY)
        for t in range(T):
            ax.text(x0 + 0.3, y0 - t * ch - ch / 2, f"t{t}", ha="center", va="center", fontsize=11, color=GRAY)
            for n in range(N):
                on = (t, n) in fired
                scanned = k == 0 or on
                face = S._alpha(S.PROCESS, 0.7) if on else (S._alpha(S.BAD, 0.15) if scanned else "white")
                ax.add_patch(Rectangle((x0 + 0.6 + n * cw, y0 - (t + 1) * ch), cw, ch, facecolor=face, edgecolor="#9CA3AF"))
                if on:
                    ax.text(x0 + 0.6 + n * cw + cw / 2, y0 - t * ch - ch / 2, "●", ha="center", va="center", fontsize=11, color="white")
    ax.text(0.4, 3.0, "茶色のセル：発火した送り手　薄い赤のセル：処理（走査）するセル", fontsize=S.FS["small"], va="center")
    ax.text(0.4, 2.3, f"(a) は発火していない送り手の行も毎ステップ読む（T × N ＝ {T * N} 行、各行 N 個の重み）", fontsize=S.FS["small"], va="center")
    ax.text(0.4, 1.7, f"(b) はイベント {len(fired)} 個の送り手の出力の結合（d_out 個ずつ）だけを処理する", fontsize=S.FS["small"], va="center")
    ax.text(0.4, 0.9, "シナプスの処理の量だけが全体の計算量ではない（全ニューロンの膜電位の更新は毎ステップ N 個）。\n"
                      "どの条件で減るかは Route B の実験で数える。発火の位置は図のための架空の例", fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "E3-Fig06.png")


def main():
    font = S.setup()
    fs = [fig01(), fig02(), fig03(), fig04(), fig05(), fig06()]
    nbs = {"main": {"source": "E3_spiking_neural_network_starter.ipynb", "prototype": "E3_spiking_neural_network_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"],
                              "generator_key": None,   # E3 の指紋は文字列（metadata.e3_generator）で、vlbuild の形式と違う。上書きの防止は E3 の build_notebook.py が行う
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    spec = [
        ("E3-Fig01", "e3-001", "この課題で比べる 3 つの計算方式", "概念図・模式図",
         "従来の ANN の積和と ReLU、SNN のシミュレーションの時間ステップごとの積分と発火、潜時ベクトルの anchor pair の比較と LUT の参照の 3 つの流れの比較",
         "上の表の 3 つの計算方式を、処理の流れとして並べたものです。**主な演算**の違い（積和・時間ステップごとの加算と比較・比較と表の参照）に注目します。\n\n"
         "- C は SNN 一般の定義ではありません（B と C は計算の仕方が違う）。",
         "3 つの方式の違いを最初に図でつかむ", ["上の表と一致しているか", "C を SNN 一般と誤解させないか"]),
        ("E3-Fig02", "e3-020", "人工ニューロン 1 個：重み付き和＋バイアス → ReLU", "概念図・模式図",
         "入力 1、0、2 と重み 0.5、マイナス 1、0.25、バイアス 0.1 から z が 1.1 になり、ReLU を通して y が 1.1 になる人工ニューロンの例",
         "人工ニューロン 1 個の計算の例です（値は図のための例で、【動作確認】とは別です）。\n\n"
         "- z ＝ Σ w_j x_j ＋ b を計算し、ReLU で負の値を 0 にします。出力が m 個ある層では、これを行列 W の行ごとに行います（上の説明）。",
         "重み付き和と ReLU を手で追えるようにする", ["ann_forward の完成コード・テストの値になっていないか"]),
        ("E3-Fig03", "e3-028", "LIF ニューロンの模式図（積分・発火・リセット・漏れ）", "概念図・模式図",
         "一定の入力で膜電位が上がり、閾値に届くと発火してリセットされることをくり返し、入力が止まると漏れで静止電位へ戻る様子の模式の曲線",
         "LIF ニューロンの**形**を示す模式図です（連続時間の曲線。実際の値・発火の時刻は `lif_step` と【動作確認】で確かめます）。\n\n"
         "- 更新した後の v が閾値**以上**（等しい場合も）なら発火して v_reset に戻ります（下の仕様）。",
         "積分・発火・リセット・漏れの順番を図でつかむ", ["lif_step の期待値・テストの条件を示していないか", "第1.2 章の仕様（等しい場合も発火）と矛盾しないか"]),
        ("E3-Fig04", "e3-036", "スパイク列の 2 つの表現：密な表とイベント列", "概念図・模式図",
         "6 ステップ 4 ニューロンの 0 と 1 の表と、同じ発火を時刻とニューロン番号の組 5 個で表したイベント列の比較",
         "同じスパイク列を、**密な表** S[t][n] と**疎なイベント列** (t, n) で表したものです（架空の例）。\n\n"
         "- 発火が少ないほど、イベント列のほうが記憶する値が少なくなります。並べ方と T・N の扱いは上の約束のとおりです。",
         "2 つのデータ構造の対応を図でつかむ", ["第1.3 章の約束（並べ方・軸）と一致しているか"]),
        ("E3-Fig05", "e3-054", "anchor pair の比較 → ビット → 番号 → LUT の行", "概念図・模式図",
         "潜時ベクトル 3、1、4、2 と anchor pair 3 組の比較からビット 1、1、0 を作り、2 進数 110 として番号 6 を求め、LUT の 6 行目を選ぶ例",
         "第1.6 章の 4 段階（比較・連結・番号・選択）を、本文とは別の値で手で追ったものです。\n\n"
         "- **1 つ目の比較が最上位ビット**です。等しいときは 0 です。乗算はしません。",
         "LUT 型の計算の 4 段階を図でつかむ", ["第1.6 章の仕様（比較の向き・MSB・等しいとき 0）と一致しているか", "テスト・【動作確認】の値を使っていないか"]),
        ("E3-Fig06", "e3-152", "時間ステップの全走査とイベント駆動", "概念図・模式図",
         "5 ステップ 6 ニューロンの表で、密な行列の走査はすべてのセルを処理し、イベント駆動は発火した送り手 3 個の結合だけを処理する比較",
         "上の表の 1 行目（密な行列を毎ステップ全部走査）と 3 行目（発火した送り手の結合だけを処理）の違いを図にしたものです（架空の例）。\n\n"
         "- シナプスの処理の量だけが全体の計算量ではありません。どの条件で減るかは Route B の実験で数えます。",
         "イベント駆動で処理が減る理由を図でつかむ", ["Route B の実験の結果の答えになっていないか"]),
    ]
    items = [fig(i, info, anchor_cell_id=a, design_id=i, title=t, kind=k, alt=al, caption=c, purpose=pu, review_points=rp)
             for info, (i, a, t, k, al, c, pu, rp) in zip(fs, spec)]
    p = vlmanifest.write_manifest(TOPIC, "E3", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
