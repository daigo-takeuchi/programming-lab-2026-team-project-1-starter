"""統合 Notebook（D3_earthquake_route_planning_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.d3_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- 学生実装課題のセルは「# 【学生実装課題：Level N】D3-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。
- 必須の実験は必須の関数だけを使う。選択の実験の関数名は optional_ で始める（物資の輸送・Bellman–Ford の収束の実験は必須の関数だけで動く）。
- Bellman–Ford 法は Stage 1（50 ノード・500 辺以下）だけで使う。実道路・災害時・再計画の実験では使わない（disasterbench が上限を確かめる）。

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
## 実道路ネットワークにおける災害時経路探索と動的再計画 ― BFS・Dijkstra・A*・Bellman–Fordの比較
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

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　この課題の全体像

## 0.1 中心となる問い

> **平常時に最適だった経路が、地震災害による道路閉塞・交通規制・鉄道の運休によって使えなくなったとき、
> 到達可能性・移動時間・リスク・不完全な情報を考えて、どのように経路を計画し直せばよいか？**
> そのとき、**BFS・Dijkstra 法・A*・Bellman–Ford 法**は、それぞれどんな条件で使え、どんな計算の負荷の違いがあるか？

この課題を選んだ学生から「BFS・ダイクストラ法・A* に加えて、動的計画法のアプローチとしてベルマン・フォード法も比較したい」という希望があり、
4 つの手法を**自分で実装して比べる**構成にしました。

## 0.2 3 つの段階

| 段階 | 内容 | 使う手法 | データ |
| --- | --- | --- | --- |
| **Stage 1**（第1〜6章） | 4 手法の基本的な性質の比較：最小ホップ数と最小コスト、負の重みと負閉路、反復緩和と早期終了、規模と計算量 | BFS・Dijkstra・A*・**Bellman–Ford** | Tiny・人工のグラフ（**50 ノード・500 辺以下**） |
| **Stage 2**（第7章） | 国内の実道路ネットワークへの適用 | BFS・Dijkstra・A* | 東京都区部の主要道路、東京湾岸詳細道路ネットワーク |
| **Stage 3**（第8〜13章） | 災害時の道路閉塞・交通規制・リスク・動的再計画・部分的な復旧 | BFS・Dijkstra・A* | 同上 ＋ Synthetic な災害シナリオ |

**Bellman–Ford 法は Stage 1 だけで使います。** 最悪の計算量が O(V·E) で、東京都区部の主要道路（約 8,000 ノード・11,000 辺）では、
最悪で約 8,900 万回の緩和の試行になります。実道路・災害時の実験では、重みつきの最短経路は Dijkstra 法と A* を主に比べます。
また、**Bellman–Ford 法が「動的計画法」であることと、災害時に状況が変わるたびに計画し直す「動的な再計画」は別のもの**です
（Bellman–Ford 法を使えば、変化する道路状況を効率よく扱えるわけではありません）。

## 0.3 C2・D2 との違い

| トピック | 主題 |
| --- | --- |
| C2 | ネットワークの**頑健性**（どこが壊れると分断されるか） |
| D2 | 配送の**順番**の最適化（TSP・VRP） |
| **D3（この課題）** | 災害時の**経路探索**：4 手法の性質、閉塞によるグラフの変化、公式の交通規制、移動手段ごとの通行可否、リスク、不完全な情報の下での再計画、避難先への到達、復旧 |

## 0.4 Research Questions

| RQ | 問い | 扱い |
| --- | --- | --- |
| RQ1 | 平常時と災害後で、到達可能性・最短距離・推定移動時間はどう変わるか | **必須**（実験 3・4・5・8） |
| RQ2 | 公式の交通規制をモデルに反映すると、移動手段・車両の区分ごとの到達可能性はどう変わるか | **必須**（実験 5） |
| RQ3 | 時間だけを最適化した経路と、リスク調整つきの経路には、どんなトレードオフがあるか | **必須**（実験 6） |
| RQ4 | 情報が届くたびに再計画する戦略は、固定の経路と比べてどんな利点・限界があるか | **必須**（実験 7・8） |
| **RQ9** | BFS・Dijkstra・A*・Bellman–Ford は、どんな条件で同じ（違う）経路を返し、同じ最適コストを得るまでの計算の負荷はどう違うか。規模・密度・重みの分布はどう影響するか | **必須**（実験 1・2・3） |
| **RQ10** | 道路閉塞・交通規制・道路状況の変化のもとで、BFS・Dijkstra・A* による経路と再計画の性能はどう違うか | **必須**（実験 4・7・8） |
| RQ5 | 鉄道が運休すると、徒歩・待機を含む移動の戦略はどう変わるか | 選択（第14章） |
| RQ6 | どの道路・橋を先に復旧すると、到達可能性が効率よく回復するか | 選択（第16章、実験 8 の S7） |
| RQ7 | 避難施設の開設・容量が違うとき、どんな避難先の選び方が有効か | 選択（第15章） |
| RQ8 | 災害情報の遅れ・欠落は、動的な経路計画にどう影響するか | 選択（第17章、実験 8 の S6） |
| RQ11 | 道路ネットワークにおける歩道の表現方法は、災害時の徒歩移動の到達可能性・移動時間・橋への依存の推定にどの程度影響するか | 選択（第13章の徒歩ネットワークの比較、第14章の徒歩と鉄道） |

発展の問い（独自研究の候補、第18章）：A* のヒューリスティックの精度と探索の効率、Bellman–Ford 法の早期終了の効果、辺の処理の順番と収束の速さ、情報の遅れ、リスクと時間のトレードオフ、復旧の順番。

結論は事前に決めていません。想定と違う結果でも、正しい実験と考察であれば評価されます。
**Bellman–Ford 法が他の手法より速いこと、A* が常に最も速いことは、どちらも期待していません。**

## 0.5 データの区分（第7章で詳しく）

| 区分 | この教材のデータ |
| --- | --- |
| A. Real network（実在の交通網） | 東京都区部の主要道路・東京湾岸詳細道路ネットワーク（OpenStreetMap、ODbL）、鉄道の駅と路線（国土数値情報 N02、CC BY 4.0） |
| B. Official regulatory（公式の規制） | 警視庁「大震災発生時の交通規制」をもとに**教材の作成者が構造化した**ルール表（第9章） |
| C. Historical disaster（過去の災害の観測） | **含まれていない**（機械判読できて再配布できるものが見つからなかった） |
| D. Hybrid | 実在の道路網 ＋ 教育用の閉塞・リスク・需要・目的地 |
| E. Synthetic | Tiny・人工のグラフ（負の重みを含む）、閉塞のシナリオ、ハザード（リスク）、施設の容量、需要、情報の遅れ |

**実在の道路網に架空の閉塞を加えたデータを、過去の災害の記録と呼んではいけません。**

## 0.6 必須と選択

| 区分 | 関数 | 章 |
| --- | --- | --- |
| **必須 12** | `bfs`・`dijkstra`・`reconstruct_path`・`calculate_path_cost`・`a_star`・`bellman_ford`（Stage 1）、`apply_road_closures`・`apply_traffic_restrictions`・`calculate_risk_adjusted_cost`・`find_best_destination`・`replan_route`・`evaluate_routing_strategy`（Stage 3） | 第2〜5・8・9・11・12章 |
| **必須の実験 1〜8** | 4 手法の基本比較、規模と計算性能、実道路の平常時、道路閉塞、Tokyo Earthquake Challenge、リスク、動的再計画、Tokyo Waterfront Earthquake Challenge | 第6〜13章 |
| 選択ルート A（探索の発展・情報） | `find_alternative_routes`・`simulate_partial_observation` ＋ Bellman–Ford 法の収束・A* のヒューリスティックの実験 | 第17章 |
| 選択ルート B（鉄道） | `multimodal_shortest_path` | 第14章 |
| 選択ルート C（避難） | `assign_evacuation_destinations` | 第15章 |
| 選択ルート D（復旧）・E（緊急物資） | `evaluate_restoration_priority`（物資の輸送は必須の関数で実行） | 第16章 |
| 共通 | `pareto_front` | 第17章 |
| **独自研究（必須）** | 少なくとも 1 つの応用研究 | 第18章 |

| 表示 | 意味 |
| --- | --- |
| `[OK]` / `[NG]` | 期待どおり／仕様と違う、または変えてはいけない入力（グラフ・規制・イベント）が変わった |
| `[未実装]` / `[スキップ]` | 関数がまだ TODO のまま／使う関数が未実装なので実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の中の誤り）。確認の 1 回が 10 秒を超えたとき（無限ループの可能性）も `[エラー]` |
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
                       "disasterviz.py", "visual_style.py", "data/tiny/tiny_graphs.json", "data/real/tokyo_major_roads_edges.csv",
                       "data/real/tokyo_waterfront_roads_edges.csv", "data/official/keishicho_earthquake_rules.json"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing else f"見つかりません {missing}")
print(f"[確認] matplotlib: {'あり' if importlib.util.find_spec('matplotlib') else 'なし（図の代わりに文字で表示します）'}")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします"
   "（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。"
   "インストールできなくても課題はそのまま進められます（図の文字が英語になり、日本語との対応は図の下に表示されます）。")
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


def FUNCS():
    \"\"\"比較の実験で使う、あなたが実装した探索の関数（教員提供の測定の関数 disasterbench.run_search に渡す）\"\"\"
    return {"bfs": bfs, "dijkstra": dijkstra, "a_star": a_star, "bellman_ford": bellman_ford,
            "reconstruct_path": reconstruct_path, "calculate_path_cost": calculate_path_cost}


FONT = disasterviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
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
# Stage 1・第1章
# ======================================================================
md("""
# Stage 1　4 手法の基本的な性質（第1〜6章）

Stage 1 では、手で確かめられる Tiny のグラフと、50 ノード以下の人工のグラフで、4 つの手法の**設計の考え方の違い**を確かめます。

# 第1章　グラフによる交通ネットワークの表現

```text
graph = {
  "nodes": {ノードID: {"x_m", "y_m", "lat", "lon", "name", ...}},
  "edges": {辺ID: {"edge_id", "from", "to", "length_m", "time_s", "modes", "risk", "road_type", "name", "bridge", ...}},
  "out":   {ノードID: [そのノードから出る辺ID, ...]},
}
```

- **有向グラフ**：一方通行の道路は片方向の辺だけ。両方向に通れる道路は、向きごとに別の辺です（無向の道路は「双方向の 2 本の辺」で表す）。
- **重みつきグラフ**：辺の重み（コスト）は関数 `weight(edge)` で渡します。例：`TIME = lambda e: e["time_s"]`、`LENGTH = lambda e: e["length_m"]`。
  すべての辺の重みが同じなら「無重みグラフ」と同じで、最小のコスト ＝ 最小の**ホップ数**（通る辺の数）です。
- **並列辺**：同じ 2 つのノードの間に複数の辺があってもよい（例：橋と迂回路）。経路は**辺ID のリスト**で表すので、どちらを通ったかが分かります。
- **到達不能**：経路がないことは `math.inf`（距離）・`None`（経路）で表します。**0 秒・0 m として扱いません。**
- `modes`：その辺を通れる移動手段（交通規制の前）。`"walk"`・`"car"`（一般車両）・`"emergency"`（緊急自動車）・`"disaster_response"`（災害応急対策車両）・`"rail"`。

下の Tiny のグラフ `basic` で確かめます。
""")
md(TEACHER)
code("""
B = T["basic"]
print(B["note"])
disasterbench.print_table([{"辺": eid, "from": e["from"], "to": e["to"], "長さ [m]": e["length_m"], "時間 [s]": e["time_s"],
                            "リスク": e["risk"], "名前": e["name"]} for eid, e in B["graph"]["edges"].items()])
# 最後の「;」は、図の下に戻り値（<Axes: …>）を表示しないための書き方です
disasterviz.plot_network(B["graph"], paths={"A→F（時間の最短）": B["expected"]["time_path_A_F"]}, points={"A": ["A"], "F": ["F"]}, arrows=True,
                         title=disasterviz.label("Tiny：basic", "Tiny: basic"));
""")

# ======================================================================
# 第2章 BFS
# ======================================================================
md("""
# 第2章　BFS：到達可能性と最小ホップ数（Level 1：必須）

**到達可能性**（どこへ行けるか）と**最短経路**（どう行けば一番早いか）は別の問題です。
幅優先探索（BFS）は、**FIFO のキュー**で出発地に近い順（辺の数の少ない順）にノードを訪れ、各ノードまでの**最小ホップ数**（通る辺の数の最小）を O(V + E) で求めます。
重みを見ないので、**重みつきのグラフで最小の移動時間を保証しません**（それは誤りではなく、BFS が解く問題が違うため）。

| 関数 | 仕様 |
| --- | --- |
| `bfs(graph, source)` | `(hops, pred)` を返す。hops = {ノード: source からの最小ホップ数}（**グラフのすべてのノード**。到達できなければ `math.inf`。source は 0）、pred = {ノード: 最初にそのノードを見つけたときに通った**辺ID**}（source と到達できないノードは `None`）。出る辺は `graph["out"][u]` の順に調べる。source がグラフにないなら `KeyError`。graph を変えない |

到達できるノードの集合は `{v for v, h in hops.items() if h != math.inf}`、経路は第3章の `reconstruct_path(graph, pred, source, target)` で求めます
（Dijkstra 法・Bellman–Ford 法と同じ形）。
""")
task(1, "D3-L1-1", "FIFO のキュー・訪問済みの判定", '''
def bfs(graph, source):
    """(hops, pred) を返す。hops は最小ホップ数（到達できなければ math.inf）、pred はそのノードに入る辺ID"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "キューから 1 つ取り出し、そこから出る辺の先のノードのうち、まだ見つけていない（hops が inf の）ものに「今のホップ数 + 1」を記録してキューに入れる、をくり返します。最初に見つけたときのホップ数が最小です。",
    "`collections.deque`、`popleft()`、`graph['out'][u]`（辺ID のリスト）、`graph['edges'][eid]['to']`、`math.inf`。",
    """
    source がなければ KeyError → hops = すべて inf、pred = すべて None、hops[source] = 0、キュー = [source]
    → キューが空になるまで：u を取り出す → u から出る辺ごとに、先のノード v の hops が inf なら
      hops[v] に hops[u] + 1、pred[v] に辺ID を記録してキューへ
    → (hops, pred) を返す
    """)
md(CHECK)
code("""
check("BFS：A からのホップ数（G へは行けない → inf）", lambda: bfs(B["graph"], "A")[0], (),
      {k: (math.inf if v is None else v) for k, v in B["expected"]["hops_from_A"].items()})
check("BFS：到達できるノード（有向：E からは E・F だけ）", lambda: sorted(v for v, h in bfs(B["graph"], "E")[0].items() if h != math.inf), (),
      B["expected"]["reachable_from_E"])
H = T["hops"]
print(H["note"])
check("BFS：最小ホップ数（S→T は 1 本）", lambda: bfs(H["graph"], "S")[0]["T"], (), 1)
check("BFS：pred は辺ID・source と到達できないノードは None", lambda: bfs(B["graph"], "A")[1], (),
      predicate=lambda p: p["A"] is None and p["G"] is None and p["B"] == "e01")
check("BFS：graph を変えない", bfs, (B["graph"], "G"), predicate=lambda r: r[0]["G"] == 0 and r[0]["F"] == 5)
FIFO = disastergraph.make_graph({k: {} for k in "SXABT"}, {
    "e1": {"from": "S", "to": "X", "time_s": 1, "length_m": 1, "modes": [], "risk": 0}, "e2": {"from": "S", "to": "A", "time_s": 1, "length_m": 1, "modes": [], "risk": 0},
    "e3": {"from": "A", "to": "B", "time_s": 1, "length_m": 1, "modes": [], "risk": 0}, "e4": {"from": "B", "to": "T", "time_s": 1, "length_m": 1, "modes": [], "risk": 0},
    "e5": {"from": "X", "to": "T", "time_s": 1, "length_m": 1, "modes": [], "risk": 0}})
check("BFS：先に入れたものを先に出す（FIFO）。S→X→T の 2 本（スタックだと S→A→B→T の 3 本になる）", lambda: bfs(FIFO, "S")[0]["T"], (), 2)
check_raises("BFS：source がない → KeyError", bfs, (B["graph"], "Z"), KeyError)
""")

# ======================================================================
# 第3章 Dijkstra
# ======================================================================
md("""
# 第3章　Dijkstra 法：重みつきの最短経路（Level 1：必須）

Dijkstra 法は、**非負の辺の重み**のグラフで、出発地から各ノードへの最小コストを求めます。
- **暫定距離**：今わかっている最小のコスト。**優先度つきキュー**（`heapq`）から暫定距離が最小のノードを取り出すと、その距離は**確定**します（**貪欲法**）。
- **緩和**：確定したノード u から出る辺 (u, v) について、`dist[u] + w(u, v) < dist[v]` なら dist[v] を更新します。
- 計算量：二分ヒープを使うと O((V + E) log V)。**負の重みがあると「取り出した距離が確定」が成り立たない**ので、負の重みは扱いません（`ValueError`）。

| 関数 | 仕様 |
| --- | --- |
| `dijkstra(graph, source, weight)` | `(dist, pred)` を返す。dist = {ノード: 最小コスト}（**グラフのすべてのノード**。到達できなければ `math.inf`）、pred = {ノード: 最短経路でそのノードに入る**辺ID**}（source と到達できないノードは `None`）。`weight(edge)` が負なら `ValueError`、source がないなら `KeyError`。graph を変えない |
| `reconstruct_path(graph, pred, source, target)` | pred をたどって source → target の**辺ID のリスト**を返す。target == source なら `[]`、到達できなければ `None`（架空の経路を返さない）。pred が循環していたら `ValueError` |
| `calculate_path_cost(graph, path, weight)` | 経路（辺ID のリスト）の重みの合計。空なら 0。**つながっていない**辺の並びなら `ValueError`、存在しない辺なら `KeyError` |

- 優先度つきキュー（`heapq`）を使って自分で実装します（NetworkX などの完成した関数を呼ぶだけの実装は解答になりません）。
- pred に**辺ID**を記録するのは、並列辺のうちどれを通ったかを区別するためです。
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
check("経路：BFS の pred からも作れる（S→T は 1 本の h1）", lambda: reconstruct_path(H["graph"], bfs(H["graph"], "S")[1], "S", "T"), (), ["h1"])
check("コスト：経路の時間の合計", calculate_path_cost, (B["graph"], ["e01", "e09", "e07", "e10"], TIME), 55.0)
check("コスト：空の経路は 0", calculate_path_cost, (B["graph"], [], TIME), 0)
check_raises("コスト：つながっていない → ValueError", calculate_path_cost, (B["graph"], ["e01", "e07"], TIME), ValueError)
check("最短コストが同じ経路が 2 つ（S→A→T と S→B→C→T、どちらも 20 秒）：どちらを返しても正しい",
      lambda: reconstruct_path(H["graph"], dijkstra(H["graph"], "S", TIME)[1], "S", "T"), (),
      predicate=lambda p: p in H["expected"]["optimal_paths_S_T"])
""")

# ======================================================================
# 第4章 A*
# ======================================================================
md("""
# 第4章　A*：ヒューリスティックで探索を目的地へ向ける（Level 1：必須）

A* は、Dijkstra 法の「出発地からのコスト」に、**目的地までのコストの見積もり**を足した値の小さい順にノードを取り出します。

$$f(n) = g(n) + h(n)$$

- g(n)：出発地から n までの、今わかっている最小のコスト。h(n)：n から目的地までのコストの**推定**（ヒューリスティック）。
- **許容的**（admissible）：h(n) が実際の最小コストを**超えない**。許容的なら、A* は最適な（コストが最小の）経路を返します。
- **整合的**（consistent）：すべての辺 (u, v) で h(u) ≤ w(u, v) + h(v)。整合的なら、一度取り出したノードを取り出し直す必要がありません。
  **整合的でない（が許容的な）h でも最適にするには、より小さい g が見つかったノードを、もう一度キューに入れて取り出し直します**（この課題の仕様）。
- **h(n) = 0 なら Dijkstra 法と同じ**です。h が実際のコストに近いほど、取り出すノードが少なくなる**ことがあります**（いつも速くなるわけではない）。
- 距離を重みにするなら「目的地までの大円距離」、時間を重みにするなら「大円距離 ÷ そのグラフの最高速度」が下界になります
  （教員提供：`disasterbench.lower_bound_heuristic(graph, target, max_speed_mps)`）。**緯度経度の差をそのまま m として使いません。**
  下界であることを確かめられないときは h = 0 にします。

| 関数 | 仕様 |
| --- | --- |
| `a_star(graph, source, target, weight, heuristic)` | `(経路の辺ID のリスト, コスト, 取り出したノードの数)` を返す。取り出したノードの数は、キューから取り出して**展開した**回数（古くなった候補は数えない。取り出し直しは数える）。target を取り出した時点で終える。到達できなければ `(None, math.inf, 取り出した数)`。**調べた辺**の `weight` が負なら `ValueError`（target を取り出した後の辺は調べないので、負の重みをすべて見つけられるとは限らない。**負の重みのグラフには使わない**）。source がなければ `KeyError`。graph を変えない |
""")
task(1, "D3-L1-5", "f = g + h・優先度つきキュー・取り出し直し", '''
def a_star(graph, source, target, weight, heuristic):
    """(経路, コスト, 取り出したノードの数) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "Dijkstra 法のキューの優先度を「g + h」にします。キューには (f, 番号, g, ノード) を入れ、取り出したときの g が今の g[ノード] より大きければ古い候補なので飛ばします。target を取り出したら終わりです（見つけた時点ではない）。",
    "`heapq`、辞書 `g`・`pred`（get で未登録は inf）、`heuristic(node)`、経路は pred をたどって逆順。",
    """
    source を確かめる → g = {source: 0}、pred = {source: None}、キューに (h(source), 番号, 0, source)、取り出した数 = 0
    → キューが空になるまで：取り出す → その g が今の g[u] より大きければ飛ばす → 取り出した数 + 1
      → u が target なら pred から経路を作って (経路, g[u], 取り出した数) を返す
      → 出る辺ごとに w（負なら ValueError）、新しい g = g[u] + w が今の g[v] より小さければ更新して (新しい g + h(v), 番号, 新しい g, v) を入れる
    → 見つからなければ (None, inf, 取り出した数)
    """)
md(CHECK)
code("""
check("A*：h = 0 なら Dijkstra と同じ経路・コスト", lambda: a_star(B["graph"], "A", "F", TIME, lambda n: 0.0)[:2], (), (B["expected"]["time_path_A_F"], 55.0))
check("A*：到達できない", lambda: a_star(B["graph"], "A", "G", TIME, lambda n: 0.0)[:2], (), (None, math.inf))
check("A*：source == target → ([], 0, 1)", a_star, (B["graph"], "A", "A", TIME, lambda n: 0.0), ([], 0.0, 1))
SG = disastergraph.make_graph({"s": {}, "a": {}, "g": {}}, {"x1": {"from": "s", "to": "g", "time_s": 10, "length_m": 1, "modes": [], "risk": 0},
                                                            "x2": {"from": "s", "to": "a", "time_s": 1, "length_m": 1, "modes": [], "risk": 0},
                                                            "x3": {"from": "a", "to": "g", "time_s": 1, "length_m": 1, "modes": [], "risk": 0}})
check("A*：先に見つかった経路が最短とは限らない（取り出した時点で終える）", lambda: a_star(SG, "s", "g", TIME, lambda n: 0.0)[:2], (), (["x2", "x3"], 2.0))
INC = disastergraph.make_graph({k: {} for k in "SABCG"}, {
    "i1": {"from": "S", "to": "A", "time_s": 1.0, "length_m": 1, "modes": [], "risk": 0}, "i2": {"from": "S", "to": "B", "time_s": 1.0, "length_m": 1, "modes": [], "risk": 0},
    "i3": {"from": "B", "to": "C", "time_s": 1.5, "length_m": 1, "modes": [], "risk": 0}, "i4": {"from": "A", "to": "C", "time_s": 1.0, "length_m": 1, "modes": [], "risk": 0},
    "i5": {"from": "C", "to": "G", "time_s": 1.0, "length_m": 1, "modes": [], "risk": 0}})
H_INC = {"S": 0.0, "A": 2.0, "B": 0.0, "C": 0.0, "G": 0.0}          # 許容的（A→G の実際は 2）だが整合的でない（h(A) > 1 + h(C)）
check("A*：整合的でない許容的な h でも最適（C を取り出し直す。S→A→C→G = 3）", lambda: a_star(INC, "S", "G", TIME, H_INC.get)[:2], (), (["i1", "i4", "i5"], 3.0))
STALE = disastergraph.make_graph({k: {} for k in "SXYT"}, {
    "a": {"from": "S", "to": "X", "time_s": 10.0, "length_m": 1, "modes": [], "risk": 0}, "b": {"from": "S", "to": "Y", "time_s": 1.0, "length_m": 1, "modes": [], "risk": 0},
    "c": {"from": "Y", "to": "X", "time_s": 1.0, "length_m": 1, "modes": [], "risk": 0}, "d": {"from": "X", "to": "T", "time_s": 20.0, "length_m": 1, "modes": [], "risk": 0}})
check("A*：古くなった候補（X の g=10）は取り出した数に数えない（S・Y・X・T の 4）", a_star, (STALE, "S", "T", TIME, lambda n: 0.0), (["b", "c", "d"], 22.0, 4))
check_raises("A*：負の重み → ValueError", a_star, (B["graph"], "A", "F", lambda e: -1.0, lambda n: 0.0), ValueError)
check_raises("A*：source がない → KeyError", a_star, (B["graph"], "Z", "F", TIME, lambda n: 0.0), KeyError)
GRID = disasterdata.make_scaling_graph(49, seed=1, structure="grid")
vmax_grid = max(e["length_m"] / e["time_s"] for e in GRID["edges"].values())
check("A*：下界のヒューリスティック（直線距離 ÷ 最高速度）でも Dijkstra と同じコスト（人工の 49 ノード）",
      lambda: a_star(GRID, "g0_0", "g6_6", TIME, disasterbench.lower_bound_heuristic(GRID, "g6_6", vmax_grid))[1], (),
      predicate=lambda c: abs(c - dijkstra(GRID, "g0_0", TIME)[0]["g6_6"]) < 1e-9)
""")

# ======================================================================
# 第5章 Bellman–Ford
# ======================================================================
md("""
# 第5章　動的計画法と Bellman–Ford 法（Level 1：必須）

## 5.1 動的計画法としての考え方

始点 s からノード v まで、**最大 k 本の辺**を通って行くときの最小コストを $D_k(v)$ とします。

- 初期条件：$D_0(s) = 0$、s 以外のノード v は $D_0(v) = \\infty$
- 漸化式：$D_k(v) = \\min\\left(D_{k-1}(v),\\ \\min_{(u,v) \\in E} \\left[ D_{k-1}(u) + w(u,v) \\right]\\right)$

これは **Bellman の最適性原理**（最短経路の途中までの部分も、そこまでの最短経路になっている＝**最適部分構造**）にもとづく動的計画法です。
**負閉路（合計が負になる閉路）がなければ**、最短経路は同じノードを 2 度通らないので、辺の数は最大 V − 1 本です。
したがって $D_{V-1}$ が最短経路のコストです（V はノードの数）。

## 5.2 例：負の重みを含む人工のグラフ（Tiny の `negative`）

S→A：2、S→B：5、B→A：**−4**、A→G：2。S→B→A→G のコストは 5 − 4 + 2 = **3** です（S→A→G は 4）。

| 反復 k | D(S) | D(A) | D(B) | D(G) | 説明 |
| --- | --- | --- | --- | --- | --- |
| 0（初期） | 0 | ∞ | ∞ | ∞ | 始点だけ 0 |
| 1 | 0 | 2 | 5 | ∞ | 1 本の辺で行けるところ |
| 2 | 0 | **1** | 5 | 4 | A へは S→B→A（5 − 4）が安い。G へは S→A→G |
| 3 | 0 | 1 | 5 | **3** | G へは S→B→A→G |
| 4 | 0 | 1 | 5 | 3 | 変化なし → 収束（**これ以上の反復は不要＝早期終了**） |

この表は、**前の反復の値だけ**を使う「同期型」の更新（上の漸化式そのもの）です。

## 5.3 実際の Bellman–Ford 法（in-place の反復緩和）と早期終了

ふつうの Bellman–Ford 法は、1 つの距離の辞書を**その場で（in-place）**更新しながら、**すべての辺**について緩和を試すこと（全辺の走査）を最大 V − 1 回くり返します。
in-place では、同じ走査の中で、先に更新した値をすぐ次の辺で使うので、**1 回の走査で複数の辺の分だけ情報が伝わる**ことがあります。
そのため、in-place の第 k 回の走査の後の距離が「最大 k 本の辺の経路」だけに対応するとは限りません（もっと早く収束することがある）。
どれだけ早く収束するかは、**辺を処理する順番**によって変わります（Tiny の `chain` と `chain_reversed` で確かめる）。**最適なコストは順番によって変わりません。**

- **早期終了**：1 回の全辺の走査で 1 つも更新がなければ、それ以上は変化しないので終了してよい。
- **負閉路の検出**：V − 1 回の走査の後に、さらにもう 1 回、緩和できる辺があれば、**始点から到達できる負閉路**があります（最短経路は定まらない）。
  始点から到達できない（距離が ∞ の）ノードから出る辺は緩和しないので、**到達できない負閉路は検出しません**。
- 計算量：最悪 **O(V·E)**。Dijkstra 法（O((V + E) log V)）より遅いのがふつうですが、**負の重み**を扱え、負閉路を検出できます。

## 5.4 負閉路の扱い（この課題の仕様）

| 状況 | この課題の bellman_ford |
| --- | --- |
| 始点から到達できる負閉路がある | `(None, None, info)`、`info["negative_cycle"]` が True（**保守的な仕様**：目的地に影響しない負閉路でも、最短経路を報告しない） |
| 負閉路が始点から到達できない | 検出しない。ふつうに (dist, pred, info) を返す |
| 負閉路の影響を受けるノードだけを −∞ にする | **発展課題**（この課題の必須の仕様ではない） |

**実際の道路の時間・距離・リスクを負の値にすることはありません。** 負の重みの実験は、手法の適用範囲を理解するための**人工の実験**です。

| 関数 | 仕様 |
| --- | --- |
| `bellman_ford(graph, source, weight, early_stop=True, trace=None)` | `(dist, pred, info)` を返す（dist・pred の形は dijkstra と同じ）。`graph["edges"]` の辞書の順に全辺を走査し、`dist[u]` が inf でない辺だけ緩和する。最大 V − 1 回。`early_stop` が True なら、変化のなかった走査の後に終える。`trace` がリストなら、各走査の後の dist のコピーを追加する。`info = {"iterations": 走査の回数（変化のなかった最後の走査を含む。負閉路の確認の走査は含めない）, "relaxations": 距離を更新した回数, "negative_cycle": True/False}`。負閉路なら `(None, None, info)`。**負の重みは使ってよい**。source がないなら `KeyError`。graph を変えない |
""")
task(1, "D3-L1-6", "動的計画法・反復緩和・早期終了・負閉路の検出", '''
def bellman_ford(graph, source, weight, early_stop=True, trace=None):
    """(dist, pred, info) を返す。始点から到達できる負閉路があれば (None, None, info)"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "すべての辺を順に見て「dist[from] + 重み < dist[to] なら更新」を 1 回の走査とし、それを最大 V − 1 回くり返します。1 回の走査で 1 つも更新がなければ止めてよい（早期終了）。最後まで更新が続いたときだけ、もう 1 回だけ全辺を見て、まだ更新できる辺があれば負閉路です。",
    "`graph['edges'].items()`（辞書の順）、更新があったかの印（True / False）、`len(graph['nodes']) - 1`、`dict(dist)`（trace に入れるコピー）。",
    """
    source を確かめる → dist = すべて inf、pred = すべて None、dist[source] = 0、走査の回数 = 0、更新の回数 = 0、変化 = True
    → (V − 1) 回まで：走査の回数 + 1、変化 = False
        → すべての辺 (u → v) について：dist[u] が inf なら飛ばす → 新しい値 = dist[u] + 重み が dist[v] より小さければ
          dist[v]・pred[v]（辺ID）を更新、更新の回数 + 1、変化 = True
        → trace がリストなら dist のコピーを追加 → early_stop で変化がなければ終える
    → 変化が True のままなら、もう 1 回すべての辺を見て、dist[u] が inf でなく緩和できる辺があれば負閉路
    → info を作る → 負閉路なら (None, None, info)、なければ (dist, pred, info)
    """)
md(CHECK)
code("""
NEG = T["negative"]
print(NEG["note"])
check("Bellman–Ford：負の辺のある最短コスト（G は 3）", lambda: bellman_ford(NEG["graph"], "S", TIME)[0], (),
      {k: (math.inf if v is None else v) for k, v in NEG["expected"]["dist_from_S"].items()})
check("Bellman–Ford：経路 S→B→A→G", lambda: reconstruct_path(NEG["graph"], bellman_ford(NEG["graph"], "S", TIME)[1], "S", "G"), (), NEG["expected"]["path_S_G"])
check("Bellman–Ford：走査の回数・更新の回数・負閉路なし", lambda: bellman_ford(NEG["graph"], "S", TIME)[2], (),
      {"iterations": NEG["expected"]["iterations"], "relaxations": NEG["expected"]["relaxations"], "negative_cycle": False})
check("Bellman–Ford：trace（各走査の後の距離）", lambda: (lambda tr: (bellman_ford(NEG["graph"], "S", TIME, trace=tr), tr)[1])([]), (),
      [{k: (math.inf if v is None else v) for k, v in t.items()} for t in NEG["expected"]["trace"]])
NC = T["negcycle"]
print(NC["note"])
check("Bellman–Ford：始点から到達できる負閉路 → (None, None, negative_cycle=True)", bellman_ford, (NC["graph"], "S", TIME),
      predicate=lambda r: r[0] is None and r[1] is None and r[2]["negative_cycle"] is True)
check("Bellman–Ford：到達できない負閉路は検出しない（Q → T は 2）", bellman_ford, (NC["graph"], "Q", TIME),
      predicate=lambda r: r[2]["negative_cycle"] is False and r[0]["T"] == 2 and math.isinf(r[0]["X"]))
for name in ["chain", "chain_reversed"]:
    CH = T[name]
    check(f"Bellman–Ford：早期終了（{name}：走査 {CH['expected']['iterations']} 回）", lambda CH=CH: bellman_ford(CH["graph"], "P0", TIME)[2]["iterations"], (),
          CH["expected"]["iterations"])
    check(f"Bellman–Ford：早期終了なし（{name}：V − 1 = 9 回）・コストは同じ", lambda CH=CH: (lambda r: (r[2]["iterations"], r[0]["P9"]))(
          bellman_ford(CH["graph"], "P0", TIME, early_stop=False)), (), (9, 90.0))
check("Bellman–Ford：非負のグラフでは Dijkstra と同じ距離（並列辺 e09・到達できない G）", lambda: bellman_ford(B["graph"], "A", TIME)[0], (),
      {k: (math.inf if v is None else v) for k, v in B["expected"]["time_dist"].items()})
check("Bellman–Ford：pred は並列辺のうち速い e09", lambda: bellman_ford(B["graph"], "A", TIME)[1]["D"], (), "e09")
check("Bellman–Ford：同じコストの経路が 2 つ（どちらでも正しい）", lambda: reconstruct_path(H["graph"], bellman_ford(H["graph"], "S", TIME)[1], "S", "T"), (),
      predicate=lambda p: p in H["expected"]["optimal_paths_S_T"])
check("Bellman–Ford：source == target は 0・graph を変えない", bellman_ford, lambda: (B["graph"], "F", TIME), predicate=lambda r: r[0]["F"] == 0 and math.isinf(r[0]["A"]))
check_raises("Bellman–Ford：source がない → KeyError", bellman_ford, (B["graph"], "Z", TIME), KeyError)
""")
md(TEACHER)
code("""
def show_bellman_ford_trace():
    trace = []
    dist, pred, info = bellman_ford(NEG["graph"], "S", TIME, trace=trace)
    rows = [{"走査": k + 1, **{v: d[v] for v in sorted(d)}} for k, d in enumerate(trace)]
    disasterbench.print_table(rows)
    print("info:", info, "（in-place の走査。辺の処理の順は", list(NEG["graph"]["edges"]), "）")


run_if_implemented(show_bellman_ford_trace)
""")
md(f"""
{THINK}（必須）上の表（あなたの bellman_ford の各走査の後の距離）と、5.2 の同期型の表を比べ、違いがあれば理由を説明する。
Bellman–Ford 法のどの部分が動的計画法（部分問題・漸化式・表）に当たるか。なぜ Dijkstra 法は負の辺重みを一般には扱えないのか（この例で S→A を 2 に確定してしまうと何が起きるか）。
""")

# ======================================================================
# 第6章 4 手法の比較
# ======================================================================
md("""
# 第6章　4 手法の比較（必須の実験 1・2）

| 手法 | 考え方 | 重み | 負の重み | 求めるもの | 代表的な計算量 |
| --- | --- | --- | --- | --- | --- |
| BFS | FIFO のキューで近い順に訪問 | 使わない | — | 到達可能性・**最小ホップ数** | O(V + E) |
| Dijkstra 法 | **貪欲法**：暫定距離が最小のノードを確定 | 非負 | 扱えない（ValueError） | 単一始点のすべてのノードへの最小コスト | O((V + E) log V)（二分ヒープ） |
| A* | f = g + h の小さい順。h が許容的なら最適 | 非負 | 扱えない（ValueError） | **1 つの目的地**への最小コスト | 最悪は Dijkstra 法と同じ。h が良ければ取り出す数が減ることがある |
| Bellman–Ford 法 | **動的計画法**：全辺の反復緩和 | 負も可 | 扱える。到達できる負閉路を検出 | 単一始点のすべてのノードへの最小コスト | 最悪 O(V·E)。早期終了で減ることがある |

**計算の量の数え方**（教員提供の `disasterbench.run_search` が、あなたの関数を呼んで数える）：
- `expanded_nodes`：BFS のキューから取り出したノード、Dijkstra 法で確定したノード、A* で展開したノード（`graph["out"]` を見た回数）。Bellman–Ford 法では None。
- `edge_examinations`：出る辺を調べた回数（Bellman–Ford 法では、全辺の走査で見た辺の数の合計）。
- `relaxation_attempts`：重みを計算した回数（緩和の試行。BFS では None）、`iterations`：Bellman–Ford 法の全辺の走査の回数。
- 実行時間は、グラフの読み込み・作成・数えるための準備を**含めずに**、探索だけを測った中央値です。**到達できなかった試行を 0 秒・0 m にしません。**
- **単一始点・すべての目的地**を求める Dijkstra 法・Bellman–Ford 法と、**1 つの目的地**で止まる A* は、解いている問題が少し違います（比べるときに注意）。
""")
md(f"""
{EXPERIMENT}（必須）**実験 1：4 手法の基本比較**（RQ9） — Tiny のグラフで、4 つの手法が返す経路・ホップ数・コストを比べます。
- `basic`（重みがばらばら・並列辺・一方通行）、`hops`（最小ホップと最小コストが違う、同じコストの最短経路が 2 つ）、
  `negative`（負の重み。Dijkstra 法・A* は対象外）、`negcycle`（負閉路）。
""")
md(TEACHER)
code("""
def experiment1():
    cases = [("basic", "A", "F"), ("hops", "S", "T"), ("negative", "S", "G"), ("negcycle", "S", "T"), ("negcycle", "Q", "T")]
    rows = []
    for name, s, t in cases:
        g = T[name]["graph"]
        negative = any(TIME(e) < 0 for e in g["edges"].values())
        for alg in disasterbench.ALGORITHMS:
            if negative and alg in ("dijkstra", "a_star"):          # 非負の重みが前提の手法は使わない（誤った結果を実験の成果にしない）
                rows.append({"グラフ": name, "手法": alg, "状態": "対象外（非負の重みが前提）"})
                continue
            r = disasterbench.run_search(alg, g, s, t, TIME, FUNCS(), repeat=1)
            rows.append({"グラフ": name, "手法": alg, "状態": r["status"], "経路": r["path"], "ホップ数": r["hop_count"],
                         "時間の合計": r["total_travel_time"], "緩和の試行": r["relaxation_attempts"], "走査": r["iterations"]})
    disasterbench.print_table(rows, ["グラフ", "手法", "状態", "経路", "ホップ数", "時間の合計", "緩和の試行", "走査"])
    for name, s, t in [("basic", "A", "F"), ("hops", "S", "T")]:
        g = T[name]["graph"]
        costs = {alg: calculate_path_cost(g, disasterbench.run_search(alg, g, s, t, TIME, FUNCS(), repeat=1)["path"], TIME)
                 for alg in ("dijkstra", "a_star", "bellman_ford")}
        assert len({round(c, 9) for c in costs.values()}) == 1, costs          # 非負の重みでは最適コストが一致する
        print(f"{name}：Dijkstra・A*・Bellman–Ford の最適コストは一致（{costs['dijkstra']:g}）。BFS は最小ホップ数の経路")


run_if_implemented(experiment1)
""")
md(f"""
{THINK}（必須、RQ9）`hops` で、BFS と他の 3 手法の経路が違うのはなぜか。それは BFS の誤りか。同じコストの 2 つの経路のどちらが返るかは、何で決まるか。
`negative` で、Dijkstra 法・A* を対象外にしたのはなぜか（S→A を 2 で確定すると何が起きるか。A* は目的地を取り出した時点で止まるので、負の辺を調べないまま 4 を返すことがある）。`negcycle` で、出発地によって負閉路の検出の結果が違うのはなぜか。
""")
md(f"""
{EXPERIMENT}（必須）**実験 2：ネットワークの規模と計算性能**（RQ9） — 人工の道路網（碁盤目・ランダム）で、規模を変えて 4 手法を比べます（同じグラフ・同じ OD の組・seed 固定）。
- BFS・Dijkstra 法・A* は 25〜1,000 ノード。**Bellman–Ford 法は 50 ノード・500 辺以下だけ**（それより大きいグラフには `run_search` が ValueError を出す）。
- Bellman–Ford 法は、早期終了あり・なしも比べます。
""")
md(TEACHER)
code("""
def experiment2(sizes=(25, 50, 100, 250, 500, 1000), seeds=(0, 1), n_pairs=5):
    records = []
    for structure in ("grid", "random"):
        for n in sizes:
            for seed in seeds:
                g = disasterdata.make_scaling_graph(n, seed=seed, structure=structure)
                vmax = max(e["length_m"] / e["time_s"] for e in g["edges"].values())
                for s, t in disasterenv.sample_od_pairs(g, n_pairs, seed):
                    h = disasterbench.lower_bound_heuristic(g, t, vmax)
                    algs = [("bfs", True), ("dijkstra", True), ("a_star", True)]
                    if len(g["nodes"]) <= disasterbench.BF_MAX_NODES and len(g["edges"]) <= disasterbench.BF_MAX_EDGES:
                        algs += [("bellman_ford", True), ("bellman_ford", False)]
                    for alg, es in algs:
                        r = disasterbench.run_search(alg, g, s, t, TIME, FUNCS(), heuristic=h, repeat=3, time_limit_s=2.0, early_stop=es)
                        r.update(structure=structure, seed=seed, n=len(g["nodes"]), m=len(g["edges"]), label=alg if es else "bellman_ford（早期終了なし）")
                        records.append(r)
    for r in records:                                   # 非負の重みでは、重みつきの 3 手法の最適コストが一致する
        if r["algorithm"] != "bfs" and r["status"] == "ok":
            ref = next(x for x in records if x["algorithm"] == "dijkstra" and x["source"] == r["source"] and x["target"] == r["target"] and x["n"] == r["n"]
                       and x["structure"] == r["structure"] and x["seed"] == r["seed"])
            assert abs(r["objective_cost"] - ref["objective_cost"]) < 1e-6
    rows = []
    for structure in ("grid", "random"):
        for n in sorted({r["n"] for r in records if r["structure"] == structure}):
            for label in ("bfs", "dijkstra", "a_star", "bellman_ford", "bellman_ford（早期終了なし）"):
                rs = [r for r in records if r["structure"] == structure and r["n"] == n and r["label"] == label]
                if not rs:
                    continue
                ok = [r for r in rs if r["status"] != "time_limit_exceeded"]
                mean = lambda k: statistics.mean(r[k] for r in rs) if all(r[k] is not None for r in rs) else None   # noqa: E731
                rows.append({"構造": structure, "V": n, "E": rs[0]["m"], "手法": label, "試行": len(rs), "時間の上限超え": len(rs) - len(ok),
                             "実行時間の中央値 [ms]": statistics.median(r["runtime_s"] for r in ok) * 1000 if ok else None,
                             "展開": mean("expanded_nodes"), "辺の調査": mean("edge_examinations"), "緩和の試行": mean("relaxation_attempts"),
                             "走査": mean("iterations")})
    disasterbench.print_table(rows)
    series = {}
    for label in ("bfs", "dijkstra", "a_star", "bellman_ford", "bellman_ford（早期終了なし）"):
        pts = [(r["V"], r["実行時間の中央値 [ms]"]) for r in rows if r["構造"] == "grid" and r["手法"] == label and r["実行時間の中央値 [ms]"]]
        if pts:
            series[label.replace("（早期終了なし）", " (no early stop)")] = ([p[0] for p in pts], [p[1] for p in pts])
    disasterviz.plot_curves(series, xlabel=disasterviz.label("ノード数 V（碁盤目）", "nodes V (grid)"), ylabel=disasterviz.label("実行時間の中央値 [ms]", "median runtime [ms]"),
                            title=disasterviz.label("実験 2：規模と実行時間（Bellman–Ford は 50 ノードまで）", "Exp.2: size vs runtime"), logx=True, logy=True)
    series = {}
    for label in ("dijkstra", "a_star", "bellman_ford", "bellman_ford（早期終了なし）"):
        pts = [(r["E"], r["緩和の試行"]) for r in rows if r["手法"] == label and r["緩和の試行"]]
        if pts:
            pts.sort()
            series[label.replace("（早期終了なし）", " (no early stop)")] = ([p[0] for p in pts], [p[1] for p in pts])
    disasterviz.plot_curves(series, xlabel=disasterviz.label("辺の数 E", "edges E"), ylabel=disasterviz.label("緩和の試行（平均）", "relaxation attempts"),
                            title=disasterviz.label("実験 2：辺の数と緩和の試行", "Exp.2: edges vs relaxations"), logx=True, logy=True)
    return records


EXP2 = run_if_implemented(experiment2)
""")
md(f"""
{THINK}（必須、RQ9）ノード数・辺の数が増えると、各手法の実行時間・緩和の試行はどう増えたか（理論の計算量と比べる。**実行時間と理論の計算量は同じものではない**）。
A* はどのグラフで取り出すノードが少なくなったか、ならなかったか。Bellman–Ford 法の早期終了は、どのくらい走査を減らしたか。
50 ノードの結果から、8,000 ノードの道路網で Bellman–Ford 法を使うとどうなるかを見積もる（実際には実行しない）。
""")

# ======================================================================
# Stage 2・第7章 実道路
# ======================================================================
md("""
# Stage 2　国内の実道路ネットワークへの適用（第7章）

# 第7章　実データと、平常時の実道路の経路探索

| データ | 規模 | 区分 | 出典 |
| --- | --- | --- | --- |
| 東京都区部の主要道路（trunk・primary） | 約 8,000 ノード・約 11,000 辺（車両） | Real network | © OpenStreetMap contributors（ODbL） |
| **東京湾岸詳細道路ネットワーク**（Tokyo Waterfront Road Network）：江東区の東雲・豊洲・有明・辰巳、中央区の晴海・勝どき・月島・築地・銀座・新富町とその周辺の車道・歩行者専用道路 | 約 5,600 ノード・約 11,000 辺（車両）・約 17,000 辺（徒歩） | Real network | 同上 |
| 東京湾岸の橋（同じ橋の短い辺をまとめたもの）・地域の代表地点 | 橋 290・代表地点 10 | Real network（代表地点は駅の位置などから**教材の作成者が選んだ**研究用の地点） | OSM・国土数値情報 N02 |
| 東京湾岸の公園（**教育用の仮想的な避難先の候補**） | 約 260 か所 | Real network（**行政が指定する避難場所・避難所ではない**） | OSM |
| 東京都区部の鉄道 | 62 路線・約 790 駅 | Real network | 国土数値情報（鉄道データ）N02 2023 年度版（国土交通省、CC BY 4.0）を加工 |
| 大震災発生時の交通規制 | 4 つの規制（第一次・第二次） | Official regulatory（**構造化は教材の作成者**） | 警視庁ホームページをもとに作成 |
| Tiny・人工のグラフ、閉塞、ハザード、容量、需要、情報の遅れ | — | Synthetic | 教材の作成者 |

- 座標：緯度経度（度）と、東京駅付近を原点とする**局所的な平面座標 x_m・y_m [m]**（描画用の近似）。道路の長さは、形状点の間の Haversine 距離（大円距離）の合計です。**緯度経度の差をそのまま m として扱いません。**
- 所要時間：道路種別ごとの速度（例：trunk 30 km/h、primary 25 km/h、residential 15 km/h）と、徒歩 1.2 m/s の**仮定**から計算した推定値です（実測ではない。OSM の maxspeed は使っていない）。
- **徒歩のモデル**（2026-12-01 の改訂）：**車道と歩道は別の地物**です。OSM では幹線道路の歩道が別の線で描かれ、車道に foot=no（歩行者の通行禁止）が付くことが多いのですが、
  この教材の道路網は規模のため歩道の線を含めていません。そこで、**foot=no の車道を徒歩の辺として直接は使わず**、次の 2 種類の徒歩のネットワークを用意しました。

  | 徒歩のネットワーク | 内容 |
  | --- | --- |
  | **Strict Pedestrian Network**（`walk_model="strict"`） | foot=no の車道、歩行者の通行を確かめられない道路トンネル、access=no の道路を使わない。歩道の線がないので、**現実より遠回り・到達できないことがある** |
  | **Proxy Sidewalk Network**（`walk_model="proxy"`、東京湾岸の既定） | Strict に、**仮想歩道辺**（車道とは別の辺。`walk_kind="proxy_sidewalk"`、辺 ID `ps_…`）を加える。foot=no の車道の区間のうち、OSM の歩道の線が区間に沿って並行し（9 割以上）、layer・橋が一致し、両端の交差点の近くに歩道の線がある区間だけ。**道路トンネルには作らない** |

  仮想歩道辺は並行する歩道を近似する**教育用のモデル**で、近くに歩道の線があることは全区間を通れることを保証しません。
  **実際の歩道の存在・連続性・通行の可否を現地で確かめたモデルではありません。** Strict にも歩道データの欠落による制約があります。どちらも実際の災害時の避難経路の案内には使えません。
- **東京都区部の主要道路の徒歩は Strict だけ**です（歩道・生活道路の線がないので、徒歩の経路は大きく遠回り・到達できないことがあります）。徒歩の詳しい分析は東京湾岸で行います。
- 高速道路・首都高速道路は含めていません。取得した範囲の外を回る道は含まれません（**範囲の境界で道路を切った影響**があります）。
- 道路の交差は、OSM で同じノードを共有する場合だけ接続しています（橋・トンネル・高架の立体交差は、平面上で交わっていても接続しない）。右左折の禁止は表していません。
""")
md(TEACHER)
code("""
ROAD = disasterdata.load_tokyo_roads("drive")
print("主要道路（車両）:", disastergraph.graph_stats(ROAD))
print("取得日（UTC）:", ROAD["meta"]["retrieved_at_utc"], "／ OSM のデータの時点:", ROAD["meta"]["osm_base_timestamp"])
print("出典:", ROAD["meta"]["attribution"], "／", ROAD["meta"]["license"])
print("zone（環七・環八からの位置の近似）:", dict(collections.Counter(n["zone"] for n in ROAD["nodes"].values())))
WF = disasterdata.load_waterfront_roads("drive")
WF_WALK = disasterdata.load_waterfront_roads("walk", walk_model="proxy")          # 徒歩の既定：Proxy Sidewalk Network
WF_WALK_STRICT = disasterdata.load_waterfront_roads("walk", walk_model="strict")  # 比較用：Strict Pedestrian Network
WF_BRIDGES = disasterdata.load_waterfront_bridges()
PLACES = {p["place"]: p for p in disasterdata.load_waterfront_places()}
print("\\n東京湾岸（車両）:", disastergraph.graph_stats(WF))
print("東京湾岸（徒歩、Proxy）:", disastergraph.graph_stats(WF_WALK), "／ 仮想歩道辺", sum(e.get("walk_kind") == "proxy_sidewalk" for e in WF_WALK["edges"].values()))
print("東京湾岸（徒歩、Strict）:", disastergraph.graph_stats(WF_WALK_STRICT))
print("範囲:", WF["meta"]["area"], "／ 取得日（UTC）:", WF["meta"]["retrieved_at_utc"])
print("橋:", len(WF_BRIDGES), "（名前の例：", ", ".join(sorted({b["label"] for b in WF_BRIDGES if b["label"].endswith("大橋")})[:8]), "…）")
disasterbench.print_table([{"地点": p["place"], "区": p["ward"], "位置の出典": p["source"], "車両のノードまで [m]": p["drive_snap_m"]} for p in PLACES.values()])
disasterviz.plot_network(ROAD, title=disasterviz.label("東京都区部の主要道路（OpenStreetMap）", "Tokyo major roads (OSM)"))
# 最後の「;」は、図の下に戻り値（<Axes: …>）を表示しないための書き方です
disasterviz.plot_network(WF, layers={"bridge": {e for e, d in WF["edges"].items() if d["bridge"]}},
                         points={p: [PLACES[p]["drive_node"]] for p in PLACES},
                         title=disasterviz.label("東京湾岸詳細道路ネットワーク（OSM）と橋・代表地点", "Tokyo Waterfront Road Network"));
""")
md(f"""
{EXPERIMENT}（必須）**実験 3：実道路の平常時の経路探索**（RQ1・RQ9） — BFS・Dijkstra 法・A* を実道路で比べます（**Bellman–Ford 法は使わない**）。
1. 東京都区部の主要道路で、**距離の最短**と**推定時間の最短**、**最小ホップ**の経路、A* と Dijkstra 法の計算量を比べます。
2. 東京湾岸で、地域の間の移動（東雲〜豊洲、有明〜銀座 など）を、車両と徒歩で比べます。
一方通行を**無視した**経路（実際には通れない。違反を見つける比較のためだけ）との差も見ます。
""")
md(TEACHER)
code("""
WF_PAIRS = [("東雲", "豊洲"), ("東雲", "銀座"), ("豊洲", "勝どき"), ("豊洲", "築地"), ("有明", "銀座"), ("晴海", "築地"),
            ("辰巳", "豊洲"), ("月島", "銀座"), ("銀座", "新富町"), ("勝どき", "月島")]
VMAX_DRIVE = max(disasterdata.SPEED_KMH.values()) / 3.6          # 速度の仮定の最高値 [m/s]（A* のヒューリスティックの下界に使う）


def wf_nodes(mode):
    key = "walk_node" if mode == "walk" else "drive_node"
    return [(a, b, PLACES[a][key], PLACES[b][key]) for a, b in WF_PAIRS]


def experiment3(n_pairs=15, seed=2):
    rows = []
    illegal = disasterbench.ignore_oneway(ROAD)
    for s, t in disasterenv.sample_od_pairs(ROAD, n_pairs, seed, min_dist_m=5000):
        h = disasterbench.lower_bound_heuristic(ROAD, t, VMAX_DRIVE)
        rt = {alg: disasterbench.run_search(alg, ROAD, s, t, TIME, FUNCS(), heuristic=h, repeat=1) for alg in ("bfs", "dijkstra", "a_star")}
        rl = disasterbench.run_search("dijkstra", ROAD, s, t, LENGTH, FUNCS(), repeat=1)
        if rt["dijkstra"]["status"] != "ok":
            rows.append({"到達": False})
            continue
        assert abs(rt["dijkstra"]["objective_cost"] - rt["a_star"]["objective_cost"]) < 1e-6
        for r in rt.values():
            assert not disastergraph.path_problems(ROAD, r["path"], s, t)
        di, _ = dijkstra(illegal, s, LENGTH)
        rows.append({"到達": True, "時間の最短 [分]": rt["dijkstra"]["total_travel_time"] / 60, "その経路の長さ [km]": rt["dijkstra"]["total_distance"] / 1000,
                     "距離の最短 [km]": rl["total_distance"] / 1000, "その経路の時間 [分]": rl["total_travel_time"] / 60,
                     "最小ホップの経路の時間 [分]": rt["bfs"]["total_travel_time"] / 60, "ホップ（BFS / Dijkstra）": f"{rt['bfs']['hop_count']} / {rt['dijkstra']['hop_count']}",
                     "展開（Dijkstra / A*）": f"{rt['dijkstra']['expanded_nodes']} / {rt['a_star']['expanded_nodes']}",
                     "一方通行を無視 [km]（違反あり）": di[t] / 1000, "時間と距離の最短が同じ": rt["dijkstra"]["path"] == rl["path"], "_r": rt})
    done = [r for r in rows if r["到達"]]
    print(f"■ 東京都区部の主要道路：OD の組 {len(rows)}、到達 {len(done)}（Dijkstra と A* の最適コストはすべて一致）")
    disasterbench.print_table(done[:8], [k for k in done[0] if k != "_r"])
    print(f"時間の最短と距離の最短が同じ経路だった組：{sum(r['時間と距離の最短が同じ'] for r in done)} / {len(done)}")
    disasterbench.print_table(disasterbench.summarize([x for r in done for x in r["_r"].values()]),
                              ["algorithm", "trials", "reach_rate", "mean_hops", "mean_time_s", "median_runtime_ms", "mean_expanded_nodes", "mean_edge_examinations"])
    print("\\n■ 東京湾岸：地域の間の移動（車両・徒歩）")
    out, show = [], None
    for mode, g, vmax in [("car", WF, VMAX_DRIVE), ("walk", WF_WALK, disasterdata.WALK_MPS)]:
        for a, b, s, t in wf_nodes(mode):
            h = disasterbench.lower_bound_heuristic(g, t, vmax)
            rs = {alg: disasterbench.run_search(alg, g, s, t, TIME, FUNCS(), heuristic=h, repeat=1) for alg in ("bfs", "dijkstra", "a_star")}
            assert abs(rs["dijkstra"]["objective_cost"] - rs["a_star"]["objective_cost"]) < 1e-6
            bridges = sorted({g["edges"][e].get("bridge_id") for e in rs["dijkstra"]["path"] if g["edges"][e]["bridge"]} - {"", None})
            out.append({"移動": f"{a}→{b}", "手段": mode, "時間 [分]": rs["dijkstra"]["total_travel_time"] / 60, "距離 [km]": rs["dijkstra"]["total_distance"] / 1000,
                        "ホップ（BFS / Dijkstra）": f"{rs['bfs']['hop_count']} / {rs['dijkstra']['hop_count']}",
                        "展開（BFS / Dijkstra / A*）": f"{rs['bfs']['expanded_nodes']} / {rs['dijkstra']['expanded_nodes']} / {rs['a_star']['expanded_nodes']}",
                        "渡る橋の数": len(bridges)})
            if (a, b) == ("有明", "銀座") and mode == "car":
                show = (s, t, {alg: rs[alg]["path"] for alg in rs})
    disasterbench.print_table(out)
    s, t, paths = show
    disasterviz.plot_network(WF, paths=paths, points={"有明": [s], "銀座": [t]},
                             title=disasterviz.label("実験 3：有明→銀座（車両）の 3 手法の経路", "Exp.3: Ariake to Ginza (BFS / Dijkstra / A*)"))


run_if_implemented(experiment3)
""")
md(f"""
{THINK}（必須、RQ1・RQ9）距離の最短と時間の最短が違うのはなぜか（道路種別ごとの速度の仮定）。BFS の経路（辺の数の最小）の時間が長くなるのはなぜか。
A* の展開したノードが Dijkstra 法より少ないのはなぜか（ヒューリスティックの下界と目的地の方向）。推定時間を実測の時間と呼べないのはなぜか。
一方通行を無視すると距離はどれだけ短く見えるか。その経路を「推奨」してはいけない理由は何か。
""")

# ======================================================================
# Stage 3・第8章 道路閉塞
# ======================================================================
md("""
# Stage 3　災害時の道路閉塞・交通規制・再計画（第8〜13章）

# 第8章　道路閉塞とグラフの更新（Level 2：必須）

**物理的な閉塞**（建物の倒壊・橋の損傷など）は、**すべての移動手段**が通れなくなります（緊急自動車でも通れない）。
元のグラフは平常時の状態として残し、**閉塞を反映した新しいグラフ**を作ります（元のグラフを変えない）。
閉塞の後に、到達できなくなったノードを消したり、最大の連結成分だけを残したりはしません（到達できないことも結果です）。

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
check("閉塞：代替経路がない（e05・e06・e09）→ D へは到達できない（BFS）",
      lambda: bfs(apply_road_closures(B["graph"], ["e05", "e06", "e09"]), "A")[0]["D"], (), math.inf)
check("閉塞：Bellman–Ford 法でも閉塞した辺を使わない（60 秒）",
      lambda: bellman_ford(apply_road_closures(B["graph"], ["e09"]), "A", TIME)[0]["F"], (), B["expected"]["closed_e09_time_A_F"])
check("閉塞：元のグラフを変えない・ノードは残る", apply_road_closures, lambda: (B["graph"], ["e01"]),
      predicate=lambda g: "e01" not in g["edges"] and "A" in g["nodes"] and len(g["edges"]) == 10)
check("閉塞：空の集合 → 同じ辺（復旧した状態）", lambda: sorted(apply_road_closures(B["graph"], [])["edges"]), (), sorted(B["graph"]["edges"]))
check_raises("閉塞：存在しない辺 → ValueError", apply_road_closures, (B["graph"], ["zzz"]), ValueError)
""")
md(f"""
{EXPERIMENT}（必須）**実験 4：道路閉塞による経路の変化**（RQ1・RQ10） — 主要道路網で、同じ **200 本**の閉塞（両方向）を 4 種類の置き方で与え、
同じ OD の組・同じ seed で比べます。Dijkstra 法と A* の最適コストが一致することも確かめます。**閉塞はすべて教育用の Synthetic なシナリオ**です（実際の被害の記録ではない）。
""")
md(TEACHER)
code("""
def experiment4(n_pairs=20, n_closed=200, seeds=(0, 1)):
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
            reach, ratios, changes, secs, astar_ok = 0, [], [], [], 0
            for s, t in pairs:
                sec, _, (d, p) = disasterbench.timed(dijkstra, g, s, TIME, repeat=1)
                secs.append(sec)
                path = reconstruct_path(g, p, s, t)
                assert path is None or not set(path) & closed
                pa, ca, _ = a_star(g, s, t, TIME, disasterbench.lower_bound_heuristic(g, t, VMAX_DRIVE))
                astar_ok += (ca == d[t]) or abs(ca - d[t]) < 1e-6
                if path is not None:
                    reach += 1
                    ratios.append(d[t] / base[(s, t)][0])
                    changes.append(disasterbench.path_change(base[(s, t)][1], path))
            rows.append({"閉塞": name, "seed": sd, "閉塞した辺": len(closed), "到達率": reach / len(pairs),
                         "時間の比（到達した組）": statistics.mean(ratios) if ratios else None,
                         "経路の変化（Jaccard 距離）": statistics.mean(changes) if changes else None, "Dijkstra [ms]": statistics.median(secs) * 1000,
                         "A* のコストが一致": f"{astar_ok}/{len(pairs)}"})
            if name.startswith("すべての橋"):
                break
    disasterbench.print_table(rows)
    closed = disasterenv.regional_closures(ROAD, (3000, 2000), 4000, n_closed, 0)
    disasterviz.plot_network(ROAD, layers={"closed": closed},
                             title=disasterviz.label("実験 4：地域に集中した閉塞（Synthetic）", "Exp.4: regional closures (synthetic)"))


run_if_implemented(experiment4)
""")
md(f"""
{THINK}（必須、RQ1）同じ本数の閉塞でも、置き方によって到達率・時間の増え方が違ったのはなぜか。「すべての橋」の閉塞の影響が大きい（または小さい）理由を、道路網の形（川・橋）から説明する。
到達できなかった組を除いて時間の平均だけを見ると、何を見落とすか。
""")

# ======================================================================
# 第9章 交通規制
# ======================================================================
md("""
# 第9章　大震災発生時の交通規制（Level 2：必須）

警視庁は、東京都内で**震度 6 弱以上**の地震が発生した場合、次の交通規制を行うと公表しています（出典：警視庁ホームページ。教材の作成者が要約・構造化）。

| 段階 | 規制 | 教材での表し方 |
| --- | --- | --- |
| 第一次 | **環状七号線から内側（都心方向）へ流入する車両の通行禁止** | 環七の外側（環七の上を含む）から内側へ入る辺を、一般車両（car）に**禁止**。**環七に沿った移動と、外へ出る移動は禁止しない**（環七全体を閉鎖しない） |
| 第一次 | **環状八号線から都心方向へ流入する車両の通行抑制** | 「抑制」は禁止ではない。一般車両が流入する辺に **600 秒の遅れ**を加える近似（**数値は教育用の仮定**） |
| 第一次 | **緊急自動車専用路**（国道 4・17・20・246 号、目白通り・新目白通り、外堀通り、高速道路・首都高速道路等）：緊急自動車・道路点検車以外は通れない | 一般車両と災害応急対策車両に禁止（緊急自動車は通れる）。**区間は公式ページに記載がないため、環七より内側の区間だけに適用する仮定**。高速道路は道路網に含めていない |
| 第二次 | **緊急交通路**（被害状況に応じて指定。緊急自動車専用路も緊急交通路になる）：災害応急対策に従事する車両（緊急自動車・標章を掲示した車両等）以外は通れない | 一般車両に禁止。**どの路線が指定されるかはシナリオ**（既定は国道 1・15・357 号と、第一次の緊急自動車専用路） |

- **物理的な閉塞**（第8章）と**法的な規制**（この章）は別のものです。閉塞した道路は、緊急自動車でも通れません。規制は、移動手段・車両の区分によって違います。
- 複数の規制が重なる辺は、**すべての規制で通れる**ときだけ通れます（どれか 1 つで禁止なら通れない）。
- 規制は**移動手段ごと**：`car`（一般車両）、`emergency`（緊急自動車）、`disaster_response`（災害応急対策車両）、`walk`（車両の規制の対象外として扱う）。
- 交差点での右左折の禁止・警察官の現場の指示・規制の変更は表していません。**公式の規制図と完全に一致する実用の規制ネットワークではありません**（対応づけの信頼度は medium〜low）。
- 東京湾岸の道路網には、環七・環八の規制を**機械的に当てはめません**（第13章では、教育用の**仮想の**規制を使う）。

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
check("規制：BFS・A* も同じ規制済みのグラフを使う（一般車両は I2 へ行けない）",
      lambda: (bfs(apply_traffic_restrictions(RG["graph"], RG["rules"], "car"), "O1")[0]["I2"],
               a_star(apply_traffic_restrictions(RG["graph"], RG["rules"], "car"), "O1", "I2", TIME, lambda n: 0.0)[1]), (), (math.inf, math.inf))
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
P1 = {r["regulation_id"]: r for r in disasterrules.map_rules(ROAD, "phase1")}
# 最後の「;」は、図の下に戻り値（<Axes: …>）を表示しないための書き方です
disasterviz.plot_network(ROAD, layers={"restricted": P1["P1-RING7-INFLOW"]["edge_ids"], "delayed": P1["P1-RING8-SUPPRESS"]["edge_ids"],
                                       "emergency_road": P1["P1-EMERGENCY-ONLY"]["edge_ids"]},
                         title=disasterviz.label("第一次交通規制の対応づけ（構造化ルール表から。公式の規制図ではない）", "Phase-1 regulation mapping"));
""")

# ======================================================================
# 第10章 Tokyo Earthquake Challenge
# ======================================================================
md("""
# 第10章　Tokyo Earthquake Challenge（必須）

東京都区部の**実在の主要道路**に、**Synthetic な閉塞**と、**公式の交通規制をモデル化した規則**を重ねます（Hybrid）。
移動手段ごとに、環七の外側から都心の目的地（**架空の**活動拠点。実在の施設ではない）へ到達できるかを比べます。
すべての手法に**同じ規制済みのグラフ**を与えます（**手法の違い**と、**車両の区分・規制の違い**を混同しない）。

| 状態 | 閉塞（Synthetic） | 規制 |
| --- | --- | --- |
| 平常時 | なし | なし |
| 閉塞のみ | 地域に集中した 100 本（半径 6 km）＋ 橋の 8 本に 1 本 | なし |
| 第一次規制 | なし | 第一次（環七の流入禁止・環八の流入抑制・緊急自動車専用路） |
| 閉塞 ＋ 第一次規制 | あり | 第一次 |
| 第二次規制（一部） | あり | 第二次（国道 1・15・357 号と緊急自動車専用路を緊急交通路とする**想定**） |
| 部分的な復旧 | 閉塞の半分を復旧 | 第二次 |

この実験は**車両**（一般車両・緊急自動車・災害応急対策車両）の比較です。**規制を無視した経路は推奨しません**（違反の確認にだけ使う）。
**徒歩は比べません**：主要道路網には歩道・生活道路の線がなく、foot=no の車道を歩けない Strict の徒歩のグラフでは、平常時でも外側 → 都心の 12 組のうち 2 組しか到達できませんでした
（2026-12-01 の監査）。これは**モデルの制約を示す例**で、東京都区部の実際の徒歩の到達率ではありません。徒歩の詳しい分析は、東京湾岸（第13章）で行います。
""")
md(f"""
{EXPERIMENT}（必須）**実験 5：Tokyo Earthquake Challenge**（RQ1・RQ2・RQ10） — (1) 外側 → 都心の到達率・時間、(2) **出発地と目的地の位置（環七の内側・外側）**による違い、
(3) Dijkstra 法・A*・BFS が同じ規制済みのグラフで矛盾しない（到達できる・できないが一致し、Dijkstra と A* のコストが一致する）ことを確かめます。
""")
md(TEACHER)
code("""
def tec_states(seed=9):
    closed = disasterenv.regional_closures(ROAD, (3000, 2000), 6000, 100, seed) | set(sorted(disasterenv.bridge_closures(ROAD))[::8])
    recovered = set(sorted(closed)[::2])
    return closed, [("平常時", set(), "normal"), ("閉塞のみ", closed, "normal"), ("第一次規制", set(), "phase1"),
                    ("閉塞＋第一次", closed, "phase1"), ("第二次（一部）", closed, "phase2"), ("部分的な復旧", closed - recovered, "phase2")]


def tec_graph(base, cl, rules, mode):
    cl_mode = set(cl) & set(base["edges"])
    g = apply_traffic_restrictions(apply_road_closures(base, cl_mode), rules, mode)
    forbidden = set().union(cl_mode, *[set(r["edge_ids"]) for r in rules if r["type"] == "prohibit" and mode in r["affected_modes"]])
    return g, forbidden


def experiment5(n_pairs=12, seed=9):
    outside = sorted(n for n, d in ROAD["nodes"].items() if d["zone"] in ("between7_8", "outside8"))
    targets = sorted(n for n, d in ROAD["nodes"].items() if d["zone"] == "inside7" and d["y_m"] ** 2 + d["x_m"] ** 2 < 3000 ** 2)
    rng = __import__("random").Random(seed)
    pairs = [(rng.choice(outside), rng.choice(targets)) for _ in range(n_pairs)]
    closed, states = tec_states(seed)
    rows, consistency = [], [0, 0]
    for name, cl, scenario in states:
        rules = disasterrules.map_rules(ROAD, scenario)
        row = {"状態": name}
        for mode in ["car", "emergency", "disaster_response"]:
            g, forbidden = tec_graph(ROAD, cl, rules, mode)
            times, viol = [], 0
            for k, (s, t) in enumerate(pairs):
                d, p = dijkstra(g, s, TIME)
                path = reconstruct_path(g, p, s, t)
                viol += disasterenv.check_violations(g, path, forbidden)
                if path is not None:
                    times.append(d[t] / 60)
                if k < 2:                                     # 手法の間の矛盾がないこと（同じ規制済みのグラフ）
                    vmax = VMAX_DRIVE
                    pa, ca, _ = a_star(g, s, t, TIME, disasterbench.lower_bound_heuristic(g, t, vmax))
                    hb = bfs(g, s)[0][t]
                    consistency[0] += 1
                    consistency[1] += (math.isinf(d[t]) == math.isinf(ca) == math.isinf(hb)) and (math.isinf(d[t]) or abs(ca - d[t]) < 1e-6)
                    assert disasterenv.check_violations(g, pa, forbidden) == 0
            row[f"{mode} 到達率"] = len(times) / len(pairs)
            row[f"{mode} 中央値 [分]"] = statistics.median(times) if times else None
            assert viol == 0, (name, mode)
        rows.append(row)
    print(f"■ 外側 → 都心（{n_pairs} 組）")
    disasterbench.print_table(rows, ["状態"] + [f"{m} 到達率" for m in ["car", "emergency", "disaster_response"]])
    disasterbench.print_table(rows, ["状態"] + [f"{m} 中央値 [分]" for m in ["car", "emergency", "disaster_response"]])
    print("徒歩はこの実験では比べない（主要道路網の徒歩は Strict だけで、歩道の線がないため。第13章で東京湾岸の徒歩を調べる）")
    print(f"規制・閉塞した辺を通った経路の数：0。手法の間の矛盾なし：{consistency[1]} / {consistency[0]}（Dijkstra・A*・BFS の到達の可否、Dijkstra と A* のコスト）")
    print("\\n■ 出発地・目的地の位置（環七の内側・外側）による違い（各 6 組、一般車両・緊急自動車・災害応急対策車両）")
    inside = sorted(n for n, d in ROAD["nodes"].items() if d["zone"] == "inside7")
    outer = sorted(n for n, d in ROAD["nodes"].items() if d["zone"] in ("between7_8", "outside8"))
    cats = {"内側→内側": (inside, inside), "外側→外側": (outer, outer), "内側→外側": (inside, outer), "外側→内側": (outer, inside)}
    out = []
    for cat, (A, Bn) in cats.items():
        rng = __import__("random").Random(f"cat-{cat}")
        cps = [(rng.choice(A), rng.choice(Bn)) for _ in range(6)]
        for name, cl, scenario in states[:4]:
            rules = disasterrules.map_rules(ROAD, scenario)
            row = {"組": cat, "状態": name}
            for mode in ["car", "emergency", "disaster_response"]:
                g, _ = tec_graph(ROAD, cl, rules, mode)
                row[mode] = sum(math.isfinite(dijkstra(g, s, TIME)[0][t]) for s, t in cps) / len(cps)
            out.append(row)
    disasterbench.print_table(out)
    rules = disasterrules.map_rules(ROAD, "phase1")
    by_id = {r["regulation_id"]: r for r in rules}
    s, t = pairs[0]
    paths = {}
    for mode in ["car", "emergency"]:
        g = apply_traffic_restrictions(apply_road_closures(ROAD, closed), rules, mode)
        paths[mode] = reconstruct_path(g, dijkstra(g, s, TIME)[1], s, t)
    disasterviz.plot_network(ROAD, layers={"closed": closed, "restricted": by_id["P1-RING7-INFLOW"]["edge_ids"], "emergency_road": by_id["P1-EMERGENCY-ONLY"]["edge_ids"]},
                             paths=paths, points={"origin": [s], "destination": [t]},
                             title=disasterviz.label("Tokyo Earthquake Challenge：閉塞＋第一次規制（Hybrid）", "Tokyo Earthquake Challenge (hybrid)"))


run_if_implemented(experiment5)
""")
md(f"""
{THINK}（必須、RQ1・RQ2・RQ10）移動手段ごとに到達率はどう違ったか。一般車両が都心へ到達できないのは「閉塞」と「規制」のどちらによるものか、状態の比較と、
出発地・目的地の位置（内側→内側、外側→内側 など）の比較から説明する（**到達率 0 は、OD の組の作り方・道路網の簡略化・規制の実装のどれによるものか**）。
この結果を、実際の災害時に「この経路なら通れる」という情報として使ってはいけない理由を、データの区分（Real・Official・Synthetic）と対応づけの仮定から説明する。
""")

# ======================================================================
# 第11章 リスク・目的地
# ======================================================================
md("""
# 第11章　リスク調整つき経路探索と目的地の選択（Level 2：必須）

**リスク調整つきコスト**（通れる辺について）：

$$\\text{cost} = \\text{time\\_s} + \\text{risk\\_weight} \\times \\text{risk}$$

- `time_s` [s]：推定の所要時間。`risk`：辺のリスクスコア（**単位なし。確率ではない**。Synthetic なハザードの強さ × 長さ ÷ 100。長さに比例するので、道路を短い辺に分けても合計はほぼ変わらない）。
- `risk_weight` [s / リスクスコア 1]：リスクスコア 1 を、何秒の遠回りと同じとみなすか。0 なら時間だけ。**負にしない**（コストを非負に保つ）。
- 閉塞・通行禁止は、**コストではなく、辺を除くこと**（hard constraint）で表します（第8・9章）。
- コストは非負なので、Dijkstra 法・A*（h = 直線距離 ÷ 最高速度 は cost の下界のまま）で同じ最適コストになります。

| 関数 | 仕様 |
| --- | --- |
| `calculate_risk_adjusted_cost(edge, risk_weight)` | `edge["time_s"] + risk_weight × edge["risk"]`。risk_weight が負なら `ValueError` |
| `find_best_destination(graph, source, candidates, weight)` | 候補のうち、source から**到達でき**、コストが最小の目的地を選び、`(目的地, コスト, 経路の辺ID のリスト)` を返す。同じコストなら ID の小さい方。到達できる候補がなければ `(None, math.inf, None)`。グラフにない候補は到達できないものとして扱う。1 回の Dijkstra 法（単一始点）で全部の候補を比べる |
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
check("リスク：A*・Bellman–Ford 法でも同じ最適コスト（w = 10）",
      lambda: (a_star(B["graph"], "A", "F", lambda e: calculate_risk_adjusted_cost(e, 10.0), lambda n: 0.0)[1],
               bellman_ford(B["graph"], "A", lambda e: calculate_risk_adjusted_cost(e, 10.0))[0]["F"]), (),
      (B["expected"]["risk10_cost_A_F"], B["expected"]["risk10_cost_A_F"]))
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
{EXPERIMENT}（必須）**実験 6：リスクと移動時間のトレードオフ**（RQ3） — 東京湾岸の道路（徒歩）で、risk_weight を変え、
同じ OD の組で経路の時間とリスクを比べます（risk_weight = 0・10・40・160・640 [s]）。Dijkstra 法と A* の最適コストが一致することも確かめます。
**リスクは Synthetic なハザード**で、実在の地域の危険度・被災の確率ではありません。
""")
md(TEACHER)
code("""
def experiment6(weights=(0.0, 10.0, 40.0, 160.0, 640.0)):
    pairs = [(PLACES[a]["walk_node"], PLACES[b]["walk_node"]) for a, b in WF_PAIRS]
    rows, scatter, show, mismatch = [], {}, {}, 0
    for w in weights:
        cost_fn = lambda e, w=w: calculate_risk_adjusted_cost(e, w)          # noqa: E731
        times, risks, costs, lengths, secs = [], [], [], [], []
        for k, (s, t) in enumerate(pairs):
            sec, _, (dist, pred) = disasterbench.timed(dijkstra, WF_WALK, s, cost_fn, repeat=1)
            path = reconstruct_path(WF_WALK, pred, s, t)
            if path is None:
                continue
            _, ca, _ = a_star(WF_WALK, s, t, cost_fn, disasterbench.lower_bound_heuristic(WF_WALK, t, disasterdata.WALK_MPS))
            mismatch += abs(ca - dist[t]) > 1e-6
            secs.append(sec)
            times.append(calculate_path_cost(WF_WALK, path, TIME) / 60)
            risks.append(calculate_path_cost(WF_WALK, path, lambda e: e["risk"]))
            lengths.append(calculate_path_cost(WF_WALK, path, LENGTH) / 1000)
            costs.append(dist[t] / 60)
            if k == 4:
                show[f"w={w:g}"] = path
        rows.append({"risk_weight [s]": w, "到達した組": f"{len(times)}/{len(pairs)}", "時間の平均 [分]": statistics.mean(times), "距離の平均 [km]": statistics.mean(lengths),
                     "リスクの平均": statistics.mean(risks), "コストの平均 [分相当]": statistics.mean(costs), "Dijkstra [ms]": statistics.median(secs) * 1000})
        scatter[f"w={w:g}"] = list(zip(times, risks))
    disasterbench.print_table(rows)
    print(f"Dijkstra 法と A* の最適コストの不一致：{mismatch}（0 のはず）")
    disasterviz.plot_scatter(scatter, xlabel=disasterviz.label("推定時間 [分]", "time [min]"), ylabel=disasterviz.label("リスクスコア", "risk score"),
                             title=disasterviz.label("実験 6：時間とリスク（Synthetic なハザード）", "Exp.6: time vs risk (synthetic hazard)"))
    disasterviz.plot_curves({"cost": ([r["risk_weight [s]"] for r in rows], [r["コストの平均 [分相当]"] for r in rows]),
                             "time": ([r["risk_weight [s]"] for r in rows], [r["時間の平均 [分]"] for r in rows])},
                            xlabel="risk_weight [s]", ylabel=disasterviz.label("分（相当）", "minutes"),
                            title=disasterviz.label("重みとコスト・時間", "weight vs cost and time"))
    s, t = pairs[4]
    disasterviz.plot_network(WF_WALK, paths=show, points={"origin": [s], "destination": [t]},
                             title=disasterviz.label("重みによる経路の変化（有明→銀座、徒歩）", "routes by risk weight (Ariake to Ginza, walk)"))


run_if_implemented(experiment6)
""")
md(f"""
{THINK}（必須、RQ3）risk_weight を大きくすると、時間とリスクはどう変わったか。risk_weight の単位（秒）から、「リスクスコア 1 を何秒と同じとみなすか」を説明する。
この結果から「高リスクの経路が実際に危険である」と言えないのはなぜか（リスクが Synthetic であること、確率ではないこと、リスクが辺の長さに比例すること）。
""")

# ======================================================================
# 第12章 動的再計画
# ======================================================================
md("""
# 第12章　動的な再計画（Level 2：必須）

災害の情報は、**起きた時刻（event_time）**と、**計画に届いた時刻（known_time）**が違います。移動を始めた後に情報が届いたら、**今いる場所から**計画し直します。

```text
イベント：{"event_id", "event_time", "known_time", "type": "close" | "reopen", "edge_id"}
状態    ：{"node": 今いるノード, "time": 今の時刻 [s]}
planner ：planner(graph, source, target, weight) → 経路（辺ID のリスト）または None（BFS・Dijkstra 法・A* を選んで比べるため）
```

| 関数 | 仕様 |
| --- | --- |
| `replan_route(graph, state, destination, events, weight, planner=None)` | **state["time"] までに届いた**（known_time ≤ time）イベントだけを known_time の順に反映して閉塞の集合を作り（close で加え、reopen で除く。graph にない辺は無視）、その閉塞を反映したグラフで、**state["node"] から** destination への経路（辺ID のリスト）を返す。planner が None なら dijkstra と reconstruct_path、そうでなければ `planner(閉塞を反映したグラフ, state["node"], destination, weight)` を使う。経路がなければ `None`。**未来の情報（known_time > time）を使わない**。graph・events を変えない |
| `evaluate_routing_strategy(trips)` | シミュレーションの結果のリスト → `{"n", "reached", "reach_rate", "mean_time_s_reached", "mean_traveled_m", "total_wait_s", "total_replans", "total_violations"}`。**到達できなかった試行を n から除かない**（reach_rate の分母は全試行）。mean_time_s_reached は到達した試行だけの平均（なければ None）、mean_traveled_m は全試行の平均 |

移動のシミュレーション（`disasterenv.simulate_trip`、教員提供）は、あなたの `replan_route` を使います。
- 移動した時間・距離は再計画でリセットしません。辺に入る直前に、その辺が**実際に**閉塞していれば（まだ情報が届いていなくても）、そこで閉塞を知って再計画します（閉塞した道路を通り抜けるモデルにはしない）。
- 戦略：`fixed`（平常時の計画を使い続け、閉塞に当たったら止まる＝失敗）、`replan`（情報が届くたびに再計画）、
  `oracle`（**未来の閉塞をすべて知っている**計画。実際には使えない。比較の上限の目安）。
- **探索の計算時間は、シミュレーションの中の移動時間に足しません**（移動時間と計算時間は別々に報告する）。
- 時間とともに通れる道が変わる問題を厳密に解く「時間依存の最短経路」ではなく、**状態が変わるたびに探索をやり直す**近似です。
  再計画には BFS・Dijkstra 法・A* を使います（**Bellman–Ford 法は使わない**。前回の距離をそのまま使い回すだけでは、道路の閉塞・コストの増加に正しく対応できない場合がある）。
""")
task(2, "D3-L2-5", "時刻による情報の選別・状態からの再探索・探索の関数を引数で受け取る", '''
def replan_route(graph, state, destination, events, weight, planner=None):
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
    "再計画は「今わかっている閉塞を反映したグラフ」で「今いる場所から」探索をやり直すことです。届いていない情報は、まだ知らないので使えません。planner があれば、探索の部分だけをそれに任せます。",
    "`sorted(events, key=lambda e: (e['known_time'], e['event_id']))`、`set.add`・`discard`、`apply_road_closures`、`statistics.mean`。",
    """
    replan_route：閉塞 = 空の集合 → known_time の順に各イベント：known_time > 今の時刻なら飛ばす → close なら加える、reopen なら除く
                  → グラフにある辺だけにして apply_road_closures → planner があれば planner(新しいグラフ, 今いるノード, 目的地, weight) を返す
                  → なければ今いるノードから dijkstra → reconstruct_path で目的地まで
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
check("再計画：planner を使う（BFS の planner なら辺の数の最小。時刻 12 の M から）",
      lambda: replan_route(DY["graph"], {"node": "M", "time": 12.0}, "T", DY["events"], TIME,
                           planner=lambda g, s, t, w: reconstruct_path(g, bfs(g, s)[1], s, t)), (), ["d5", "d4"])
check("再計画：planner があれば、探索はそれに任せる（決まった値を返す仮の planner）",
      lambda: replan_route(DY["graph"], {"node": "S", "time": 0.0}, "T", DY["events"], TIME, planner=lambda g, s, t, w: ["planner の結果"]), (), ["planner の結果"])
check("再計画：planner には閉塞を反映したグラフを渡す（時刻 40 の U：d2・d4 が閉塞 → None）",
      lambda: replan_route(DY["graph"], {"node": "U", "time": 40.0}, "T", DY["events"], TIME,
                           planner=lambda g, s, t, w: a_star(g, s, t, w, lambda n: 0.0)[0]), (), None)
TR = [{"reached": True, "time_s": 100.0, "traveled_m": 1000.0, "wait_s": 0.0, "replans": 1, "violations": 0},
      {"reached": False, "time_s": 50.0, "traveled_m": 400.0, "wait_s": 10.0, "replans": 2, "violations": 0},
      {"reached": True, "time_s": 300.0, "traveled_m": 1600.0, "wait_s": 0.0, "replans": 0, "violations": 1}]
check("集計：到達できなかった試行も分母に入れる", evaluate_routing_strategy, (TR,),
      predicate=lambda r: r["n"] == 3 and r["reached"] == 2 and abs(r["reach_rate"] - 2 / 3) < 1e-9 and r["mean_time_s_reached"] == 200.0
      and r["mean_traveled_m"] == 1000.0 and r["total_replans"] == 3 and r["total_wait_s"] == 10.0 and r["total_violations"] == 1)
check("集計：1 件も到達しない → mean_time_s_reached は None", evaluate_routing_strategy, ([TR[1]],),
      predicate=lambda r: r["reach_rate"] == 0 and r["mean_time_s_reached"] is None)
""")
md(TEACHER)
code("""
def make_planner(name, vmax):
    \"\"\"再計画で使う探索（planner）を作る。name：'bfs'・'dijkstra'・'a_star'。かかった計算時間を planner.seconds に足していく\"\"\"
    import time as _time

    def planner(g, s, t, w):
        start = _time.perf_counter()
        try:
            if name == "bfs":
                return reconstruct_path(g, bfs(g, s)[1], s, t)
            if name == "dijkstra":
                return reconstruct_path(g, dijkstra(g, s, w)[1], s, t)
            return a_star(g, s, t, w, disasterbench.lower_bound_heuristic(g, t, vmax))[0]
        finally:
            planner.seconds += _time.perf_counter() - start
            planner.calls += 1
    planner.seconds, planner.calls = 0.0, 0
    return planner


def replanner(planner):
    \"\"\"simulate_trip に渡す replan_route（planner を指定したもの）\"\"\"
    return lambda g, st, d, ev, w: replan_route(g, st, d, ev, w, planner=planner)
""")
md(f"""
{EXPERIMENT}（必須）**実験 7：動的な再計画**（RQ4・RQ10） — Synthetic な街（Small、400 ノード、川と橋）で、出発の後に閉塞の情報が段階的に届きます。
**同じイベントの列・同じ OD の組**を、3 つの戦略 × 3 つの探索（BFS・Dijkstra・A*）に与えて比べます（oracle は未来を知る、実際には使えない上限の目安）。
""")
md(TEACHER)
code("""
def experiment7(n_trips=30, seed=6):
    city = disasterdata.make_small_city(seed=0)
    vmax = max(e["length_m"] / e["time_s"] for e in city["edges"].values())
    pairs = disasterenv.sample_od_pairs(city, n_trips, seed, min_dist_m=1500)
    bridges = sorted(disasterenv.bridge_closures(city))
    closures = disasterenv.random_closures(city, 60, seed)
    events = (disasterenv.closures_to_events(bridges[:4], event_time=0.0, known_time=0.0, prefix="b")          # 発生直後に分かる
              + disasterenv.closures_to_events(sorted(closures)[:60], event_time=60.0, known_time=240.0, prefix="r")  # 少し遅れて分かる
              + disasterenv.closures_to_events(bridges[4:6], event_time=300.0, known_time=300.0, reopen_time=900.0, prefix="c"))
    rows, by = [], {}
    for alg in ["dijkstra", "a_star", "bfs"]:
        for strategy in ["fixed", "replan", "oracle"]:
            planner = make_planner(alg, vmax)
            trips = [disasterenv.simulate_trip(city, s, t, events, strategy, replanner(planner), TIME) for s, t in pairs]
            assert all(tr["violations"] == 0 for tr in trips)
            r = evaluate_routing_strategy(trips)
            r.update(探索=alg, strategy=strategy + ("（参考・未来を知る）" if strategy == "oracle" else ""),
                     **{"探索の呼び出し": planner.calls, "探索の時間の合計 [ms]": planner.seconds * 1000})
            rows.append(r)
            by[(alg, strategy)] = trips
    disasterbench.print_table(rows, ["探索", "strategy", "n", "reached", "reach_rate", "mean_time_s_reached", "mean_traveled_m", "total_wait_s",
                                     "total_replans", "探索の呼び出し", "探索の時間の合計 [ms]"])
    print("移動の時間（mean_time_s_reached）に、探索の計算時間は含めていない。BFS は辺の数の最小を選ぶので、時間は長くなることがある")
    i = next((k for k, tr in enumerate(by[("dijkstra", "fixed")]) if not tr["reached"] and by[("dijkstra", "replan")][k]["reached"]), 0)
    disasterviz.plot_network(city, layers={"closed": set(bridges[:6]) | set(sorted(closures)[:60])},
                             paths={"fixed (stopped)": by[("dijkstra", "fixed")][i]["path"], "replan (Dijkstra)": by[("dijkstra", "replan")][i]["path"],
                                    "replan (BFS)": by[("bfs", "replan")][i]["path"]},
                             points={"origin": [pairs[i][0]], "destination": [pairs[i][1]]},
                             title=disasterviz.label("実験 7：固定の経路と再計画（Synthetic な街）", "Exp.7: fixed vs replan (synthetic city)"))


run_if_implemented(experiment7)
""")
md(f"""
{THINK}（必須、RQ4・RQ10）再計画すると到達率・時間はどう変わったか。再計画の回数・計算時間というコストはどのくらいか。探索の手法によって何が変わり、何が変わらなかったか。
oracle との差は「情報の遅れ」によるものと言えるか。再計画が**すべての指標で**良くなるとは限らないのはなぜか。
""")

# ======================================================================
# 第13章 Tokyo Waterfront Earthquake Challenge
# ======================================================================
md("""
# 第13章　Tokyo Waterfront Earthquake Challenge（必須）

東京湾岸詳細道路ネットワーク（**Real**）に、教育用の災害シナリオ（**Synthetic**）を重ねます（**Hybrid**）。橋・運河・街区・幹線道路・細街路を含む道路網で、
地域の間の移動（東雲〜豊洲、有明〜銀座 など）を BFS・Dijkstra 法・A* で比べます（**Bellman–Ford 法は使わない**）。

| シナリオ | 内容（**すべて教育用の仮想のシナリオ**。実際の被害・耐震性・被災の確率・規制の状況を再現したものではない） |
| --- | --- |
| S0 | 平常時 |
| S1 | 局所的な道路閉塞（豊洲の代表地点から半径 600 m の道路を 30 本） |
| S2 | 橋の閉塞（晴海大橋・豊洲大橋・東雲橋・勝鬨橋の全方向・全移動手段。OSM の橋の名前で選ぶ） |
| S3 | 複数か所の道路閉塞（月島・豊洲・銀座の周辺に 20 本ずつ ＋ ランダムに 40 本） |
| S4 | 一部の道路の移動コストの増加（晴海の代表地点から半径 1.2 km の道路の所要時間を 2 倍：混雑・徐行の仮定） |
| S5 | 車両の区分に応じた**仮想の**交通規制（晴海大橋・豊洲大橋・黎明橋を一般車両に禁止、晴海通りに一般車両 300 秒の遅れ。**警視庁の規制ではない**） |
| S6 | 災害情報の通知の遅れ（S3 の閉塞が地震の直後に起き、その情報が 0・600・1800 秒遅れて届く。現在地から再計画） |
| S7 | 段階的な道路の復旧（S2 ＋ S3 の閉塞から、橋 → 残りの半分 → すべての順に復旧） |

すべての比較で、同じ道路のグラフ・同じ OD の組・同じシナリオ・同じ seed を使います。**到達できない移動を 0 秒・0 m として平均に入れません。**
""")
md(f"""
{EXPERIMENT}（必須）**実験 8：Tokyo Waterfront Earthquake Challenge**（RQ1・RQ4・RQ10、発展 RQ6・RQ8）
""")
md(TEACHER)
code("""
def near(graph, place, radius_m):
    \"\"\"代表地点から radius_m 以内（辺の中点）の道路の辺（平面座標の近似）\"\"\"
    c = PLACES[place]
    cx, cy = disastergraph.local_xy_m(c["lat"], c["lon"], 35.6812, 139.7671)
    out = set()
    for eid, e in graph["edges"].items():
        a, b = graph["nodes"][e["from"]], graph["nodes"][e["to"]]
        if math.dist(((a["x_m"] + b["x_m"]) / 2, (a["y_m"] + b["y_m"]) / 2), (cx, cy)) <= radius_m:
            out.add(eid)
    return out


def wf_scenarios(seed=21):
    \"\"\"S0〜S5 の (名前, 閉塞する辺ID（車両のグラフ）, 時間を 2 倍にする辺, 規則のリスト)\"\"\"
    def regional(place, r, n, sd):
        c = PLACES[place]
        return disasterenv.regional_closures(WF, disastergraph.local_xy_m(c["lat"], c["lon"], 35.6812, 139.7671), r, n, sd)
    s1 = regional("豊洲", 600, 30, seed)
    s2 = disasterdata.bridge_edges(WF, WF_BRIDGES, ["晴海大橋", "豊洲大橋", "東雲橋", "勝鬨橋"])
    s3 = regional("月島", 500, 20, seed) | regional("豊洲", 500, 20, seed + 1) | regional("銀座", 500, 20, seed + 2) | disasterenv.random_closures(WF, 40, seed)
    s4 = near(WF, "晴海", 1200)
    s5_rules = [{"regulation_id": "S5-VIRTUAL-BRIDGES", "phase": 0, "type": "prohibit", "affected_modes": ["car"],
                 "edge_ids": sorted(disasterdata.bridge_edges(WF, WF_BRIDGES, ["晴海大橋", "豊洲大橋", "黎明橋"]))},
                {"regulation_id": "S5-VIRTUAL-DELAY", "phase": 0, "type": "delay", "delay_s": 300.0, "affected_modes": ["car"],
                 "edge_ids": sorted(e for e, d in WF["edges"].items() if d["name"] == "晴海通り")}]
    return [("S0 平常時", set(), set(), []), ("S1 局所的な閉塞", s1, set(), []), ("S2 橋の閉塞", s2, set(), []),
            ("S3 複数か所の閉塞", s3, set(), []), ("S4 コストの増加", set(), s4, []), ("S5 仮想の交通規制", set(), set(), s5_rules)]


def wf_graph(mode, closed, slow, rules, walk_graph=None):
    \"\"\"シナリオのグラフ。徒歩では、車道の閉塞を徒歩の逆向きの辺・その区間の仮想歩道辺にも広げる（物理的な閉塞は道路の全幅に及ぶ、という仮定）。
    車両だけの規制（S5）は徒歩に当てない\"\"\"
    base = (walk_graph or WF_WALK) if mode == "walk" else WF
    cl = disasterdata.walk_edges_for(base, closed) if mode == "walk" else set(closed) & set(base["edges"])
    g = apply_road_closures(base, cl)
    if slow:
        g = disasterenv.scale_edge_time(g, disasterdata.walk_edges_for(g, slow) if mode == "walk" else set(slow) & set(g["edges"]), 2.0)
    g = apply_traffic_restrictions(g, rules if mode != "walk" else [], "walk" if mode == "walk" else mode)
    forbidden = set(cl) | {e for r in rules if r["type"] == "prohibit" and mode in r["affected_modes"] for e in r["edge_ids"]}
    return g, forbidden


def experiment8():
    scen = wf_scenarios()
    records, base_cost = [], {}
    for name, closed, slow, rules in scen:
        for mode in ["car", "emergency", "walk"]:
            if mode == "emergency" and not rules:
                continue                                      # 緊急自動車は S5 の比較だけ（ほかのシナリオでは一般車両と同じグラフ）
            g, forbidden = wf_graph(mode, closed, slow, rules)
            vmax = disasterdata.WALK_MPS if mode == "walk" else VMAX_DRIVE
            for a, b, s, t in wf_nodes("walk" if mode == "walk" else "car"):
                for alg in ("bfs", "dijkstra", "a_star"):
                    r = disasterbench.run_search(alg, g, s, t, TIME, FUNCS(), heuristic=disasterbench.lower_bound_heuristic(g, t, vmax), repeat=1)
                    assert disasterenv.check_violations(g, r["path"], forbidden) == 0
                    r.update(scenario=name, mode=mode, od=f"{a}→{b}")
                    if name.startswith("S0") and alg == "dijkstra":
                        base_cost[(mode, a, b)] = (r["total_travel_time"], r["total_distance"])
                    records.append(r)
    for r in records:                                         # 非負の重みでは Dijkstra と A* の最適コストが一致する
        if r["algorithm"] == "a_star" and r["status"] == "ok":
            d = next(x for x in records if x["algorithm"] == "dijkstra" and x["scenario"] == r["scenario"] and x["mode"] == r["mode"] and x["od"] == r["od"])
            assert abs(d["objective_cost"] - r["objective_cost"]) < 1e-6
    rows = []
    for name, *_ in scen:
        for mode in ["car", "emergency", "walk"]:
            rs = [r for r in records if r["scenario"] == name and r["mode"] == mode and r["algorithm"] == "dijkstra"]
            if not rs:
                continue
            ok = [r for r in rs if r["status"] == "ok"]
            inc = [r["total_travel_time"] / base_cost[("walk" if mode == "walk" else "car",) + tuple(r["od"].split("→"))][0] for r in ok
                   if (("walk" if mode == "walk" else "car",) + tuple(r["od"].split("→"))) in base_cost]
            det = [r["total_distance"] - base_cost[("walk" if mode == "walk" else "car",) + tuple(r["od"].split("→"))][1] for r in ok]
            sums = {x["algorithm"]: x for x in disasterbench.summarize([r for r in records if r["scenario"] == name and r["mode"] == mode])}
            rows.append({"シナリオ": name, "手段": mode, "到達率": len(ok) / len(rs),
                         "時間の平均 [分]": statistics.mean(r["total_travel_time"] for r in ok) / 60 if ok else None,
                         "平常時に対する時間の比": statistics.mean(inc) if inc else None, "迂回距離の平均 [m]": statistics.mean(det) if det else None,
                         "ホップ（BFS / Dijkstra）": f"{sums['bfs']['mean_hops'] or 0:.0f} / {sums['dijkstra']['mean_hops'] or 0:.0f}",
                         "展開（Dijkstra / A*）": f"{sums['dijkstra']['mean_expanded_nodes']:.0f} / {sums['a_star']['mean_expanded_nodes']:.0f}",
                         "実行時間 [ms]（BFS / Dijkstra / A*）": "/".join(f"{sums[a]['median_runtime_ms']:.1f}" for a in ("bfs", "dijkstra", "a_star"))})
    print("■ S0〜S5（10 組の地域の間の移動。時間・迂回は到達した組だけ。違反した経路の数は 0、Dijkstra と A* のコストはすべて一致）")
    disasterbench.print_table(rows)
    disasterbench.print_table([{"移動": r["od"], "S0": next(x["status"] for x in records if x["od"] == r["od"] and x["scenario"].startswith("S0") and x["mode"] == "car" and x["algorithm"] == "dijkstra"),
                                "S2 橋の閉塞（車両）": r["status"], "時間 [分]": (r["total_travel_time"] or 0) / 60 if r["status"] == "ok" else None}
                               for r in records if r["scenario"].startswith("S2") and r["mode"] == "car" and r["algorithm"] == "dijkstra"])
    # ---- S6：情報の遅れと再計画
    closed = scen[3][1]
    print("\\n■ S6：S3 の閉塞の情報が遅れて届く（車両、replan 戦略。探索の計算時間は移動時間に含めない）")
    out = []
    for delay in (0.0, 600.0, 1800.0):
        events = disasterenv.closures_to_events(closed, event_time=0.0, known_time=delay, prefix="s6")
        for alg in ("bfs", "dijkstra", "a_star"):
            planner = make_planner(alg, VMAX_DRIVE)
            trips = [disasterenv.simulate_trip(WF, s, t, events, "replan", replanner(planner), TIME) for a, b, s, t in wf_nodes("car")]
            r = evaluate_routing_strategy(trips)
            out.append({"遅れ [s]": delay, "探索": alg, "到達率": r["reach_rate"], "時間の平均 [分]": (r["mean_time_s_reached"] or 0) / 60,
                        "移動した距離の平均 [km]": r["mean_traveled_m"] / 1000, "再計画": r["total_replans"], "違反": r["total_violations"],
                        "探索の時間の合計 [ms]": planner.seconds * 1000})
    disasterbench.print_table(out)
    # ---- S7：段階的な復旧
    print("\\n■ S7：S2 ＋ S3 の閉塞からの段階的な復旧（車両。到達率は BFS で到達できる組の割合）")
    all_closed = sorted(scen[2][1] | scen[3][1])
    stages = [("復旧前", set(all_closed)), ("橋を復旧", set(all_closed) - scen[2][1]), ("残りの半分を復旧", set(all_closed[1::2]) - scen[2][1]), ("すべて復旧", set())]
    out, curve = [], []
    for label, cl in stages:
        g, _ = wf_graph("car", cl, set(), [])
        reach = sum(math.isfinite(bfs(g, s)[0][t]) for a, b, s, t in wf_nodes("car")) / len(WF_PAIRS)
        dist = [dijkstra(g, s, TIME)[0][t] for a, b, s, t in wf_nodes("car")]
        out.append({"段階": label, "閉塞した辺": len(cl), "到達率": reach, "到達した組の時間の平均 [分]": statistics.mean(d for d in dist if math.isfinite(d)) / 60})
        curve.append(reach)
    disasterbench.print_table(out)
    disasterviz.plot_curves({"reachability": (list(range(len(curve))), curve)}, xlabel=disasterviz.label("復旧の段階", "restoration stage"),
                            ylabel=disasterviz.label("到達率", "reachability"), title=disasterviz.label("S7：段階的な復旧（Synthetic）", "S7: staged restoration"))
    g2, _ = wf_graph("car", scen[2][1], set(), [])
    s, t = PLACES["有明"]["drive_node"], PLACES["銀座"]["drive_node"]
    disasterviz.plot_network(WF, layers={"closed": scen[2][1] | scen[3][1], "bridge": {e for e, d in WF["edges"].items() if d["bridge"]}},
                             paths={"S0": reconstruct_path(WF, dijkstra(WF, s, TIME)[1], s, t), "S2": reconstruct_path(g2, dijkstra(g2, s, TIME)[1], s, t)},
                             points={"有明": [s], "銀座": [t]},
                             title=disasterviz.label("実験 8：橋の閉塞（S2）と複数か所の閉塞（S3）（Synthetic）", "Exp.8: Tokyo Waterfront Earthquake Challenge"))
    return records


EXP8 = run_if_implemented(experiment8)
""")
md(f"""
{EXPERIMENT}（選択、RQ11）**徒歩ネットワークの比較：Strict と Proxy** — 同じ OD の組・同じ速度（1.2 m/s）・同じ災害条件・同じ探索（Dijkstra 法・BFS）で、
2 種類の徒歩のネットワークを比べます。必須の関数だけで動きます（新しい実装は不要）。**仮想歩道辺は教育用の近似で、実際の歩道の通行の可否を保証しません。**
""")
code("""
def optional_walk_network_experiment():
    nets = {"Strict": WF_WALK_STRICT, "Proxy": WF_WALK}
    for name, g in nets.items():
        used = {e["from"] for e in g["edges"].values()} | {e["to"] for e in g["edges"].values()}
        pr = [e for e in g["edges"].values() if e.get("walk_kind") == "proxy_sidewalk"]
        print(f"{name}：辺 {len(g['edges'])}（仮想歩道辺 {len(pr)}）、辺のあるノード {len(used)}")
    bridges = disasterdata.bridge_edges(WF, WF_BRIDGES, ["晴海大橋", "豊洲大橋", "東雲橋", "勝鬨橋"])
    rows = []
    for a, b in WF_PAIRS:
        for name, g0 in nets.items():
            for cond, g in [("平常時", g0), ("4 つの橋の閉塞", apply_road_closures(g0, disasterdata.walk_edges_for(g0, bridges)))]:
                s, t = PLACES[a]["walk_node"], PLACES[b]["walk_node"]
                d, p = dijkstra(g, s, TIME)
                path = reconstruct_path(g, p, s, t)
                if path is None:                                  # 到達できない移動は 0 分にしない
                    rows.append({"移動": f"{a}→{b}", "ネットワーク": name, "条件": cond, "到達": False})
                    continue
                proxy_m = sum(g["edges"][e]["length_m"] for e in path if g["edges"][e].get("walk_kind") == "proxy_sidewalk")
                total_m = calculate_path_cost(g, path, LENGTH)
                rows.append({"移動": f"{a}→{b}", "ネットワーク": name, "条件": cond, "到達": True, "時間 [分]": d[t] / 60, "距離 [km]": total_m / 1000,
                             "ホップ（BFS）": bfs(g, s)[0][t], "仮想歩道辺の距離 [km]": proxy_m / 1000, "仮想歩道辺の割合": proxy_m / total_m if total_m else 0.0})
    disasterbench.print_table(rows)
    summary = []
    for name in nets:
        for cond in ("平常時", "4 つの橋の閉塞"):
            rs = [r for r in rows if r["ネットワーク"] == name and r["条件"] == cond]
            ok = [r for r in rs if r["到達"]]
            summary.append({"ネットワーク": name, "条件": cond, "到達率": len(ok) / len(rs), "時間の平均 [分]（到達した組）": statistics.mean(r["時間 [分]"] for r in ok) if ok else None,
                            "仮想歩道辺の割合の平均": statistics.mean(r["仮想歩道辺の割合"] for r in ok) if ok else None})
    disasterbench.print_table(summary)
    parks = [f["node_id"] for f in disasterdata.load_waterfront_facilities()]
    for name, g in nets.items():
        origin = PLACES["東雲"]["walk_node"]
        d = dijkstra(g, origin, TIME)[0]
        reach = [d[n] for n in parks if math.isfinite(d[n])]
        print(f"{name}：東雲から到達できる公園（仮想的な避難先の候補） {len(reach)} / {len(parks)}、最も近い公園まで {min(reach) / 60:.1f} 分" if reach else f"{name}：到達できる公園なし")
    s, t = PLACES["東雲"]["walk_node"], PLACES["豊洲"]["walk_node"]
    disasterviz.plot_network(WF_WALK, layers={"proxy_sidewalk": {e for e, x in WF_WALK["edges"].items() if x.get("walk_kind") == "proxy_sidewalk"}},
                             paths={"Strict": reconstruct_path(WF_WALK_STRICT, dijkstra(WF_WALK_STRICT, s, TIME)[1], s, t),
                                    "Proxy": reconstruct_path(WF_WALK, dijkstra(WF_WALK, s, TIME)[1], s, t)},
                             points={"東雲": [s], "豊洲": [t]},
                             title=disasterviz.label("東雲→豊洲（徒歩）：Strict と Proxy（緑の点線は仮想歩道辺）", "Shinonome to Toyosu: strict vs proxy sidewalks"))


run_if_implemented(optional_walk_network_experiment)
""")
md(f"""
{THINK}（必須、RQ1・RQ4・RQ10）橋の閉塞（S2）で到達できなくなった（または大きく遠回りになった）のはどの移動か。それはなぜか（運河・河川と橋の位置）。
局所的な閉塞（S1）・複数か所の閉塞（S3）・コストの増加（S4）・仮想の規制（S5）で、影響の受け方はどう違ったか。探索の手法で変わったのは何か（経路・計算量・時間）。
情報の遅れ（S6）は到達率・移動時間・再計画の回数にどう影響したか。復旧（S7）の順番で何が変わりそうか。**この結果を、実際の地震の被害・橋の耐震性の評価として説明してはいけない**理由を書く。
""")

# ======================================================================
# 第14章 鉄道（ルート B）
# ======================================================================
md("""
# 第14章　鉄道の運休と帰宅困難者（選択ルート B）

国土数値情報の鉄道データ（N02、2023 年 12 月 31 日時点）から作った駅の間のリンクと、主要道路の徒歩のグラフを合わせた**複合交通グラフ**を使います。

- 駅の間の所要時間 = 長さ ÷ 35 km/h ＋ 停車 30 秒、乗換 300 秒、駅と道路の間の徒歩（**すべて仮定**。時刻表ではない）。
- 乗換は**同じグループコード**（300 m 以内の同じ名前の駅）の駅だけ。線路が交差していても乗換できるとはみなしません。
- **無理に帰宅しない**：大地震の後は一斉帰宅を控え、安全な場所で待つことが求められています。この章の「徒歩」の結果は、徒歩での帰宅を勧めるものではありません。
- 鉄道のネットワークでも 4 手法の比較は発展の研究の候補ですが、**Bellman–Ford 法は鉄道のネットワーク（数千ノード）には使いません**。
- **主要道路網の徒歩は Strict**（foot=no の車道を歩かない）です。主要道路網には歩道・生活道路の線がないので、**「徒歩だけ」の経路は現実より大きく遠回り、または到達できない**ことがあります
  （モデルの制約）。この不完全な徒歩のネットワークとの比較から、鉄道の利用が有利だと直接結論づけてはいけません。到達できない移動は「到達不能」と表示し、0 分として扱いません。
- 東京湾岸の範囲では、詳細な道路網（Strict・Proxy）と鉄道を合わせた**徒歩と鉄道の比較**もできます（下の 2 つ目の実験。駅と道路の接続は直線距離 150 m 以内のノードだけ、徒歩の距離は直線距離 × 1.3 ＋ 60 秒の仮定。駅の出入口の位置は表していない）。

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
    trips = [("東京", "練馬"), ("新宿", "北千住"), ("渋谷", "赤羽"), ("品川", "葛西"), ("銀座", "豊洲")]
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
               "徒歩だけ [分]（Strict）": walk / 60 if math.isfinite(walk) else "到達不能"}
        for h in wait_hours:
            row[f"{h} 時間待って再開 [分]"] = h * 60 + normal / 60
        rows.append(row)
    disasterbench.print_table(rows)
    print("待つ選択肢は、待つ場所が安全で、運行が再開する（仮定）場合の値。徒歩の値は推定時間で、混雑・疲労・余震の危険を含まない")
    print("徒歩だけの値は、歩道・生活道路の線を含まない主要道路網（Strict）での値で、現実より大きく遠回り・到達不能になることがある（鉄道の有利さの根拠にしない）")


run_if_implemented(optional_rail_experiment)
""")
md(f"{EXPERIMENT}（選択、RQ5・RQ11）東京湾岸の範囲で、徒歩だけ・徒歩 ＋ 鉄道を、Strict と Proxy の徒歩のネットワークで比べ、路線の一部の運休の影響も調べます（範囲の中の駅と駅の間だけ）。")
code("""
def optional_waterfront_rail_experiment():
    pairs = [("東雲", "銀座"), ("有明", "銀座"), ("豊洲", "築地"), ("辰巳", "月島"), ("晴海", "新富町")]
    rows = []
    for model in ("strict", "proxy"):
        mm = disasterdata.load_rail(network="waterfront", walk_model=model)
        lines = sorted({e["line"] for e in mm["edges"].values() if e["kind"] == "rail"})
        for a, b in pairs:
            s, t = PLACES[a]["walk_node"], PLACES[b]["walk_node"]
            _, walk, _ = multimodal_shortest_path(mm, s, t, walk_only=True)
            path, both, by_kind = multimodal_shortest_path(mm, s, t)
            used = sorted({mm["edges"][e]["line"] for e in (path or []) if mm["edges"][e]["kind"] == "rail"})
            _, part, _ = multimodal_shortest_path(mm, s, t, used[:1])
            fmt = lambda x: round(x / 60, 1) if math.isfinite(x) else "到達不能"     # noqa: E731
            rows.append({"徒歩のモデル": model, "移動": f"{a}→{b}", "徒歩だけ [分]": fmt(walk), "徒歩＋鉄道 [分]": fmt(both),
                         "使った路線": ",".join(u.split(":")[1] for u in used) or "-", "最初の路線が運休 [分]": fmt(part) if used else "-",
                         "鉄道の時間 [分]": round(by_kind.get("rail", 0) / 60, 1)})
        print(f"{model}：範囲の中の駅 {sum(n.startswith('st_') for n in mm['nodes'])}、路線 {len(lines)}、道路につながない駅 {len(mm['meta']['access_skipped'])}")
    disasterbench.print_table(rows)
    print("駅の間の時間・乗換・駅と道路の間の徒歩はすべて仮定。範囲の外を通る鉄道・道路の経路は含まない。実際の運行・駅の出入口・混雑を表すものではない")


run_if_implemented(optional_waterfront_rail_experiment)
""")

# ======================================================================
# 第15章 避難（ルート C）
# ======================================================================
md("""
# 第15章　避難先の選択（選択ルート C）

東京湾岸の**公園**（OpenStreetMap の leisure=park）を、**教育用の仮想的な避難先の候補**とします。
**行政が指定する指定緊急避難場所・指定避難所・広域避難場所・一時滞在施設のデータではありません**
（国土地理院・東京都のデータは、今回の条件では取得・再配布を確認できなかったため同梱していない）。開設状況・対象とする災害・容量・需要は **Synthetic** です。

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
md(f"{EXPERIMENT}（選択）最寄り（到達できる最寄り・リスク調整つき）と、容量を考えた割り当てを比べます（東京湾岸、徒歩。容量・需要・開設・橋の閉塞は Synthetic）。")
code("""
def optional_evacuation_experiment(seed=11):
    fac = disasterdata.load_waterfront_facilities()
    rng = __import__("random").Random(seed)
    open_fac = {f["node_id"]: rng.choice([50, 100, 200]) for f in fac if rng.random() < 0.7}         # 7 割が開設・容量は仮定
    origins = rng.sample(sorted(WF_WALK["nodes"]), 60)
    demands = {o: rng.randint(10, 60) for o in origins}
    closed = disasterdata.bridge_edges(WF_WALK, WF_BRIDGES, ["晴海大橋", "豊洲大橋", "東雲橋", "勝鬨橋"])
    g = apply_road_closures(WF_WALK, closed)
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
    print(f"開設とした公園 {len(open_fac)} / {len(fac)}、需要の合計 {sum(demands.values())} 人、容量の合計 {sum(open_fac.values())} 人（Synthetic）。4 つの橋は閉塞（Synthetic）")


run_if_implemented(optional_evacuation_experiment)
""")

# ======================================================================
# 第16章 復旧（ルート D）・緊急物資（ルート E）
# ======================================================================
md("""
# 第16章　道路・橋の復旧（選択ルート D）と緊急物資の輸送（ルート E）

| 関数 | 仕様 |
| --- | --- |
| `evaluate_restoration_priority(graph, closed_edge_ids, order, od_pairs)` | 閉塞した辺を order の順に 1 本ずつ復旧するとき、各段階（復旧 0 本、1 本、…、len(order) 本）で、od_pairs のうち**到達できる組の割合**のリストを返す（長さ len(order) + 1）。od_pairs が空なら各段階は None。到達できるかは BFS で調べてよい |

復旧の作業時間・費用は表していません（すべて 1 段階）。**教育用の限られたネットワークでの評価で、実際の社会インフラの脆弱性の断定や、実際の復旧の優先順位を示すものではありません。**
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
md("""
**緊急物資の輸送（ルート E、必須の関数で実行できる）**：架空の物資集積拠点から、架空の避難先（都心の活動拠点）へ、災害応急対策車両（標章を掲示した車両）で物資を運べるかを調べます。
**配送の順番（D2 の TSP）ではなく、拠点の間の到達可能性と、復旧による改善**を扱います。緊急輸送道路（国土数値情報 N10）は、使用許諾が「非商用（複製物の再配布を除く）」のため同梱していません
（各自が非商用の条件で取得して使う方法は `data/optional/README.md`）。**緊急輸送道路の指定と、警察の緊急自動車専用路・緊急交通路の指定は別のもの**で、
緊急輸送道路であることだけを理由に、一般車両の通行の可否を変えてはいけません。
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
# 第17章 ルート A・共通
# ======================================================================
md("""
# 第17章　探索の発展と情報（選択ルート A）・多目的の評価（共通）

## 17.1 選択ルート A：代替経路・情報の遅れ

| 関数 | 仕様 |
| --- | --- |
| `find_alternative_routes(graph, source, target, weight, k=3, penalty=2.0)` | 代替経路：最短経路を求めたら、その経路の辺の重みに penalty を掛けて（辺ID ごとに累積）もう一度探索、を k 回くり返し、**異なる**経路だけをリストで返す（最初が最短）。到達できなければ `[]` |
| `simulate_partial_observation(events, delay_s, drop_rate, seed=0)` | 情報の遅れと欠落：イベントを event_id の順に見て、`random.Random(seed)` の乱数が drop_rate 未満なら捨て、残りは known_time に delay_s を足した**コピー**を返す（events を変えない） |
""")
task(3, "D3-A-1（選択）", "重みの変更による探索のくり返し", '''
def find_alternative_routes(graph, source, target, weight, k=3, penalty=2.0):
    """異なる経路のリスト（最初が最短）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "D3-A-2（選択）", "乱数・コピー", '''
def simulate_partial_observation(events, delay_s, drop_rate, seed=0):
    """遅れ・欠落を加えたイベントのコピー"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK)
code("""
check("（選択）代替経路：最初は最短・すべて異なる", find_alternative_routes, (B["graph"], "A", "F", TIME, 3),
      predicate=lambda rs: rs[0] == B["expected"]["time_path_A_F"] and len(rs) == len({tuple(r) for r in rs}) and len(rs) >= 2)
check("（選択）代替経路：到達できない → []", find_alternative_routes, (B["graph"], "A", "G", TIME), [])
check("（選択）情報の遅れ：known_time に足す・元を変えない", simulate_partial_observation, (DY["events"], 30.0, 0.0),
      predicate=lambda ev: [e["known_time"] for e in ev] == [42.0, 60.0, 130.0])
check("（選択）情報の欠落：drop_rate 1 → 空", simulate_partial_observation, (DY["events"], 0.0, 1.0), [])
""")
md(f"{EXPERIMENT}（選択）代替経路（東京湾岸）と、情報の遅れ・欠落が再計画に与える影響（RQ8）を調べます。")
code("""
def optional_search_experiment():
    s, t = PLACES["有明"]["drive_node"], PLACES["銀座"]["drive_node"]
    routes = find_alternative_routes(WF, s, t, TIME, k=4)
    disasterbench.print_table([{"経路": i, "時間 [分]": calculate_path_cost(WF, r, TIME) / 60, "距離 [km]": calculate_path_cost(WF, r, LENGTH) / 1000,
                                "最短と共有しない辺の割合": disasterbench.path_change(routes[0], r)} for i, r in enumerate(routes)])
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
## 17.2 選択ルート A：Bellman–Ford 法の収束と、A* のヒューリスティック（新しい関数は不要。必須の関数で実行できる）

- **早期終了**の有無、**辺の処理の順番**（元の順・逆順・seed を固定したランダムの順）で、全辺の走査の回数・緩和の試行・最短コストを比べます（人工のグラフ、50 ノード以下）。
  in-place の更新では、順番によって収束までの走査の回数が変わることがありますが、**最適なコストは変わりません**。
- A* のヒューリスティックを「h = 0」「下界（直線距離 ÷ 最高速度）」「下界 × 2（**許容的でない**）」で比べます。許容的でない h では、速くなっても**最短でない経路**を返すことがあります。
- 同期型（前の反復の値だけを使う動的計画法そのもの）と in-place の比較、増分的な再計画（以前の距離を使い回す方法。辺の削除・コストの増加では、以前の距離をそのまま使うだけでは正しくない場合がある）、
  SPFA・Lifelong Planning A*・D* Lite などは、**独自研究の候補**として紹介するだけです（完成した実装は必須ではない）。
""")
code("""
def bf_order_graph(g, order):
    \"\"\"辺の辞書の順（＝Bellman–Ford 法が処理する順）だけを変えたグラフ（内容は同じ）\"\"\"
    return {"nodes": g["nodes"], "edges": {eid: g["edges"][eid] for eid in order}, "out": g["out"]}


def optional_convergence_experiment(seeds=(0, 1, 2)):
    rows = []
    for structure in ("grid", "random"):
        for seed in seeds:
            g = disasterdata.make_scaling_graph(49 if structure == "grid" else 50, seed=seed, structure=structure)
            disasterbench.check_bellman_ford_size(g)
            src = sorted(g["nodes"])[0]
            ids = list(g["edges"])
            rng = __import__("random").Random(seed)
            hops = bfs(g, src)[0]
            bfs_order = sorted(ids, key=lambda e: (hops[g["edges"][e]["from"]], e))
            for label, order in [("元の順", ids), ("逆順", ids[::-1]), ("ランダムの順", rng.sample(ids, len(ids))), ("始点から近い順（BFS のホップ）", bfs_order)]:
                for es in (True, False):
                    gg = bf_order_graph(g, order)
                    r = disasterbench.run_search("bellman_ford", gg, src, sorted(g["nodes"])[-1], TIME, FUNCS(), repeat=1, early_stop=es)
                    rows.append({"構造": structure, "seed": seed, "順番": label, "早期終了": es, "走査": r["iterations"], "緩和の試行": r["relaxation_attempts"],
                                 "更新": r["successful_relaxations"], "コスト": r["objective_cost"]})
    disasterbench.print_table(rows[:16])
    for structure in ("grid", "random"):
        for seed in seeds:
            cs = {round(r["コスト"], 6) for r in rows if r["構造"] == structure and r["seed"] == seed}
            assert len(cs) == 1, cs                       # 最適なコストは順番・早期終了によらない
    print("最適なコストは、順番・早期終了によらず同じ（確認済み）")
    g = disasterdata.make_scaling_graph(1000, seed=0, structure="grid")
    vmax = max(e["length_m"] / e["time_s"] for e in g["edges"].values())
    out = []
    for s, t in disasterenv.sample_od_pairs(g, 10, 3):
        lb = disasterbench.lower_bound_heuristic(g, t, vmax)
        for label, h in [("h = 0", lambda n: 0.0), ("下界", lb), ("下界 × 2（許容的でない）", lambda n, lb=lb: 2 * lb(n))]:
            p, c, x = a_star(g, s, t, TIME, h)
            out.append({"h": label, "取り出し": x, "コスト": c})
    disasterbench.print_table([{"h": k, "取り出しの平均": statistics.mean(r["取り出し"] for r in out if r["h"] == k),
                                "コストの平均": statistics.mean(r["コスト"] for r in out if r["h"] == k)} for k in ("h = 0", "下界", "下界 × 2（許容的でない）")])


run_if_implemented(optional_convergence_experiment)
""")
md("""
## 17.3 共通：多目的の評価（選択）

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

# ======================================================================
# 第18章 独自研究
# ======================================================================
md("""
# 第18章　独自研究（必須）・考察・提出

必須の関数と提供された実験に取り組んだら、**少なくとも 1 つの応用研究**に挑戦しましょう。
提供された実験のパラメータを変えるだけでも、明確な仮説と妥当な比較があれば初級の独自研究として認められます。

## 18.1 独自研究の候補

| 候補 | テーマ | 主に使う章・関数 |
| --- | --- | --- |
| **A** | **BFS・Dijkstra・A*（・小さいグラフでは Bellman–Ford）の探索の効率の比較**：規模・密度・重みのばらつき・目的地までの距離 | 第6・7章、`disasterbench.run_search` |
| **B** | **A* のヒューリスティックと探索の性能**（許容性・整合性・重み付き A* の速さと最適性のトレードオフ） | 第4・17章 |
| **C** | **Bellman–Ford 法の収束**：早期終了・辺の処理の順番・同期型と in-place（50 ノード以下） | 第5・17章 |
| D | 道路ネットワークの冗長性：閉塞の置き方（ランダム・地域・橋）と到達可能性の変化 | 第8・13章 |
| E | 橋の閉塞と地域の間の移動（東京湾岸のどの橋が「代わりのない」接続か） | 第13章 |
| F | 代替経路の探索（同じ辺を共有しない経路の多様性） | 第17章 |
| G | 災害情報の通知の遅れと再計画の性能 | 第12・13・17章 |
| H | 道路の復旧の順番と到達率の変化 | 第13・16章 |
| I | リスク回避と移動時間のトレードオフ（パレートフロント） | 第11・17章 |
| J | 第二次交通規制の路線の選び方と、災害応急対策車両の到達時間 | 第9・10章 |
| K | 鉄道の運休と、待機・徒歩・部分的な運行再開（ルート B）／避難先の容量（ルート C）／緊急物資の拠点（ルート E） | 第14〜16章 |
| L | 増分的な再計画（D* Lite・Lifelong Planning A*・増分 Bellman–Ford・SPFA など。上級。完成した実装は必須ではない） | — |
| M | **歩道の表し方と徒歩の推定（RQ11）**：Strict と Proxy の違い、仮想歩道辺の採用の条件（被覆の割合・距離）を変えたときの到達・時間・橋への依存の変化 | 第13・14章 |

- 研究の記入欄：RQ・仮説・比較する経路戦略・データとシナリオ（区分も）・独立変数・従属変数・統制した条件・反復（seed）・結果の図・考察・モデルの限界・チームの役割と実装の履歴。
- 実際の災害時の行動を勧める結論、実在の道路・地域・橋の危険性を断定する結論は書きません。

## 18.2 考察の問い（研究の目的に合わせて選んで考える）

1. なぜ BFS は重みつきのグラフで最小の移動時間を保証しないのか。
2. なぜ Dijkstra 法は負の辺重みを一般には扱えないのか。
3. Bellman–Ford 法のどの部分が動的計画法に当たるのか。
4. A* は、どのような条件で Dijkstra 法より少ない探索で済むのか。
5. 非負の重みの道路網で、3 種類の重みつきの最短経路の手法が同じコストを返すのはなぜか。
6. Bellman–Ford 法の計算の負荷は、ネットワークの規模によってどう変わるか。
7. 早期終了は、どのようなネットワークで効果があるか。
8. 道路閉塞の後の再計画では、どの手法が適切か。
9. 災害情報が遅れて届く場合、どのような問題が起きるか。
10. 実際の災害対応に応用するには、どのようなデータと追加の技術が必要か。
""")
md(f"""
{WRITE}

| 項目 | 内容 |
| --- | --- |
| 研究タイトル | |
| Research Question | |
| 仮説 | |
| 比較する経路戦略・手法 | |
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
md("""
## 18.3 提出の前のチェックリスト

- [ ] 必須の 12 関数を実装し、このノートブックの【動作確認】と `python -m unittest discover -s tests -v` で確かめた
- [ ] Kernel を再起動して「すべて実行」し、必須の実験 1〜8 が最後まで動いた（[NG]・[エラー] がない）
- [ ] 考察課題（必須）に答えた。Bellman–Ford 法を実道路に使わなかった理由を説明できる
- [ ] 独自研究（少なくとも 1 つ）の記入欄・実験のセルを書いた
- [ ] データの区分（Real・Official・Hybrid・Synthetic）と、実際の災害時に使えない理由を書いた
- [ ] 生成 AI を使った場合は `AI_LEARNING_GUIDE.md` の方針に従い、自分で説明できるコードだけを提出する
""")
md("**【最後の確認】** Kernel を再起動して「すべて実行」した後に、このセルで必須の関数の状態をまとめて確かめます。")
code("""
disastercheck.reset()
check("最終確認：BFS", lambda: bfs(H["graph"], "S")[0]["T"], (), 1)
check("最終確認：Dijkstra", lambda: dijkstra(B["graph"], "A", TIME)[0]["F"], (), 55.0)
check("最終確認：経路", lambda: reconstruct_path(B["graph"], dijkstra(B["graph"], "A", TIME)[1], "A", "F"), (), B["expected"]["time_path_A_F"])
check("最終確認：経路のコスト", calculate_path_cost, (B["graph"], ["e01", "e09", "e07", "e10"], TIME), 55.0)
check("最終確認：A*", lambda: a_star(INC, "S", "G", TIME, H_INC.get)[1], (), 3.0)
check("最終確認：Bellman–Ford", lambda: bellman_ford(NEG["graph"], "S", TIME)[0]["G"], (), 3.0)
check("最終確認：Bellman–Ford（負閉路）", lambda: bellman_ford(NC["graph"], "S", TIME)[2]["negative_cycle"], (), True)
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
