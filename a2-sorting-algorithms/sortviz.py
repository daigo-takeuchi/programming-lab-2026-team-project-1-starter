"""A-2：データと実験結果の表示（【教員提供コード】このファイルは編集しなくてよい）

  show_array(values, title)        : リストの値を棒グラフで表示する（入力データの並び方を見る）
  plot_curves(series, ...)         : 折れ線グラフ（logx・logy で対数軸）。y が None の点は描かない。凡例に「参考」「理論」を含む系列は破線
  plot_bars(groups, series, ...)   : 棒グラフ（groups ごとに、series の値を並べる）
  label(ja, en)                    : 日本語フォントがあれば日本語、なければ英語のラベル
  setup_japanese_font()            : 図の日本語フォントの準備（visual_style.setup_japanese_font と同じ）
matplotlib がない環境では、図の代わりに「[図なし]」と数値を文字で表示する（課題は進められる）。
このファイルには、ソートアルゴリズムは書いていない。
文字の大きさ・日本語フォントなど課題に依存しない設定は visual_style.py にある（v1.2 Visual Learning Edition）。
"""

try:
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

import visual_style as vs

# 色だけで区別しないよう、記号も変える。理論値・参考値（凡例に「理論」「参考」「theory」「reference」）は破線
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#1F77B4", "#E66100", "#2CA02C", "#9467BD", "#8C564B", "#D81B60", "#5D5D5D", "#BCBD22"]
_HATCHES = ["", "//", "..", "xx", "\\\\", "++", "oo", "--"]
_JP_FONT = vs.japanese_font()       # v1.1 との互換のため残す（日本語フォントの名前、なければ None）
SIZES = vs.SIZES
FIGSIZE = vs.FIGSIZE


def setup_japanese_font(install="colab", verbose=True):
    """日本語フォントの準備（visual_style.setup_japanese_font の説明を参照）"""
    global _JP_FONT
    st = vs.setup_japanese_font(install=install, verbose=verbose)
    _JP_FONT = st["font"]
    return st


def label(ja, en):
    return ja if vs.japanese_available() else en


class _Text:
    """図に描く文字。日本語フォントがなく英語の表記もない文字は [1]・[2] … とし、図の下に対応を文字で示す"""

    def __init__(self):
        self.notes = []

    def __call__(self, s):
        s = "" if s is None else str(s)
        if vs.displayable(s):
            return s
        if s not in self.notes:
            self.notes.append(s)
        return f"[{self.notes.index(s) + 1}]"

    def report(self):
        if self.notes:
            print("（日本語フォントがないため、図の [番号] は次の意味です）" + "／".join(f"[{k}] {s}" for k, s in enumerate(self.notes, 1)))


def _legend(ax, n):
    if not ax.get_legend_handles_labels()[0]:
        return
    if n <= 3:
        ax.legend(loc="best")
    else:   # 凡例が多いときは、グラフに重ならないよう x 軸のラベルの下に置く（横に広げない）
        h = ax.get_position().height * ax.figure.get_figheight()
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.85 / h), ncol=2, frameon=True,
                  borderaxespad=0.0, handlelength=3.0, columnspacing=1.4)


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
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["curve"])
        for i, (name, (xs, ys)) in enumerate(series.items()):
            pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
            style = "--" if any(w in name for w in ("理論", "参考", "theory", "reference")) else "-"
            ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                    color=_COLORS[i % len(_COLORS)], markersize=7, label=tx(name))
        if logx:
            ax.set_xscale("log")
        if logy:
            ax.set_yscale("log")
        ax.set_xlabel(tx(xlabel))
        ax.set_ylabel(tx(ylabel))
        ax.set_title(vs.wrap_title(tx(title)))
        ax.grid(alpha=0.3)
        _legend(ax, len(series))
        plt.show()
        tx.report()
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
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["bar"])
        width = 0.8 / len(series)
        for i, (name, values) in enumerate(series.items()):
            xs = [g + (i - (len(series) - 1) / 2) * width for g in range(len(groups))]
            pts = [(x, v) for x, v in zip(xs, values) if v is not None]
            ax.bar([p[0] for p in pts], [p[1] for p in pts], width=width, color=_COLORS[i % len(_COLORS)],
                   hatch=_HATCHES[i % len(_HATCHES)], edgecolor="white", label=tx(name))
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([tx(g) for g in groups], rotation=20 if len(groups) > 4 else 0, ha="right" if len(groups) > 4 else "center")
        if logy:
            ax.set_yscale("log")
        ax.set_xlabel(tx(xlabel))
        ax.set_ylabel(tx(ylabel))
        ax.set_title(vs.wrap_title(tx(title)))
        ax.grid(alpha=0.3, axis="y")
        _legend(ax, len(series))
        plt.show()
        tx.report()
    return ax


def show_array(values, title=""):
    """リストの値を棒グラフで表示する（matplotlib がなければ、文字で先頭 30 個を表示）"""
    if not HAS_MPL:
        print(f"[図なし] {title}：{values[:30]}{' ...' if len(values) > 30 else ''}")
        return None
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=(8.0, 3.2))
        ax.bar(range(len(values)), values, width=0.9, color=_COLORS[0])
        ax.set_title(vs.wrap_title(tx(title)))
        ax.set_xlabel(label("位置（添字）", "index"))
        ax.set_ylabel(label("値", "value"))
        ax.grid(alpha=0.3, axis="y")
        plt.show()
        tx.report()
    return ax
