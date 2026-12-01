"""Notebook の Stage 3（比較評価）・Stage 4（MuJoCo・実機）・Stage 5（独自研究）。build_notebook.py から呼ぶ（教員用、配布しない）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    stage("Stage 3　比較評価：計算量・計算資源・タスク性能・制御性能", """
**選んだルートの節が必須**です。比較の約束：同じ入力データ・乱数の seed・初期状態・目標・コスト・制約・実行環境・計測の方法にそろえる。
索引の構築・検索・計画・通信・シミュレーション・制御器の計算の時間を**分けて**測る。失敗した実行を 0 秒として扱わない。到達不能・拒否を
成功として扱わない。目的関数が違う手法を比べるときは、その違いを書く。**単一の恣意的な総合スコアだけで優劣を決めない**（Pareto 分析）。""")
    chapter("第3.0章　理論計算量の一覧", "全員（読む）", "—", "入力サイズの定義・時間計算量と空間計算量・最悪と平均", "—", "—", "選んだルートの節")
    md("""
| アルゴリズム | 入力サイズ | 時間計算量（この教材の実装） | 空間計算量 |
| --- | --- | --- | --- |
| 正規化・ルールベース | L：文字数、K：辞書の語の数、M：語の長さ | O(L)・最悪 O(K·L·M)（部分文字列の照合） | O(L) |
| 編集距離 | m・n：文字数 | O(mn) | O(min(m, n))（2 行） |
| TF-IDF の構築・検索 | G：n-gram の総数、N：候補の数、k：成分の数 | 構築 O(G)、検索 O(N·k)（全候補と比較） | O(G) |
| BFS | V：状態、E：遷移 | O(V + E) | O(V) |
| Dijkstra 法（二分ヒープ、遅延削除） | 同上 | O((V + E) log V) | O(V + E)（ヒープ） |
| A* | 同上 | 最悪は Dijkstra 法と同じ。h の質で展開数が変わる | 同上 |
| 全探索（順序） | n：タスク | O(n!·n) | O(n) |
| ビット DP（順序） | n | O(2ⁿ·n²) | O(2ⁿ·n) |
| PID | — | O(1)（積和 3） | O(1)（積分・前の誤差） |
| LQR（オンライン） | n：状態、m：入力 | O(n·m)（ゲインの事前計算は別） | O(n·m) |
| ANN の順伝播 | 層の大きさ n_l | O(Σ n_l·n_(l+1)) | パラメータ O(Σ n_l·n_(l+1))、状態なし |
| RNN の状態更新 | H：隠れ、n_in | O(H·n_in + H²) | パラメータ O(H² + H·n_in)、状態 O(H) |
| SNN の膜電位の更新 | N：ニューロン、K：内部ステップ | O(K·N) | 状態 O(N)（膜電位） |
| SNN のシナプス入力（密） | N | O(K·N²)（発火によらない） | O(N²) |
| SNN のシナプス入力（イベント駆動） | S：発火の数、f：出る結合の平均 | O(K·N + S·f)（イベントの管理の手間が加わる） | O(結合の数) |
| SNN の出力のデコード | N・n_out | O(N·n_out) | O(N·n_out) |

**SNN の計算量が常に ANN より小さいとは限りません**（K 倍の内部ステップ、発火率・結合密度しだい）。状態の次元・出力の次元・ニューロンの数・結合の数・
内部ステップの数・発火の数・シナプスのイベントの数を区別して書いてください。
""")

    # ==================================================================
    # 3A
    # ==================================================================
    chapter("第3A章　Route A の比較実験", "Route A の必須", "コア ＋ 第2A章", "認識性能・汎化・計算量の比較", "実験 A1・A2・A3",
            "exact_match・safe_refusal_rate・balanced_score・時間（中央値）", "第3P章・Stage 5")
    md(EXPERIMENT + """　**実験 A1：Rule-based・Edit distance・TF-IDF の基本比較（RQ2）**・**実験 A2：未知の表現への汎化と閾値（RQ2）**""")
    code('''
if route("A"):
    INDEX = run_if_implemented(build_tfidf_index, [c["text"] for c in CANDIDATES], 2)
    EDIT_THRESHOLD, TFIDF_THRESHOLD = 0.6, 0.5
    if INDEX is not None:
        INTERPRETERS["edit"] = lambda t: retrieve_command(t, CANDIDATES, INDEX, "edit", EDIT_THRESHOLD)
        INTERPRETERS["tfidf"] = lambda t: retrieve_command(t, CANDIDATES, INDEX, "tfidf", TFIDF_THRESHOLD)
    RES_A1 = run_interpreters(BENCH)
    GOLD = [it["expected"] for it in BENCH]
    M_A1 = {}
    for name, (preds, times) in RES_A1.items():
        m = run_if_implemented(evaluate_predictions, preds, GOLD)
        if m:
            M_A1[name] = dict(m, method=name, median_us=statistics.median(times) * 1e6)
    robotbench.table(list(M_A1.values()), ["method", "exact_match", "status_accuracy", "intent_accuracy", "object_accuracy", "destination_accuracy",
                                           "safe_refusal_rate", "false_acceptance_rate", "false_refusal_rate", "balanced_score", "median_us"], "実験 A1：Benchmark 全体")
    for name, (preds, _) in RES_A1.items():
        by = robotbench.evaluate_groups(evaluate_predictions, BENCH, preds, "lang")
        print(f"  {name} 言語ごと: " + "、".join(f"{k} {v['exact_match']:.2f}（{v['n']} 件）" for k, v in by.items()))
        by = robotbench.evaluate_groups(evaluate_predictions, BENCH, preds, "category")
        robotbench.table([dict(v, category=k) for k, v in by.items()], ["category", "n", "exact_match", "safe_refusal_rate", "false_acceptance_rate"],
                         f"実験 A2：{name}（category ごと）")
    if INDEX is not None:
        sweep = []
        for method in ("edit", "tfidf"):
            for th in (0.3, 0.5, 0.7, 0.9):
                m = evaluate_predictions([retrieve_command(it["text"], CANDIDATES, INDEX, method, th) for it in BENCH], GOLD)
                sweep.append(dict(m, method=method, threshold=th))
        robotbench.table(sweep, ["method", "threshold", "accept_exact_match", "safe_refusal_rate", "false_acceptance_rate", "balanced_score"],
                         "実験 A2：閾値と受理・拒否のバランス")
        robotviz.bar_metrics(M_A1, "balanced_score", "実験 A1：balanced_score")
''')
    md(EXPERIMENT + """　**実験 A3：解釈の計算量（RQ3）**　命令候補の数 N（人工の候補）と命令の長さ L を変えて 5 回の中央値。**索引の構築は検索の時間に含めず、別に測る。**""")
    code('''
if route("A") and implemented(build_tfidf_index, ["ab"], 2):
    rows_a3 = []
    QUERY = "put the red block in the right bin please"
    for n in (50, 100, 200, 400, 800):
        cands = robotbench.synthetic_candidates(n, seed=1)
        build = robotbench.measure(build_tfidf_index, [c["text"] for c in cands], 2, repeat=3)
        row = {"N": n, "build_tfidf_ms": build["median"] * 1000}
        for method in ("tfidf", "edit"):
            row[f"{method}_query_ms"] = robotbench.measure(retrieve_command, QUERY, cands, build["result"], method, 0.0, repeat=5)["median"] * 1000
        row["rule_ms"] = robotbench.measure(rule_based_interpret, QUERY, LEX, repeat=5)["median"] * 1000
        rows_a3.append(row)
    robotbench.table(rows_a3, ["N", "build_tfidf_ms", "tfidf_query_ms", "edit_query_ms", "rule_ms"], "実験 A3a：命令候補の数 N")
    rows_a3b = []
    for L in (20, 40, 80, 160, 320):
        q = robotbench.synthetic_command(L, seed=2)
        rows_a3b.append({"L": L, "edit_pair_ms": robotbench.measure(levenshtein_distance, q, q[::-1], repeat=5)["median"] * 1000,
                         "rule_ms": robotbench.measure(rule_based_interpret, q, LEX, repeat=5)["median"] * 1000})
    robotbench.table(rows_a3b, ["L", "edit_pair_ms", "rule_ms"], "実験 A3b：命令の長さ L（編集距離は O(L²) の予想）")
''')
    md(THINK + "　未知の言い換え・辞書にない語で、各手法の正答率はどう違いますか。検索型が認識できない命令を既知の命令に**無理に分類する**危険と、閾値の役割を説明してください。L を 2 倍にすると編集距離の時間は約何倍になりましたか。")
    md(WRITE + "\n\n（考察）")

    # ==================================================================
    # 3B
    # ==================================================================
    chapter("第3B章　Route B の比較実験", "Route B の必須", "コア ＋ 第2B章", "Template・BFS・Dijkstra・A*、順序の最適化",
            "実験 B1・B2・B3", "到達・動作数・コスト・展開数・時間・合計コスト", "第3P章・Stage 5")
    md(EXPERIMENT + """　**実験 B1：Template・BFS・Dijkstra 法・A\\*（RQ4）**・**実験 B2：規模（A* を含む）**""")
    code('''
if route("B"):
    rows_b1 = []
    HAS_TEMPLATE = implemented(template_plan, {"intent": "home"}, T0, TINY_W)
    HAS_ASTAR = implemented(astar_plan, "G", isG, G1, lambda s: 0.0)
    for scene, t in PLAN_CASES:
        w = robotenv.load_world(scene)
        label = f"{scene}:{t.get('object', 'home')}→{t.get('destination', '-')}"
        if HAS_TEMPLATE:
            rows_b1.append(dict(robotbench.run_template(template_plan, w, t), case=label, method="template"))
        for name, planner in PLANNERS.items():
            rows_b1.append(dict(robotbench.run_planner(planner, w, t), case=label, method=name))
        if HAS_ASTAR:
            rows_b1.append(dict(robotbench.run_planner(astar_plan, w, t, heuristic=w.heuristic(t)), case=label, method="astar"))
    robotbench.table(rows_b1, ["case", "method", "reaches_goal", "n_actions", "cost", "expanded", "generated", "time_s"], "実験 B1")
    if HAS_ASTAR:
        rows_b2 = []
        for n_side in (4, 6, 8, 10):
            w = robotenv.make_scaled_world(n_side, 1, 0, seed=0)
            t = PP("red_block", "right_bin")
            for name, planner, kw in [(n, p, {}) for n, p in PLANNERS.items()] + [("astar", astar_plan, {"heuristic": w.heuristic(t)})]:
                rows_b2.append(dict(robotbench.run_planner(planner, w, t, max_expansions=50_000, **kw), waypoints=len(w.waypoints), method=name))
        robotbench.table(rows_b2, ["waypoints", "method", "found", "cost", "expanded", "max_frontier", "time_s"], "実験 B2：規模と展開数")
''')
    md(EXPERIMENT + """　**実験 B3：複数タスクの順序（RQ8）**　人工のコスト行列（非対称）で、入力順・Greedy・全探索（8 まで）・DP（12 まで、発展）・2-opt（発展）を比べます。
最後に basic シーンで、**事前計算したタスク間のコスト**（近似、計画 n + n(n−1) 回）と、**順序どおりに毎回計画した実際のコスト**（計画 n 回）を比べます。""")
    code('''
if route("B") and implemented(nearest_neighbor_task_order, [1.0], [[0.0]]):
    rows_b3 = []
    for n in (4, 6, 8, 10, 12):
        s, c = robotbench.random_cost_matrix(n, seed=n)
        row = {"n": n, "input_order": robotbench.order_cost(list(range(n)), s, c)}
        for name, f, limit in (("greedy", nearest_neighbor_task_order, 99), ("exhaustive", exhaustive_task_order, robotbench.EXHAUSTIVE_LIMIT),
                               ("dp", dp_task_order, robotbench.DP_LIMIT)):
            if n > limit or not implemented(f, [1.0], [[0.0]]):
                continue
            m = robotbench.measure(f, s, c, repeat=3, warmup=0)
            row[name], row[name + "_ms"] = robotbench.order_cost(m["result"], s, c), m["median"] * 1000
        if implemented(two_opt_task_order, [0], [1.0], [[0.0]]):
            row["greedy+2opt"] = robotbench.order_cost(two_opt_task_order(nearest_neighbor_task_order(s, c), s, c), s, c)
        rows_b3.append(row)
    robotbench.table(rows_b3, ["n", "input_order", "greedy", "greedy+2opt", "exhaustive", "dp", "greedy_ms", "exhaustive_ms", "dp_ms"], "実験 B3：順序の手法")
    tasks3 = [PP("red_block", "right_bin"), PP("blue_block", "left_bin"), PP("green_block", "center_bin")]
    if "dijkstra" in PLANNERS:
        sc, cm = robotbench.task_costs(BASIC, tasks3, dijkstra_plan)
        for name, order in (("入力順", [0, 1, 2]), ("greedy", nearest_neighbor_task_order(sc, cm))):
            print(f"basic 3 タスク {name} {order}：事前計算の合計 {robotbench.order_cost(order, sc, cm):.1f}、"
                  f"毎回計画した実際のコスト {robotbench.execute_in_order(BASIC, tasks3, order, dijkstra_plan):.1f}")
''')
    md(THINK + "　Template が失敗し探索が成功する条件、A* の展開数が減る理由、全探索が使えなくなる n とその理由（階乗・指数の増加）を説明してください。")
    md(WRITE + "\n\n（考察）")

    # ==================================================================
    # 3E
    # ==================================================================
    chapter("第3E章　Route E：制御器の比較実験", "Route E の必須", "plant_step・pid_step・lqr_step・evaluate_controller・第2N章",
            "PID・LQR・ANN・SNN の制御性能・頑健性・リアルタイム性・計算資源", "実験 E1〜E7",
            "RMSE・定常偏差・オーバーシュート・整定時間・回復時間・制御入力・飽和率・成功・1 回の時間（中央値・p95・最大）・締め切り超過率・メモリ・演算数",
            "第3F章・第3P章・Stage 4")
    md("""
**共通の条件**：制御対象 `robotcontrol.PLANT_DEFAULT`、制御周期 10 ms（E6 を除く）、飽和 ±1 N·m（共通の Controller）、初期状態 (0, 0)、
評価のパラメータ `EVAL_PARAMS`。ANN と SNN はニューロンの数を同じにし（`NN_CONFIG`）、同じ学習データで出力層を学習しています（第2N章）。
PID のゲインは手で調整した値、LQR のゲインは Q・R から計算した値で、**調整の手間と条件が違う**ことに注意してください。
**時間は制御器の step だけ**（物理の積分・記録・可視化は含めない）。**通常の Python・Windows・WSL での計測は、ハードリアルタイム性の保証ではありません。**
""")
    code('''
EVAL_PARAMS = {"band": 0.02, "ss_window": 0.2, "tol": 0.02, "initial": 0.0}
CONTROL_BUDGET = 0.2      # 制御周期のうち、制御器の計算に使ってよい割合（締め切り）


def make_controllers(period=0.01, nets=None, keep_state=False):
    """選んだ関数で作れる制御器の dict（名前 → 作る関数）。未実装のものは含めない"""
    nets = NETS if nets is None else nets
    K = GAINS_FILE["lqr"].get(f"{period:g}", GAINS_FILE["lqr"]["0.01"])["K"]
    out = {}
    if implemented(pid_step, 0.0, {"integral": 0.0, "prev_error": None}, GAINS, 0.1):
        out["PID"] = lambda: robotcontrol.PIDController(pid_step, GAINS_FILE["pid"], period=period)
    if implemented(lqr_step, [0.0, 0.0], [0.0, 0.0], [[1.0, 1.0]]):
        out["LQR"] = lambda: robotcontrol.LQRController(lqr_step, K, period=period)
    if nets.get("ANN") is not None:
        out["ANN"] = lambda: robotcontrol.ANNController(ann_forward, nets["ANN"], period=period)
    if nets.get("SNN") is not None:
        out["SNN"] = lambda: robotcontrol.SNNController(snn_step, decode_spikes, nets["SNN"][0], nets["SNN"][1], keep_state=keep_state, period=period)
    return out


def run_control(scenario, controllers=None, period=0.01, label=None):
    rows = []
    for name, make in (controllers or make_controllers(period)).items():
        ctrl = make()
        tr = robotcontrol.simulate(plant_step, ctrl, scenario, period=period)
        m = evaluate_controller(tr, dict(EVAL_PARAMS, event_time=robotcontrol.SCENARIOS[scenario].get("event_time")))
        t = robotcontrol.timing_summary(tr["step_times"], period, CONTROL_BUDGET)
        rows.append(dict(m, **{k: t[k] for k in ("median_us", "p95_us", "max_us", "deadline_miss_rate")}, controller=name,
                         scenario=label or scenario, period=period, trace=tr))
    return rows


E_READY = route("E") and implemented(plant_step, [0.0, 0.0], 0.0, robotcontrol.PLANT_DEFAULT, 0.001) and \\
    implemented(evaluate_controller, {"t": [0.0], "theta": [0.0], "ref": [0.0], "u": [0.0], "saturated": [False], "diverged": False, "period": 0.01}, EVAL_PARAMS)
COLS_E = ["scenario", "controller", "success", "rmse", "steady_state_error", "overshoot_pct", "settling_time", "recovery_time",
          "control_effort", "saturation_rate", "median_us", "p95_us"]
''')
    md(EXPERIMENT + """　**実験 E1：一定の目標角度（0.5 rad）への収束**・**E2：時間変化する目標（サイン波）への追従**・**E3：外乱（1.5 s に 0.8 N·m・50 ms）からの回復**""")
    code('''
if E_READY:
    rows_e1 = run_control("step") + run_control("sine") + run_control("disturbance")
    robotbench.table(rows_e1, COLS_E, "実験 E1〜E3")
    robotviz.line_scaling([{"t": t, "theta": th, "c": r["controller"]} for r in rows_e1 if r["scenario"] == "step"
                           for t, th in zip(r["trace"]["t"], r["trace"]["theta"])], "t", ["theta"], "実験 E1：θ の時間変化", group="c")
''')
    md(EXPERIMENT + """　**実験 E4：慣性・摩擦の変化と非線形性**（設計に使ったモデルと違う制御対象。gravity は重力 g_l = 0.3 N·m を含む非線形モデルで、
LQR・ANN・SNN の設計・学習に使った線形モデル（重力なし）と違う）・**E5：センサーノイズ**""")
    code('''
if E_READY:
    rows_e4 = []
    for sc in ("inertia_x0.5", "inertia_x2", "friction_x4", "gravity", "noise"):
        rows_e4 += run_control(sc)
    robotbench.table(rows_e4, COLS_E, "実験 E4・E5：条件の変化")
''')
    md(EXPERIMENT + """　**実験 E6：制御周期とリアルタイム性**　制御周期 2・5・10・20 ms。LQR は周期ごとのゲイン、PID は同じゲイン、ANN・SNN は 10 ms の LQR を
模倣したまま（**条件が違う**ことに注意）。1 回の step の時間の中央値・p95・最大と、締め切り（周期 × CONTROL_BUDGET）を超えた割合。""")
    code('''
if E_READY:
    rows_e6 = []
    for period in (0.002, 0.005, 0.01, 0.02):
        rows_e6 += run_control("step", make_controllers(period), period=period, label=f"step@{period * 1000:g}ms")
    robotbench.table(rows_e6, ["scenario", "controller", "success", "rmse", "settling_time", "median_us", "p95_us", "max_us", "deadline_miss_rate"],
                     "実験 E6：制御周期")
''')
    md(EXPERIMENT + """　**実験 E7：制御器の規模と計算資源**　ニューロンの数 N と内部ステップの数 K を変え、ANN・SNN の制御性能と、1 回の計算の時間・メモリ
（tracemalloc：Python が確保したメモリの最大値。C で書かれたライブラリのメモリは含まない）・パラメータの数・スパイク数を比べます。
演算数は Route F の estimate_operation_count が実装されていれば表示します。**演算数・発火数は消費電力の実測ではありません。**""")
    code('''
if E_READY:
    rows_e7 = []
    HAS_EOC = implemented(estimate_operation_count, "pid", {})
    for n, K in ((8, 20), (16, 20), (32, 20), (64, 20), (32, 10), (32, 40)):
        nets = train_networks(n=n, K=K, quiet=True)
        for name, make in make_controllers(nets=nets).items():
            if name in ("PID", "LQR") and (n, K) != (32, 20):
                continue
            ctrl = make()
            tr = robotcontrol.simulate(plant_step, ctrl, "step")
            m = evaluate_controller(tr, EVAL_PARAMS)
            prof = robotcontrol.profile_calls(lambda x: ctrl.step(x, (0.5, 0.0)), [(0.1 * i, 0.0) for i in range(5)], repeat=5)
            row = dict(m, controller=name, N=n if name in ("ANN", "SNN") else "-", K=K if name == "SNN" else "-",
                       parameters=ctrl.resources()["parameters"], median_us=prof["median_us"], p95_us=prof["p95_us"], peak_bytes=prof["peak_bytes"],
                       spikes_per_step=round(ctrl.totals["spikes"] / max(1, ctrl.totals["calls"]), 1) if name == "SNN" else "-")
            if HAS_EOC:
                dims = {"PID": ("pid", {}), "LQR": ("lqr", {"n_state": 2, "n_input": 1}), "ANN": ("ann", {"layers": [2, n, 1]}),
                        "SNN": ("snn_dense", {"n_in": 2, "n_neurons": n, "n_out": 1, "K": K, "recurrent": False})}[name]
                row.update(estimate_operation_count(*dims))
            rows_e7.append(row)
    robotbench.table(rows_e7, ["controller", "N", "K", "success", "rmse", "steady_state_error", "parameters", "mac", "neuron_updates",
                               "spikes_per_step", "median_us", "p95_us", "peak_bytes"], "実験 E7：規模と計算資源")
''')
    md(THINK + """
1. 重力のある条件（E4 gravity）で、PID と LQR・ANN・SNN の定常偏差が違うのはなぜですか（積分の有無、設計モデルとの違い）。
2. SNN の内部ステップ K を増やすと、制御性能と計算の時間はどう変わりましたか。「同じニューロンの数」の比較は公平ですか。
3. 締め切りを超えた割合は、制御周期と制御器の種類でどう変わりましたか。この計測がハードリアルタイム性の保証ではない理由は？
""")
    md(WRITE + "\n\n（考察）")

    # ==================================================================
    # 3F
    # ==================================================================
    chapter("第3F章　Route F：神経回路の情報処理と計算資源効率", "Route F の必須", "第2N章 ＋ 第2F章",
            "密行列とイベント駆動、ANN・RNN・SNN の回路の形式、3 種類の公平な比較、SNN のパラメータ", "実験 F1〜F4",
            "理論の演算数・シナプスイベントの数・発火率・1 回の時間・メモリ・開ループの誤差", "第3P章・Stage 5")
    md(EXPERIMENT + """　**実験 F1：密行列とイベント駆動のシナプス**　ニューロンの数 N・結合密度・発火率（バイアスの大きさで変える）を変え、同じ電流（発火数）に
なることを確かめてから、時間とシナプスの演算・イベントの数を比べます。理論の演算数（密 K·N²、イベント駆動は発火の数 × 出る結合の数）と
実測の時間の違い（イベントの管理・膜電位の更新・Python のオーバーヘッド）を考えます。NumPy があれば、NumPy の密行列の計算（`robotneuro.dense_synapse_numpy`）も比べます。""")
    code('''
F_READY = route("F") and implemented(event_driven_synapse, [0], {"adjacency": [[]]}) and NETS.get("SNN") is not None
if F_READY:
    rows_f1 = []
    xs = EVAL["x"][:8]
    syns = [("dense", robotneuro.dense_synapse), ("event", event_driven_synapse)]
    if robotneuro.numpy_available():
        syns.append(("dense_numpy", robotneuro.dense_synapse_numpy))
    for n in (32, 64, 128):
        for density in (0.05, 0.3, 1.0):
            for bias in (1.5, 6.0, 20.0):
                net = robotneuro.init_snn(2, n, seed=3, density=density, bias=bias, rec_weight=0.05)
                results = {}
                for name, syn in syns:
                    counts_all, events, spikes = [], 0, 0
                    prof = robotcontrol.profile_calls(lambda x: snn_step(x, net, None, syn), xs, repeat=1)
                    for x in xs:
                        c, _, st = snn_step(x, net, None, syn)
                        counts_all.append(c); events += st["synaptic_events"]; spikes += st["spikes"]
                    results[name] = counts_all
                    rows_f1.append({"N": n, "density": density, "bias": bias, "synapse": name, "rate": spikes / len(xs) / (n * net["K"]),
                                    "syn_ops_per_step": events / len(xs), "median_us": prof["median_us"], "peak_bytes": prof["peak_bytes"]})
                assert all(results[k] == results["dense"] for k in results), "イベント駆動と密行列の発火数が違います"
    robotbench.table(rows_f1, ["N", "density", "bias", "synapse", "rate", "syn_ops_per_step", "median_us", "peak_bytes"], "実験 F1：密行列とイベント駆動")
''')
    md(EXPERIMENT + """　**実験 F2・F3：ANN・RNN・SNN と 3 種類の公平な比較**（開ループ：評価データでの模倣の誤差）

- **条件 A**：同じニューロンの数（N = 32）で比べる。**同じ数でも、計算量・表現能力が同じとは限りません**（SNN は K 回の内部ステップ、RNN は再帰の重み）。
- **条件 B**：同程度の性能（評価データの RMSE ≤ 目標）を達成する**最小の規模**の計算資源を比べる。
- **条件 C**：同程度の計算資源（演算数 mac + neuron_updates ≤ 予算）で達成できる性能を比べる。
""")
    code('''
def nn_candidates(n, K=NN_CONFIG["K"]):
    """規模 n の ANN・RNN・SNN の (名前, 予測の関数, 演算数) のリスト。学習も行う（未実装のものは除く）"""
    out = []
    nets = train_networks(n=n, K=K, quiet=True)
    if nets["ANN"] is not None:
        out.append(("ANN", lambda x, L=nets["ANN"]: ann_forward(x, L)[0], estimate_operation_count("ann", {"layers": [2, n, 1]})))
    if implemented(rnn_step, [0.0], [0.0], {"W_x": [[0.0]], "W_h": [[0.0]], "b": [0.0]}):
        rp = robotneuro.init_rnn(2, n, seed=1)
        ro = robotneuro.train_rnn_readout(rnn_step, rp, TRAIN)
        out.append(("RNN", lambda x, rp=rp, ro=ro: sum(w * h for w, h in zip(ro["w"], rnn_step(x, [0.0] * n, rp))) + ro["b"],
                    estimate_operation_count("rnn", {"n_in": 2, "n_hidden": n, "n_out": 1})))
    if nets["SNN"] is not None:
        net, ro = nets["SNN"]
        out.append(("SNN", lambda x, net=net, ro=ro: decode_spikes(snn_step(x, net, None)[0], K, ro),
                    estimate_operation_count("snn_dense", {"n_in": 2, "n_neurons": n, "n_out": 1, "K": K, "recurrent": False})))
    return out


if F_READY:
    core_eval = {"x": [x for x, e in zip(EVAL["x"], EVAL["extrapolation"]) if not e], "u": [u for u, e in zip(EVAL["u"], EVAL["extrapolation"]) if not e]}
    rows_f2 = []
    for n in (8, 16, 32, 64, 128):
        for name, pred, ops in nn_candidates(n):
            err = robotneuro.readout_error(pred, core_eval)
            prof = robotcontrol.profile_calls(pred, core_eval["x"][:10], repeat=3)
            rows_f2.append({"model": name, "N": n, "rmse": err["rmse"], "mac": ops["mac"], "neuron_updates": ops["neuron_updates"],
                            "ops": ops["mac"] + ops["neuron_updates"], "median_us": prof["median_us"], "peak_bytes": prof["peak_bytes"]})
    robotbench.table([r for r in rows_f2 if r["N"] == 32], ["model", "N", "rmse", "mac", "neuron_updates", "median_us", "peak_bytes"], "条件 A：N = 32")
    TARGET_RMSE, OPS_BUDGET = 0.15, 2000
    best_b = {}
    for r in sorted(rows_f2, key=lambda r: r["N"]):
        if r["rmse"] <= TARGET_RMSE and r["model"] not in best_b:
            best_b[r["model"]] = r
    robotbench.table(list(best_b.values()), ["model", "N", "rmse", "ops", "median_us", "peak_bytes"], f"条件 B：RMSE ≤ {TARGET_RMSE} を達成する最小の規模")
    best_c = {}
    for r in rows_f2:
        if r["ops"] <= OPS_BUDGET and (r["model"] not in best_c or r["rmse"] < best_c[r["model"]]["rmse"]):
            best_c[r["model"]] = r
    robotbench.table(list(best_c.values()), ["model", "N", "rmse", "ops", "median_us"], f"条件 C：演算数 ≤ {OPS_BUDGET} で最もよい性能")
''')
    md(EXPERIMENT + """　**実験 F4：SNN のパラメータ**　膜電位の時定数 τ・内部の時間刻み dt・内部ステップの数 K を変え、開ループの誤差・発火率・時間を比べます
（N = 32、再帰なし）。dt/τ が大きいと発火の間隔が粗い整数になり、K を増やしても分解能が上がらないことがあります。""")
    code('''
if F_READY:
    rows_f4 = []
    for tau, dt, K in ((0.005, 0.001, 20), (0.02, 0.001, 10), (0.02, 0.001, 20), (0.02, 0.001, 40), (0.02, 0.0005, 40), (0.05, 0.001, 40)):
        nets = train_networks(n=32, K=K, tau=tau, dt=dt, quiet=True)
        net, ro = nets["SNN"]
        pred = lambda x: decode_spikes(snn_step(x, net, None)[0], K, ro)
        spikes = sum(snn_step(x, net, None)[2]["spikes"] for x in core_eval["x"][:50]) / 50
        rows_f4.append({"tau": tau, "dt": dt, "K": K, "dt_over_tau": dt / tau, "internal_time_ms": K * dt * 1000,
                        "rmse": robotneuro.readout_error(pred, core_eval)["rmse"], "spikes_per_step": spikes,
                        "median_us": robotcontrol.profile_calls(pred, core_eval["x"][:10], repeat=3)["median_us"]})
    robotbench.table(rows_f4, ["tau", "dt", "K", "dt_over_tau", "internal_time_ms", "rmse", "spikes_per_step", "median_us"], "実験 F4：SNN のパラメータ")
''')
    md(THINK + "　イベント駆動が密行列より速い条件・遅い条件はどこですか。理論の演算数と実測の時間がずれる理由（イベントの管理、膜電位の更新、Python と NumPy の違い）を説明してください。3 種類の公平な比較で、結論は変わりましたか。")
    md(WRITE + "\n\n（考察）")

    # ==================================================================
    # 3P
    # ==================================================================
    chapter("第3P章　Pareto 分析（発展・全ルート）", "発展（選択）", "なし（表の行）", "性能と計算資源のトレードオフ", "Pareto フロント",
            "制御誤差・制御入力・時間・メモリ など", "Stage 4・Stage 5")
    md("""
**単一の恣意的な総合スコアだけで優劣を決めません。**複数の指標（すべて小さいほどよいとする）で、**ほかのどれにも支配されない**点の集合
（Pareto フロント）を求めます。点 q が点 p を支配する ＝ すべての指標で q ≤ p、かつ少なくとも 1 つで q < p。
**pareto_front(points, keys)** → 支配されない点の番号のリスト（昇順）。値が None の指標は inf とみなす。まったく同じ点はどちらも残す。
""")
    task(3, "F5-P1 pareto_front（発展）", "支配関係・多目的の比較", f'''
def pareto_front(points, keys):
    """points（dict のリスト）のうち、keys のすべての指標を小さくする意味で支配されない点の番号（昇順）

    計算量 O(n²·d)（n：点の数、d：指標の数）（考察：より速い方法はあるか）
    """
    # TODO: 各点について、ほかの点に支配されていないかを調べる（None は inf）
    {STUB}
''')
    md(CHECK)
    code('''
PTS = [{"a": 1, "b": 5}, {"a": 2, "b": 2}, {"a": 3, "b": 3}, {"a": 5, "b": 1}, {"a": 2, "b": 2}]
check("支配される点を除く（同じ点は両方残す）", pareto_front, (PTS, ["a", "b"]), [0, 1, 3, 4])
check("指標 1 つなら最小だけ", pareto_front, (PTS, ["a"]), [0])
check("None は inf", pareto_front, ([{"a": None}, {"a": 3}], ["a"]), [1])
check("空", pareto_front, ([], ["a"]), [])
''')
    code('''
SOURCES_P = [("実験 E7", globals().get("rows_e7", []), ["settling_time", "steady_state_error", "median_us"], ["controller", "N", "K"]),
             ("実験 F2", globals().get("rows_f2", []), ["rmse", "ops", "median_us"], ["model", "N"])]
for title, rows, keys, label in SOURCES_P:
    if not rows:
        continue
    front = run_if_implemented(pareto_front, rows, keys)
    if front is not None:
        robotbench.table([rows[i] for i in front], label + keys, f"{title} の Pareto フロント（{', '.join(keys)} を小さく）")
''')

    # ==================================================================
    # Stage 4
    # ==================================================================
    stage("Stage 4　MuJoCo とロボットアームの実機への展開（選択）", """
**数理モデルでの比較を先に完成させてから**、利用できる場合に MuJoCo へ接続します。実機は教員の確認・許可・監督の下でのみ扱い、
**この Starter では実機を動かしません**。""")
    chapter("第4.1章　MuJoCo", "選択（どのルートからも）", "Route E の制御器（関節）、コア（Pick-and-Place）",
            "数理モデルと物理シミュレーションの違い、上位制御と下位制御の区別", "関節の比較・Pick-and-Place",
            "制御性能の差・物理的な成功", "第4.2章")
    md("""
| 区分 | 何を送るか | この教材 |
| --- | --- | --- |
| **上位制御** | 目標の位置・姿勢・動作プリミティブ | MuJoCo の直交ロボット（`robotmujoco.MuJoCoBackend`）：位置制御のアクチュエータに目標位置を送る |
| **下位制御** | トルク・電流 | 1 自由度の関節（`robotmujoco.simulate_joint`）：学生の PID・LQR・ANN・SNN がトルクを計算する |

- MuJoCo のモデルは**教育用の簡易なモデル**（直交ロボット・1 自由度の振り子）で、ロボットアーム・実機の Digital Twin ではありません。
- 実機の**内部のサーボ制御器を置き換える**コードは作りません。実機の制御モード（位置・速度・トルク）を確かめずに、下位制御を実機に送りません。
- 物体の位置を直接書き換えて「成功」にしません（Pick-and-Place は接触と摩擦の物理で行う）。
- MuJoCo がない環境では、次のセルは [スキップ] を表示します（RQ9 は未検証）。
""")
    code('''
import robotmujoco
print("MuJoCo:", "あり" if robotmujoco.mujoco_available() else "なし")
if RUN_MUJOCO and robotmujoco.mujoco_available():
    if E_READY:
        rows_m = []
        for name, make in make_controllers().items():
            for phys, tr in (("数理モデル", robotcontrol.simulate(plant_step, make(), "step")), ("MuJoCo", robotmujoco.simulate_joint(make(), "step"))):
                rows_m.append(dict(evaluate_controller(tr, EVAL_PARAMS), controller=name, physics=phys))
        robotbench.table(rows_m, ["controller", "physics", "success", "rmse", "steady_state_error", "overshoot_pct", "settling_time"],
                         "数理モデルと MuJoCo（1 自由度の関節、同じパラメータ）")
    if "dijkstra" in PLANNERS:
        t = PP("red_block", "right_bin")
        plan = dijkstra_plan(BASIC.initial_state(), BASIC.goal_test(t), BASIC.successors)["plan"]
        rows_pp = []
        for noise in (0.0, 0.02, 0.03):
            for friction in (1.5, 0.3):
                runs = [robotmujoco.MuJoCoBackend(BASIC, noise, friction, seed) for seed in range(5)]
                outs = [b.execute_plan(plan) for b in runs]
                rows_pp.append({"noise_m": noise, "friction": friction, "trials": 5, "executed": sum(o["status"] == "success" for o in outs),
                                "physical_success": sum(bool(b.physical_success(t)) for b in runs)})
        robotbench.table(rows_pp, ["noise_m", "friction", "trials", "executed", "physical_success"], "MuJoCo：Pick-and-Place（教育用の直交ロボット）")
else:
    print("[スキップ] MuJoCo の実験は実行しません（RUN_MUJOCO = False、または MuJoCo がない）。RQ9 は未検証です。")
''')
    chapter("第4.2章　ロボットアームの実機（教員の確認事項）", "選択（教員の許可が必要）", "—",
            "実機の安全・dry-run・教員の許可", "なし（今回は実機を動かさない）", "—", "Stage 5")
    md("""
最終目標は、ロボットアームの実機（例：AgileX PiPER などを検討）での確認です。**使える機種・SDK・通信方式・制御モード・制御の権限・
安全設備は教員の確認事項です。**この Starter には機種固有の制御コマンドはなく、`robotbackend.RealRobotBackend` は**既定で無効**です
（enable=True・環境変数 F5_REAL_ROBOT_ENABLE=1・教員の許可の記録・教員が確認した Adapter・Mock の dry-run の成功が**すべて**必要）。
**生成 AI に関節トルク・電流・PWM などの低レベルの制御信号を作らせて実機に送ることはしません。**
""")
    code('''
real = robotbackend.RealRobotBackend(BASIC)
print(real.check_capabilities())
print(real.execute_plan(VALID_TINY[:1])["status"], "（実機は未接続・無効。今回は実機を動かしません）")
print("\\n実機の導入前のチェックリスト（数値の制限は、機種の仕様書と実験環境から教員が決める）:")
for i, item in enumerate(robotsafety.REAL_ROBOT_CHECKLIST, 1):
    print(f"  {i:>2}. [ ] {item}")
''')

    # ==================================================================
    # Stage 5
    # ==================================================================
    stage("Stage 5　独自研究とまとめ", """
共通必須コアと選んだルートを終えたら、チーム独自の Research Question を立てて研究します。""")
    chapter("第5.1章　Research Questions と研究のまとめ", "全員", "選んだルートの関数", "仮説・方法・結果・考察の整理",
            "独自の実験", "選んだ指標", "発表")
    md("""
| RQ | 内容 | 扱い | 使う実験 | 結果（記入） |
| --- | --- | --- | --- | --- |
| RQ1 | 自然言語を正しい構造化タスクに変換できるか | コア | C1 | |
| RQ4 | BFS・Dijkstra 法（B：Template・A*）の計画性能の違い | コア（B） | C2・C3（B1・B2） | |
| RQ5 | 不正・あいまい・実行できない命令を適切に拒否できるか | コア | C1・C4 | |
| RQ6 | 自然言語から実行までの統合の成功率 | コア | C5 | |
| RQ2・RQ3 | Rule-based・編集距離・TF-IDF の認識性能と計算性能 | Route A | A1〜A3 | |
| RQ7 | 実際の生成 AI は従来のアルゴリズムより高い認識・汎化の性能を示すか | Route A（主要な発展） | 第2A.3章 | （ライブの LLM を使わなければ「未検証」） |
| RQ8 | 複数タスクの実行順序を最適化できるか | Route B | B3 | |
| RQ11 | PID・LQR・ANN・SNN の制御性能は条件によってどう違うか | Route E | E1〜E5 | |
| RQ12 | 制御器の計算資源・リアルタイム性はどう違うか | Route E・F | E6・E7・F2 | |
| RQ13 | 疎結合・イベント駆動・発火率は SNN の計算資源効率にどう影響するか | Route F | F1・F4 | |
| RQ14 | 性能と計算資源のトレードオフ（Pareto） | 発展 | 第3P章 | |
| RQ9 | MuJoCo 上での物理的な動作の成功率・数理モデルとの違い | Stage 4 | 第4.1章 | （MuJoCo を使わなければ「未検証」） |
| RQ10 | シミュレーションと実機の性能の違い | Stage 4 | 第4.2章 | （実機を使わなければ「未検証」） |

**実際に使っていない LLM・MuJoCo・実機の RQ は「未検証」と書いてください。Mock・数理モデルの成功を実機の成功として報告しません。
模擬応答（Recorded）の結果を LLM の性能として報告しません。演算数・発火数を消費電力の実測として報告しません。**
""")
    md(WRITE + """

### チームの研究（記入）

- 選んだルート：
- 独自の Research Question：
- 仮説（実験の前に書く）：
- 方法（データ・条件・比較する手法・指標・seed・調整・学習の条件）：
- 結果（表・図）：
- 考察（理論計算量と実測、手法の長所・短所、条件による差とトレードオフ、生成 AI・SNN の限界）：
- 役割分担（担当した関数・章）：
- 生成 AI の利用の記録（AI_LEARNING_GUIDE.md を参照）：
""")
    md(TEACHER + "　最後に、すべての動作確認の集計を表示します（上のセルを実行した後に）。")
    code('''
summary()
''')
