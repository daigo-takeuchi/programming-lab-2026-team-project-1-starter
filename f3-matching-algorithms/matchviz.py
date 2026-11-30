"""F-3：データと実験結果の表示（【教員提供コード】このファイルは編集しなくてよい）

  show_array(values, title)        : リストの値を棒グラフで表示する（入力データの並び方を見る）
  plot_curves(series, ...)         : 折れ線グラフ（logx・logy で対数軸）。y が None の点は描かない。凡例に「参考」「理論」を含む系列は破線
  plot_bars(groups, series, ...)   : 棒グラフ（groups ごとに、series の値を並べる）
  label(ja, en)                    : 日本語フォントがあれば日本語、なければ英語のラベル
matplotlib がない環境では、図の代わりに「[図なし]」と数値を文字で表示する（課題は進められる）。
このファイルには、学生が実装する処理は書いていない。
"""

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3", "#937860", "#DA8BC3", "#8C8C8C"]
_JP_FONT = None
if HAS_MPL:
    _installed = {f.name for f in font_manager.fontManager.ttflist}
    for _name in ["Yu Gothic", "Meiryo", "MS Gothic", "BIZ UDGothic", "Noto Sans CJK JP",
                  "Noto Sans JP", "IPAexGothic", "IPAGothic", "Hiragino Sans", "TakaoGothic"]:
        if _name in _installed:
            _JP_FONT = _name
            matplotlib.rcParams["font.family"] = _name
            break


def label(ja, en):
    return ja if _JP_FONT else en


def plot_curves(series, xlabel="", ylabel="", title="", logx=False, logy=False):
    """series = {"凡例": (x のリスト, y のリスト)}。理論値は凡例に「理論」と書いて、実測と区別する"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x}, {y if y is None else round(y, 6)})" for x, y in zip(xs, ys)))
        return None
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, (xs, ys)) in enumerate(series.items()):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        style = "--" if any(w in name for w in ("理論", "参考", "theory", "reference")) else "-"
        ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                color=_COLORS[i % len(_COLORS)], label=name)
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
    return ax


def plot_bars(groups, series, xlabel="", ylabel="", title="", logy=False):
    """groups = ["Read-heavy", ...]、series = {"凡例": [groups と同じ順の値]}。値が None の棒は描かない"""
    if not series or not groups:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        for name, values in series.items():
            print(f"  {name}: " + ", ".join(f"{g}={v if v is None else round(v, 6)}" for g, v in zip(groups, values)))
        return None
    _, ax = plt.subplots(figsize=(7, 4))
    width = 0.8 / len(series)
    for i, (name, values) in enumerate(series.items()):
        xs = [g + (i - (len(series) - 1) / 2) * width for g in range(len(groups))]
        pts = [(x, v) for x, v in zip(xs, values) if v is not None]
        ax.bar([p[0] for p in pts], [p[1] for p in pts], width=width, color=_COLORS[i % len(_COLORS)], label=name)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups)
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3, axis="y")
    ax.legend(fontsize=8)
    plt.show()
    return ax


def show_array(values, title=""):
    """リストの値を棒グラフで表示する（matplotlib がなければ、文字で先頭 30 個を表示）"""
    if not HAS_MPL:
        print(f"[図なし] {title}：{values[:30]}{' ...' if len(values) > 30 else ''}")
        return None
    _, ax = plt.subplots(figsize=(6, 2.2))
    ax.bar(range(len(values)), values, width=1.0, color=_COLORS[0])
    ax.set_title(title)
    ax.set_xlabel(label("位置（添字）", "index"))
    ax.set_ylabel(label("値", "value"))
    plt.show()
    return ax
