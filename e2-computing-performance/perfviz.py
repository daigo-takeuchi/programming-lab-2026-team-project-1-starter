"""E2：図（【教員提供コード】このファイルは編集しなくてよい）

matplotlib は**任意**です。ない場合は図の代わりに数値の表（perfbench.table）を表示します（検証・実験の結論は表だけでも出せる）。
図の文字は英語です（Colab に日本語のフォントがないことが多いため）。
**理論の値・仮想の値は点線、実測の値は実線**で描き、凡例にも measured / model / virtual を書きます。GPU を測っていなければ GPU の線は描きません。
文字の大きさ・線の太さ・図の大きさ（8 × 5 インチ）は、ほかの課題の visual_style.py（v1.2 Visual Learning Edition）と同じ値を _RC に持ちます
（このファイルは OS のコマンドを実行しないため、日本語フォントの導入は行いません）。描く内容・関数の引数は v1.1 と同じです。

  AVAILABLE                           : matplotlib を使えるか
  lines(series, xlabel, ylabel, title, logx=False, logy=False, kinds=None)
        series = {"名前": [(x, y), ...]}、kinds = {"名前": "measured" | "model" | "virtual"}
  bars(labels, values, ylabel, title)
  roofline(machines, points, title)   : machines = {"名前": {"peak_flops", "bandwidth", "note"}}、points = [{"label", "intensity", "flops_per_s", "kind"}]
  scatter(points, xkey, ykey, title, front=None, logx=False, logy=False)
"""

import os
import sys

try:
    if os.environ.get("E2_DISABLE_MATPLOTLIB"):
        raise ImportError("E2_DISABLE_MATPLOTLIB が設定されている")
    import matplotlib
    if "google.colab" not in sys.modules and not os.environ.get("DISPLAY") and os.name != "nt" and "ipykernel" not in sys.modules:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    AVAILABLE = True
except Exception:          # noqa: BLE001  ImportError のほか、表示の設定の失敗も「なし」として扱う
    plt = None
    AVAILABLE = False

STYLE = {"measured": ("-", "o"), "model": ("--", None), "virtual": (":", None)}

# visual_style.SIZES・rc_params と同じ値（文字 14・題 17・軸のラベル 15・目盛 13・凡例 13、DPI 100）
_RC = {"font.size": 14, "axes.titlesize": 17, "axes.labelsize": 15, "xtick.labelsize": 13, "ytick.labelsize": 13,
       "legend.fontsize": 13, "legend.title_fontsize": 14, "figure.dpi": 100, "savefig.dpi": 100, "lines.linewidth": 2.5,
       "lines.markersize": 8, "axes.unicode_minus": False, "axes.titlepad": 10, "legend.framealpha": 0.92,
       "figure.facecolor": "white", "savefig.facecolor": "white"}
_FIGSIZE = (8.0, 5.0)


def _style():
    """共通スタイルの文脈（with の中だけ。matplotlib の既定は変えない）"""
    return matplotlib.rc_context(_RC)


def _title(ax, title):
    """長い題は 2 行に折り返す（1 行 56 文字が目安）"""
    import textwrap
    ax.set_title("\n".join(textwrap.wrap(str(title), 56)) if title and len(str(title)) > 56 else title)


def _legend(ax, n):
    """凡例は図の下に置く（線・点と重ならないように）"""
    if n:
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=min(n, 3), frameon=True, handlelength=2.5)


def _show(fig):
    fig.tight_layout()
    plt.show()
    plt.close(fig)


def _no_mpl(title, rows):
    print(f"（matplotlib がないので図の代わりに表を表示します）{title}")
    for r in rows:
        print("  ", r)


def lines(series, xlabel, ylabel, title, logx=False, logy=False, kinds=None):
    kinds = kinds or {}
    if not AVAILABLE:
        _no_mpl(title, [f"{name} [{kinds.get(name, 'measured')}]: {pts}" for name, pts in series.items()])
        return None
    with _style():
        fig, ax = plt.subplots(figsize=_FIGSIZE)
        n = 0
        for name, pts in series.items():
            if not pts:
                continue
            kind = kinds.get(name, "measured")
            ls, mk = STYLE.get(kind, STYLE["measured"])
            xs, ys = zip(*pts)
            ax.plot(xs, ys, linestyle=ls, marker=mk, label=f"{name} ({kind})")
            n += 1
        if logx:
            ax.set_xscale("log")
        if logy:
            ax.set_yscale("log")
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        _title(ax, title)
        ax.grid(alpha=0.3)
        _legend(ax, n)
        _show(fig)
    return True


def bars(labels, values, ylabel, title):
    if not AVAILABLE:
        _no_mpl(title, [f"{label}: {v}" for label, v in zip(labels, values)])
        return None
    with _style():
        fig, ax = plt.subplots(figsize=_FIGSIZE)
        ax.bar([str(x) for x in labels], [0 if v is None else v for v in values], color="#4C78A8", edgecolor="#333333")
        ax.set_ylabel(ylabel)
        _title(ax, title)
        ax.tick_params(axis="x", rotation=30)
        ax.grid(alpha=0.3, axis="y")
        _show(fig)
    return True


def roofline(machines, points, title="Roofline"):
    if not AVAILABLE:
        _no_mpl(title, [f"{k}: {v}" for k, v in machines.items()] + [str(p) for p in points])
        return None
    with _style():
        fig, ax = plt.subplots(figsize=_FIGSIZE)
        xs = [2 ** (k / 4) for k in range(-16, 41)]
        for name, m in machines.items():
            ys = [min(m["peak_flops"], m["bandwidth"] * x) for x in xs]
            ax.plot(xs, ys, linestyle=":" if "virtual" in name or m.get("note", "").startswith("仮想") else "-",
                    label=f"{name} ({'virtual' if m.get('note', '').startswith('仮想') else 'roof'})")
        for p in points:
            ax.scatter([p["intensity"]], [p["flops_per_s"]], marker="o" if p.get("kind", "measured") == "measured" else "x", s=70, zorder=5)
            ax.annotate(p["label"], (p["intensity"], p["flops_per_s"]), fontsize=12, xytext=(5, 5), textcoords="offset points")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xlabel("Arithmetic intensity [FLOP/byte]")
        ax.set_ylabel("Performance [FLOP/s]")
        _title(ax, title)
        ax.grid(alpha=0.3, which="both")
        _legend(ax, len(machines))
        _show(fig)
    return True


def scatter(points, xkey, ykey, title, front=None, logx=False, logy=False, label_key="label"):
    if not AVAILABLE:
        _no_mpl(title, [f"{p.get(label_key)}: {xkey}={p.get(xkey)}, {ykey}={p.get(ykey)}" for p in points])
        return None
    with _style():
        fig, ax = plt.subplots(figsize=_FIGSIZE)
        ax.scatter([p[xkey] for p in points], [p[ykey] for p in points], label="all", s=70, zorder=4)
        for p in points:
            ax.annotate(str(p.get(label_key, "")), (p[xkey], p[ykey]), fontsize=12, xytext=(5, 5), textcoords="offset points")
        if front:
            f = sorted(front, key=lambda p: p[xkey])
            ax.plot([p[xkey] for p in f], [p[ykey] for p in f], "r--", label="Pareto front")
        if logx:
            ax.set_xscale("log")
        if logy:
            ax.set_yscale("log")
        ax.set_xlabel(xkey)
        ax.set_ylabel(ykey)
        _title(ax, title)
        ax.grid(alpha=0.3)
        _legend(ax, 2 if front else 1)
        _show(fig)
    return True
