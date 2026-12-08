"""統合 Notebook（D2_delivery_route_optimization_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.d2_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- 学生実装課題のセルは「# 【学生実装課題：Level N】D2-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。
- 必須の実験は必須の関数だけを使う。選択の実験の関数名は optional_ で始める。

使い方（d2-delivery-route-optimization ディレクトリで）:
    <python> scripts/build_notebook.py [--output x.ipynb] [--force]
必要なライブラリ: nbformat（教員の開発環境のみ）
"""

import argparse
import hashlib
import json
import textwrap
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT_DIR / "D2_delivery_route_optimization_starter.ipynb"
GENERATOR_KEY = "d2_generator"

TEACHER = "**【教員提供コード】** そのまま実行してください。"
CHECK = "**【動作確認】** 上の課題のセルを実行してから、このセルを実行します。未実装のときは「[未実装]」と表示されます。"
PREDICT = "**【予測してから実行】**"
HINT = "**【ヒント】**"
THINK = "**【考察課題】**"
EXPERIMENT = "**【実験】**"
WRITE = "**【記入欄】** このセルをダブルクリックして書きかえます。"
STUB = 'raise NotImplementedError("学生実装課題")'

cells = []


def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


def task(level, task_id, lesson, body):
    """学生実装課題のセル。task_id に「（選択）」が付いていなければ必須"""
    kind = "選択" if "（選択）" in task_id else "必須"
    md(f"**【学生実装課題：Level {level}・{kind}】{task_id}** このセルの TODO を実装して、実行してください。（使う考え方：{lesson}）")
    code(f"# 【学生実装課題：Level {level}】{task_id}\n" + textwrap.dedent(body).strip())


def hints(h1, h2, h3):
    """3 段階のヒント（折りたたみ）。ヒント 3 は日本語の手順で、そのまま Python にはならない書き方にする"""
    md(f"""
    {HINT}（分からないときだけ、順番に開いてください）

    <details><summary>ヒント1：考え方</summary>

    {h1}

    </details>
    <details><summary>ヒント2：使う Python の機能</summary>

    {h2}

    </details>
    <details><summary>ヒント3：処理の手順</summary>

    ```text
    {textwrap.indent(textwrap.dedent(h3).strip(), "    ").lstrip()}
    ```

    </details>
    """)


# ======================================================================
# 表紙・第0章
# ======================================================================
md("""
# D2：配送ルートの最適化
## Delivery Route Optimization ― 宅配・フードデリバリー・ドローン・自律配送ロボットの最適化アルゴリズム

プログラミング演習　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。** 必須の課題・実験は**インターネット接続なし**で実行できます（API キー・アカウント登録もいりません）。
> - **学生が実装する関数は、すべてこの Notebook の中**（「【学生実装課題】」のセル）にあります。`.py` ファイル（データ・評価・シミュレーション環境）は教員提供で、編集しません。
> - 実データ（Amazon の実配送ルート、日本橋周辺の実道路、ドローンの実測飛行）は、**小さな抜粋を加工して同梱**しています。出典・ライセンスは `data/dataset_sources.md`。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　配送ルート最適化とは何か

## 0.1 入口の問い

- 宅配便のドライバーは、1 日に 100 か所以上を回ります。**どの順番で回れば**、早く・少ない燃料で終わるでしょうか？
- 地図上で近い 2 地点でも、**一方通行**や川・線路のために、道路では遠回りになることがあります。
- 料理は冷める前に届けたい。「時間指定」「積める量」「途中で入る注文」があると、何が変わるでしょうか？
- ドローンやレストランの配膳ロボットでは、何を最小にすべきでしょうか（距離？ 時間？ エネルギー？ 待ち時間？）

## 0.2 この課題で作るもの：Routing Engine と応用サービス

```text
Routing Engine（共通・必須）
  距離・コスト行列 → ルートの評価 → 全探索・最近傍法 → 2-opt → 道路上の最短経路（Dijkstra）→ 時間指定・容量
    ├── A. Parcel Delivery（宅配：Amazon の実配送ルート）           第8章（必須の実験 5）
    ├── F. Japan Urban Delivery（日本橋周辺の実道路：Tokyo Delivery Challenge） 第9章（必須の実験 3b）
    ├── B. Food Delivery（集荷 → 配達、途中で入る注文）             第10章（選択ルート A）
    ├── C. Drone Delivery（実測飛行のエネルギー）                     第11章（選択ルート B）
    ├── D. Restaurant Robot Delivery（配膳ロボット）                 第11章（チャレンジ ＋ 選択ルート C）
    └── E. Fleet Delivery（複数の車両・ロボット）                   第11章（選択ルート C）
```

## 0.3 問題の数理的な定義（混同しない）

| 問題 | 入力 | 出力 | 主な制約 | 評価（最小化） |
| --- | --- | --- | --- | --- |
| **最短経路問題**（Shortest Path） | グラフ（交差点・道路と長さ）、出発・到着の 2 点 | **2 地点の間**の経路（ノードの列） | 存在する辺だけを通る・一方通行 | 経路の長さ（時間） |
| **巡回セールスマン問題**（TSP） | 地点の集合、地点の間のコスト行列（対称） | **複数地点を訪問する順番** | すべてちょうど 1 回、拠点に戻る | 総コスト |
| 非対称 TSP（ATSP） | 同上（A→B と B→A のコストが違う） | 同上 | 同上 | 同上（逆向きのルートはコストが違う） |
| 配送計画問題（VRP） | 地点・車両の台数 | 車両ごとの担当と順番 | 各地点を 1 台が担当 | 総コスト（台数・最大時間） |
| 容量制約つき VRP（CVRP） | ＋ 需要・車両の容量 | 同上 | 1 回に積む量 ≤ 容量 | 同上 |
| 時間枠つき VRP（VRPTW） | ＋ 時間枠・サービス時間 | 同上 ＋ 時刻 | 期限（Hard）または遅れのペナルティ（Soft） | 総コスト・遅れ |
| 集荷・配達問題（Pickup and Delivery） | 集荷地点と配達地点の組 | 順番 | **集荷が配達より前** | 総時間・配達までの時間 |
| 動的配送問題（Dynamic VRP） | 途中で入る注文・外乱 | 再計画したルート | **実行済みの部分は変えられない** | 同上 |
| 複数エージェントの経路探索（MAPF） | 複数のロボットの出発・目的地 | 衝突しない経路 | 同じ時刻に同じ場所にいない | 合計時間・最大時間 |

**最短経路と TSP の関係**：道路の上では、まず**配送地点のすべての組について最短経路**（Dijkstra）を求めてコスト行列を作り、
その行列を使って**訪問の順番**（TSP・VRP）を決めます。TSP の「順番」と、道路の上を実際に走る「経路」は別物です（道路の交差点は何度通ってもよい）。

- **実行可能解**：制約をすべて満たす解。**最適解**：実行可能解の中で評価が最も良い解。
- **ヒューリスティック**（最近傍法・2-opt）：速いが、最適解を見つける保証はない。**全探索**：最適解を保証するが、N! 通りを調べるので N が小さいときだけ。
- 解がない場合（到達できない地点がある・容量を超える注文がある）は、**解がないことを隠さずに報告**します（`ValueError`・未割当のリスト・`math.inf`）。

## 0.4 Research Questions（必須の実験との対応）

| RQ | 問い | 実験 |
| --- | --- | --- |
| RQ1 | 配送地点の数が増えると、計算時間はどう変わるか | **実験 1（必須）** |
| RQ2 | 最近傍法の解は、2-opt でどのくらい改善できるか | **実験 1・2（必須）** |
| RQ3 | 直線距離と道路・通路の距離では、配送順はどう変わるか | **実験 3a・3b（必須）** |
| RQ4 | 時間指定・積載容量を考えると、ルートはどう変わるか | **実験 4（必須）** |
| RQ5 | 途中で注文が入ったとき、どの再計画の戦略が有効か | 選択（第10章） |
| RQ6 | 複数の車両・ロボットへの分担で、効率はどう変わるか | 選択（第11章） |
| RQ7 | 総移動距離・配送時間・待ち時間・エネルギーの間のトレードオフ | 選択（第11・12章） |
| RQ8 | Synthetic data と実データで、アルゴリズムの優劣は一致するか | **実験 5（必須）** ＋ 選択 |
| RQ9 | 実際の配送員の配送順と、アルゴリズムの出力はどう違うか | **実験 5（必須）** |
| RQ10 | 移動コストの変動・注文の急増・故障に対して、どの戦略が頑健か | 選択（第10・11章） |
| RQ11 | 日本の都市部の道路構造・一方通行は、配送の最適化にどう影響するか | **実験 3b（必須）** ＋ 選択 |
| RQ12 | 時間帯別の交通状況を考えた戦略は、固定のコストより有効か | 選択（第9章、交通の係数は仮定） |

特定のアルゴリズムが「必ず優れている」という結論は、教材では決めていません。

## 0.5 必須と選択

| 区分 | 関数 | 扱い |
| --- | --- | --- |
| Level 1（第2・3章） | `euclidean_distance`・`build_cost_matrix`・`route_cost`・`nearest_neighbor`・`brute_force_tsp` | **必須 5** |
| Level 2（第4〜6章） | `two_opt`・`dijkstra`・`reconstruct_path`・`evaluate_schedule`・`split_by_capacity` | **必須 5** |
| 実験 1〜5（第5〜9章） | 計算量・分布・直線距離と道路距離（Synthetic と日本の実道路）・配送の制約・Amazon の実配送 | **必須** |
| ルート A：Food & Dynamic（第10章） | `insert_new_order`・`pickup_delivery_route` | 選択 |
| ルート B：Drone & Energy（第11章） | `fit_energy_model`・`plan_drone_trips` | 選択 |
| ルート C：Robot & Fleet（第11章） | `astar_path`・`assign_orders_to_vehicles` | 選択 |
| 共通（第12章） | `pareto_front` | 選択 |
| 独自研究（第12章） | 少なくとも 1 つの応用研究または独自の研究 | **必須** |

選択のルートは互いに独立しています。**全部を実装する必要はありません。** 必須の関数だけでも、Restaurant Delivery Challenge（第11章）と多くの選択実験を実行できます。

## 0.6 Notebook の使い方

1. 上から順に実行します（Kernel を再起動したら、第0章の 2 つの準備のセルから）。
2. 【学生実装課題】のセルを実装 → 実行 → すぐ下の【動作確認】を実行。
3. 【実験】は必須の関数がそろうと実行されます（未実装なら `[スキップ]`）。
4. 【考察課題】【記入欄】に、結果から言えること・言えないことを書きます。

| 表示 | 意味 |
| --- | --- |
| `[OK]` / `[NG]` | 期待どおり／結果が仕様と違う、または変えてはいけない入力（ルート・行列・グラフ）が変わった |
| `[未実装]` / `[スキップ]` | 関数がまだ TODO のまま／使う関数が未実装なので実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の中の誤り）。種類・メッセージ・場所を表示する |

**安全のための約束**：この教材は教育用のシミュレーションです。実際の車両・ドローン・ロボットの案内・安全制御・飛行計画には使いません。
""")
md(TEACHER)
code("""
import importlib.util
import os
import sys
from pathlib import Path

print("Python version:", sys.version)
print("Python executable:", sys.executable)
print("Working directory:", Path.cwd())

# モノレポの親フォルダから開いた場合でも動くように、教材のフォルダに移動する
if not Path("routedata.py").exists() and Path("d2-delivery-route-optimization", "routedata.py").exists():
    os.chdir("d2-delivery-route-optimization")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing = [f for f in ["routedata.py", "routecheck.py", "routebench.py", "routeviz.py", "visual_style.py", "roadgraph.py", "deliveryenv.py",
                       "data/tiny/tiny_instances.json", "data/real/amazon/amazon_routes_small.json",
                       "data/real/japan/nihonbashi_edges.csv", "data/real/drone/drone_flights_summary.csv"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing else f"見つかりません {missing}")
found = importlib.util.find_spec("matplotlib") is not None
print(f"[確認] matplotlib: {'あり' if found else 'なし（図の代わりに文字で表示します）'}")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import math
import statistics

import deliveryenv
import roadgraph
import routebench
import routecheck
import routedata
import routeviz
from routecheck import check, check_raises, check_state, run_if_implemented

T = {name: routedata.load_tiny(name) for name in routedata.TINY_NAMES}
print("準備ができました。Tiny のデータ:", ", ".join(T))
FONT = routeviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("図の日本語表示:", "あり" if routeviz.label("あ", "") else "なし（英語で表示します）")
""")
md("**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
import copy
import heapq
import itertools
import math
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　データの種類と Tiny data

この教材のデータは 5 種類です。**どの数値が実測で、どの数値が仮定かを区別する**ことが、この課題の大事な練習です。

| 種類 | 内容 | この教材での例 |
| --- | --- | --- |
| **Tiny** | 手で確かめられる、答えが分かっている小さなデータ | `data/tiny/tiny_instances.json`（旧 D2 の Town 1・Town 2 を含む 13 件） |
| **Synthetic** | 比較実験のために、条件をそろえて作る人工データ（seed で再現） | `routedata.make_points`・`make_orders`、`roadgraph.make_grid_city`（架空の街） |
| **Benchmark** | 研究で使われる標準問題 | TSPLIB の読み込み関数だけ（ファイルは**同梱していない**：再配布の条件を確認できなかった） |
| **Real-world** | 実際の配送・実測・実環境の地図 | Amazon の**実配送ルート**（米国・2018 年）、**日本橋周辺の実道路**（OpenStreetMap）、ドローンの**実測飛行** |
| **Hybrid** | 実環境の地図 ＋ 架空の注文 | Tokyo Delivery Challenge（実道路の交差点に**架空の**拠点・配送地点・注文） |

- 日本国内の**実配送の記録**（どの家にいつ届けたか）は、公開されていて再配布できるものが見つからなかったため、同梱していません（`data/optional/README.md`）。
  日本のデータは「**実道路**（OpenStreetMap）＋ **架空の注文**」です。**架空の注文を実際の配送記録と呼ばない**でください。
- Real-world のデータも、元のデータの一部を加工したものです（加工の方法は `data/dataset_sources.md`）。

## 1.1 共通の表し方

```text
地点      : 番号 0, 1, ..., n−1。points[i] = (x, y)。番号 0 が配送拠点（depot）
コスト行列 : cost[i][j] = i から j へのコスト（距離・時間）。cost[i][i] = 0。到達できなければ math.inf。非対称でもよい
ルート    : 配送先の訪問順のリスト（拠点を含めない）。[3, 1, 2] は 拠点 → 3 → 1 → 2 → 拠点
N         : 配送先の数（拠点を除く）。地点の数は N + 1
グラフ    : {ノード: [(隣のノード, 重み), ...]}（有向。一方通行は片方向の辺だけ）
```

**単位を混ぜない**：Synthetic の距離は km・時間は分、Amazon は秒、日本橋の道路は m、ドローンは m・Wh・W・g。
**緯度経度（度）の差をそのまま m にしない**（下のセルで確かめます）。
""")
md(TEACHER)
code("""
print("■ Tiny のデータ（地点の数・説明）")
routebench.print_table([{"name": k, "地点・ノード": len(v.get("points", v.get("cost", v.get("graph", v.get("grid", []))))),
                         "説明": v["note"][:46]} for k, v in T.items()])
print()
print("■ 緯度経度の差をそのまま距離にしない（日本橋の道路の 2 つの交差点）")
road = roadgraph.load_nihonbashi()
a, b = sorted(road["latlon"])[:2]
(la1, lo1), (la2, lo2) = road["latlon"][a], road["latlon"][b]
print(f"  度の差のユークリッド距離: {math.hypot(la1 - la2, lo1 - lo2):.6f} 度（m ではない）")
print(f"  Haversine（大円距離）     : {roadgraph.haversine_m(la1, lo1, la2, lo2):.1f} m")
print("  1 度の長さは、緯度方向では約 111 km、経度方向では約 111 km × cos(緯度)（東京では約 90 km）")
routeviz.plot_route(T["town2"]["points"], None, 0, title=routeviz.label("Tiny：Town 2 の配送地点", "Tiny: Town 2"),
                    labels={i: i for i in range(len(T["town2"]["points"]))});
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　距離行列と配送ルートの評価（Level 1：必須）

## 2.1 仕様

| 関数 | 仕様 |
| --- | --- |
| `euclidean_distance(a, b)` | 2 点 `(x, y)` の間のユークリッド距離。座標が 2 つでなければ `ValueError` |
| `build_cost_matrix(points, metric="euclidean")` | n × n のリストのリスト。`"euclidean"` または `"manhattan"`（\\|Δx\\| + \\|Δy\\|）。対角は 0。それ以外の metric は `ValueError`。points を変えない |
| `route_cost(route, cost, depot=0)` | 拠点 → route の順 → **拠点に戻る**までのコストの合計。route が空なら 0。到達できない区間（inf）があれば inf |

`route_cost` は、`cost[i][j]` を**行 = 出発、列 = 到着**として使います（非対称な行列では、向きを間違えると値が変わる）。
""")
task(1, "D2-L1-1", "座標・math.hypot", '''
def euclidean_distance(a, b):
    """2 点 a = (x, y)、b = (x, y) の間のユークリッド距離"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "D2-L1-2", "2 重のループ・リストのリスト", '''
def build_cost_matrix(points, metric="euclidean"):
    """地点の座標のリストから、コスト行列（n × n のリストのリスト）を作る"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "D2-L1-3", "累積和・拠点への帰着", '''
def route_cost(route, cost, depot=0):
    """拠点 → route の順 → 拠点 のコストの合計"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "距離行列は「すべての 2 地点の組」の距離の表です。ルートのコストは、拠点から出発して、route の順に 1 区間ずつコストを足し、最後に拠点へ戻る区間を足します。",
    "`math.hypot(dx, dy)`、`[[0.0] * n for _ in range(n)]`（`[[0.0] * n] * n` は同じリストを n 回参照するので使わない）、`for c in route:`、`abs()`。",
    """
    euclidean_distance：座標の数を確かめる → x の差と y の差から距離を求める
    build_cost_matrix  ：metric を確かめる → n × n の 0 の表を作る → i ≠ j のすべての組について、metric の距離を入れる
    route_cost         ：合計 = 0、前の地点 = 拠点 → route の各地点について「前の地点 → その地点」のコストを足し、前の地点を更新
                         → 最後に「前の地点 → 拠点」を足す
    """)
md(CHECK)
code("""
check("距離：3-4-5 の直角三角形", euclidean_distance, ((0, 0), (3, 4)), 5.0)
check("距離：同じ点は 0", euclidean_distance, ((1.5, 2.0), (1.5, 2.0)), 0.0)
check_raises("距離：座標が 3 つ → ValueError", euclidean_distance, ((0, 0, 0), (1, 1)), ValueError)
check("行列：manhattan", build_cost_matrix, ([(0, 0), (3, 4)], "manhattan"), [[0.0, 7.0], [7.0, 0.0]])
check("行列：大きさ・対角 0・対称（square4）", lambda: build_cost_matrix(T["square4"]["points"]), (),
      predicate=lambda m: len(m) == 4 and all(len(r) == 4 for r in m) and all(m[i][i] == 0 for i in range(4))
      and all(m[i][j] == m[j][i] for i in range(4) for j in range(4)) and abs(m[0][2] - math.sqrt(2)) < 1e-9)
check("行列：行が別々のリスト（1 か所を変えても他の行は変わらない）", lambda: build_cost_matrix([(0, 0), (1, 0), (2, 0)]), (),
      predicate=lambda m: len({id(r) for r in m}) == 3)
check("行列：地点 0 件 → []", build_cost_matrix, ([],), [])
check_raises("行列：知らない metric → ValueError", build_cost_matrix, ([(0, 0)], "chebyshev"), ValueError)
check("コスト：配送先 1 件は往復（single：10）", lambda: route_cost([1], build_cost_matrix(T["single"]["points"])), (), 10.0)
check("コスト：空のルートは 0", route_cost, ([], [[0.0]]), 0.0)
check("コスト：拠点へ戻る区間を含む", route_cost, ([1], [[0, 3], [4, 0]]), 7.0)
A = T["asymmetric"]
check("コスト：非対称な行列では向きでコストが違う（21 と 33）", lambda: (route_cost(A["expected"]["brute_force_route"], A["cost"]),
      route_cost(A["expected"]["brute_force_route"][::-1], A["cost"])), (), (21, 33))
check("コスト：拠点が 0 番でなくてもよい（depot=2）", route_cost, ([0, 1], [[0, 1, 5], [1, 0, 2], [5, 2, 0]], 2), 8)
check("コスト：到達できない区間があれば inf", lambda: route_cost([1, 2, 3], T["unreachable_matrix"]["cost"]), (), math.inf)
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　全探索と最近傍法（Level 1：必須）

## 3.1 仕様

| 関数 | 仕様 |
| --- | --- |
| `nearest_neighbor(cost, depot=0, customers=None)` | 拠点から出発し、**今いる地点から最もコストの小さい未訪問の配送先**へ進むことを繰り返す。同じコストなら**番号の小さい方**。customers を省略したら拠点以外のすべて。到達できる未訪問の配送先がなくなったら `ValueError`。戻り値はルート（リスト） |
| `brute_force_tsp(cost, depot=0, max_customers=8)` | すべての訪問順（N! 通り）を調べ、`(最適なルート, その総コスト)` を返す。配送先が max_customers を超えたら `ValueError`。配送先 0 件なら `([], 0.0)`。すべてのルートが inf なら `ValueError` |

- 全探索の同点（向きが逆のルートなど）は、どれを返してもよい（テストは総コストで確かめる）。
- **全探索は N が小さいときだけ**（8! = 40,320、10! = 3,628,800、15! ≈ 1.3 × 10¹²）。
""")
md(f"""
{PREDICT} Town 2（配送先 6 件）で、最近傍法は最適解を見つけるでしょうか？ 拠点から最初に向かう地点と、最後に戻る区間に注目して予測してから、下のセルを実行します。
""")
task(1, "D2-L1-4", "貪欲法・最小値の選択", '''
def nearest_neighbor(cost, depot=0, customers=None):
    """最近傍法。配送先の訪問順のリストを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "D2-L1-5", "順列の全列挙・最小値の更新", '''
def brute_force_tsp(cost, depot=0, max_customers=8):
    """全探索。(最適なルート, 最小の総コスト) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "最近傍法は「今いる場所から一番近いところへ行く」をくり返すだけで、先のことは考えません。全探索は、すべての順番を作って、route_cost で比べます。",
    "`min(候補, key=lambda j: (cost[current][j], j))`（同じコストなら番号の小さい方）、`list.remove()`、`itertools.permutations(customers)`、`math.inf`、`math.isinf()`。",
    """
    nearest_neighbor：未訪問の配送先のリストを作る → 今いる地点 = 拠点
                      → 未訪問がなくなるまで：コストが最小（同点は番号が小さい）の配送先を選ぶ → inf なら ValueError
                        → ルートに加え、未訪問から除き、今いる地点を更新
    brute_force_tsp ：配送先のリスト → 数が上限を超えたら ValueError → 最良 = (None, inf)
                      → すべての順列について route_cost を計算し、小さければ最良を更新 → 最良がなければ ValueError
    """)
md(CHECK)
code("""
for name in ["town1", "town2", "tie_nn", "duplicate", "single", "empty"]:
    check(f"最近傍法：{name}", lambda name=name: nearest_neighbor(build_cost_matrix(T[name]["points"])), (), T[name]["expected"]["nearest_neighbor"])
check("最近傍法：非対称な行列（行 = 出発）", nearest_neighbor, (A["cost"],), A["expected"]["nearest_neighbor"])
check("最近傍法：cost[今いる地点][候補] を使う（列と取り違えない）", nearest_neighbor, ([[0, 5, 1], [1, 0, 1], [9, 2, 0]],), [2, 1])
check("最近傍法：customers で一部だけ（[3, 1]）", lambda: nearest_neighbor(build_cost_matrix(T["town1"]["points"]), 0, [3, 1]), (),
      predicate=lambda r: sorted(r) == [1, 3])
check_raises("最近傍法：到達できない配送先 → ValueError", nearest_neighbor, (T["unreachable_matrix"]["cost"],), ValueError)
for name in ["town1", "town2", "square4", "tie_nn"]:
    check(f"全探索：{name} の最適な総コスト", lambda name=name: brute_force_tsp(build_cost_matrix(T[name]["points"])), (),
          predicate=lambda r, name=name: abs(r[1] - T[name]["expected"]["optimal_cost"]) < 1e-9
          and sorted(r[0]) == list(range(1, len(T[name]["points"])))
          and abs(route_cost(r[0], build_cost_matrix(T[name]["points"])) - r[1]) < 1e-9)
check("全探索：非対称（21）", brute_force_tsp, (A["cost"],), predicate=lambda r: r[1] == 21 and r[0] == [2, 3, 1])
check("全探索：配送先 0 件", lambda: brute_force_tsp([[0.0]]), (), ([], 0.0))
check_raises("全探索：配送先 9 件（上限 8）→ ValueError", brute_force_tsp, lambda: (build_cost_matrix(routedata.make_points(9)),), ValueError)
check_raises("全探索：すべてのルートが inf → ValueError", brute_force_tsp, (T["unreachable_matrix"]["cost"],), ValueError)
""")
md(TEACHER)
code("""
def town2_demo():
    cost = build_cost_matrix(T["town2"]["points"])
    nn = nearest_neighbor(cost)
    best, best_cost = brute_force_tsp(cost)
    print(f"最近傍法: {nn}  総距離 {route_cost(nn, cost):.3f}")
    print(f"全探索  : {best}  総距離 {best_cost:.3f}（最適）  差 {routebench.gap_percent(route_cost(nn, cost), best_cost):.1f}%")
    routeviz.plot_routes(T["town2"]["points"], {"nearest neighbor": nn, "optimal": best}, 0,
                         title=routeviz.label("Town 2：最近傍法と最適解（直線で結んだ訪問順）", "Town 2: NN vs optimal"),
                         labels={i: i for i in range(7)})


run_if_implemented(town2_demo)
""")
md(f"""
{THINK}（必須）Town 2 で、最近傍法が最適解を見つけられないのはなぜか。最近傍法の各ステップで「近い」地点を選んだ結果、最後にどんな移動が必要になったかで説明する。
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　2-opt と局所探索（Level 2：必須）

2-opt は、ルートの**一部分を逆順にする**ことで、ルートを改善する局所探索です。

```text
変更前：拠点 → A → [B → C → D] → E → 拠点
変更後：拠点 → A → [D → C → B] → E → 拠点    （B〜D の部分を反転：辺 A–B と D–E を、A–D と B–E に付け替える）
```

## 4.1 仕様

`two_opt(route, cost, depot=0)` → `(改善後のルート, 評価した候補の数)`

1. 今のルートと、その総コスト（`route_cost`）から始める。
2. すべての `0 ≤ i < j < len(route)` について、`route[i..j]`（両端を含む）を逆順にした候補を作り、**候補のルート全体の総コスト**を `route_cost` で計算する（評価の回数を数える）。
3. 候補が今のルートより**短ければ**（1e-9 より大きく改善したら）今のルートを更新する。
4. 1 周しても改善がなくなるまで 2〜3 をくり返す（停止条件）。

- **拠点は動かさない**（ルートに拠点を入れない）。配送先の重複・欠落を作らない。**入力の route を変えない**（新しいリストを返す）。
- **非対称なコスト**では、逆順にした部分の中の辺も向きが変わります。この教材では、**候補のルート全体を再評価**する正しい方法を使います
  （対称なコストを前提にした「4 本の辺の差だけを計算する」高速な方法は、非対称では誤り。発展として、対称な場合に限って試してよい）。
- 最初に見つけた改善を採用するか、1 周の中で最も良い改善を採用するかで、結果は変わってよい。どちらでも、結果は「**1 か所を逆順にしても改善しない**」ルート（2-opt の局所最適）になる。

**計算量**：1 周の候補は約 N²/2 個、1 個の評価に O(N) → 1 周 O(N³)。差分の計算を使う方法は 1 周 O(N²)。この 2 つを混同しない。
""")
task(2, "D2-L2-1", "局所探索・停止条件・部分の反転", '''
def two_opt(route, cost, depot=0):
    """2-opt。(改善後のルート, 評価した候補の数) を返す。route は変えない"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "「一部分を逆順にした候補」を全部作って、短くなるものがあれば採用、をくり返します。改善がなくなったら終わりです。",
    "スライス `r[:i] + r[i:j + 1][::-1] + r[j + 1:]`、`list(route)`（コピー）、`while improved:`、`route_cost`。",
    """
    今のルート = route のコピー、今のコスト = route_cost、評価の回数 = 0
    改善があった = True の間：
        改善があった = False
        すべての i < j について：i..j を逆順にした候補 → 候補のコスト（回数 +1）
            候補のコスト < 今のコスト − 1e-9 なら：今のルート・コストを更新、改善があった = True
    (今のルート, 評価の回数) を返す
    """)
md(CHECK)
code("""
def is_two_opt_local_optimum(r, cost):
    c = route_cost(r, cost)
    return all(route_cost(r[:i] + r[i:j + 1][::-1] + r[j + 1:], cost) >= c - 1e-9
               for i in range(len(r)) for j in range(i + 1, len(r)))


check("2-opt：Town 2 を改善する（最近傍法 52.44 → 最適 41.87 まで）",
      lambda: two_opt(nearest_neighbor(build_cost_matrix(T["town2"]["points"])), build_cost_matrix(T["town2"]["points"])), (),
      predicate=lambda res: abs(route_cost(res[0], build_cost_matrix(T["town2"]["points"])) - T["town2"]["expected"]["optimal_cost"]) < 1e-6
      and sorted(res[0]) == [1, 2, 3, 4, 5, 6] and res[1] > 0)
check("2-opt：入力のルートと行列を変えない（結果は別のリスト）", two_opt, lambda: ([3, 1, 2], build_cost_matrix(T["square4"]["points"])),
      predicate=lambda res: sorted(res[0]) == [1, 2, 3] and abs(route_cost(res[0], build_cost_matrix(T["square4"]["points"])) - 4) < 1e-9)
check("2-opt：非対称なコストでも正しい（[1, 3, 2] の 33 → 21）", two_opt, lambda: ([1, 3, 2], T["asymmetric"]["cost"]),
      predicate=lambda res: route_cost(res[0], T["asymmetric"]["cost"]) == 21)
check("2-opt：結果は局所最適（Synthetic 12 件）", lambda: (lambda c: (two_opt(nearest_neighbor(c), c)[0], c))(
          build_cost_matrix(routedata.make_points(12, seed=5))), (),
      predicate=lambda rc: is_two_opt_local_optimum(*rc) and sorted(rc[0]) == list(range(1, 13)))
check("2-opt：空のルート・1 件", lambda: (two_opt([], [[0.0]])[0], two_opt([1], [[0, 1], [1, 0]])[0]), (), ([], [1]))
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　道路・通路のネットワークと最短経路（Level 2：必須）

## 5.1 仕様

| 関数 | 仕様 |
| --- | --- |
| `dijkstra(graph, source)` | `graph = {ノード: [(隣, 重み), ...]}`（有向、重み ≥ 0）。`(dist, pred)` を返す。dist は**グラフに出てくるすべてのノード**の最短距離（到達できなければ `math.inf`）、pred は最短経路で 1 つ前のノード（source と到達できないノードは `None`）。負の重みは `ValueError`、source がグラフにないなら `KeyError`。graph を変えない |
| `reconstruct_path(pred, source, target)` | pred をたどって source から target までのノードの列を返す。target == source なら `[source]`、到達できなければ `None`。pred が循環していたら `ValueError` |

- **優先度つきキュー**（`heapq`）を使ってよい。同じ距離のノードを比較できない場合に備えて、`(距離, 番号, ノード)` の形で入れるとよい。
- Dijkstra 法は**重みが負でない**ときに正しい。道路の長さ・時間は負にならない。
""")
task(2, "D2-L2-2", "優先度つきキュー・緩和", '''
def dijkstra(graph, source):
    """Dijkstra 法。(dist, pred) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "D2-L2-3", "後ろからたどる・逆順", '''
def reconstruct_path(pred, source, target):
    """source から target までの経路（ノードのリスト）。到達できなければ None"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "まだ確定していないノードのうち、距離が最も小さいものを取り出して確定し、その隣の距離を「今の距離 + 辺の重み」で更新（緩和）します。経路は、pred を target から source までさかのぼってから逆順にします。",
    "`heapq.heappush(heap, (d, counter, node))`・`heapq.heappop(heap)`、確定したノードの集合 `done`、`math.inf`、`list[::-1]`。",
    """
    dijkstra：source がなければ KeyError → すべてのノード（辺の先も含む）を集め、負の重みなら ValueError
              → dist = すべて inf、pred = すべて None、dist[source] = 0 → キューに (0, 番号, source)
              → キューが空になるまで：最小を取り出す → 確定済みなら飛ばす → 確定する
                → 隣 v について 今の距離 + 重み < dist[v] なら dist[v]・pred[v] を更新してキューに入れる
    reconstruct_path：target == source なら [source] → pred[target] が None なら None
                      → target から pred をたどって source まで集める（回数が多すぎたら ValueError）→ 逆順にして返す
    """)
md(CHECK)
code("""
G = T["road_small"]
check("Dijkstra：最短距離（E は到達できない → inf）", lambda: dijkstra(G["graph"], "A")[0], (),
      {"A": 0.0, "B": 2.0, "C": 3.0, "D": 6.0, "E": math.inf})
check("Dijkstra：pred（source と到達できないノードは None）", lambda: dijkstra(G["graph"], "A")[1], (),
      predicate=lambda p: p["A"] is None and p["E"] is None and p["D"] == "C" and p["C"] == "B")
check("Dijkstra：あとから見つかった長い経路で、短い距離を上書きしない", lambda: dijkstra({"s": [("a", 1), ("b", 1)], "a": [("c", 1)], "b": [("c", 5)], "c": []}, "s")[0]["c"], (), 2.0)
check("Dijkstra：辺の先にしか出てこないノードも dist に入る", dijkstra, ({"s": [("t", 1.5)]}, "s"),
      predicate=lambda r: r[0] == {"s": 0.0, "t": 1.5})
check("Dijkstra：graph を変えない", dijkstra, lambda: (G["graph"], "B"), predicate=lambda r: r[0]["A"] == math.inf)
check_raises("Dijkstra：負の重み → ValueError", dijkstra, ({"a": [("b", -1)], "b": []}, "a"), ValueError)
check_raises("Dijkstra：source がない → KeyError", dijkstra, ({"a": []}, "z"), KeyError)
check("経路：A → D", lambda: reconstruct_path(dijkstra(G["graph"], "A")[1], "A", "D"), (), ["A", "B", "C", "D"])
check("経路：到達できない（A → E）→ None", lambda: reconstruct_path(dijkstra(G["graph"], "A")[1], "A", "E"), (), None)
check("経路：source == target → [source]", lambda: reconstruct_path(dijkstra(G["graph"], "A")[1], "A", "A"), (), ["A"])
check_raises("経路：pred が循環 → ValueError", reconstruct_path, ({"a": "b", "b": "a", "s": None}, "s", "a"), ValueError)
GO = T["grid_obstacle"]
check("グリッド：壁を回り込む最短経路（10 マス × 0.5 m = 5.0 m）", lambda: (lambda g, s, t: (dijkstra(g, s)[0][t], len(reconstruct_path(dijkstra(g, s)[1], s, t)) - 1))(
          roadgraph.grid_to_graph(GO["grid"])["graph"], roadgraph.find_cells(GO["grid"], "S")[0], roadgraph.find_cells(GO["grid"], "G")[0]), (), (5.0, 10))
""")
md(f"""
{EXPERIMENT}（必須）**実験 3a：直線距離とグラフ距離（Synthetic の街）** — 架空の碁盤目の街（通行止め 10%・一方通行 20%）で、
配送地点の間の**ユークリッド距離**・**マンハッタン距離**・**道路上の最短経路の距離**（あなたの Dijkstra）を比べ、
それぞれの行列で計画したルート（最近傍法 ＋ 2-opt）を、**道路の距離で評価**します（RQ3）。
""")
md(TEACHER)
code("""
def experiment3a(seed=3, n_stops=14):
    city = roadgraph.make_grid_city(8, 8, 0.25, seed=seed)
    nodes = sorted(city["graph"])
    rng = __import__("random").Random(f"exp3a-{seed}")
    stops = [(3, 3)] + rng.sample([n for n in nodes if n != (3, 3)], n_stops)
    road = routebench.cost_matrix_from_graph(city["graph"], stops, dijkstra)
    bad = [i for i in range(1, len(stops)) if math.isinf(road[0][i]) or math.isinf(road[i][0])]
    print(f"配送地点 {n_stops} 件のうち、拠点と行き来できない地点: {[stops[i] for i in bad]}（除いて計画する。無効な解を作らない）")
    keep = [i for i in range(len(stops)) if i not in bad]
    stops = [stops[i] for i in keep]
    road = [[road[a][b] for b in keep] for a in keep]
    pts = [city["coords"][s] for s in stops]
    rows, plans = [], {}
    for name, m in [("euclidean", build_cost_matrix(pts)), ("manhattan", build_cost_matrix(pts, "manhattan")), ("road (Dijkstra)", road)]:
        r, _ = two_opt(nearest_neighbor(m), m)
        plans[name] = r
        rows.append({"計画に使った距離": name, "計画上の総距離 [km]": route_cost(r, m), "道路で走った総距離 [km]": route_cost(r, road)})
    routebench.print_table(rows)
    finite = [(road[i][j], build_cost_matrix(pts)[i][j]) for i in range(len(pts)) for j in range(len(pts)) if i != j and not math.isinf(road[i][j])]
    print(f"道路距離 ÷ 直線距離：中央値 {statistics.median(r / e for r, e in finite):.2f}、最大 {max(r / e for r, e in finite):.2f}")
    r = plans["road (Dijkstra)"]
    seq = [0] + r + [0]
    path = []
    for a, b in zip(seq, seq[1:]):
        p = reconstruct_path(dijkstra(city["graph"], stops[a])[1], stops[a], stops[b])
        path += p if not path else p[1:]
    print("道路上の経路の問題点:", routebench.path_problems(path, city["graph"], stops[0], stops[0]) or "なし（存在する辺だけを通っている）")
    routeviz.plot_graph_path(city["coords"], city["graph"], {"road route": path}, stops=stops[1:], depot=stops[0],
                             title=routeviz.label("実験 3a：架空の街の道路の上を走る経路", "Exp.3a: route on the synthetic road grid"))


run_if_implemented(experiment3a)
""")
md(f"""
{THINK}（必須、RQ3）直線距離で計画したルートは、道路で走るとどれだけ長くなったか。その理由（通行止め・一方通行）を、図の経路で説明する。
到達できない地点を「距離 inf のまま」計画に入れると、何が起こるか。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　配送期限・サービス時間・積載容量（Level 2：必須）

## 6.1 仕様

`evaluate_schedule(route, travel, orders=None, depot=0, start_time=0.0)` → 辞書

- 時刻 start_time に拠点を出発し、route の順に移動する（移動時間は `travel[i][j]`）。
- 地点 c の注文 `orders[c] = {"earliest", "latest", "service"}`（省略した項目は earliest 0・latest `math.inf`・service 0）
  - `arrival[c]`：到着時刻、`start[c] = max(arrival[c], earliest)`：**サービスを開始する時刻**（早く着いたら待つ）
  - `wait[c] = start[c] − arrival[c]`、`lateness[c] = max(0, start[c] − latest)`（**期限 latest はサービス開始の期限**）
  - サービスが終わったら（start + service）次へ移動する
- 戻り値のキー：`"arrival"`・`"start"`・`"wait"`・`"lateness"`（どれも {地点: 値}）、`"finish"`（拠点に戻った時刻）、`"travel"`（移動時間の合計）、
  `"total_wait"`・`"total_lateness"`・`"late_count"`（遅れた地点の数）
- 到達できない区間（inf）があれば `ValueError`。orders・route を変えない。

`split_by_capacity(route, demands, capacity)` → `(trips, unassigned)`

- route の順番のまま、積んだ量が capacity を超えないように**便（trip）に分ける**（超えるところで拠点に戻って新しい便）。
- 1 件だけで capacity を超える注文は、**どの便にも入れず unassigned に入れる**（分割配送はしない約束。隠さずに返す）。
- capacity ≤ 0 なら `ValueError`。demands にない地点の需要は 0。
- これは「与えられた順番を分ける」ヒューリスティックで、**容量制約つき VRP の最適解を保証しません**。

**Hard constraint と Soft penalty**：容量は守らないといけない（Hard）。期限は、守れなかったら遅れとして記録して評価に入れる（Soft）。
未配送・遅れを**除いて評価しない**（除くと、配送しないほど良く見えてしまう）。
""")
task(2, "D2-L2-4", "時刻の更新・待ち・遅れ", '''
def evaluate_schedule(route, travel, orders=None, depot=0, start_time=0.0):
    """ルートの時刻表（到着・開始・待ち・遅れ・終了）を計算する"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "D2-L2-5", "累積・条件で区切る", '''
def split_by_capacity(route, demands, capacity):
    """route の順のまま容量で便に分ける。(trips, unassigned) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "時刻は「出発 → 移動 → 到着 → （待つ）→ サービス → 移動 …」の順に進みます。容量は、次の荷物を積むと超える時点で便を区切ります。",
    "`orders.get(c, {})`、`o.get('earliest', 0.0)`、`max()`、`math.isinf()`、`sum(d.values())`。",
    """
    evaluate_schedule：時刻 = start_time、前 = 拠点 → 各地点 c：移動時間（inf なら ValueError）を時刻と移動の合計に足す
                       → 到着 = 時刻、開始 = max(到着, earliest)、待ち = 開始 − 到着、遅れ = max(0, 開始 − latest)
                       → 時刻 = 開始 + service → 最後に拠点へ戻る移動を足す → 辞書にまとめる
    split_by_capacity：capacity を確かめる → 便 = [], 今の便 = [], 積んだ量 = 0
                       → 各地点：需要 > capacity なら unassigned へ → 積んだ量 + 需要 > capacity なら今の便を閉じて新しい便
                         → 今の便に加えて量を足す → 最後の便を閉じる
    """)
md(CHECK)
code("""
DL = T["deadline"]
check("時刻表：Tiny の deadline（待ち 5、遅れ 2 件・合計 7）", lambda: evaluate_schedule(DL["route"], build_cost_matrix(DL["points"]), DL["orders"]), (),
      predicate=lambda s: all(abs(s[k] - DL["expected"][k]) < 1e-9 for k in ("finish", "travel", "total_wait", "total_lateness", "late_count"))
      and all(abs(s["start"][c] - DL["expected"]["start"][str(c)]) < 1e-9 for c in DL["route"]))
check("時刻表：注文なし → 待ち・遅れ 0", evaluate_schedule, ([1, 2], [[0, 2, 9], [2, 0, 3], [9, 3, 0]]),
      predicate=lambda s: s["finish"] == 14 and s["total_wait"] == 0 and s["late_count"] == 0 and s["arrival"] == {1: 2, 2: 5})
check("時刻表：空のルート", evaluate_schedule, ([], [[0.0]], None, 0, 30.0), predicate=lambda s: s["finish"] == 30.0 and s["travel"] == 0)
check("時刻表：start_time とサービス時間", evaluate_schedule, ([1], [[0, 10], [10, 0]], {1: {"service": 5}}, 0, 100.0),
      predicate=lambda s: s["start"][1] == 110 and s["finish"] == 125)
check("時刻表：期限ちょうどは遅れなし", evaluate_schedule, ([1], [[0, 10], [10, 0]], {1: {"latest": 10}}), predicate=lambda s: s["late_count"] == 0)
check_raises("時刻表：到達できない → ValueError", evaluate_schedule, ([3], T["unreachable_matrix"]["cost"]), ValueError)
check_raises("時刻表：行きだけが到達できない → ValueError", evaluate_schedule, ([1], [[0, math.inf], [1, 0]]), ValueError)
CP = T["capacity"]
check("容量：Tiny の capacity（需要 6 は未割当）", split_by_capacity, (CP["route"], CP["demands"], CP["capacity"]),
      ([[1, 2], [3, 5]], [4]))
check("容量：ちょうど容量まで積める", split_by_capacity, ([1, 2, 3], {1: 2, 2: 3, 3: 5}, 5), ([[1, 2], [3]], []))
check("容量：空のルート", split_by_capacity, ([], {}, 3), ([], []))
check_raises("容量：capacity 0 → ValueError", split_by_capacity, ([1], {1: 1}, 0), ValueError)
""")
md(f"""
{EXPERIMENT}（必須）**実験 4：配送の制約と評価関数** — Synthetic の配送先 12 件（時間帯・サービス時間・需要あり、速さ 30 km/h）で、
距離だけを見たルートと、期限の順に回るルート（ベースライン）を、**同じ指標**で比べます。さらに容量で便に分けます（RQ4）。
""")
md(TEACHER)
code("""
def experiment4(seed=5, n=12, capacity=10):
    pts = routedata.make_points(n, "uniform", seed, size=8.0)
    dist = build_cost_matrix(pts)
    minutes = [[d * 2.0 for d in row] for row in dist]          # 30 km/h → 1 km = 2 分（仮定）
    orders = routedata.make_orders(n, seed, horizon=120.0, window=40.0)
    nn = nearest_neighbor(dist)
    plans = {"NN（距離）": nn, "NN + 2-opt（距離）": two_opt(nn, dist)[0],
             "期限の順（EDD、ベースライン）": sorted(orders, key=lambda c: (orders[c]["latest"], c))}
    rows = []
    for name, r in plans.items():
        for label, od in [("制約なし", {}), ("サービス時間", {c: {"service": o["service"]} for c, o in orders.items()}), ("期限＋サービス", orders)]:
            s = evaluate_schedule(r, minutes, od)
            rows.append({"ルート": name, "条件": label, "距離 [km]": route_cost(r, dist), "終了 [分]": s["finish"],
                         "遅れた件数": s["late_count"], "遅れの合計 [分]": s["total_lateness"], "待ちの合計 [分]": s["total_wait"]})
    routebench.print_table(rows)
    demands = {c: o["demand"] for c, o in orders.items()}
    best = plans["NN + 2-opt（距離）"]
    trips, un = split_by_capacity(best, demands, capacity)
    print(f"\\n容量 {capacity} 個：需要の合計 {sum(demands.values())} 個 → {len(trips)} 便、未割当 {un}")
    print(f"  1 便で回った場合の距離 {route_cost(best, dist):.2f} km（容量を守っていない） → 便に分けた距離の合計 {sum(route_cost(t, dist) for t in trips):.2f} km")
    routeviz.plot_routes(pts, {f"trip {k + 1}": t for k, t in enumerate(trips)}, 0,
                         title=routeviz.label("実験 4：容量で分けた便（直線で結んだ訪問順）", "Exp.4: trips split by capacity"))


run_if_implemented(experiment4)
""")
md(f"""
{THINK}（必須、RQ4）距離が最短のルートは、期限の点でも良いルートか。「距離」と「遅れ」のどちらを優先するかは、どんなサービス（宅配・食品・医薬品）で変わるか。
容量で便に分けると距離はどれだけ増えたか。split_by_capacity の結果が最適とは限らない理由は何か。
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　性能比較実験（必須）

**公平な比較の約束**（すべての実験で守る）

- 同じ問題（同じ seed で作った地点）を、すべての方法に使う。**正しさを先に確かめる**（`routebench.route_problems`）。
- 地点の生成・行列の作成・図の描画は、**時間の測定に含めない**（行列の作成時間は別に記録する）。
- 時間は複数回測って**中央値**を使う。全探索は N ≤ 8 に限る（`routebench.guard_brute_force`）。
- 2-opt の初期解（最近傍法）・停止条件（改善がなくなるまで）・評価の方法（ルート全体の再評価）を記録する。
""")
md(f"""
{EXPERIMENT}（必須）**実験 1：計算量と解の品質**（RQ1・RQ2） — 全探索は N = 4〜8、最近傍法・2-opt は N = 10〜200。
""")
md(TEACHER)
code("""
def experiment1(seed=1, repeat=3):
    rows_small, rows_large = [], []
    for n in [4, 5, 6, 7, 8]:
        routebench.guard_brute_force(n)
        cost = build_cost_matrix(routedata.make_points(n, "uniform", seed))
        t_bf, _, (opt_route, opt) = routebench.timed(brute_force_tsp, cost, repeat=repeat)
        nn = nearest_neighbor(cost)
        r2, _ = two_opt(nn, cost)
        assert not routebench.route_problems(opt_route, n + 1) and not routebench.route_problems(r2, n + 1)
        rows_small.append({"N": n, "N!": math.factorial(n), "全探索 [s]": t_bf, "NN の差 [%]": routebench.gap_percent(route_cost(nn, cost), opt),
                           "NN+2opt の差 [%]": routebench.gap_percent(route_cost(r2, cost), opt)})
    for n in [10, 30, 50, 100, 200]:
        pts = routedata.make_points(n, "uniform", seed)
        t_m, _, cost = routebench.timed(build_cost_matrix, pts, repeat=1)
        t_nn, _, nn = routebench.timed(nearest_neighbor, cost, repeat=repeat)
        t_2, _, (r2, ev) = routebench.timed(two_opt, nn, cost, repeat=repeat)
        problems = routebench.route_problems(nn, n + 1) + routebench.route_problems(r2, n + 1)
        if problems:
            print(f"N = {n}：ルートに問題があるので時間を比べません → {problems}")
            return
        rows_large.append({"N": n, "行列の作成 [s]": t_m, "NN [s]": t_nn, "2-opt [s]": t_2, "2-opt の評価回数": ev,
                           "NN 距離": route_cost(nn, cost), "改善率 [%]": routebench.improvement_percent(route_cost(nn, cost), route_cost(r2, cost))})
    print("■ 小さい N：全探索（最適）との差")
    routebench.print_table(rows_small)
    print("\\n■ 大きい N：最近傍法と 2-opt（時間は中央値）")
    routebench.print_table(rows_large)
    routeviz.plot_curves({"brute force": ([r["N"] for r in rows_small], [r["全探索 [s]"] for r in rows_small]),
                          "nearest neighbor": ([r["N"] for r in rows_large], [r["NN [s]"] for r in rows_large]),
                          "2-opt": ([r["N"] for r in rows_large], [r["2-opt [s]"] for r in rows_large])},
                         xlabel="N", ylabel=routeviz.label("時間 [s]（中央値）", "time [s] (median)"), logx=True, logy=True,
                         title=routeviz.label("実験 1：配送先の数と計算時間", "Exp.1: N vs time"))


run_if_implemented(experiment1)
""")
md(f"""
{THINK}（必須、RQ1・RQ2）全探索の時間は N が 1 増えるとおよそ何倍になったか（N! との関係）。2-opt の時間の増え方は、理論（1 周 O(N³) × 周回数）と合っているか。
最近傍法の解は最適解から何 % 離れていて、2-opt でどこまで縮んだか。**測った時間は、この PC・この Python・この実装の値**であることに注意する。
""")
md(f"""
{EXPERIMENT}（必須）**実験 2：配送地点の分布**（RQ2） — 同じ N = 40 で、一様・クラスター・都市中心への集中 × 拠点の位置（中央・角）× seed 5 個。
""")
md(TEACHER)
code("""
def experiment2(n=40, seeds=range(5)):
    rows = []
    for dist_name in routedata.DISTRIBUTIONS:
        for depot in ["center", "corner"]:
            nn_d, impr = [], []
            for seed in seeds:
                cost = build_cost_matrix(routedata.make_points(n, dist_name, seed, depot=depot))
                nn = nearest_neighbor(cost)
                r2, _ = two_opt(nn, cost)
                nn_d.append(route_cost(nn, cost))
                impr.append(routebench.improvement_percent(route_cost(nn, cost), route_cost(r2, cost)))
            rows.append({"分布": dist_name, "拠点": depot, "NN 距離の平均 [km]": statistics.mean(nn_d),
                         "改善率の平均 [%]": statistics.mean(impr), "改善率の最小 [%]": min(impr), "改善率の最大 [%]": max(impr)})
    routebench.print_table(rows)
    routeviz.plot_bars([f"{r['分布']}/{r['拠点']}" for r in rows], {"2-opt improvement [%]": [r["改善率の平均 [%]"] for r in rows]},
                       ylabel=routeviz.label("改善率 [%]（5 seed の平均）", "improvement [%]"),
                       title=routeviz.label("実験 2：分布と 2-opt の改善率", "Exp.2: distribution vs improvement"))
    pts = routedata.make_points(n, "cluster", 0)
    cost = build_cost_matrix(pts)
    routeviz.plot_routes(pts, {"NN": nearest_neighbor(cost), "NN + 2-opt": two_opt(nearest_neighbor(cost), cost)[0]}, 0,
                         title=routeviz.label("クラスター分布：改善の前後", "cluster: before / after 2-opt"))


run_if_implemented(experiment2)
""")
md(f"""
{THINK}（必須、RQ2）分布によって改善率は変わったか。seed によるばらつきはどのくらいか。**1 つの配置の結果だけで**「2-opt は X % 改善する」と言えない理由は何か。
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　標準ベンチマークと Amazon の実配送データ

## 8.1 Amazon Last Mile Routing Research Challenge（Real-world）

Amazon と MIT が公開した研究データ（2018 年、米国 5 都市圏の**実際の配送ルート** 9,184 本）から、3 本を抜き出して同梱しています（CC BY-NC 4.0、非営利）。

- `travel_time_s`：地点の間の**移動時間 [s]**（過去の実績の平均。**非対称**。三角不等式を満たさない組もある）
- `actual_sequence`：配送員が**実際に回った順番**
- 緯度経度は、教材では拠点からの相対的な平面座標（km）に変換し、元の値を削除しています（変更点は `data/dataset_sources.md`）。

**注意**
- 実際の配送員の順番は、**数学的な最適解ではありません**。配送員は、駐車・道路事情・安全・建物の入り方など、データにない要因も考えています。
- データ上の推定コストが小さいことは、実世界で優れていることの証明にはなりません。
- 番号は地点の ID の順に振っています（実際の順番が番号から分からないようにしている）。アルゴリズムの入力に実際の順番を使わないでください（評価にだけ使う）。

## 8.2 標準ベンチマーク（TSPLIB）

TSPLIB の問題ファイルは、再配布の条件を確認できなかったため**同梱していません**。各自が公式のサイトから取得した場合は、`routedata.read_tsplib(path)` で読めます
（EUC_2D は四捨五入した整数距離などの**公式の規則**で距離を計算する。既知の最適値と、Best Known Solution を区別する）。
""")
md(f"""
{EXPERIMENT}（必須）**実験 5：実際の配送順とアルゴリズム**（RQ8・RQ9） — Amazon のルート 1 本（105 地点）で、
実際の配送順・地点 ID の順（固定の順）・最近傍法・最近傍法 ＋ 2-opt を、**同じ移動時間の行列**で比べます。時間帯（Amazon の時間指定）とサービス時間も評価します。
""")
md(TEACHER)
code("""
def experiment5(index=0):
    inst = routedata.amazon_instance(index)
    cost, n = inst["cost"], len(inst["cost"])
    orders = {i: {"service": s["service_time_s"], "earliest": s["earliest_s"] if s["earliest_s"] is not None else 0.0,
                  "latest": s["latest_s"] if s["latest_s"] is not None else math.inf} for i, s in enumerate(inst["stops"]) if i}
    nn = nearest_neighbor(cost)
    plans = {"実際の配送順（2018 年）": inst["actual_route"], "地点 ID の順（固定）": list(range(1, n)),
             "最近傍法": nn, "最近傍法 + 2-opt": two_opt(nn, cost)[0]}
    rows = []
    for name, r in plans.items():
        assert not routebench.route_problems(r, n), name
        s = evaluate_schedule(r, cost, orders)
        rows.append({"ルート": name, "移動時間 [h]": route_cost(r, cost) / 3600, "終了 [h]": s["finish"] / 3600,
                     "時間指定の遅れ [件]": s["late_count"], "待ち [分]": s["total_wait"] / 60})
    print(f"{inst['name']}：配送地点 {n - 1} 件、時間指定のある地点 {sum(o['latest'] < math.inf for o in orders.values())} 件")
    routebench.print_table(rows)
    asym = [abs(cost[i][j] - cost[j][i]) for i in range(n) for j in range(i + 1, n)]
    print(f"移動時間の非対称：|往路 − 復路| の中央値 {statistics.median(asym):.1f} 秒")
    small = routedata.amazon_instance(index, n_stops=8)
    best, best_cost = brute_force_tsp(small["cost"])
    print(f"\\n部分問題（実際の順番の最初の 8 地点だけ。元のルート全体との比較ではない）："
          f"実際の順 {route_cost(small['actual_route'], small['cost']) / 60:.1f} 分、全探索の最適 {best_cost / 60:.1f} 分")
    routeviz.plot_routes(inst["points"], {"actual": inst["actual_route"], "NN + 2-opt": plans["最近傍法 + 2-opt"]}, 0,
                         title=routeviz.label("実験 5：実際の配送順と 2-opt（直線で結んだ訪問順）", "Exp.5: actual vs 2-opt"))


run_if_implemented(experiment5)
""")
md(f"""
{THINK}（必須、RQ8・RQ9）アルゴリズムのルートは、実際の配送順より移動時間が短かったか。短かったとしても、「配送員より優れている」と言えないのはなぜか（データにない要因、移動時間が過去の平均の推定であること）。
Synthetic data（実験 1・2）の結果と、実データの結果は同じ傾向だったか。
""")
md(f"{EXPERIMENT}（選択）残りの 2 本（ロサンゼルス・ボストン周辺の拠点）でも同じ比較をして、都市によって結果が変わるかを調べます。")
code("""
def optional_amazon_all():
    rows = []
    for i in range(3):
        inst = routedata.amazon_instance(i)
        cost = inst["cost"]
        nn = nearest_neighbor(cost)
        r2 = two_opt(nn, cost)[0]
        rows.append({"拠点": inst["station_code"], "地点": len(cost) - 1, "実際 [h]": route_cost(inst["actual_route"], cost) / 3600,
                     "NN [h]": route_cost(nn, cost) / 3600, "NN+2opt [h]": route_cost(r2, cost) / 3600})
    routebench.print_table(rows)


run_if_implemented(optional_amazon_all)
""")

# ======================================================================
# 第9章
# ======================================================================
md("""
# 第9章　日本国内の実道路と Tokyo Delivery Challenge

東京都中央区 **日本橋周辺（約 0.9 km × 0.9 km）の実際の車道**（OpenStreetMap、ODbL）を、交差点をノード・道路を有向の辺にしたグラフにしています。
道路の多くが**一方通行**です。この道路の交差点に、**架空の**配送拠点・配送地点・注文を置いて配送を計画します（**Hybrid data**。実在の住所・建物・人物ではありません）。

- 範囲の外の道路は切り取っているので、範囲の外を回る迂回路は含まれません（境界の近くでは経路が不自然になることがある）。行き来できない部分は除いています。
- OpenStreetMap の情報は、**実際の通行の可否・交通規制・道路の現状を保証しません**（右左折の禁止・時間帯の規制・道路の幅は反映していない）。
  この教材を実際の車両の案内に使いません。
- 出典：© OpenStreetMap contributors（https://www.openstreetmap.org/copyright）。データは Open Database License (ODbL) で利用できます。
""")
md(TEACHER)
code("""
meta = roadgraph.nihonbashi_metadata()
print(meta["area"], "／ 取得日（UTC）:", meta["retrieved_at_utc"], "／ OSM のデータの時点:", meta["osm_base_timestamp"])
print("ノード（交差点）:", meta["counts"]["nodes"], "／ 有向の辺:", meta["counts"]["edges"], "（うち一方通行の辺", meta["counts"]["oneway_edges"], "）")
print("出典:", meta["attribution"], "／ ライセンス:", meta["license"])
""")
md(f"""
{EXPERIMENT}（必須）**実験 3b：Tokyo Delivery Challenge**（RQ3・RQ11） — 架空の配送地点 12 件で、
**直線距離**（局所的な平面座標 m）と**道路の距離**（あなたの Dijkstra、一方通行を守る）を比べ、それぞれで計画したルートを道路で評価します。
""")
md(TEACHER)
code("""
def experiment3b(seed=0, n_stops=12):
    tc = deliveryenv.make_tokyo_challenge(n_stops, seed)
    stops, graph, coords = tc["stops"], tc["graph"], tc["coords"]
    road = routebench.cost_matrix_from_graph(graph, stops, dijkstra)
    if any(math.isinf(v) for row in road for v in row):
        print("到達できない組があります（グラフの範囲を確かめる）")
        return
    straight = build_cost_matrix([coords[s] for s in stops])
    ratio = [road[i][j] / straight[i][j] for i in range(len(stops)) for j in range(len(stops)) if i != j]
    asym = [abs(road[i][j] - road[j][i]) for i in range(len(stops)) for j in range(i + 1, len(stops))]
    print(f"データの種類：{tc['data_type']}")
    print(f"道路距離 ÷ 直線距離：中央値 {statistics.median(ratio):.2f}、最大 {max(ratio):.2f}／往復の差（一方通行）の中央値 {statistics.median(asym):.0f} m")
    rows, plans = [], {}
    for name, m in [("直線距離で計画", straight), ("道路距離で計画", road)]:
        r, _ = two_opt(nearest_neighbor(m), m)
        plans[name] = r
        rows.append({"計画": name, "訪問順": r, "計画上 [m]": route_cost(r, m), "道路で走ると [m]": route_cost(r, road)})
    routebench.print_table(rows)
    seq = [0] + plans["道路距離で計画"] + [0]
    path = []
    for a, b in zip(seq, seq[1:]):
        p = reconstruct_path(dijkstra(graph, stops[a])[1], stops[a], stops[b])
        path += p if not path else p[1:]
    print("経路の問題点（一方通行の逆走など）:", routebench.path_problems(path, graph, stops[0], stops[0]) or "なし")
    print(f"経路の長さ {routebench.path_length(path, graph):.0f} m（道路の上を走る経路。交差点を何度通ってもよい）")
    routeviz.plot_graph_path(coords, graph, {"route on roads": path}, stops=stops[1:], depot=stops[0],
                             title=routeviz.label("実験 3b：日本橋周辺の実道路（OSM）の上の配送経路", "Exp.3b: route on Nihonbashi roads (OSM)"))


run_if_implemented(experiment3b)
""")
md(f"""
{THINK}（必須、RQ3・RQ11）一方通行が多い地域で、直線距離で計画したルートはどれだけ遠回りになったか。往路と復路の距離が違うことは、2-opt にどう影響するか（第4章）。
この結果を、実際の日本橋の配送にそのまま当てはめられないのはなぜか（データの限界）。
""")
md(f"""
{EXPERIMENT}（選択）**時間帯と一方通行**（RQ11・RQ12） — 走行時間を「道路種別の速度 × 時間帯の係数」（**仮定**。実測の交通データではない）で計算し、
夜・昼・ラッシュで計画を変えると効果があるかを調べます。また、一方通行を**無視した**（実際には通れない）グラフとの差を調べます。
""")
code("""
def optional_tokyo_time_and_oneway(seed=0, n_stops=12):
    tc = deliveryenv.make_tokyo_challenge(n_stops, seed)
    stops = tc["stops"]
    rows = []
    fixed = None
    for band in roadgraph.BANDS:
        g = roadgraph.load_nihonbashi("time", band)["graph"]
        m = routebench.cost_matrix_from_graph(g, stops, dijkstra)
        r, _ = two_opt(nearest_neighbor(m), m)
        fixed = r if fixed is None else fixed               # 夜の計画を固定して、ほかの時間帯でも使う場合と比べる
        rows.append({"時間帯": band, "その時間帯で計画 [分]": route_cost(r, m) / 60, "夜の計画のまま [分]": route_cost(fixed, m) / 60})
    routebench.print_table(rows)
    g = tc["graph"]
    legal = routebench.cost_matrix_from_graph(g, stops, dijkstra)
    illegal = routebench.cost_matrix_from_graph(roadgraph.ignore_oneway(g), stops, dijkstra)
    r_ill = two_opt(nearest_neighbor(illegal), illegal)[0]
    print(f"一方通行を無視した計画：計画上 {route_cost(r_ill, illegal):.0f} m → 一方通行を守って走ると {route_cost(r_ill, legal):.0f} m"
          "（無視したグラフの経路は実際には走れない）")


run_if_implemented(optional_tokyo_time_and_oneway)
""")

# ======================================================================
# 第10章
# ======================================================================
md("""
# 第10章　フードデリバリーと動的な注文（選択ルート A：Food & Dynamic）

## 10.1 仕様

| 関数 | 仕様 |
| --- | --- |
| `insert_new_order(route, new, cost, depot=0, fixed_len=0)` | 新しい配送先 new を、**位置 fixed_len 以降**の、総コスト（`route_cost`）が最小になる位置に挿入した新しいルートを返す（同じコストなら前の位置）。`route[:fixed_len]`（配送済み・移動中）は変えない。new がすでにある・拠点なら `ValueError` |
| `pickup_delivery_route(orders, cost, depot=0, capacity=None)` | 注文 `[{"id", "pickup", "delivery", "ready"}]` について、今いる地点から**最もコストの小さい「次にできる行動」**を選び続ける。行動は「まだ集荷していない注文の集荷（capacity 未満のとき）」か「集荷済みで未配達の注文の配達」。同じコストなら (コスト, 集荷を先, 注文 ID) の小さい方。`[("P", id), ("D", id), ...]` を返す |

- 料理の品質・顧客の満足度は直接は測っていません。「料理ができてから配達までの時間」・遅れは**代理指標**です。
- **実行済みのルートを過去にさかのぼって変えてはいけません**（`deliveryenv.simulate_dynamic` が確かめる）。未来の注文を最初から知っている計画（oracle）は実際には使えない戦略で、実運用できる戦略と同列に評価しません。
  下の実験の「全注文の位置を事前に知る計画」は、注文が入る**時刻**を考えずに作るので、まだ注文が入っていない地点に先に着いて待つことがあり、かえって遅くなる場合があります（何を知っているかと、何を最適化しているかは別）。
""")
task(3, "D2-A-1（選択）", "挿入位置の全探索", '''
def insert_new_order(route, new, cost, depot=0, fixed_len=0):
    """new を fixed_len 以降の最良の位置に挿入した新しいルートを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "D2-A-2（選択）", "制約つきの貪欲法（集荷が配達より前）", '''
def pickup_delivery_route(orders, cost, depot=0, capacity=None):
    """集荷・配達の順番 [("P", id), ("D", id), ...] を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
LINE4 = [[0, 1, 2, 3], [1, 0, 1, 2], [2, 1, 0, 1], [3, 2, 1, 0]]
check("（選択）挿入：最良の位置（直線上）", insert_new_order, ([1, 3], 2, LINE4), [1, 2, 3])
check("（選択）挿入：fixed_len より前には入れない", insert_new_order, ([3, 1], 2, LINE4, 0, 2),
      predicate=lambda r: r[:2] == [3, 1] and r[2] == 2)
check_raises("（選択）挿入：すでにある注文 → ValueError", insert_new_order, ([1, 2], 2, LINE4), ValueError)
FO = deliveryenv.make_food_orders(4, 2, seed=1)
FC = [[math.hypot(a[0] - b[0], a[1] - b[1]) * 3 for b in FO["points"]] for a in FO["points"]]
check("（選択）集荷・配達：集荷が配達より前・すべて配達", lambda: pickup_delivery_route(FO["orders"], FC), (),
      predicate=lambda t: not deliveryenv.evaluate_pickup_delivery(t, FO["orders"], FC)["problems"] and len(t) == 8)
check("（選択）集荷・配達：capacity 1 なら 1 件ずつ", lambda: pickup_delivery_route(FO["orders"], FC, 0, 1), (),
      predicate=lambda t: deliveryenv.evaluate_pickup_delivery(t, FO["orders"], FC, 0, 1)["max_load"] == 1)
""")
md(f"{EXPERIMENT}（選択）**動的配送の再計画**（RQ5・RQ10）：配送先 20 件のうち 6 件が途中で入る。4 つの戦略に**同じ注文の列**を与えて比べます。")
code("""
def optional_dynamic_experiment(seeds=range(5), n=20, n_new=6):
    rows = {}
    for seed in seeds:
        pts = routedata.make_points(n, "uniform", 100 + seed, size=6.0)
        cost = [[d * 2.0 for d in row] for row in build_cost_matrix(pts)]        # 分（30 km/h の仮定）
        known, events = deliveryenv.make_dynamic_events(n, n_new, seed)
        start = two_opt(nearest_neighbor(cost, 0, known), cost)[0]
        strategies = {"最後に追加": deliveryenv.STRATEGY_APPEND, "最良の位置に挿入": insert_new_order,
                      "残りを最近傍法で再計画": deliveryenv.strategy_replan_nn(nearest_neighbor)}
        for name, st in strategies.items():
            res = deliveryenv.simulate_dynamic(cost, 0, start, events, st, evaluate_schedule)
            rows.setdefault(name, []).append((res["schedule"]["finish"], statistics.mean(res["delays"][c] for _, c in events)))
        oracle = two_opt(nearest_neighbor(cost), cost)[0]                          # 全注文を最初から知っている（実際には不可能）
        s = evaluate_schedule(oracle, cost, {c: {"earliest": t} for t, c in events})   # 注文が入る前には配送できない条件は同じ
        rows.setdefault("全注文の位置を事前に知る計画（参考・注文の時刻は考えない）", []).append((s["finish"], None))
    routebench.print_table([{"戦略": k, "終了 [分]（平均）": statistics.mean(f for f, _ in v),
                             "新しい注文の待ち [分]（平均）": statistics.mean(d for _, d in v) if v[0][1] is not None else None} for k, v in rows.items()])


run_if_implemented(optional_dynamic_experiment)
""")
md(f"{EXPERIMENT}（選択）**フードデリバリー**：料理ができる順に 1 件ずつ運ぶ方法（ベースライン）と、まとめて運ぶ方法を比べます（配達までの時間は品質の代理指標）。")
code("""
def optional_food_experiment(seeds=range(5)):
    rows = []
    for seed in seeds:
        fo = deliveryenv.make_food_orders(6, 3, seed)
        cost = [[math.hypot(a[0] - b[0], a[1] - b[1]) * 3 for b in fo["points"]] for a in fo["points"]]   # 1 km = 3 分（仮定）
        for name, tokens in [("1 件ずつ", deliveryenv.food_one_by_one(fo["orders"])),
                             ("まとめて（容量 3）", pickup_delivery_route(fo["orders"], cost, 0, 3))]:
            ev = deliveryenv.evaluate_pickup_delivery(tokens, fo["orders"], cost, 0, 3)
            assert not ev["problems"], ev["problems"]
            rows.append({"seed": seed, "方法": name, "終了 [分]": ev["finish"], "配達までの平均 [分]": ev["mean_delivery_minutes"],
                         "配達までの最大 [分]": ev["max_delivery_minutes"]})
    routebench.print_table(rows)


run_if_implemented(optional_food_experiment)
""")

# ======================================================================
# 第11章
# ======================================================================
md("""
# 第11章　ドローン・配膳ロボット・複数車両

## 11.1 Restaurant Delivery Challenge（必須の関数だけで実行できる）

架空のレストラン（`deliveryenv.RESTAURANT_MAP`、1 マス 0.5 m、ロボットの速さ 0.6 m/s の**仮定**）で、配膳ロボット 1 台が厨房（K）から各テーブル（A〜I）へ料理を運びます。
通路のグラフの最短経路（あなたの Dijkstra）で厨房・テーブルの間の移動時間を求め、1 回に最大 3 皿を運ぶ順番を、最近傍法 ＋ 2-opt または「注文の順」で決めます。

シナリオ：通常（normal、10 分に 14 皿）、ランチの注文の急増（lunch、10 分に 30 皿・期限が短い）、厨房側の出入り口がふさがる（blocked）。seed 3 個の合計・平均です。**スコアは使わず、個別の指標を並べて**比べます。
""")
md(TEACHER)
code("""
def restaurant_challenge(seeds=(0, 1, 2)):
    def plan_fifo(cost, depot, customers):
        return list(customers)

    def plan_nn2opt(cost, depot, customers):
        sub = [depot] + list(customers)
        m = [[cost[a][b] for b in sub] for a in sub]
        r, _ = two_opt(nearest_neighbor(m), m)
        return [sub[i] for i in r]

    rows, shown = [], False
    for scenario in ["normal", "lunch", "blocked"]:
        rg = deliveryenv.restaurant_graph(scenario)
        places = [rg["cells"]["K"]] + [rg["cells"][t] for t in deliveryenv.TABLES]
        cost = routebench.cost_matrix_from_graph(rg["graph"], places, dijkstra)
        for name, plan in [("注文の順", plan_fifo), ("NN + 2-opt", plan_nn2opt)]:
            res = [deliveryenv.simulate_restaurant(deliveryenv.restaurant_orders(scenario, s), cost, plan, evaluate_schedule) for s in seeds]
            rows.append({"シナリオ": scenario, "計画": name, "厨房→A [s]": cost[0][1], "皿": sum(r["served"] for r in res),
                         "期限超過": sum(r["late"] for r in res), "待ちの平均 [s]": statistics.mean(w for r in res for w in r["waits"]),
                         "待ちの最大 [s]": max(w for r in res for w in r["waits"])})
        if not shown:
            k, a = rg["cells"]["K"], rg["cells"]["G"]
            path = reconstruct_path(dijkstra(rg["graph"], k)[1], k, a)
            routeviz.plot_grid(deliveryenv.RESTAURANT_MAP, {"K → G": path}, title=routeviz.label("厨房からテーブル G への最短経路", "kitchen to table G"))
            shown = True
    routebench.print_table(rows)


run_if_implemented(restaurant_challenge)
""")
md(f"""
{THINK}（選択）ランチの急増・通路の閉塞で、どの指標が最も悪くなったか。ロボットを 2 台にすると何が良くなりそうか（下のルート C）。
""")
md("""
## 11.2 選択ルート B：Drone & Energy

ドローンの実測データ（DJI Matrice 100、米国、2019 年、CC BY 4.0）から、同じ経路・高度で速度と積載を変えた **30 便**の要約を同梱しています。
`energy_Wh` は、電圧 [V] × 電流 [A] = **電力 [W]** を時間で積分した**エネルギー**（W × s = J、3,600 J = 1 Wh）です。**W と Wh を混同しない**。

| 関数 | 仕様 |
| --- | --- |
| `fit_energy_model(rows)` | 1 m あたりのエネルギー y = energy_Wh ÷ horizontal_distance_m を、積載 x = payload_g ÷ 1000 [kg] の直線 y = a + b x で当てはめる（最小二乗法）。`{"a", "b"}` を返す。2 行未満・積載がすべて同じなら `ValueError` |
| `plan_drone_trips(customers, dist_m, payload_g, model, battery_wh, reserve=0.2, depot=0)` | 1 回の飛行で 1 件だけ届けて戻る。行き（積載あり）＋帰り（積載なし）のエネルギーが `battery_wh × (1 − reserve)` 以下の配送先だけを、拠点から近い順（同じなら番号順）に `[(配送先, エネルギー Wh)]` として返し、届けられない配送先のリストと組にして返す |

- 1 便全体（離陸・上昇・巡航・着陸）のエネルギーを水平距離で割った値なので、**離陸・着陸の分も 1 m あたりに含まれます**（近似）。
  同梱した 30 便はすべて同じ経路（水平距離 約 0.47 km）なので、**距離に比例する部分と、離着陸の固定の部分を分けられません**。長い距離への当てはめは過大な見積もりになりやすい（考察の論点）。
- データにない条件（重い荷物・強い風・長い距離）への外挿には限界があります。実機の飛行計画・飛行許可には使いません。
""")
task(3, "D2-B-1（選択）", "最小二乗法・単位の変換", '''
def fit_energy_model(rows):
    """1 m あたりのエネルギー [Wh/m] = a + b × 積載 [kg] を当てはめて {"a", "b"} を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "D2-B-2（選択）", "制約の判定・並べ替え", '''
def plan_drone_trips(customers, dist_m, payload_g, model, battery_wh, reserve=0.2, depot=0):
    """(届けられる [(配送先, エネルギー Wh)], 届けられない配送先) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）エネルギーのモデル：直線上の 3 点", fit_energy_model,
      ([{"payload_g": 0, "energy_Wh": 10, "horizontal_distance_m": 100}, {"payload_g": 500, "energy_Wh": 12, "horizontal_distance_m": 100},
        {"payload_g": 1000, "energy_Wh": 14, "horizontal_distance_m": 100}],),
      predicate=lambda m: abs(m["a"] - 0.1) < 1e-9 and abs(m["b"] - 0.04) < 1e-9)
check_raises("（選択）エネルギーのモデル：積載がすべて同じ → ValueError", fit_energy_model,
             ([{"payload_g": 0, "energy_Wh": 10, "horizontal_distance_m": 100}] * 3,), ValueError)
DM = [[0, 100, 300], [100, 0, 250], [300, 250, 0]]
check("（選択）ドローン：予備（20%）を残す（11 Wh は 13 Wh × 0.8 を超える）", plan_drone_trips, ([1], DM, {1: 500}, {"a": 0.05, "b": 0.02}, 13.0, 0.2), ([], [1]))
check("（選択）ドローン：電池で届く配送先だけ", plan_drone_trips, ([1, 2], DM, {1: 500, 2: 500}, {"a": 0.05, "b": 0.02}, 30.0, 0.2),
      predicate=lambda r: [c for c, _ in r[0]] == [1] and r[1] == [2] and abs(r[0][0][1] - 11.0) < 1e-9)
""")
md(f"{EXPERIMENT}（選択）実測データから当てはめたモデルで、積載と電池の容量によって届けられる範囲がどう変わるかを調べます。")
code("""
def optional_drone_experiment():
    rows = routedata.load_drone_flights()
    model = fit_energy_model(rows)
    print(f"1 m あたり {model['a'] * 1000:.1f} Wh/km + 積載 1 kg あたり {model['b'] * 1000:.1f} Wh/km（離陸・着陸を含む 1 便の平均）")
    ex = routedata.load_drone_example()
    power = [r["battery_voltage_V"] * r["battery_current_A"] for r in ex]
    print(f"例（flight 148）：電力の平均 {statistics.mean(power):.0f} W（エネルギーではない）、約 {ex[-1]['time_s']:.0f} 秒の飛行")
    pts = routedata.make_points(20, "uniform", 7, size=3.0)
    dist_m = [[d * 1000 for d in row] for row in build_cost_matrix(pts)]
    table = []
    for payload in [0, 250, 500]:
        for battery in [100, 130]:
            ok, ng = plan_drone_trips(list(range(1, 21)), dist_m, {c: payload for c in range(1, 21)}, model, battery)
            table.append({"積載 [g]": payload, "電池 [Wh]": battery, "届けられる": len(ok), "届けられない": len(ng)})
    routebench.print_table(table)
    routeviz.plot_curves({"flights": ([r["payload_g"] for r in rows], [r["energy_Wh"] / r["horizontal_distance_m"] * 1000 for r in rows])},
                         xlabel="payload [g]", ylabel="Wh/km", title=routeviz.label("実測：積載と 1 km あたりのエネルギー", "measured energy per km"))


run_if_implemented(optional_drone_experiment)
""")
md("""
## 11.3 選択ルート C：Robot & Fleet

| 関数 | 仕様 |
| --- | --- |
| `astar_path(graph, start, goal, heuristic)` | A* 探索。`heuristic(node)` はゴールまでの推定コスト（**過大に見積もらない**ものを使う）。`(経路, コスト, 取り出したノードの数)` を返す。到達できなければ `(None, math.inf, 取り出した数)`。start がなければ `KeyError` |
| `assign_orders_to_vehicles(cost, k, depot=0, customers=None)` | k 台が、車両 0, 1, …, k−1 の順番に、**それぞれの今いる地点から最もコストの小さい未割当の配送先**を 1 件ずつ取る（同じなら番号の小さい方）。k 個のルートのリストを返す。k < 1 は `ValueError` |

- 上下左右の移動・1 マスのコストが一定なら、マンハッタン距離 × 1 マスのコストは過大な見積もりになりません。斜めに動けるグリッドでは、マンハッタン距離は**過大**になります。
- 複数台の衝突回避（MAPF）は扱いません（独自研究の候補）。
""")
task(3, "D2-C-1（選択）", "ヒューリスティック・優先度つきキュー", '''
def astar_path(graph, start, goal, heuristic):
    """A*。(経路, コスト, 取り出したノードの数) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "D2-C-2（選択）", "複数の主体の順番・貪欲法", '''
def assign_orders_to_vehicles(cost, k, depot=0, customers=None):
    """k 台の車両の訪問順のリストを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
GOG = roadgraph.grid_to_graph(GO["grid"])
S_, G_ = roadgraph.find_cells(GO["grid"], "S")[0], roadgraph.find_cells(GO["grid"], "G")[0]
check("（選択）A*：壁を回り込む（5.0 m）", astar_path, (GOG["graph"], S_, G_, lambda u: 0.5 * (abs(u[0] - G_[0]) + abs(u[1] - G_[1]))),
      predicate=lambda r: abs(r[1] - 5.0) < 1e-9 and not routebench.path_problems(r[0], GOG["graph"], S_, G_))
check("（選択）A*：先に見つかった経路が最短とは限らない（ゴールを取り出すまで続ける）", lambda: astar_path({"s": [("g", 10), ("a", 1)], "a": [("g", 1)], "g": []}, "s", "g", lambda u: 0)[:2], (), (["s", "a", "g"], 2))
check("（選択）A*：到達できない → (None, inf, …)", astar_path, ({"a": [], "b": []}, "a", "b", lambda u: 0), predicate=lambda r: r[0] is None and r[1] == math.inf)
check("（選択）割り当て：2 台・すべて 1 回ずつ", lambda: assign_orders_to_vehicles(build_cost_matrix(routedata.make_points(9, seed=3)), 2), (),
      predicate=lambda rs: len(rs) == 2 and sorted(rs[0] + rs[1]) == list(range(1, 10)) and sorted(map(len, rs)) == [4, 5])
check_raises("（選択）割り当て：k = 0 → ValueError", assign_orders_to_vehicles, ([[0.0]], 0), ValueError)
""")
md(f"{EXPERIMENT}（選択）A* と Dijkstra の探索の量、1 台と複数台（1〜3 台）の総距離・最大距離を比べます（RQ6）。")
code("""
def optional_robot_fleet_experiment():
    rg = deliveryenv.restaurant_graph("normal")
    k, g = rg["cells"]["K"], rg["cells"]["G"]
    path, c, expanded = astar_path(rg["graph"], k, g, lambda u: 0.0)
    path2, c2, expanded2 = astar_path(rg["graph"], k, g, lambda u: (abs(u[0] - g[0]) + abs(u[1] - g[1])) * deliveryenv.CELL_M / deliveryenv.ROBOT_SPEED_MPS)
    print(f"厨房 → G：ヒューリスティック 0（Dijkstra と同じ）取り出し {expanded}、マンハッタン {expanded2}、コストは同じ: {abs(c - c2) < 1e-9}")
    pts = routedata.make_points(30, "cluster", 2)
    cost = build_cost_matrix(pts)
    rows = []
    for kk in [1, 2, 3]:
        routes = [two_opt(r, cost)[0] for r in assign_orders_to_vehicles(cost, kk)]
        s = deliveryenv.fleet_summary(routes, cost, 0, route_cost)
        rows.append({"台数": kk, "総距離 [km]": s["total"], "最大の 1 台 [km]": s["max"], "配送先の数": s["stops_per_vehicle"]})
    routebench.print_table(rows)


run_if_implemented(optional_robot_fleet_experiment)
""")

# ======================================================================
# 第12章
# ======================================================================
md("""
# 第12章　独自研究（必須）

## 12.1 多目的の評価（選択：`pareto_front`）

`pareto_front(points)`：`points = [(目的1, 目的2, ...), ...]`（**すべて小さいほど良い**）のうち、ほかのどの点にも**支配されない**点の番号のリスト（昇順）。
点 q が p を支配する ＝ すべての目的で q ≤ p、かつ 1 つ以上で q < p。同じ点どうしは支配しない。
""")
task(3, "D2-X-1（選択）", "支配関係・2 重のループ", '''
def pareto_front(points):
    """支配されない点の番号のリスト（すべての目的は小さいほど良い）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）パレート：(1,3)・(2,2)・(3,1) は互いに支配しない、(3,3) は支配される", pareto_front, ([(1, 3), (2, 2), (3, 1), (3, 3)],), [0, 1, 2])
check("（選択）パレート：同じ点は両方残る", pareto_front, ([(1, 1), (1, 1), (2, 2)],), [0, 1])
check("（選択）パレート：空", pareto_front, ([],), [])
""")
md(f"{EXPERIMENT}（選択）距離と遅れの**トレードオフ**：いろいろなルートの (距離, 遅れの合計) から、パレートフロントを求めます（RQ7）。")
code("""
def optional_pareto_experiment(seed=5, n=12):
    pts = routedata.make_points(n, "uniform", seed, size=8.0)
    dist = build_cost_matrix(pts)
    minutes = [[d * 2.0 for d in row] for row in dist]
    orders = routedata.make_orders(n, seed, horizon=120.0, window=40.0)
    rng = __import__("random").Random(seed)
    candidates = {"NN": nearest_neighbor(dist), "NN+2opt": two_opt(nearest_neighbor(dist), dist)[0],
                  "EDD": sorted(orders, key=lambda c: (orders[c]["latest"], c))}
    for k in range(20):
        r = list(range(1, n + 1)); rng.shuffle(r)
        candidates[f"random{k}"] = two_opt(r, dist)[0] if k % 2 else r
    names = list(candidates)
    pts2 = [(route_cost(candidates[k], dist), evaluate_schedule(candidates[k], minutes, orders)["total_lateness"]) for k in names]
    front = pareto_front(pts2)
    seen, rows = set(), []
    for i in front:                       # 2-opt で同じルートに収束した候補は 1 つだけ表示する
        key = (round(pts2[i][0], 6), round(pts2[i][1], 6))
        if key not in seen:
            seen.add(key)
            rows.append({"ルート": names[i], "距離 [km]": pts2[i][0], "遅れの合計 [分]": pts2[i][1]})
    routebench.print_table(rows)


run_if_implemented(optional_pareto_experiment)
""")
md("""
## 12.2 独自研究の候補（チームで選ぶ。複数の組み合わせ・新しいテーマも可）

| 候補 | テーマ | 使うデータ・関数の例 |
| --- | --- | --- |
| A | Amazon の実際の配送順と独自のルートの比較（時間指定・ゾーンを使う） | 第8章 |
| B | 日本の実道路の上の配送の最適化（範囲・拠点の位置を変える） | 第9章 |
| C | 都市部と郊外の配送の特性（分布・密度） | 実験 2、Synthetic |
| D | 時間帯別の交通状況に応じたルートの選択（係数は仮定と明記） | 第9章の選択実験 |
| E | 物流統計にもとづく配送需要のモデル（公開統計を各自で取得・出典を明記） | data/optional |
| F | フードデリバリーのまとめ配送 | 第10章 |
| G | 料理の期限・鮮度を考えた配送 | evaluate_schedule、ルート A |
| H | ドローンの積載・風・エネルギー | 第11章 ルート B |
| I | 充電計画を含む配送ロボット | 第11章 |
| J | 複数の配膳ロボットへのタスクの割り当て | ルート C |
| K | 注文の急増に対する動的な再計画 | ルート A |
| L | A* のヒューリスティックの比較 | ルート C |
| M | 遺伝的アルゴリズム・焼きなまし法・蟻コロニー最適化などとの比較 | 独自に実装 |
| N | 機械学習による配送時間の予測 | Amazon の移動時間 |
| O | 多目的最適化（距離・遅れ・エネルギー） | pareto_front |
| P | 故障・道路の閉塞に対するレジリエンス | 第9・11章 |
| Q | 対話的な配送シミュレーションのアプリ（任意） | Streamlit など（必須ではない） |
| R | 物流の人手不足を想定した少人数・複数車両の運用 | ルート C |
| S | 配送拠点の位置・数と配送効率 | 実験 2 |
| T | 国内外のデータの特性に対するアルゴリズムの頑健性 | 第8・9章 |

- Starter の必須の関数を完成させただけでは、独自研究にはなりません。**実データを入手しただけ**も研究の成果ではありません。
- Hybrid data（実道路 ＋ 架空の注文）と、実配送の記録（Amazon）の結果の違いを、**日本と米国の物流の効率の違いと解釈してはいけません**（データの取り方・問題の定義が違う）。
- 追加のデータを使う場合は、**出典・利用条件・再配布の条件**を確かめて記録します。個人情報を含むデータは使いません。
""")
md(f"""
{WRITE}

| 項目 | 内容 |
| --- | --- |
| 研究タイトル | |
| 社会課題 | |
| Research Question | |
| 仮説 | |
| 使用データ（種類：Tiny・Synthetic・Benchmark・Real-world・Hybrid） | |
| データの出典と利用条件 | |
| ベースライン | |
| 提案手法 | |
| 入力条件（N・seed・分布・制約） | |
| 評価指標 | |
| 実験計画 | |
| 実験結果 | |
| 仮説との対応 | |
| 限界 | |
| 今後の改善 | |
| チーム内の担当 | |
""")
code("""
def my_experiment():
    \"\"\"独自研究の実験（チームで書く）。必須・選択の関数と、教員提供のモジュールを使ってよい\"\"\"
    print("ここに独自研究の実験を書きます")


run_if_implemented(my_experiment)
""")
md("""
## 12.3 社会実装・サービス開発への発展（任意）

| 項目 | 記入 |
| --- | --- |
| 想定ユーザー（宅配事業者・地域の店舗・レストラン・自治体 など） | |
| ユーザーの課題 | |
| 入力データ | |
| Routing Engine の機能 | |
| 出力 | |
| 評価指標 | |
| 既存サービスとの差別化 | |
| 必要な実データ（入手方法・利用条件） | |
| 運用コスト | |
| 利用条件・法規制・安全性の課題（道路交通法・航空法・個人情報など） | |
| MVP として実装できる範囲 | |

Web アプリ（FastAPI・Flask・Streamlit・SQLite など）は発展の候補で、必須ではありません。
""")

# ======================================================================
# 第13章
# ======================================================================
md("""
# 第13章　結果の整理・考察・発表の準備

{WRITE}

| 項目 | 内容 |
| --- | --- |
| RQ1〜RQ4・RQ8・RQ9・RQ11 への答え（必須の実験から） | |
| 選択したルートと、その結果 | |
| 独自研究の結論 | |
| 実測（Real-world）と仮定（Synthetic・Hybrid）の区別 | |
| データの出典・ライセンスの表示 | |
| 限界（データ・モデル・測定） | |
| チームの役割分担 | |

発表の構成の例：① 社会的背景 ② RQ と仮説 ③ 方法（アルゴリズム・データ・実験条件）④ 結果（表・図）⑤ 考察（言えること・言えないこと）⑥ 限界と今後 ⑦ 出典
""".replace("{WRITE}", WRITE))
md("**【最後の確認】** Kernel を再起動して「すべて実行」した後に、このセルで必須の関数の状態をまとめて確かめます。")
code("""
routecheck.reset()
check("最終確認：距離", euclidean_distance, ((0, 0), (3, 4)), 5.0)
check("最終確認：行列", build_cost_matrix, ([(0, 0), (3, 4)], "manhattan"), [[0.0, 7.0], [7.0, 0.0]])
check("最終確認：ルートのコスト", route_cost, ([1], [[0, 3], [4, 0]]), 7.0)
check("最終確認：最近傍法（Town 2）", lambda: nearest_neighbor(build_cost_matrix(T["town2"]["points"])), (), T["town2"]["expected"]["nearest_neighbor"])
check("最終確認：全探索（非対称）", brute_force_tsp, (T["asymmetric"]["cost"],), predicate=lambda r: r[1] == 21)
check("最終確認：2-opt（非対称）", two_opt, lambda: ([1, 3, 2], T["asymmetric"]["cost"]), predicate=lambda r: route_cost(r[0], T["asymmetric"]["cost"]) == 21)
check("最終確認：Dijkstra", lambda: dijkstra(T["road_small"]["graph"], "A")[0]["D"], (), 6.0)
check("最終確認：経路", lambda: reconstruct_path(dijkstra(T["road_small"]["graph"], "A")[1], "A", "D"), (), ["A", "B", "C", "D"])
check("最終確認：時刻表", lambda: evaluate_schedule(T["deadline"]["route"], build_cost_matrix(T["deadline"]["points"]), T["deadline"]["orders"])["late_count"], (), 2)
check("最終確認：容量", split_by_capacity, (T["capacity"]["route"], T["capacity"]["demands"], 5), ([[1, 2], [3, 5]], [4]))
routecheck.summary()
""")


# ======================================================================
# 書き出し
# ======================================================================
def source_fingerprint(nb_cells):
    payload = json.dumps([[c["cell_type"], c["source"]] for c in nb_cells], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def overwrite_problem(path):
    existing = nbformat.read(path, as_version=4)
    if any(c.get("outputs") or c.get("execution_count") for c in existing.cells if c.cell_type == "code"):
        return "実行結果が残っています"
    stored = existing.metadata.get(GENERATOR_KEY, {}).get("source_fingerprint")
    if stored is None:
        return "生成スクリプトの記録（指紋）がありません"
    if source_fingerprint(existing.cells) != stored:
        return "生成した後にセルの内容が編集されています"
    return None


def build():
    nb = new_notebook(cells=cells)
    for i, cell in enumerate(nb.cells, start=1):
        cell.id = f"cell-{i:03d}"
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    nb.metadata[GENERATOR_KEY] = {
        "note": "scripts/build_notebook.py で生成。再生成時に、生成後の編集を検出するための指紋。",
        "source_fingerprint": source_fingerprint(nb.cells),
    }
    nbformat.validate(nb)
    return nb


def main():
    parser = argparse.ArgumentParser(description="D2 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir d2-delivery-route-optimization --notebook main\n"
                         "を使ってください（生成と図表の埋め込みを一度に行う）。図表なしで上書きしてよい場合だけ --drop-figures を付けます。")
    if output.exists() and not args.force:
        problem = overwrite_problem(output)
        if problem:
            raise SystemExit(f"{output.name}：{problem}。学生が編集した Notebook の可能性があるため、上書きしません。\n"
                             "別のファイルに出力する場合は --output、上書きしてよい場合は --force を指定してください。")
    nb = build()
    nbformat.write(nb, output)
    n_md = sum(c.cell_type == "markdown" for c in cells)
    n_code = sum(c.cell_type == "code" for c in cells)
    n_tasks = sum(c.cell_type == "code" and c.source.startswith("# 【学生実装課題：") for c in cells)
    n_stubs = sum(c.source.count(STUB) for c in cells if c.cell_type == "code")
    n_checks = sum(c.cell_type == "markdown" and c.source.startswith(CHECK) for c in cells)
    print(f"作成: {output.name}（Markdown {n_md}、コード {n_code}、学生実装課題のセル {n_tasks}（関数 {n_stubs}）、動作確認 {n_checks} か所）")


if __name__ == "__main__":
    main()
