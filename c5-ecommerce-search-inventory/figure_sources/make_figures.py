"""【教員用】C5 の図（v1.2 Visual Learning Edition 候補、Phase 2.2）を作り、figure_manifest.json を更新する

C1・D3・F1 の正式版と A1 パイロット（教員検証済み）と同じ体裁にする：
- 共通スタイル tools/visual_learning/vlstyle.py（幅 1000 px、DPI 100、文字の階層 FS、IPAex ゴシック、256 色に減色）
- 図の中に題を書かない（題・長い説明は Markdown のキャプション）。縦の構成にして横に広げない。
- 商品は図のための**架空の 6 件**（ID 301〜309）。data/sample_products.csv（Tiny データ）は使わない
  （cell-013 の【予測してから実行】「ID 1013 を探すと何件調べるか」の答えを図で見せないため）。
- 絞り込み・並べ替えの結果は、本文の仕様（5 章の表）どおりに**手で求めた値**を書く。学生の関数・solutions/ は使わない。

設計の出典：teacher_audit/visual_learning_edition/02_visual_content_design.md の C5（6 件）。
採用：C5-Fig01〜Fig03 は設計と同じ。設計の Fig04（注文から在庫の更新まで）と Fig05（異常な入力の分岐）は 1 枚（C5-Fig04）にまとめ、
C5-Fig05 は設計 Fig04 の「複数の索引の同時更新」を第7章の登録の図（ソート済み list への挿入のコストを含む）として作った。
設計 C5-Tab01（列の意味の表）は 2.1（cell-010）に同じ内容の表があるため作らない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 <python> c5-ecommerce-search-inventory/figure_sources/make_figures.py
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
from matplotlib.patches import FancyBboxPatch  # noqa: E402

FIG = TOPIC / "figures"
EDITION = "v1.2 Visual Learning Edition（Phase 2.2 候補。教員の確認待ち・未リリース）"
STUDENT = "#B78B42"
GRAY = "#6B7280"

# 図のための架空の商品（元の順番）。(id, name, category, price, stock)
P = [(305, "Mug", "Kitchen", 800, 4), (301, "Pen", "Stationery", 120, 0), (309, "Cable", "Electronics", 600, 12),
     (303, "Notebook", "Stationery", 350, 20), (307, "Lamp", "Electronics", 2500, 3), (302, "Bowl", "Kitchen", 800, 7)]


def card(ax, x, y, p, w=1.5, h=1.05, hl=None, fs=None):
    pid, name, cat, price, stock = p
    color = {"ok": S.GOOD, "bad": S.BAD, "sel": S.PROCESS}.get(hl, S.INPUT)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03", facecolor=S._alpha(color, 0.18 if hl else 0.10),
                                edgecolor=color, lw=2.2 if hl else 1.2))
    fs = fs or S.FS["small"]
    ax.text(x + w / 2, y + h - 0.25, f"{pid}", ha="center", va="center", fontsize=fs + 1, weight="bold")
    ax.text(x + w / 2, y + h / 2 - 0.08, name, ha="center", va="center", fontsize=fs)
    ax.text(x + w / 2, y + 0.18, f"{price} 円・在庫 {stock}", ha="center", va="center", fontsize=fs - 1, color=GRAY)


def fig01():
    """架空の EC サイトの画面と、各操作が呼ぶ関数"""
    fig = S.figure(1000, 1100)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 11))
    ax.add_patch(FancyBboxPatch((0.25, 4.6), 5.0, 6.15, boxstyle="round,pad=0.05", facecolor="#F8FAFC", edgecolor=GRAY, lw=1.6))
    ax.text(0.5, 10.4, "架空の EC サイトの画面", fontsize=S.FS["label"], weight="bold", va="center")
    parts = [(9.55, "検索欄：商品ID 1013　［検索］"), (8.55, "カテゴリ：Stationery ▼　価格 300〜900 円"),
             (7.55, "並べ替え：価格の安い順 ▼"), (6.55, "商品ページ：在庫 3（残りわずか）"), (5.55, "カート：2 点　［購入する］"),
             (4.95, None)]
    funcs = [("商品ID の検索（第3・4章）", "linear_search_product・\nbinary_search_product・build_product_index"),
             ("カテゴリ・価格帯の絞り込み（第5章）", "filter_by_category・filter_by_price"),
             ("価格順の並べ替え（第5章）", "sort_by_price"),
             ("在庫の表示・低在庫（第6章）", "find_low_stock_products"),
             ("購入・入荷（第6章）", "sell_product・restock_product（選択：sell_cart）")]
    for k, (y, t) in enumerate(parts[:5]):
        ax.add_patch(FancyBboxPatch((0.5, y - 0.38), 4.5, 0.76, boxstyle="round,pad=0.02", facecolor="white", edgecolor=S.INPUT, lw=1.3))
        ax.text(0.7, y, t, fontsize=S.FS["note"], va="center")
        S.box(ax, 5.75, y - 0.43, 4.05, 0.86, f"{funcs[k][0]}\n{funcs[k][1]}", color=STUDENT, ls="--", lw=1.8, fontsize=S.FS["small"] - 1)
        S.arrow(ax, 5.05, y, 5.7, y, color=GRAY, lw=1.4)
    S.box(ax, 0.25, 2.3, 9.55, 1.6, "管理画面（第7章）：商品の登録・削除・情報の更新\ninsert_sorted・remove_sorted・remove_from_list・update_product\n→ 3 つの索引が食い違わないように保つ",
          color=STUDENT, ls="--", lw=1.8, fontsize=S.FS["label"])
    S.box(ax, 0.25, 0.35, 9.55, 1.4, "第8章：商品数・成功率・前処理・更新・検索と更新の比率で、\n3 つの方式の時間を比べる（実験 1〜5）",
          color=S.AI, fontsize=S.FS["label"])
    S.arrow(ax, 5.0, 2.25, 5.0, 1.8)
    ax.text(9.8, 4.2, "破線の枠：学生が実装する関数", ha="right", fontsize=S.FS["note"], color=STUDENT)
    return S.save_png(fig, FIG / "C5-Fig01.png")


def fig02():
    """3 つの方式は、同じ商品の辞書を指す"""
    fig = S.figure(1000, 880)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 8.8))
    order = [p[0] for p in P]
    srt = sorted(order)
    target = 303
    rows = [(7.6, "方式 A：list（元の順番）　products", order, "A"), (5.4, "方式 B：ソート済み list（ID の昇順）　sorted_ids／sorted_products", srt, "B"),
            (3.2, "方式 C：dict（ID → 商品）　by_id", order, "C")]
    cx = 8.35
    for y, t, ids, kind in rows:
        ax.text(0.2, y + 0.85, t, fontsize=S.FS["label"], weight="bold", va="center")
        for i, pid in enumerate(ids):
            x = 0.3 + i * 1.28
            hl = pid == target
            ax.add_patch(FancyBboxPatch((x, y - 0.3), 1.12, 0.66, boxstyle="round,pad=0.02",
                                        facecolor=S._alpha(S.GOOD if hl else S.INPUT, 0.30 if hl else 0.10),
                                        edgecolor=S.GOOD if hl else S.INPUT, lw=2.2 if hl else 1.1))
            lab = f"{pid}→●" if kind == "C" else (f"[{i}] {pid}" if kind == "A" else f"{pid}")
            ax.text(x + 0.56, y + 0.03, lab, ha="center", va="center", fontsize=S.FS["small"])
        i = ids.index(target)
        xm = 0.3 + i * 1.28 + 0.56
        yg = y - 0.62                       # 行の下のすき間を通す
        ax.plot([xm, xm, cx - 0.3], [y - 0.33, yg, yg], color=S.GOOD, lw=1.8)
        S.arrow(ax, cx - 0.32, yg, cx - 0.02, yg, color=S.GOOD, lw=1.8)
    ax.add_patch(FancyBboxPatch((cx, 2.1), 1.5, 5.8, boxstyle="round,pad=0.04", facecolor=S._alpha(S.GOOD, 0.18), edgecolor=S.GOOD, lw=2.2))
    pid, name, cat, price, stock = P[3]
    ax.text(cx + 0.75, 5.0, f"商品の辞書\n\nid 303\n{name}\n{cat}\n{price} 円\n在庫 {stock}", ha="center", va="center", fontsize=S.FS["note"], linespacing=1.5)
    ax.text(0.2, 1.3, "商品の辞書は 1 つだけ。3 つの方式は同じ辞書を指す（コピーしない）", fontsize=S.FS["body"], va="center")
    ax.text(0.2, 0.5, "商品は図のための架空の 6 件（本文の Tiny データとは別）。●：商品の辞書への参照", fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C5-Fig02.png")


def fig03():
    """カテゴリと価格による絞り込み（答えは何件でもよいリスト。順番も仕様で決める）"""
    fig = S.figure(1000, 1080)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10.8))
    ax.text(0.2, 10.4, "元のリスト（6 件、元の順番）", fontsize=S.FS["label"], weight="bold", va="center")
    for i, p in enumerate(P):
        card(ax, 0.2 + i * 1.62, 8.85, p)
    ax.text(0.2, 7.95, "filter_by_category(products, \"Electronics\")　→ 元の順番のまま", fontsize=S.FS["label"], va="center")
    sel = [p for p in P if p[2] == "Electronics"]
    for i, p in enumerate(sel):
        card(ax, 0.2 + i * 1.62, 6.4, p, hl="sel")
    ax.text(3.6, 6.92, "2 件", fontsize=S.FS["label"], va="center", color=S.PROCESS)
    ax.text(0.2, 5.45, "filter_by_price(products, 500, 1000)　→ 価格の安い順、同じ価格なら ID の小さい順", fontsize=S.FS["label"], va="center")
    sel = sorted([p for p in P if 500 <= p[3] <= 1000], key=lambda p: (p[3], p[0]))
    for i, p in enumerate(sel):
        card(ax, 0.2 + i * 1.62, 3.9, p, hl="sel")
    ax.text(5.2, 4.42, "3 件（800 円の 2 件は 302 → 305）", fontsize=S.FS["label"], va="center", color=S.PROCESS)
    ax.text(0.2, 2.95, "filter_by_category(products, \"Toys\")　→ 一致がなければ空のリスト", fontsize=S.FS["label"], va="center")
    S.box(ax, 0.2, 1.75, 1.5, 0.8, "[ ]", color=GRAY, fontsize=S.FS["label"])
    ax.text(0.2, 0.75, "ID の検索（答えは 0 件か 1 件）と違い、条件検索の答えは何件でもよい。\n順番を決めないとテストも比較もできない（5 章の表）",
            fontsize=S.FS["note"], color=GRAY, va="center")
    ax.text(0.2, 0.1, "商品は図のための架空の 6 件。元のリストは変えない（新しいリストを返す）", fontsize=S.FS["small"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C5-Fig03.png")


def fig04():
    """注文から在庫の更新まで（異常な入力の扱いを含む）"""
    fig = S.figure(1000, 1120)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 11.2))
    S.box(ax, 2.4, 10.0, 4.4, 0.9, "注文：商品ID 307 を 2 個", color=S.INPUT, fontsize=S.FS["body"])
    S.arrow(ax, 4.6, 9.95, 4.6, 9.35)
    S.box(ax, 2.4, 8.35, 4.4, 0.95, "① 商品を探す（方式 A・B・C）\nO(N)・O(log N)・平均 O(1)", color=S.PROCESS, fontsize=S.FS["label"])
    S.box(ax, 7.75, 8.45, 2.1, 0.8, "KeyError\n（ない ID）", color=S.BAD, fontsize=S.FS["note"])
    S.arrow(ax, 6.85, 8.85, 7.7, 8.85, color=S.BAD)
    ax.text(7.27, 9.12, "なし", fontsize=S.FS["small"], color=S.BAD, ha="center")
    S.arrow(ax, 4.6, 8.3, 4.6, 7.7)
    S.box(ax, 2.4, 6.7, 4.4, 0.95, "② 数量は正の整数か\n（0・負の数・小数・True は不可）", color=S.PROCESS, fontsize=S.FS["label"])
    S.box(ax, 7.75, 6.8, 2.1, 0.8, "ValueError", color=S.BAD, fontsize=S.FS["note"])
    S.arrow(ax, 6.85, 7.2, 7.7, 7.2, color=S.BAD)
    ax.text(7.27, 7.47, "いいえ", fontsize=S.FS["small"], color=S.BAD, ha="center")
    S.arrow(ax, 4.6, 6.65, 4.6, 6.05)
    S.box(ax, 2.4, 5.05, 4.4, 0.95, "③ 在庫は数量以上か\n（在庫 3 ≥ 2）", color=S.PROCESS, fontsize=S.FS["label"])
    S.box(ax, 7.75, 5.15, 2.1, 0.8, "False\n（通常の結果）", color=S.BAD, fontsize=S.FS["note"])
    S.arrow(ax, 6.85, 5.55, 7.7, 5.55, color=S.BAD)
    ax.text(7.27, 5.82, "いいえ", fontsize=S.FS["small"], color=S.BAD, ha="center")
    S.arrow(ax, 4.6, 5.0, 4.6, 4.4)
    S.box(ax, 2.4, 3.4, 4.4, 0.95, "④ 在庫を書き換える（O(1)）\n在庫 3 → 1、True を返す", color=S.GOOD, fontsize=S.FS["label"])
    ax.text(8.8, 4.45, "どの失敗でも\nデータは変えない", ha="center", fontsize=S.FS["note"], color=S.BAD, weight="bold")
    S.box(ax, 0.3, 1.25, 9.5, 1.55, "商品の辞書は 1 つだけなので、在庫の書き換えは 3 つの方式すべてに反映される\n（在庫・価格・商品名の変更では、索引の更新は要らない：7.1）",
          color=S.AI, fontsize=S.FS["label"])
    ax.text(0.3, 0.55, "確かめる順番（②→③）を守ると、在庫を減らしてから足りないと気づく、という途中までの変更が起こらない（6.2）",
            fontsize=S.FS["note"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C5-Fig04.png")


def fig05():
    """商品の登録：3 つの索引を同時に更新する。ソート済み list への挿入のコスト"""
    fig = S.figure(1000, 1040)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10.4))
    ax.text(0.2, 10.05, "新しい商品 304 を登録する", fontsize=S.FS["heading"], weight="bold", va="center")
    order = [p[0] for p in P]
    srt = sorted(order)
    ax.text(0.2, 9.3, "方式 A：末尾に追加（O(1)）", fontsize=S.FS["label"], va="center")
    for i, pid in enumerate(order + [304]):
        new = pid == 304
        S.box(ax, 0.3 + i * 1.3, 8.15, 1.15, 0.65, f"{pid}", color=S.GOOD if new else S.INPUT, fontsize=S.FS["small"], lw=2.2 if new else 1.1)
    ax.text(0.2, 7.4, "方式 B：正しい位置に挿入（位置は二分探索で O(log N)、ずらすのに O(N)）", fontsize=S.FS["label"], va="center")
    ax.text(0.3, 6.75, "前", fontsize=S.FS["note"], va="center", color=GRAY)
    for i, pid in enumerate(srt):
        S.box(ax, 0.8 + i * 1.3, 6.45, 1.15, 0.6, f"{pid}", color=S.INPUT, fontsize=S.FS["small"])
    after = sorted(srt + [304])
    ax.text(0.3, 5.15, "後", fontsize=S.FS["note"], va="center", color=GRAY)
    for i, pid in enumerate(after):
        new = pid == 304
        moved = pid > 304
        S.box(ax, 0.8 + i * 1.3, 4.85, 1.15, 0.6, f"{pid}", color=S.GOOD if new else (S.PROCESS if moved else S.INPUT),
              fontsize=S.FS["small"], lw=2.2 if (new or moved) else 1.1)
        if moved:
            j = srt.index(pid)
            S.arrow(ax, 0.8 + j * 1.3 + 0.58, 6.4, 0.8 + i * 1.3 + 0.58, 5.5, color=S.PROCESS, lw=1.4)
    ax.text(0.2, 4.2, "茶色：後ろへ 1 つずつずれる要素（304 より大きい ID の数だけ）。sorted_products も同じ位置に挿入する", fontsize=S.FS["note"], va="center", color=S.PROCESS)
    ax.text(0.2, 3.35, "方式 C：キーを追加（平均 O(1)）", fontsize=S.FS["label"], va="center")
    S.box(ax, 0.3, 2.25, 3.2, 0.7, "by_id[304] = 商品", color=S.GOOD, fontsize=S.FS["note"])
    S.box(ax, 4.0, 1.85, 5.8, 1.5, "どれか 1 つでも更新し忘れると、方式によって\n検索の結果が食い違う（ecdata.store_problems で確かめる）", color=S.BAD, fontsize=S.FS["note"], fill_alpha=0.08)
    ax.text(0.2, 0.8, "「位置を探すコスト」と「実際に挿入するコスト」は別（7.2）。\n二分探索が O(log N) でも、ソート済み list の挿入は O(N)",
            fontsize=S.FS["note"], va="center")
    ax.text(0.2, 0.1, "ID は図のための架空の値", fontsize=S.FS["small"], color=GRAY, va="center")
    return S.save_png(fig, FIG / "C5-Fig05.png")


def main():
    font = S.setup()
    f1, f2, f3, f4, f5 = fig01(), fig02(), fig03(), fig04(), fig05()
    nbs = {"main": {"source": "C5_ec_search_inventory_starter.ipynb", "prototype": "C5_ec_search_inventory_starter.ipynb",
                    "build": {"command": ["scripts/build_notebook.py", "--output", "{out}"], "generator_key": "c5_generator",
                              "cell_edition": "1.2-visual-learning-phase2-2"}}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, info, **kw: dict({"id": i, "notebook": "main", "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],  # noqa: E731
                                      "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen,
                                      "data_files": [], "source_license": ""}, **kw)
    items = [
        fig("C5-Fig01", f1, anchor_cell_id="cell-002", design_id="C5-Fig01", title="EC サイトの画面と、各操作が呼ぶ関数（架空）",
            alt="架空の EC サイトの画面の部品（検索欄・カテゴリと価格・並べ替え・在庫の表示・カート）と、それぞれが呼ぶ学生実装の関数、管理画面と第8章の実験の流れ",
            kind="概念図・模式図",
            caption="架空の EC サイトの画面の部品と、その裏で呼ばれる関数の対応です。破線の枠が**学生が実装する関数**（必須 14 ＋ 選択）です。\n\n"
                    "- 画面の 1 回の操作の裏で、商品ID の検索・絞り込み・在庫の更新が何度も行われます。\n"
                    "- 第8章では、3 つの方式（list・ソート済み list・dict）の時間を、条件を変えて比べます。",
            purpose="課題の全体像（どの関数が EC サイトのどの操作に当たるか）を数分でつかむ", review_points=["0.3 の表・関数の一覧と一致しているか"]),
        fig("C5-Fig02", f2, anchor_cell_id="cell-016", design_id="C5-Fig02", title="3 つの方式は、同じ商品の辞書を指す",
            alt="架空の 6 商品を、元の順番の list、ID の昇順のソート済み list、ID から商品への dict の 3 つの方式で持ち、どれも同じ商品 303 の辞書を指す図",
            kind="架空データを用いた説明図",
            caption="上の表の 3 つの方式で、同じ 6 商品を持った様子です。方式 B は ID の昇順に並べ直し、方式 C は ID から商品を直接引けます。"
                    "どの方式も、商品 303 の**同じ辞書**（緑）を指しています（コピーではない）。\n\n"
                    "- 商品は図のための**架空の 6 件**です（本文の Tiny データとは別）。\n"
                    "- 方式ごとにコピーを作ったらどうなるかは、下の考察課題で考えます。",
            purpose="list・ソート済み list・dict の違いと「同じ辞書を共有する」約束を図でつかむ", review_points=["考察課題の答えになりすぎていないか", "Tiny データの予測（cell-013）の答えを示していないか"]),
        fig("C5-Fig03", f3, anchor_cell_id="cell-038", design_id="C5-Fig03", title="カテゴリと価格による絞り込み（架空の 6 商品）",
            alt="架空の 6 商品から、カテゴリ Electronics で 2 件を元の順番で、価格 500〜1000 円で 3 件を価格と ID の順に、存在しないカテゴリで空のリストを得る様子",
            kind="架空データを用いた説明図",
            caption="条件検索の答えは**何件でもよいリスト**です。カテゴリの絞り込みは**元の順番のまま**、価格帯の絞り込みは**価格の安い順、同じ価格なら ID の小さい順**です（上の表）。\n\n"
                    "- 800 円の 2 件（302・305）は、ID の小さい 302 が先です。\n"
                    "- 一致がなければ空のリスト `[]` を返します。元のリストは変えません。",
            purpose="答えが複数になる検索と、結果の順番を仕様で決める意味を図でつかむ", review_points=["5 章の表の順番の規則と一致しているか"]),
        fig("C5-Fig04", f4, anchor_cell_id="cell-060", design_id="C5-Fig04・C5-Fig05", title="注文から在庫の更新まで（異常な入力の扱いを含む）",
            alt="注文を受けて、商品を探す、数量が正の整数か調べる、在庫が足りるか調べる、在庫を書き換える、の流れ図。ない ID は KeyError、数量の誤りは ValueError、在庫不足は False で、どれもデータを変えない",
            kind="概念図・模式図",
            caption="在庫の更新は「**探す**」＋「**書き換える**」です（6.1）。失敗のしかたによって、`KeyError`・`ValueError`・`False` を返し分けます（6.2 の表）。\n\n"
                    "- **どの失敗でもデータは変えません**。在庫を減らしてから足りないと気づく、という順番にしないことが大切です。\n"
                    "- 在庫の書き換えは、商品の辞書が 1 つだけなので、3 つの方式すべてに反映されます。",
            purpose="restock_product・sell_product と 7.3 の関数の分担、異常な入力の扱いを図でつかむ", review_points=["6.2 の表と一致しているか", "KeyError が 7.3 の関数の扱いであることが誤解されないか"]),
        fig("C5-Fig05", f5, anchor_cell_id="cell-076", design_id="C5-Fig04（複数の索引の同時更新）", title="商品の登録：3 つの索引を同時に更新する",
            alt="新しい商品 304 を登録するとき、方式 A は末尾に追加、方式 B は正しい位置に挿入して後ろの要素が 1 つずつずれ、方式 C はキーを追加する様子",
            kind="概念図・模式図",
            caption="商品を登録するときは、**3 つの索引をすべて**更新します（7.1 の表）。方式 B では、挿入する位置は二分探索で O(log N) で見つかりますが、"
                    "その後ろの要素（茶色）を 1 つずつずらすので、挿入そのものは **O(N)** です（7.2）。\n\n"
                    "- どれか 1 つでも更新し忘れると、方式によって検索の結果が食い違います。\n- ID は図のための架空の値です。",
            purpose="insert_sorted のコストと、索引の整合を保つ意味を図でつかむ", review_points=["insert_sorted の完成コードになっていないか"]),
    ]
    p = vlmanifest.write_manifest(TOPIC, "C5", nbs, items)
    m = json.loads(p.read_text(encoding="utf-8"))
    m["edition"] = EDITION
    vlmanifest.save_manifest(TOPIC, m)
    print(f"フォント {font}：図 {len(items)} 件 → {p.relative_to(REPO)}")
    for it in items:
        print(f"  {it['id']}  {it['width']}×{it['height']}  {it['bytes']:,} B  {it['sha256'][:12]}  → {it['anchor_cell_id']}")


if __name__ == "__main__":
    main()
