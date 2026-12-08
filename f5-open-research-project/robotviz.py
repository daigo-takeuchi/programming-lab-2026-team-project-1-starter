"""F5：可視化（【教員提供コード】このファイルは編集しなくてよい）

matplotlib は**選択**です。入っていなければ、図の関数は「[スキップ]」と表示して何もしません（文字の表・テキストの関数は常に使える）。

    HAS_MPL                                  : matplotlib が使えるか
    bar_metrics(results, metric, title)      : 手法ごとの指標の棒グラフ（results = {手法: 評価の dict}）
    line_scaling(rows, x, ys, title, logy)   : 入力の規模と時間・状態数の折れ線
    confusion_text(confusion)                : 状態（accept・reject・clarify）の混同行列を文字で表示
    scene_text(world, state)                 : 状態を文字で表示
    draw_scene(world, state, plan=None)      : 登録済みの位置・区間・物体・計画を図にする
    plan_text(plan)                          : 動作系列を番号つきの文字で表示

文字の大きさ・線の太さ・図の大きさは、ほかの課題の visual_style.py（v1.2 Visual Learning Edition）と同じ値を _RC に持ちます。
日本語のフォントがあれば図に使います（インストールはしません）。ないとき（Colab の初期状態など）は、図の中の文字を英数字の部分だけにし（□ にしない）、
元の日本語の題・軸・凡例は図のすぐ上に文字で表示します。描く内容・関数の引数は v1.1 と同じです。
"""

import robotenv

try:
    import matplotlib
    import matplotlib.pyplot as plt
    HAS_MPL = True
except Exception:              # noqa: BLE001
    HAS_MPL = False
    plt = None

STATUSES = ("accept", "reject", "clarify")

# 図の日本語：日本語のフォントがあれば使う（探すだけ。インストールはしない）
_JP_FONTS = ("Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic", "IPAGothic", "IPAPGothic", "Yu Gothic", "Meiryo", "MS Gothic",
             "Hiragino Sans", "TakaoGothic", "VL Gothic")
JP_FONT = None
if HAS_MPL:
    try:
        from matplotlib import font_manager
        _names = {f.name for f in font_manager.fontManager.ttflist}
        JP_FONT = next((n for n in _JP_FONTS if n in _names), None)
    except Exception:          # noqa: BLE001
        JP_FONT = None

# visual_style.SIZES・rc_params と同じ値（文字 14・題 17・軸のラベル 15・目盛 13・凡例 13、DPI 100）
_RC = {"font.size": 14, "axes.titlesize": 17, "axes.labelsize": 15, "xtick.labelsize": 13, "ytick.labelsize": 13,
       "legend.fontsize": 13, "legend.title_fontsize": 14, "figure.dpi": 100, "savefig.dpi": 100, "lines.linewidth": 2.5,
       "lines.markersize": 7, "axes.unicode_minus": False, "axes.titlepad": 10, "legend.framealpha": 0.92,
       "figure.facecolor": "white", "savefig.facecolor": "white"}
if JP_FONT:
    _RC["font.family"] = [JP_FONT, "DejaVu Sans"]
_PENDING = []          # 日本語のフォントがないとき、図の中から外した日本語（役割, 元の文字列）


def _style():
    """共通スタイルの文脈（with の中だけ。matplotlib の既定は変えない）"""
    return matplotlib.rc_context(_RC)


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


def _show(fig):
    """外した日本語を図の上に 1 行で表示してから、図を表示する"""
    if _PENDING:
        print("（図の日本語）" + " ／ ".join(f"{r}：{t}" for r, t in _PENDING))
        _PENDING.clear()
    fig.tight_layout()
    plt.show()
    plt.close(fig)


def _skip(what):
    print(f"[スキップ] matplotlib がないので、{what}の図は描きません（数値は表で確認してください）。")


def bar_metrics(results, metric, title=None):
    if not HAS_MPL:
        return _skip(title or metric)
    names = list(results)
    values = [results[n].get(metric) or 0.0 for n in names]
    with _style():
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar([_t(n, "項目") for n in names], values, color="#4c72b0", edgecolor="#333333")
        ax.set_ylabel(_t(metric, "縦軸"))
        ax.set_ylim(0, max(1.0, max(values) * 1.15))
        ax.set_title(_t(title or metric))
        for i, v in enumerate(values):
            ax.text(i, v, f"{v:.2f}", ha="center", va="bottom", fontsize=12)
        ax.tick_params(axis="x", rotation=20)
        ax.grid(alpha=0.3, axis="y")
        _show(fig)


def line_scaling(rows, x, ys, title=None, logy=False, group=None):
    """rows（dict のリスト）の x に対する ys（列名のリスト）の折れ線。group を指定すると、その列の値ごとに線を分ける"""
    if not HAS_MPL:
        return _skip(title or "規模")
    with _style():
        fig, ax = plt.subplots(figsize=(8, 5))
        groups = {}
        for r in rows:
            groups.setdefault(r.get(group) if group else "", []).append(r)
        n = 0
        for g, rs in groups.items():
            rs = sorted(rs, key=lambda r: r[x])
            for y in ys:
                pts = [(r[x], r[y]) for r in rs if r.get(y) is not None]
                if pts:
                    ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=_t(f"{g} {y}".strip(), "凡例"))
                    n += 1
        ax.set_xlabel(_t(x, "横軸"))
        if logy:
            ax.set_yscale("log")
        ax.grid(alpha=0.3)
        if n:
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=min(n, 3), frameon=True)
        ax.set_title(_t(title or ""))
        _show(fig)


def confusion_text(confusion):
    """confusion = {"accept->reject": 件数, ...} を表で表示（行が正解、列が予測）"""
    print("正解＼予測   " + "  ".join(f"{s:>8}" for s in STATUSES))
    for g in STATUSES:
        print(f"{g:<10}   " + "  ".join(f"{confusion.get(f'{g}->{p}', 0):>8}" for p in STATUSES))


def scene_text(world, state=None):
    print(world.describe())
    print(robotenv.render_state(world, world.initial_state() if state is None else state))


def plan_text(plan):
    if plan is None:
        print("（計画なし）")
        return
    if not plan:
        print("（動作なし：すでに目標を満たしています）")
    for i, a in enumerate(plan):
        print(f"  {i:>2}: {robotenv.format_action(a)}")


def draw_scene(world, state=None, plan=None, title=None):
    if not HAS_MPL:
        return _skip("シーン")
    state = world.initial_state() if state is None else state
    with _style():
        _draw_scene(world, state, plan, title)


def _draw_scene(world, state, plan, title):
    fig, ax = plt.subplots(figsize=(8, 6.5))
    drawn = set()
    for a, nbrs in world.adjacency.items():
        for b, info in nbrs.items():
            key = frozenset((a, b))
            if key in drawn:
                continue
            drawn.add(key)
            pa, pb = world.waypoints[a], world.waypoints[b]
            e = world.edge(a, b)
            style = ":" if info["low"] else "-"
            color = "#d62728" if e["blocked"] else "#999999"
            ax.plot([pa["x"], pb["x"]], [pa["y"], pb["y"]], style, color=color, lw=1.6)
            ax.text((pa["x"] + pb["x"]) / 2, (pa["y"] + pb["y"]) / 2, f"{info['cost']:g}", fontsize=11, color="#555555")
    for w, p in world.waypoints.items():
        mark = "x" if (w in world.blocked_waypoints or not world.in_workspace(w)) else "o"
        ax.plot(p["x"], p["y"], mark, color="#d62728" if mark == "x" else "#333333", ms=8)
        ax.text(p["x"], p["y"] + 0.015, _t(w, "地点"), fontsize=12, ha="center")
    colors = {"red": "red", "blue": "blue", "green": "green"}
    for obj, loc in state.objects:
        if loc == robotenv.GRIPPER:
            p = world.waypoints[state.robot]
        else:
            p = world.locations[loc]
        ax.plot(p["x"], p["y"] - 0.02, "s", ms=10, color=colors.get(world.object_info[obj].get("color"), "gray"))
    r = world.waypoints[state.robot]
    ax.plot(r["x"], r["y"], "^", ms=14, color="orange", label="robot")
    if plan:
        cur = state
        pts = [(r["x"], r["y"])]
        for act in plan:
            try:
                cur, _ = world._apply(cur, act)
            except robotenv.ActionRefused:
                break
            p = world.waypoints[cur.robot]
            pts.append((p["x"], p["y"]))
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", color="orange", lw=3, alpha=0.6, label="plan")
    ax.set_aspect("equal")
    ax.set_title(_t(title or world.name))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2, frameon=True)
    _show(fig)
