"""E3：可視化（【教員提供コード】このファイルは編集しなくてよい）

matplotlib があれば図を描き、なければ**数値の表・文字の図**で同じ情報を表示します（必修の課題は図がなくても進められます）。
図を保存したいときは save="results/名前.png" を渡します（results/ は Git 管理外）。

  table(rows, headers)                     ： 表（文字）
  plot_lif(trace, currents, v_th)          ： 入力電流・膜電位・閾値・発火（LIF の内部状態）
  raster(events, n_neurons, n_steps)       ： スパイクのラスター図（横：時刻、縦：ニューロン）
  show_images(patterns, shape)             ： 二値画像（3×3、5×5 など。0/1 または −1/+1）
  plot_series(series, xlabel, ylabel)      ： 折れ線（{名前: [値…]} または {名前: ([x…], [y…])}）
  plot_bars(values, ylabel)                ： 棒グラフ（{名前: 値}）
  show_matrix(M, title)                    ： 行列（結合・LUT など）
"""

from pathlib import Path

try:
    import matplotlib
    import matplotlib.pyplot as plt
    HAS_MPL = True
except Exception:          # noqa: BLE001  matplotlib がない・使えない環境では文字で表示する
    plt = None
    HAS_MPL = False

USE_TEXT = not HAS_MPL       # True にすると、matplotlib があっても文字で表示する（確認用）

# 図の日本語：日本語のフォントがあれば使う。なければ警告を止め、1 回だけ案内する（数値の表はいつも日本語で読める）
_JP_FONTS = ("Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic", "IPAGothic", "IPAPGothic", "IPAexMincho", "IPAMincho",
             "Yu Gothic", "Meiryo", "MS Gothic", "Hiragino Sans", "Hiragino Maru Gothic Pro", "TakaoGothic", "VL Gothic")
JP_FONT = None
if HAS_MPL:
    import warnings
    try:
        from matplotlib import font_manager
        _names = {f.name for f in font_manager.fontManager.ttflist}
        JP_FONT = next((n for n in _JP_FONTS if n in _names), None)
    except Exception:      # noqa: BLE001
        JP_FONT = None
    if JP_FONT:
        matplotlib.rcParams["font.family"] = [JP_FONT, "DejaVu Sans"]
    warnings.filterwarnings("ignore", message=r"Glyph .* missing from font")
_NOTED = False


def _font_note():
    global _NOTED
    if HAS_MPL and not JP_FONT and not _NOTED:
        _NOTED = True
        print("（注）日本語のフォントが見つからないため、図の日本語が □ になることがあります。数値は表で確認できます。"
              "Colab では `!apt-get -qq install fonts-noto-cjk` の後にランタイムを再起動すると表示できます（任意）。")


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def table(rows, headers=None):
    """rows（リストのリスト）を文字の表として表示する"""
    rows = [[_fmt(v) for v in r] for r in rows]
    if headers:
        rows = [list(map(str, headers))] + rows
    if not rows:
        print("（データなし）")
        return
    widths = [max(len(r[i]) for r in rows if i < len(r)) for i in range(max(len(r) for r in rows))]
    for k, r in enumerate(rows):
        print(" | ".join(c.ljust(widths[i]) for i, c in enumerate(r)))
        if k == 0 and headers:
            print("-+-".join("-" * w for w in widths))


def _finish(save, title=None):
    _font_note()
    if title:
        plt.title(title)
    plt.tight_layout()
    if save:
        Path(save).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save, dpi=100)
    plt.show()


def plot_lif(trace, currents, v_th=1.0, title="LIF ニューロン", save=None):
    """入力電流・膜電位（リセット後の値）・閾値・発火の時刻"""
    if USE_TEXT:
        print(title)
        table([[t, currents[t], trace["v"][t], "●" if trace["spikes"][t] else ""] for t in range(len(currents))],
              ["時刻", "入力 I", "膜電位 v（リセット後）", "発火"])
        return
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 4.5), sharex=True)
    ax1.step(range(len(currents)), currents, where="post", color="tab:gray")
    ax1.set_ylabel("input I")
    ax2.plot(trace["v"], color="tab:blue", label="v (after reset)")
    ax2.axhline(v_th, color="tab:red", linestyle="--", label="threshold")
    for t in trace["spike_times"]:
        ax2.axvline(t, color="tab:orange", alpha=0.4)
    ax2.set_xlabel("time step")
    ax2.set_ylabel("membrane v")
    ax2.legend(loc="upper right", fontsize=8)
    fig.suptitle(title)
    _finish(save)


def raster(events, n_neurons, n_steps, title="spike raster", save=None):
    """スパイクのラスター図。文字の場合は「|」が発火"""
    if USE_TEXT:
        print(title)
        grid = [["." for _ in range(n_steps)] for _ in range(n_neurons)]
        for t, n in events:
            if 0 <= n < n_neurons and 0 <= t < n_steps:
                grid[n][t] = "|"
        for n in range(n_neurons):
            print(f"neuron {n:>3} " + "".join(grid[n]))
        return
    plt.figure(figsize=(8, max(2.0, 0.25 * n_neurons + 1)))
    if events:
        ts, ns = zip(*events)
        plt.scatter(ts, ns, marker="|", s=200, color="black")
    plt.xlim(-0.5, n_steps - 0.5)
    plt.ylim(-0.5, n_neurons - 0.5)
    plt.xlabel("time step")
    plt.ylabel("neuron")
    _finish(save, title)


def show_images(patterns, shape, title=None, save=None):
    """{名前: 平らなリスト（0/1 または −1/+1）} を並べて表示する"""
    names = list(patterns)
    rows, cols = shape
    if USE_TEXT:
        if title:
            print(title)
        for name in names:
            flat = patterns[name]
            print(name)
            for r in range(rows):
                print("  " + "".join("■" if flat[r * cols + c] > 0 else "□" for c in range(cols)))
        return
    fig, axes = plt.subplots(1, len(names), figsize=(1.6 * len(names), 1.9))
    if len(names) == 1:
        axes = [axes]
    for ax, name in zip(axes, names):
        flat = patterns[name]
        ax.imshow([[1 if flat[r * cols + c] > 0 else 0 for c in range(cols)] for r in range(rows)], cmap="gray_r", vmin=0, vmax=1)
        ax.set_title(str(name), fontsize=8)
        ax.set_xticks([])
        ax.set_yticks([])
    if title:
        fig.suptitle(title)
    _finish(save)


def plot_series(series, xlabel="x", ylabel="y", title=None, logy=False, save=None):
    """折れ線。series = {名前: [y…]} または {名前: ([x…], [y…])}"""
    if USE_TEXT:
        if title:
            print(title)
        for name, data in series.items():
            xs, ys = data if isinstance(data, tuple) else (list(range(len(data))), data)
            print(f"{name}: " + ", ".join(f"({_fmt(x)}, {_fmt(y)})" for x, y in list(zip(xs, ys))[:40]))
        return
    plt.figure(figsize=(7, 3.6))
    for name, data in series.items():
        xs, ys = data if isinstance(data, tuple) else (list(range(len(data))), data)
        plt.plot(xs, ys, marker="o", markersize=3, label=str(name))
    if logy:
        plt.yscale("log")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.legend(fontsize=8)
    _finish(save, title)


def plot_bars(values, ylabel="value", title=None, logy=False, save=None):
    """棒グラフ。values = {名前: 値}"""
    if USE_TEXT:
        if title:
            print(title)
        table([[k, v] for k, v in values.items()], ["項目", ylabel])
        return
    plt.figure(figsize=(7, 3.4))
    plt.bar([str(k) for k in values], list(values.values()), color="tab:blue")
    if logy:
        plt.yscale("log")
    plt.ylabel(ylabel)
    plt.xticks(rotation=20, fontsize=8)
    _finish(save, title)


def show_matrix(M, title="matrix", save=None, xlabel="column", ylabel="row"):
    """行列（リストのリスト）をヒートマップ（文字の場合は数値の表）で表示する"""
    if USE_TEXT:
        print(title)
        table([[i] + list(r) for i, r in enumerate(M)], [ylabel + "\\" + xlabel] + list(range(len(M[0]) if M else 0)))
        return
    plt.figure(figsize=(4.5, 3.6))
    plt.imshow(M, cmap="coolwarm", aspect="auto")
    plt.colorbar()
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    _finish(save, title)
