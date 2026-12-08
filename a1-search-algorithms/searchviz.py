"""A-1：探索の様子と結果の表示（【教員提供コード】このファイルは編集しなくてよい）

  show_range_steps(a, key, steps) : 二分探索の探索範囲の変化を表示する。steps は (pl, pc, pr) の組のリスト（**手で書いた値**を渡す）
  show_checked(a, count, found)   : 線形探索で先頭から count 個を調べた様子を表示する（count は自分の関数の探索回数）
  plot_curves(series, ...)        : 折れ線グラフ（logx・logy で対数軸）。y が None の点は描かない
  label(ja, en)                   : 日本語フォントがあれば日本語、なければ英語のラベル
  setup_japanese_font()           : 図の日本語フォントの準備（visual_style.setup_japanese_font と同じ）
このファイルには探索アルゴリズムそのものは書いていない（探索は学生が Notebook で実装する）。
文字の大きさ・日本語フォントなど課題に依存しない設定は visual_style.py にある（v1.2 Visual Learning Edition）。
"""

try:
    import matplotlib.pyplot as plt
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

import visual_style as vs

# 色だけで区別しないよう、記号も変える。理論値（凡例に「理論」「theory」）は破線、実測は実線
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#1F77B4", "#E66100", "#2CA02C", "#9467BD", "#8C564B", "#D81B60", "#5D5D5D", "#BCBD22"]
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


def _row(a, width):
    return " ".join(str(x).rjust(width) for x in a)


def show_range_steps(a, key, steps):
    """探索範囲 [pl, pr] と中央 pc の変化を、配列の下に記号で表示する（steps は手で書いた (pl, pc, pr) のリスト）"""
    width = max([len(str(x)) for x in a] + [len(str(len(a) - 1))]) if a else 1
    print("添字 " + _row(range(len(a)), width))
    print("値   " + _row(a, width))
    for k, (pl, pc, pr) in enumerate(steps, start=1):
        marks = []
        for i in range(len(a)):
            if i == pc:
                mark = "*"
            elif pl <= i <= pr:
                mark = "="
            else:
                mark = " "
            marks.append(mark.rjust(width))
        print(f"{k:>2}回 " + " ".join(marks) + f"   pl={pl} pc={pc} pr={pr}  a[pc]={a[pc]} と {key} を比べる")
    print("（= は探索範囲、* は調べる中央の要素）")


def show_checked(a, count, found):
    """線形探索で先頭から count 個を調べた様子（調べた要素に ^ を付ける）"""
    width = max(len(str(x)) for x in a) if a else 1
    print("    " + _row(a, width))
    print("    " + " ".join(("^" if i < count else " ").rjust(width) for i in range(len(a))))
    print(f"（^ は調べた要素）探索回数 {count}、" + ("見つかった" if found else "見つからなかった"))


def _legend(ax, n):
    if not ax.get_legend_handles_labels()[0]:
        return
    if n <= 2:
        ax.legend(loc="best")
    else:   # 凡例が多いときは、線に重ならないよう x 軸のラベルの下に置く（横に広げない）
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
        fig, ax = plt.subplots(figsize=FIGSIZE["curve"])
        for i, (name, (xs, ys)) in enumerate(series.items()):
            pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
            style = "--" if "理論" in name or "theory" in name else "-"
            ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                    color=_COLORS[i % len(_COLORS)], markersize=8, label=tx(name))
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
