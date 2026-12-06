"""【教員用】v1.3 Visual Learning Edition の図の共通スタイル（学生配布物には含めない）

- 新しいライブラリを入れない：Matplotlib（既存の環境）と Pillow（Matplotlib の依存）だけを使う。
- 日本語フォントは、システムにある IPAex ゴシックをファイルの場所で登録する（フォントのインストールはしない）。
- 画像は PNG（幅 1,000〜1,400 px）。保存時に減色（256 色）して容量を抑える。
"""
from __future__ import annotations

import hashlib
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

# ---- 共通の配色（意味に合わせて使う。色だけで区別しないよう、線種・記号・ラベルを併用する） ----
INPUT = "#527CAE"     # 入力・データ
GOOD = "#39866B"      # 正常・目標・経路
BAD = "#C66A55"       # 異常・障害
PROCESS = "#B78B42"   # 処理・判断
AI = "#8B72B5"        # AI・内部モデル
MUTED = "#94A3B8"     # 背景・未選択
INK = "#1F2937"       # 文字
GRID = "#E5E7EB"      # 補助線
PALETTE = {"input": INPUT, "good": GOOD, "bad": BAD, "process": PROCESS, "ai": AI, "muted": MUTED}

# 図の種類（キャプションに必ず書く）
KINDS = ("概念図・模式図", "架空データを用いた説明図", "理論的な関係を示す図", "既存の実データから生成した図", "シミュレーション結果", "実測結果")

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/ipaexfont-gothic/ipaexg.ttf",
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
]
MONO: list = ["DejaVu Sans Mono"]   # setup() で日本語フォントを補う（family=S.MONO で使う）
DPI = 100          # 幅の px ＝ インチ × DPI。高 DPI にしない
WIDTH_PX = 1000    # 標準の横幅（Phase 1.2：1200 → 1000。Markdown の列（約 800〜1000 px）で縮小されにくくする）
# 文字の大きさの階層（pt、Phase 1.2）。DPI 100 で 1 pt ≈ 1.39 px。幅 1000 px の画像が 800 px に縮小されても
# 本文 16 pt ≈ 17.8 px、注記 13 pt ≈ 14.4 px になるようにする
FS = {"heading": 17, "body": 16, "label": 15, "note": 13, "small": 12, "node": 20}


def setup() -> str:
    """日本語フォントと共通の rcParams を設定し、使ったフォント名を返す。フォントがなければ例外（文字化けした図を作らない）。"""
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            font_manager.fontManager.addfont(path)
            name = font_manager.FontProperties(fname=path).get_name()
            break
    else:
        raise RuntimeError("日本語フォント（IPAex ゴシックなど）が見つかりません。文字化けを防ぐため中止します。")
    plt.rcParams.update({
        "font.family": [name, "DejaVu Sans"],   # 日本語にない記号（≥ など）は DejaVu Sans で補う
        # Phase 1.2：v1.3 Phase 1 ではこの行がコメントの中に入っていて無効だった（既定の 10 pt になっていた）
        "font.size": FS["body"], "axes.titlesize": FS["heading"], "axes.labelsize": FS["body"],
        "legend.fontsize": FS["body"], "xtick.labelsize": FS["note"], "ytick.labelsize": FS["note"],
        "axes.edgecolor": "#6B7280", "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "legend.frameon": False, "axes.unicode_minus": False,
    })
    MONO[:] = ["DejaVu Sans Mono", name]   # 英数字は等幅、日本語は IPAex ゴシックで補う
    return name


def figure(width_px: int = WIDTH_PX, height_px: int = 700):
    return plt.figure(figsize=(width_px / DPI, height_px / DPI), dpi=DPI)


def save_png(fig, path: Path, colors: int = 256, method: str = "mediancut") -> dict:
    """PNG で保存（減色・最適化）し、ファイルの情報を返す。"""
    from PIL import Image

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=DPI)
    plt.close(fig)
    buf.seek(0)
    img = Image.open(buf).convert("RGB")
    # Phase 1.2：小さな面積の色（目的地の黄色の★など）が MEDIANCUT で別の色にまとめられる図では "fastoctree" を使う
    m = {"mediancut": Image.Quantize.MEDIANCUT, "fastoctree": Image.Quantize.FASTOCTREE}[method]
    q = img.quantize(colors=colors, method=m, dither=Image.Dither.NONE)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    out = io.BytesIO()
    q.save(out, format="PNG", optimize=True)
    data = out.getvalue()
    path.write_bytes(data)
    return {"file": path.name, "bytes": len(data), "width": img.width, "height": img.height,
            "sha256": hashlib.sha256(data).hexdigest()}


def box(ax, x, y, w, h, text, color=INPUT, fill_alpha=0.12, fontsize=12, lw=1.6, ls="-", weight="normal", ha="center"):
    """角の丸い箱と中央の文字（概念図用）。座標は軸の単位。"""
    from matplotlib.patches import FancyBboxPatch

    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                linewidth=lw, edgecolor=color, facecolor=_alpha(color, fill_alpha), linestyle=ls))
    tx = x + w / 2 if ha == "center" else x + 0.15
    ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fontsize, color=INK, weight=weight, linespacing=1.35)


def arrow(ax, x1, y1, x2, y2, color="#4B5563", lw=1.8, ls="-", text=None, fontsize=11, rad=0.0, text_offset=(0, 0.12)):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls, shrinkA=2, shrinkB=2,
                                connectionstyle=f"arc3,rad={rad}", mutation_scale=16))
    if text:
        ax.text((x1 + x2) / 2 + text_offset[0], (y1 + y2) / 2 + text_offset[1], text, ha="center", va="bottom",
                fontsize=fontsize, color="#374151")


def _alpha(hex_color: str, a: float) -> tuple:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, a)


def blank_axes(fig, rect=(0, 0, 1, 1), xlim=(0, 12), ylim=(0, 7)):
    ax = fig.add_axes(rect)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return ax
