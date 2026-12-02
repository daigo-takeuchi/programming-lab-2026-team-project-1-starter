"""Notebook の Stage 3（比較実験）・Stage 4（実ロボットへの展開の考え方）・Stage 5（独自研究・まとめ）。build_notebook.py から呼ぶ（教員用、配布しない）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    stage("Stage 3　比較実験", """
共通の実験 **C1〜C5 は全員**、ルート別の実験は**選んだルートだけ**行います。未実装の関数を使う実験は「[スキップ]」と表示されます。
""")
    chapter("第3.0章　公平な比較のルールと計測の方法", "全員（読む）", "Stage 1",
            "比較の条件をそろえる、時間とメモリの測り方、報告のしかた", "—", "—", "第3.1章")
    md("""
### 公平な比較のルール
1. **同じ入力**（地図・開始・目標・ロボットの半径・近傍）で比べる。乱数を使うアルゴリズムは**複数の seed**（例：10 個）で比べ、成功率と中央値を報告する。
2. **同じ評価**：経路の長さは**ワールド座標 [m]**、衝突は**同じ判定**（is_collision_free と、独立した pathgeometry.verify_path）で確かめる。
3. **到達不能・失敗も結果**として数える（失敗を除いた平均だけを報告しない）。
4. **計測**：`pathbench.measure` で、準備（warmup）の後に複数回測り、**中央値・p95・最大**を報告する。実経過時間（wall）と CPU 時間を区別する。
   メモリ（tracemalloc）は**時間とは別の実行**で測る（tracemalloc は処理を遅くする。Python が確保したメモリだけを数える）。
5. **計算量の指標**も記録する：展開したセルの数・生成した数・待ち行列の最大・木のノードの数・**衝突判定の回数**・再計画の回数。
   これらは PC に左右されないので、時間より再現しやすい。
6. **条件を記録**：Python の版・OS・PC・QUICK の設定・seed。結果は `results/` に CSV で保存する（`pathbench.save_csv`）。
7. RRT の結果を「最短」「最適」と書かない。シミュレーションの結果を「実機でも安全」と書かない。
""")
    md(TEACHER + "　実験の補助（未実装の関数を使う実験は [スキップ] にする。ほかの例外は隠さない）。")
    code('''
def run_experiment(name, fn):
    """fn() を実行する。未実装の関数があれば [スキップ] と表示して None を返す"""
    try:
        result = fn()
    except NotImplementedError:
        print(f"[スキップ] {name}：必要な関数がまだ未実装です。")
        return None
    print(f"[実験完了] {name}")
    return result


ENV_INFO = {"python": platform.python_version(), "os": platform.system(), "quick": QUICK}
REPEATS = 3 if QUICK else 10
SEEDS = list(range(5 if QUICK else 20))
print("計測の条件:", ENV_INFO, "／ 繰り返し:", REPEATS, "／ seed の数:", len(SEEDS))
''')

    # ---------------- C1 ----------------
    chapter("第3.1章　実験 C1：BFS・DFS・Dijkstra 法・A* の比較（RQ1）", "全員", "第1.4〜1.6章",
            "最短性・コスト・展開の数・時間の違い", "C1", "cost・steps・expanded・generated・max_frontier・wall", "第3.2章")
    md(EXPERIMENT + "　tiny・small・legacy の地図で、4 近傍と 8 近傍の両方で比べます（DFS は教員提供の比較の基準 `pathbench.dfs_path`）。")
    code('''
def exp_c1():
    planners = {"DFS": pathbench.dfs_path, "BFS": bfs_path, "Dijkstra": dijkstra_path,
                "A*": lambda g, s, t, conn: astar_path(g, s, t, conn, "manhattan" if conn == 4 else "octile")}
    rows = []
    for name in pathdata.list_maps("small") + pathdata.list_maps("legacy"):
        g, s, t, _ = pathdata.load_map(name)
        for conn in (4, 8):
            for alg, fn in planners.items():
                m = pathbench.measure(fn, g, s, t, conn, repeats=REPEATS)
                r = m["result"]
                rows.append({"map": name, "conn": conn, "alg": alg, "found": r["found"], "cost": r["cost"], "steps": r["steps"],
                             "expanded": r["expanded"], "generated": r["generated"], "max_frontier": r["max_frontier"],
                             "wall_ms_median": m["wall_s"]["median"] * 1e3, "wall_ms_p95": m["wall_s"]["p95"] * 1e3})
    print(pathbench.table(rows))
    print("保存:", pathbench.save_csv(rows, "c1_grid_search").name)
    return rows


C1_ROWS = run_experiment("C1", exp_c1)
''')
    md(THINK + """　（**記入欄**）
1. 4 近傍で BFS と Dijkstra 法のコストは同じですか。8 近傍ではどうですか。理由を、コストの定義から説明してください。
2. DFS の経路の長さと展開の数は、ほかと比べてどうですか。DFS を経路計画に使わない理由は？
3. A* の展開の数が Dijkstra 法より少ないのはなぜですか。少なくならない地図（legacy_maze など）があるとすれば、その理由は？

- 回答：
""")

    # ---------------- C2 ----------------
    chapter("第3.2章　実験 C2：近傍とヒューリスティック（RQ2・RQ4）", "全員", "第1.6章",
            "8 近傍の効果、許容的でないヒューリスティックの影響", "C2", "コストの比（最適との比）・展開の数", "第3.3章")
    md(EXPERIMENT + "　realistic の地図（office・warehouse_large・hospital）の複数の開始・目標の組で、近傍 × ヒューリスティックを比べます。")
    code('''
def exp_c2():
    rows = []
    for name in pathdata.list_maps("realistic"):
        g, _, _, meta = pathdata.load_map(name)
        for qi, (s, t) in enumerate(meta["queries"]):
            for conn in (4, 8):
                best = dijkstra_path(g, s, t, conn)
                for h in ("zero", "manhattan", "euclidean", "octile"):
                    r = astar_path(g, s, t, conn, h)
                    rows.append({"map": name, "query": qi, "conn": conn, "heuristic": h, "found": r["found"],
                                 "cost": r["cost"], "cost_ratio": (r["cost"] / best["cost"]) if best["found"] else None,
                                 "expanded": r["expanded"]})
    agg = []
    for conn in (4, 8):
        for h in ("zero", "manhattan", "euclidean", "octile"):
            sel = [r for r in rows if r["conn"] == conn and r["heuristic"] == h and r["found"]]
            agg.append({"conn": conn, "heuristic": h, "queries": len(sel),
                        "max_cost_ratio": max(r["cost_ratio"] for r in sel),
                        "expanded_median": pathbench.percentile([r["expanded"] for r in sel], 50)})
    print(pathbench.table(agg))
    pathbench.save_csv(rows, "c2_heuristics")
    return rows


C2_ROWS = run_experiment("C2", exp_c2)
''')
    md(THINK + """　（**記入欄**）8 近傍で manhattan を使うと、cost_ratio が 1 をこえる（最適でない）組はありましたか。
なぜそうなるかを「許容的」の定義で説明し、展開の数とのトレードオフを述べてください。

- 回答：
""")

    # ---------------- C3 ----------------
    chapter("第3.3章　実験 C3：ロボットの大きさと狭い通路（RQ3）", "全員", "第1.2章",
            "C 空間の膨張と到達できるか・経路の長さの関係", "C3", "到達・コスト・自由なセルの割合", "第3.4章")
    md(EXPERIMENT + "　通路の幅（1〜9 セル = 0.1〜0.9 m）× ロボットの半径で、到達できるかを調べます（開始・目標は部屋の中央で、壁から 0.45 m）。")
    code('''
def exp_c3():
    radii = [0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]
    rows = []
    for w in range(1, 10):
        g, s, t = pathdata.make_corridor_map(w)
        row = {"width_m": round(w * g.resolution, 2)}
        for rad in radii:
            gi = inflate_obstacles(g, rad)
            ok = gi.is_free(s) and gi.is_free(t) and astar_path(gi, s, t, 8, "octile")["found"]
            row[f"r={rad}"] = "○" if ok else "×"
        rows.append(row)
    print(pathbench.table(rows))
    print("○：到達できる、×：到達できない（開始・目標が膨張した障害物に入る場合を含む）")
    return rows


C3_ROWS = run_experiment("C3", exp_c3)
''')
    md(THINK + """　（**記入欄**）通路の幅 W と、通れる最大の半径の関係を式で表してください（セルの中心で判定していることに注意）。
幅 0.3 m と 0.4 m で結果が同じになるのはなぜですか。理論の条件（W > 2r）と比べて、格子の近似はどちら側（安全側・危険側）に誤差がありますか。

- 回答：
""")

    # ---------------- C4 ----------------
    chapter("第3.4章　実験 C4：地図の大きさと計算資源（RQ5）", "全員", "第1.4〜1.6章",
            "理論計算量と実測の比較、時間とメモリ", "C4", "wall・CPU・tracemalloc のピーク・展開の数", "第3.5章")
    md("""
| アルゴリズム | 時間計算量（V：セルの数、E：辺の数 ≈ 4V か 8V） | 空間計算量 |
| --- | --- | --- |
| BFS | O(V + E) | O(V) |
| Dijkstra 法（二分ヒープ、古い項目を残す） | O((V + E) log V) | O(V + E)（ヒープの古い項目を含む） |
| A*（整合的な h） | 最悪 O((V + E) log V)。展開は Dijkstra 法以下になることが多い | O(V + E) |
| C 空間の膨張（第1.2章） | O(V·k²)（k = ⌈R / res⌉ + 1） | O(V) |

`n × n` の乱数の地図（障害物の密度 0.2）で、n を 2 倍ずつにして測ります。V = n² なので、O(V) なら時間は約 4 倍ずつ増えるはずです。
""")
    md(EXPERIMENT)
    code('''
def exp_c4():
    sizes = [20, 40, 80] if QUICK else [20, 40, 80, 160, 320]
    rows = []
    for n in sizes:
        g, s, t = pathdata.make_random_map(n, n, 0.2, seed=1)
        for alg, fn in (("BFS", lambda: bfs_path(g, s, t, 8)), ("Dijkstra", lambda: dijkstra_path(g, s, t, 8)),
                        ("A*", lambda: astar_path(g, s, t, 8, "octile"))):
            m = pathbench.measure(fn, repeats=REPEATS, memory=True)
            r = m["result"]
            rows.append({"n": n, "V": n * n, "alg": alg, "found": r["found"], "expanded": r["expanded"], "max_frontier": r["max_frontier"],
                         "wall_ms_median": m["wall_s"]["median"] * 1e3, "wall_ms_p95": m["wall_s"]["p95"] * 1e3,
                         "cpu_ms_median": m["cpu_s"]["median"] * 1e3, "peak_kib": m["peak_kib"]})
    print(pathbench.table(rows))
    pathbench.save_csv(rows, "c4_scaling")
    for alg in ("BFS", "Dijkstra", "A*"):
        sel = [r for r in rows if r["alg"] == alg]
        ratios = [round(b["wall_ms_median"] / a["wall_ms_median"], 2) for a, b in zip(sel, sel[1:]) if a["wall_ms_median"] > 0]
        print(f"{alg}: n を 2 倍にしたときの時間の比 {ratios}")
    pathviz.show_series([r["V"] for r in rows if r["alg"] == "BFS"],
                        {alg: [r["wall_ms_median"] for r in rows if r["alg"] == alg] for alg in ("BFS", "Dijkstra", "A*")},
                        "V (cells)", "wall time median [ms]", "C4: scaling", logy=True)
    return rows


C4_ROWS = run_experiment("C4", exp_c4)
''')
    md(THINK + """　（**記入欄**）時間の比は理論（約 4 倍、Dijkstra 法・A* は log の分だけ少し多い）と合っていますか。合わない理由として、
到達不能（探索が早く終わる）・A* の展開の少なさ・小さい n での計測の誤差・キャッシュなどを検討してください。

- 回答：
""")

    # ---------------- C5 ----------------
    chapter("第3.5章　実験 C5：経路の品質と安全（RQ6）", "全員", "第1.2・1.3・1.7章（平滑化は第2E章）",
            "C 空間の有無・平滑化と、長さ・曲がる量・余裕・衝突の関係", "C5", "length・n_turns・total_turn・min_clearance・衝突", "第3.6章")
    md(EXPERIMENT + "　realistic の地図の各組で、半径 0.1 m のロボットについて、(1) 膨張なしの A*、(2) C 空間の A*、(3) (2) のショートカット（実装していれば）を比べます。")
    code('''
def exp_c5():
    RAD = 0.1
    rows = []
    for name in pathdata.list_maps("realistic"):
        g, _, _, meta = pathdata.load_map(name)
        bx, bd = g.boxes(), g.bounds()
        gi = inflate_obstacles(g, RAD)
        cf = lambda p, q: is_collision_free(p, q, bx, bd, RAD)
        for qi, (s, t) in enumerate(meta["queries"]):
            cands = {}
            r0 = astar_path(g, s, t, 8, "octile")
            if r0["found"]:
                cands["A* (no inflation)"] = g.cells_to_points(r0["path"])
            if gi.is_free(s) and gi.is_free(t):
                r1 = astar_path(gi, s, t, 8, "octile")
                if r1["found"]:
                    cands["A* (C-space)"] = g.cells_to_points(r1["path"])
                    try:
                        cands["C-space + shortcut"] = shortcut_path(cands["A* (C-space)"], cf)
                    except NotImplementedError:
                        pass
            for label, pts in cands.items():
                mt = calculate_path_metrics(pts, lambda p: pathgeometry.clearance(p, bx, bd))
                ver = pathgeometry.verify_path(pts, bx, bd, RAD, resolution=g.resolution)
                seg = all(cf(a, b) for a, b in zip(pts, pts[1:]))
                rows.append({"map": name, "query": qi, "path": label, "length_m": mt["length"], "n_turns": mt["n_turns"],
                             "total_turn": mt["total_turn"], "min_clearance": mt["min_clearance"],
                             "safe_segment_check": seg, "safe_verify": ver["ok"]})
    print(pathbench.table(rows))
    pathbench.save_csv(rows, "c5_quality_safety")
    return rows


C5_ROWS = run_experiment("C5", exp_c5)
''')
    md(THINK + """　（**記入欄**）
1. 膨張なしの A* の経路は、半径 0.1 m のロボットで安全ですか。2 つの判定（線分の判定・間隔をあけた検証）の結果は一致しましたか。
2. ショートカットで長さ・曲がる量・最小の余裕はどう変わりましたか。安全と効率のトレードオフを述べてください。

- 回答：
""")

    # ---------------- 計算量のまとめ ----------------
    chapter("第3.6章　理論計算量のまとめ（全員・記入）", "全員", "Stage 1・2",
            "自分の実装の時間・空間計算量を説明する", "—", "—", "ルート別の実験")
    md(WRITE + """

| 関数 | 時間計算量 | 空間計算量 | 根拠（どのループ・どのデータ構造か） |
| --- | --- | --- | --- |
| get_valid_neighbors | | | |
| inflate_obstacles | | | |
| is_collision_free（障害物 B 個） | | | |
| bfs_path | | | |
| dijkstra_path | | | |
| astar_path | | | |
| （Route A）nearest_node・rrt_plan（N ノード・I 回） | | | |
| （Route A）rrt_star_plan（rewire の子孫の更新を含む） | | | |
| （Route B）1 回の再計画・シミュレーション全体 | | | |
| （Route C）select_lookahead_point・1 回の制御 | | | |
""")

    # ---------------- Route A ----------------
    chapter("第3A章　Route A の実験：RRT・RRT*・A* の比較（RQ7・RQ8）", "Route A", "第2A章",
            "成功率・経路の長さ・時間・衝突判定の回数・木の大きさ、くり返しの回数との関係、狭い通路", "A1〜A3",
            "success_rate・cost の中央値・wall・collision_checks・n_nodes", "Stage 5")
    md(EXPERIMENT + "　**A1**：room と office で、RRT・RRT*（seed を変えて）と C 空間の A*（決定的）を比べます。ロボットの半径 0.1 m。"
       "RRT と RRT* の**くり返しの上限は同じ**です（RRT は見つかった時点で終わり、RRT* は上限まで改善を続けます）。")
    code('''
def exp_a1():
    RAD = 0.1
    rows = []
    for name in ("room", "office"):
        g, s, t, _ = pathdata.load_map(name)
        bx, bd = g.boxes(), g.bounds()
        ps, pt = g.cell_to_world(s), g.cell_to_world(t)
        gi = inflate_obstacles(g, RAD)
        m = pathbench.measure(astar_path, gi, s, t, 8, "octile", repeats=REPEATS)
        ra = m["result"]
        pts = g.cells_to_points(ra["path"]) if ra["found"] else None
        rows.append({"map": name, "alg": "A* (C-space)", "runs": 1, "success_rate": 1.0 if ra["found"] else 0.0,
                     "cost_median": pathgeometry.path_length(pts) if pts else None, "wall_ms_median": m["wall_s"]["median"] * 1e3,
                     "collision_checks_median": None, "n_nodes_median": ra["generated"]})
        iters = 1000 if QUICK else 3000
        for alg, fn in (("RRT", rrt_plan), ("RRT*", rrt_star_plan)):
            res = []
            for seed in SEEDS:
                cc = pathbench.CountingCollision(lambda p, q: is_collision_free(p, q, bx, bd, RAD))
                params = {"max_iter": iters, "goal_bias": 0.05, "step": 0.3, "goal_tolerance": 0.3, "gamma": 2.0}
                w0 = time.perf_counter()
                r = fn(ps, pt, bd, cc, params, random.Random(seed))
                wall = time.perf_counter() - w0
                if r["found"]:
                    assert pathgeometry.verify_path(r["path"], bx, bd, RAD, resolution=g.resolution)["ok"], "衝突する経路"
                res.append((r, wall, cc.calls))
            ok = [x for x in res if x[0]["found"]]
            rows.append({"map": name, "alg": alg, "runs": len(res), "success_rate": len(ok) / len(res),
                         "cost_median": pathbench.percentile([x[0]["cost"] for x in ok], 50),
                         "wall_ms_median": pathbench.percentile([x[1] for x in res], 50) * 1e3,
                         "collision_checks_median": pathbench.percentile([x[2] for x in res], 50),
                         "n_nodes_median": pathbench.percentile([x[0]["n_nodes"] for x in res], 50)})
    print(pathbench.table(rows))
    pathbench.save_csv(rows, "a1_rrt_vs_astar")
    return rows


A1_ROWS = run_experiment("A1", exp_a1) if route("A") else None
''')
    md(EXPERIMENT + "　**A2**：RRT* のくり返しの回数を増やすと、経路のコストはどう変わるか（同じ seed で max_iter を変える）。")
    code('''
def exp_a2():
    g, s, t, _ = pathdata.load_map("room")
    bx, bd = g.boxes(), g.bounds()
    iters = [200, 400, 800] if QUICK else [200, 400, 800, 1600, 3200]
    series = {}
    for seed in SEEDS[:3]:
        costs = []
        for n in iters:
            r = rrt_star_plan(g.cell_to_world(s), g.cell_to_world(t), bd, lambda p, q: is_collision_free(p, q, bx, bd, 0.1),
                              {"max_iter": n, "goal_bias": 0.05, "step": 0.3, "goal_tolerance": 0.3, "gamma": 2.0}, random.Random(seed))
            costs.append(r["cost"] if r["found"] else None)
        series[f"seed {seed}"] = costs
        print(f"seed {seed}:", [None if c is None else round(c, 3) for c in costs])
    pathviz.show_series(iters, {k: [math.nan if c is None else c for c in v] for k, v in series.items()},
                        "max_iter", "path cost [m]", "A2: RRT* cost vs iterations")
    return series


A2 = run_experiment("A2", exp_a2) if route("A") else None
''')
    md(EXPERIMENT + "　**A3**：狭い通路（幅 0.3〜0.6 m、半径 0.1 m）で、RRT の成功率はどう変わるか（同じくり返しの上限）。")
    code('''
def exp_a3():
    rows = []
    for w in (3, 4, 6):
        g, s, t = pathdata.make_corridor_map(w)
        bx, bd = g.boxes(), g.bounds()
        succ, iters = 0, []
        for seed in SEEDS:
            r = rrt_plan(g.cell_to_world(s), g.cell_to_world(t), bd, lambda p, q: is_collision_free(p, q, bx, bd, 0.1),
                         {"max_iter": 2000, "goal_bias": 0.05, "step": 0.2, "goal_tolerance": 0.2}, random.Random(seed))
            succ += r["found"]
            iters.append(r["iterations"])
        rows.append({"width_m": w * 0.1, "success_rate": succ / len(SEEDS), "iterations_median": pathbench.percentile(iters, 50)})
    print(pathbench.table(rows))
    return rows


A3_ROWS = run_experiment("A3", exp_a3) if route("A") else None
''')
    md(THINK + """　（**記入欄**）RRT と RRT* と A* を、成功率・長さ・時間・衝突判定の回数で比べ、どんな条件でどれを選ぶべきかを述べてください。
A* の長さ（格子の経路）と RRT* の長さを比べるときの注意（格子の経路は平滑化していない・RRT* は有限のくり返し）も書いてください。

- 回答：
""")

    # ---------------- Route B ----------------
    chapter("第3B章　Route B の実験：再計画の方式の比較（RQ9）", "Route B", "第2B章",
            "方式 × シナリオ、Oracle との差、センサーの範囲・再計画の計算時間", "B1〜B3",
            "到達・衝突・安全停止・時間・再計画の回数と時間・検出の遅れ", "Stage 5")
    md(EXPERIMENT + "　**B1**：5 つのシナリオ × 3 つの方式。Oracle（未来を知る上限）の時間と比べます。")
    code('''
def exp_b1():
    rows = []
    for name in pathdata.list_scenarios():
        sc = pathdata.load_scenario(name)
        o = pathsim.oracle_plan(sc)
        for pol in ("fixed", "on_change", "periodic"):
            log = pathsim.simulate_dynamic(sc, planner_a, update_observed_map, should_replan, replan_route, pol)
            ev = evaluate_dynamic_planner(log)
            rows.append({"scenario": name, "policy": pol, "status": log["status"], "time_steps": ev["time_steps"],
                         "oracle_steps": None if o is None else len(o) - 1, "distance": ev["distance"], "replans": ev["replans"],
                         "replan_ms_max": None if ev["replan_time_max"] is None else ev["replan_time_max"] * 1e3,
                         "latency": ev["detection_latency_mean"], "missed": ev["missed_updates"]})
    print(pathbench.table(rows))
    pathbench.save_csv(rows, "b1_replanning")
    return rows


B1_ROWS = run_experiment("B1", exp_b1) if route("B") else None
''')
    md(EXPERIMENT + "　**B2**：センサーの範囲を変える（dyn_hidden：地図にない壁）。**B3**：地図の大きさと 1 回の再計画の時間。")
    code('''
def exp_b2_b3():
    sc = pathdata.load_scenario("dyn_hidden")
    rows = []
    for rng in (1.0, 2.0, 3.0, 5.0):
        sc2 = dict(sc, sensor_range=rng)
        log = pathsim.simulate_dynamic(sc2, planner_a, update_observed_map, should_replan, replan_route, "on_change")
        ev = evaluate_dynamic_planner(log)
        rows.append({"sensor_range": rng, "status": log["status"], "time_steps": ev["time_steps"], "replans": ev["replans"]})
    print(pathbench.table(rows))
    rows3 = []
    for n in ([20, 40, 80] if QUICK else [20, 40, 80, 160]):
        g, s, t = pathdata.make_random_map(n, n, 0.2, seed=2)
        m = pathbench.measure(replan_route, g, s, t, planner_a, 4, repeats=REPEATS)
        rows3.append({"n": n, "replan_ms_median": m["wall_s"]["median"] * 1e3, "replan_ms_p95": m["wall_s"]["p95"] * 1e3})
    print(pathbench.table(rows3))
    return rows, rows3


B23 = run_experiment("B2・B3", exp_b2_b3) if route("B") else None
''')
    md(THINK + """　（**記入欄**）
1. fixed が安全に止まり（stopped）、on_change が到達したシナリオでは、何が起きていますか。periodic との違いは？
2. Oracle との時間の差は、何が原因ですか（観測の範囲・未来の情報）。Oracle を「達成すべき目標」にしてはいけない理由は？
3. 1 回の再計画の時間が、ロボットの 1 ステップの時間（例：0.1 s）をこえるのは、どのくらいの地図の大きさからですか。

- 回答：
""")

    # ---------------- Route C ----------------
    chapter("第3C章　Route C の実験：経路の追従（RQ10）", "Route C", "第2C章",
            "追従の方法・先読みの距離・観測ノイズ・経路の形（格子の経路と平滑化）", "C 系",
            "到達・時間・最大の誤差・RMS・最大の角速度・衝突", "Stage 5")
    md(EXPERIMENT + "　2 つの追従の方法 × 先読みの距離 × 観測ノイズ（office の 1 つ目の組、C 空間の A* の経路）。")
    code('''
def exp_c_tracking():
    g, _, _, meta = pathdata.load_map("office")
    s, t = meta["queries"][0]
    gi = inflate_obstacles(g, 0.15)
    path = g.cells_to_points(astar_path(gi, s, t, 8, "octile")["path"])
    rows = []
    for noise in (0.0, 0.02):
        for L in (0.15, 0.3, 0.6):
            for name, ctl in (("heading", heading_controller), ("pure_pursuit", pure_pursuit)):
                TP = {"dt": 0.05, "v_max": 0.5, "omega_max": 2.0, "lookahead": L, "goal_tolerance": 0.1, "max_time": 120.0,
                      "radius": 0.1, "noise_std": noise, "k_heading": 2.0}
                tr = pathsim.simulate_tracking(path, ctl, select_lookahead_point, unicycle_step, g.boxes(), g.bounds(), TP, seed=0)
                ev = evaluate_path_tracking(tr, path, TP["goal_tolerance"])
                rows.append({"noise": noise, "lookahead": L, "controller": name, "reached": ev["reached"], "collided": ev["collided"],
                             "time_s": ev["time"], "max_cte": ev["max_cte"], "rms_cte": ev["rms_cte"], "max_abs_omega": ev["max_abs_omega"],
                             "step_ms_p95": pathbench.percentile(tr["step_times"], 95) * 1e3})
    print(pathbench.table(rows))
    pathbench.save_csv(rows, "c_tracking")
    return rows


CT_ROWS = run_experiment("Route C", exp_c_tracking) if route("C") else None
''')
    md(THINK + """　（**記入欄**）先読みの距離を大きくすると、最大の誤差と最大の角速度はどう変わりましたか。角を内側に切ることで、
**障害物に近づく危険**がありますか（C 空間の膨張の余裕と比べる）。計画の段階で、追従のしやすさをどう考えるべきですか。

- 回答：
""")

    # ---------------- Route D ----------------
    chapter("第3D章　（発展）Route D の実験：リンクの太さと関節空間の障害物", "Route D（発展）", "第2D章",
            "作業空間の大きさと C 空間の障害物の割合", "D", "C 空間の障害物の割合・到達", "Stage 5")
    code('''
def exp_d():
    rows = []
    planner_8 = lambda g, a, b, conn: astar_path(g, a, b, conn, "octile")
    for lr in (0.02, 0.05, 0.1, 0.15):
        arm = dict(pathdata.ARM, link_radius=lr)
        r = joint_space_plan((0.3, 0.5), (2.6, -0.5), arm, g_arm.boxes(), g_arm.bounds(), is_collision_free, planner_8, n_bins=24 if QUICK else 48)
        rows.append({"link_radius": lr, "cspace_density": r["cspace"].density(), "found": r["found"]})
    print(pathbench.table(rows))
    return rows


D_ROWS = run_experiment("Route D", exp_d) if route("D") else None
''')

    # ---------------- Pareto ----------------
    chapter("第3.9章　Pareto 分析（発展・どのルートでも）", "発展", "第2E章 pareto_front",
            "複数の指標のトレードオフ", "Pareto", "選んだ指標", "Stage 5")
    md(EXPERIMENT + "　C5 の結果（長さ・曲がる量・余裕）から、各組の Pareto front を求めます（余裕は「大きいほどよい」ので符号を反転）。")
    code('''
def exp_pareto():
    if not C5_ROWS:                     # C5 は共通必須コアの関数が未実装のときだけ [スキップ] になる
        raise NotImplementedError("実験 C5 の結果がありません")
    for key in sorted({(r["map"], r["query"]) for r in C5_ROWS}):
        sel = [dict(r, neg_clearance=-r["min_clearance"]) for r in C5_ROWS if (r["map"], r["query"]) == key and r["safe_segment_check"]]
        front = pareto_front(sel, ["length_m", "total_turn", "neg_clearance"])
        print(key, "安全な経路:", [r["path"] for r in sel], "→ Pareto front:", [sel[i]["path"] for i in front])


run_experiment("Pareto", exp_pareto)
''')

    # ==================================================================
    # Stage 4
    # ==================================================================
    stage("Stage 4　実際のロボットへの展開の考え方（読む・この Starter では実行しない）", """
この Starter は**シミュレーションだけ**です。ROS 2・Nav2・Gazebo・MuJoCo などのインストール、外部のシミュレータの起動、
**実機の接続・動作は行いません**（Run All で実機が動く経路はありません）。将来の発展として、次の対応を理解しておきます。

| この教材 | 実際のロボットのソフトウェア（例：ROS 2 Nav2） |
| --- | --- |
| Occupancy Grid（FREE・OCCUPIED・UNKNOWN） | `nav_msgs/OccupancyGrid`（0〜100 の占有の確率、−1 は不明） |
| C 空間の膨張（inflate_obstacles） | costmap の inflation layer（膨張した範囲にコストの勾配を付ける） |
| A*・Dijkstra 法（格子） | global planner（例：NavFn・Smac Planner） |
| RRT・RRT* | OMPL などのサンプリングに基づく計画のライブラリ |
| 観測と再計画（Route B） | センサー（LiDAR など）による costmap の更新と、一定の周期での再計画 |
| Pure Pursuit（Route C） | controller（例：Regulated Pure Pursuit） |
| 衝突の検証 | collision monitor・速度の制限・非常停止（**ハードウェアの安全装置が別に必要**） |

**実機で試す場合の条件**（将来）：教員の確認と許可・監督の下でのみ。速度を十分に下げ、非常停止を手の届く所に置き、人の近くで動かさない。
**シミュレーションの結果がよくても、センサーの誤差・遅れ・滑り・地図の古さがあるので、実機の安全は保証されません。**
""")

    # ==================================================================
    # Stage 5
    # ==================================================================
    stage("Stage 5　独自研究・まとめ", """
Stage 3 の結果をもとに、**チームの Research Question** を立てて、追加の実験と考察を行います。
""")
    chapter("第5.1章　Research Questions（例）", "全員", "Stage 3", "研究の問いを立てる", "—", "—", "第5.2章")
    md("""
| RQ | 問い | 主な実験 | 対象 |
| --- | --- | --- | --- |
| RQ1 | Occupancy Grid の上で、BFS・Dijkstra 法・A* は最短性と展開の数でどう違うか | C1 | 全員 |
| RQ2 | 4 近傍と 8 近傍（角のすり抜けの禁止）で、経路のコスト・曲がる量はどう変わるか | C1・C2 | 全員 |
| RQ3 | ロボットの大きさ（C 空間の膨張）と通路の幅は、到達できるか・経路の長さにどう影響するか | C3 | 全員 |
| RQ4 | ヒューリスティックの許容性は、最適性と展開の数にどう影響するか | C2 | 全員 |
| RQ5 | 地図の大きさに対して、実測の時間・メモリは理論計算量とどれだけ一致するか | C4 | 全員 |
| RQ6 | 格子の経路は連続空間で安全か。平滑化は安全と効率をどう交換するか | C5 | 全員 |
| RQ7 | RRT・RRT*・A* は、成功率・経路の長さ・計算時間・衝突判定の回数でどう違うか | A1・A2 | Route A |
| RQ8 | 狭い通路は、サンプリングに基づく計画の成功率をどう下げるか | A3 | Route A |
| RQ9 | 動的な環境で、再計画の方式は到達率・安全・時間をどう変えるか。Oracle との差は何で決まるか | B1〜B3 | Route B |
| RQ10 | 計画した経路は、速度・角速度の制限のあるロボットがたどれるか。追従の方法・先読みの距離の影響は | C 系 | Route C |
| RQ11 | 作業空間の障害物は関節空間でどんな形になるか。複数の指標のトレードオフ（Pareto）は | D・Pareto | 発展 |

独自の RQ の例：地図の解像度（0.05 m・0.1 m・0.2 m）と計画の精度・時間、コストに障害物との距離を加えた A*（安全な経路）、
双方向探索、Jump Point Search、RRT-Connect、D* Lite（増分の再計画）、速度の制限を考えた経路の時間の評価 など。
""")
    md(WRITE + """

### 第5.2章　チームの研究
- **選んだルート**：
- **Research Question**（1〜2 個）：
- **仮説**：
- **実験の条件**（地図・ロボットの半径・近傍・seed・繰り返し・QUICK）：
- **結果**（表・図。`results/` の CSV の名前）：
- **考察**（仮説は支持されたか・条件による違い・トレードオフ）：
- **限界**（シミュレーションと実機の違い・地図が人工であること・計測の誤差）：
- **今後の課題**：
""")
    md(WRITE + """

### 第5.3章　生成 AI の利用の記録（AI_LEARNING_GUIDE.md を参照）
| 日付 | 使った場面 | 質問の要約 | 自分で確かめたこと（テスト・手計算） |
| --- | --- | --- | --- |
| | | | |
""")
    md(TEACHER + "　最後に、すべての動作確認の集計を表示します（[NG]・[エラー] があれば、その関数を見直してください）。")
    code('''
summary()
''')
