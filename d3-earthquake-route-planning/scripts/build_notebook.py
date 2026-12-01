"""統合 Notebook（D3_earthquake_route_planning_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.d3_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- 学生実装課題のセルは「# 【学生実装課題：Level N】D3-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。
- 必須の実験は必須の関数だけを使う。選択の実験の関数名は optional_ で始める（第13章の物資輸送は必須の関数だけで動く）。

使い方（d3-earthquake-route-planning ディレクトリで）:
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
OUTPUT = PROJECT_DIR / "D3_earthquake_route_planning_starter.ipynb"
GENERATOR_KEY = "d3_generator"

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
# D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索
## 首都直下地震を想定した交通ネットワーク・避難経路・動的再計画
### Tokyo Earthquake Challenge: Disaster-aware Route Planning and Dynamic Replanning

プログラミング演習　チーム開発課題　統合 Starter Notebook

> **最初に読んでください（安全上の注意）**
> - この教材は**教育・研究用のシミュレーション**です。実際の地震災害時の避難ナビゲーションや、安全の判断には使えません。
> - 実際の災害時には、**行政・警察・消防・交通事業者などの公式情報と、現場の指示に従ってください。**
> - **最短の経路が安全な経路とは限りません。** 道路データの上で通れても、実際に通れるとは限りません。
> - 大震災の発生後は、**新たに自動車を使用しない**ことが求められています（警視庁）。この教材は一般車両の使用や一斉帰宅を勧めるものではありません。
> - 交通規制を避けて禁止区域に入るための経路は探しません（規制を無視した探索は、違反を見つけるための比較にだけ使います）。
> - 避難施設の開設状況・受け入れ・収容人数は保証しません。帰宅困難者の課題では、**無理に帰宅せず、安全な場所で待つ**ことも選択肢です。
> - この教材のリスクのモデルは、実際のリスク評価に必要な情報をすべて備えたものではありません。
>
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要**で、インターネット接続もいりません。
> - **学生が実装する関数は、すべてこの Notebook の中**（「【学生実装課題】」のセル）にあります。`.py` ファイルは教員提供で、編集しません。
""")
md("""
# 第0章　この課題の全体像

## 0.1 中心となる問い

> **平常時に最適だった経路が、地震災害による道路閉塞・交通規制・鉄道の運休によって使えなくなったとき、
> 到達可能性・移動時間・リスク・不完全な情報を考えて、どのように経路を計画し直せばよいか？**

## 0.2 C2・D2 との違い

| トピック | 主題 |
| --- | --- |
| C2 | ネットワークの**頑健性**（どこが壊れると分断されるか） |
| D2 | 配送の**順番**の最適化（TSP・VRP） |
| **D3（この課題）** | 災害時の**経路探索**：閉塞によるグラフの変化、公式の交通規制、移動手段ごとの通行可否、リスク、不完全な情報の下での再計画、避難先への到達、復旧 |

## 0.3 Research Questions

| RQ | 問い | 扱い |
| --- | --- | --- |
| RQ1 | 平常時と災害後で、到達可能性・最短距離・推定移動時間はどう変わるか | **必須**（実験 2・3・4） |
| RQ2 | 公式の交通規制をモデルに反映すると、移動手段・車両の区分ごとの到達可能性はどう変わるか | **必須**（実験 4） |
| RQ3 | 時間だけを最適化した経路と、リスク調整つきの経路には、どんなトレードオフがあるか | **必須**（実験 5） |
| RQ4 | 情報が届くたびに再計画する戦略は、固定の経路と比べてどんな利点・限界があるか | **必須**（実験 6） |
| RQ5 | 鉄道が運休すると、徒歩・待機を含む移動の戦略はどう変わるか | 選択（第10章） |
| RQ6 | どの道路・橋を先に復旧すると、到達可能性が効率よく回復するか | 選択（第12章） |
| RQ7 | 避難施設の開設・容量が違うとき、どんな避難先の選び方が有効か | 選択（第11章） |
| RQ8 | 災害情報の遅れ・欠落は、動的な経路計画にどう影響するか | 選択（第14章） |

結論は事前に決めていません。想定と違う結果でも、正しい実験と考察であれば評価されます。

## 0.4 データの区分（第1章で詳しく）

| 区分 | この教材のデータ |
| --- | --- |
| A. Real network（実在の交通網） | 東京都区部の主要道路・両国周辺の詳細な道路（OpenStreetMap、ODbL）、鉄道の駅と路線（国土数値情報 N02、CC BY 4.0） |
| B. Official regulatory（公式の規制） | 警視庁「大震災発生時の交通規制」をもとに**教材の作成者が構造化した**ルール表（第6章） |
| C. Historical disaster（過去の災害の観測） | **含まれていない**（機械判読できて再配布できるものが見つからなかった） |
| D. Hybrid | 実在の道路網 ＋ 教育用の閉塞・リスク・需要・目的地 |
| E. Synthetic | Tiny・Small のグラフ、閉塞のシナリオ、ハザード（リスク）、施設の容量、需要 |

**実在の道路網に架空の閉塞を加えたデータを、過去の災害の記録と呼んではいけません。**

## 0.5 必須と選択

| 区分 | 関数 | 章 |
| --- | --- | --- |
| **必須 10** | `bfs_reachable`・`dijkstra`・`reconstruct_path`・`calculate_path_cost`・`apply_road_closures`・`apply_traffic_restrictions`・`calculate_risk_adjusted_cost`・`find_best_destination`・`replan_route`・`evaluate_routing_strategy` | 第3〜8章 |
| **必須の実験 1〜6** | Tiny の検証、実道路の平常時、閉塞、Tokyo Earthquake Challenge、リスク、動的再計画 | 第4〜9章 |
| 選択ルート A（探索と情報） | `a_star`・`find_alternative_routes`・`simulate_partial_observation` | 第14章 |
| 選択ルート B（鉄道） | `multimodal_shortest_path` | 第10章 |
| 選択ルート C（避難） | `assign_evacuation_destinations` | 第11章 |
| 選択ルート D（復旧） | `evaluate_restoration_priority`（第13章の物資輸送も） | 第12章 |
| 共通 | `pareto_front` | 第14章 |
| **独自研究（必須）** | 少なくとも 1 つの応用研究 | 第14章 |

| 表示 | 意味 |
| --- | --- |
| `[OK]` / `[NG]` | 期待どおり／仕様と違う、または変えてはいけない入力（グラフ・規制・イベント）が変わった |
| `[未実装]` / `[スキップ]` | 関数がまだ TODO のまま／使う関数が未実装なので実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の中の誤り） |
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
if not Path("disasterdata.py").exists() and Path("d3-earthquake-route-planning", "disasterdata.py").exists():
    os.chdir("d3-earthquake-route-planning")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing = [f for f in ["disasterdata.py", "disastergraph.py", "disasterrules.py", "disasterenv.py", "disasterbench.py", "disastercheck.py",
                       "disasterviz.py", "data/tiny/tiny_graphs.json", "data/real/tokyo_major_roads_edges.csv",
                       "data/official/keishicho_earthquake_rules.json"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing else f"見つかりません {missing}")
print(f"[確認] matplotlib: {'あり' if importlib.util.find_spec('matplotlib') else 'なし（図の代わりに文字で表示します）'}")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込みます。Kernel を再起動したら、まずこのセルと上のセルを実行します。")
code("""
import collections
import math
import statistics

import disasterbench
import disastercheck
import disasterdata
import disasterenv
import disastergraph
import disasterrules
import disasterviz
from disastercheck import check, check_raises, check_state, run_if_implemented

T = {name: disasterdata.load_tiny(name) for name in disasterdata.TINY_NAMES}
TIME = lambda e: e["time_s"]          # noqa: E731  所要時間 [s] を重みにする
LENGTH = lambda e: e["length_m"]      # noqa: E731  長さ [m] を重みにする
print("準備ができました。Tiny のグラフ:", ", ".join(T))
""")
md("**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
import collections
import copy
import heapq
import math
import random
import statistics

import disastergraph
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　地震災害と交通ネットワーク

首都直下地震などの大地震では、建物の倒壊・火災・橋の損傷などで道路がふさがり、鉄道が止まり、警察が交通規制を行います。
この教材では、**東京都区部の実在の主要道路**（OpenStreetMap）を中心に、規制・閉塞・リスクを重ねて経路を調べます。

| データ | 規模 | 区分 | 出典 |
| --- | --- | --- | --- |
| 東京都区部の主要道路（trunk・primary） | 約 8,000 ノード・約 11,000 辺（車両） | Real network | © OpenStreetMap contributors（ODbL） |
| 両国周辺の詳細な道路（隅田川の両岸） | 約 3,900 ノード | Real network | 同上 |
| 両国周辺の公園（避難先の候補） | 35 か所 | Real network（**公式の指定・開設を保証しない**） | 同上 |
| 東京都区部の鉄道 | 62 路線・約 790 駅 | Real network | 国土数値情報（鉄道データ）N02 2023 年度版（国土交通省、CC BY 4.0）を加工 |
| 大震災発生時の交通規制 | 4 つの規制（第一次・第二次） | Official regulatory（**構造化は教材の作成者**） | 警視庁ホームページをもとに作成 |
| Tiny・Small のグラフ、閉塞、ハザード、容量、需要 | — | Synthetic | 教材の作成者 |

- 座標：緯度経度（度）と、東京駅付近を原点とする**局所的な平面座標 x_m・y_m [m]**（描画用の近似）。道路の長さは、形状点の間の Haversine 距離の合計です。**緯度経度の差をそのまま m として扱いません。**
- 所要時間：道路種別ごとの速度（例：trunk 30 km/h、primary 25 km/h）と、徒歩 1.2 m/s の**仮定**から計算した推定値です（実測ではない）。
- 高速道路・首都高速道路は道路網に含めていません。範囲の境界の外を回る道は含まれません。
""")
md(TEACHER)
code("""
ROAD = disasterdata.load_tokyo_roads("drive")
print("主要道路（車両）:", disastergraph.graph_stats(ROAD))
print("取得日（UTC）:", ROAD["meta"]["retrieved_at_utc"], "／ OSM のデータの時点:", ROAD["meta"]["osm_base_timestamp"])
print("出典:", ROAD["meta"]["attribution"], "／", ROAD["meta"]["license"])
print("zone（環七・環八からの位置の近似）:", dict(collections.Counter(n["zone"] for n in ROAD["nodes"].values())))
disasterviz.plot_network(ROAD, title=disasterviz.label("東京都区部の主要道路（OpenStreetMap）", "Tokyo major roads (OSM)"))
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　グラフによる交通ネットワークの表現

```text
graph = {
  "nodes": {ノードID: {"x_m", "y_m", "lat", "lon", "name", "zone", ...}},
  "edges": {辺ID: {"edge_id", "from", "to", "length_m", "time_s", "modes", "risk", "road_type", "name", "bridge", ...}},
  "out":   {ノードID: [そのノードから出る辺ID, ...]},
}
```

- **有向グラフ**：一方通行の道路は片方向の辺だけ。両方向に通れる道路は、向きごとに別の辺です。
- **並列辺**：同じ 2 つのノードの間に複数の辺があってもよい（例：橋と迂回路）。経路は**辺ID のリスト**で表すので、どちらを通ったかが分かります。
- `modes`：その辺を通れる移動手段（交通規制の前）。`"walk"`・`"car"`（一般車両）・`"emergency"`（緊急自動車）・`"disaster_response"`（災害応急対策車両）・`"rail"`。
- 重み（コスト）は関数 `weight(edge)` で渡します。例：`TIME = lambda e: e["time_s"]`、`LENGTH = lambda e: e["length_m"]`。

下の Tiny のグラフ `basic` で確かめます。
""")
md(TEACHER)
code("""
B = T["basic"]
print(B["note"])
disasterbench.print_table([{"辺": eid, "from": e["from"], "to": e["to"], "長さ [m]": e["length_m"], "時間 [s]": e["time_s"],
                            "リスク": e["risk"], "名前": e["name"]} for eid, e in B["graph"]["edges"].items()])
disasterviz.plot_network(B["graph"], paths={"A→F（時間の最短）": B["expected"]["time_path_A_F"]}, points={"A": ["A"], "F": ["F"]}, arrows=True,
                         title=disasterviz.label("Tiny：basic", "Tiny: basic"))
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　BFS と到達可能性（Level 1：必須）

**到達可能性**（どこへ行けるか）と**最短経路**（どう行けば一番早いか）は別の問題です。到達可能性は、重みを考えない**幅優先探索（BFS）**で O(V + E) で求められます。

| 関数 | 仕様 |
| --- | --- |
| `bfs_reachable(graph, source)` | source から**有向の辺**をたどって到達できるノードの集合（`set`、source を含む）。source がグラフにないなら `KeyError`。graph を変えない |
""")
task(1, "D3-L1-1", "キュー・訪問済みの集合", '''
def bfs_reachable(graph, source):
    """source から到達できるノードの集合"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "キューから 1 つ取り出し、そこから出る辺の先のノードのうち、まだ訪れていないものを訪問済みにしてキューに入れる、をくり返します。",
    "`collections.deque`、`popleft()`、`graph['out'][u]`（辺ID のリスト）、`graph['edges'][eid]['to']`、`set`。",
    """
    source がなければ KeyError → 訪問済み = {source}、キュー = [source]
    → キューが空になるまで：u を取り出す → u から出る辺ごとに、先のノード v が未訪問なら訪問済みにしてキューへ
    → 訪問済みの集合を返す
    """)
md(CHECK)
code("""
check("BFS：A から到達できる（G へは行けない）", lambda: sorted(bfs_reachable(B["graph"], "A")), (), B["expected"]["reachable_from_A"])
check("BFS：有向（E からは E・F だけ）", lambda: sorted(bfs_reachable(B["graph"], "E")), (), B["expected"]["reachable_from_E"])
check("BFS：graph を変えない・source を含む", bfs_reachable, (B["graph"], "G"), predicate=lambda s: "G" in s and len(s) == 7)
check_raises("BFS：source がない → KeyError", bfs_reachable, (B["graph"], "Z"), KeyError)
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　Dijkstra 法による最短経路探索（Level 1：必須）

| 関数 | 仕様 |
| --- | --- |
| `dijkstra(graph, source, weight)` | `(dist, pred)` を返す。dist = {ノード: 最小コスト}（**グラフのすべてのノード**。到達できなければ `math.inf`）、pred = {ノード: 最短経路でそのノードに入る**辺ID**}（source と到達できないノードは `None`）。`weight(edge)` が負なら `ValueError`、source がないなら `KeyError`。graph を変えない |
| `reconstruct_path(graph, pred, source, target)` | pred をたどって source → target の**辺ID のリスト**を返す。target == source なら `[]`、到達できなければ `None`（架空の経路を返さない）。pred が循環していたら `ValueError` |
| `calculate_path_cost(graph, path, weight)` | 経路（辺ID のリスト）の重みの合計。空なら 0。**つながっていない**辺の並びなら `ValueError`、存在しない辺なら `KeyError` |

- 優先度つきキュー（`heapq`）を使って自分で実装します（NetworkX などの完成した関数を呼ぶだけの実装は解答になりません）。
- pred に**辺ID**を記録するのは、並列辺のうちどれを通ったかを区別するためです。
- 計算量：heapq を使うと O((V + E) log V)。BFS（O(V + E)）は重みを考えない（辺の数が最小の経路しか分からない）。
""")
task(1, "D3-L1-2", "優先度つきキュー・緩和", '''
def dijkstra(graph, source, weight):
    """(dist, pred) を返す。pred はそのノードに入る辺ID"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "D3-L1-3", "後ろからたどる・逆順", '''
def reconstruct_path(graph, pred, source, target):
    """source から target までの辺ID のリスト（到達できなければ None）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "D3-L1-4", "辺の連続性の確認・合計", '''
def calculate_path_cost(graph, path, weight):
    """経路（辺ID のリスト）の重みの合計"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "まだ確定していないノードのうち、コストが最小のものを取り出して確定し、その先のノードのコストを「今のコスト + 辺の重み」で更新（緩和）します。経路は、目的地から pred の辺をたどって出発地まで戻り、逆順にします。",
    "`heapq.heappush(heap, (d, 番号, node))`・`heappop`、確定したノードの集合、`math.inf`、`graph['edges'][eid]['from']`、`list[::-1]`。",
    """
    dijkstra：source を確かめる → dist = すべて inf、pred = すべて None、dist[source] = 0 → キューに (0, 番号, source)
              → キューが空になるまで：最小を取り出す → 確定済みなら飛ばす → 確定 → 出る辺ごとに w = weight(辺)（負なら ValueError）
                → dist[u] + w < dist[v] なら更新して pred[v] = 辺ID、キューに入れる
    reconstruct_path：target == source なら [] → pred[target] が None なら None
                      → target から辺をたどり（辺の from へ戻る）、source に着くまで集める（多すぎたら ValueError）→ 逆順
    calculate_path_cost：合計 = 0 → 各辺：前の辺の to と今の辺の from が違えば ValueError → weight を足す
    """)
md(CHECK)
code("""
check("Dijkstra：時間の最短（並列辺 e09 を使う）", lambda: dijkstra(B["graph"], "A", TIME)[0], (),
      {k: (math.inf if v is None else v) for k, v in B["expected"]["time_dist"].items()})
check("Dijkstra：長さの最短（時間の最短とは違う）", lambda: dijkstra(B["graph"], "A", LENGTH)[0]["F"], (), 600.0)
check("Dijkstra：pred は辺ID・source と到達できないノードは None", lambda: dijkstra(B["graph"], "A", TIME)[1], (),
      predicate=lambda p: p["A"] is None and p["G"] is None and p["D"] == "e09")
check("Dijkstra：graph を変えない", dijkstra, lambda: (B["graph"], "B", TIME), predicate=lambda r: r[0]["A"] == 10.0)
check_raises("Dijkstra：負の重み → ValueError", dijkstra, (B["graph"], "A", lambda e: -1.0), ValueError)
check_raises("Dijkstra：source がない → KeyError", dijkstra, (B["graph"], "Z", TIME), KeyError)
check("経路：時間の最短 A → F（並列辺のうち速い e09）", lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", TIME)[1], "A", "F"), (),
      B["expected"]["time_path_A_F"])
check("経路：長さの最短 A → F", lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", LENGTH)[1], "A", "F"), (), B["expected"]["length_path_A_F"])
check("経路：到達できない（A → G）→ None", lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", TIME)[1], "A", "G"), (), None)
check("経路：source == target → []", lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", TIME)[1], "A", "A"), (), [])
check_raises("経路：pred が循環 → ValueError", reconstruct_path, (B["graph"], {"A": "e02", "B": "e01", "C": None}, "C", "A"), ValueError)
check("コスト：経路の時間の合計", calculate_path_cost, (B["graph"], ["e01", "e09", "e07", "e10"], TIME), 55.0)
check("コスト：空の経路は 0", calculate_path_cost, (B["graph"], [], TIME), 0)
check_raises("コスト：つながっていない → ValueError", calculate_path_cost, (B["graph"], ["e01", "e07"], TIME), ValueError)
""")
md(f"""
{EXPERIMENT}（必須）**実験 2：実道路の平常時の経路探索**（RQ1） — 東京都区部の主要道路で、**距離の最短**と**推定時間の最短**の経路を比べます。
一方通行を**無視した**経路（実際には通れない。比較のためだけ）との差も見ます。
""")
md(TEACHER)
code("""
def experiment2(n_pairs=20, seed=2):
    pairs = disasterenv.sample_od_pairs(ROAD, n_pairs, seed, min_dist_m=5000)
    illegal = disasterbench.ignore_oneway(ROAD)
    rows, show = [], None
    for s, t in pairs:
        dt, pt = dijkstra(ROAD, s, TIME)
        dl, pl = dijkstra(ROAD, s, LENGTH)
        if math.isinf(dt[t]):
            rows.append({"出発": s, "到達": False})
            continue
        path_t, path_l = reconstruct_path(ROAD, pt, s, t), reconstruct_path(ROAD, pl, s, t)
        assert not disastergraph.path_problems(ROAD, path_t, s, t)
        di, _ = dijkstra(illegal, s, LENGTH)
        rows.append({"到達": True, "時間の最短 [分]": dt[t] / 60, "その経路の長さ [km]": calculate_path_cost(ROAD, path_t, LENGTH) / 1000,
                     "距離の最短 [km]": dl[t] / 1000, "その経路の時間 [分]": calculate_path_cost(ROAD, path_l, TIME) / 60,
                     "一方通行を無視 [km]（違反あり）": di[t] / 1000, "同じ経路": path_t == path_l})
        show = show or (s, t, path_t, path_l)
    done = [r for r in rows if r["到達"]]
    print(f"OD の組 {len(rows)}、到達 {len(done)}")
    disasterbench.print_table(done[:8])
    print(f"\\n時間の最短と距離の最短が同じ経路だった組：{sum(r['同じ経路'] for r in done)} / {len(done)}")
    print(f"距離の最短の経路は、時間で平均 {statistics.mean(r['その経路の時間 [分]'] / r['時間の最短 [分]'] for r in done):.2f} 倍")
    s, t, pt_, pl_ = show
    disasterviz.plot_network(ROAD, paths={"time-optimal": pt_, "distance-optimal": pl_}, points={"origin": [s], "destination": [t]},
                             title=disasterviz.label("実験 2：時間の最短と距離の最短（推定時間は速度の仮定による）", "Exp.2: time vs distance"))


run_if_implemented(experiment2)
""")
md(f"""
{THINK}（必須、RQ1）距離の最短と時間の最短が違うのはなぜか（道路種別ごとの速度の仮定）。推定時間を実測の時間と呼べないのはなぜか。
一方通行を無視すると距離はどれだけ短く見えるか。その経路を「推奨」してはいけない理由は何か。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　道路閉塞とグラフの更新（Level 2：必須）

**物理的な閉塞**（建物の倒壊・橋の損傷など）は、**すべての移動手段**が通れなくなります（緊急自動車でも通れない）。
元のグラフは平常時の状態として残し、**閉塞を反映した新しいグラフ**を作ります（元のグラフを変えない）。

| 関数 | 仕様 |
| --- | --- |
| `apply_road_closures(graph, closed_edge_ids)` | closed_edge_ids の辺を除いた**新しい** graph を返す（ノードは残す）。存在しない辺ID が含まれていたら `ValueError`。graph を変えない。`disastergraph.make_graph(nodes, edges)` を使ってよい |
""")
task(2, "D3-L2-1", "グラフのコピー・集合による除外", '''
def apply_road_closures(graph, closed_edge_ids):
    """閉塞した辺を除いた新しいグラフ"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "閉塞した辺を「使わない」ようにすれば、探索の関数を変えずに閉塞を反映できます。元のグラフの辞書を書き換えると、平常時との比較ができなくなります。",
    "`set(closed_edge_ids)`、`{eid: e for eid, e in graph['edges'].items() if ...}`、`disastergraph.make_graph(graph['nodes'], edges)`。",
    """
    閉塞の集合を作る → グラフにない辺ID があれば ValueError
    → 閉塞していない辺だけの辞書を作る → make_graph でノードと辺から新しいグラフを作って返す
    """)
md(CHECK)
code("""
check("閉塞：並列辺の片方 e09 を閉塞すると、もう一方 e05 を通る（60 秒）",
      lambda: dijkstra(apply_road_closures(B["graph"], ["e09"]), "A", TIME)[0]["F"], (), B["expected"]["closed_e09_time_A_F"])
check("閉塞：B→D の 2 本とも閉塞すると、C を回る（95 秒）",
      lambda: dijkstra(apply_road_closures(B["graph"], ["e05", "e09"]), "A", TIME)[0]["F"], (), B["expected"]["closed_e05_e09_time_A_F"])
check("閉塞：元のグラフを変えない・ノードは残る", apply_road_closures, lambda: (B["graph"], ["e01"]),
      predicate=lambda g: "e01" not in g["edges"] and "A" in g["nodes"] and len(g["edges"]) == 10)
check("閉塞：空の集合 → 同じ辺", lambda: sorted(apply_road_closures(B["graph"], [])["edges"]), (), sorted(B["graph"]["edges"]))
check_raises("閉塞：存在しない辺 → ValueError", apply_road_closures, (B["graph"], ["zzz"]), ValueError)
""")
md(f"""
{EXPERIMENT}（必須）**実験 3：道路閉塞による経路の変化**（RQ1） — 主要道路網で、同じ **200 本**の閉塞（両方向）を 4 種類の置き方で与え、
同じ OD の組・同じ seed で比べます。**閉塞はすべて教育用の Synthetic なシナリオ**です（実際の被害の記録ではない）。
""")
md(TEACHER)
code("""
def experiment3(n_pairs=25, n_closed=200, seeds=(0, 1)):
    pairs = disasterenv.sample_od_pairs(ROAD, n_pairs, 3, min_dist_m=4000)
    base = {}
    for s, t in pairs:
        d, p = dijkstra(ROAD, s, TIME)
        base[(s, t)] = (d[t], reconstruct_path(ROAD, p, s, t))
    rows = []
    for name, make in [("ランダム", lambda sd: disasterenv.random_closures(ROAD, n_closed, sd)),
                       ("地域に集中（半径 4 km）", lambda sd: disasterenv.regional_closures(ROAD, (3000, 2000), 4000, n_closed, sd)),
                       ("主要道路（trunk）", lambda sd: disasterenv.major_road_closures(ROAD, n_closed, sd, ("trunk", "trunk_link"))),
                       ("すべての橋", lambda sd: disasterenv.bridge_closures(ROAD))]:
        for sd in seeds:
            closed = make(sd)
            g = apply_road_closures(ROAD, closed)
            reach, ratios, changes, secs = 0, [], [], []
            for s, t in pairs:
                sec, _, (d, p) = disasterbench.timed(dijkstra, g, s, TIME, repeat=1)
                secs.append(sec)
                path = reconstruct_path(g, p, s, t)
                assert path is None or not set(path) & closed
                if path is not None:
                    reach += 1
                    ratios.append(d[t] / base[(s, t)][0])
                    changes.append(disasterbench.path_change(base[(s, t)][1], path))
            rows.append({"閉塞": name, "seed": sd, "閉塞した辺": len(closed), "到達率": reach / len(pairs),
                         "時間の比（到達した組）": statistics.mean(ratios) if ratios else None,
                         "経路の変化（Jaccard 距離）": statistics.mean(changes) if changes else None, "Dijkstra [ms]": statistics.median(secs) * 1000})
            if name.startswith("すべての橋"):
                break
    disasterbench.print_table(rows)
    closed = disasterenv.regional_closures(ROAD, (3000, 2000), 4000, n_closed, 0)
    disasterviz.plot_network(ROAD, layers={"closed": closed},
                             title=disasterviz.label("実験 3：地域に集中した閉塞（Synthetic）", "Exp.3: regional closures (synthetic)"))


run_if_implemented(experiment3)
""")
md(f"""
{THINK}（必須、RQ1）同じ本数の閉塞でも、置き方によって到達率・時間の増え方が違ったのはなぜか。「すべての橋」の閉塞の影響が大きい（または小さい）理由を、道路網の形（川・橋）から説明する。
到達できなかった組を除いて時間の平均だけを見ると、何を見落とすか。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　大震災発生時の交通規制（Level 2：必須）

警視庁は、東京都内で**震度 6 弱以上**の地震が発生した場合、次の交通規制を行うと公表しています（出典：警視庁ホームページ。教材の作成者が要約・構造化）。

| 段階 | 規制 | 教材での表し方 |
| --- | --- | --- |
| 第一次 | **環状七号線から内側（都心方向）へ流入する車両の通行禁止** | 環七の外側（環七の上を含む）から内側へ入る辺を、一般車両（car）に**禁止**。**環七に沿った移動と、外へ出る移動は禁止しない**（環七全体を閉鎖しない） |
| 第一次 | **環状八号線から都心方向へ流入する車両の通行抑制** | 「抑制」は禁止ではない。一般車両が流入する辺に **600 秒の遅れ**を加える近似（**数値は教育用の仮定**） |
| 第一次 | **緊急自動車専用路**（国道 4・17・20・246 号、目白通り・新目白通り、外堀通り、高速道路・首都高速道路等）：緊急自動車・道路点検車以外は通れない | 一般車両と災害応急対策車両に禁止（緊急自動車は通れる）。**区間は公式ページに記載がないため、環七より内側の区間だけに適用する仮定**。高速道路は道路網に含めていない |
| 第二次 | **緊急交通路**（被害状況に応じて指定。緊急自動車専用路も緊急交通路になる）：災害応急対策に従事する車両（緊急自動車・標章を掲示した車両等）以外は通れない | 一般車両に禁止。**どの路線が指定されるかはシナリオ**（既定は国道 1・15・357 号と、第一次の緊急自動車専用路） |

- **物理的な閉塞**（第5章）と**法的な規制**（この章）は別のものです。閉塞した道路は、緊急自動車でも通れません。規制は、移動手段・車両の区分によって違います。
- 規制は**移動手段ごと**：`car`（一般車両）、`emergency`（緊急自動車）、`disaster_response`（災害応急対策車両）、`walk`（車両の規制の対象外として扱う）。
- 交差点での右左折の禁止・警察官の現場の指示・規制の変更は表していません。**公式の規制図と完全に一致する実用の規制ネットワークではありません。**

| 関数 | 仕様 |
| --- | --- |
| `apply_traffic_restrictions(graph, rules, mode)` | 移動手段 mode が通れる辺だけの**新しい** graph を返す。辺が残る条件：① `mode in edge["modes"]`、② `rules` の中に、mode を `affected_modes` に含む `"prohibit"` の規則でその辺が `edge_ids` に入っているものがない。`"delay"` の規則（mode が対象）は、その辺の `time_s` に `delay_s` を加える（複数あれば合計）。知らない `type` は `ValueError`。graph・rules を変えない |

規則の形：`{"regulation_id", "phase", "type": "prohibit" | "delay", "edge_ids": [...], "affected_modes": [...], "delay_s"（delay のとき）}`。
**禁止を「非常に大きなコスト」で表してはいけません**（コストが大きくても、ほかに道がなければ禁止された道を選んでしまう）。
""")
task(2, "D3-L2-2", "集合・規則の適用・辞書のコピー", '''
def apply_traffic_restrictions(graph, rules, mode):
    """移動手段 mode が通れる辺だけの新しいグラフ（遅れの規則は time_s に加える）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "まず、mode に関係する規則だけを集めて「禁止の辺の集合」と「辺ごとの遅れ」を作ります。次に、mode が通れて禁止されていない辺だけをコピーし、遅れを足します。",
    "`set.update()`、`collections.defaultdict(float)`、`dict(e)`（辺のコピー。元の辺の time_s を書き換えない）、`disastergraph.make_graph`。",
    """
    禁止 = 空の集合、遅れ = 辺ごとに 0 → 各規則：mode が affected_modes になければ飛ばす
        → type が prohibit なら edge_ids を禁止に加える、delay なら各辺の遅れに delay_s を足す、それ以外は ValueError
    → 新しい辺の辞書：mode が modes に含まれ、禁止でない辺をコピーし、time_s に遅れを足す → make_graph で返す
    """)
md(CHECK)
code("""
RG = T["ring"]
print(RG["note"])
for mode in ["car", "emergency", "disaster_response", "walk"]:
    check(f"規制（{mode}）：O1 → O2 の時間と経路", lambda mode=mode: (lambda g: (dijkstra(g, "O1", TIME)[0]["O2"],
          reconstruct_path(g, dijkstra(g, "O1", TIME)[1], "O1", "O2")))(apply_traffic_restrictions(RG["graph"], RG["rules"], mode)), (),
          (RG["expected"][mode]["time_O1_O2"], RG["expected"][mode]["path_O1_O2"]))
check("規制：一般車両は内側（I2）へ流入できない", lambda: dijkstra(apply_traffic_restrictions(RG["graph"], RG["rules"], "car"), "O1", TIME)[0]["I2"], (), math.inf)
check("規制：一般車両も環状線に沿っては移動できる（R1 → R3）", lambda: math.isfinite(dijkstra(apply_traffic_restrictions(RG["graph"], RG["rules"], "car"), "R1", TIME)[0]["R3"]), (), True)
check("規制：流入抑制は禁止ではなく遅れ（O1→R1 が 15 + 300 秒）",
      lambda: apply_traffic_restrictions(RG["graph"], RG["rules"], "car")["edges"]["r01"]["time_s"], (), 315.0)
check("規制：同じ辺の遅れは合計する（O1→R1 に 100 秒と 5 秒 → 15 + 105 秒）",
      lambda: apply_traffic_restrictions(RG["graph"], [{"type": "delay", "edge_ids": ["r01"], "affected_modes": ["car"], "delay_s": 100.0},
                                                       {"type": "delay", "edge_ids": ["r01"], "affected_modes": ["car"], "delay_s": 5.0}],
                                         "car")["edges"]["r01"]["time_s"], (), 120.0)
check("規制：元のグラフ・規則を変えない", apply_traffic_restrictions, lambda: (RG["graph"], RG["rules"], "car"),
      predicate=lambda g: RG["graph"]["edges"]["r01"]["time_s"] == 15 and "r13" not in g["edges"])
check("規制：規制がなければ mode が通れる辺だけ（rail はない）", lambda: len(apply_traffic_restrictions(RG["graph"], [], "rail")["edges"]), (), 0)
check_raises("規制：知らない type → ValueError", apply_traffic_restrictions, (RG["graph"], [{"type": "close", "edge_ids": [], "affected_modes": ["car"]}], "car"), ValueError)
""")
md(TEACHER)
code("""
for scenario in ["phase1", "phase2"]:
    print(f"■ {scenario}：辺への対応づけ（mapping_confidence は対応づけの信頼度の目安）")
    disasterbench.print_table(disasterrules.rule_summary(disasterrules.map_rules(ROAD, scenario)))
P1 = disasterrules.map_rules(ROAD, "phase1")
disasterviz.plot_network(ROAD, layers={"restricted": P1[0]["edge_ids"], "delayed": P1[1]["edge_ids"], "emergency_road": P1[2]["edge_ids"]},
                         title=disasterviz.label("第一次交通規制の対応づけ（構造化ルール表から。公式の規制図ではない）", "Phase-1 regulation mapping"))
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　リスク調整つき経路探索と目的地の選択（Level 2：必須）

**リスク調整つきコスト**（通れる辺について）：

$$\\text{cost} = \\text{time\\_s} + \\text{risk\\_weight} \\times \\text{risk}$$

- `time_s` [s]：推定の所要時間。`risk`：辺のリスクスコア（**単位なし。確率ではない**。Synthetic なハザードの強さ × 長さ ÷ 100）。
- `risk_weight` [s / リスクスコア 1]：リスクスコア 1 を、何秒の遠回りと同じとみなすか。0 なら時間だけ。
- 閉塞・通行禁止は、**コストではなく、辺を除くこと**（hard constraint）で表します（第5・6章）。

| 関数 | 仕様 |
| --- | --- |
| `calculate_risk_adjusted_cost(edge, risk_weight)` | `edge["time_s"] + risk_weight × edge["risk"]`。risk_weight が負なら `ValueError` |
| `find_best_destination(graph, source, candidates, weight)` | 候補のうち、source から**到達でき**、コストが最小の目的地を選び、`(目的地, コスト, 経路の辺ID のリスト)` を返す。同じコストなら ID の小さい方。到達できる候補がなければ `(None, math.inf, None)`。グラフにない候補は到達できないものとして扱う |
""")
task(2, "D3-L2-3", "重みの関数・単位", '''
def calculate_risk_adjusted_cost(edge, risk_weight):
    """リスク調整つきのコスト [s 相当]"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "D3-L2-4", "1 回の探索で複数の候補を比べる", '''
def find_best_destination(graph, source, candidates, weight):
    """(目的地, コスト, 経路) を返す。到達できる候補がなければ (None, math.inf, None)"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "リスク調整つきのコストは、Dijkstra 法の weight として `lambda e: calculate_risk_adjusted_cost(e, w)` を渡せば使えます。目的地の選択は、source から 1 回だけ Dijkstra 法を実行し、候補のコストを比べます。",
    "`dist.get(c, math.inf)`、`math.isinf()`、`sorted(candidates)`（同じコストなら ID の小さい方）。",
    """
    calculate_risk_adjusted_cost：risk_weight が負なら ValueError → time_s + risk_weight × risk
    find_best_destination：dijkstra(graph, source, weight) → 候補を ID の順に見て、到達でき、今の最良よりコストが小さければ更新
                           → なければ (None, inf, None)、あれば (最良, コスト, reconstruct_path(...))
    """)
md(CHECK)
code("""
check("リスク：time_s + w × risk", calculate_risk_adjusted_cost, ({"time_s": 30.0, "risk": 4.0}, 2.5), 40.0)
check("リスク：w = 0 なら時間だけ", calculate_risk_adjusted_cost, ({"time_s": 30.0, "risk": 4.0}, 0.0), 30.0)
check_raises("リスク：負の重み → ValueError", calculate_risk_adjusted_cost, ({"time_s": 1.0, "risk": 1.0}, -1.0), ValueError)
check("リスク：重みを大きくすると経路が変わる（A → F、w = 10）",
      lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", lambda e: calculate_risk_adjusted_cost(e, 10.0))[1], "A", "F"), (),
      B["expected"]["risk10_path_A_F"])
DS = T["destinations"]
check("目的地：時間で最も早い候補（P2）・P3 へは行けない", find_best_destination, (DS["graph"], "H", ["P1", "P2", "P3"], TIME),
      tuple(DS["expected"]["best"]))
check("目的地：距離で選ぶと P1", find_best_destination, (DS["graph"], "H", ["P3", "P2", "P1"], LENGTH), tuple(DS["expected"]["best_length"]))
check("目的地：到達できる候補がない → (None, inf, None)", find_best_destination, (DS["graph"], "H", ["P3"], TIME), (None, math.inf, None))
check("目的地：出発地が候補 → コスト 0・空の経路", find_best_destination, (DS["graph"], "H", ["H", "P2"], TIME), ("H", 0.0, []))
TIE = disastergraph.make_graph({n: {"x_m": 0.0, "y_m": 0.0, "lat": None, "lon": None, "name": n} for n in "sxy"},
                               {"a": {"from": "s", "to": "y", "time_s": 5.0, "length_m": 50.0, "risk": 0.0, "modes": ["walk"]},
                                "b": {"from": "s", "to": "x", "time_s": 5.0, "length_m": 50.0, "risk": 0.0, "modes": ["walk"]}})
check("目的地：同じコストなら ID の小さい方（x と y → x）", find_best_destination, (TIE, "s", ["y", "x"], TIME), ("x", 5.0, ["b"]))
""")
md(f"""
{EXPERIMENT}（必須）**実験 5：リスクと移動時間のトレードオフ**（RQ3） — 両国周辺の詳細な道路（徒歩）で、risk_weight を変え、
同じ OD の組で経路の時間とリスクを比べます（risk_weight = 0・10・40・160・640 [s]）。**リスクは Synthetic なハザード**で、実在の地域の危険度ではありません。
""")
md(TEACHER)
code("""
def experiment5(weights=(0.0, 10.0, 40.0, 160.0, 640.0), n_pairs=15):
    walk = disasterdata.load_detail_roads("walk")
    pairs = disasterenv.sample_od_pairs(walk, n_pairs, 5, min_dist_m=800)
    rows, scatter, show = [], {}, {}
    for w in weights:
        times, risks, costs = [], [], []
        for k, (s, t) in enumerate(pairs):
            dist, pred = dijkstra(walk, s, lambda e: calculate_risk_adjusted_cost(e, w))
            path = reconstruct_path(walk, pred, s, t)
            if path is None:
                continue
            times.append(calculate_path_cost(walk, path, TIME) / 60)
            risks.append(calculate_path_cost(walk, path, lambda e: e["risk"]))
            costs.append(dist[t] / 60)
            if k == 0:
                show[f"w={w:g}"] = path
        rows.append({"risk_weight [s]": w, "到達した組": len(times), "時間の平均 [分]": statistics.mean(times), "リスクの平均": statistics.mean(risks),
                     "コストの平均 [分相当]": statistics.mean(costs)})
        scatter[f"w={w:g}"] = list(zip(times, risks))
    disasterbench.print_table(rows)
    disasterviz.plot_scatter(scatter, xlabel=disasterviz.label("推定時間 [分]", "time [min]"), ylabel=disasterviz.label("リスクスコア", "risk score"),
                             title=disasterviz.label("実験 5：時間とリスク（Synthetic なハザード）", "Exp.5: time vs risk (synthetic hazard)"))
    disasterviz.plot_curves({"cost": ([r["risk_weight [s]"] for r in rows], [r["コストの平均 [分相当]"] for r in rows]),
                             "time": ([r["risk_weight [s]"] for r in rows], [r["時間の平均 [分]"] for r in rows])},
                            xlabel="risk_weight [s]", ylabel=disasterviz.label("分（相当）", "minutes"),
                            title=disasterviz.label("重みとコスト・時間", "weight vs cost and time"))
    s, t = pairs[0]
    disasterviz.plot_network(walk, paths=show, points={"origin": [s], "destination": [t]},
                             title=disasterviz.label("重みによる経路の変化（両国周辺、徒歩）", "routes by risk weight (Ryogoku, walk)"))


run_if_implemented(experiment5)
""")
md(f"""
{THINK}（必須、RQ3）risk_weight を大きくすると、時間とリスクはどう変わったか。risk_weight の単位（秒）から、「リスクスコア 1 を何秒と同じとみなすか」を説明する。
この結果から「高リスクの経路が実際に危険である」と言えないのはなぜか（リスクが Synthetic であること、確率ではないこと）。
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　動的な再計画（Level 2：必須）

災害の情報は、**起きた時刻（event_time）**と、**計画に届いた時刻（known_time）**が違います。移動を始めた後に情報が届いたら、**今いる場所から**計画し直します。

```text
イベント：{"event_id", "event_time", "known_time", "type": "close" | "reopen", "edge_id"}
状態    ：{"node": 今いるノード, "time": 今の時刻 [s]}
```

| 関数 | 仕様 |
| --- | --- |
| `replan_route(graph, state, destination, events, weight)` | **state["time"] までに届いた**（known_time ≤ time）イベントだけを known_time の順に反映して閉塞の集合を作り（close で加え、reopen で除く。graph にない辺は無視）、その閉塞を反映したグラフで、**state["node"] から** destination への経路（辺ID のリスト）を返す。経路がなければ `None`。**未来の情報（known_time > time）を使わない**。graph・events を変えない |
| `evaluate_routing_strategy(trips)` | シミュレーションの結果のリスト → `{"n", "reached", "reach_rate", "mean_time_s_reached", "mean_traveled_m", "total_wait_s", "total_replans", "total_violations"}`。**到達できなかった試行を n から除かない**（reach_rate の分母は全試行）。mean_time_s_reached は到達した試行だけの平均（なければ None）、mean_traveled_m は全試行の平均 |

移動のシミュレーション（`disasterenv.simulate_trip`、教員提供）は、あなたの `replan_route` を使います。
- 移動した時間・距離は再計画でリセットしません。辺に入る直前に、その辺が**実際に**閉塞していれば、そこで閉塞を知って再計画します（閉塞した道路を通り抜けるモデルにはしない）。
- 戦略：`fixed`（平常時の計画を使い続け、閉塞に当たったら止まる＝失敗）、`replan`（情報が届くたびに再計画）、
  `oracle`（**未来の閉塞をすべて知っている**計画。実際には使えない。比較の上限の目安）。
- 時間とともに通れる道が変わる問題を厳密に解く「時間依存の最短経路」ではなく、**状態が変わるたびに Dijkstra 法をやり直す**近似です。
""")
task(2, "D3-L2-5", "時刻による情報の選別・状態からの再探索", '''
def replan_route(graph, state, destination, events, weight):
    """今の時刻までに届いた情報で、今いる場所から計画し直した経路（なければ None）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "D3-L2-6", "集計・分母の扱い", '''
def evaluate_routing_strategy(trips):
    """シミュレーションの結果をまとめる（到達できなかった試行も数える）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "再計画は「今わかっている閉塞を反映したグラフ」で「今いる場所から」Dijkstra 法をやり直すことです。届いていない情報は、まだ知らないので使えません。",
    "`sorted(events, key=lambda e: (e['known_time'], e['event_id']))`、`set.add`・`discard`、`apply_road_closures`、`statistics.mean`。",
    """
    replan_route：閉塞 = 空の集合 → known_time の順に各イベント：known_time > 今の時刻なら飛ばす → close なら加える、reopen なら除く
                  → グラフにある辺だけにして apply_road_closures → 今いるノードから dijkstra → reconstruct_path で目的地まで
    evaluate_routing_strategy：n = 全試行の数、到達した試行のリスト → 到達率 = 到達 ÷ n
                               → 到達した試行の時間の平均（なければ None）、全試行の距離の平均、待ち・再計画・違反の合計
    """)
md(CHECK)
code("""
DY = T["dynamic"]
print(DY["note"])
for key, node, t in [("plan_at_0", "S", 0.0), ("plan_at_M_time_10", "M", 10.0), ("plan_at_M_time_12", "M", 12.0),
                     ("plan_at_U_time_40", "U", 40.0), ("plan_at_U_time_120", "U", 120.0)]:
    check(f"再計画：{node} にいて時刻 {t:g}", replan_route, (DY["graph"], {"node": node, "time": t}, "T", DY["events"], TIME), DY["expected"][key])
check("再計画：events・graph を変えない", replan_route, lambda: (DY["graph"], {"node": "S", "time": 50.0}, "T", DY["events"], TIME),
      predicate=lambda p: p is None or p[0] in ("d1", "d3", "d6"))
TR = [{"reached": True, "time_s": 100.0, "traveled_m": 1000.0, "wait_s": 0.0, "replans": 1, "violations": 0},
      {"reached": False, "time_s": 50.0, "traveled_m": 400.0, "wait_s": 10.0, "replans": 2, "violations": 0},
      {"reached": True, "time_s": 300.0, "traveled_m": 1600.0, "wait_s": 0.0, "replans": 0, "violations": 1}]
check("集計：到達できなかった試行も分母に入れる", evaluate_routing_strategy, (TR,),
      predicate=lambda r: r["n"] == 3 and r["reached"] == 2 and abs(r["reach_rate"] - 2 / 3) < 1e-9 and r["mean_time_s_reached"] == 200.0
      and r["mean_traveled_m"] == 1000.0 and r["total_replans"] == 3 and r["total_wait_s"] == 10.0 and r["total_violations"] == 1)
check("集計：1 件も到達しない → mean_time_s_reached は None", evaluate_routing_strategy, ([TR[1]],),
      predicate=lambda r: r["reach_rate"] == 0 and r["mean_time_s_reached"] is None)
""")
md(f"""
{EXPERIMENT}（必須）**実験 1：Tiny による総合検証** — ここまでの関数を、手で確かめられる Tiny のグラフで組み合わせて確かめます。
""")
md(TEACHER)
code("""
def experiment1():
    rows = []
    g = B["graph"]
    rows.append({"確認": "BFS：A から到達できるノード", "結果": sorted(bfs_reachable(g, "A")), "期待": B["expected"]["reachable_from_A"]})
    rows.append({"確認": "Dijkstra：A → F の時間", "結果": dijkstra(g, "A", TIME)[0]["F"], "期待": B["expected"]["time_dist"]["F"]})
    p = reconstruct_path(g, dijkstra(g, "A", TIME)[1], "A", "F")
    rows.append({"確認": "経路とコスト", "結果": (p, calculate_path_cost(g, p, TIME)), "期待": (B["expected"]["time_path_A_F"], 55.0)})
    rows.append({"確認": "閉塞（e05・e09）", "結果": dijkstra(apply_road_closures(g, ["e05", "e09"]), "A", TIME)[0]["F"], "期待": B["expected"]["closed_e05_e09_time_A_F"]})
    gc = apply_traffic_restrictions(RG["graph"], RG["rules"], "car")
    rows.append({"確認": "規制：一般車両は内側へ入れない", "結果": dijkstra(gc, "O1", TIME)[0]["I2"], "期待": math.inf})
    rows.append({"確認": "再計画：M・時刻 12", "結果": replan_route(DY["graph"], {"node": "M", "time": 12.0}, "T", DY["events"], TIME),
                 "期待": DY["expected"]["plan_at_M_time_12"]})
    for strategy in ["fixed", "replan", "oracle"]:
        res = disasterenv.simulate_trip(DY["graph"], "S", "T", DY["events"], strategy, replan_route, TIME)
        rows.append({"確認": f"シミュレーション（{strategy}）", "結果": (res["status"], res["time_s"], res["path"]), "期待": "—"})
    for r in rows:
        r["一致"] = "—" if r["期待"] == "—" else (r["結果"] == r["期待"])
    disasterbench.print_table(rows)


run_if_implemented(experiment1)
""")
md(f"""
{EXPERIMENT}（必須）**実験 6：動的な再計画**（RQ4） — Synthetic な街（Small、400 ノード、川と橋）で、出発の後に閉塞の情報が段階的に届きます。
**同じイベントの列**を、3 つの戦略に与えて比べます（oracle は未来を知る、実際には使えない上限の目安）。
""")
md(TEACHER)
code("""
def experiment6(n_trips=30, seed=6):
    city = disasterdata.make_small_city(seed=0)
    pairs = disasterenv.sample_od_pairs(city, n_trips, seed, min_dist_m=1500)
    bridges = sorted(disasterenv.bridge_closures(city))
    closures = disasterenv.random_closures(city, 60, seed)
    events = (disasterenv.closures_to_events(bridges[:4], event_time=0.0, known_time=0.0, prefix="b")          # 発生直後に分かる
              + disasterenv.closures_to_events(sorted(closures)[:60], event_time=60.0, known_time=240.0, prefix="r")  # 少し遅れて分かる
              + disasterenv.closures_to_events(bridges[4:6], event_time=300.0, known_time=300.0, reopen_time=900.0, prefix="c"))
    rows, by = [], {}
    for strategy in ["fixed", "replan", "oracle"]:
        trips = [disasterenv.simulate_trip(city, s, t, events, strategy, replan_route, TIME) for s, t in pairs]
        assert all(tr["violations"] == 0 for tr in trips)
        r = evaluate_routing_strategy(trips)
        r["strategy"] = strategy + ("（参考・未来を知る）" if strategy == "oracle" else "")
        rows.append(r)
        by[strategy] = trips
    disasterbench.print_table(rows, ["strategy", "n", "reached", "reach_rate", "mean_time_s_reached", "mean_traveled_m", "total_wait_s", "total_replans"])
    sec, _, _ = disasterbench.timed(replan_route, city, {"node": pairs[0][0], "time": 300.0}, pairs[0][1], events, TIME, repeat=5)
    print(f"\\n再計画 1 回の計算時間（中央値）：{sec * 1000:.1f} ms（400 ノード）")
    i = next((k for k, tr in enumerate(by["fixed"]) if not tr["reached"] and by["replan"][k]["reached"]), 0)
    disasterviz.plot_network(city, layers={"closed": set(bridges[:6]) | set(sorted(closures)[:60])},
                             paths={"fixed (stopped)": by["fixed"][i]["path"], "replan": by["replan"][i]["path"]},
                             points={"origin": [pairs[i][0]], "destination": [pairs[i][1]]},
                             title=disasterviz.label("実験 6：固定の経路と再計画（Synthetic な街）", "Exp.6: fixed vs replan (synthetic city)"))


run_if_implemented(experiment6)
""")
md(f"""
{THINK}（必須、RQ4）再計画すると到達率・時間はどう変わったか。再計画の回数・計算時間というコストはどのくらいか。
oracle との差は「情報の遅れ」によるものと言えるか。再計画が**すべての指標で**良くなるとは限らないのはなぜか。
""")

# ======================================================================
# 第9章
# ======================================================================
md("""
# 第9章　Tokyo Earthquake Challenge（必須）

東京都区部の**実在の主要道路**に、**Synthetic な閉塞**と、**公式の交通規制をモデル化した規則**を重ねます（Hybrid）。
移動手段ごとに、環七の外側から都心の目的地（**架空の**活動拠点。実在の施設ではない）へ到達できるかを比べます。

| 状態 | 閉塞（Synthetic） | 規制 |
| --- | --- | --- |
| 平常時 | なし | なし |
| 閉塞のみ | 地域に集中した 100 本（半径 6 km）＋ 橋の 8 本に 1 本 | なし |
| 第一次規制 | なし | 第一次（環七の流入禁止・環八の流入抑制・緊急自動車専用路） |
| 閉塞 ＋ 第一次規制 | あり | 第一次 |
| 第二次規制（一部） | あり | 第二次（国道 1・15・357 号と緊急自動車専用路を緊急交通路とする**想定**） |
| 部分的な復旧 | 閉塞の半分を復旧 | 第二次 |

徒歩は車両の規制の対象外として扱い、徒歩の道路網（一方通行の逆向きも歩ける）で調べます。**規制を無視した経路は推奨しません**（違反の確認にだけ使う）。
""")
md(TEACHER)
code("""
def experiment4(n_pairs=20, seed=9):
    walk = disasterdata.load_tokyo_roads("walk")
    outside = [n for n, d in ROAD["nodes"].items() if d["zone"] in ("between7_8", "outside8")]
    targets = [n for n, d in ROAD["nodes"].items() if d["zone"] == "inside7" and d["y_m"] ** 2 + d["x_m"] ** 2 < 3000 ** 2]
    rng = __import__("random").Random(seed)
    pairs = [(rng.choice(outside), rng.choice(targets)) for _ in range(n_pairs)]
    closed = disasterenv.regional_closures(ROAD, (3000, 2000), 6000, 100, seed) | set(sorted(disasterenv.bridge_closures(ROAD))[::8])
    recovered = set(sorted(closed)[::2])
    states = [("平常時", set(), "normal"), ("閉塞のみ", closed, "normal"), ("第一次規制", set(), "phase1"),
              ("閉塞＋第一次", closed, "phase1"), ("第二次（一部）", closed, "phase2"), ("部分的な復旧", closed - recovered, "phase2")]
    rows = []
    for name, cl, scenario in states:
        rules = disasterrules.map_rules(ROAD, scenario)
        row = {"状態": name}
        for mode in ["walk", "car", "emergency", "disaster_response"]:
            base = walk if mode == "walk" else ROAD
            cl_mode = {x for e in cl for x in (e, e + "w")} & set(base["edges"])     # 徒歩のグラフでは逆向きの辺（w）も閉塞する
            g = apply_traffic_restrictions(apply_road_closures(base, cl_mode), rules if mode != "walk" else [], mode)
            forbidden = set().union(cl_mode, *[set(r["edge_ids"]) for r in rules if r["type"] == "prohibit" and mode in r["affected_modes"]])
            times, viol = [], 0
            for s, t in pairs:
                d, p = dijkstra(g, s, TIME)
                path = reconstruct_path(g, p, s, t)
                viol += disasterenv.check_violations(g, path, forbidden)
                if path is not None:
                    times.append(d[t] / 60)
            row[f"{mode} 到達率"] = len(times) / len(pairs)
            row[f"{mode} 中央値 [分]"] = statistics.median(times) if times else None
            assert viol == 0, (name, mode)
        rows.append(row)
    disasterbench.print_table(rows, ["状態"] + [f"{m} 到達率" for m in ["walk", "car", "emergency", "disaster_response"]])
    disasterbench.print_table(rows, ["状態"] + [f"{m} 中央値 [分]" for m in ["walk", "car", "emergency", "disaster_response"]])
    print("規制・閉塞した辺を通った経路の数：0（確認済み。到達できない組は除かず、到達率に含めている）")
    rules = disasterrules.map_rules(ROAD, "phase1")
    s, t = pairs[0]
    paths = {}
    for mode in ["car", "emergency"]:
        g = apply_traffic_restrictions(apply_road_closures(ROAD, closed), rules, mode)
        paths[mode] = reconstruct_path(g, dijkstra(g, s, TIME)[1], s, t)
    disasterviz.plot_network(ROAD, layers={"closed": closed, "restricted": rules[0]["edge_ids"], "emergency_road": rules[2]["edge_ids"]},
                             paths=paths, points={"origin": [s], "destination": [t]},
                             title=disasterviz.label("Tokyo Earthquake Challenge：閉塞＋第一次規制（Hybrid）", "Tokyo Earthquake Challenge (hybrid)"))


run_if_implemented(experiment4)
""")
md(f"""
{THINK}（必須、RQ1・RQ2）移動手段ごとに到達率はどう違ったか。一般車両が都心へ到達できないのは「閉塞」と「規制」のどちらによるものか、状態の比較から説明する。
この結果を、実際の災害時に「この経路なら通れる」という情報として使ってはいけない理由を、データの区分（Real・Official・Synthetic）と対応づけの仮定から説明する。
""")

# ======================================================================
# 第10章 鉄道（ルート B）
# ======================================================================
md("""
# 第10章　鉄道の運休と帰宅困難者（選択ルート B）

国土数値情報の鉄道データ（N02、2023 年 12 月 31 日時点）から作った駅の間のリンクと、主要道路の徒歩のグラフを合わせた**複合交通グラフ**を使います。

- 駅の間の所要時間 = 長さ ÷ 35 km/h ＋ 停車 30 秒、乗換 300 秒、駅と道路の間の徒歩（**すべて仮定**。時刻表ではない）。
- 乗換は**同じグループコード**（300 m 以内の同じ名前の駅）の駅だけ。線路が交差していても乗換できるとはみなしません。
- **無理に帰宅しない**：大地震の後は一斉帰宅を控え、安全な場所で待つことが求められています。この章の「徒歩」の結果は、徒歩での帰宅を勧めるものではありません。

| 関数 | 仕様 |
| --- | --- |
| `multimodal_shortest_path(graph, source, target, suspended_lines=(), walk_only=False)` | 運休した路線（辺の `"line"` が suspended_lines に含まれる鉄道の辺）を除き（walk_only なら鉄道の辺をすべて除き）、time_s の最短の経路を求める。`(経路, 時間 [s], {辺の kind: その時間の合計})` を返す。到達できなければ `(None, math.inf, {})` |
""")
task(3, "D3-B-1（選択）", "辺の種類による除外・内訳の集計", '''
def multimodal_shortest_path(graph, source, target, suspended_lines=(), walk_only=False):
    """(経路, 時間, kind ごとの時間) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
MM = disastergraph.make_graph({"a": {}, "b": {}, "c": {}}, {
    "r1": {"from": "a", "to": "b", "length_m": 2000, "time_s": 240, "modes": ["rail"], "kind": "rail", "line": "X線", "risk": 0},
    "w1": {"from": "a", "to": "b", "length_m": 2000, "time_s": 1700, "modes": ["walk"], "kind": "walk", "risk": 0},
    "w2": {"from": "b", "to": "c", "length_m": 300, "time_s": 250, "modes": ["walk"], "kind": "walk", "risk": 0}})
check("（選択）複合：鉄道を使う", multimodal_shortest_path, (MM, "a", "c"), (["r1", "w2"], 490, {"rail": 240, "walk": 250}))
check("（選択）複合：X線が運休 → 徒歩", multimodal_shortest_path, (MM, "a", "c", ["X線"]), (["w1", "w2"], 1950, {"walk": 1950}))
check("（選択）複合：到達できない", multimodal_shortest_path, (MM, "c", "a"), (None, math.inf, {}))
""")
md(f"{EXPERIMENT}（選択）都心の駅から郊外の駅へ：平常時の鉄道、一部の運休、徒歩だけ、**安全な場所で待ってから**部分的な運行再開を使う場合を比べます（再開の時刻は仮定）。")
code("""
def optional_rail_experiment(wait_hours=(3, 6)):
    rail = disasterdata.load_rail()
    print("鉄道:", rail["meta"]["counts"], "／ 出典:", rail["meta"]["source"], "／", rail["meta"]["license"])
    trips = [("東京", "練馬"), ("新宿", "北千住"), ("渋谷", "赤羽"), ("品川", "葛西")]
    rows = []
    for a, b in trips:
        s, t = disasterdata.station_nodes(rail, a), disasterdata.station_nodes(rail, b)
        if not s or not t:
            continue
        s, t = s[0], t[0]
        _, normal, used = multimodal_shortest_path(rail, s, t)
        lines = sorted({rail["edges"][e]["line"] for e in (multimodal_shortest_path(rail, s, t)[0] or []) if rail["edges"][e]["kind"] == "rail"})
        _, part, _ = multimodal_shortest_path(rail, s, t, lines[:1])
        _, walk, _ = multimodal_shortest_path(rail, s, t, walk_only=True)
        row = {"区間": f"{a}→{b}", "平常時 [分]": normal / 60, "運休した路線": lines[0] if lines else "-", "1 路線運休 [分]": part / 60,
               "徒歩だけ [分]": walk / 60}
        for h in wait_hours:
            row[f"{h} 時間待って再開 [分]"] = h * 60 + normal / 60
        rows.append(row)
    disasterbench.print_table(rows)
    print("待つ選択肢は、待つ場所が安全で、運行が再開する（仮定）場合の値。徒歩の値は推定時間で、混雑・疲労・余震の危険を含まない")


run_if_implemented(optional_rail_experiment)
""")

# ======================================================================
# 第11章 避難（ルート C）
# ======================================================================
md("""
# 第11章　避難施設の選択（選択ルート C）

両国周辺の**公園**（OpenStreetMap の leisure=park）を避難先の候補とします。**公式の指定緊急避難場所・指定避難所のデータではありません**
（国土地理院・東京都のデータは、今回の条件では取得・再配布を確認できなかったため同梱していない）。開設状況・容量・需要は **Synthetic** です。

| 関数 | 仕様 |
| --- | --- |
| `assign_evacuation_destinations(graph, demands, facilities, weight)` | `demands = {出発ノード: 人数}`、`facilities = {施設のノード: 容量}`（未開設の施設は含めない）。出発ノードを ID の順に処理し、各出発ノードから**到達でき、残りの容量がある**施設に、コストの小さい順（同じなら ID の順）に人数を割り当てる。`(assignment, unassigned)` を返す（assignment = {出発: [(施設, 人数), ...]}、unassigned = {出発: 割り当てられなかった人数}）。**割り当てられない人数を隠さない** |
""")
task(3, "D3-C-1（選択）", "容量つきの貪欲な割り当て", '''
def assign_evacuation_destinations(graph, demands, facilities, weight):
    """(assignment, unassigned) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）避難：近い施設から容量まで、残りは次へ", assign_evacuation_destinations, (DS["graph"], {"H": 50}, {"P1": 30, "P2": 30}, LENGTH),
      ({"H": [("P1", 30), ("P2", 20)]}, {}))
check("（選択）避難：到達できない施設には割り当てない・足りない分を隠さない", assign_evacuation_destinations, (DS["graph"], {"H": 50}, {"P3": 100, "P2": 10}, TIME),
      ({"H": [("P2", 10)]}, {"H": 40}))
""")
md(f"{EXPERIMENT}（選択）最寄り（直線距離）・到達できる最寄り・リスク調整つき・容量を考えた割り当てを比べます（容量・需要・開設は Synthetic）。")
code("""
def optional_evacuation_experiment(seed=11):
    walk = disasterdata.load_detail_roads("walk")
    fac = disasterdata.load_detail_facilities()
    rng = __import__("random").Random(seed)
    open_fac = {f["node_id"]: rng.choice([10, 20, 40]) for f in fac if rng.random() < 0.7}         # 7 割が開設・容量は仮定
    origins = rng.sample(sorted(walk["nodes"]), 40)
    demands = {o: rng.randint(5, 30) for o in origins}
    closed = disasterenv.bridge_closures(walk)
    g = apply_road_closures(walk, closed)
    rows = []
    for name, w in [("時間", TIME), ("リスク調整（w=40）", lambda e: calculate_risk_adjusted_cost(e, 40.0))]:
        chosen = [find_best_destination(g, o, list(open_fac), w) for o in origins]
        load = collections.Counter()
        for o, (f, _, _) in zip(origins, chosen):
            if f is not None:
                load[f] += demands[o]
        rows.append({"方法": f"到達できる最寄り（{name}）", "到達できない出発地": sum(c[0] is None for c in chosen),
                     "容量を超えた人数": sum(max(0, v - open_fac[f]) for f, v in load.items()), "割り当てられない人数": None})
    assignment, unassigned = assign_evacuation_destinations(g, demands, open_fac, TIME)
    rows.append({"方法": "容量を考えた割り当て（時間）", "到達できない出発地": None, "容量を超えた人数": 0, "割り当てられない人数": sum(unassigned.values())})
    disasterbench.print_table(rows)
    print(f"開設とした施設 {len(open_fac)} / {len(fac)}、需要の合計 {sum(demands.values())} 人、容量の合計 {sum(open_fac.values())} 人（Synthetic）。橋はすべて閉塞（Synthetic）")


run_if_implemented(optional_evacuation_experiment)
""")

# ======================================================================
# 第12章 復旧（ルート D）
# ======================================================================
md("""
# 第12章　道路・橋の復旧（選択ルート D）

| 関数 | 仕様 |
| --- | --- |
| `evaluate_restoration_priority(graph, closed_edge_ids, order, od_pairs)` | 閉塞した辺を order の順に 1 本ずつ復旧するとき、各段階（復旧 0 本、1 本、…、len(order) 本）で、od_pairs のうち**到達できる組の割合**のリストを返す（長さ len(order) + 1）。od_pairs が空なら各段階は None |

復旧の作業時間・費用は表していません（すべて 1 段階）。**教育用の限られたネットワークでの評価で、実際の復旧の優先順位を示すものではありません。**
""")
task(3, "D3-D-1（選択）", "段階ごとの再評価", '''
def evaluate_restoration_priority(graph, closed_edge_ids, order, od_pairs):
    """復旧の各段階の到達率のリスト"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）復旧：B→D の 2 本を順に復旧", evaluate_restoration_priority, (B["graph"], ["e05", "e09", "e06"], ["e06", "e09", "e05"], [("A", "F"), ("A", "D")]),
      [0.0, 1.0, 1.0, 1.0])
check("（選択）復旧：順番で途中の値が変わる（e06 を先に復旧すると D へは行けるが F へはまだ行けない）", evaluate_restoration_priority,
      (B["graph"], ["e05", "e09", "e06", "e07"], ["e06", "e07", "e05", "e09"], [("A", "D"), ("A", "F")]), [0.0, 0.5, 1.0, 1.0, 1.0])
""")
md(f"{EXPERIMENT}（選択）Synthetic な街で、川の橋がすべて閉塞した状態から、復旧の順番（ランダム・幹線の橋を先・到達率の改善が大きいものを先）を比べます。")
code("""
def optional_restoration_experiment(seed=12):
    city = disasterdata.make_small_city(seed=0)
    closed = sorted(disasterenv.bridge_closures(city) | disasterenv.random_closures(city, 12, seed))
    pairs = disasterenv.sample_od_pairs(city, 30, seed, min_dist_m=1000)
    rng = __import__("random").Random(seed)
    orders = {"random": rng.sample(closed, len(closed)),
              "bridges/arterials first": sorted(closed, key=lambda e: (not city["edges"][e]["bridge"], city["edges"][e]["road_type"] != "primary", e))}
    greedy, left = [], list(closed)
    while left:                                     # 1 本ずつ、到達率が最も上がるものを選ぶ（計算量が大きい）
        best = max(left, key=lambda e: (evaluate_restoration_priority(city, left, [e], pairs)[-1], e))
        greedy.append(best)
        left.remove(best)
    orders["greedy (largest gain first)"] = greedy
    series = {k: (list(range(len(closed) + 1)), evaluate_restoration_priority(city, closed, v, pairs)) for k, v in orders.items()}
    disasterbench.print_table([{"順番": k, "最初": v[1][0], "4 本後": v[1][4], "8 本後": v[1][8], "曲線の下の面積": sum(v[1]) / len(v[1])} for k, v in series.items()])
    disasterviz.plot_curves(series, xlabel=disasterviz.label("復旧した本数", "restored edges"), ylabel=disasterviz.label("到達率", "reachability"),
                            title=disasterviz.label("復旧の順番と到達率（Synthetic な街）", "restoration order (synthetic city)"))


run_if_implemented(optional_restoration_experiment)
""")

# ======================================================================
# 第13章 物資輸送（ルート D の発展・必須の関数で実行）
# ======================================================================
md("""
# 第13章　緊急物資の輸送（選択・必須の関数で実行できる）

架空の物資集積拠点から、架空の避難先（都心の活動拠点）へ、災害応急対策車両（標章を掲示した車両）で物資を運べるかを調べます。
**配送の順番（D2 の TSP）ではなく、拠点の間の到達可能性と、復旧による改善**を扱います。緊急輸送道路（国土数値情報 N10）は、使用許諾が「非商用（複製物の再配布を除く）」のため同梱していません。
""")
code("""
def optional_supply_experiment(seed=13):
    rng = __import__("random").Random(seed)
    outside = sorted(n for n, d in ROAD["nodes"].items() if d["zone"] == "outside8")
    inside = sorted(n for n, d in ROAD["nodes"].items() if d["zone"] == "inside7")
    depots, shelters = rng.sample(outside, 3), rng.sample(inside, 12)
    closed = disasterenv.regional_closures(ROAD, (3000, 2000), 6000, 300, seed)
    rows = []
    for name, cl, scenario in [("平常時", set(), "normal"), ("閉塞＋第一次", closed, "phase1"), ("閉塞＋第二次", closed, "phase2"),
                               ("半分復旧＋第二次", set(sorted(closed)[::2]), "phase2")]:
        g = apply_traffic_restrictions(apply_road_closures(ROAD, cl), disasterrules.map_rules(ROAD, scenario), "disaster_response")
        served = [find_best_destination(g, d, shelters, TIME) for d in depots]
        reach = sum(1 for sh in shelters if any(math.isfinite(dijkstra(g, d, TIME)[0][sh]) for d in depots))
        rows.append({"状態": name, "物資が届く避難先": f"{reach} / {len(shelters)}",
                     "最も近い避難先までの時間 [分]（拠点ごと）": [round(c / 60) if c != math.inf else None for _, c, _ in served]})
    disasterbench.print_table(rows)


run_if_implemented(optional_supply_experiment)
""")

# ======================================================================
# 第14章 発展（ルート A・共通）・独自研究
# ======================================================================
md("""
# 第14章　探索の効率と情報（選択ルート A）・独自研究（必須）

## 14.1 選択ルート A

| 関数 | 仕様 |
| --- | --- |
| `a_star(graph, source, target, weight, heuristic)` | A* 探索。`heuristic(node)` は target までのコストの**下界**（過大に見積もらない）。`(経路の辺ID のリスト, コスト, 取り出したノードの数)` を返す。到達できなければ `(None, math.inf, 取り出した数)`。source がなければ `KeyError` |
| `find_alternative_routes(graph, source, target, weight, k=3, penalty=2.0)` | 代替経路：最短経路を求めたら、その経路の辺の重みに penalty を掛けて（辺ID ごとに累積）もう一度探索、を k 回くり返し、**異なる**経路だけをリストで返す（最初が最短）。到達できなければ `[]` |
| `simulate_partial_observation(events, delay_s, drop_rate, seed=0)` | 情報の遅れと欠落：イベントを event_id の順に見て、`random.Random(seed)` の乱数が drop_rate 未満なら捨て、残りは known_time に delay_s を足した**コピー**を返す（events を変えない） |

**許容的なヒューリスティック**：時間を重みにするなら、「直線距離（Haversine）÷ 道路網の最高速度」は、実際の所要時間を超えないので許容的です。
これを使えば、A* の最終的なコストは Dijkstra 法と一致し、取り出すノードの数が減ることがあります。最高速度より遅い速度で割ると、過大に見積もって最短でない経路を返すことがあります。
""")
task(3, "D3-A-1（選択）", "ヒューリスティック・優先度つきキュー", '''
def a_star(graph, source, target, weight, heuristic):
    """(経路, コスト, 取り出したノードの数) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "D3-A-2（選択）", "重みの変更による探索のくり返し", '''
def find_alternative_routes(graph, source, target, weight, k=3, penalty=2.0):
    """異なる経路のリスト（最初が最短）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "D3-A-3（選択）", "乱数・コピー", '''
def simulate_partial_observation(events, delay_s, drop_rate, seed=0):
    """遅れ・欠落を加えたイベントのコピー"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）A*：h = 0 なら Dijkstra と同じコスト", lambda: a_star(B["graph"], "A", "F", TIME, lambda n: 0.0)[:2], (), (B["expected"]["time_path_A_F"], 55.0))
check("（選択）A*：到達できない", lambda: a_star(B["graph"], "A", "G", TIME, lambda n: 0.0)[:2], (), (None, math.inf))
check("（選択）A*：先に見つかった経路が最短とは限らない",
      lambda: a_star(disastergraph.make_graph({"s": {}, "a": {}, "g": {}}, {"x1": {"from": "s", "to": "g", "time_s": 10, "length_m": 1, "modes": [], "risk": 0},
                                                                    "x2": {"from": "s", "to": "a", "time_s": 1, "length_m": 1, "modes": [], "risk": 0},
                                                                    "x3": {"from": "a", "to": "g", "time_s": 1, "length_m": 1, "modes": [], "risk": 0}}),
                     "s", "g", TIME, lambda n: 0.0)[:2], (), (["x2", "x3"], 2.0))
check("（選択）代替経路：最初は最短・すべて異なる", find_alternative_routes, (B["graph"], "A", "F", TIME, 3),
      predicate=lambda rs: rs[0] == B["expected"]["time_path_A_F"] and len(rs) == len({tuple(r) for r in rs}) and len(rs) >= 2)
check("（選択）代替経路：到達できない → []", find_alternative_routes, (B["graph"], "A", "G", TIME), [])
check("（選択）情報の遅れ：known_time に足す・元を変えない", simulate_partial_observation, (DY["events"], 30.0, 0.0),
      predicate=lambda ev: [e["known_time"] for e in ev] == [42.0, 60.0, 130.0])
check("（選択）情報の欠落：drop_rate 1 → 空", simulate_partial_observation, (DY["events"], 0.0, 1.0), [])
""")
md(f"{EXPERIMENT}（選択）主要道路で A* と Dijkstra 法の取り出したノードの数、情報の遅れ・欠落が再計画に与える影響（RQ8）を調べます。")
code("""
def optional_search_experiment(n_pairs=10):
    vmax = max(disasterdata.SPEED_KMH.values()) / 3.6
    pairs = disasterenv.sample_od_pairs(ROAD, n_pairs, 14, min_dist_m=6000)
    rows = []
    for s, t in pairs:
        tn = ROAD["nodes"][t]
        h = lambda n: disastergraph.haversine_m(ROAD["nodes"][n]["lat"], ROAD["nodes"][n]["lon"], tn["lat"], tn["lon"]) / vmax   # noqa: E731
        p0, c0, x0 = a_star(ROAD, s, t, TIME, lambda n: 0.0)
        p1, c1, x1 = a_star(ROAD, s, t, TIME, h)
        rows.append({"Dijkstra（h=0）取り出し": x0, "A*（直線距離÷最高速度）取り出し": x1, "コストが一致": abs(c0 - c1) < 1e-6})
    disasterbench.print_table(rows)
    city = disasterdata.make_small_city(seed=0)
    pairs = disasterenv.sample_od_pairs(city, 30, 6, min_dist_m=1500)
    events = disasterenv.closures_to_events(sorted(disasterenv.random_closures(city, 60, 6)), event_time=60.0, known_time=60.0)
    out = []
    for delay, drop in [(0, 0.0), (300, 0.0), (900, 0.0), (0, 0.5)]:
        ev = simulate_partial_observation(events, delay, drop, seed=1)
        trips = []
        for s, t in pairs:
            res = disasterenv.simulate_trip(city, s, t, events, "replan", lambda g, st, d, _ev, w: replan_route(g, st, d, ev + [x for x in _ev if x["event_id"].startswith("obs")], w), TIME)
            trips.append(res)
        r = evaluate_routing_strategy(trips)
        out.append({"遅れ [s]": delay, "欠落率": drop, "到達率": r["reach_rate"], "時間の平均 [s]": r["mean_time_s_reached"], "再計画": r["total_replans"]})
    disasterbench.print_table(out)


run_if_implemented(optional_search_experiment)
""")
md("""
## 14.2 共通：多目的の評価（選択）

`pareto_front(points)`：`points = [(目的1, 目的2, ...), ...]`（**すべて小さいほど良い**）のうち、ほかのどの点にも支配されない点の番号のリスト（昇順）。同じ点どうしは支配しない。
""")
task(3, "D3-X-1（選択）", "支配関係・2 重のループ", '''
def pareto_front(points):
    """支配されない点の番号のリスト"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）パレート", pareto_front, ([(1, 3), (2, 2), (3, 1), (3, 3)],), [0, 1, 2])
check("（選択）パレート：同じ点は両方残る", pareto_front, ([(1, 1), (1, 1), (2, 2)],), [0, 1])
""")
md("""
## 14.3 独自研究（必須）

必須の関数と提供された実験を実行しただけでは、チーム課題は完了しません。**少なくとも 1 つの応用研究**を行います。
提供された実験のパラメータを変えるだけでも、明確な仮説と妥当な比較があれば初級の独自研究として認められます。

| 候補 | テーマ |
| --- | --- |
| A | 閉塞の置き方（ランダム・地域・橋）と到達率：どの道路網の構造が脆いか |
| B | 第二次交通規制の路線の選び方と、災害応急対策車両の到達時間 |
| C | 情報の遅れ・欠落と再計画（ルート A） |
| D | リスクの重みの決め方：時間・リスクのパレートフロント |
| E | 鉄道の運休と、待機・徒歩・部分的な運行再開（ルート B） |
| F | 避難先の容量・開設状況と割り当て（ルート C） |
| G | 復旧の優先順位の決め方（ルート D） |
| H | 緊急物資の拠点の配置と到達可能性 |
| I | A* のヒューリスティックの比較と許容性 |
| J | 代替経路の多様性（同じ辺を共有しない経路） |
| K | D* Lite・Lifelong Planning A* などの増分探索（上級。完成実装は必須ではない） |

- 研究の記入欄：RQ・仮説・比較する戦略・データとシナリオ（区分も）・独立変数・従属変数・統制した条件・反復（seed）・結果の図・考察・モデルの限界・チームの役割と実装の履歴。
- 実際の災害時の行動を勧める結論、実在の道路・地域の危険性を断定する結論は書きません。
""")
md(f"""
{WRITE}

| 項目 | 内容 |
| --- | --- |
| 研究タイトル | |
| Research Question | |
| 仮説 | |
| 比較する経路戦略 | |
| データと災害シナリオ（区分：Real・Official・Hybrid・Synthetic） | |
| 独立変数・従属変数 | |
| 統制した条件・反復（seed） | |
| 結果 | |
| 考察 | |
| モデルの限界 | |
| チームメンバーの役割と実装の履歴 | |
""")
code("""
def my_experiment():
    \"\"\"独自研究の実験（チームで書く）\"\"\"
    print("ここに独自研究の実験を書きます")


run_if_implemented(my_experiment)
""")
md("**【最後の確認】** Kernel を再起動して「すべて実行」した後に、このセルで必須の関数の状態をまとめて確かめます。")
code("""
disastercheck.reset()
check("最終確認：BFS", lambda: sorted(bfs_reachable(B["graph"], "A")), (), B["expected"]["reachable_from_A"])
check("最終確認：Dijkstra", lambda: dijkstra(B["graph"], "A", TIME)[0]["F"], (), 55.0)
check("最終確認：経路", lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", TIME)[1], "A", "F"), (), B["expected"]["time_path_A_F"])
check("最終確認：経路のコスト", calculate_path_cost, (B["graph"], ["e01", "e09", "e07", "e10"], TIME), 55.0)
check("最終確認：閉塞", lambda: dijkstra(apply_road_closures(B["graph"], ["e09"]), "A", TIME)[0]["F"], (), 60.0)
check("最終確認：規制", lambda: dijkstra(apply_traffic_restrictions(RG["graph"], RG["rules"], "car"), "O1", TIME)[0]["I2"], (), math.inf)
check("最終確認：リスク", calculate_risk_adjusted_cost, ({"time_s": 30.0, "risk": 4.0}, 2.5), 40.0)
check("最終確認：目的地", find_best_destination, (DS["graph"], "H", ["P1", "P2", "P3"], TIME), tuple(DS["expected"]["best"]))
check("最終確認：再計画", replan_route, (DY["graph"], {"node": "M", "time": 12.0}, "T", DY["events"], TIME), DY["expected"]["plan_at_M_time_12"])
check("最終確認：集計", lambda: evaluate_routing_strategy(TR)["reach_rate"], (), 2 / 3)
disastercheck.summary()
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
    parser = argparse.ArgumentParser(description="D3 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    args = parser.parse_args()
    output = Path(args.output)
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
