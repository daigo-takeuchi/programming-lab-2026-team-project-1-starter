"""【教員用】F1 の図表（v1.3 Visual Learning Edition、Phase 1 試作）を作り、figure_manifest.json を更新する

- 概念図・説明図は架空の値だけを使う（教材の Mini・Tiny の値や、学生実装課題の答えは使わない）。
- 特定の進路・家族の形・住宅の選び方を「よい」と示さない。順位は基準によって変わることを示す。
- 実データの図（F1-RFig02）は、配布済みの CSV の価格と床面積をそのまま描くだけ（回帰・予測はしない）。
  床面積の意味が種類で違う（中古マンション等＝専有面積、土地と建物＝延床面積）ので、種類ごとに分けて描く。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 c1-web-attack-detection/.venv/bin/python f1-career-income-optimization/figure_sources/make_figures.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.dont_write_bytecode = True

import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

FIG = TOPIC / "figures"


# Phase 1.5（可読性の改訂）：幅 1000 px・縦の構成・文字 13〜20 pt（S.FS）。図の題は Markdown の見出しに置き、画像には入れない。
# 長い注記はキャプション（manifest の caption の「補足」）に移した（意味は変えない。MOVED_TEXT に記録）。
FS = S.FS
MOVED_TEXT = {}


def fig01():
    """人生の時間軸と 4 つのテーマ（概念図）"""
    fig = S.figure(1000, 760)
    ax = fig.add_axes((0.25, 0.14, 0.72, 0.84))
    rows = [("F-1A\nキャリア・教育投資", 18, 65, S.INPUT, "進学・就職・転職と所得の推移、教育費の回収"),
            ("F-1B\n家族・子育て・介護", 25, 65, S.GOOD, "世帯の所得と、1 人ごとの時間（週 168 時間）の配分"),
            ("F-1C\n住宅・居住", 25, 80, S.PROCESS, "予算・通勤の条件で探す、賃貸と購入の長期の支出"),
            ("F-1D\n世代間の資源", 45, 80, S.AI, "親から子への資金の移転と、親子の資産の推移")]
    for i, (name, a0, a1, col, desc) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y - 0.12, a1 - a0, left=a0, height=0.42, color=col, alpha=0.22, edgecolor=col, lw=2.0)
        ax.text(15.5, y + 0.30, desc, va="center", fontsize=FS["label"] - 1, color=S.INK)   # 説明は帯の上（帯の中に詰め込まない）
    ax.set_yticks([len(rows) - 1 - i - 0.05 for i in range(len(rows))], [r[0] for r in rows], fontsize=FS["label"])
    ax.set_xlim(15, 85)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="x", labelsize=FS["note"])
    ax.set_xlabel("年齢（目安）", fontsize=FS["label"])
    ax.grid(axis="x", color=S.GRID)
    ax.set_axisbelow(True)
    MOVED_TEXT["F1-Fig01"] = ["4 つのテーマと人生の時間軸（どの出来事も、あるかどうか・順番・時期は人によって違う）",
                              "横軸の年齢は目安。範囲は各章のモデルの例で、人によって違う。",
                              "どのテーマも、1 年ずつ状態（所得・資産・時間）を更新するシミュレーションが基本。特定の進路・家族の形・住まい方をすすめる図ではない。"]
    return S.save_png(fig, FIG / "F1-Fig01.png")


def fig02():
    """1 年ずつ状態を更新する（架空の値）"""
    years = list(range(0, 11))
    change = [0, 30, 30, 30, -120, 35, 35, 35, 35, 40, 40]   # 4 年目に大きな支出（架空）
    state = []
    s = 100
    for t in years:
        s = s + change[t] if t else s
        state.append(s)
    fig = S.figure(1000, 1080)
    ax = S.blank_axes(fig, rect=(0.0, 0.52, 1.0, 0.48), xlim=(0, 10), ylim=(0, 5.18))
    ax.text(0.15, 5.05, "シミュレーションの基本形（3.2）", fontsize=FS["label"], weight="bold", va="top")
    S.box(ax, 2.0, 3.65, 6.0, 0.8, "状態（例：資産）＝ 初期値", color=S.INPUT, fontsize=FS["body"])
    S.box(ax, 2.0, 1.75, 6.0, 1.35, "for 年 in 1, 2, ..., T:\n  状態 ＝ 前の年の状態 ＋ その年の変化\n  記録する", color=S.PROCESS,
          fontsize=FS["body"] - 1, ha="left")
    S.box(ax, 2.0, 0.4, 6.0, 0.8, "記録した T 年分のリスト", color=S.GOOD, fontsize=FS["body"])
    S.arrow(ax, 5.0, 3.65, 5.0, 3.12, lw=2.2)
    S.arrow(ax, 5.0, 1.75, 5.0, 1.22, lw=2.2)
    ax.annotate("", xy=(8.0, 2.75), xytext=(8.0, 2.1), arrowprops=dict(arrowstyle="-|>", color=S.PROCESS, lw=2,
                connectionstyle="arc3,rad=-1.4", mutation_scale=16))
    ax.text(8.75, 2.42, "T 回\nくり返す", fontsize=FS["note"], color=S.PROCESS, va="center", ha="left")
    ax.text(5.0, 0.12, "S 個のシナリオを T 年ずつ計算すると O(S × T)", fontsize=FS["note"], color="#4B5563", ha="center", va="center")
    g = fig.add_axes((0.11, 0.09, 0.86, 0.35))
    g.bar(years[1:], change[1:], color=[S.BAD if c < 0 else S.INPUT for c in change[1:]], alpha=0.4, width=0.6, label="その年の変化（棒）")
    g.plot(years, state, "-o", color=S.GOOD, lw=3.0, ms=8, label="状態（線）")
    for t in (0, 3, 4):
        g.annotate(f"{state[t]}", (t, state[t]), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=FS["note"],
                   weight="bold")
    g.axhline(0, color="#9CA3AF", lw=1)
    g.set_xlabel("年（経過年数）", fontsize=FS["label"])
    g.set_ylabel("金額（架空の単位）", fontsize=FS["label"])
    g.set_xticks(years)
    g.tick_params(labelsize=FS["note"])
    g.set_ylim(min(change) - 20, max(state) + 45)
    g.legend(loc="upper left", fontsize=FS["note"])
    g.grid(axis="y", color=S.GRID)
    g.set_axisbelow(True)
    fig.text(0.02, 0.485, "架空の例：初期値 100、毎年の変化を足していく（4 年目に大きな支出）", fontsize=FS["label"], weight="bold", va="top")
    MOVED_TEXT["F1-Fig02"] = ["値は説明のための架空の例。各テーマの関数は、自分で書く（この図は答えではない）。"]
    return S.save_png(fig, FIG / "F1-Fig02.png")


def fig03():
    """候補 × 複数の基準：基準によって順位が変わる（架空の値）"""
    cands = ["候補 P", "候補 Q", "候補 R", "候補 S", "候補 T"]
    crit = [("手取りの合計\n（大きいほど）", [9.0, 7.5, 8.2, 6.1, 8.8], True),
            ("教育費などの\n初期費用\n（小さいほど）", [3.0, 0, 1.8, 0, 2.6], False),
            ("費用の回収年齢\n（若いほど）", [38, 0, 31, 0, 44], False)]
    fig = S.figure(1000, 640)
    for k, (name, vals, desc) in enumerate(crit):
        ax = fig.add_axes((0.155 + k * 0.33, 0.20, 0.15, 0.56))
        if k == 2:
            # 回収年齢：初期費用 0 の候補は計算しない（グラフから外す）
            show = [(c, v) for c, v in zip(cands, vals) if v > 0]
        else:
            show = list(zip(cands, vals))
        show.sort(key=lambda cv: -cv[1] if desc else cv[1])
        names = [c for c, _ in show]
        v = [x for _, x in show]
        ax.barh(range(len(show)), v, color=[S.INPUT] * len(show), alpha=0.85, height=0.7)
        for i, x in enumerate(v):
            ax.text(x, i, f" {x:g}", va="center", fontsize=FS["note"])
            ax.text(-0.04, i, f"{i + 1} 位", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=FS["small"], color="#6B7280")
        ax.set_yticks(range(len(show)), [f"{n}" for n in names], fontsize=FS["note"])
        ax.tick_params(axis="y", pad=44, length=0)
        ax.invert_yaxis()
        ax.set_ylim(4.5, -0.5)
        fig.text(0.02 + k * 0.33, 0.97, name, fontsize=FS["label"], weight="bold", va="top", linespacing=1.3)
        ax.set_xlim(0, max(v) * 1.35)
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
    fig.text(0.68, 0.16, "回収年齢は、初期費用 0 の\n候補（Q・S）では計算しない\n（比べる相手の候補と比べる）", fontsize=FS["note"], color="#4B5563",
             va="top", linespacing=1.4)
    MOVED_TEXT["F1-Fig03"] = ["同じ候補でも、基準を変えると順位が変わる（架空の値。STEP 4 の比較の考え方）",
                              "どの基準を重く見るかは、人や目的によって違う。1 つの順位で「最もよい人生」を決めるものではない。単位は架空（例：千万円・歳）。"]
    return S.save_png(fig, FIG / "F1-Fig03.png")


def rfig01():
    """公開統計 → モデルの入力（実データと仮定を区別する概念図）"""
    fig = S.figure(1000, 1080)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10.8))
    # 凡例（箱の種類）
    S.box(ax, 0.1, 10.05, 0.5, 0.4, "", color=S.INPUT); ax.text(0.7, 10.25, "公開統計（実データ・平均値）", fontsize=FS["note"], va="center")
    S.box(ax, 5.1, 10.05, 0.5, 0.4, "", color=S.PROCESS, ls="--"); ax.text(5.7, 10.25, "変換・推定（チームの仮定）", fontsize=FS["note"], va="center")
    S.box(ax, 0.1, 9.45, 0.5, 0.4, "", color=S.GOOD); ax.text(0.7, 9.65, "モデルの入力 → 自分たちの関数", fontsize=FS["note"], va="center")
    rows = [("F-1A", "賃金構造基本統計調査（2025）\n年齢階級別の平均（横断）", "年額 ＝ 月額 × 12 ＋ 賞与\n初任給と一定の成長率を推定", "キャリアの辞書\n→ summarize_careers など"),
            ("F-1B", "社会生活基本調査（2021）\n家計調査（2025）", "分／日 × 7 ÷ 60 ＝ 時間／週\n夫・妻の平均を足す（近似）", "勤務・分担の組合せ\n→ find_feasible_plans など"),
            ("F-1C", "地価公示・不動産取引価格（2025）\n住宅・土地統計調査（2023）", "購入価格・家賃の仮定\n住宅ローン金利はシナリオの値", "住宅候補のリスト\n→ sort_by_price など"),
            ("F-1D", "全国家計構造調査（2024）\n子供の学習費調査（2023）", "別々の世帯の平均を\n「仮想の親子」として組み合わせる", "移転のシナリオ\n→ find_feasible_transfers など")]
    for i, (th, a, b, c) in enumerate(rows):
        x = 0.1 + (i % 2) * 5.0
        top = 8.95 - (i // 2) * 4.5
        ax.text(x, top, th, fontsize=FS["label"], weight="bold", va="top")
        bh, gap = 1.0, 0.32
        ys = [top - 0.45 - bh - k * (bh + gap) for k in range(3)]
        S.box(ax, x, ys[0], 4.75, bh, a, color=S.INPUT, fontsize=FS["small"] + 1)
        S.box(ax, x, ys[1], 4.75, bh, b, color=S.PROCESS, fontsize=FS["small"] + 1, ls="--")
        S.box(ax, x, ys[2], 4.75, bh, c, color=S.GOOD, fontsize=FS["small"] + 1)
        S.arrow(ax, x + 2.37, ys[0], x + 2.37, ys[1] + bh, lw=2)
        S.arrow(ax, x + 2.37, ys[1], x + 2.37, ys[2] + bh, lw=2)
    MOVED_TEXT["F1-RFig01"] = ["公開統計からモデルの入力へ：どこまでが実データで、どこからが仮定か",
                               "実線の箱 ＝ 公開されている値（平均値。特定の人・家族ではない）　破線の箱 ＝ チームが置く仮定（結果はこの仮定で変わる）"]
    return S.save_png(fig, FIG / "F1-RFig01.png")


def rfig02(rows):
    """不動産取引価格：床面積と価格（実データ、種類ごと）"""
    fig = S.figure(1000, 1100)
    kinds = [("condo", "中古マンション等（床面積＝専有面積）"), ("house_with_land", "土地と建物（床面積＝延床面積、価格は土地を含む）")]
    info = {}
    for k, (code, title) in enumerate(kinds):
        ax = fig.add_axes((0.13, 0.575 - k * 0.49, 0.83, 0.36))
        q = [r for r in rows if r["property_type_code"] == code]
        normal = [r for r in q if r["price_outlier"] == "0"]
        out = [r for r in q if r["price_outlier"] == "1"]
        ax.scatter([float(r["floor_area"]) for r in normal], [float(r["price"]) for r in normal], s=16, color=S.INPUT, alpha=0.35, lw=0,
                   label=f"取引 {len(normal):,} 件")
        ax.scatter([float(r["floor_area"]) for r in out], [float(r["price"]) for r in out], s=70, marker="x", color=S.BAD, lw=2.2,
                   label=f"price_outlier = 1（{len(out)} 件、削除していない）")
        ax.set_xscale("log"); ax.set_yscale("log")
        plain = FuncFormatter(lambda v, _: f"{v:,.0f}" if v >= 1 else f"{v:g}")
        ax.xaxis.set_major_formatter(plain); ax.yaxis.set_major_formatter(plain)
        ax.xaxis.set_minor_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}" if str(int(v))[0] in "25" and v >= 1 else ""))
        ax.tick_params(which="both", labelsize=FS["note"])
        ax.set_xlabel("床面積（㎡、対数目盛）", fontsize=FS["label"])
        ax.set_ylabel("取引価格\n（万円、対数目盛）", fontsize=FS["label"])
        fig.text(0.02, 0.975 - k * 0.49, f"({'ab'[k]}) {title}", fontsize=FS["label"], weight="bold", va="top")
        ax.grid(color=S.GRID, which="major")
        ax.legend(loc="upper left", fontsize=FS["note"], markerscale=1.2, frameon=True, facecolor="white", edgecolor="#D1D5DB", framealpha=0.95)
        info[code] = {"n": len(q), "outliers": len(out)}
    MOVED_TEXT["F1-RFig02"] = ["不動産取引価格（1 都 3 県、2025 年第3〜4四半期、Small 2,000 件）：床面積と取引価格",
                               "過去に実際に取引された価格（現在の売出価格・将来の予測ではない）。床面積の意味が種類で違うので、2 つを混ぜて比べない。"
                               "点の広がりは地域・駅からの距離・築年などの違いを含む。個々の物件の価格を予測する図ではない。"]
    return S.save_png(fig, FIG / "F1-RFig02.png"), info


def main():
    font = S.setup()
    with open(TOPIC / "data" / "f1c" / "housing_prices_small.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 2000
    f1, f2, f3 = fig01(), fig02(), fig03()
    r1 = rfig01()
    r2, info = rfig02(rows)
    nbs = {"main": {"source": "F1_life_planning_starter.ipynb", "prototype": "figure_prototypes/F1_life_planning_starter.ipynb"},
           "ext": {"source": "F1_real_data_extension.ipynb", "prototype": "figure_prototypes/F1_real_data_extension.ipynb"}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, nb, inf, **kw: dict({"id": i, "notebook": nb, "type": "figure", "file": f"figures/{inf['file']}", "sha256": inf["sha256"],
                                         "bytes": inf["bytes"], "width": inf["width"], "height": inf["height"], "generator": gen}, **kw)
    items = [
        fig("F1-Fig01", "main", f1, anchor_cell_id="cell-001", title="4 つのテーマと人生の時間軸",
            alt="横軸が年齢の帯グラフ。F-1A キャリア、F-1B 家族、F-1C 住宅、F-1D 世代間の資源の 4 本の帯と説明",
            kind="概念図・模式図", data_files=[], source_license="",
            caption="4 つのテーマが、人生のどの時期の、どんな意思決定を扱うかの目安です。年齢の範囲は各章のモデルの例で、"
                    "出来事があるかどうか・順番・時期は人によって違います。特定の進路・家族の形・住まい方をすすめる図ではありません。",
            purpose="テーマを選ぶ前に全体を見渡す", review_points=["年齢の範囲の目安が各章のモデルと矛盾しないか", "特定の生き方を標準とする印象を与えないか"]),
        {"id": "F1-Tab01", "notebook": "main", "type": "table", "anchor_cell_id": "cell-002", "title": "4 つのテーマの入力・計算・出力・比べる指標",
         "markdown_file": "figure_sources/tables/F1-Tab01.md", "kind": "表", "caption": "", "source_license": "",
         "purpose": "テーマごとの違いを 1 つの表で比べる", "review_points": ["各章の関数名・データ名と一致しているか", "答えを示していないか"]},
        fig("F1-Fig02", "main", f2, anchor_cell_id="cell-016", title="1 年ずつ状態を更新する（架空の例）",
            alt="左にシミュレーションの基本形の流れ図、右に毎年の変化の棒と状態の折れ線（初期値 100、4 年目に大きな支出）",
            kind="架空データを用いた説明図", data_files=[], source_license="",
            caption="3.2 の「状態 ＝ 前の年の状態 ＋ その年の変化」を、架空の値で図にしました。大きな支出の年に状態が下がり、"
                    "その後また増えていく様子が分かります。値は説明のための例で、各テーマの関数の答えではありません。",
            purpose="for 文による年次の更新を、コードを書く前にイメージする", review_points=["単位が架空であることが明確か", "3.2 の「完成した関数は用意していない」と矛盾しないか"]),
        fig("F1-Fig03", "main", f3, anchor_cell_id="cell-066", title="同じ候補でも、基準を変えると順位が変わる（架空の値）",
            alt="5 つの架空の候補を、手取りの合計・初期費用・回収年齢の 3 つの基準で並べた 3 つの横棒グラフ。順位が基準ごとに違う",
            kind="架空データを用いた説明図", data_files=[], source_license="",
            caption="STEP 4 の「探す・並べる・回収年齢を見つける」の考え方を、架空の 5 つの候補で示しました。基準を変えると順位が入れ替わります。"
                    "どの基準を重く見るかは人や目的によって違い、1 つの順位で最もよい進路を決めるものではありません。",
            purpose="ソートと比較の意味、多基準であることを理解する", review_points=["回収年齢の扱い（費用なしの候補）が課題7の仕様と矛盾しないか", "特定の進路を推す印象がないか"]),
        fig("F1-RFig01", "ext", r1, anchor_cell_id="ext-001", title="公開統計からモデルの入力へ：実データと仮定の区別",
            alt="F-1A〜F-1D の 4 行。公開統計（実線の箱）→ 変換・推定（破線の箱、仮定）→ モデルの入力と自分たちの関数（実線の箱）",
            kind="概念図・模式図", data_files=[], source_license="",
            caption="各節で、公開統計の値（平均値）がどのような変換・推定（チームの仮定）を経て、自分たちの関数の入力になるかの対応です。"
                    "破線の箱は仮定で、結果はこの仮定によって変わります。",
            purpose="実データと仮定を区別して考える", review_points=["各節の変換の説明が本文と一致しているか"]),
        fig("F1-RFig02", "ext", r2, anchor_cell_id="ext-026", title="不動産取引価格：床面積と取引価格（実データ、種類ごと）",
            alt="2 つの散布図（対数目盛）。左が中古マンション等、右が土地と建物。外れ値の印の取引は赤の×",
            kind="既存の実データから生成した図", data_files=["data/f1c/housing_prices_small.csv"],
            source_license="国土交通省 不動産情報ライブラリ（不動産取引価格情報）を加工して作成（公共データ利用規約 第1.0版）",
            caption="`data/f1c/housing_prices_small.csv`（2,000 件）の床面積と取引価格をそのまま描きました（両軸とも対数目盛）。"
                    "床面積の意味が種類で違うため、2 つに分けています。赤の×は `price_outlier = 1` の取引で、削除していません。"
                    "過去の取引の価格で、現在の売出価格や将来の予測ではありません。",
            purpose="データの広がり・単位・外れ値を、探索や比較の前に見る", review_points=["種類を分けた理由が伝わるか", "価格の予測と誤解させないか"],
            computed=info),
        {"id": "F1-RTab01", "notebook": "ext", "type": "table", "anchor_cell_id": "ext-042", "title": "データの出典・年・対象・単位と、実データか仮定か",
         "markdown_file": "figure_sources/tables/F1-RTab01.md", "kind": "表", "caption": "", "source_license": "",
         "purpose": "レポートで出典と仮定を区別して書く", "review_points": ["data_dictionary.md・dataset_sources.md と一致しているか"]},
    ]
    import vl_phase15
    vl_phase15.apply_moved_text(items, MOVED_TEXT)
    p = vlmanifest.write_manifest(TOPIC, "F1", nbs, items)
    vl_phase15.mark_edition(p)
    print("font:", font)
    for it in items:
        print(it["id"], it.get("bytes", ""), it.get("width", ""), it.get("height", ""), it.get("computed", ""))
    print("manifest:", p.relative_to(REPO))


if __name__ == "__main__":
    main()
