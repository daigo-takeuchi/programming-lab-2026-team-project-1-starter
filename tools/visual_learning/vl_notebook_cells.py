"""【教員用】Notebook 中心の課題（C1・F1 など）に入れる「教員提供コード」のセルの正本（v1.3 Visual Learning Edition、Phase 1.5）

学生配布物は自己完結にする（このファイルは配布しない）。各課題の scripts/build_notebook.py が、ここの文字列を
そのまま Notebook のセルに書き出す。課題ごとにコピーして書き換えないこと（直すときはここを直して再生成する）。

- FONT_CELL     ：日本語フォントの検出・登録（ファイルを直接登録するので再起動不要）、Colab の中だけのインストール、
                   文字の大きさの共通設定（D3 Phase 1.2 の visual_style.py と同じ値）。import 時の通信・インストールはしない。
- TABLE_HELPERS ：表の表示（Notebook では HTML の表、それ以外は全角の幅を考慮した文字の表）。値の文字列は呼び出し側が作る。

D3（モジュール型）は visual_style.py を同梱する。Notebook 型の課題はこのセルを使う。値（SIZES・フォントの候補・
インストールするパッケージ）は visual_style.py と同じにする（tests/test_vl_notebook_cells.py で照合）。
"""

FONT_CELL_MARKER = "# 【教員提供コード】グラフの日本語表示の設定（matplotlib がある場合だけ）"

FONT_CELL = FONT_CELL_MARKER + '''
# ・日本語フォントを探して、グラフの文字に使います（見つけたファイルを直接登録するので、再起動は不要です）。
# ・Google Colab で日本語フォントがないときだけ、日本語フォント（IPAex ゴシック）をインストールします（数十秒）。
#   ほかの環境では何もインストールしません。見つからないときは、グラフの文字を英語で表示します（課題はそのまま進められます）。
# ・このセルの後に描くグラフの文字の大きさ・線の太さをそろえます（GRAPH_STYLE）。
JAPANESE_FONT = None
GRAPH_STYLE = {"font.size": 14, "axes.titlesize": 17, "axes.labelsize": 15, "xtick.labelsize": 13,
               "ytick.labelsize": 13, "legend.fontsize": 13, "legend.title_fontsize": 14, "lines.linewidth": 2.5,
               "lines.markersize": 7, "axes.titlepad": 10, "axes.unicode_minus": False, "figure.dpi": 100,
               "figure.facecolor": "white", "savefig.facecolor": "white", "legend.framealpha": 0.92}


def _find_japanese_font():
    """日本語の字を持つフォントを探して名前を返す（なければ None）。通信・インストールはしない"""
    import glob
    import os
    from matplotlib import font_manager
    if os.environ.get("VISUAL_STYLE_FORCE_NO_JP_FONT") == "1":     # 教員の確認用（フォントがない環境の再現）
        return None
    sample = "日本語の表示を確認します。年収・候補・閾値・経路"

    def has_glyphs(path):
        try:
            charmap = font_manager.get_font(path).get_charmap()
        except Exception:
            return False
        return all(ord(ch) in charmap for ch in sample)

    known = {}
    for f in font_manager.fontManager.ttflist:
        known.setdefault(f.name, f.fname)
    for name in ["Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic", "IPAGothic", "BIZ UDGothic",
                 "Yu Gothic", "Meiryo", "Hiragino Sans", "MS Gothic"]:
        if name in known and has_glyphs(known[name]):
            return name
    patterns = ["/usr/share/fonts/**/ipaexg.ttf", "/usr/share/fonts/**/NotoSansCJK*-Regular.ttc",
                "/usr/share/fonts/**/NotoSansJP*.[ot]tf", "/usr/share/fonts/**/ipag.ttf",
                "~/.local/share/fonts/**/*.tt[fc]", "C:/Windows/Fonts/YuGothM.ttc", "C:/Windows/Fonts/meiryo.ttc",
                "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"]
    for pattern in patterns:
        for path in sorted(glob.glob(os.path.expanduser(pattern), recursive=True)):
            if has_glyphs(path):
                font_manager.fontManager.addfont(path)          # キャッシュの作り直し・再起動は不要
                return font_manager.FontProperties(fname=path).get_name()
    return None


def _install_japanese_font_in_colab():
    """Google Colab の中でだけ、日本語フォントを OS のパッケージでインストールする（ほかの環境では何もしない）"""
    import os
    import shutil
    import subprocess
    import sys
    in_colab = "google.colab" in sys.modules or "COLAB_RELEASE_TAG" in os.environ
    if not in_colab or not shutil.which("apt-get") or os.environ.get("VISUAL_STYLE_FORCE_NO_JP_FONT") == "1":
        return "しなかった（Google Colab の外）"
    print("日本語フォントをインストールしています（Google Colab、数十秒かかります）…")
    cmd = ["apt-get", "install", "-y", "-qq", "--no-install-recommends", "fonts-ipaexfont-gothic"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if r.returncode != 0:                                     # パッケージの一覧が古いときだけ更新してやり直す
            subprocess.run(["apt-get", "update", "-qq"], capture_output=True, text=True, timeout=300)
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"失敗（{type(e).__name__}）"
    return "インストールしました" if r.returncode == 0 else f"失敗（終了コード {r.returncode}）"


if HAS_MATPLOTLIB:
    import matplotlib.pyplot as plt

    JAPANESE_FONT = _find_japanese_font()
    if JAPANESE_FONT is None:
        _install_result = _install_japanese_font_in_colab()
        if _install_result == "インストールしました":
            JAPANESE_FONT = _find_japanese_font()
    plt.rcParams.update(GRAPH_STYLE)
    if JAPANESE_FONT:
        plt.rcParams["font.family"] = [JAPANESE_FONT, "DejaVu Sans"]   # 日本語にない記号は DejaVu Sans で補う

if JAPANESE_FONT:
    print("グラフの日本語フォント:", JAPANESE_FONT)
else:
    print("日本語フォントがないため、グラフの文字は英語で表示します。")
'''

TABLE_HELPERS = '''
def _text_width(text):
    """表示の幅（全角 = 2、半角 = 1）"""
    import unicodedata
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in str(text))


def _in_notebook():
    try:
        from IPython import get_ipython
    except ImportError:
        return False
    shell = get_ipython()
    return shell is not None and hasattr(shell, "kernel")


class _Table:
    """Notebook では HTML の表、文字だけの環境では桁をそろえた文字の表として表示される（値の文字列は変えない）"""

    def __init__(self, columns, rows, align=None):
        self.columns = [str(c) for c in columns]
        self.rows = [[str(v) for v in row] for row in rows]
        self.align = align or ["left"] * len(self.columns)

    def __repr__(self):
        widths = [max([_text_width(c)] + [_text_width(r[i]) for r in self.rows]) for i, c in enumerate(self.columns)]

        def pad(text, width, how):
            space = " " * (width - _text_width(text))
            return space + text if how == "right" else text + space

        lines = ["  ".join(pad(c, w, "left") for c, w in zip(self.columns, widths)).rstrip()]
        for r in self.rows:
            lines.append("  ".join(pad(v, w, a) for v, w, a in zip(r, widths, self.align)).rstrip())
        return "\\n".join(lines)

    def _repr_html_(self):
        import html
        th = "padding:4px 10px;border-bottom:2px solid #6B7280;background:#F3F4F6;text-align:left;font-weight:bold;"
        td = "padding:3px 10px;border-bottom:1px solid #E5E7EB;vertical-align:top;overflow-wrap:anywhere;"
        head = "".join(f'<th style="{th}">{html.escape(c)}</th>' for c in self.columns)
        body = []
        for k, r in enumerate(self.rows):
            bg = "background:#FAFAFA;" if k % 2 else ""
            body.append("<tr>" + "".join(f'<td style="{td}{bg}text-align:{a};">{html.escape(v)}</td>'
                                         for v, a in zip(r, self.align)) + "</tr>")
        return ('<table style="border-collapse:collapse;font-size:14px;line-height:1.45;margin:4px 0 8px 0;'
                f'font-variant-numeric:tabular-nums;"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>')


def show_table(columns, rows, align=None):
    """表を表示する（Notebook では HTML の表、それ以外は文字の表）。rows の値は表示する文字列のまま使う"""
    table = _Table(columns, rows, align)
    if _in_notebook():
        from IPython.display import display
        display(table)
    else:
        print(repr(table))
'''
