"""Notebook の Stage 0（研究の目的・座標系・環境・ルートの選択）と Stage 1（共通必須コア）。build_notebook.py から呼ぶ（教員用、配布しない）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    # ==================================================================
    # Stage 0
    # ==================================================================
    md("""
# E1：自律移動ロボットの経路計画と障害物回避アルゴリズムの比較研究
### Comparative Study of Path Planning and Obstacle Avoidance Algorithms for Autonomous Robots

**Programming Lab 2026 Team Project 1 ／ E1「自律移動ロボットの経路探索アルゴリズム」**

> E1 の正式なトピック名は「自律移動ロボットの経路探索アルゴリズム」です。上のタイトルは、この Starter が提案する研究テーマです。

## 目次

| Stage | 内容 | 対象 |
| --- | --- | --- |
| **Stage 0** | 研究の目的・ロボットの経路計画の特徴・座標系・環境・**研究ルートの選択** | 全員 |
| **Stage 1** | 共通必須コア：Occupancy Grid の近傍・Configuration Space（障害物の膨張）・線分の衝突判定・BFS・Dijkstra 法・A*・経路の評価 | **全員必須（8 関数）** |
| **Stage 2** | 研究ルート別の実装：A サンプリングに基づく計画（RRT・RRT*）・B 動的な環境での再計画・C 運動学の制約と経路の追従・D（発展）2 リンクのアーム | **選んだルートが必須** |
| **Stage 3** | 比較実験：共通の実験 C1〜C5 とルート別の実験・理論計算量と実測・Pareto 分析 | 全員＋選んだルート |
| **Stage 4** | 実際のロボットへの展開の考え方（ROS 2・Nav2・シミュレータ・実機。**この Starter では実行しない**） | 読む |
| **Stage 5** | 独自研究・Research Questions・まとめと発表 | 全員 |

VS Code では、左の「アウトライン（OUTLINE）」に見出しが表示されます。見出しの左の矢印で、章ごとに折りたためます。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
    md("""
## 学習ロードマップ

```
Stage 0 ─ 座標系を理解し、ルートを選ぶ（設定のセルの SELECTED_ROUTES）
   │
Stage 1 ─ 共通必須コア（全員、8 関数）
   │      get_valid_neighbors → inflate_obstacles → is_collision_free
   │      reconstruct_path → bfs_path → dijkstra_path → astar_path → calculate_path_metrics
   │
Stage 2 ─ 選んだルートの実装
   │      A：nearest_node・steer・rrt_plan・choose_parent・rewire・rrt_star_plan（6）
   │      B：update_observed_map・should_replan・replan_route・evaluate_dynamic_planner（4）
   │      C：unicycle_step・select_lookahead_point・heading_controller・pure_pursuit・evaluate_path_tracking（5）
   │      D（発展）：forward_kinematics・arm_configuration_free・joint_space_plan（3）
   │      共通の発展：shortcut_path・pareto_front（2）
   │
Stage 3 ─ 比較実験（共通 C1〜C5 ＋ 選んだルートの実験）・計算量と実測・Pareto
   │
Stage 4 ─ （読む）実ロボットへの展開
   │
Stage 5 ─ 独自研究・まとめ
```

## 研究ルート選択表

| ルート | テーマ | 中心の問い | 追加の必須関数 | 必須の合計（コア 8 ＋） |
| --- | --- | --- | --- | --- |
| **A：Sampling-based Planning** | 連続空間のサンプリングに基づく計画 | 格子の探索（A*）と RRT・RRT* は、経路の長さ・成功率・計算時間・衝突判定の回数でどう違うか | 6 | **14** |
| **B：Dynamic Replanning** | 動的な環境・未知の障害物 | 観測から再計画する方式（固定・変化の検出・周期）で、到達率・安全・時間はどう変わるか | 4 | **12** |
| **C：Kinematics & Path Tracking** | 運動学の制約と経路の追従 | 計画した経路は、速度・角速度の制限のあるロボットが**実際にたどれるか** | 5 | **13** |
| **D：Manipulator（発展）** | 2 リンクのアームの関節空間 | 作業空間の障害物は、関節空間（C 空間）でどんな形になるか | 3（発展） | — |

- 1 チームで **1 つのルート**を選ぶのが基本です（必須の合計は 12〜14 関数）。2 つ選ぶ場合は教員と相談してください。
- 共通の発展（shortcut_path・pareto_front）と Route D は選択です。D は A・B・C のどれかと組み合わせます。
- **選んだルートでは、複数のアルゴリズムの自己実装・理論計算量・実測の計算資源・比較実験が必須**です。
""")
    chapter("第0章　研究の目的：ロボットの経路計画は「迷路の最短路」と何が違うか", "全員（読む）", "なし",
            "グラフの最短路と、ロボットの経路計画の違い", "なし", "—", "第0.2章（座標系）")
    md("""
迷路の最短路は「マスからマスへ」のグラフの問題です。**ロボットの経路計画**では、さらに次のことを考えます。

| 考えること | 迷路の最短路 | ロボットの経路計画（この教材） |
| --- | --- | --- |
| 地図 | 文字の迷路 | **Occupancy Grid**（自由・障害物・**不明**）、解像度 [m/セル]、ワールド座標 [m] |
| ロボットの大きさ | 点 | **半径のある円**。障害物を半径の分だけ膨らませた **Configuration Space（C 空間）** で計画する |
| 移動 | 上下左右 | 4 近傍・8 近傍（斜めは √2）、**角のすり抜けの禁止**、連続空間の線分 |
| 衝突 | マスが壁かどうか | **線分と障害物の距離**（すき間をすり抜けない判定）、地図の外も障害物 |
| 計画の方法 | BFS・DFS | BFS・Dijkstra 法・A*（格子）、**RRT・RRT***（連続空間のサンプリング） |
| 環境 | 変わらない | **動く障害物・地図にない障害物**（観測と再計画） |
| 実行 | 経路ができれば終わり | **速度・角速度の制限**のあるロボットが経路を**たどれるか**（経路の追従） |
| 評価 | 手数 | 長さ・曲がる量・障害物との余裕・成功率・計算時間・メモリ・衝突判定の回数 |

**この研究の目標**は、「どのアルゴリズムが一番よいか」を決めることではなく、**条件（地図・ロボットの大きさ・環境の変化・計算の制限）によって
変わる性能の差とトレードオフを、自分で実装・測定して明らかにすること**です。

**注意**：この教材はすべてシミュレーションです。**シミュレーションでの成功は、実機での安全を保証しません**（Stage 4）。
""")
    chapter("第0.2章　座標系・環境・安全・研究ルートの設定", "全員", "なし",
            "(行, 列) と (x, y) の区別、外部に接続しない設定の確認、研究ルートの選択", "なし", "—", "第0.3章")
    md("""
### 座標系（とても大切）

```
   行 r（上から）                    y [m]（上向き）
   ↓                                 ↑
 r=0  . . . . #                  0.3 ┼ . . . . #
 r=1  . # # . .        ⇔         0.2 ┼ . # # . .      セル (r, c) の中心：
 r=2  S . . . G                  0.1 ┼ S . . . G        x = x0 + (c + 0.5)·res
      c=0 1 2 3 4                  0 ┼──┼──┼──┼──┼→ x [m]   y = y0 + (H − r − 0.5)·res
                                     0  0.1 ...
```

- **セル**は `(r, c)`（行・列）、**点**は `(x, y)`（メートル）。`r` が増えると `y` は**減る**。
- 原点 `(x0, y0)` は地図の**左下の角**。地図の外は障害物として扱う。
- 変換は教員提供の `grid.cell_to_world((r, c))`・`grid.world_to_cell((x, y))` を使う（自分で書き直さない）。

### 環境と安全
- **必須の課題は Python の標準ライブラリだけで動きます**（Python 3.10 以上）。matplotlib は**任意**（なければ文字の地図を表示）。
- **Run All でインターネット・外部のシミュレータ・実機には接続しません。**データはすべてこのフォルダの中の人工の地図です。
- **共同作業**：この Notebook はチームで 1 つです。同じ Notebook を同時に編集しない・担当の関数と章を決める・作業の前に `git pull`・
  **出力を消してから**コミットする（README の「チームでの共同作業」）。各自の実験用の補助 Notebook を作ってもよいですが、
  **学生実装課題の正本はこのメイン Notebook** です。
""")
    md(TEACHER + "　設定（**SELECTED_ROUTES をチームで選んだルートに書きかえます**）と、教員提供のモジュールの読み込み。")
    code('''
# ---- 研究ルートの選択（チームで選んだルートだけを残す。最初は全部を表示）----
SELECTED_ROUTES = {"A", "B", "C", "D"}
# ---- 実験の規模（Run All の時間を抑える。研究で増やすときは results/ に記録を残す）----
QUICK = True              # True：小さな規模で実行（数分以内）。False：繰り返しの回数・地図の大きさを増やす

import os, sys, platform
from pathlib import Path
if not Path("pathenv.py").exists():          # 親フォルダ（モノレポ・チームのリポジトリの外側）から開いた場合
    for _cand in (Path("e1-robot-path-planning"), Path("e1-robot-path-planning-starter")):
        if (_cand / "pathenv.py").exists():
            os.chdir(_cand)
            break
if os.getcwd() not in sys.path:
    sys.path.insert(0, os.getcwd())
import math, random, statistics, time
import pathenv, pathgeometry, pathdata, pathsim, pathbench, pathcheck, pathviz
from pathenv import FREE, OCCUPIED, UNKNOWN
from pathcheck import check, check_raises, check_state, run_if_implemented, summary


def route(r):
    """選んだルートなら True。選んでいなければ [スキップ] と表示して False（未選択のルートの実験は実行しない）"""
    if r in SELECTED_ROUTES:
        return True
    print(f"[スキップ] Route {r} は選択されていません（設定のセルの SELECTED_ROUTES）。")
    return False


print("Python", platform.python_version(), "／ matplotlib:", "あり" if pathviz.AVAILABLE else "なし（文字の地図で表示）")
print("選んだルート:", sorted(SELECTED_ROUTES), "／ 地図:", len(pathdata.list_maps()), "／ 動的シナリオ:", len(pathdata.list_scenarios()))
''')
    md(TEACHER + "　地図の例と座標の変換を見てみましょう（tiny_wall：3 行 5 列、解像度 1 m）。")
    code('''
grid, start, goal, meta = pathdata.load_map("tiny_wall")
print(grid, "／", meta["description"])
print(grid.render(marks={"S": start, "G": goal}))
print("start（セル）:", start, "→ 中心の座標 [m]:", grid.cell_to_world(start))
print("goal （セル）:", goal, "→ 中心の座標 [m]:", grid.cell_to_world(goal))
print("点 (2.2, 0.7) を含むセル:", grid.world_to_cell((2.2, 0.7)), "／ 地図の範囲 bounds:", grid.bounds())
print("障害物の正方形 boxes:", grid.boxes())
''')
    md(TEACHER + "　**学生実装課題の準備**（課題のセルが使うモジュールの読み込み。テストもこのセルを読み込みます。編集しないでください）。")
    code('''
# 【学生実装課題の準備】（このセルは編集しない）
import collections
import copy
import heapq
import itertools
import math
import random
import pathenv
import pathgeometry
''')

    # ==================================================================
    # Stage 1
    # ==================================================================
    stage("Stage 1　共通必須コア（全員）", """
全員が実装する 8 関数です。格子の地図の上で、**ロボットの大きさを考えた**最短経路を求め、連続空間での衝突を判定し、経路を評価します。
各関数のすぐ下の【動作確認】で [OK] になることを確かめながら進めてください。
**Notebook の動作確認に加えて、unittest の実行も必要です。**Notebook を保存してから、このフォルダで `python -m unittest discover -s tests` を実行し、
実装した必須課題に対応するテストがすべて成功することを目標に、テストで確かめながら進めましょう（TASKS.md の到達基準）。失敗が残っている場合は、その原因を調べることも大切な学習です。**Notebook の動作確認がすべて [OK] でも、
アルゴリズムの正しさが完全に保証されるわけではありません。**選んでいないルートや未実装の課題のテストがスキップ（skipped）になるのは想定どおりです。
""")

    # ---------------- 1.1 近傍 ----------------
    chapter("第1.1章　Occupancy Grid の近傍（4 近傍・8 近傍・角のすり抜けの禁止）", "Level 1（必須）", "なし",
            "移動できる隣のセルとコスト、斜めの移動の条件", "—", "近傍のリスト", "第1.2章")
    md("""
**4 近傍**は上・右・下・左（コスト 1）、**8 近傍**はそれに斜め 4 方向（コスト √2）を加えます。
斜めの移動は、**横に並ぶ 2 つのセルの両方が自由なときだけ**許します（**角のすり抜け（corner cutting）の禁止**）。

```
 . #        S から右下の G へ斜めに進むと、# の角をかすめる（ロボットの体が当たる）。
 S .   →    → 斜めの移動は禁止。右に 1 つ進んでから上へ。
```
""")
    task(1, "E1-C1 get_valid_neighbors", "グラフの隣接・4 近傍と 8 近傍", '''
def get_valid_neighbors(grid, cell, connectivity=4):
    """cell から 1 回で移動できる隣のセルと、そのコストのリスト [(隣のセル, コスト), ...] を返す。

    grid         : pathenv.GridMap（grid.is_free(セル) で「地図の中で FREE」かが分かる。地図の外・OCCUPIED・UNKNOWN は False）
    cell         : (r, c)
    connectivity : 4 か 8。それ以外は ValueError
    順序（固定）：pathenv.NEIGHBORS4（上・右・下・左）、8 のときはそのあとに 右上・右下・左下・左上（pathenv.NEIGHBORS8 の順）
    コスト：上下左右は 1.0、斜めは pathenv.SQRT2（√2）
    条件：隣のセルが FREE であること。斜めはさらに、縦の隣 (r+dr, c) と横の隣 (r, c+dc) の**両方**が FREE であること
    """
    # TODO 1: connectivity から移動の一覧（pathenv.NEIGHBORS4 か NEIGHBORS8）を選ぶ。4・8 以外は ValueError
    # TODO 2: 各移動 (dr, dc) について隣のセルを作り、FREE でなければ飛ばす
    # TODO 3: 斜め（dr と dc がどちらも 0 でない）なら、縦の隣と横の隣の両方が FREE のときだけ、コスト √2 で加える
    # TODO 4: 上下左右ならコスト 1.0 で加える
    ''' + STUB)
    hints("""`for dr, dc in moves:` で `nxt = (r + dr, c + dc)`。`grid.is_free(nxt)` は地図の外でも False を返すので、範囲の確認は要りません。""",
          """斜めかどうかは `dr != 0 and dc != 0`。縦の隣は `(r + dr, c)`、横の隣は `(r, c + dc)` です。""")
    md(CHECK)
    code('''
g_open, _, _, _ = pathdata.load_map("tiny_open")        # 3×3、障害物なし
g_corner, _, _, _ = pathdata.load_map("tiny_corner")    # S# / #G
g_side, _, _, _ = pathdata.load_map("tiny_corner_side") # S. / #G
R2 = pathenv.SQRT2
check("中央・4 近傍（上・右・下・左の順）", get_valid_neighbors, (g_open, (1, 1), 4),
      [((0, 1), 1.0), ((1, 2), 1.0), ((2, 1), 1.0), ((1, 0), 1.0)])
check("中央・8 近傍（斜めは √2）", get_valid_neighbors, (g_open, (1, 1), 8),
      [((0, 1), 1.0), ((1, 2), 1.0), ((2, 1), 1.0), ((1, 0), 1.0), ((0, 2), R2), ((2, 2), R2), ((2, 0), R2), ((0, 0), R2)])
check("左上の角（地図の外は通れない）", get_valid_neighbors, (g_open, (0, 0), 4), [((0, 1), 1.0), ((1, 0), 1.0)])
check("両側が障害物の斜めは禁止", get_valid_neighbors, (g_corner, (0, 0), 8), [])
check("片側が障害物の斜めも禁止", get_valid_neighbors, (g_side, (0, 0), 8), [((0, 1), 1.0)])
check_raises("connectivity=6 は ValueError", get_valid_neighbors, (g_open, (1, 1), 6), ValueError)
''')

    # ---------------- 1.2 C 空間 ----------------
    chapter("第1.2章　Configuration Space：ロボットの大きさと障害物の膨張", "Level 1（必須）", "なし",
            "円形のロボットを点として扱うための障害物の膨張、狭い通路", "C3（第3.3章）", "通れるセルの数・到達できるか", "第1.3章")
    md("""
半径 `r` の円形のロボットの**中心**が点 `p` にあるとき、ロボットが障害物に当たらない条件は「`p` と障害物の距離が `r` より大きい」ことです。
そこで、障害物を `r` だけ**膨らませた**地図（**Configuration Space**、C 空間）を作れば、ロボットを**点**として探索できます。

- セル `(r, c)` の**中心**から、いちばん近い障害物のセル（正方形）までの距離が `R = radius + margin` **以下**なら、そのセルを障害物にする。
- 地図の**辺**までの距離が `R` 以下のセルも障害物にする（地図の外は障害物）。
- 距離がちょうど `R`（接する）も障害物（安全側）。`margin` は位置の誤差などのための余裕。

**注意**：セルの中心だけで判定するので、膨張した格子地図は近似です（連続空間の正確な判定は第1.3章）。
""")
    task(1, "E1-C2 inflate_obstacles", "Configuration Space・距離", '''
def inflate_obstacles(grid, radius, margin=0.0):
    """障害物を R = radius + margin [m] だけ膨らませた**新しい** GridMap を返す（元の grid は変えない）。

    FREE のセル (r, c) について、次のどちらかなら OCCUPIED にする（UNKNOWN・OCCUPIED のセルはそのまま）：
      (a) セルの中心 p = grid.cell_to_world((r, c)) から、ある OCCUPIED のセルの正方形 grid.cell_box(セル) までの距離が R 以下
          （距離は pathgeometry.point_box_distance(p, box)）
      (b) p から地図の辺までの距離 pathgeometry.point_bounds_clearance(p, grid.bounds()) が R 以下
    R < 0 なら ValueError。R = 0 でも (b) により、中心が辺から 0 の距離のセルはない（中心は辺から res/2 離れている）ので、地図は変わらない。
    新しい地図は grid.with_cells({(r, c): pathenv.OCCUPIED, ...}) で作る。
    計算量の目安：各 FREE のセルについて、半径 R の範囲のセルだけを調べる（k = ceil(R / res) + 1 セル）。
    """
    # TODO 1: R = radius + margin を求め、負なら ValueError
    # TODO 2: 調べる範囲 k（セルの数）と、OCCUPIED のセルの集合を用意する
    # TODO 3: FREE の各セルについて、(b) 地図の辺までの距離、(a) 範囲の中の OCCUPIED のセルまでの距離 を調べる
    # TODO 4: 条件を満たすセルを集めて、grid.with_cells(...) で新しい地図を返す
    ''' + STUB)
    hints("""FREE のセルの一覧は `grid.free_cells()`、OCCUPIED は `set(grid.occupied_cells())`。""",
          """`for rr in range(r - k, r + k + 1):` と `for cc in range(c - k, c + k + 1):` の二重ループで、`(rr, cc)` が OCCUPIED の集合にあれば距離を計算します。""")
    md(CHECK)
    code('''
g_n, s_n, goal_n, _ = pathdata.load_map("tiny_narrow")   # 幅 1 セル（0.1 m）の通路
g_3 = pathenv.GridMap([[0, 0, 0], [0, 0, 0], [0, 0, 0]], resolution=1.0)
check("半径 0 では変わらない", inflate_obstacles, (g_n, 0.0), g_n)
check("半径 0.04 m：通路の中心は壁から 0.05 m なので通れる", inflate_obstacles, (g_n, 0.04), g_n)
check("半径 0.05 m：壁に接するので通れない（通路が消える）", inflate_obstacles, (g_n, 0.05),
      predicate=lambda g2: not g2.is_free(s_n) and not g2.is_free(goal_n) and g2.free_cells() == [])
check("radius + margin で判定（0.03 + 0.02 = 0.05）", inflate_obstacles, (g_n, 0.03, 0.02),
      predicate=lambda g2: g2.free_cells() == [])
check("地図の辺も障害物（3×3・1 m・半径 0.6 m → 中央だけ残る）", inflate_obstacles, (g_3, 0.6),
      predicate=lambda g2: g2.free_cells() == [(1, 1)])
check_raises("R < 0 は ValueError", inflate_obstacles, (g_3, -0.5), ValueError)
''')
    md(EXPERIMENT + "　膨張した地図を見てみましょう（room、半径 0.1 m）。黒が元の障害物＋膨張した部分です。")
    code('''
g_room, s_room, goal_room, _ = pathdata.load_map("room")
g_inf = run_if_implemented(inflate_obstacles, g_room, 0.1)
if g_inf is not None:
    print("自由なセル:", len(g_room.free_cells()), "→ 膨張後:", len(g_inf.free_cells()))
    pathviz.show_grid(g_inf, marks={"S": s_room, "G": goal_room}, title="room: inflated by 0.1 m")
''')

    # ---------------- 1.3 衝突判定 ----------------
    chapter("第1.3章　連続空間の衝突判定（線分と障害物）", "Level 1（必須）", "なし",
            "線分と長方形の交差・距離、すり抜けない衝突判定", "C5（第3.5章）・Route A", "衝突の有無", "第1.4章")
    md("""
RRT や経路の平滑化では、2 点を結ぶ**線分**の上をロボットが動きます。線分の上の何点かだけを調べる方法（サンプリング）は、
間隔より細い障害物・角を**すり抜けて**しまいます。ここでは**線分全体**を正確に判定します。

半径 `radius` の円が線分 `p → q` に沿って動くとき、衝突しない条件：
1. `p`・`q` が地図の辺から `radius` より離れている（地図は凸なので、両端が内側なら線分も内側）
2. どの障害物の長方形 `box` についても、**線分と長方形が交わらず**、かつ**線分と長方形の距離が `radius` より大きい**

線分と長方形の距離（交わらないとき）は、次の 6 つの最小値です：`p` と box の距離、`q` と box の距離、box の 4 つの角と線分の距離。
""")
    task(1, "E1-C3 is_collision_free", "幾何・線分と長方形の交差（Liang–Barsky の方法）", '''
def is_collision_free(p, q, boxes, bounds, radius=0.0):
    """半径 radius の円が線分 p→q に沿って動くとき、障害物にも地図の辺にも当たらなければ True。

    p, q   : (x, y) [m]。p == q（長さ 0）でもよい（その点だけを判定）
    boxes  : 障害物の長方形のリスト [(xmin, ymin, xmax, ymax), ...]（grid.boxes()）
    bounds : 地図の範囲 (xmin, ymin, xmax, ymax)（grid.bounds()）
    衝突の定義：距離が radius **以下**なら衝突（接するのも衝突）。radius = 0 なら「線分が box に触れる（辺の上を含む）」と衝突。
    手順：
      1. p・q それぞれの pathgeometry.point_bounds_clearance(点, bounds) が radius 以下なら False
      2. 各 box について：
         (a) 線分と box が交わるか（下の Liang–Barsky の方法）。交われば False
         (b) 交わらなければ、距離 = min(point_box_distance(p, box), point_box_distance(q, box), 4 つの角と線分の距離)。radius 以下なら False
      3. どれにも当たらなければ True
    Liang–Barsky の方法：線分を p + t·(q − p)（0 ≤ t ≤ 1）と表し、t0 = 0, t1 = 1 から始めて、x と y のそれぞれについて
      ・方向の成分 d が 0 なら、p のその座標が [lo, hi] の外なら「交わらない」
      ・d ≠ 0 なら a = (lo − s)/d、b = (hi − s)/d（a > b なら入れかえ）、t0 = max(t0, a)、t1 = min(t1, b)。t0 > t1 なら「交わらない」
      最後まで残れば「交わる」。
    """
    # TODO 1: 両端の点と地図の辺の距離を調べる
    # TODO 2: 点と線分の距離を求める小さな関数を書く（線分の上の最も近い点：t を 0〜1 に制限した射影）
    # TODO 3: 各 box について、Liang–Barsky の方法で交わるかを調べる
    # TODO 4: 交わらなければ 6 つの距離の最小値を求め、radius 以下なら False
    ''' + STUB)
    hints("""点 `pt` と線分の距離：`t = ((pt - p)・(q - p)) / |q - p|²` を 0〜1 に制限し、`p + t·(q - p)` と `pt` の距離。長さ 0 なら t = 0。""",
          """交わる判定では、`for d, lo, hi, s in ((dx, xmin, xmax, p[0]), (dy, ymin, ymax, p[1])):` のようにまとめて書けます。""",
          """長方形の内側を線分が完全に通る場合（両端が box の外）も (a) で見つかります。(b) の 6 つの距離だけでは、この場合を見落とします。""")
    md(CHECK)
    code('''
BOX = [(1.0, 1.0, 2.0, 2.0)]
BD = (0.0, 0.0, 4.0, 4.0)
check("障害物の下を通る（半径 0）", is_collision_free, ((0.5, 0.5), (3.5, 0.5), BOX, BD, 0.0), True)
check("障害物の下を通る（半径 0.4、距離 0.5）", is_collision_free, ((0.5, 0.5), (3.5, 0.5), BOX, BD, 0.4), True)
check("ちょうど接する（半径 0.5）は衝突", is_collision_free, ((0.5, 0.5), (3.5, 0.5), BOX, BD, 0.5), False)
check("障害物を横切る（両端は外）", is_collision_free, ((0.5, 1.5), (3.5, 1.5), BOX, BD, 0.0), False)
check("角の近くを斜めに通る（角との距離 0.141…、半径 0.1）", is_collision_free, ((1.2, 3.0), (3.0, 1.2), BOX, BD, 0.1), True)
check("角の近くを斜めに通る（半径 0.15）", is_collision_free, ((1.2, 3.0), (3.0, 1.2), BOX, BD, 0.15), False)
check("地図の辺の上の点は衝突", is_collision_free, ((0.0, 3.0), (0.5, 3.0), BOX, BD, 0.0), False)
check("長さ 0 の線分（その点だけ）", is_collision_free, ((0.5, 0.5), (0.5, 0.5), BOX, BD, 0.1), True)
check("細い障害物をすり抜けない（幅 0.001 m の壁）", is_collision_free, ((0.5, 3.0), (3.5, 3.0), [(2.0, 2.5, 2.001, 3.5)], BD, 0.0), False)
''')

    # ---------------- 1.4 BFS ----------------
    chapter("第1.4章　経路の復元と幅優先探索（BFS）", "Level 1（必須）", "第1.1章",
            "親のたどり方、BFS は手数が最少（コストが最小とは限らない）", "C1（第3.1章）", "手数・コスト・展開したセルの数", "第1.5章")
    md("""
**親の辞書** `parents`（各セル → そのセルに来る直前のセル、開始は None）から、目標から開始へ親をたどって逆順にすると経路になります。

**幅優先探索（BFS）**は、開始から**手数（移動の回数）**の少ない順にセルを調べます。4 近傍（コストがすべて 1）では最短経路ですが、
**8 近傍では手数が最少でもコスト（距離）が最小とは限りません**（斜めは √2）。第1.5章の Dijkstra 法と比べます。

すべての探索の関数は、同じ形の辞書を返します：

| キー | 意味 |
| --- | --- |
| `found` | 経路が見つかったか |
| `path` | セルのリスト（開始〜目標）。見つからなければ None |
| `cost` | 経路のコスト（上下左右 1・斜め √2 の合計）。見つからなければ `math.inf` |
| `steps` | 手数（`len(path) - 1`）。見つからなければ None |
| `expanded` | **展開した**（取り出して隣を調べた）セルの数。目標を取り出したときは数えない |
| `generated` | 一度でも見つけた（親を記録した）セルの数（開始を含む） |
| `max_frontier` | 待ち行列（キュー・ヒープ）の長さの最大値（初めの 1 を含む） |
""")
    task(1, "E1-C4 reconstruct_path", "辞書・逆順", '''
def reconstruct_path(parents, goal):
    """parents（セル → 親のセル、開始の親は None）をたどって、開始〜goal のセルのリストを返す。

    goal が parents にない → KeyError。たどる回数が len(parents) を超えた（循環している）→ ValueError
    """
    # TODO 1: goal が parents になければ KeyError
    # TODO 2: goal から親を None になるまでたどってリストに加える（回数が多すぎたら ValueError）
    # TODO 3: 逆順にして返す
    ''' + STUB)
    md(CHECK)
    code('''
P = {(0, 0): None, (0, 1): (0, 0), (1, 1): (0, 1)}
check("3 セルの経路", reconstruct_path, (P, (1, 1)), [(0, 0), (0, 1), (1, 1)])
check("開始 = 目標", reconstruct_path, (P, (0, 0)), [(0, 0)])
check_raises("goal がない → KeyError", reconstruct_path, (P, (5, 5)), KeyError)
check_raises("循環 → ValueError", reconstruct_path, ({(0, 0): (0, 1), (0, 1): (0, 0)}, (0, 0)), ValueError)
''')
    task(1, "E1-C5 bfs_path", "待ち行列（collections.deque）・幅優先探索", '''
def bfs_path(grid, start, goal, connectivity=4):
    """幅優先探索で start から goal への経路を求め、上の表の形の辞書を返す。

    start・goal が FREE でない（地図の外・障害物・不明）→ ValueError
    手順（この順序で。テストは展開の数・経路まで確かめる）：
      parents = {start: None}、キュー = deque([start])、expanded = 0、max_frontier = 1
      キューが空でない間：
        cell = 左から取り出す
        cell == goal なら、経路を復元して結果を返す（目標の判定は**取り出したとき**）
        expanded を 1 増やす
        get_valid_neighbors(grid, cell, connectivity) の順に、parents にない隣を parents に記録してキューの右に入れる
        max_frontier = max(max_frontier, キューの長さ)
      見つからなければ found=False の結果を返す
    cost は経路の各移動のコスト（上下左右 1.0、斜め pathenv.SQRT2）の合計。generated = len(parents)
    """
    # TODO 1: start・goal を確かめる
    # TODO 2: 上の手順の探索
    # TODO 3: 見つかったとき・見つからなかったときの辞書を返す
    ''' + STUB)
    hints("""移動が斜めかは、隣り合う 2 つのセル `a`・`b` で `a[0] != b[0] and a[1] != b[1]`。""",
          """見つからないときの辞書：`{"found": False, "path": None, "cost": math.inf, "steps": None, "expanded": ..., "generated": ..., "max_frontier": ...}`""")
    md(CHECK)
    code('''
def valid_path(grid, start, goal, connectivity):
    """経路が start で始まり goal で終わり、すべて FREE で、隣り合うセルが移動できる関係か（独立の確認）"""
    def ok(res):
        p = res["path"]
        if not res["found"] or p[0] != start or p[-1] != goal or not all(grid.is_free(c) for c in p):
            return False
        for a, b in zip(p, p[1:]):
            dr, dc = b[0] - a[0], b[1] - a[1]
            if max(abs(dr), abs(dc)) != 1 or (connectivity == 4 and dr and dc):
                return False
            if dr and dc and not (grid.is_free((a[0] + dr, a[1])) and grid.is_free((a[0], a[1] + dc))):
                return False
        return res["steps"] == len(p) - 1
    return ok


g_w, s_w, goal_w, _ = pathdata.load_map("tiny_wall")
g_b, s_b, goal_b, _ = pathdata.load_map("tiny_blocked")
g_t, s_t, goal_t, _ = pathdata.load_map("tiny_weighted")
check("tiny_wall・4 近傍：6 手・コスト 6", bfs_path, (g_w, s_w, goal_w, 4),
      predicate=lambda r: valid_path(g_w, s_w, goal_w, 4)(r) and r["steps"] == 6 and r["cost"] == 6.0)
check("tiny_blocked：到達不能", bfs_path, (g_b, s_b, goal_b, 4),
      predicate=lambda r: r["found"] is False and r["path"] is None and r["cost"] == math.inf and r["steps"] is None)
check("tiny_weighted・8 近傍：5 手だがコストは 3 + 2√2", bfs_path, (g_t, s_t, goal_t, 8),
      predicate=lambda r: valid_path(g_t, s_t, goal_t, 8)(r) and r["steps"] == 5 and abs(r["cost"] - (3 + 2 * math.sqrt(2))) < 1e-9)
check("tiny_open・4 近傍：展開 8・生成 9・待ち行列の最大 3（手で数えられる）", bfs_path, (g_open, (0, 0), (2, 2), 4),
      predicate=lambda r: (r["expanded"], r["generated"], r["max_frontier"]) == (8, 9, 3))
check("開始 = 目標：0 手・展開 0", bfs_path, (g_w, s_w, s_w, 4),
      predicate=lambda r: r["path"] == [s_w] and r["cost"] == 0.0 and r["expanded"] == 0 and r["generated"] == 1)
check_raises("開始が障害物 → ValueError", bfs_path, (g_w, (0, 2), goal_w, 4), ValueError)
check_raises("目標が地図の外 → ValueError", bfs_path, (g_w, s_w, (9, 9), 4), ValueError)
''')

    # ---------------- 1.5 Dijkstra ----------------
    chapter("第1.5章　Dijkstra 法（コストの最小）", "Level 1（必須）", "第1.1章・第1.4章",
            "優先度付きキュー、古い項目の読み飛ばし、コストが最小の経路", "C1・C2", "コスト・展開の数", "第1.6章")
    md("""
**Dijkstra 法**は、開始からの**コスト**（距離）の小さい順にセルを確定します。8 近傍（斜め √2）でもコストが最小の経路が求まります。

`heapq` には「同じセルの古い項目」が残ります（コストが下がるたびに新しい項目を入れるため）。**取り出したセルが確定済み（closed）なら読み飛ばします**。
ヒープの項目は `(コスト, 入れた順の番号, セル)` にして、コストが同じときは**入れた順**で取り出します（結果を決定的にするため）。
""")
    task(1, "E1-C6 dijkstra_path", "優先度付きキュー（heapq）・Dijkstra 法", '''
def dijkstra_path(grid, start, goal, connectivity=4):
    """Dijkstra 法で、コストが最小の経路を求める（返す辞書は bfs_path と同じ形）。

    start・goal が FREE でない → ValueError
    手順：
      dist = {start: 0.0}、parents = {start: None}、heap = [(0.0, 0, start)]、counter = 1、closed = 空の集合、expanded = 0、max_frontier = 1
      heap が空でない間：
        (g, _, cell) を取り出す。cell が closed にあれば読み飛ばす（continue）
        cell == goal なら結果を返す（cost は g）
        closed に cell を加え、expanded を 1 増やす
        get_valid_neighbors の順に、各 (nxt, w) について ng = g + w。nxt が closed になく ng < dist.get(nxt, inf) なら
          dist・parents を更新し、(ng, counter, nxt) を入れて counter を 1 増やす
        max_frontier = max(max_frontier, len(heap))
    generated = len(dist)
    """
    # TODO 1: start・goal を確かめ、上の変数を用意する
    # TODO 2: ヒープから取り出し、確定済みなら読み飛ばす。目標なら結果を返す
    # TODO 3: 隣のセルのコストを更新してヒープに入れる
    # TODO 4: 見つからなければ found=False の結果
    ''' + STUB)
    md(CHECK)
    code('''
g_o, s_o, goal_o, _ = pathdata.load_map("tiny_open")
g_c, s_c, goal_c, _ = pathdata.load_map("tiny_corner")
check("tiny_weighted・8 近傍：コスト 5（BFS より小さい）", dijkstra_path, (g_t, s_t, goal_t, 8),
      predicate=lambda r: valid_path(g_t, s_t, goal_t, 8)(r) and abs(r["cost"] - 5.0) < 1e-9)
check("tiny_open・8 近傍：斜め 2 回 = 2√2", dijkstra_path, (g_o, s_o, goal_o, 8),
      predicate=lambda r: valid_path(g_o, s_o, goal_o, 8)(r) and abs(r["cost"] - 2 * math.sqrt(2)) < 1e-9 and r["steps"] == 2)
check("tiny_wall・4 近傍：コスト 6", dijkstra_path, (g_w, s_w, goal_w, 4),
      predicate=lambda r: valid_path(g_w, s_w, goal_w, 4)(r) and r["cost"] == 6.0)
check("tiny_corner・8 近傍：角のすり抜け禁止で到達不能", dijkstra_path, (g_c, s_c, goal_c, 8),
      predicate=lambda r: r["found"] is False and r["cost"] == math.inf)
check_raises("目標が障害物 → ValueError", dijkstra_path, (g_w, s_w, (1, 2), 4), ValueError)
''')

    # ---------------- 1.6 A* ----------------
    chapter("第1.6章　A*（ヒューリスティック）", "Level 1（必須）", "第1.5章",
            "f = g + h、許容的・整合的なヒューリスティック、展開の数の削減", "C1・C2", "コスト・展開の数", "第1.7章")
    md("""
**A*** は、`f(n) = g(n) + h(n)`（開始からのコスト＋目標までの推定コスト）の小さい順にセルを展開します。
`h` が**許容的**（本当のコスト以下）で**整合的**なら、コストが最小の経路が求まり、Dijkstra 法（`h = 0`）より展開が少なくなります。

| ヒューリスティック | 式（dr・dc は行・列の差の絶対値） | 4 近傍 | 8 近傍（斜め √2） |
| --- | --- | --- | --- |
| zero | 0 | 許容的（= Dijkstra 法） | 許容的 |
| manhattan | dr + dc | 許容的・整合的（最も情報が多い） | **許容的でない** |
| euclidean | √(dr² + dc²) | 許容的 | 許容的 |
| octile | max + (√2 − 1)·min | 許容的 | 許容的・整合的（最も情報が多い） |

ヒューリスティックは `pathenv.HEURISTICS[名前]`（教員提供）を使います。ヒープの項目は `(f, h, 入れた順の番号, セル)`：
f が同じなら h の小さい（目標に近い）ほうを先に取り出します。
""")
    task(1, "E1-C7 astar_path", "A*・ヒューリスティック", '''
def astar_path(grid, start, goal, connectivity=4, heuristic="manhattan"):
    """A* で経路を求める（返す辞書は bfs_path と同じ形）。

    heuristic : 名前（"zero"・"manhattan"・"euclidean"・"octile"）か、関数 h(cell, goal)
    start・goal が FREE でない → ValueError
    手順は dijkstra_path と同じ。ただし：
      g = {start: 0.0}、heap = [(h0, h0, 0, start)]（h0 = h(start, goal)）
      ヒープに入れる項目は (ng + hn, hn, counter, nxt)（hn = h(nxt, goal)）
      cost は g[goal]、generated = len(g)
    ヒューリスティックが許容的でないとき、返す経路はコストが最小とは限らない（それも実験で確かめる）。
    """
    # TODO 1: heuristic が文字列なら pathenv.HEURISTICS から関数を選ぶ
    # TODO 2: dijkstra_path と同じ手順で、ヒープの項目を (f, h, counter, セル) にする
    # TODO 3: 結果の辞書を返す
    ''' + STUB)
    md(CHECK)
    code('''
g_room, s_room, goal_room, _ = pathdata.load_map("room")
check("tiny_weighted・8 近傍・octile：コスト 5", astar_path, (g_t, s_t, goal_t, 8, "octile"),
      predicate=lambda r: valid_path(g_t, s_t, goal_t, 8)(r) and abs(r["cost"] - 5.0) < 1e-9)
check("tiny_wall・4 近傍・manhattan：コスト 6", astar_path, (g_w, s_w, goal_w, 4, "manhattan"),
      predicate=lambda r: valid_path(g_w, s_w, goal_w, 4)(r) and r["cost"] == 6.0)
check("tiny_open・4 近傍：f が同じなら h の小さい順 → 展開 4", astar_path, (g_open, (0, 0), (2, 2), 4, "manhattan"),
      predicate=lambda r: r["expanded"] == 4 and r["cost"] == 4.0)
check("room・8 近傍：コストはオクタイル距離 10 + 15√2（下限に達する経路がある）", astar_path, (g_room, s_room, goal_room, 8, "octile"),
      predicate=lambda r: valid_path(g_room, s_room, goal_room, 8)(r) and abs(r["cost"] - (10 + 15 * math.sqrt(2))) < 1e-9)
check("A* の展開は Dijkstra 法より少ない（room・8 近傍）", lambda: astar_path(g_room, s_room, goal_room, 8, "octile")["expanded"]
      < dijkstra_path(g_room, s_room, goal_room, 8)["expanded"], (), True)
check("heuristic に関数も渡せる（h = 0）", astar_path, (g_w, s_w, goal_w, 4, lambda a, b: 0.0),
      predicate=lambda r: r["cost"] == 6.0)
check("room・4 近傍：コストは 40（障害物を避けても マンハッタン距離どおり）", astar_path, (g_room, s_room, goal_room, 4, "manhattan"),
      predicate=lambda r: valid_path(g_room, s_room, goal_room, 4)(r) and r["cost"] == 40.0)
check("tiny_blocked：到達不能", astar_path, (g_b, s_b, goal_b, 4, "manhattan"),
      predicate=lambda r: r["found"] is False and r["path"] is None)
''')
    md(EXPERIMENT + "　room（20×30）で、展開したセルの数を比べます。A* は Dijkstra 法と同じコストで、展開がずっと少ないはずです。")
    code('''
for conn, hname in ((4, "manhattan"), (8, "octile")):
    rd = run_if_implemented(dijkstra_path, g_room, s_room, goal_room, conn)
    ra = run_if_implemented(astar_path, g_room, s_room, goal_room, conn, hname)
    if rd and ra:
        print(f"{conn} 近傍: Dijkstra コスト {rd['cost']:.3f} 展開 {rd['expanded']} ／ A*（{hname}）コスト {ra['cost']:.3f} 展開 {ra['expanded']}")
        if conn == 8:
            pathviz.show_grid(g_room, ra["path"], {"S": s_room, "G": goal_room}, title="room: A* (8-connected, octile)")
''')

    # ---------------- 1.7 評価 ----------------
    chapter("第1.7章　経路の評価（長さ・曲がる量・障害物との余裕）と統合", "Level 1（必須）", "第1.2〜1.6章",
            "経路の品質と安全の指標、独立した検証", "C5", "長さ・曲がる回数・最小の余裕", "Stage 2")
    md("""
経路の良さは長さだけではありません。ロボットは**曲がるたびに減速**し、**障害物に近い経路は危険**です。
点の列（ワールド座標）について、次を計算します。

| キー | 意味 |
| --- | --- |
| `length` | 長さ [m]（隣り合う点の距離の合計） |
| `n_points` | 点の数（**連続する同じ点は 1 つにまとめた後**） |
| `n_turns` | 向きが変わる点の数（曲がる角度が 1e-6 rad より大きい点） |
| `total_turn` | 曲がる角度の絶対値の合計 [rad] |
| `max_turn` | 曲がる角度の絶対値の最大 [rad]（点が 2 つ以下なら 0.0） |
| `min_clearance` | 各点の `clearance_fn(点)` の最小値（clearance_fn が None なら None） |

曲がる角度：点 a → b → c で、向き `atan2(b − a)` から `atan2(c − b)` への変化を `pathgeometry.angle_wrap` で (−π, π] にした値。
""")
    task(1, "E1-C8 calculate_path_metrics", "幾何・経路の品質の指標", '''
def calculate_path_metrics(points, clearance_fn=None):
    """点の列 [(x, y), ...] の評価指標の辞書（上の表のキー）を返す。points が空・None なら ValueError"""
    # TODO 1: 空なら ValueError。連続する同じ点をまとめる（タプルにして比べる）
    # TODO 2: 長さを求める
    # TODO 3: 3 点ずつ曲がる角度を求め、n_turns・total_turn・max_turn を求める
    # TODO 4: clearance_fn があれば各点の値の最小値
    ''' + STUB)
    md(CHECK)
    code('''
H = math.pi / 2
check("L 字（右へ 1、上へ 1）", calculate_path_metrics, ([(0, 0), (1, 0), (1, 1)],),
      {"length": 2.0, "n_points": 3, "n_turns": 1, "total_turn": H, "max_turn": H, "min_clearance": None})
check("まっすぐ（曲がらない）", calculate_path_metrics, ([(0, 0), (1, 0), (2, 0)],),
      {"length": 2.0, "n_points": 3, "n_turns": 0, "total_turn": 0.0, "max_turn": 0.0, "min_clearance": None})
check("同じ点の連続はまとめる", calculate_path_metrics, ([(0, 0), (0, 0), (1, 0)],),
      {"length": 1.0, "n_points": 2, "n_turns": 0, "total_turn": 0.0, "max_turn": 0.0, "min_clearance": None})
check("折り返し（π）", calculate_path_metrics, ([(0, 0), (1, 0), (0, 0)],),
      predicate=lambda m: m["n_turns"] == 1 and abs(m["max_turn"] - math.pi) < 1e-12)
check("clearance_fn の最小値", calculate_path_metrics, ([(0.5, 0), (1.0, 0), (2.0, 1.0)], lambda p: p[0]),
      predicate=lambda m: m["min_clearance"] == 0.5)
check("向き 3π/4 → −3π/4 の曲がる角度は π/2（正規化）", calculate_path_metrics, ([(0, 0), (-1, 1), (-2, 0)],),
      predicate=lambda m: abs(m["total_turn"] - H) < 1e-12)
check("右に曲がっても角度は正（絶対値）", calculate_path_metrics, ([(0, 0), (1, 0), (1, -1)],), predicate=lambda m: abs(m["total_turn"] - H) < 1e-12)
check_raises("空の経路 → ValueError", calculate_path_metrics, ([],), ValueError)
''')
    md(EXPERIMENT + "　**統合**：ロボット（半径 0.1 m）の経路を、C 空間で計画 → 座標に変換 → 評価 → **独立した検証**（pathgeometry.verify_path）。")
    code('''
ROBOT_RADIUS = 0.1
g_inf = run_if_implemented(inflate_obstacles, g_room, ROBOT_RADIUS)
res = run_if_implemented(astar_path, g_inf, s_room, goal_room, 8, "octile") if g_inf is not None else None
if res:
    pts = g_room.cells_to_points(res["path"])
    boxes, bounds = g_room.boxes(), g_room.bounds()
    m = run_if_implemented(calculate_path_metrics, pts, lambda p: pathgeometry.clearance(p, boxes, bounds))
    ver = pathgeometry.verify_path(pts, boxes, bounds, ROBOT_RADIUS, resolution=g_room.resolution)
    seg_ok = run_if_implemented(lambda: all(is_collision_free(a, b, boxes, bounds, ROBOT_RADIUS) for a, b in zip(pts, pts[1:])))
    print("経路の指標:", {k: round(v, 3) if isinstance(v, float) else v for k, v in (m or {}).items()})
    print("独立した検証（間隔をあけて調べる）:", "衝突なし" if ver["ok"] else f"衝突（線分 {ver['first_bad_segment']}）",
          f"／ 最小の余裕 {ver['min_clearance']:.3f} m")
    print("線分の判定（is_collision_free）:", seg_ok)
    pathviz.show_world(g_room, {"A* in C-space": pts}, title="room: robot radius 0.1 m", radius=ROBOT_RADIUS)
''')
    md(THINK + """　（**記入欄**：このセルをダブルクリックして書きかえます）
1. 膨張しない地図（`g_room`）で計画した経路を、半径 0.1 m のロボットで検証すると、どうなりますか。理由は？
2. 膨張した格子地図で計画した経路が、連続空間の判定で衝突する可能性はありますか（セルの中心だけで判定していることに注意）。

- 回答：
""")
    md(TEACHER + "　Stage 1 の動作確認の集計です。")
    code('''
summary()
''')
