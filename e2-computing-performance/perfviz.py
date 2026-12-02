"""E2：図（【教員提供コード】このファイルは編集しなくてよい）

matplotlib は**任意**です。ない場合は図の代わりに数値の表（perfbench.table）を表示します（検証・実験の結論は表だけでも出せる）。
図の文字は英語です（Colab に日本語のフォントがないことが多いため）。
**理論の値・仮想の値は点線、実測の値は実線**で描き、凡例にも measured / model / virtual を書きます。GPU を測っていなければ GPU の線は描きません。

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


def _no_mpl(title, rows):
    print(f"（matplotlib がないので図の代わりに表を表示します）{title}")
    for r in rows:
        print("  ", r)


def lines(series, xlabel, ylabel, title, logx=False, logy=False, kinds=None):
    kinds = kinds or {}
    if not AVAILABLE:
        _no_mpl(title, [f"{name} [{kinds.get(name, 'measured')}]: {pts}" for name, pts in series.items()])
        return None
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for name, pts in series.items():
        if not pts:
            continue
        kind = kinds.get(name, "measured")
        ls, mk = STYLE.get(kind, STYLE["measured"])
        xs, ys = zip(*pts)
        ax.plot(xs, ys, linestyle=ls, marker=mk, label=f"{name} ({kind})")
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    plt.show()
    plt.close(fig)
    return True


def bars(labels, values, ylabel, title):
    if not AVAILABLE:
        _no_mpl(title, [f"{label}: {v}" for label, v in zip(labels, values)])
        return None
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.bar([str(x) for x in labels], [0 if v is None else v for v in values])
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    plt.show()
    plt.close(fig)
    return True


def roofline(machines, points, title="Roofline"):
    if not AVAILABLE:
        _no_mpl(title, [f"{k}: {v}" for k, v in machines.items()] + [str(p) for p in points])
        return None
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    xs = [2 ** (k / 4) for k in range(-16, 41)]
    for name, m in machines.items():
        ys = [min(m["peak_flops"], m["bandwidth"] * x) for x in xs]
        ax.plot(xs, ys, linestyle=":" if "virtual" in name or m.get("note", "").startswith("仮想") else "-",
                label=f"{name} ({'virtual' if m.get('note', '').startswith('仮想') else 'roof'})")
    for p in points:
        ax.scatter([p["intensity"]], [p["flops_per_s"]], marker="o" if p.get("kind", "measured") == "measured" else "x")
        ax.annotate(p["label"], (p["intensity"], p["flops_per_s"]), fontsize=7)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("Arithmetic intensity [FLOP/byte]")
    ax.set_ylabel("Performance [FLOP/s]")
    ax.set_title(title)
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)
    fig.tight_layout()
    plt.show()
    plt.close(fig)
    return True


def scatter(points, xkey, ykey, title, front=None, logx=False, logy=False, label_key="label"):
    if not AVAILABLE:
        _no_mpl(title, [f"{p.get(label_key)}: {xkey}={p.get(xkey)}, {ykey}={p.get(ykey)}" for p in points])
        return None
    fig, ax = plt.subplots(figsize=(6.0, 3.8))
    ax.scatter([p[xkey] for p in points], [p[ykey] for p in points], label="all")
    for p in points:
        ax.annotate(str(p.get(label_key, "")), (p[xkey], p[ykey]), fontsize=7)
    if front:
        f = sorted(front, key=lambda p: p[xkey])
        ax.plot([p[xkey] for p in f], [p[ykey] for p in f], "r--", label="Pareto front")
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xkey)
    ax.set_ylabel(ykey)
    ax.set_title(title)
    ax.legend(fontsize=8)
    fig.tight_layout()
    plt.show()
    plt.close(fig)
    return True
