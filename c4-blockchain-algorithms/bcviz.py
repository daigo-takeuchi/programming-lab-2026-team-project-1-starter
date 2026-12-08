"""C-4：チェーンと結果の表示（【教員提供コード】このファイルは編集しなくてよい）

  show_chain(chain, invalid=(), length=10) : チェーンを文字で表示する（必ず使える）。invalid の位置に「✗ 不整合」を付ける
  draw_chain(chain, invalid=(), title="")  : ブロックの連結図（matplotlib があるとき。なければ show_chain と同じ）
  plot_curves(series, ..., logy=False)     : 折れ線グラフ（難易度と試行回数など）。logy=True で縦軸を対数にする
  label(ja, en)                            : 日本語フォントがあれば日本語、なければ英語のラベル
  setup_japanese_font()                    : 図の日本語フォントの準備（visual_style.setup_japanese_font と同じ）
文字の大きさ・日本語フォントなど課題に依存しない設定は visual_style.py にある（v1.2 Visual Learning Edition）。

ハッシュ値は表示のために先頭だけを見せるが、検証にはいつも完全な 64 文字を使うこと。
"""

try:
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    from matplotlib.ticker import MaxNLocator
    HAS_MPL = True
except ImportError:          # matplotlib がなくても、文字の表示で進められる
    HAS_MPL = False

import bcdata
import visual_style as vs

MAX_DRAW_BLOCKS = 12
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#1F77B4", "#E66100", "#2CA02C", "#9467BD", "#8C564B", "#D81B60", "#5D5D5D", "#BCBD22"]

_JP_FONT = vs.japanese_font()       # v1.1 との互換のため残す（日本語フォントの名前、なければ None）
SIZES = vs.SIZES
FIGSIZE = vs.FIGSIZE
_PER_ROW = 4                        # 連結図の 1 行のブロック数（横に広げず、折り返す）


def setup_japanese_font(install="colab", verbose=True):
    """日本語フォントの準備（visual_style.setup_japanese_font の説明を参照）"""
    global _JP_FONT
    st = vs.setup_japanese_font(install=install, verbose=verbose)
    _JP_FONT = st["font"]
    return st


def label(ja, en):
    """日本語フォントがあれば ja、なければ en を返す（図の文字化けを防ぐ）"""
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


def _get(block, key):
    return block.get(key, "（なし）") if isinstance(block, dict) else "（ブロックではない）"


def show_chain(chain, invalid=(), length=10):
    """チェーンを 1 ブロックずつ文字で表示する。invalid（位置のリスト）のブロックに印を付ける"""
    if not chain:
        print("（空のチェーン）")
        return
    invalid = set(invalid)
    for i, block in enumerate(chain):
        mark = "  ✗ 不整合" if i in invalid else ""
        txs = _get(block, "transactions")
        n_tx = len(txs) if isinstance(txs, list) else txs
        print(f"[{i}] index={_get(block, 'index')}  取引 {n_tx} 件  nonce={_get(block, 'nonce')}  "
              f"difficulty={_get(block, 'difficulty')}{mark}")
        print(f"     previous_hash={bcdata.short(_get(block, 'previous_hash'), length)}  "
              f"hash={bcdata.short(_get(block, 'hash'), length)}")
        if i + 1 < len(chain):
            nxt = chain[i + 1]
            linked = isinstance(nxt, dict) and isinstance(block, dict) and nxt.get("previous_hash") == block.get("hash")
            print("        │" + ("" if linked else "  ← つながっていない（次の previous_hash ≠ この hash）"))


def draw_chain(chain, invalid=(), title=""):
    """ブロックを左から右に並べた連結図。不整合のブロックは赤い枠・✗ 印で表示する（色だけに頼らない）"""
    if not HAS_MPL or not chain or len(chain) > MAX_DRAW_BLOCKS:
        if HAS_MPL and len(chain) > MAX_DRAW_BLOCKS:
            print(f"[表示しない] {len(chain)} ブロックは図の上限 {MAX_DRAW_BLOCKS} を超えています。文字で表示します。")
        elif not HAS_MPL:
            print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        show_chain(chain, invalid)
        return None
    invalid = set(invalid)
    tx = _Text()
    rows = (len(chain) + _PER_ROW - 1) // _PER_ROW
    with vs.style():
        fig, ax = plt.subplots(figsize=(8.0, 2.3 * rows + 0.7))
        pos = [((i % _PER_ROW) * 2.3, -(i // _PER_ROW) * 2.3) for i in range(len(chain))]
        for i, block in enumerate(chain):
            bad = i in invalid
            x, y = pos[i]
            ax.add_patch(FancyBboxPatch((x, y), 1.8, 1.6, boxstyle="round,pad=0.05",
                                        facecolor="#FCE4E4" if bad else "#E8F1FB",
                                        edgecolor="#C44E52" if bad else "#4C72B0", linewidth=2.8 if bad else 1.4,
                                        linestyle="--" if bad else "-"))
            txs = _get(block, "transactions")
            text = (f"{'✗ ' if bad else ''}#{_get(block, 'index')}\n"
                    f"tx: {len(txs) if isinstance(txs, list) else '?'}\nnonce: {_get(block, 'nonce')}\n"
                    f"prev: {bcdata.short(_get(block, 'previous_hash'), 6)}\nhash: {bcdata.short(_get(block, 'hash'), 6)}")
            ax.text(x + 0.9, y + 0.8, tx(text), ha="center", va="center", fontsize=SIZES["tick"] - 2, family="monospace", linespacing=1.25)
            if i + 1 < len(chain):
                nxt = chain[i + 1]
                linked = isinstance(nxt, dict) and isinstance(block, dict) and nxt.get("previous_hash") == block.get("hash")
                style = {"arrowstyle": "->", "color": "#333333" if linked else "#C44E52", "linestyle": "-" if linked else ":", "lw": 1.8}
                nx, ny = pos[i + 1]
                if ny == y:
                    ax.annotate("", xy=(nx, y + 0.8), xytext=(x + 1.85, y + 0.8), arrowprops=style)
                else:       # 行の折り返し：右端のブロックの下から、次の行の先頭のブロックの上へ
                    ax.annotate("", xy=(nx + 0.9, ny + 1.68), xytext=(x + 0.9, y - 0.08), arrowprops=dict(style, connectionstyle="arc3,rad=0.0"))
        ax.set_xlim(-0.2, 2.3 * _PER_ROW - 0.3)
        ax.set_ylim(-(rows - 1) * 2.3 - 0.3, 1.9)
        ax.axis("off")
        ax.set_title(vs.wrap_title(tx(title + (label("（✗・赤い点線＝不整合）", " (x / dashed = invalid)") if invalid else ""))))
        plt.show()
        tx.report()
    return ax


def plot_curves(series, xlabel="", ylabel="", title="", logy=False):
    """折れ線グラフ。series = {"凡例": (x のリスト, y のリスト)}。系列ごとに印の形も変える。y が None の点は描かない"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x}, {y if y is None else round(y, 4)})" for x, y in zip(xs, ys)))
        return None
    tx = _Text()
    with vs.style():
        _, ax = plt.subplots(figsize=FIGSIZE["curve"])
        for i, (name, (xs, ys)) in enumerate(series.items()):
            pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
            style = "--" if any(w in name for w in ("理論", "theory")) else "-"
            ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                    color=_COLORS[i % len(_COLORS)], markersize=7, label=tx(name))
        if logy:
            ax.set_yscale("log")
        if all(isinstance(x, int) and not isinstance(x, bool) for xs, _ in series.values() for x in xs):
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))     # 難易度など整数の横軸に 0.5 の目盛を付けない
        ax.set_xlabel(tx(xlabel))
        ax.set_ylabel(tx(ylabel))
        ax.set_title(vs.wrap_title(tx(title)))
        ax.grid(alpha=0.3)
        if len(series) <= 3:
            ax.legend(loc="best")
        else:
            h = ax.get_position().height * ax.figure.get_figheight()
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.85 / h), ncol=2, frameon=True, borderaxespad=0.0, handlelength=3.0)
        plt.show()
        tx.report()
    return ax
