"""E3：可視化（【教員提供コード】このファイルは編集しなくてよい）

matplotlib があれば図を描き、なければ**数値の表・文字の図**で同じ情報を表示します（必修の課題は図がなくても進められます）。
図を保存したいときは save="results/名前.png" を渡します（results/ は Git 管理外）。
文字の大きさ・線の太さ・図の大きさは、ほかの課題の visual_style.py（v1.2 Visual Learning Edition）と同じ値を _RC に持ちます。
Notebook の中では table は HTML の表で表示します（USE_TEXT のとき・Notebook の外では文字の表）。描く内容・関数の引数は v1.1 と同じです。
日本語のフォントがないとき（Colab の初期状態など）は、図の中の文字を英数字の部分だけにし（□ にしない）、元の日本語の題・軸・凡例は
図のすぐ上に文字で表示します（フォントのインストールはしません）。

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

# visual_style.SIZES・rc_params と同じ値（文字 14・題 17・軸のラベル 15・目盛 13・凡例 13、DPI 100）。フォントの設定は上のまま
_RC = {"font.size": 14, "axes.titlesize": 17, "axes.labelsize": 15, "xtick.labelsize": 13, "ytick.labelsize": 13,
       "legend.fontsize": 13, "legend.title_fontsize": 14, "figure.titlesize": 17, "figure.dpi": 100, "savefig.dpi": 100,
       "lines.linewidth": 2.5, "lines.markersize": 7, "axes.unicode_minus": False, "axes.titlepad": 10, "legend.framealpha": 0.92,
       "figure.facecolor": "white", "savefig.facecolor": "white"}


def _styled(func):
    """共通スタイルの文脈の中で描く（with の中だけ。matplotlib の既定は変えない）"""
    import functools

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        if USE_TEXT or not HAS_MPL:
            return func(*args, **kwargs)
        with matplotlib.rc_context(_RC):
            return func(*args, **kwargs)
    return wrapper


def _legend_below(ax, n):
    """凡例は図の下に置く（線と重ならないように）"""
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=min(max(n, 1), 3), frameon=True, handlelength=2.5)


def _in_notebook():
    try:
        from IPython import get_ipython
        ip = get_ipython()
        return ip is not None and "IPKernelApp" in ip.config
    except Exception:      # noqa: BLE001
        return False


def _font_note():
    global _NOTED
    if HAS_MPL and not JP_FONT and not _NOTED:
        _NOTED = True
        print("（注）日本語のフォントが見つからないため、図の中は英数字だけで表示し、日本語の題・軸・凡例は図の上に文字で表示します。数値は表で確認できます。"
              "Colab では `!apt-get -qq install fonts-noto-cjk` の後にランタイムを再起動すると、図の中にも日本語を表示できます（任意）。")


_PENDING = []      # 日本語のフォントがないとき、図の中から外した日本語（役割, 元の文字列）


def _t(text, role="題"):
    """図の中の文字。日本語のフォントがない場合は英数字の部分だけにし、元の文字列は図の上に表示する"""
    if text is None:
        return None
    text = str(text)
    if JP_FONT or text.isascii():
        return text
    import re
    short = "".join(ch if ch.isascii() else " " for ch in text)
    short = re.sub(r"\s+", " ", short).strip(" :;,./-=")
    short = re.sub(r"\(\s*\)", "", short).strip()
    _PENDING.append((role, text))
    return short or ("" if role in ("題", "横軸", "縦軸") else "*")


def _caption():
    """外した日本語を、図の上に 1 行で表示する（図が描かれる前に出力する）"""
    if _PENDING:
        print("（図の日本語）" + " ／ ".join(f"{r}：{t}" for r, t in _PENDING))
        _PENDING.clear()


def _fmt(v):
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def table(rows, headers=None):
    """rows（リストのリスト）を文字の表として表示する"""
    rows = [[_fmt(v) for v in r] for r in rows]
    if not USE_TEXT and rows and _in_notebook():
        _html_table(rows, headers)
        return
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


def _html_table(rows, headers):
    """Notebook の中の表（HTML。数値は右寄せ）。値は文字の表と同じ（_fmt で整形済み）"""
    import html
    from IPython.display import HTML, display

    def num(c):
        try:
            float(c.replace(",", ""))
            return True
        except ValueError:
            return False
    th = "".join(f'<th style="text-align:center;padding:4px 10px;border-bottom:2px solid #555">{html.escape(str(h))}</th>' for h in headers) if headers else ""
    body = "".join("<tr>" + "".join(f'<td style="text-align:{"right" if num(c) else "left"};padding:3px 10px;border-bottom:1px solid #ddd">{html.escape(c)}</td>'
                                    for c in r) + "</tr>" for r in rows)
    display(HTML(f'<table style="border-collapse:collapse;font-size:14px;margin:6px 0">' + (f"<thead><tr>{th}</tr></thead>" if th else "") +
                 f"<tbody>{body}</tbody></table>"))


def _finish(save, title=None):
    _font_note()
    if title:
        plt.title(_t(title))
    _caption()
    plt.tight_layout()
    if save:
        Path(save).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save, dpi=100)
    plt.show()
    plt.close("all")


@_styled
def plot_lif(trace, currents, v_th=1.0, title="LIF ニューロン", save=None):
    """入力電流・膜電位（リセット後の値）・閾値・発火の時刻"""
    if USE_TEXT:
        print(title)
        table([[t, currents[t], trace["v"][t], "●" if trace["spikes"][t] else ""] for t in range(len(currents))],
              ["時刻", "入力 I", "膜電位 v（リセット後）", "発火"])
        return
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True)
    ax1.step(range(len(currents)), currents, where="post", color="tab:gray", lw=2.2)
    ax1.set_ylabel("input I")
    ax2.plot(trace["v"], color="tab:blue", label="v (after reset)")
    ax2.axhline(v_th, color="tab:red", linestyle="--", label="threshold")
    for t in trace["spike_times"]:
        ax2.axvline(t, color="tab:orange", alpha=0.4)
    ax2.set_xlabel("time step")
    ax2.set_ylabel("membrane v")
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.35), ncol=2, frameon=True)
    fig.suptitle(_t(title))
    _finish(save)


@_styled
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
    plt.figure(figsize=(8, min(8.0, max(2.8, 0.3 * n_neurons + 1.5))))
    if events:
        ts, ns = zip(*events)
        plt.scatter(ts, ns, marker="|", s=200, color="black")
    plt.xlim(-0.5, n_steps - 0.5)
    plt.ylim(-0.5, n_neurons - 0.5)
    plt.xlabel("time step")
    plt.ylabel("neuron")
    _finish(save, title)


@_styled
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
    fig, axes = plt.subplots(1, len(names), figsize=(min(14.0, 2.1 * len(names)), 2.7))
    if len(names) == 1:
        axes = [axes]
    for ax, name in zip(axes, names):
        flat = patterns[name]
        ax.imshow([[1 if flat[r * cols + c] > 0 else 0 for c in range(cols)] for r in range(rows)], cmap="gray_r", vmin=0, vmax=1)
        ax.set_title(_t(name, "画像"), fontsize=12)
        ax.set_xticks([])
        ax.set_yticks([])
    if title:
        fig.suptitle(_t(title))
    _finish(save)


@_styled
def plot_series(series, xlabel="x", ylabel="y", title=None, logy=False, save=None):
    """折れ線。series = {名前: [y…]} または {名前: ([x…], [y…])}"""
    if USE_TEXT:
        if title:
            print(title)
        for name, data in series.items():
            xs, ys = data if isinstance(data, tuple) else (list(range(len(data))), data)
            print(f"{name}: " + ", ".join(f"({_fmt(x)}, {_fmt(y)})" for x, y in list(zip(xs, ys))[:40]))
        return
    plt.figure(figsize=(8, 5))
    for name, data in series.items():
        xs, ys = data if isinstance(data, tuple) else (list(range(len(data))), data)
        plt.plot(xs, ys, marker="o", markersize=4, label=_t(name, "凡例"))
    if logy:
        plt.yscale("log")
    plt.xlabel(_t(xlabel, "横軸"))
    plt.ylabel(_t(ylabel, "縦軸"))
    plt.grid(alpha=0.3)
    _legend_below(plt.gca(), len(series))
    _finish(save, title)


@_styled
def plot_bars(values, ylabel="value", title=None, logy=False, save=None):
    """棒グラフ。values = {名前: 値}"""
    if USE_TEXT:
        if title:
            print(title)
        table([[k, v] for k, v in values.items()], ["項目", ylabel])
        return
    plt.figure(figsize=(8, 5))
    plt.bar([_t(k, "項目") for k in values], list(values.values()), color="tab:blue", edgecolor="#333333")
    if logy:
        plt.yscale("log")
    plt.ylabel(_t(ylabel, "縦軸"))
    plt.xticks(rotation=20, fontsize=12)
    plt.grid(alpha=0.3, axis="y")
    _finish(save, title)


@_styled
def show_matrix(M, title="matrix", save=None, xlabel="column", ylabel="row"):
    """行列（リストのリスト）をヒートマップ（文字の場合は数値の表）で表示する"""
    if USE_TEXT:
        print(title)
        table([[i] + list(r) for i, r in enumerate(M)], [ylabel + "\\" + xlabel] + list(range(len(M[0]) if M else 0)))
        return
    plt.figure(figsize=(6.5, 5))
    plt.imshow(M, cmap="coolwarm", aspect="auto")
    plt.colorbar()
    plt.xlabel(_t(xlabel, "横軸"))
    plt.ylabel(_t(ylabel, "縦軸"))
    _finish(save, title)
