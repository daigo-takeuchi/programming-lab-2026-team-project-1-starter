"""F5：可視化（【教員提供コード】このファイルは編集しなくてよい）

matplotlib は**選択**です。入っていなければ、図の関数は「[スキップ]」と表示して何もしません（文字の表・テキストの関数は常に使える）。

    HAS_MPL                                  : matplotlib が使えるか
    bar_metrics(results, metric, title)      : 手法ごとの指標の棒グラフ（results = {手法: 評価の dict}）
    line_scaling(rows, x, ys, title, logy)   : 入力の規模と時間・状態数の折れ線
    confusion_text(confusion)                : 状態（accept・reject・clarify）の混同行列を文字で表示
    scene_text(world, state)                 : 状態を文字で表示
    draw_scene(world, state, plan=None)      : 登録済みの位置・区間・物体・計画を図にする
    plan_text(plan)                          : 動作系列を番号つきの文字で表示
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


def _skip(what):
    print(f"[スキップ] matplotlib がないので、{what}の図は描きません（数値は表で確認してください）。")


def bar_metrics(results, metric, title=None):
    if not HAS_MPL:
        return _skip(title or metric)
    names = list(results)
    values = [results[n].get(metric) or 0.0 for n in names]
    fig, ax = plt.subplots(figsize=(1.4 * len(names) + 2, 3))
    ax.bar(names, values, color="#4c72b0")
    ax.set_ylabel(metric)
    ax.set_ylim(0, max(1.0, max(values) * 1.1))
    ax.set_title(title or metric)
    for i, v in enumerate(values):
        ax.text(i, v, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
    plt.tight_layout()
    plt.show()


def line_scaling(rows, x, ys, title=None, logy=False, group=None):
    """rows（dict のリスト）の x に対する ys（列名のリスト）の折れ線。group を指定すると、その列の値ごとに線を分ける"""
    if not HAS_MPL:
        return _skip(title or "規模")
    fig, ax = plt.subplots(figsize=(6, 3.2))
    groups = {}
    for r in rows:
        groups.setdefault(r.get(group) if group else "", []).append(r)
    for g, rs in groups.items():
        rs = sorted(rs, key=lambda r: r[x])
        for y in ys:
            pts = [(r[x], r[y]) for r in rs if r.get(y) is not None]
            if pts:
                ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=f"{g} {y}".strip())
    ax.set_xlabel(x)
    if logy:
        ax.set_yscale("log")
    ax.legend(fontsize=7)
    ax.set_title(title or "")
    plt.tight_layout()
    plt.show()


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
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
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
            ax.plot([pa["x"], pb["x"]], [pa["y"], pb["y"]], style, color=color, lw=1)
            ax.text((pa["x"] + pb["x"]) / 2, (pa["y"] + pb["y"]) / 2, f"{info['cost']:g}", fontsize=7, color="#555555")
    for w, p in world.waypoints.items():
        mark = "x" if (w in world.blocked_waypoints or not world.in_workspace(w)) else "o"
        ax.plot(p["x"], p["y"], mark, color="#d62728" if mark == "x" else "#333333")
        ax.text(p["x"], p["y"] + 0.015, w, fontsize=7, ha="center")
    colors = {"red": "red", "blue": "blue", "green": "green"}
    for obj, loc in state.objects:
        if loc == robotenv.GRIPPER:
            p = world.waypoints[state.robot]
        else:
            p = world.locations[loc]
        ax.plot(p["x"], p["y"] - 0.02, "s", ms=10, color=colors.get(world.object_info[obj].get("color"), "gray"))
    r = world.waypoints[state.robot]
    ax.plot(r["x"], r["y"], "^", ms=12, color="orange", label="robot")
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
        ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", color="orange", lw=2, alpha=0.6, label="plan")
    ax.set_aspect("equal")
    ax.set_title(title or world.name)
    ax.legend(fontsize=7, loc="lower right")
    plt.tight_layout()
    plt.show()
