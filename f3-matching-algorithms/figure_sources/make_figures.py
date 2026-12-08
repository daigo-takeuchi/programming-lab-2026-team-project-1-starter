"""【教員用】F3 の図表（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 人物は図のための**架空の値**（P・Q、X1〜X3・Y1〜Y3）。data/tiny（A1〜A5・B1〜B5）と Synthetic data は使わない
  （cell-027・cell-040 の【動作確認】の期待値と、実験 1〜3 の結果を図で見せないため）。
- 類似度・適合性・希望順位・マッチングの結果は、本文の仕様（2.1〜3.3 の表と式）どおりに**手で求めた値**を書く。
  学生の関数・solutions/・matchbench の評価関数は使わない。円は scatter で描く（軸の縦横比で楕円にならない）。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の F3（6 件）。
採用：F3-Fig01（全体像）・F3-Fig02（二部グラフと希望順位 → 本図の Fig04）・F3-Fig03（Greedy と安定マッチング → 本図の Fig05）・
F3-Fig04（特徴量と類似度 → 本図の Fig02）・F3-Tab01（評価指標の表）。
設計 F3-Tab02（架空の 3×3 のスコア表）は、本図の Fig04 の左のスコア表に含めた。2.2 の非対称な適合性は本図の Fig03 として追加した。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> f3-matching-algorithms/figure_sources/make_figures.py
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
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"
GRAY = "#6B7280"
A_COL = S.INPUT      # 提案する側（A・X）
B_COL = S.AI         # 受ける側（B・Y）


def node(ax, x, y, text, color, s=1500, fs=None):
    """円の節点（scatter なので、軸の縦横比に関係なく真円）"""
    ax.scatter([x], [y], s=s, facecolor=S._alpha(color, 1.0), edgecolor="white", linewidth=2.0, zorder=5)
    ax.text(x, y, text, ha="center", va="center", fontsize=fs or S.FS["label"], color="white", weight="bold", zorder=6)


def fig01():
    """Match Engine と 3 つのサービス、推薦から長期の結果までの段階"""
    fig = S.figure(1000, 1080)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10.8))
    S.box(ax, 0.3, 8.35, 9.4, 2.2, "", color=STUDENT, ls="--", lw=1.8, fill_alpha=0.06)
    ax.text(0.55, 10.2, "Match Engine（第2・3章、全員必須）", fontsize=S.FS["heading"], weight="bold", va="center")
    parts = [("特徴量と類似度", "similarity_score"), ("p から見た適合性", "compatibility_score"), ("Top-K 推薦", "recommend_top_k"),
             ("希望順位", "build_preference_lists"), ("Greedy", "greedy_matching"), ("受け入れ保留方式", "stable_matching")]
    for k, (ja, fn) in enumerate(parts):
        x = 0.55 + (k % 3) * 3.07
        y = 9.15 - (k // 3) * 0.72
        S.box(ax, x, y, 2.9, 0.6, f"{ja}\n{fn}", color=STUDENT, ls="--", lw=1.4, fontsize=S.FS["small"])
    svc = [("Life Match", "一対一（恋愛・パートナー）", "Life Quest：成立後の生活\n家計・時間・危機（第5〜7章）"),
           ("Career Match", "多対一（求職者と求人の採用枠）", "Career Quest：技能の形成と\nキャリア（第8章・選択）"),
           ("Social Connect", "多対多（SNS のつながり）", "Network Quest：推薦による\nネットワークの成長（第9章・選択）")]
    for k, (name, shape, quest) in enumerate(svc):
        x = 0.3 + k * 3.2
        S.arrow(ax, 5.0, 8.3, x + 1.5, 7.55, color=GRAY, lw=1.4)
        S.box(ax, x, 6.3, 3.0, 1.2, f"{name}\n{shape}", color=S.INPUT, fontsize=S.FS["small"], weight="bold")
        S.arrow(ax, x + 1.5, 6.25, x + 1.5, 5.75, color=GRAY, lw=1.4)
        S.box(ax, x, 4.55, 3.0, 1.15, quest, color=S.GOOD, fontsize=S.FS["small"])
    ax.text(0.3, 3.85, "推薦・成立・関係・長期の結果は、別の段階（0.2）", fontsize=S.FS["label"], weight="bold", va="center")
    stages = [("推薦", "候補を選ぶ"), ("マッチングの成立", "相互の合意"), ("関係の形成", "成立の後"), ("長期的な結果", "生活・キャリア")]
    for k, (t, sub) in enumerate(stages):
        x = 0.3 + k * 2.42
        S.box(ax, x, 2.35, 2.05, 1.05, f"{t}\n{sub}", color=S.PROCESS, fontsize=S.FS["small"])
        if k < 3:
            S.arrow(ax, x + 2.08, 2.875, x + 2.4, 2.875, color=GRAY, lw=1.4)
    S.box(ax, 0.3, 0.45, 9.4, 1.35, "成立の数が多いことだけを、サービスの成功の指標にしない\n→ 成立率・希望順位・安定性・公平性・成立後の生活の条件を、分けて評価する（RQ2・RQ9・RQ10）",
          color=S.BAD, fontsize=S.FS["note"] + 1, fill_alpha=0.08)
    ax.text(9.7, 7.95, "破線の枠：学生が実装する関数", ha="right", fontsize=S.FS["note"], color=STUDENT)
    return S.save_png(fig, FIG / "F3-Fig01.png")


def fig02():
    """3 つの類似度（架空の 2 人 P・Q）"""
    fig = S.figure(1000, 1180)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 11.8))
    # (a) Jaccard：集合
    ax.text(0.2, 11.4, "(a) method=\"jaccard\"：興味の集合", fontsize=S.FS["label"], weight="bold", va="center")
    ax.add_patch(Circle((3.0, 9.55), 1.35, facecolor=S._alpha(A_COL, 0.15), edgecolor=A_COL, lw=2))
    ax.add_patch(Circle((4.7, 9.55), 1.35, facecolor=S._alpha(B_COL, 0.15), edgecolor=B_COL, lw=2))
    ax.text(1.45, 10.75, "P", fontsize=S.FS["label"], weight="bold", color=A_COL, ha="center")
    ax.text(6.25, 10.75, "Q", fontsize=S.FS["label"], weight="bold", color=B_COL, ha="center")
    ax.text(2.4, 9.55, "映画", fontsize=S.FS["note"], ha="center", va="center")
    ax.text(3.85, 9.85, "料理", fontsize=S.FS["note"], ha="center", va="center", weight="bold")
    ax.text(3.85, 9.25, "旅行", fontsize=S.FS["note"], ha="center", va="center", weight="bold")
    ax.text(5.3, 9.85, "音楽", fontsize=S.FS["note"], ha="center", va="center")
    ax.text(5.3, 9.25, "登山", fontsize=S.FS["note"], ha="center", va="center")
    ax.text(6.9, 9.75, "共通：2（料理・旅行）", fontsize=S.FS["note"], va="center")
    ax.text(6.9, 9.15, "どちらかにある：5", fontsize=S.FS["note"], va="center")
    ax.text(6.9, 8.45, "2 ÷ 5 ＝ 0.4", fontsize=S.FS["label"], va="center", weight="bold")
    # (b) cosine：ベクトル
    ax.text(0.2, 7.75, "(b) method=\"cosine\"：{名前: 数} のベクトル", fontsize=S.FS["label"], weight="bold", va="center")
    ox, oy, sc = 1.0, 4.3, 1.0
    ax.annotate("", xy=(ox + 2.9 * sc, oy), xytext=(ox, oy), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.2))
    ax.annotate("", xy=(ox, oy + 2.75 * sc), xytext=(ox, oy), arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.2))
    ax.text(ox + 2.95 * sc, oy - 0.05, "Python", fontsize=S.FS["small"], va="center")
    ax.text(ox, oy + 2.85 * sc, "統計", fontsize=S.FS["small"], ha="center")
    for (vx, vy), col, name in [((2, 1), A_COL, "P (2, 1)"), ((1, 2), B_COL, "Q (1, 2)")]:
        ax.annotate("", xy=(ox + vx * sc, oy + vy * sc), xytext=(ox, oy), arrowprops=dict(arrowstyle="-|>", color=col, lw=3, mutation_scale=20))
        ax.text(ox + vx * sc + 0.12, oy + vy * sc + 0.1, name, fontsize=S.FS["note"], color=col, weight="bold")
    ax.text(5.6, 6.75, "P ＝ {\"Python\": 2, \"統計\": 1}", fontsize=S.FS["note"], va="center", color=A_COL)
    ax.text(5.6, 6.2, "Q ＝ {\"Python\": 1, \"統計\": 2}", fontsize=S.FS["note"], va="center", color=B_COL)
    ax.text(5.6, 5.5, "内積：2×1 ＋ 1×2 ＝ 4", fontsize=S.FS["note"], va="center")
    ax.text(5.6, 4.95, "長さ：√5 と √5", fontsize=S.FS["note"], va="center")
    ax.text(5.6, 4.3, "4 ÷ (√5 × √5) ＝ 0.8", fontsize=S.FS["label"], va="center", weight="bold")
    ax.text(5.6, 3.8, "向きが近いほど 1 に近い（大きさは関係しない）", fontsize=S.FS["small"], va="center", color=GRAY)
    # (c) profile：0〜1 の値
    ax.text(0.2, 3.1, "(c) method=\"profile\"：{名前: 0〜1 の数}", fontsize=S.FS["label"], weight="bold", va="center")
    rows = [("朝型", 0.8, 0.6, "1 − 0.2 ＝ 0.8"), ("外出", 0.3, 0.7, "1 − 0.4 ＝ 0.6"), ("料理", None, 0.5, "共通でない → 使わない")]
    for k, (nm, p, q, res) in enumerate(rows):
        y = 2.35 - k * 0.68
        ax.text(0.4, y, nm, fontsize=S.FS["note"], va="center")
        ax.add_patch(Rectangle((1.3, y - 0.22), 3.0, 0.44, facecolor="#F3F4F6", edgecolor="#D1D5DB", lw=0.8))
        for v, col, mk in [(p, A_COL, "o"), (q, B_COL, "s")]:
            if v is not None:
                ax.scatter([1.3 + 3.0 * v], [y], s=170, marker=mk, color=col, zorder=5, edgecolor="white", linewidth=1.2)
        if p is not None:
            ax.plot([1.3 + 3.0 * p, 1.3 + 3.0 * q], [y, y], color=S.BAD, lw=2.2, zorder=4)
        ax.text(4.6, y, res, fontsize=S.FS["note"], va="center", color=GRAY if p is None else S.INK)
    ax.text(6.9, 2.0, "平均\n(0.8 ＋ 0.6) ÷ 2 ＝ 0.7", fontsize=S.FS["label"], va="center", weight="bold")
    ax.scatter([1.4], [0.1], s=120, marker="o", color=A_COL)
    ax.text(1.6, 0.1, "P", fontsize=S.FS["small"], va="center")
    ax.scatter([2.2], [0.1], s=120, marker="s", color=B_COL)
    ax.text(2.4, 0.1, "Q", fontsize=S.FS["small"], va="center")
    ax.text(3.0, 0.1, "（左端 0・右端 1。赤い線が差）　値はすべて図のための架空の値", fontsize=S.FS["small"], va="center", color=GRAY)
    return S.save_png(fig, FIG / "F3-Fig02.png")


def fig03():
    """p から見た q と、q から見た p の適合性は違う（架空の P・Q）"""
    fig = S.figure(1000, 860)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.6))
    # 共通の類似度と、本人ごとの重み・年齢の希望
    ax.text(0.2, 8.25, "2 人に共通の類似度（どちらから見ても同じ）", fontsize=S.FS["label"], weight="bold", va="center")
    ax.text(0.4, 7.7, "興味 Jaccard 0.4　生活スタイル profile 0.7　価値観 profile 0.5", fontsize=S.FS["note"], va="center")
    ax.text(0.2, 7.05, "本人ごとに違うもの：重み（weights）と、年齢の希望（age_range）", fontsize=S.FS["label"], weight="bold", va="center")
    ax.text(0.4, 6.5, "P：28 歳、希望 26〜32 歳、重み 興味 0.4・生活 0.2・価値観 0.2・年齢 0.2", fontsize=S.FS["note"], va="center", color=A_COL)
    ax.text(0.4, 5.95, "Q：35 歳、希望 25〜30 歳、重み 興味 0.1・生活 0.3・価値観 0.5・年齢 0.1", fontsize=S.FS["note"], va="center", color=B_COL)
    cols = [("興味", "#1F77B4"), ("生活", "#2CA02C"), ("価値観", "#9467BD"), ("年齢の適合", "#E66100")]
    rows = [("P → Q", [0.4 * 0.4, 0.2 * 0.7, 0.2 * 0.5, 0.2 * 0.7], "0.54", "年齢の適合 0.7（Q は 35 歳で、P の希望から 3 歳離れる → 1 − 3/10）"),
            ("Q → P", [0.1 * 0.4, 0.3 * 0.7, 0.5 * 0.5, 0.1 * 1.0], "0.60", "年齢の適合 1（P の 28 歳は Q の希望の範囲内）")]
    x0, scale = 1.6, 9.0
    for k, (name, parts, total, note) in enumerate(rows):
        y = 4.55 - k * 2.0
        ax.text(0.2, y, name, fontsize=S.FS["label"], weight="bold", va="center")
        x = x0
        for (cn, cc), v in zip(cols, parts):
            ax.add_patch(Rectangle((x, y - 0.33), v * scale, 0.66, facecolor=cc, edgecolor="white", lw=1.5))
            if v * scale > 0.55:
                ax.text(x + v * scale / 2, y, f"{v:.2f}", ha="center", va="center", fontsize=S.FS["small"], color="white", weight="bold")
            else:      # 細い区間は、棒の上に値を書く
                ax.text(x + v * scale / 2, y + 0.5, f"{v:.2f}", ha="center", va="center", fontsize=S.FS["small"], color=cc, weight="bold")
            x += v * scale
        ax.text(x + 0.15, y, f"＝ {total}", fontsize=S.FS["label"], va="center", weight="bold")
        ax.text(0.4, y - 0.75, note, fontsize=S.FS["small"], va="center", color=GRAY)
    for k, (cn, cc) in enumerate(cols):
        ax.add_patch(Rectangle((0.4 + k * 2.4, 0.35), 0.35, 0.3, facecolor=cc))
        ax.text(0.85 + k * 2.4, 0.5, f"重み × {cn}", fontsize=S.FS["small"], va="center")
    return S.save_png(fig, FIG / "F3-Fig03.png")


def fig04():
    """スコア表から希望順位のリストへ（A 側だけ。架空の X1〜X3・Y1〜Y3）"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.0))
    ax.text(0.2, 8.6, "X から見た Y の適合性（compatibility_score）と、受け入れの条件", fontsize=S.FS["label"], weight="bold", va="center")
    head = ["", "Y1", "Y2", "Y3", "min_score", "acceptable_candidates"]
    xs = [0.2, 1.3, 2.3, 3.3, 4.3, 5.85]
    ws = [1.1, 1.0, 1.0, 1.0, 1.55, 3.95]
    data = [("X1", [0.72, 0.81, 0.40], "0.50", "（なし → Y 全員）", [None, None, "min"]),
            ("X2", [0.65, 0.90, 0.65], "0.30", "Y1・Y3", [None, "hard", None]),
            ("X3", [0.35, 0.42, 0.38], "0.60", "（なし → Y 全員）", ["min", "min", "min"])]
    y = 7.75
    for x, w, h in zip(xs, ws, head):
        ax.add_patch(Rectangle((x, y - 0.3), w, 0.6, facecolor="#E5E7EB", edgecolor="white", lw=1.5))
        ax.text(x + w / 2, y, h, ha="center", va="center", fontsize=S.FS["note"], weight="bold")
    for r, (name, sc, mn, acc, marks) in enumerate(data):
        y = 7.1 - r * 0.7
        cells = [name] + [f"{v:.2f}" for v in sc] + [mn, acc]
        for c, (x, w, t) in enumerate(zip(xs, ws, cells)):
            mark = marks[c - 1] if 1 <= c <= 3 else None
            fc = {"min": "#F3F4F6", "hard": S._alpha(S.BAD, 0.18)}.get(mark, "white")
            ax.add_patch(Rectangle((x, y - 0.3), w, 0.6, facecolor=fc, edgecolor="#D1D5DB", lw=0.8))
            col = GRAY if mark == "min" else (S.BAD if mark == "hard" else S.INK)
            ax.text(x + w / 2, y, t, ha="center", va="center", fontsize=S.FS["note"], color=col, weight="bold" if c == 0 else "normal")
            if mark:
                ax.plot([x + 0.15, x + w - 0.15], [y, y], color=col, lw=1.6)
    ax.add_patch(Rectangle((0.3, 4.95), 0.35, 0.3, facecolor="#F3F4F6", edgecolor="#D1D5DB"))
    ax.text(0.75, 5.1, "min_score 未満（受け入れない）", fontsize=S.FS["small"], va="center")
    ax.add_patch(Rectangle((4.3, 4.95), 0.35, 0.3, facecolor=S._alpha(S.BAD, 0.18), edgecolor="#D1D5DB"))
    ax.text(4.75, 5.1, "Hard constraint（スコアが高くても受け入れない）", fontsize=S.FS["small"], va="center")
    S.arrow(ax, 5.0, 4.7, 5.0, 4.15, color=GRAY, lw=1.6)
    ax.text(0.2, 3.85, "希望順位のリスト prefs_a（受け入れ可能な相手だけを、スコアの高い順に）", fontsize=S.FS["label"], weight="bold", va="center")
    lists = [("X1", ["Y2", "Y1"], ""), ("X2", ["Y1", "Y3"], "同点 0.65 は ID の昇順"), ("X3", [], "受け入れ可能な相手がいない → 空のリスト")]
    for r, (name, lst, note) in enumerate(lists):
        y = 3.05 - r * 1.05
        node(ax, 0.75, y, name, A_COL, s=1100, fs=S.FS["note"])
        ax.text(1.35, y, "→", fontsize=S.FS["label"], va="center")
        for k, b in enumerate(lst):
            node(ax, 2.2 + k * 1.05, y, b, B_COL, s=1100, fs=S.FS["note"])
            ax.text(2.2 + k * 1.05, y - 0.5, f"第 {k + 1} 希望", fontsize=S.FS["small"] - 1, ha="center", va="center", color=GRAY)
        if not lst:
            ax.text(2.0, y, "[ ]", fontsize=S.FS["label"], va="center")
        ax.text(4.6, y, note, fontsize=S.FS["note"], va="center", color=GRAY)
    ax.text(9.8, 0.1, "Y の側の prefs_b も同じように作る。値は図のための架空の値", ha="right", fontsize=S.FS["small"], color=GRAY)
    return S.save_png(fig, FIG / "F3-Fig04.png")


# 図 5 の希望順位（架空）。どちらの側も全員を受け入れる
PA = {"X1": ["Y1", "Y2", "Y3"], "X2": ["Y1", "Y3", "Y2"], "X3": ["Y2", "Y1", "Y3"]}
PB = {"Y1": ["X2", "X1", "X3"], "Y2": ["X1", "X3", "X2"], "Y3": ["X1", "X2", "X3"]}
GREEDY = {"X1": "Y1", "X2": "Y3", "X3": "Y2"}      # 手で求めた：X1 → Y1、X2 は Y1 が使用済みなので Y3、X3 → Y2
STABLE = {"X1": "Y2", "X2": "Y1", "X3": "Y3"}      # 手で求めた（3.3 の手順、提案 6 回）
BLOCK = ("X2", "Y1")                               # Greedy の結果で、X2 も Y1 も今の相手より互いを好む


def fig05():
    """同じ希望順位で、Greedy と受け入れ保留方式の結果が違う（Blocking pair）"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.0))
    ax.text(0.2, 8.6, "希望順位（架空。左ほど好む）", fontsize=S.FS["label"], weight="bold", va="center")
    for k, (a, lst) in enumerate(PA.items()):
        ax.text(0.4, 7.95 - k * 0.5, f"{a}：" + " ＞ ".join(lst), fontsize=S.FS["note"], va="center", color=A_COL)
    for k, (b, lst) in enumerate(PB.items()):
        ax.text(5.2, 7.95 - k * 0.5, f"{b}：" + " ＞ ".join(lst), fontsize=S.FS["note"], va="center", color=B_COL)
    panels = [(0.2, "(a) Greedy（X1 → X2 → X3 の順に決め、変えない）", GREEDY, True),
              (5.15, "(b) 受け入れ保留方式（Gale–Shapley、X が提案）", STABLE, False)]
    for x0, title, m, show_block in panels:
        ax.add_patch(FancyBboxPatch((x0, 0.9), 4.65, 5.55, boxstyle="round,pad=0.03", facecolor="#FAFAFA", edgecolor="#D1D5DB", lw=1.2))
        ax.text(x0 + 2.32, 6.1, title, fontsize=S.FS["small"], ha="center", va="center", weight="bold")
        ya = {a: 5.05 - k * 1.4 for k, a in enumerate(PA)}
        yb = {b: 5.05 - k * 1.4 for k, b in enumerate(PB)}
        xa, xb = x0 + 0.85, x0 + 3.8
        for a, b in m.items():
            ax.plot([xa, xb], [ya[a], yb[b]], color=S.GOOD, lw=3.2, zorder=2)
            ra, rb = PA[a].index(b) + 1, PB[b].index(a) + 1
            ax.text(xa + 0.55, ya[a] + (yb[b] - ya[a]) * 0.55 / 2.95 + 0.22, f"第{ra}", fontsize=S.FS["small"] - 1, color=A_COL, ha="center")
            ax.text(xb - 0.55, yb[b] + (ya[a] - yb[b]) * 0.55 / 2.95 + 0.22, f"第{rb}", fontsize=S.FS["small"] - 1, color=B_COL, ha="center")
        if show_block:
            a, b = BLOCK
            ax.plot([xa, xb], [ya[a], yb[b]], color=S.BAD, lw=2.6, ls=(0, (5, 3)), zorder=3)
        for a in PA:
            node(ax, xa, ya[a], a, A_COL)
        for b in PB:
            node(ax, xb, yb[b], b, B_COL)
        if show_block:
            ax.text(x0 + 2.32, 1.5, "Blocking pair：X2–Y1（1 組）\nX2 は Y3 より Y1 を、Y1 は X1 より X2 を好む", fontsize=S.FS["small"],
                    ha="center", va="center", color=S.BAD, bbox=dict(facecolor="white", edgecolor=S.BAD, boxstyle="round,pad=0.3"))
        else:
            ax.text(x0 + 2.32, 1.5, "Blocking pair：0 組（安定）\nX3 は第 3 希望だが、Y1・Y2 は今の相手の方を好む", fontsize=S.FS["small"],
                    ha="center", va="center", color=S.GOOD, bbox=dict(facecolor="white", edgecolor=S.GOOD, boxstyle="round,pad=0.3"))
    ax.plot([0.4, 0.9], [0.4, 0.4], color=S.GOOD, lw=3.2)
    ax.text(1.0, 0.4, "成立した組（「第n」は相手が自分のリストの何番目か）", fontsize=S.FS["small"], va="center")
    ax.plot([6.6, 7.1], [0.4, 0.4], color=S.BAD, lw=2.6, ls=(0, (5, 3)))
    ax.text(7.2, 0.4, "Blocking pair", fontsize=S.FS["small"], va="center")
    return S.save_png(fig, FIG / "F3-Fig05.png")


TAB01 = """| 指標（`matching_metrics` のキー） | 意味 | 読み方の注意 |
| --- | --- | --- |
| 全体の成立率 `match_rate_all` | 成立した人数 ÷ 全参加者（両側の合計） | 片側の成立率 `match_rate_a`・`match_rate_b` と分母が違う。成立の数だけを成功としない |
| 希望順位の平均 `mean_rank_a`・`mean_rank_b` | 成立した人の相手が、自分のリストの何番目か（1 が第 1 希望）。小さいほど希望に近い | 未成立の人は平均に入らない。`unmatched_a`・`unmatched_b` と合わせて読む。A 側と B 側を分けて比べる（公平性） |
| Blocking pair の数 `blocking_pairs` | 今の組を捨てて組み直したい 2 人の数。0 なら「安定」 | 安定は、作った時点の希望順位についての性質。関係が長続きすることとは別 |
| 平均適合性 `mean_score_a`・`mean_score_b`・`mean_score_gap` | 成立した組の、それぞれから見た適合性の平均と、双方の差 | 適合性は p → q と q → p で違う（2.2）。差が大きい組は一方的な評価 |
| 提案の回数（`stable_matching` の戻り値） | 受け入れ保留方式で提案した回数 | 最大で \\|A\\| × \\|B\\| 回。計算量の目安 |
| 時間 `prefs_ms`・`algo_ms` | 希望順位の作成と、マッチング本体の時間 | 全ペアのスコア計算を含む前者と、後者を分けて比べる |
"""


def main():
    font = S.setup()
    f1, f2, f3, f4, f5 = fig01(), fig02(), fig03(), fig04(), fig05()
    (TOPIC / "figure_sources" / "tables").mkdir(exist_ok=True)
    (TOPIC / "figure_sources" / "tables" / "F3-Tab01.md").write_text(TAB01, encoding="utf-8")
    nbs = {"main": {"source": "F3_matching_recommender_starter.ipynb", "prototype": "F3_matching_recommender_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "f3_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    items = [
        fig("F3-Fig01", f1, anchor_cell_id="cell-002", design_id="F3-Fig01", title="Match Engine と 3 つのサービス、推薦から長期の結果まで",
            alt="共通の Match Engine の 6 つの学生実装の関数から、Life Match・Career Match・Social Connect と、それぞれの成立後のシミュレーションへ進む構成と、推薦・成立・関係の形成・長期的な結果の 4 つの段階",
            kind="概念図・模式図",
            caption="0.2 の構成を図にしたものです。破線の枠が第2・3章で**学生が実装する関数**（全員必須）で、3 つのサービスはこの部品を共通に使います。\n\n"
                    "- 推薦（候補を選ぶ）・マッチングの成立（相互の合意）・関係の形成・長期的な結果は**別の段階**です。\n"
                    "- 成立の数だけでなく、希望順位・安定性・公平性・成立後の生活の条件を分けて評価します（0.3 の RQ）。",
            purpose="課題の全体像（共通の部品・3 つのサービス・評価の段階）を数分でつかむ", review_points=["0.2・0.4 の表・関数の一覧と一致しているか", "特定のサービスや結論を推していないか"]),
        fig("F3-Fig02", f2, anchor_cell_id="cell-016", design_id="F3-Fig04", title="3 つの類似度：集合・ベクトル・0〜1 の値（架空の 2 人）",
            alt="架空の P と Q について、興味の集合の Jaccard 係数が 2 割る 5 で 0.4、2 次元のベクトルの cosine 類似度が 4 割る 5 で 0.8、共通の項目の 1 引く差の平均の profile 類似度が 0.7 になる様子",
            kind="架空データを用いた説明図",
            caption="上の表の 3 つの `method` を、架空の 2 人 P・Q で手で計算した例です。\n\n"
                    "- jaccard は**共通の要素の数 ÷ どちらかにある要素の数**、cosine は**向きの近さ**（大きさは関係しない）、profile は**共通の名前だけ**を使います。\n"
                    "- 割る数が 0 になる場合（両方とも空・ゼロベクトル・共通の名前がない）は 0 です（上の表）。値は図のための架空の値で、下の【動作確認】の例とは別です。",
            purpose="similarity_score の 3 つの定義を、入力の形と結びつけてつかむ", review_points=["2.1 の表の定義と一致しているか", "similarity_score の完成コードになっていないか"]),
        fig("F3-Fig03", f3, anchor_cell_id="cell-019", design_id="（追加）2.2 の非対称な適合性", title="p から見た q と、q から見た p の適合性は違う（架空の P・Q）",
            alt="架空の P と Q に共通の類似度は同じだが、本人ごとの重みと年齢の希望が違うため、P から Q への適合性は 0.54、Q から P への適合性は 0.60 になることを、重み付きの 4 つの項の積み上げ棒で示す図",
            kind="架空データを用いた説明図",
            caption="上の式の 4 つの項（重み × 類似度）を積み上げた棒です。興味・生活・価値観の類似度は 2 人に共通ですが、**重みと年齢の希望は本人ごとに違う**ので、"
                    "P → Q と Q → P の値は一般に一致しません。\n\n"
                    "- 年齢の適合は、範囲内なら 1、範囲から d 歳離れていれば max(0, 1 − d/10) です。\n"
                    "- 値は図のための架空の値です。実験 1 の A1 → B5・B5 → A1 の結果とは別です。",
            purpose="compatibility_score の式と、評価が対称でない理由（RQ3）を図でつかむ", review_points=["2.2 の式と一致しているか", "実験 1 の考察（A1 → B5 と B5 → A1）の答えを示していないか"]),
        fig("F3-Fig04", f4, anchor_cell_id="cell-031", design_id="F3-Fig02・F3-Tab02", title="スコア表から希望順位のリストを作る（架空の X1〜X3）",
            alt="架空の X1 から X3 の、Y1 から Y3 への適合性の表と min_score と acceptable_candidates から、min_score 未満と Hard constraint の相手を除き、スコアの高い順、同点は ID の昇順に並べた希望順位のリストを作る様子",
            kind="架空データを用いた説明図",
            caption="3.1 の `build_preference_lists` の入力と出力の形です。**受け入れ可能な相手だけ**を、適合性の高い順（同点は ID の昇順）に並べます。\n\n"
                    "- X1 の Y3 は `min_score` 未満、X2 の Y2 は `acceptable_candidates` にない（Hard constraint）ので、スコアが高くてもリストに入れません。\n"
                    "- 受け入れ可能な相手がいない人も、空のリストでキーに含めます。値は図のための架空の値で、Tiny の 10 人とは別です。",
            purpose="希望順位のリストの意味と、Hard constraint・min_score・同点の扱いを図でつかむ", review_points=["3.1 の仕様と一致しているか", "cell-040 の【動作確認】の期待値を示していないか"]),
        fig("F3-Fig05", f5, anchor_cell_id="cell-041", design_id="F3-Fig03", title="同じ希望順位でも、Greedy と受け入れ保留方式で結果が違う（架空の 3 × 3）",
            alt="架空の 3 人ずつの希望順位で、Greedy は X1 と Y1、X2 と Y3、X3 と Y2 を組にして X2 と Y1 の Blocking pair が 1 組残り、受け入れ保留方式は X1 と Y2、X2 と Y1、X3 と Y3 を組にして Blocking pair が 0 組になる様子",
            kind="架空データを用いた説明図",
            caption="同じ希望順位（上）から、2 つの方式で全員が成立しました。Greedy は先に決めた組を変えないので、**X2 と Y1 が互いに今の相手より好む**組（Blocking pair）が残ります。"
                    "受け入れ保留方式は、仮に受け入れた相手を後から入れかえるので、Blocking pair が 0 の**安定**な結果になります。\n\n"
                    "- 成立の数が同じでも、安定性は違います。どの指標を重視するかは、下の表と実験 2 で考えます。\n"
                    "- 値は図のための架空の値で、Tiny の 10 人・実験 2 の結果とは別です。",
            purpose="Blocking pair と安定性の意味（RQ2）を、成立率とは別の観点として図でつかむ", review_points=["3.2・3.3 の仕様どおりの結果か（Greedy・受け入れ保留方式）", "実験 2 の考察の答えになりすぎていないか", "手順を 1 ステップずつ示して完成コードの代わりになっていないか"]),
        {"id": "F3-Tab01", "notebook": "main", "type": "table", "anchor_cell_id": "cell-041", "title": "マッチングの評価指標の意味と読み方",
         "markdown_file": "figure_sources/tables/F3-Tab01.md", "kind": "表", "caption": "", "source_license": "",
         "design_id": "F3-Tab01", "purpose": "成立率・希望順位・安定性・公平性・計算量を区別して評価する（RQ2）",
         "review_points": ["matchbench.matching_metrics の定義と一致しているか", "結論（どの方式がよいか）を示していないか"]},
    ]
    p = vlmanifest.write_manifest(TOPIC, "F3", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図表 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it.get('width', '-')}×{it.get('height', '-')}  {it.get('bytes', 0):,} B  {it.get('sha256', '-')[:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
