"""【教員用】C1 の図表（v1.3 Visual Learning Edition、Phase 1 試作 → Phase 1.5 可読性の改訂）を作り、figure_manifest.json を更新する

- 概念図・説明図は、架空の小さな例だけを使う（IP アドレスは文書用の範囲 RFC 5737：192.0.2.x・198.51.100.x・203.0.113.x）。
  教材の Mini・Tiny データの値や、学生実装課題の答えは使わない。
- 実データの図（C1-RFig02）は、配布済みの CSV の label 列を数えるだけ（送信元・URL ごとの分析はしない）。
- 検出の結果は「攻撃」ではなく「調べる必要がある候補」と書く。unknown は「確認されていない」で、正常でも異常でもない。

実行（starter リポジトリの直下で）:
    PYTHONDONTWRITEBYTECODE=1 c1-web-attack-detection/.venv/bin/python c1-web-attack-detection/figure_sources/make_figures.py
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REPO = TOPIC.parent
sys.path.insert(0, str(REPO / "tools" / "visual_learning"))
sys.dont_write_bytecode = True

import vlmanifest  # noqa: E402
import vlstyle as S  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

FIG = TOPIC / "figures"


# Phase 1.5（可読性の改訂）：幅 1000 px・縦の構成・文字 13〜20 pt（S.FS）。図の題は Markdown の見出しに置き、画像には入れない。
# 長い注記はキャプション（manifest の caption の「補足」）に移した（意味は変えない。MOVED_TEXT に記録）。
FS = S.FS
MOVED_TEXT = {}


def fig01():
    """監視プログラムの全体像（概念図）"""
    fig = S.figure(1000, 1000)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 10.0))
    ax.text(5.0, 9.85, "保存済みの記録（ログ・CSV）だけを使う（オフライン）", ha="center", va="top", fontsize=FS["note"], color="#4B5563")
    logs = [("通信の記録", "C-1A"), ("ログインの\n記録", "C-1B"), ("Web の\nアクセス", "C-1C"), ("ファイルの\n状態", "C-1D"), ("送信量の\n記録", "C-1E")]
    for k, (name, th) in enumerate(logs):
        x = 0.15 + k * 1.96
        S.box(ax, x, 7.75, 1.78, 1.55, f"{name}\n（{th}）", color=S.INPUT, fontsize=FS["label"])
        S.arrow(ax, x + 0.89, 7.75, 1.58, 6.92, color="#9CA3AF", lw=1.6)
    ax.text(1.57, 5.42, "STEP 1〜3（Level 1）", ha="center", fontsize=FS["note"], color="#6B7280", va="top")
    S.box(ax, 0.15, 5.55, 2.85, 1.35, "① 読み込む\nCSV → リスト", color=S.PROCESS, fontsize=FS["body"])
    S.box(ax, 3.55, 5.55, 2.85, 1.35, "② 数える・比べる\n辞書・集合", color=S.PROCESS, fontsize=FS["body"])
    S.box(ax, 6.95, 5.55, 2.9, 1.35, "③ 閾値で判定\n数 ≥ 閾値？", color=S.PROCESS, fontsize=FS["body"])
    for x1, x2 in ((3.0, 3.55), (6.4, 6.95)):
        S.arrow(ax, x1, 6.22, x2, 6.22, lw=2.4)
    ax.text(4.97, 5.42, "STEP 4 で改良（Level 2）", ha="center", va="top", fontsize=FS["note"], color="#6B7280")
    S.arrow(ax, 8.4, 5.55, 8.4, 4.62, lw=2.4)
    S.box(ax, 6.55, 3.3, 3.3, 1.3, "調べる必要が\nある候補", color=S.BAD, fontsize=FS["heading"], weight="bold", lw=2.4)
    ax.text(0.15, 4.45, "候補は「攻撃と確定したもの」ではない。\n人が記録を確かめて判断するための手がかり。",
            fontsize=FS["label"], va="top", color=S.BAD, linespacing=1.5, bbox=dict(fc="white", ec=S.BAD, pad=8, lw=1.2))
    S.arrow(ax, 8.2, 3.3, 8.2, 2.38, color=S.GOOD, lw=2.0)
    S.box(ax, 3.9, 0.9, 5.95, 1.45, "④ 評価：候補と正解ラベル（label）を比べる\nTP・FP・FN・TN、Precision・Recall（3.8）",
          color=S.GOOD, fontsize=FS["label"], ls="--")
    ax.text(0.15, 2.2, "label（正解）は評価だけに使う。\n①〜③の入力には使わない", fontsize=FS["label"], color=S.GOOD, va="top", linespacing=1.45)
    ax.annotate("", xy=(3.9, 1.3), xytext=(0.15, 1.3),
                arrowprops=dict(arrowstyle="-|>", color=S.GOOD, lw=2.0, ls="--", mutation_scale=18))
    return S.save_png(fig, FIG / "C1-Fig01.png")


def fig02():
    """ログの行 → 送信元ごとの回数 → 閾値（架空の例）"""
    rows = [("10:00:01", "192.0.2.10"), ("10:00:02", "192.0.2.25"), ("10:00:02", "203.0.113.7"), ("10:00:03", "203.0.113.7"),
            ("10:00:03", "192.0.2.10"), ("10:00:04", "203.0.113.7"), ("10:00:05", "203.0.113.7"), ("10:00:05", "198.51.100.4"),
            ("10:00:06", "203.0.113.7"), ("10:00:07", "203.0.113.7")]
    counts = Counter(r[1] for r in rows)
    order = sorted(counts, key=lambda k: (-counts[k], k))
    TH = 5
    fig = S.figure(1000, 1120)
    # (a) ログ（左上）
    a = fig.add_axes((0.02, 0.50, 0.44, 0.46)); a.axis("off"); a.set_xlim(0, 1); a.set_ylim(0, 1)
    a.text(0.0, 1.0, "(a) 記録（1 行 = 1 件の通信）", fontsize=FS["label"], weight="bold", va="top")
    a.text(0.03, 0.89, "timestamp  src_ip", family=S.MONO, fontsize=FS["note"], va="top", color="#6B7280")
    for k, (t, ip) in enumerate(rows):
        hi = ip == order[0]
        a.text(0.03, 0.82 - k * 0.073, f"{t}  {ip}", family=S.MONO, fontsize=FS["label"], va="top", color=S.BAD if hi else S.INK)
    a.text(0.03, 0.03, "（架空の例。アドレスは説明用の範囲）", fontsize=FS["note"], color="#6B7280")
    fig.text(0.475, 0.75, "→", fontsize=30, ha="center", va="center", color="#6B7280")
    # (b) 辞書（右上）
    b = fig.add_axes((0.52, 0.50, 0.46, 0.46)); b.axis("off"); b.set_xlim(0, 1); b.set_ylim(0, 1)
    b.text(0.0, 1.0, "(b) 送信元ごとに数える（辞書）", fontsize=FS["label"], weight="bold", va="top")
    txt = "counts = {\n" + "".join(f'  "{k}": {counts[k]},\n' for k in order) + "}"
    b.text(0.03, 0.88, txt, family=S.MONO, fontsize=FS["label"], va="top", linespacing=1.55, bbox=dict(fc="#F8FAFC", ec="#CBD5E1", pad=9))
    b.text(0.03, 0.30, "1 行ずつ見て、送信元の\nキーの値を 1 増やす。\nlabel 列は使わない。", fontsize=FS["label"], va="top", linespacing=1.5)
    fig.text(0.5, 0.475, "↓", fontsize=30, ha="center", va="center", color="#6B7280")
    # (c) 棒グラフと閾値（下）
    c = fig.add_axes((0.25, 0.10, 0.62, 0.29))
    vals = [counts[k] for k in order]
    over = [v >= TH for v in vals]
    c.barh(range(len(order)), vals, color=[S.BAD if o else S.INPUT for o in over], edgecolor=[S.BAD if o else S.INPUT for o in over], height=0.7)
    for i, (v, o) in enumerate(zip(vals, over)):
        c.text(v + 0.12, i, f"{v}" + ("　← 候補" if o else ""), va="center", fontsize=FS["label"], color=S.BAD if o else S.INK,
               weight="bold" if o else "normal")
    c.axvline(TH, color=S.PROCESS, ls="--", lw=2.4)
    c.text(TH, -0.62, f"閾値 = {TH}", color=S.PROCESS, fontsize=FS["label"], ha="center", va="bottom", weight="bold", bbox=dict(fc="white", ec="none", pad=1))
    c.set_yticks(range(len(order)), order, family=S.MONO, fontsize=FS["note"])
    c.invert_yaxis()
    c.set_ylim(len(order) - 0.5, -0.95)
    c.set_xlim(0, max(vals) + 3.4)
    c.set_xlabel("通信の回数", fontsize=FS["label"])
    c.tick_params(axis="x", labelsize=FS["note"])
    fig.text(0.02, 0.425, "(c) 閾値以上を「候補」にする", fontsize=FS["label"], weight="bold", va="top")
    fig.text(0.25, 0.015, "閾値の値は例。どの値がよいかは、データと評価で決める。", fontsize=FS["note"], color="#4B5563")
    return S.save_png(fig, FIG / "C1-Fig02.png")


def fig03():
    """混同行列と Precision・Recall（架空の数）"""
    TP, FP, FN, TN = 3, 2, 1, 14
    fig = S.figure(1000, 820)
    ax = S.blank_axes(fig, rect=(0.0, 0.30, 1.0, 0.70), xlim=(0, 10), ylim=(0, 5.74))
    ax.text(5.6, 5.55, "検出プログラムの判定", ha="center", va="top", fontsize=FS["body"], weight="bold")
    ax.text(3.65, 4.85, "候補にした", ha="center", va="top", fontsize=FS["body"])
    ax.text(7.55, 4.85, "候補にしなかった", ha="center", va="top", fontsize=FS["body"])
    ax.text(0.85, 3.2, "正解：\n異常", ha="center", va="center", fontsize=FS["body"], weight="bold")
    ax.text(0.85, 1.05, "正解：\n正常", ha="center", va="center", fontsize=FS["body"], weight="bold")
    cells = [(1.75, 2.2, "TP", "正しく検出", TP, S.GOOD, "-"), (5.65, 2.2, "FN", "見逃し（検出漏れ）", FN, S.BAD, "--"),
             (1.75, 0.05, "FP", "誤検出", FP, S.BAD, "--"), (5.65, 0.05, "TN", "正しく正常", TN, S.MUTED, "-")]
    for x, y, k, jp, n, col, ls in cells:
        S.box(ax, x, y, 3.8, 1.95, "", color=col, fill_alpha=0.10, ls=ls, lw=2.2)
        ax.text(x + 1.9, y + 1.35, f"{k}　{n}", ha="center", va="center", fontsize=22, weight="bold", color=S.INK)
        ax.text(x + 1.9, y + 0.55, jp, ha="center", va="center", fontsize=FS["body"])
    p, rc = TP / (TP + FP), TP / (TP + FN)
    r = fig.add_axes((0.04, 0.0, 0.92, 0.29)); r.axis("off"); r.set_xlim(0, 1); r.set_ylim(0, 1)
    r.text(0.0, 0.97, "Precision（適合率）", fontsize=FS["heading"], weight="bold", va="top")
    r.text(0.0, 0.74, f"= TP ÷ (TP + FP)\n= {TP} ÷ {TP + FP} = {p:.2f}\n候補のうち、本当に\n異常だった割合", fontsize=FS["body"], va="top", linespacing=1.45)
    r.text(0.52, 0.97, "Recall（再現率）", fontsize=FS["heading"], weight="bold", va="top")
    r.text(0.52, 0.74, f"= TP ÷ (TP + FN)\n= {TP} ÷ {TP + FN} = {rc:.2f}\n異常のうち、候補に\nできた割合", fontsize=FS["body"], va="top", linespacing=1.45)
    MOVED_TEXT["C1-Fig03"] = ["検出結果と正解の 4 つの組み合わせ（架空の例：対象 20）",
                              "閾値を下げると、ふつう Recall は上がり、FP（誤検出）も増えて Precision は下がる。"
                              f"Accuracy = (TP + TN) ÷ 全体 = {(TP + TN) / 20:.2f} は、正常が多いと何も検出しなくても高くなるので、それだけで評価しない。",
                              "数は説明のための架空の例。評価には 3.8 の evaluate_detection を使う。"]
    return S.save_png(fig, FIG / "C1-Fig03.png")


def rfig01(counts):
    """リアルデータの流れ（概念図。件数は配布 CSV を数えた値）"""
    fig = S.figure(1000, 1180)
    ax = S.blank_axes(fig, xlim=(0, 10), ylim=(0, 11.8))
    cols = [(0.1, "CTU-13 Scenario 11\n大学の実際の通信 ＋ 管理された\n環境で感染させたボット\n（2011 年、約 16 分、CC BY）",
             "・IP アドレスを番号に置換\n  （host-00123）\n・送信元単位・時間帯で抽出",
             [("c1a/network_flows_small.csv", "network_flows_small"), ("c1a/network_flows_extended.csv", "network_flows_extended"),
              ("c1a/network_flows_window.csv", "network_flows_window"), ("c1e/data_transfer_small.csv", "data_transfer_small")],
             "4 章 C-1A　5 章 C-1E\n3 章 時間窓　7 章 規模"),
            (5.1, "NASA-HTTP\nWeb サーバーのアクセスログ\n（1995 年 7 月 13 日）",
             "・接続元を削除\n・URL の ? 以降を削除\n・時間帯で抽出",
             [("c1c/web_access_log_small.csv", "web_access_log_small"), ("c1c/web_access_log_extended.csv", "web_access_log_extended")],
             "6 章 C-1C\n7 章 規模")]
    stage = lambda x, y, t: ax.text(x, y, t, fontsize=FS["note"], color="#4B5563", weight="bold", va="bottom")
    for x, src, proc, files, use in cols:
        w = 4.8
        stage(x, 11.25, "元のデータ（公開）")
        S.box(ax, x, 9.25, w, 1.95, src, color=S.INPUT, fontsize=FS["label"] - 1)
        S.arrow(ax, x + w / 2, 9.25, x + w / 2, 8.65, lw=2.2)
        stage(x, 8.2, "教員の加工")
        S.box(ax, x, 6.65, w, 1.5, proc, color=S.PROCESS, fontsize=FS["label"] - 1, ha="left")
        S.arrow(ax, x + w / 2, 6.65, x + w / 2, 6.05, lw=2.2)
        stage(x, 5.6, "配布した CSV（data/）")
        for k, (f, key) in enumerate(files):
            y = 4.95 - k * 0.68
            S.box(ax, x, y, w, 0.58, f"{f}\n{counts[key]:,} 件", color=S.INPUT, fontsize=FS["small"], fill_alpha=0.06, lw=1.2)
        ybot = 4.95 - (len(files) - 1) * 0.68
        S.arrow(ax, x + w / 2, ybot, x + w / 2, ybot - 0.55, lw=2.2)
        stage(x, ybot - 1.0, "使う節")
        S.box(ax, x, ybot - 2.25, w, 1.2, use, color=S.GOOD, fontsize=FS["label"])
    MOVED_TEXT["C1-RFig01"] = ["この Notebook のリアルデータ：元のデータ → 教員の加工 → 配布した CSV → 使う節",
                               "label：CTU-13 は benign・botnet・unknown（unknown は「確認されていない」で、正常とは限らない）。"
                               "NASA-HTTP はすべて unknown（攻撃の答えはない）。"]
    return S.save_png(fig, FIG / "C1-RFig01.png")


def rfig02(labels):
    """label の構成（実データ。配布 CSV の label 列を数えただけ）"""
    fig = S.figure(1000, 680)
    ax = fig.add_axes((0.20, 0.30, 0.62, 0.64))
    names = [("network_flows_small", "Small\n（Evaluation）"), ("network_flows_extended", "Extended\n（Evaluation）"),
             ("network_flows_window", "Window\n（Traffic）")]
    cats = [("benign", "benign（正常と確認）", S.GOOD, None), ("botnet", "botnet（感染させたコンピュータ）", S.BAD, None),
            ("unknown", "unknown（確認されていない）", "#E5E7EB", "///")]
    for i, (key, label) in enumerate(names):
        c = labels[key]
        total = sum(c.values())
        left = 0.0
        for cat, _, col, hatch in cats:
            w = c.get(cat, 0) / total
            ax.barh(i, w, left=left, color=col, edgecolor="#6B7280" if hatch else col, hatch=hatch, lw=0.8, height=0.60)
            if w > 0.08:
                ax.text(left + w / 2, i, f"{c.get(cat, 0):,}\n({w * 100:.0f}%)", ha="center", va="center", fontsize=FS["note"],
                        color="white" if cat != "unknown" else S.INK, weight="bold",
                        bbox=None if cat != "unknown" else dict(fc="#E5E7EB", ec="none", pad=1.5))
            elif w > 0.04:   # 細い区間は棒の上に書く（文字が棒からはみ出さないように）
                ax.text(left, i - 0.36, f"{c.get(cat, 0):,}（{w * 100:.1f}%）", ha="left", va="bottom", fontsize=FS["small"], color=S.INK)
            left += w
        ax.text(1.02, i, f"計\n{total:,} 件", va="center", fontsize=FS["note"])
    ax.set_yticks(range(len(names)), [n[1] for n in names], fontsize=FS["note"])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}%")
    ax.tick_params(axis="x", labelsize=FS["note"])
    ax.set_xlabel("フロー（行）の割合", fontsize=FS["label"])
    ax.legend(handles=[Patch(fc=col, ec="#6B7280" if h else col, hatch=h, label=l) for _, l, col, h in cats],
              loc="upper left", bbox_to_anchor=(-0.28, -0.19), ncol=2, fontsize=FS["note"], columnspacing=1.2, handlelength=2.2)
    MOVED_TEXT["C1-RFig02"] = ["CTU-13 Scenario 11 の 3 つの CSV の label の構成（行の数）",
                               "行（フロー）の数で、送信元の数ではない（Small・Extended の評価は送信元単位：benign 5 台・botnet 3 台）。unknown は評価から除く。"
                               "Window は 3 分間の全フロー、Small・Extended は送信元単位で抽出（作り方が違うので混ぜない）。"]
    return S.save_png(fig, FIG / "C1-RFig02.png")


def main():
    font = S.setup()
    files = {"network_flows_small": "data/c1a/network_flows_small.csv", "network_flows_extended": "data/c1a/network_flows_extended.csv",
             "network_flows_window": "data/c1a/network_flows_window.csv", "data_transfer_small": "data/c1e/data_transfer_small.csv",
             "web_access_log_small": "data/c1c/web_access_log_small.csv", "web_access_log_extended": "data/c1c/web_access_log_extended.csv"}
    labels = {}
    for k, f in files.items():
        with open(TOPIC / f, encoding="utf-8") as fh:
            labels[k] = Counter(r["label"] for r in csv.DictReader(fh))   # label 列だけを数える
    counts = {k: sum(v.values()) for k, v in labels.items()}
    # 教材の本文（拡張 Notebook 2.2）の件数と一致することを確かめる
    expect = {"network_flows_small": {"benign": 1861, "botnet": 836, "unknown": 604},
              "network_flows_extended": {"benign": 2718, "botnet": 8164, "unknown": 21788},
              "network_flows_window": {"benign": 1342, "botnet": 8143, "unknown": 15075}}
    for k, e in expect.items():
        assert dict(labels[k]) == e, (k, labels[k])
    f1, f2, f3 = fig01(), fig02(), fig03()
    r1, r2 = rfig01(counts), rfig02(labels)
    nbs = {"main": {"source": "C1_cybersecurity_starter.ipynb", "prototype": "figure_prototypes/C1_cybersecurity_starter.ipynb"},
           "ext": {"source": "C1_real_data_extension.ipynb", "prototype": "figure_prototypes/C1_real_data_extension.ipynb"}}
    gen = "figure_sources/make_figures.py"
    fig = lambda i, nb, info, **kw: dict({"id": i, "notebook": nb, "type": "figure", "file": f"figures/{info['file']}", "sha256": info["sha256"],
                                          "bytes": info["bytes"], "width": info["width"], "height": info["height"], "generator": gen}, **kw)
    ctu = "CTU-13 Dataset（Stratosphere Laboratory, CTU）、CC BY。教員が加工"
    items = [
        fig("C1-Fig01", "main", f1, anchor_cell_id="cell-001", title="セキュリティ監視プログラムの全体像",
            alt="5 種類の記録から、読み込み・数える・閾値で判定を経て、調べる必要がある候補を出し、正解ラベルで評価する流れ",
            kind="概念図・模式図", data_files=[], source_license="",
            caption="この演習で作るプログラムの流れです。保存済みの記録を読み込み（①）、数えたり比べたりして（②）、閾値で判定し（③）、"
                    "**調べる必要がある候補**を出します。候補は攻撃と確定したものではありません。"
                    "正解ラベル（label）は④の評価だけに使い、①〜③の入力には使いません。",
            purpose="Notebook 全体で何を作るかを最初につかむ", review_points=["「候補」と「攻撃」の区別が伝わるか", "label を評価だけに使う点が伝わるか"]),
        {"id": "C1-Tab01", "notebook": "main", "type": "table", "anchor_cell_id": "cell-002", "title": "5 つのテーマの入力・処理・出力・評価",
         "markdown_file": "figure_sources/tables/C1-Tab01.md", "kind": "表", "caption": "", "source_license": "",
         "purpose": "担当テーマの全体像を比べる", "review_points": ["0.2 の表・各章の内容と矛盾しないか", "関数の答えを示していないか"]},
        fig("C1-Fig02", "main", f2, anchor_cell_id="cell-012", title="記録から候補へ：送信元ごとに数えて閾値と比べる（架空の例）",
            alt="10 行の架空の通信記録、送信元ごとの回数の辞書、回数の棒グラフと閾値の線",
            kind="架空データを用いた説明図", data_files=[], source_license="",
            caption="架空の 10 行の通信記録（アドレスは説明用の範囲 192.0.2.0/24 など）を、送信元ごとに数え（辞書）、閾値と比べる考え方を示しました。"
                    "閾値の 5 は例で、教材のデータや課題の答えではありません。数が多いことは、それだけで攻撃を意味しません。",
            purpose="CSV の行・辞書・閾値の関係を、コードを書く前に理解する", review_points=["Level 1 の課題の答えを示しすぎていないか", "架空の例であることが明確か"]),
        fig("C1-Fig03", "main", f3, anchor_cell_id="cell-031", title="評価の 4 つの組み合わせと Precision・Recall（架空の数）",
            alt="正解（異常・正常）と判定（候補にした・しなかった）の 2×2 の表。TP 3、FN 1、FP 2、TN 14。右に Precision と Recall の計算",
            kind="理論的な関係を示す図", data_files=[], source_license="",
            caption="3.8 の `evaluate_detection` が数える TP・FP・FN・TN の意味と、Precision・Recall の計算です（数は架空の例）。"
                    "正常が多いデータでは Accuracy だけでは評価できないことに注意します。",
            purpose="評価指標の意味を図で確認する", review_points=["用語（正しく検出・見逃し・誤検出）が show_evaluation の表示と一致しているか"]),
        fig("C1-RFig01", "ext", r1, anchor_cell_id="c1ext-013", title="リアルデータの流れ：元のデータ → 教員の加工 → 配布した CSV → 使う節",
            alt="CTU-13 と NASA-HTTP の元のデータが、教員の加工を経て 6 つの CSV になり、各節で使われる流れ",
            kind="概念図・模式図", data_files=list(files.values()), source_license=ctu + "／NASA-HTTP（Internet Traffic Archive）、教員が加工",
            caption="この Notebook のリアルデータの由来と加工、配布した CSV の件数（CSV の行を数えた値）、使う節の対応です。"
                    "unknown は「確認されていない」という意味で、正常とも異常とも言えません。NASA-HTTP には攻撃の答えがありません。",
            purpose="どのデータが何に使えるかを最初につかむ", review_points=["加工の説明が 2.2・2.3 と一致しているか"]),
        fig("C1-RFig02", "ext", r2, anchor_cell_id="c1ext-026", title="CTU-13 の 3 つの CSV の label の構成（行の数）",
            alt="Small・Extended・Window の 3 本の横棒。benign・botnet・unknown の行の割合と件数",
            kind="既存の実データから生成した図", data_files=list(files.values())[:3], source_license=ctu,
            caption="配布した CSV の label 列を数えただけの図です（送信元ごとの分析はしていません）。"
                    "unknown（斜線）は確認されていない通信で、正常とも異常とも数えず、評価から除きます（4.1）。"
                    "行の数の割合なので、評価の単位（送信元：benign 5 台・botnet 3 台）とは違います。",
            purpose="unknown が多いこと、データごとに構成が違うことを、分析の前に知る", review_points=["unknown を正解ラベルのように見せていないか", "botnet の多さを攻撃一般の傾向と誤解させないか"]),
        {"id": "C1-RTab01", "notebook": "ext", "type": "table", "anchor_cell_id": "c1ext-060", "title": "データごとに確かめられること・確かめられないこと",
         "markdown_file": "figure_sources/tables/C1-RTab01.md", "kind": "表", "caption": "", "source_license": "",
         "purpose": "結論を言いすぎないための確認表", "review_points": ["1 章・9 章の記述と矛盾しないか"]},
    ]
    import vl_phase15
    vl_phase15.apply_moved_text(items, MOVED_TEXT)
    p = vlmanifest.write_manifest(TOPIC, "C1", nbs, items)
    vl_phase15.mark_edition(p)
    print("font:", font)
    for it in items:
        print(it["id"], it.get("bytes", ""), it.get("width", ""), it.get("height", ""))
    print("manifest:", p.relative_to(REPO))


if __name__ == "__main__":
    main()
