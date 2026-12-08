"""【教員用】C4 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- ハッシュ値は**架空の短縮表記**（"3f9a…" など。実際の SHA-256 を計算した値ではない）。data/ のチェーン、学生の関数・solutions/ は使わない。
- 実験 C・D の結果（【予測してから実行】・考察課題の対象）は図で答えを示さない。改ざんの図は実験 B（hash を計算し直さない場合）だけで、実験の後（5.3）に置く。
- 難易度の図は、本文 6.1 の理論（1 回の確率 16⁻ᵈ、平均の試行回数 16ᵈ）だけから描く。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の C4（8 件）。
採用 7 件：C4-Fig01〜Fig07（設計と同じ ID。Fig01 は設計の「中央集権型と分散型」に課題の流れを加えた）。
設計 C4-Tab01（フィールドの表）は第2章 2.3（cell-018）に同じ内容の表があるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> c4-blockchain-algorithms/figure_sources/make_figures.py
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
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"
GRAY = "#6B7280"
MONO = "monospace"

# 架空の短縮ハッシュ（実際の計算値ではない）
H = {0: "00a7…", 1: "3f9a…", 2: "c41e…", 3: "7b20…", 4: "e85d…"}
H2_CHANGED = "91f3…"     # ブロック 2 の内容を変えた後に計算し直した値（架空）


def fig01():
    """中央集権型と分散型の台帳、この課題で作るもの"""
    fig = S.figure(1000, 1240)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 12.4))
    ax.text(0.1, 12.05, "(a) 中央集権型の台帳", fontsize=S.FS["heading"], weight="bold", va="center")
    ax.text(5.1, 12.05, "(b) 分散型の台帳（共有）", fontsize=S.FS["heading"], weight="bold", va="center")
    S.box(ax, 1.4, 9.75, 2.2, 1.0, "サーバー\n台帳 1 つ", color=S.PROCESS, fontsize=S.FS["label"])
    for k, (x, y) in enumerate([(0.2, 8.3), (1.9, 8.0), (3.6, 8.3)]):
        ax.add_patch(Circle((x + 0.55, y + 0.3), 0.33, facecolor="white", edgecolor=S.INPUT, lw=1.6))
        ax.text(x + 0.55, y + 0.3, "利用者", ha="center", va="center", fontsize=S.FS["small"])
        S.arrow(ax, x + 0.55, y + 0.65, 2.5, 9.7, color=GRAY, lw=1.4)
    ax.text(2.5, 7.45, "管理者を信頼する必要がある", ha="center", fontsize=S.FS["note"], color=GRAY)
    import math
    cx, cy = 7.5, 9.35
    pts = [(cx + 1.6 * math.cos(math.pi / 2 + 2 * math.pi * k / 5), cy + 1.25 * math.sin(math.pi / 2 + 2 * math.pi * k / 5)) for k in range(5)]
    for i in range(5):
        for j in range(i + 1, 5):
            ax.plot([pts[i][0], pts[j][0]], [pts[i][1], pts[j][1]], color=S.MUTED, lw=1.2, zorder=1)
    for x, y in pts:
        ax.add_patch(FancyBboxPatch((x - 0.48, y - 0.3), 0.96, 0.6, boxstyle="round,pad=0.04", facecolor="#E8F1FB", edgecolor=S.INPUT, lw=1.4, zorder=2))
        ax.text(x, y, "台帳", ha="center", va="center", fontsize=S.FS["small"], zorder=3)
    ax.text(7.5, 7.45, "同じ台帳を多くのノードが持ち、比べられる", ha="center", fontsize=S.FS["note"], color=GRAY)
    ax.plot([0.1, 9.9], [7.0, 7.0], color=S.MUTED, lw=1)
    ax.text(0.1, 6.6, "この課題で作るもの（1 台の PC の中のチェーン。分散・合意は発展課題）", fontsize=S.FS["heading"], weight="bold", va="center")
    steps = [("第2〜3章　ハッシュ関数・ブロック", "calculate_block_hash・create_genesis_block・create_block", True),
             ("第4〜5章　チェーンの検証と改ざん検出", "append_block・validate_block・validate_chain・find_invalid_blocks・rehash_from", True),
             ("第6章　Proof of Work", "meets_difficulty・mine_block・validate_pow_chain", True),
             ("第7〜9章　Merkle Tree・Benchmark・独自開発", "merkle_root、計算量の比較、チームの研究", False)]
    y = 6.15
    for k, (t1, t2, stu) in enumerate(steps):
        y -= 1.45
        S.box(ax, 0.2, y, 9.6, 1.2, f"{t1}\n{t2}", color=STUDENT if stu else S.AI, ls="--" if stu else "-", lw=2.2 if stu else 1.6, fontsize=S.FS["label"])
        if k:
            S.arrow(ax, 5.0, y + 1.45, 5.0, y + 1.22)
    ax.text(9.8, 0.12, "破線の枠：学生が実装する関数（必須 12）", ha="right", fontsize=S.FS["note"], color=STUDENT)
    return S.save_png(fig, FIG / "C4-Fig01.png")


FIELDS = [("index", "int", "チェーンの中の位置（Genesis は 0）"), ("timestamp", "str", "作った時刻（文字列）"),
          ("transactions", "list", "取引の辞書のリスト"), ("previous_hash", "str", "直前のブロックの hash"),
          ("nonce", "int", "PoW で変える数（Level 1 は 0）"), ("difficulty", "int", "PoW の難易度（Level 1 は 0）")]


def fig02():
    """ブロックの内部構造：6 つのフィールドから hash を計算する"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.0))
    ax.add_patch(FancyBboxPatch((0.3, 1.6), 6.2, 7.1, boxstyle="round,pad=0.06", facecolor="#F8FAFC", edgecolor=S.INPUT, lw=2))
    ax.text(0.55, 8.35, "ブロック（辞書）", fontsize=S.FS["heading"], weight="bold", va="center")
    for k, (f, t, m) in enumerate(FIELDS):
        y = 7.45 - k * 0.92
        ax.add_patch(FancyBboxPatch((0.6, y - 0.32), 5.6, 0.68, boxstyle="round,pad=0.02", facecolor=S._alpha(S.INPUT, 0.15), edgecolor=S.INPUT, lw=1.2))
        ax.text(0.8, y + 0.02, f, fontsize=S.FS["label"], family=MONO, va="center")
        ax.text(2.85, y + 0.02, t, fontsize=S.FS["note"], color=GRAY, va="center")
        ax.text(3.45, y + 0.02, m, fontsize=S.FS["note"], va="center")
    y = 7.45 - 6 * 0.92
    ax.add_patch(FancyBboxPatch((0.6, y - 0.32), 5.6, 0.68, boxstyle="round,pad=0.02", facecolor=S._alpha(S.GOOD, 0.25), edgecolor=S.GOOD, lw=2))
    ax.text(0.8, y + 0.02, "hash", fontsize=S.FS["label"], family=MONO, va="center")
    ax.text(2.85, y + 0.02, "str", fontsize=S.FS["note"], color=GRAY, va="center")
    ax.text(3.45, y + 0.02, "このブロックのハッシュ値（64 文字）", fontsize=S.FS["note"], va="center")
    ax.plot([6.35, 6.6, 6.6, 6.35], [7.8, 7.8, 2.85, 2.85], color=S.PROCESS, lw=2)
    S.box(ax, 6.95, 5.35, 2.85, 1.55, "6 つのフィールド\n→ canonical_json\n→ SHA-256", color=S.PROCESS, fontsize=S.FS["label"])
    S.arrow(ax, 6.6, 5.3, 6.6, 5.3)
    S.arrow(ax, 8.35, 5.3, 6.3, 2.75 - 0.95, color=S.GOOD, lw=2.2, rad=-0.2)
    ax.text(7.0, 3.15, "計算した値を\nhash に入れる", fontsize=S.FS["label"], color=S.GOOD)
    ax.text(0.3, 0.75, "hash 自身はハッシュの計算に含めない（本文 2.3）。中身が 1 文字でも変わると hash はまったく別の値になる", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C4-Fig02.png")


def _block(ax, x, y, idx, prev, h, w=2.05, hh=1.75, bad=False, note=None, prev_bad=False):
    ax.add_patch(FancyBboxPatch((x, y), w, hh, boxstyle="round,pad=0.05", facecolor="#FCE4E4" if bad else "#E8F1FB",
                                edgecolor=S.BAD if bad else S.INPUT, lw=2.6 if bad else 1.5, ls="--" if bad else "-"))
    ax.text(x + w / 2, y + hh - 0.32, f"ブロック {idx}" if idx else "Genesis", ha="center", fontsize=S.FS["label"], weight="bold")
    ax.text(x + 0.12, y + 0.85, f"prev: {prev}", fontsize=S.FS["note"], family=MONO, color=S.BAD if prev_bad else S.INK)
    ax.text(x + 0.12, y + 0.32, f"hash: {h}", fontsize=S.FS["note"], family=MONO, color=S.GOOD)


def fig03():
    """previous_hash によるブロックの連結（Genesis から 4 ブロック。2 段で折り返す）"""
    fig = S.figure(1000, 760)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 7.6))
    pos = [(0.3, 4.7), (3.85, 4.7), (7.4, 4.7), (3.85, 1.6), (7.4, 1.6)]
    for i, (x, y) in enumerate(pos):
        _block(ax, x, y, i, "0000…" if i == 0 else H[i - 1], H[i])
    for i in range(4):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if y1 == y2:
            S.arrow(ax, x1 + 2.12, y1 + 0.42, x2 - 0.05, y2 + 0.95, color=S.GOOD, lw=2)
        else:
            S.arrow(ax, x1 + 1.0, y1 - 0.08, x2 + 0.15, y2 + 0.98, color=S.GOOD, lw=2, rad=0.25)
    ax.text(0.3, 7.15, "前のブロックの hash（緑）が、次のブロックの previous_hash（prev）に入る", fontsize=S.FS["body"], va="center")
    ax.text(0.3, 1.0, "ハッシュ値は架空の\n短縮表記（先頭 4 文字）", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C4-Fig03.png")


def fig04():
    """1 ブロックの改ざん（実験 B の形：hash を計算し直さない）"""
    fig = S.figure(1000, 820)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.2))
    ax.text(0.2, 7.85, "ブロック 2 の取引の金額を 30 → 999 に変える（hash はそのまま）", fontsize=S.FS["body"], weight="bold", va="center")
    for i, x in enumerate([0.3, 3.6, 6.9]):
        idx = i + 1
        _block(ax, x, 4.6, idx, H[idx - 1], H[idx], w=2.9, bad=(idx == 2))
        if i < 2:
            S.arrow(ax, x + 2.97, 5.05, x + 3.25, 5.55, color=S.GOOD, lw=2)
    ax.text(5.05, 4.3, "取引：amount 30 → 999", ha="center", fontsize=S.FS["label"], color=S.BAD)
    S.box(ax, 0.3, 1.55, 9.4, 2.15, "", color=S.BAD, fill_alpha=0.06)
    ax.text(0.55, 3.25, "ブロック 2 の hash を計算し直すと：", fontsize=S.FS["body"], va="center")
    ax.text(0.85, 2.55, f"保存された hash = {H[2]}", fontsize=S.FS["body"], va="center")
    ax.text(0.85, 1.95, f"計算し直した値 = {H2_CHANGED}", fontsize=S.FS["body"], va="center", color=S.BAD)
    ax.text(6.3, 2.25, "→ 一致しない\n（validate_block が False）", fontsize=S.FS["body"], va="center", color=S.BAD)
    ax.text(0.2, 0.75, "改ざんした人が hash も計算し直す実験 C・D との違いは、5.3 の表と考察課題で考える", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C4-Fig04.png")


def fig05():
    """検出と改ざん耐性の違い"""
    fig = S.figure(1000, 900)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 9.0))
    rows = [("ハッシュチェーンの内部の検証", "中身の変更があれば検出できる（ハッシュの不一致）", S.INPUT),
            ("ただし、後続まで計算し直されると", "内部の検証だけでは分からない（実験 D）", S.BAD),
            ("Proof of Work（第6章）", "計算し直すのに大きな計算量が必要になる（耐性。ゼロではない）", S.PROCESS),
            ("外部の記録・多くの台帳との比較", "信頼できる記録と比べれば見つけられる（実験 F・発展課題）", S.GOOD)]
    y = 8.6
    for k, (t1, t2, c) in enumerate(rows):
        y -= 1.95
        S.box(ax, 0.3, y, 9.4, 1.55, f"{t1}\n{t2}", color=c, fontsize=S.FS["body"])
        if k:
            S.arrow(ax, 5.0, y + 1.95, 5.0, y + 1.6)
    ax.text(0.3, 0.4, "「検出できる」と「改ざんしにくい（耐性）」は別のこと（5.3 の表）", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C4-Fig05.png")


def fig06():
    """難易度 d と平均の試行回数 16^d（理論値）"""
    fig = S.figure(1000, 700)
    ax = fig.add_axes((0.13, 0.15, 0.82, 0.78))
    ds = list(range(0, 7))
    ax.plot(ds, [16 ** d for d in ds], "o--", color=S.PROCESS, lw=2.6, markersize=8, label="平均の試行回数 16ᵈ（理論）")
    ax.set_yscale("log")
    ax.set_xticks(ds)
    ax.set_xlabel("難易度 d（hash の先頭に並ぶ 0 の数）", fontsize=S.FS["label"])
    ax.set_ylabel("試行回数（対数の目盛）", fontsize=S.FS["label"])
    ax.tick_params(labelsize=S.FS["note"])
    ax.grid(alpha=0.3)
    for d in (1, 3, 5):
        ax.annotate(f"{16 ** d:,}", (d, 16 ** d), textcoords="offset points", xytext=(12, -6), ha="left", va="top", fontsize=S.FS["note"])
    ax.axvspan(-0.3, 3.3, color=S._alpha(S.GOOD, 0.12))
    ax.text(1.5, 3e7, "自動の実験（d = 0〜3）", ha="center", fontsize=S.FS["note"], color=S.GOOD)
    ax.text(4.9, 3e7, "d ≥ 5 は理論の計算で考える", ha="center", fontsize=S.FS["note"], color=GRAY)
    ax.set_xlim(-0.3, 6.3)
    ax.set_ylim(0.4, 2e8)
    ax.legend(loc="lower right", fontsize=S.FS["note"])
    return S.save_png(fig, FIG / "C4-Fig06.png")


def fig07():
    """Merkle Tree（8 件）と、取引 C の包含証明に必要な兄弟ノード"""
    fig = S.figure(1000, 820)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.2))
    leaves = list("ABCDEFGH")
    target = 2   # 取引 C
    xs0 = [0.75 + i * 1.21 for i in range(8)]
    levels = [xs0]
    while len(levels[-1]) > 1:
        prev = levels[-1]
        levels.append([(prev[2 * i] + prev[2 * i + 1]) / 2 for i in range(len(prev) // 2)])
    ys = [2.2, 3.9, 5.6, 7.1]
    path, idx = [], target
    for lv in range(3):
        path.append((lv, idx))
        idx //= 2
    siblings = [(lv, i ^ 1) for lv, i in path]
    names = [[f"H{c}" for c in leaves], ["HAB", "HCD", "HEF", "HGH"], ["HABCD", "HEFGH"], ["Root"]]
    for lv, xs in enumerate(levels):
        for i, x in enumerate(xs):
            if lv < 3:
                S.arrow(ax, x, ys[lv] + 0.32, levels[lv + 1][i // 2], ys[lv + 1] - 0.34, color=S.MUTED, lw=1.3)
            on_path = (lv, i) in path or lv == 3
            sib = (lv, i) in siblings
            fc = S._alpha(S.PROCESS, 0.45) if sib else (S._alpha(S.GOOD, 0.35) if on_path else "white")
            ec = S.PROCESS if sib else (S.GOOD if on_path else GRAY)
            w = 1.05 if lv == 0 else 1.5
            ax.add_patch(FancyBboxPatch((x - w / 2, ys[lv] - 0.3), w, 0.6, boxstyle="round,pad=0.03", facecolor=fc, edgecolor=ec, lw=2.4 if (sib or on_path) else 1.2))
            ax.text(x, ys[lv], names[lv][i], ha="center", va="center", fontsize=S.FS["small"] if lv else S.FS["note"])
    for i, (x, c) in enumerate(zip(xs0, leaves)):
        ax.text(x, 1.25, f"取引 {c}", ha="center", fontsize=S.FS["note"], color=S.BAD if i == target else S.INK, weight="bold" if i == target else "normal")
        S.arrow(ax, x, 1.5, x, 1.88, color=S.MUTED, lw=1.2)
    ax.text(0.2, 0.45, "取引 C が Root の木に含まれることを示すには、茶色の兄弟 3 個（HD・HAB・HEFGH）だけでよい：log₂8 = 3", fontsize=S.FS["note"], va="center")
    return S.save_png(fig, FIG / "C4-Fig07.png")


def main():
    font = S.setup()
    f1, f2, f3, f4, f5, f6, f7 = fig01(), fig02(), fig03(), fig04(), fig05(), fig06(), fig07()
    nbs = {"main": {"source": "C4_blockchain_starter.ipynb", "prototype": "C4_blockchain_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "c4_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    items = [
        fig("C4-Fig01", f1, anchor_cell_id="cell-002", design_id="C4-Fig01", title="中央集権型と分散型の台帳、この課題で作るもの",
            alt="上に、1 台のサーバーが台帳を持つ中央集権型と、5 つのノードが同じ台帳を持つ分散型の模式図。下に、第2〜9章で学生が実装する関数の流れ",
            kind="概念図・模式図",
            caption="(a)(b) は台帳の持ち方の**模式図**です。中央集権型では管理者を信頼する必要があり、分散型では多くのノードが同じ台帳を持って比べます。"
                    "下は、この課題で作るもの（1 台の PC の中のチェーン）の流れです。破線の枠が**学生が実装する関数**（必須 12）です。\n\n"
                    "- この課題は暗号資産ではなく、**データの整合性を確かめるデータ構造**としてのブロックチェーンを扱います。\n"
                    "- 複数の台帳の合意（分散型の合意）は、この教材の範囲外（発展課題）です。",
            purpose="課題の位置づけと全体の流れを数分でつかむ", review_points=["0.3 の Level の表と関数の一覧が一致しているか", "分散型が課題の範囲だと誤解されないか"]),
        fig("C4-Fig02", f2, anchor_cell_id="cell-018", design_id="C4-Fig02", title="ブロックの内部構造：6 つのフィールドから hash を計算する",
            alt="ブロックの辞書の 7 つのフィールド（index・timestamp・transactions・previous_hash・nonce・difficulty・hash）と、hash 以外の 6 つから canonical_json と SHA-256 で hash を計算する流れ",
            kind="概念図・模式図",
            caption="上の表の 7 つのフィールドのうち、**`hash` 以外の 6 つ**を `canonical_json` にして SHA-256 を計算し、その値を `hash` に入れます。\n\n"
                    "- `hash` 自身は計算に含めません。\n- 6 つのどれかが少しでも変わると、計算し直した値はまったく別になります（第2章の実験）。",
            purpose="calculate_block_hash の入力と出力を、実装の前に図でつかむ", review_points=["2.3 の表・3.1 の仕様と一致しているか"]),
        fig("C4-Fig03", f3, anchor_cell_id="cell-036", design_id="C4-Fig03", title="previous_hash によるブロックの連結（架空の短縮ハッシュ）",
            alt="Genesis とブロック 1〜4 の 5 つのブロックを 2 段に並べ、前のブロックの hash が次のブロックの previous_hash に入ることを緑の矢印で示した図",
            kind="架空データを用いた説明図",
            caption="各ブロックの `previous_hash`（prev）に、直前のブロックの `hash`（緑）が入ることで、ブロックが鎖のようにつながります。"
                    "Genesis の prev は `\"0\"` × 64 です。\n\n"
                    "- ハッシュ値は**架空の短縮表記**です（実際の値は 64 文字。検証にはいつも完全な値を使います）。\n"
                    "- `validate_chain` は、各ブロックの検証と、このつながり（位置 i の prev ＝ 位置 i − 1 の hash）を調べます（4.3）。",
            purpose="append_block・validate_chain の条件を図でつかむ", review_points=["data/ のチェーンの値と誤解されないか（架空の値であることが明確か）"]),
        fig("C4-Fig04", f4, anchor_cell_id="cell-062", design_id="C4-Fig04", title="1 ブロックの改ざんとハッシュの不一致（実験 B の形）",
            alt="ブロック 1〜3 のうち、ブロック 2 の取引の金額を変え hash をそのままにすると、計算し直した値が保存された hash と一致しなくなる様子。架空の短縮ハッシュ",
            kind="架空データを用いた説明図",
            caption="ブロック 2 の取引の金額だけを変え、`hash` はそのままにした場合（5.2 の**実験 B** の形）です。"
                    "ブロック 2 の `hash` を計算し直すと、保存されている値と一致しなくなるので、`validate_block` が False になります。\n\n"
                    "- ハッシュ値は架空の短縮表記です。\n"
                    "- 5.2 の実験の結果を振り返るための図です（実験の前の予測の答えにならないよう、実験の後に置いています）。\n"
                    "- 改ざんした人が `hash` も計算し直した実験 C・D との違いは、下の表と考察課題で考えます（この図には示していません）。",
            purpose="改ざん検出の基本（保存された値と計算し直した値の比較）を実験の後に振り返る", review_points=["実験 C・D の考察の答えを示していないか", "予測の前に答えを見せていないか（実験の後に置く）"]),
        fig("C4-Fig05", f5, anchor_cell_id="cell-063", design_id="C4-Fig05", title="検出と改ざん耐性の違い",
            alt="上から、ハッシュチェーンの内部の検証で変更を検出できる、後続まで計算し直されると内部の検証だけでは分からない、PoW で計算し直しに大きな計算量が必要、外部の記録と比べれば見つけられる、の 4 段",
            kind="概念図・模式図",
            caption="第5章の実験の結果（5.3 の表）と、第6章の Proof of Work の位置づけです。**検出できること**と**改ざんしにくいこと（耐性）**は別のことです。\n\n"
                    "- PoW は計算し直しのコストを大きくしますが、ゼロにはしません。\n- 外部の記録・多くの台帳との比較は、実験 F と発展課題で扱います。",
            purpose="PoW を学ぶ理由（耐性）を、検出と区別して理解する", review_points=["5.3 の表と一致しているか", "PoW で改ざんが不可能になると誤解されないか"]),
        fig("C4-Fig06", f6, anchor_cell_id="cell-064", design_id="C4-Fig06", title="難易度と平均の試行回数の理論的な関係（16ᵈ）",
            alt="横軸が難易度 d（0〜6）、縦軸が対数の目盛の試行回数で、理論の平均の試行回数 16 の d 乗が直線に並ぶ図。d = 0〜3 が自動の実験の範囲",
            kind="理論的な関係を示す図",
            caption="6.1 の理論（1 回の計算で条件を満たす確率 16⁻ᵈ）から求めた**平均の試行回数 16ᵈ**です（実測ではありません）。縦軸は対数の目盛なので、16 倍ずつの増加が直線に見えます。\n\n"
                    "- 難易度が 1 上がると、平均の試行回数は 16 倍になります。実際の回数は確率的にばらつきます。\n"
                    "- この Notebook の自動の実験は d = 0〜3 です（緑の範囲）。第6章の【実験】の結果（`estimated_expected`）と比べます。",
            purpose="難易度と計算量の関係を、実験の前に理論で知る", review_points=["理論値であることが明確か", "実験の答え（実測の回数）を示していないか"]),
        fig("C4-Fig07", f7, anchor_cell_id="cell-087", design_id="C4-Fig07", title="Merkle Tree（8 件）と包含証明に必要な兄弟ノード",
            alt="8 件の取引 A〜H の葉から Root までの Merkle Tree。取引 C から Root までの経路を緑、証明に必要な兄弟ノード 3 個（HD・HAB・HEFGH）を茶色で示した図",
            kind="概念図・模式図",
            caption="取引 A〜H（8 件）の Merkle Tree です。取引 C が Root の木に含まれることを確かめるには、C の葉から Root までの経路（緑）を計算するために、"
                    "**各段の兄弟ノード（茶色）3 個**だけがあればよく、全取引は要りません（log₂8 = 3）。\n\n"
                    "- 上の表の「包含証明の検証：1 + log₂N 回」の意味です。\n"
                    "- 左右の順番に意味があります（7.1）。Proof は「信頼できる Root の木に含まれる」ことだけを示し、取引の内容の正しさは示しません。",
            purpose="Merkle Proof が O(log N) で済む理由を図で理解する", review_points=["選択課題（Proof の生成・検証）の答えになりすぎていないか"]),
    ]
    p = vlmanifest.write_manifest(TOPIC, "C4", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
