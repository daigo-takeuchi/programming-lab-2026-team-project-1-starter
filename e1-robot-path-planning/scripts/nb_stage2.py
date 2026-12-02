"""Notebook の Stage 2（研究ルート別の実装：A・B・C・D・共通の発展）。build_notebook.py から呼ぶ（教員用、配布しない）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    stage("Stage 2　研究ルート別の実装", """
**選んだルートの章だけ**を実装すれば十分です（ほかのルートの【動作確認】は [未実装] のままでかまいません）。
未選択のルートの実験のセルは「[スキップ]」と表示されます。
""")

    # ==================================================================
    # Route A
    # ==================================================================
    chapter("第2A.1章　RRT の部品：最も近いノード・steer", "Level 2（Route A）", "第1.3章",
            "連続空間のサンプリング、木の成長の 1 歩", "A1〜A3", "—", "第2A.2章")
    md("""
**RRT（Rapidly-exploring Random Tree）**は、格子を作らずに、連続空間に**ランダムな点**を置いて木を伸ばします。

```
くり返し：
  q_rand ← 確率 goal_bias で目標、それ以外は地図の中の一様乱数の点
  i      ← 木の中で q_rand に最も近いノード（nearest_node）
  q_new  ← ノード i から q_rand の方向へ、最大 step だけ進んだ点（steer）
  ノード i → q_new の線分が衝突しなければ、q_new を木に加える（親は i）
  q_new が目標から goal_tolerance 以内で、q_new → 目標も衝突しなければ、成功
```

RRT は**確率的に完全**（解があれば、くり返しを増やすと見つかる確率が 1 に近づく）ですが、**最短の経路は保証しません**。
""")
    task(2, "E1-A1 nearest_node", "線形探索・距離", '''
def nearest_node(nodes, point):
    """nodes（点のリスト）の中で point に最も近い点の**番号**を返す。距離が同じなら番号の小さいほう。nodes が空なら ValueError"""
    # TODO: math.dist で距離を比べる線形探索（「より小さい」ときだけ更新すると、同じ距離では先の番号が残る）
    ''' + STUB, route="A")
    task(2, "E1-A2 steer", "ベクトル・正規化", '''
def steer(from_point, to_point, step):
    """from_point から to_point の方向へ、最大 step だけ進んだ点 (x, y) を返す。

    距離が step 以下なら to_point そのもの（float のタプル）。step ≤ 0 なら ValueError
    """
    # TODO 1: step を確かめ、距離 d を求める
    # TODO 2: d ≤ step なら to_point、それ以外は from_point + (to_point − from_point)·step/d
    ''' + STUB, route="A")
    md(CHECK)
    code('''
check("最も近いノード", nearest_node, ([(0, 0), (2, 0), (1, 1)], (1.8, 0.1)), 1)
check("同じ距離なら番号の小さいほう", nearest_node, ([(0, 0), (2, 0)], (1, 0)), 0)
check_raises("空 → ValueError", nearest_node, ([], (0, 0)), ValueError)
check("3-4-5 の方向へ 1 だけ", steer, ((0.0, 0.0), (3.0, 4.0), 1.0), predicate=lambda p: math.dist(p, (0.6, 0.8)) < 1e-12)
check("近ければ目標の点そのもの", steer, ((0.0, 0.0), (0.3, 0.4), 1.0), (0.3, 0.4))
check_raises("step = 0 → ValueError", steer, ((0, 0), (1, 1), 0), ValueError)
''')

    chapter("第2A.2章　RRT", "Level 2（Route A）", "第2A.1章・第1.3章",
            "乱数の使い方を固定した RRT、成功・失敗・くり返しの回数", "A1・A3", "成功率・長さ・時間・ノード数・衝突判定の回数", "第2A.3章")
    task(2, "E1-A3 rrt_plan", "ランダム化アルゴリズム・木", '''
def rrt_plan(start, goal, bounds, collision_free, params, rng):
    """RRT で start から goal への経路（点の列）を求める。

    start, goal    : (x, y) [m]
    bounds         : 点を置く範囲 (xmin, ymin, xmax, ymax)
    collision_free : 関数 collision_free(p, q) → 線分 p→q が衝突しなければ True（ロボットの半径・障害物は中に含まれている）
    params         : {"max_iter", "goal_bias", "step", "goal_tolerance"}
    rng            : random.Random（**乱数はこれだけを使う**。同じ seed なら同じ結果）
    collision_free(start, start) か collision_free(goal, goal) が False → ValueError
    手順（**乱数の呼び出しの順序**を守る。テストは同じ seed で同じ木になるかを確かめる）：
      nodes = [start（タプル）]、parents = [None]
      it = 1, 2, …, max_iter について：
        rng.random() < goal_bias なら q = goal、そうでなければ q = (rng.uniform(xmin, xmax), rng.uniform(ymin, ymax))
        i = nearest_node(nodes, q)、new = steer(nodes[i], q, step)
        new == nodes[i]（進めない）か、collision_free(nodes[i], new) が False なら次へ
        nodes・parents に加える
        math.dist(new, goal) ≤ goal_tolerance かつ collision_free(new, goal) なら：
          new ≠ goal なら goal も加える（親は new）。根まで親をたどった経路を返す
    返す辞書：{"found", "path"（点のリスト or None）, "cost"（経路の長さ or inf）, "nodes", "parents",
               "iterations"（成功したときの it、失敗なら max_iter）, "n_nodes"（len(nodes)）}
    """
    # TODO 1: 開始・目標を確かめ、木を用意する
    # TODO 2: 上の手順のくり返し
    # TODO 3: 成功したら経路を復元して辞書を返す。くり返しが終わったら found=False の辞書
    ''' + STUB, route="A")
    hints("""経路の復元：`k = len(nodes) - 1` から `k = parents[k]` を None までたどり、逆順にします。""",
          """`cost` は `sum(math.dist(a, b) for a, b in zip(path, path[1:]))`。""")
    md(CHECK)
    code('''
OPEN = (0.0, 0.0, 4.0, 4.0)
free_all = lambda p, q: True


def seeded(fn):
    """最後の引数の seed（整数）から乱数の生成器を作って fn を呼ぶ。確認で「引数が変更されていないか」を調べられるようにするため
    （random.Random は使うと内部の状態が変わるので、生成器そのものを引数に渡すと「変更された」と判定される）"""
    return lambda *args: fn(*args[:-1], random.Random(args[-1]))


rrt_seeded = seeded(rrt_plan)
P_STRAIGHT = {"max_iter": 50, "goal_bias": 1.0, "step": 1.0, "goal_tolerance": 0.5}
check("障害物なし・goal_bias = 1：まっすぐ 3 歩", rrt_seeded,
      ((0.5, 0.5), (3.5, 0.5), OPEN, free_all, P_STRAIGHT, 0),
      predicate=lambda r: r["found"] and r["path"] == [(0.5, 0.5), (1.5, 0.5), (2.5, 0.5), (3.5, 0.5)]
      and abs(r["cost"] - 3.0) < 1e-12 and r["iterations"] == 3 and r["n_nodes"] == 4)
check("どこにも進めない：失敗（ノードは開始だけ）", rrt_seeded,
      ((0.5, 0.5), (3.5, 0.5), OPEN, lambda p, q: p == q, dict(P_STRAIGHT, max_iter=20), 0),
      predicate=lambda r: r["found"] is False and r["path"] is None and r["iterations"] == 20 and r["n_nodes"] == 1)
check_raises("開始が衝突 → ValueError", rrt_seeded,
             ((0.5, 0.5), (3.5, 0.5), OPEN, lambda p, q: False, P_STRAIGHT, 0), ValueError)


def rrt_world(name="room", radius=0.05):
    g, s, gl, _ = pathdata.load_map(name)
    bx, bd = g.boxes(), g.bounds()
    return g, g.cell_to_world(s), g.cell_to_world(gl), bx, bd, (lambda p, q: is_collision_free(p, q, bx, bd, radius))


P_RRT = {"max_iter": 3000, "goal_bias": 0.05, "step": 0.3, "goal_tolerance": 0.3, "gamma": 2.0}
check("room（半径 0.05 m）：見つかり、独立した検証でも衝突なし", rrt_seeded,
      lambda: (lambda w: (w[1], w[2], w[4], w[5], P_RRT, 1))(rrt_world()),
      predicate=lambda r: r["found"] and pathgeometry.verify_path(r["path"], rrt_world()[3], rrt_world()[4], 0.05)["ok"])
check("同じ seed なら同じ結果（再現性）", lambda: (rrt_plan(*rrt_world()[1:3], rrt_world()[4], rrt_world()[5], P_RRT, random.Random(7))["path"]
                                               == rrt_plan(*rrt_world()[1:3], rrt_world()[4], rrt_world()[5], P_RRT, random.Random(7))["path"]),
      (), True)
''')

    chapter("第2A.3章　RRT*：親の選び直し（choose parent）と木のつなぎ直し（rewire）", "Level 2（Route A）", "第2A.2章",
            "漸近最適性の考え方、コストの伝播、循環を作らない", "A1・A2", "経路のコスト・くり返しとの関係", "Stage 3")
    md("""
**RRT*** は、新しいノードを加えるたびに、近くのノード（半径 `r(n) = min(γ·√(log n / n), step)` の中）を使って次の 2 つを行います。
1. **choose parent**：新しいノードの親を、近くのノードの中で「開始からのコスト＋そのノードからの距離」が最小で、衝突しないものにする
2. **rewire**：近くのノードの親を新しいノードに変えたほうがコストが小さくなるなら、つなぎ直す（**子孫のコストも同じだけ下げる**）

**漸近最適性**（くり返しを無限に増やすと、コストが最小の経路に近づく性質）は、γ が十分に大きいなどの条件の下での**理論の性質**です。
有限のくり返しで得た経路が最短である保証はありません（**「最適な経路を求めた」と書かないこと**）。
""")
    task(2, "E1-A4 choose_parent", "最小値の選択", '''
def choose_parent(nodes, costs, near, new_point, collision_free):
    """near（ノードの番号のリスト）の中から、new_point の親として最もよいものを選び、(番号, コスト) を返す。

    候補 j のコスト c = costs[j] + math.dist(nodes[j], new_point)。c が**より小さく**、collision_free(nodes[j], new_point) が True のとき更新
    （near の順に調べる。同じコストなら先のもの）。どれも使えなければ (None, math.inf)
    衝突判定は「コストが今の最小より小さい候補」だけに行う（衝突判定の回数を減らす工夫）。
    """
    # TODO: near の順に調べて、最小のコストの候補を選ぶ
    ''' + STUB, route="A")
    task(2, "E1-A5 rewire", "木の更新・コストの伝播", '''
def rewire(nodes, parents, costs, near, new_index, collision_free):
    """new_index のノードを経由したほうが近い near のノードの親をつなぎ直し、つなぎ直した数を返す。

    parents・costs を**その場で更新する**（このリストは変更してよい）。
    new_index 自身と、new_index の**祖先**（親・親の親・…）は飛ばす（つなぎ直すと循環ができるため）。
    near の順に、各 j について nc = costs[new_index] + math.dist(nodes[new_index], nodes[j])。
      nc < costs[j] − 1e-12 かつ collision_free(nodes[new_index], nodes[j]) なら：
        delta = costs[j] − nc、parents[j] = new_index、
        j と**その子孫すべて**のコストから delta を引く
    """
    # TODO 1: new_index の祖先の集合を作る
    # TODO 2: near の各ノードについて、つなぎ直すかを判定する
    # TODO 3: つなぎ直したら、j とその子孫のコストを delta だけ下げる（子は parents の中で親が m である番号）
    ''' + STUB, route="A")
    hints("""子孫のたどり方：`stack = [j]` から始めて、取り出した `m` のコストを下げ、`parents[i] == m` の `i` をすべて積みます。""",
          """祖先：`k = parents[new_index]` から `k = parents[k]` を None までたどった集合。""")
    task(2, "E1-A6 rrt_star_plan", "RRT*", '''
def rrt_star_plan(start, goal, bounds, collision_free, params, rng):
    """RRT* で経路を求める。くり返しは**常に max_iter 回**（途中で見つかっても続けて改善する）。

    params : {"max_iter", "goal_bias", "step", "goal_tolerance", "gamma"}
    乱数・nearest_node・steer・衝突の確認までは rrt_plan と同じ（乱数の呼び出しの順序も同じ）。そのあと：
      r = pathenv.rrt_star_radius(len(nodes) + 1, gamma, step)
      near = [j for j in range(len(nodes)) if math.dist(nodes[j], new) <= r]。nearest の i が入っていなければ加えて番号順に並べる
      p, c = choose_parent(nodes, costs, near, new, collision_free) で親を選び、nodes・parents・costs に加える（p は None にならない：i は衝突しない）
      rewire(nodes, parents, costs, near, new_index, collision_free) の数を rewires に足す
      math.dist(new, goal) ≤ goal_tolerance かつ collision_free(new, goal) なら、new_index を「目標につながるノード」に記録する
      （初めて記録したときの it を first_solution_iteration、そのコスト costs[new_index] + dist(new, goal) を first_solution_cost にする）
    最後に、目標につながるノードの中で costs[j] + dist(nodes[j], goal) が最小のもの（同じなら番号の小さいもの）から経路を復元し、
    最後の点が goal でなければ goal を加える。
    返す辞書：{"found", "path", "cost", "first_solution_iteration", "first_solution_cost", "iterations"（= max_iter）,
               "n_nodes", "nodes", "parents", "costs", "rewires"}（見つからなければ path None・cost inf・first_* は None）
    """
    # TODO 1: rrt_plan と同じ準備（costs = [0.0] も用意）
    # TODO 2: くり返しの中で、近くのノード → choose_parent → 追加 → rewire → 目標につながるかの記録
    # TODO 3: 最もよいノードから経路を作って辞書を返す
    ''' + STUB, route="A")
    md(CHECK)
    code('''
NODES = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
check("コストが最小の親（0 から √2）", choose_parent, (NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), free_all),
      predicate=lambda r: r[0] == 0 and abs(r[1] - math.sqrt(2)) < 1e-12)
check("ノード 0 から衝突するなら 1（コスト 2）", choose_parent,
      (NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), lambda p, q: p != (0.0, 0.0)), (1, 2.0))
check("どれも使えない", choose_parent, (NODES, [0.0, 1.0, 5.0], [0, 1, 2], (1.0, 1.0), lambda p, q: False), (None, math.inf))


def rewire_case():
    nodes = [(0.0, 0.0), (2.0, 0.0), (3.0, 0.0), (1.0, 0.0)]
    return (nodes, [None, 0, 1, 0], [0.0, 5.0, 6.0, 1.0], [0, 1, 2], 3, free_all)


check_state("つなぎ直し：ノード 1 の親が 3 に、子孫のノード 2 のコストも下がる", rewire, rewire_case,
            lambda n, a: n == 1 and a[1] == [None, 3, 1, 0] and a[2] == [0.0, 2.0, 3.0, 1.0])
check_state("祖先（ノード 0）はつなぎ直さない（循環しない）", rewire,
            lambda: ([(0.0, 0.0), (1.0, 0.0)], [None, 0], [0.0, 1.0], [0, 1], 1, free_all),
            lambda n, a: n == 0 and a[1] == [None, 0])
rrt_star_seeded = seeded(rrt_star_plan)
check("障害物なし・goal_bias = 1：まっすぐ（コスト 3）", rrt_star_seeded,
      ((0.5, 0.5), (3.5, 0.5), OPEN, free_all, dict(P_STRAIGHT, max_iter=10, gamma=2.0), 0),
      predicate=lambda r: r["found"] and abs(r["cost"] - 3.0) < 1e-9 and r["path"][0] == (0.5, 0.5) and r["path"][-1] == (3.5, 0.5)
      and r["iterations"] == 10 and r["first_solution_iteration"] == 3)


def tree_ok(r):
    """木のコストが親のコスト＋距離と一致し、循環がない（独立の確認）"""
    n = len(r["nodes"])
    for i, p in enumerate(r["parents"]):
        if p is None:
            continue
        if abs(r["costs"][i] - r["costs"][p] - math.dist(r["nodes"][i], r["nodes"][p])) > 1e-9:
            return False
        k, steps = i, 0
        while k is not None:
            k, steps = r["parents"][k], steps + 1
            if steps > n:
                return False
    return True


check("room：見つかり、木のコストが整合し、衝突なし", rrt_star_seeded,
      lambda: (lambda w: (w[1], w[2], w[4], w[5], dict(P_RRT, max_iter=600), 1))(rrt_world()),
      predicate=lambda r: r["found"] and tree_ok(r) and r["cost"] <= r["first_solution_cost"] + 1e-9
      and abs(r["cost"] - pathgeometry.path_length(r["path"])) < 1e-9
      and pathgeometry.verify_path(r["path"], rrt_world()[3], rrt_world()[4], 0.05)["ok"])
''')
    md(EXPERIMENT + "　room で、RRT と RRT* の木と経路を見比べます（seed は固定）。")
    code('''
if route("A"):
    g_a, s_a, goal_a, bx_a, bd_a, cf_a = rrt_world()
    r1 = run_if_implemented(rrt_plan, s_a, goal_a, bd_a, cf_a, P_RRT, random.Random(1))
    r2 = run_if_implemented(rrt_star_plan, s_a, goal_a, bd_a, cf_a, dict(P_RRT, max_iter=800 if QUICK else 3000), random.Random(1))
    if r1 and r2:
        print(f"RRT : 成功 {r1['found']}・長さ {r1['cost']:.3f} m・くり返し {r1['iterations']}・ノード {r1['n_nodes']}")
        print(f"RRT*: 成功 {r2['found']}・長さ {r2['cost']:.3f} m（最初の解 {r2['first_solution_cost']}）・ノード {r2['n_nodes']}・つなぎ直し {r2['rewires']}")
        pathviz.show_world(g_a, {"RRT": r1["path"]}, (r1["nodes"], r1["parents"]), title="RRT")
        pathviz.show_world(g_a, {"RRT*": r2["path"]}, (r2["nodes"], r2["parents"]), title="RRT*")
''')

    # ==================================================================
    # Route B
    # ==================================================================
    chapter("第2B.1章　動的な環境：観測と地図の更新・再計画の判定", "Level 2（Route B）", "Stage 1",
            "真の環境と観測した地図の区別、センサーの範囲、再計画の方式", "B1〜B3", "到達率・衝突・時間・再計画の回数", "第2B.2章")
    md("""
実際の環境では、**地図にない障害物**（置かれた荷物）や**動く障害物**（人・台車）があります。ロボットは**観測した範囲だけ**を知っています。

| 区別するもの | この教材での名前 | 計画器が使ってよいか |
| --- | --- | --- |
| 真の環境（時刻 t の本当の地図） | `pathsim.true_map_at(scenario, t)` | **使ってはいけない**（シミュレータだけが使う） |
| 観測した地図 | `known` | 使ってよい |
| 未来の真の地図 | — | **使ってはいけない**（Oracle だけが使う比較用の上限） |

シミュレータ（教員提供の `pathsim.simulate_dynamic`）は、各ステップで「観測 → 再計画の判定 → 必要なら**現在位置から**再計画 → 1 マス移動」をくり返します。
次のセルが観測した地図で通れないときは、その場で待ちます（**安全停止**）。再計画の方式：

| 方式 | いつ再計画するか |
| --- | --- |
| `"fixed"` | しない（最初の計画のまま） |
| `"on_change"` | 残りの経路の上に、観測した地図で FREE でないセルがあるとき |
| `"periodic"` | `period` ステップごと（step が 0 より大きく、period で割り切れるとき） |
""")
    task(2, "E1-B1 update_observed_map", "観測・地図の更新", '''
def update_observed_map(known, true_map, position, sensor_range):
    """ロボットの位置 position（セル）からセンサーで見える範囲の真の値を、観測した地図 known に反映する。

    見える範囲：known の地図の中で、セルの距離 math.hypot(r − r0, c − c0) が sensor_range [セル] 以下のセル（障害物の陰も見える簡単なモデル）
    返す値：(新しい観測した地図, 値が変わったセルの**並べた**リスト)。known は変えない（known.with_cells で新しい地図を作る）
    sensor_range < 0 なら ValueError
    """
    # TODO 1: sensor_range を確かめ、調べる範囲 k = floor(sensor_range) を決める
    # TODO 2: 範囲の中のセルで、true_map の値と known の値が違うものを集める
    # TODO 3: (known.with_cells(変更), sorted(変更したセル)) を返す
    ''' + STUB, route="B")
    task(2, "E1-B2 should_replan", "条件分岐・方式の比較", '''
def should_replan(policy, step, remaining_path, known, period=5):
    """再計画するなら True（上の表の方式）。remaining_path はこれから進むセルのリスト（今いるセルを含まない）。

    "fixed"     : False
    "on_change" : remaining_path の中に、known で FREE でないセルがあれば True
    "periodic"  : period ≤ 0 なら ValueError。step > 0 かつ step % period == 0 なら True
    それ以外の policy は ValueError
    """
    # TODO: 方式ごとに判定する
    ''' + STUB, route="B")
    task(2, "E1-B3 replan_route", "再計画・現在位置からの探索", '''
def replan_route(known, current, goal, planner, connectivity=4):
    """観測した地図 known の上で、**今いるセル current から** goal への経路（セルのリスト）を求める。

    planner : 関数 planner(grid, start, goal, connectivity) → bfs_path などと同じ形の辞書（例：astar_path を包んだもの）
    current == goal なら [current]。current か goal が known で FREE でなければ None（例外にしない）。見つからなければ None
    """
    # TODO: 場合分けして planner を呼ぶ
    ''' + STUB, route="B")
    md(CHECK)
    code('''
G5 = pathenv.GridMap([[0] * 5 for _ in range(5)], resolution=1.0)
T5 = G5.with_cells({(2, 3): OCCUPIED, (0, 0): OCCUPIED})
check("半径 1 で隣の障害物を見つける（遠くの (0, 0) は見えない）", update_observed_map, (G5, T5, (2, 2), 1.0),
      predicate=lambda r: r[1] == [(2, 3)] and r[0].value((2, 3)) == OCCUPIED and r[0].value((0, 0)) == FREE)
check("半径 0.5：自分のセルだけ（変化なし）", update_observed_map, (G5, T5, (2, 2), 0.5), predicate=lambda r: r[1] == [] and r[0] == G5)
check("消えた障害物も反映する", update_observed_map, (T5, G5, (1, 1), 1.5),
      predicate=lambda r: r[1] == [(0, 0)] and r[0].value((0, 0)) == FREE and r[0].value((2, 3)) == OCCUPIED)
check_raises("sensor_range < 0 → ValueError", update_observed_map, (G5, T5, (2, 2), -1), ValueError)
K5 = G5.with_cells({(0, 2): OCCUPIED})
check("fixed は再計画しない", should_replan, ("fixed", 3, [(0, 1), (0, 2)], K5), False)
check("on_change：残りの経路に障害物", should_replan, ("on_change", 3, [(0, 1), (0, 2)], K5), True)
check("on_change：障害物がない", should_replan, ("on_change", 3, [(1, 1), (1, 2)], K5), False)
check("periodic：step 0 はしない", should_replan, ("periodic", 0, [], K5, 5), False)
check("periodic：step 10・period 5", should_replan, ("periodic", 10, [], K5, 5), True)
check("periodic：step 6・period 5", should_replan, ("periodic", 6, [], K5, 5), False)
check_raises("知らない方式 → ValueError", should_replan, ("magic", 1, [], K5), ValueError)
planner_a = lambda g, a, b, conn: astar_path(g, a, b, conn, "manhattan" if conn == 4 else "octile")
check("今いるセルから再計画（障害物を回る）", replan_route, (K5, (0, 1), (0, 3), planner_a),
      predicate=lambda p: p[0] == (0, 1) and p[-1] == (0, 3) and (0, 2) not in p and len(p) == 5)
check("今いるセル = 目標", replan_route, (K5, (4, 4), (4, 4), planner_a), [(4, 4)])
check("目標が障害物なら None", replan_route, (K5, (0, 1), (0, 2), planner_a), None)
''')
    chapter("第2B.2章　動的な計画器の評価", "Level 2（Route B）", "第2B.1章",
            "到達・衝突・安全停止、時間・距離・再計画の時間・検出から更新までの遅れ", "B1〜B3", "下の表", "Stage 3")
    md("""
シミュレータが返す記録 `log`：`status`（"reached"・"collision"・"stopped"・"timeout"）、`trajectory`（各時刻のセル）、
`replan_times`（各再計画の計算時間 [秒]）、`detections`（(検出の時刻, 更新の時刻) のリスト。更新されなかったものは更新の時刻が None）。

| キー | 意味 |
| --- | --- |
| `reached`・`collided`・`safe_stop` | status が "reached"・"collision"・"stopped" か |
| `time_steps` | `len(trajectory) − 1`（待った時刻も数える） |
| `distance` | 移動の距離（上下左右 1・斜め √2。**待った時刻は 0**） |
| `replans` | 再計画の回数（`len(replan_times)`。最初の計画を含む） |
| `replan_time_median`・`replan_time_max` | 再計画の時間の中央値（偶数個なら中央の 2 つの平均）・最大（なければ None） |
| `detection_latency_mean` | 更新された検出の（更新の時刻 − 検出の時刻）の平均（なければ None） |
| `missed_updates` | 更新の時刻が None の検出の数 |
""")
    task(2, "E1-B4 evaluate_dynamic_planner", "集計・中央値", '''
def evaluate_dynamic_planner(log):
    """シミュレーションの記録 log から、上の表のキーの辞書を返す"""
    # TODO 1: 状態（reached・collided・safe_stop）と time_steps・distance
    # TODO 2: 再計画の回数・時間の中央値と最大
    # TODO 3: 検出から更新までの遅れの平均と、更新されなかった検出の数
    ''' + STUB, route="B")
    md(CHECK)
    code('''
LOG = {"status": "reached", "trajectory": [(0, 0), (0, 1), (0, 1), (1, 2)], "replan_times": [0.1, 0.3, 0.2],
       "detections": [(2, 4), (5, None)]}
check("記録の集計", evaluate_dynamic_planner, (LOG,),
      {"reached": True, "collided": False, "safe_stop": False, "time_steps": 3, "distance": 1.0 + math.sqrt(2), "replans": 3,
       "replan_time_median": 0.2, "replan_time_max": 0.3, "detection_latency_mean": 2.0, "missed_updates": 1})
check("偶数個の中央値・検出なし・衝突", evaluate_dynamic_planner,
      ({"status": "collision", "trajectory": [(0, 0)], "replan_times": [0.1, 0.2, 0.3, 0.4], "detections": []},),
      predicate=lambda e: e["collided"] and e["time_steps"] == 0 and e["distance"] == 0.0 and abs(e["replan_time_median"] - 0.25) < 1e-12
      and e["detection_latency_mean"] is None and e["missed_updates"] == 0)
''')
    md(EXPERIMENT + "　シナリオ dyn_appear（時刻 6 に壁が出現）で、3 つの方式を比べます。")
    code('''
if route("B"):
    sc = pathdata.load_scenario("dyn_appear")
    print(sc["description"])
    for pol in ("fixed", "on_change", "periodic"):
        log = run_if_implemented(pathsim.simulate_dynamic, sc, planner_a, update_observed_map, should_replan, replan_route, pol)
        ev = run_if_implemented(evaluate_dynamic_planner, log) if log else None
        if ev:
            print(f"{pol:10s} 状態 {log['status']:9s} 時間 {ev['time_steps']:3d} 距離 {ev['distance']:.1f} 再計画 {ev['replans']}")
    o = pathsim.oracle_plan(sc)
    print("Oracle（未来を知っている上限）: 時間", None if o is None else len(o) - 1)
''')

    # ==================================================================
    # Route C
    # ==================================================================
    chapter("第2C.1章　ロボットの運動モデル（ユニサイクル）", "Level 2（Route C）", "なし",
            "状態と入力、速度・角速度の制限、オイラー法、角度の正規化", "C 系の実験", "—", "第2C.2章")
    md("""
二輪のロボットは、**向いている方向にしか進めません**（横に動けない）。この性質を、**ユニサイクル（一輪車）モデル**で表します。

- 状態 `(x, y, θ)`：位置 [m] と向き [rad]（x 軸から反時計回り）
- 入力 `(v, ω)`：速さ [m/s] と角速度 [rad/s]。それぞれ `|v| ≤ v_max`、`|ω| ≤ omega_max` に**制限**する
- 1 ステップ（時間 dt、オイラー法）：`x += v·cos θ·dt`、`y += v·sin θ·dt`、`θ = angle_wrap(θ + ω·dt)`

格子の経路の**角（90°・45° の折れ）**は、このモデルでは**その場で回転しない限り**正確にはたどれません。
""")
    task(2, "E1-C9 unicycle_step", "数値積分・制約", '''
def unicycle_step(state, v, omega, dt, limits):
    """ユニサイクルモデルを dt だけ進めた新しい状態 (x, y, θ) を返す。

    limits : {"v_max", "omega_max"}。v・omega をそれぞれ [−v_max, v_max]・[−omega_max, omega_max] に制限してから使う
    θ は pathgeometry.angle_wrap で (−π, π] にする
    dt ≤ 0 なら ValueError。state・v・omega に有限でない値（nan・inf）があれば ValueError（math.isfinite）
    """
    # TODO 1: 入力を確かめる
    # TODO 2: v と omega を制限する
    # TODO 3: オイラー法で 1 ステップ進める
    ''' + STUB, route="C")
    md(CHECK)
    code('''
LIM = {"v_max": 2.0, "omega_max": 1.0}
close3 = lambda e: (lambda s: all(abs(a - b) < 1e-12 for a, b in zip(s, e)))
check("まっすぐ進む", unicycle_step, ((0.0, 0.0, 0.0), 1.0, 0.0, 0.1, LIM), predicate=close3((0.1, 0.0, 0.0)))
check("速さの制限（5 → 2）", unicycle_step, ((0.0, 0.0, 0.0), 5.0, 0.0, 0.1, LIM), predicate=close3((0.2, 0.0, 0.0)))
check("角速度の制限（10 → 1）", unicycle_step, ((0.0, 0.0, 0.0), 0.0, 10.0, 0.1, LIM), predicate=close3((0.0, 0.0, 0.1)))
check("上を向いて進む", unicycle_step, ((1.0, 1.0, math.pi / 2), 1.0, 0.0, 0.5, LIM), predicate=close3((1.0, 1.5, math.pi / 2)))
check("角度の正規化（π をこえる → −π 側）", unicycle_step, ((0.0, 0.0, math.pi - 0.05), 0.0, 1.0, 0.1, LIM),
      predicate=lambda s: abs(s[2] - (-math.pi + 0.05)) < 1e-12)
check_raises("dt = 0 → ValueError", unicycle_step, ((0, 0, 0), 1, 0, 0, LIM), ValueError)
check_raises("nan → ValueError", unicycle_step, ((0, 0, 0), float("nan"), 0, 0.1, LIM), ValueError)
''')
    chapter("第2C.2章　経路の追従：先読み点・向きの制御・Pure Pursuit", "Level 2（Route C）", "第2C.1章",
            "先読み点、2 つの追従の方法の違い", "C 系の実験", "追従の誤差・時間・角速度", "第2C.3章")
    md("""
**先読み点（lookahead point）**：経路の上で、ロボットに最も近い点から、経路に沿って `lookahead` [m] 先の点。
ロボットはこの点を目指して進みます。`lookahead` が小さいと経路に忠実だが振動しやすく、大きいと滑らかだが角を**内側に切る**（近道する）。

| 追従の方法 | 入力の決め方 |
| --- | --- |
| **向きの制御**（heading controller） | 目標点への向きの誤差 e で、`ω = k_heading·e`、`v = v_max·max(0, cos e)`（向きが大きくずれているときは減速） |
| **Pure Pursuit** | ロボットと目標点を通り、今の向きに接する円弧をたどる。`α` = 目標点への向き − θ、`L_d` = 目標点までの距離、`v = v_max`、`ω = v·2 sin α / L_d` |
""")
    task(2, "E1-C10 select_lookahead_point", "射影・弧長", '''
def select_lookahead_point(path, position, lookahead, start_index=0):
    """経路 path（点のリスト）の上で、position に最も近い点から経路に沿って lookahead [m] 先の点を求め、(点, 線分の番号) を返す。

    position : (x, y, θ) か (x, y)（x・y だけを使う）
    1. 線分 i = start_index, …, len(path) − 2 のそれぞれで、position に最も近い点（射影。t を 0〜1 に制限）を求め、
       距離が**より小さい**ものを選ぶ（同じなら番号の小さい線分）。その線分の番号を best_i、線分の上の位置を t とする
    2. その点から経路に沿って lookahead だけ進んだ点を返す。経路の終わりまでの長さが足りなければ path[-1]
    返す番号は best_i（次の呼び出しの start_index に使う。戻らないので、経路が交差していても後ろの部分を選ばない）
    path が 1 点なら (その点, 0)。start_index が最後の線分より後なら (path[-1], len(path) − 1)。lookahead ≤ 0・path が空なら ValueError
    点は float のタプルで返す
    """
    # TODO 1: 入力を確かめ、特別な場合（1 点・番号が後ろすぎる）を処理する
    # TODO 2: 最も近い線分と、その上の位置 t を求める
    # TODO 3: 残りの長さ remain = lookahead を、線分ごとに減らしながら進む
    ''' + STUB, route="C")
    task(2, "E1-C11 heading_controller", "比例制御", '''
def heading_controller(state, target, params):
    """向きの制御。(v, ω) を返す（制限は unicycle_step がかける）。

    e = angle_wrap(atan2(target_y − y, target_x − x) − θ)、v = params["v_max"]·max(0, cos e)、ω = params["k_heading"]·e
    """
    # TODO: 上の式
    ''' + STUB, route="C")
    task(2, "E1-C12 pure_pursuit", "幾何（円弧）", '''
def pure_pursuit(state, target, params):
    """Pure Pursuit。(v, ω) を返す。

    L_d = 位置と target の距離。L_d < 1e-9 なら (0.0, 0.0)
    α = angle_wrap(atan2(target_y − y, target_x − x) − θ)、v = params["v_max"]、ω = v·2·sin(α) / L_d
    """
    # TODO: 上の式
    ''' + STUB, route="C")
    md(CHECK)
    code('''
LP = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]
closep = lambda pt, i: (lambda r: math.dist(r[0], pt) < 1e-12 and r[1] == i)
check("開始の位置から 0.5 先", select_lookahead_point, (LP, (0.0, 0.0, 0.0), 0.5), predicate=closep((0.5, 0.0), 0))
check("角をまたぐ（最も近い点 (0.8, 0) から 0.5 先）", select_lookahead_point, (LP, (0.8, 0.1, 0.0), 0.5), predicate=closep((1.0, 0.3), 0))
check("終わりの近くでは最後の点", select_lookahead_point, (LP, (1.0, 0.9, 0.0), 0.5), predicate=closep((1.0, 1.0), 1))
check("start_index より前の線分は選ばない", select_lookahead_point, ([(0.0, 0.0), (2.0, 0.0), (0.0, 0.0)], (0.5, 0.1), 0.2, 1),
      predicate=closep((0.3, 0.0), 1))   # 線分 1（(2,0)→(0,0)）の上の最も近い点 (0.5, 0) から 0.2 先
check_raises("lookahead = 0 → ValueError", select_lookahead_point, (LP, (0, 0), 0), ValueError)
PC = {"v_max": 0.5, "k_heading": 2.0}
closev = lambda e: (lambda r: abs(r[0] - e[0]) < 1e-12 and abs(r[1] - e[1]) < 1e-12)
check("向きの制御：正面", heading_controller, ((0.0, 0.0, 0.0), (1.0, 0.0), PC), predicate=closev((0.5, 0.0)))
check("向きの制御：真横（止まって回る）", heading_controller, ((0.0, 0.0, 0.0), (0.0, 1.0), PC), predicate=closev((0.0, math.pi)))
check("向きの制御：真後ろ（v = 0）", heading_controller, ((0.0, 0.0, 0.0), (-1.0, 0.0), PC), predicate=closev((0.0, 2 * math.pi)))
check("Pure Pursuit：正面", pure_pursuit, ((0.0, 0.0, 0.0), (1.0, 0.0), PC), predicate=closev((0.5, 0.0)))
check("Pure Pursuit：左前 45°（ω = 0.5）", pure_pursuit, ((0.0, 0.0, 0.0), (1.0, 1.0), PC), predicate=closev((0.5, 0.5)))
check("Pure Pursuit：目標点 = 位置", pure_pursuit, ((1.0, 1.0, 0.3), (1.0, 1.0), PC), (0.0, 0.0))
''')
    chapter("第2C.3章　経路の追従の評価", "Level 2（Route C）", "第2C.2章",
            "追従の誤差（cross-track error）、到達、衝突", "C 系の実験", "下の表", "Stage 3")
    md("""
シミュレータ `pathsim.simulate_tracking` が返す軌跡 `trajectory`：`t`・`x`・`y`・`theta`・`v`・`omega`・`collision`（各時刻のリスト）。

| キー | 意味 |
| --- | --- |
| `reached` | 最後の位置と経路の最後の点の距離が goal_tolerance 以下で、**衝突していない** |
| `final_error` | 最後の位置と経路の最後の点の距離 [m] |
| `mean_cte`・`max_cte`・`rms_cte` | 各時刻の位置と**経路（線分の集まり）**の距離（cross-track error）の平均・最大・二乗平均平方根 |
| `time` | 最後の時刻 `t[-1]` [s] |
| `distance` | 軌跡の長さ [m] |
| `max_abs_omega` | `omega` の絶対値の最大 |
| `collided` | `collision` に True があるか |
""")
    task(2, "E1-C13 evaluate_path_tracking", "点と線分の距離・集計", '''
def evaluate_path_tracking(trajectory, path, goal_tolerance):
    """軌跡と経路から、上の表のキーの辞書を返す。trajectory["x"] が空か path が空なら ValueError。
    経路が 1 点なら、その点との距離を cross-track error とする"""
    # TODO 1: 点と線分の距離の小さな関数
    # TODO 2: 各時刻の cross-track error（すべての線分との距離の最小）
    # TODO 3: 表のキーを計算する
    ''' + STUB, route="C")
    md(CHECK)
    code('''
TR = {"t": [0.0, 0.1, 0.2], "x": [0.0, 0.5, 1.0], "y": [0.0, 0.1, 0.0], "theta": [0.0] * 3, "v": [0.0] * 3,
      "omega": [0.0, 0.5, -0.5], "collision": [False] * 3}
check("軌跡の評価", evaluate_path_tracking, (TR, [(0.0, 0.0), (1.0, 0.0)], 0.05),
      {"reached": True, "final_error": 0.0, "mean_cte": 0.1 / 3, "max_cte": 0.1, "rms_cte": math.sqrt(0.01 / 3), "time": 0.2,
       "distance": 2 * math.sqrt(0.26), "max_abs_omega": 0.5, "collided": False})
check("衝突したら reached は False", evaluate_path_tracking, (dict(TR, collision=[False, True, False]), [(0.0, 0.0), (1.0, 0.0)], 0.05),
      predicate=lambda e: e["reached"] is False and e["collided"] is True)
check_raises("空の軌跡 → ValueError", evaluate_path_tracking, (dict(TR, x=[], y=[]), [(0, 0)], 0.1), ValueError)
''')
    md(EXPERIMENT + "　room の A* の経路（C 空間、半径 0.1 m）を、2 つの方法で追従します。")
    code('''
if route("C"):
    g_c, s_c, goal_c, _ = pathdata.load_map("room")
    g_ci = run_if_implemented(inflate_obstacles, g_c, 0.1)
    rc = run_if_implemented(astar_path, g_ci, s_c, goal_c, 8, "octile") if g_ci is not None else None
    if rc:
        path_c = g_c.cells_to_points(rc["path"])
        TP = {"dt": 0.05, "v_max": 0.5, "omega_max": 2.0, "lookahead": 0.3, "goal_tolerance": 0.1, "max_time": 60.0,
              "radius": 0.05, "noise_std": 0.0, "k_heading": 2.0}
        for name, ctl in (("heading", heading_controller), ("pure_pursuit", pure_pursuit)):
            tr = run_if_implemented(pathsim.simulate_tracking, path_c, ctl, select_lookahead_point, unicycle_step, g_c.boxes(), g_c.bounds(), TP)
            ev = run_if_implemented(evaluate_path_tracking, tr, path_c, TP["goal_tolerance"]) if tr else None
            if ev:
                print(f"{name:13s} 到達 {ev['reached']}・時間 {ev['time']:.2f} s・最大の誤差 {ev['max_cte']:.3f} m・RMS {ev['rms_cte']:.3f} m・最大 |ω| {ev['max_abs_omega']:.2f}")
                pathviz.show_trajectory(g_c, tr, path_c, title=f"tracking: {name}")
''')

    # ==================================================================
    # Route D（発展）
    # ==================================================================
    chapter("第2D章　（発展）2 リンクのアーム：作業空間と関節空間", "Level 3（Route D・発展）", "第1.3章・第1.6章",
            "順運動学、関節空間（C 空間）の障害物、関節空間での探索", "D の実験", "成功・C 空間の障害物の割合", "Stage 3")
    md("""
移動ロボットの C 空間は (x, y)（＋向き）ですが、**アームの C 空間は関節の角度** `(q1, q2)` です。作業空間の障害物が、関節空間では
**まったく違う形**になることを確かめます。アームの寸法は `pathdata.ARM`（根元・リンクの長さ・リンクの太さ・関節の範囲）。
""")
    task(3, "E1-D1 forward_kinematics", "三角関数・順運動学", '''
def forward_kinematics(q, lengths, base=(0.0, 0.0)):
    """関節の角度 q（各関節の相対角 [rad]）とリンクの長さ lengths から、根元〜先端の各関節の位置のリスト [(x, y), ...]（長さ len(q) + 1）を返す。
    角度は足していく（2 番目のリンクの向き = q1 + q2）。len(q) ≠ len(lengths) なら ValueError"""
    # TODO: 角度を足しながら、各リンクの先の位置を求める
    ''' + STUB, route="D")
    task(3, "E1-D2 arm_configuration_free", "衝突判定の再利用", '''
def arm_configuration_free(q, arm, boxes, bounds, collision_free):
    """関節の角度 q のアームが、関節の範囲 arm["limits"] の中にあり、どのリンク（線分、太さ arm["link_radius"]）も衝突しなければ True。
    collision_free は is_collision_free と同じ引数の関数（p, q, boxes, bounds, radius）"""
    # TODO 1: 各関節が範囲 (lo, hi) の中か
    # TODO 2: forward_kinematics で関節の位置を求め、隣り合う 2 点の線分ごとに衝突を判定する
    ''' + STUB, route="D")
    task(3, "E1-D3 joint_space_plan", "C 空間の格子化と探索", '''
def joint_space_plan(q_start, q_goal, arm, boxes, bounds, collision_free, planner, n_bins=36):
    """関節空間を n_bins × n_bins の格子にして、q_start から q_goal への関節の経路を求める。

    格子 (i, j) の関節の角度：(lo1 + i·s1, lo2 + j·s2)、s1 = (hi1 − lo1)/(n_bins − 1)、s2 も同じ
    各格子の値：arm_configuration_free なら FREE、そうでなければ OCCUPIED → pathenv.GridMap(セル, 1.0, (0.0, 0.0), "joint_space")
    q_start・q_goal に最も近い格子：(round((q1 − lo1)/s1), round((q2 − lo2)/s2))
    どちらかが FREE でなければ found=False。それ以外は planner(cspace, a, b, 8) で探索する
    返す辞書：{"found", "path_q"（関節の角度のリスト or None）, "cspace", "start_cell", "goal_cell"}
    """
    # TODO 1: 関節空間の格子を作る
    # TODO 2: 開始・目標の格子を求めて確かめる
    # TODO 3: planner で探索し、格子を関節の角度に戻す
    ''' + STUB, route="D")
    md(CHECK)
    code('''
check("まっすぐ伸ばす", forward_kinematics, ((0.0, 0.0), [1.0, 1.0]), [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)])
check("上へ、そこから右へ", forward_kinematics, ((math.pi / 2, -math.pi / 2), [1.0, 1.0]),
      predicate=lambda p: all(math.dist(a, b) < 1e-12 for a, b in zip(p, [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0)])))
check("根元の位置", forward_kinematics, ((0.0,), [2.0], (1.0, 1.0)), [(1.0, 1.0), (3.0, 1.0)])
check_raises("数が違う → ValueError", forward_kinematics, ((0.0,), [1.0, 1.0]), ValueError)
g_arm, _, _, _ = pathdata.load_map("arm_cell")
ARM = pathdata.ARM
check("真上に伸ばした姿勢は衝突しない", arm_configuration_free, ((math.pi / 2, 0.0), ARM, g_arm.boxes(), g_arm.bounds(), is_collision_free), True)
check("関節の範囲の外", arm_configuration_free, ((math.pi / 2, 3.0), ARM, g_arm.boxes(), g_arm.bounds(), is_collision_free), False)
check("左上の障害物に当たる姿勢（q1 = 2.15 rad）", arm_configuration_free, ((2.15, 0.0), ARM, g_arm.boxes(), g_arm.bounds(), is_collision_free), False)
''')
    md(EXPERIMENT + "　関節空間の地図と経路（右側 → 左側へ、障害物を避けて腕を回す）。")
    code('''
if route("D"):
    planner_8 = lambda g, a, b, conn: astar_path(g, a, b, conn, "octile")
    rd = run_if_implemented(joint_space_plan, (0.3, 0.5), (2.6, -0.5), ARM, g_arm.boxes(), g_arm.bounds(), is_collision_free, planner_8)
    if rd:
        print("見つかった:", rd["found"], "／ 関節空間で障害物の割合:", round(rd["cspace"].density(), 3), "／ 経路の点:", None if not rd["path_q"] else len(rd["path_q"]))
        ok = rd["found"] and all(arm_configuration_free(q, ARM, g_arm.boxes(), g_arm.bounds(), is_collision_free) for q in rd["path_q"])
        print("経路の各姿勢が衝突しない:", ok, "（格子の点の間の動きは確かめていない：考察で扱う）")
        pathviz.show_grid(rd["cspace"], None, {"S": rd["start_cell"], "G": rd["goal_cell"]}, title="joint space (rows: q1, cols: q2)")
''')

    # ==================================================================
    # 共通の発展
    # ==================================================================
    chapter("第2E章　（発展）経路の平滑化と Pareto 分析", "Level 3（発展・どのルートでも）", "第1.3章",
            "平滑化した経路も衝突を確かめる、複数の指標のトレードオフ", "C5・Pareto", "長さ・曲がる量・余裕", "Stage 3")
    md("""
格子の経路はジグザグです。**ショートカット**（ある点から、衝突しない最も遠い点へ直接つなぐ）で短く・滑らかにできますが、
**障害物との余裕が小さくなる**ことがあります。平滑化した経路も、必ず衝突判定で確かめます（判定の関数を引数で受け取る）。

**Pareto 分析**：複数の指標（例：長さ・計算時間・最小の余裕のマイナス）を**すべて小さいほどよい**とするとき、ほかのどの点にも
**支配されない**（すべての指標で同じか良く、少なくとも 1 つで真に良い点がない）点の集まりが **Pareto front** です。
""")
    task(3, "E1-X1 shortcut_path", "貪欲法", '''
def shortcut_path(points, collision_free):
    """貪欲なショートカット。i = 0 から、j = 最後の点から i + 2 まで減らしながら collision_free(points[i], points[j]) を調べ、
    最初に True になった j へ直接つなぐ（どれも False なら i + 1）。i = j として、最後の点に着くまで続ける。
    返す値は新しい点のリスト（points は変えない）。points が空なら ValueError"""
    # TODO: 上の手順
    ''' + STUB)
    task(3, "E1-X2 pareto_front", "支配関係", '''
def pareto_front(points, keys):
    """points（辞書のリスト）の中で、keys のすべての指標を「小さいほどよい」としたときに支配されない点の**番号**のリスト（昇順）を返す。
    値が None の指標は math.inf として扱う。同じ値の点どうしは支配しない（両方とも残る）"""
    # TODO: 各点について、ほかのどの点にも支配されないかを調べる
    ''' + STUB)
    md(CHECK)
    code('''
SP = [(0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (2.0, 1.0)]
check("すべて衝突しなければ両端だけ", shortcut_path, (SP, lambda p, q: True), [(0.0, 0.0), (2.0, 1.0)])
check("直接つなげない組があるとき", shortcut_path, (SP, lambda p, q: not (p == (0.0, 0.0) and q == (2.0, 1.0))),
      [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0)])
check("隣の点としかつなげないとき（元の経路）", shortcut_path, (SP, lambda p, q: math.dist(p, q) <= 1.0 + 1e-9), SP)
check_raises("空 → ValueError", shortcut_path, ([], lambda p, q: True), ValueError)
PTS = [{"a": 1, "b": 3}, {"a": 2, "b": 2}, {"a": 3, "b": 3}, {"a": 1, "b": 3}, {"a": 0, "b": None}]
check("Pareto front（同じ値は両方残す・None は inf）", pareto_front, (PTS, ["a", "b"]), [0, 1, 3, 4])
check("指標が 1 つ", pareto_front, (PTS[:4], ["a"]), [0, 3])
''')
