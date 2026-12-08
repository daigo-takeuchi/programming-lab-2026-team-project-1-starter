"""図と表の共通の表示スタイル（【教員提供コード】このファイルは編集しなくてよい）

課題に依存しない部分だけを置く（日本語フォント・文字の大きさ・表の表示）。道路ネットワークの描き方などは
各課題のモジュール（D3 は disasterviz.py）にある。

  setup_japanese_font(install="colab")  日本語フォントを探して使えるようにする（下の説明）
  japanese_available()                  日本語の文字を図に描けるか（True / False）
  style()                               共通の文字の大きさなどを一時的に適用する（with style(): …）
  show_table(columns, cells)            表を表示する（Notebook では HTML の表、それ以外は桁をそろえた文字の表）
  diagnose()                            フォントの状態を表示し、確認用の小さな図を描く（教員・トラブルの確認用）

日本語フォントの探し方（ネットワークに接続しない・何もインストールしない）:
  1. matplotlib が知っているフォントの名前（Noto Sans CJK JP・IPAexGothic・Yu Gothic など）
  2. よくある場所のフォントファイル（/usr/share/fonts など）を、名前の一覧（キャッシュ）に頼らずに直接登録する
     （フォントを後から入れた環境でも、Kernel の再起動やキャッシュの削除なしで使える）
  見つけたフォントが実際に日本語の字を持っているかも確かめる。
インストールは setup_japanese_font() を明示的に呼んだときだけ、Google Colab の中でだけ試す（OS のパッケージ
fonts-ipaexfont-gothic。IPAex フォントは IPA フォントライセンス v1.0）。失敗しても例外にせず、図は英語のラベルで描く。
matplotlib がない環境でも import できる（表の表示は使える）。
"""

import glob
import html
import os
import shutil
import subprocess
import sys
import unicodedata

try:
    import matplotlib
    from matplotlib import font_manager
    HAS_MPL = True
except ImportError:  # matplotlib がなくても、表の表示は使える
    HAS_MPL = False

# ---------------------------------------------------------------------------------------------
# 文字の大きさの階層（pt）と図の大きさ（インチ）。DPI 100 のとき 1 pt ≈ 1.39 px
# ---------------------------------------------------------------------------------------------
SIZES = {"base": 14, "title": 17, "axis_label": 15, "tick": 13, "legend": 13, "legend_title": 14,
         "node_label": 14, "edge_label": 13, "annotation": 13, "note": 12}
DPI = 100
FIGSIZE = {"tiny_graph": (8.0, 6.0), "network": (9.0, 7.5), "curve": (8.0, 5.0), "bar": (8.0, 5.0), "scatter": (8.0, 5.0)}
LINE = {"path": 3.2, "curve": 2.5, "base_edge": 0.7, "base_edge_small": 1.6}
TITLE_WRAP = 36          # タイトルの 1 行の長さの目安（全角 1、半角 0.55 で数える）

JP_FONT_NAMES = ["Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic", "IPAGothic", "BIZ UDGothic", "Yu Gothic", "Meiryo",
                 "Hiragino Sans", "TakaoGothic", "VL Gothic"]
JP_FONT_FILES = [  # 名前の一覧に出てこない（キャッシュが古い）ときに直接探すファイル
    "/usr/share/fonts/**/ipaexg.ttf", "/usr/share/fonts/**/NotoSansCJK*-Regular.ttc", "/usr/share/fonts/**/NotoSansCJKjp-Regular.otf",
    "/usr/share/fonts/**/NotoSansJP*.ttf", "/usr/share/fonts/**/NotoSansJP*.otf", "/usr/share/fonts/**/ipag.ttf",
    "/usr/local/share/fonts/**/*.tt[fc]", "~/.local/share/fonts/**/*.tt[fc]", "~/.fonts/**/*.tt[fc]",
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", "C:/Windows/Fonts/YuGothM.ttc", "C:/Windows/Fonts/meiryo.ttc",
    "C:/Windows/Fonts/BIZ-UDGothicR.ttc"]
GLYPH_SAMPLE = "東京湾岸の道路と経路（平常時・閉塞）出発地目的地。ア"
COLAB_FONT_PACKAGES = ["fonts-ipaexfont-gothic"]
FORCE_NO_JP_ENV = "VISUAL_STYLE_FORCE_NO_JP_FONT"   # 教員の確認用：1 にすると日本語フォントがない環境を再現する

_STATE = {"searched": False, "font": None, "path": None, "how": None, "glyphs_ok": False, "install": "not attempted",
          "candidates": [], "registered": {}}


# ---------------------------------------------------------------------------------------------
# 日本語フォント
# ---------------------------------------------------------------------------------------------
def _has_glyphs(path, text=GLYPH_SAMPLE):
    try:
        charmap = font_manager.get_font(path).get_charmap()
    except Exception:  # noqa: BLE001  読めないフォントは使わない
        return False
    return all(ord(ch) in charmap for ch in text if not ch.isspace())


def _search():
    """日本語フォントを探して登録する（ネットワーク接続・インストールはしない）。見つからなければ None"""
    _STATE.update(searched=True, font=None, path=None, how=None, glyphs_ok=False, candidates=[])
    if not HAS_MPL or os.environ.get(FORCE_NO_JP_ENV) == "1":
        _STATE["how"] = "matplotlib なし" if not HAS_MPL else f"{FORCE_NO_JP_ENV}=1（日本語フォントなしを再現）"
        return None
    by_name = {}
    for f in font_manager.fontManager.ttflist:
        by_name.setdefault(f.name, f.fname)
    for name in JP_FONT_NAMES:                                   # 1. 名前で探す
        if name in by_name:
            _STATE["candidates"].append(name)
            if _has_glyphs(by_name[name]):
                how = _STATE["registered"].get(name) or "フォントの名前（matplotlib の一覧）"
                _STATE.update(font=name, path=by_name[name], how=how, glyphs_ok=True)
                return name
    for pattern in JP_FONT_FILES:                                # 2. ファイルを直接探して登録する
        for path in sorted(glob.glob(os.path.expanduser(pattern), recursive=True)):
            if not _has_glyphs(path):
                continue
            try:
                font_manager.fontManager.addfont(path)          # 公開 API（キャッシュの作り直し・再起動は不要）
                name = font_manager.FontProperties(fname=path).get_name()
            except Exception:  # noqa: BLE001
                continue
            _STATE["candidates"].append(name)
            _STATE["registered"][name] = "フォントのファイルを直接登録"
            _STATE.update(font=name, path=path, how="フォントのファイルを直接登録", glyphs_ok=True)
            return name
    _STATE["how"] = "見つからない"
    return None


def japanese_font():
    """使う日本語フォントの名前（なければ None）。最初の呼び出しで探す"""
    if not _STATE["searched"]:
        _search()
    return _STATE["font"]


def japanese_available():
    return japanese_font() is not None


def in_colab():
    return "google.colab" in sys.modules or "COLAB_RELEASE_TAG" in os.environ


def _apt_install(packages, timeout=300):
    if not shutil.which("apt-get") or not hasattr(os, "geteuid") or os.geteuid() != 0:
        return "apt-get が使えない（管理者でない）ため、インストールしませんでした"
    cmd = ["apt-get", "install", "-y", "-qq", "--no-install-recommends", *packages]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:                                     # パッケージの一覧が古いときだけ更新して 1 回だけやり直す
            subprocess.run(["apt-get", "update", "-qq"], capture_output=True, text=True, timeout=timeout)
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"インストールに失敗しました（{type(e).__name__}）"
    return "インストールしました" if r.returncode == 0 else f"インストールに失敗しました（終了コード {r.returncode}）"


def setup_japanese_font(install="colab", apply_globally=True, verbose=True):
    """日本語フォントを使えるようにする。何度実行してもよい。

    install="colab"（既定）: 見つからず、Google Colab の中のときだけ、OS のパッケージで日本語フォントを入れる
    install=False         : インストールしない（探すだけ）
    apply_globally=True   : 見つけたフォントを matplotlib の既定にもする（自分で描く図でも日本語が使える）
    戻り値: 状態の辞書。失敗しても例外にしない（図は英語のラベルで描く）
    """
    name = _search()
    if name is None and install == "colab" and in_colab() and os.environ.get(FORCE_NO_JP_ENV) != "1":
        _STATE["install"] = _apt_install(COLAB_FONT_PACKAGES)
        name = _search()
    elif name is None:
        _STATE["install"] = "しなかった（Colab の外、または install=False）"
    if name and apply_globally and HAS_MPL:
        matplotlib.rcParams["font.family"] = [name, "DejaVu Sans"]   # 日本語にない記号は DejaVu Sans で補う
    if verbose:
        if name:
            print(f"[図の日本語] 使えます：{name}（{_STATE['how']}）")
        else:
            print("[図の日本語] 日本語フォントが見つかりません。図の文字は英語で表示し、"
                  "日本語の凡例との対応は図の下に文字で示します（課題はそのまま進められます）。"
                  f"インストール：{_STATE['install']}")
    return status()


def status():
    return {"font": _STATE["font"], "path": _STATE["path"], "how": _STATE["how"], "glyphs_ok": _STATE["glyphs_ok"],
            "install": _STATE["install"], "fallback_to_english": _STATE["font"] is None, "candidates": list(_STATE["candidates"])}


def displayable(text):
    """日本語フォントがない環境でも描ける文字だけか（CJK・全角の文字を含まない）"""
    return japanese_available() or all(ord(ch) < 0x2E80 for ch in str(text))


# ---------------------------------------------------------------------------------------------
# 共通のスタイル
# ---------------------------------------------------------------------------------------------
def rc_params():
    s = SIZES
    rc = {"font.size": s["base"], "axes.titlesize": s["title"], "axes.labelsize": s["axis_label"],
          "xtick.labelsize": s["tick"], "ytick.labelsize": s["tick"], "legend.fontsize": s["legend"],
          "legend.title_fontsize": s["legend_title"], "figure.dpi": DPI, "savefig.dpi": DPI,
          "lines.linewidth": LINE["curve"], "lines.markersize": 8, "axes.unicode_minus": False,
          "axes.titlepad": 10, "legend.framealpha": 0.92, "figure.facecolor": "white", "savefig.facecolor": "white"}
    font = japanese_font()
    rc["font.family"] = [font, "DejaVu Sans"] if font else ["DejaVu Sans"]
    return rc


def style():
    """with style(): の中だけ共通のスタイルを使う（matplotlib の既定は変えない）"""
    return matplotlib.rc_context(rc_params())


def text_width(text):
    """表示の幅（全角 = 2、半角 = 1）"""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in str(text))


def wrap_title(text, limit=TITLE_WRAP):
    """長いタイトルを折り返す（「：」「（」の前など、区切りのよいところを優先）"""
    text = str(text)
    if text_width(text) / 2 <= limit or "\n" in text:
        return text
    lines, rest = [], text
    while text_width(rest) / 2 > limit:
        cut, w = 0, 0
        for i, ch in enumerate(rest):
            w += text_width(ch) / 2
            if w > limit:
                break
            cut = i + 1
        best = max((rest.rfind(b, 0, cut) for b in ("（", "：", "、", " ", "(")), default=-1)
        if best > cut // 2:
            cut = best + (0 if rest[best] in "（(" else 1)
        lines.append(rest[:cut].rstrip()); rest = rest[cut:].lstrip()
    return "\n".join(lines + [rest])


# ---------------------------------------------------------------------------------------------
# 表
# ---------------------------------------------------------------------------------------------
def _in_notebook():
    try:
        from IPython import get_ipython
    except ImportError:
        return False
    ip = get_ipython()
    return ip is not None and hasattr(ip, "kernel")


def _numeric(v):
    try:
        float(str(v).replace(",", "").replace("%", ""))
        return True
    except ValueError:
        return str(v) in ("inf", "-inf", "-")


def table_text(columns, cells):
    """桁をそろえた文字の表（全角の幅を考慮する）"""
    widths = [max(text_width(c), *(text_width(x[i]) for x in cells)) for i, c in enumerate(columns)]
    pad = lambda s, w: " " * (w - text_width(s)) + str(s)   # noqa: E731  右寄せ
    out = ["  ".join(pad(c, w) for c, w in zip(columns, widths)), "  ".join("-" * w for w in widths)]
    out += ["  ".join(pad(v, w) for v, w in zip(x, widths)) for x in cells]
    return "\n".join(out)


def table_html(columns, cells):
    th = "padding:4px 10px;border-bottom:2px solid #6B7280;background:#F3F4F6;text-align:center;font-weight:bold;"
    td = "padding:3px 10px;border-bottom:1px solid #E5E7EB;"
    rows = []
    for k, x in enumerate(cells):
        bg = "background:#FAFAFA;" if k % 2 else ""
        rows.append("<tr>" + "".join(f'<td style="{td}{bg}text-align:{"right" if _numeric(v) else "left"};">{html.escape(str(v))}</td>'
                                     for v in x) + "</tr>")
    head = "<tr>" + "".join(f'<th style="{th}">{html.escape(str(c))}</th>' for c in columns) + "</tr>"
    return (f'<table style="border-collapse:collapse;font-size:14px;line-height:1.45;margin:4px 0 10px 0;'
            f'font-variant-numeric:tabular-nums;"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>')


class Table:
    """Notebook では HTML の表、文字だけの環境では桁をそろえた文字の表として表示される"""

    def __init__(self, columns, cells):
        self.columns, self.cells = [str(c) for c in columns], [[str(v) for v in x] for x in cells]

    def _repr_html_(self):
        return table_html(self.columns, self.cells)

    def __repr__(self):
        return table_text(self.columns, self.cells)


def show_table(columns, cells):
    if _in_notebook():
        from IPython.display import display
        display(Table(columns, cells))
    else:
        print(table_text(columns, cells))


# ---------------------------------------------------------------------------------------------
# 診断（教員・トラブルの確認用）
# ---------------------------------------------------------------------------------------------
def diagnose(draw=True):
    import platform
    st = status() if _STATE["searched"] else (japanese_font(), status())[1]
    print("Python:", platform.python_version())
    if not HAS_MPL:
        print("matplotlib: なし（図は文字で表示されます）")
        return st
    print("matplotlib:", matplotlib.__version__, "／ backend:", matplotlib.get_backend())
    print("日本語フォントの候補（見つかったもの）:", st["candidates"] or "なし")
    print("使うフォント:", st["font"] or "なし", "／ 探し方:", st["how"], "／ 日本語の字形:", "あり" if st["glyphs_ok"] else "なし")
    print("英語へのフォールバック:", "する" if st["fallback_to_english"] else "しない", "／ インストール:", st["install"])
    if draw:
        import warnings
        import matplotlib.pyplot as plt
        with warnings.catch_warnings(record=True) as w, style():
            warnings.simplefilter("always")
            fig, ax = plt.subplots(figsize=(7, 4))
            ja = japanese_available()
            ax.plot([0, 1, 2], [0, 1, 0.5], marker="o", label="経路（平常時）" if ja else "route (normal)")
            ax.plot([0, 1, 2], [0.2, 0.4, 0.9], ls="--", marker="s", label="閉塞を反映" if ja else "with closures")
            ax.annotate("有明（出発地）" if ja else "Ariake (origin)", xy=(0, 0), xytext=(0.3, 0.7), arrowprops={"arrowstyle": "->"})
            ax.set_title("日本語の表示の確認：東京湾岸" if ja else "Font check: Tokyo Waterfront")
            ax.set_xlabel("時間 [分]" if ja else "time [min]"); ax.set_ylabel("リスク" if ja else "risk")
            ax.legend(title="凡例" if ja else "legend")
            fig.canvas.draw()
            plt.show()
            plt.close(fig)
        missing = [str(x.message) for x in w if "missing from font" in str(x.message)]
        print("確認の図での字形の欠落の警告:", len(missing))
        st["test_figure_missing_glyph_warnings"] = len(missing)
    return st
