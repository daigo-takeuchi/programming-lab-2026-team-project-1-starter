"""統合 Notebook（C2_network_resilience_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 生成した Notebook は、配布後は**学生が直接編集する成果物**になる。学生が編集した Notebook に上書きしないよう、
  実行結果が残っている場合・生成時の指紋（metadata.c2_generator.source_fingerprint）と内容が違う場合は上書きを拒否する（--force で強制）。
- F-1・B-1 の build_notebook.py の仕組み（md/code/hints、セル ID の連番固定、指紋による上書き防止）を C-2 向けに書き直したもの。
- 学生実装課題のセルは「# 【学生実装課題：Level N】C2-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- このスクリプトは学生に配布しない。

使い方（c2-network-resilience ディレクトリで）:
    <python> scripts/build_notebook.py
    <python> scripts/build_notebook.py --output x.ipynb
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
OUTPUT = PROJECT_DIR / "C2_network_resilience_starter.ipynb"
GENERATOR_KEY = "c2_generator"

TEACHER = "**【教員提供コード】** そのまま実行してください。"
CHECK = "**【動作確認】** 上の課題のセルを実行してから、このセルを実行します。未実装のときは「[未実装]」と表示されます。"
PREDICT = "**【予測してから実行】**"
HINT = "**【ヒント】**"
THINK = "**【考察課題】**"
EXPERIMENT = "**【実験】**"
LEVEL3 = "**【発展課題：Level 3】**"
STUB = 'raise NotImplementedError("学生実装課題")'

cells = []


def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


def task(level, task_id, lesson, body):
    """学生実装課題のセル（説明の Markdown は別に書く）。body は def から始まる関数（TODO と STUB を含む）"""
    md(f"**【学生実装課題：Level {level}】{task_id}** このセルの TODO を実装して、実行してください。（授業との関連：{lesson}）")
    code(f"# 【学生実装課題：Level {level}】{task_id}\n" + textwrap.dedent(body).strip())


def hints(h1, h2, h3):
    """3 段階のヒント（折りたたみ）。ヒント 3 は日本語の手順で、そのまま Python にはならない書き方にする"""
    md(f"""
    {HINT}（分からないときだけ、順番に開いてください）

    <details><summary>ヒント1：考え方</summary>

    {h1}

    </details>
    <details><summary>ヒント2：使う文法・データ構造</summary>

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
# C-2：サイバー攻撃・障害に強いネットワーク構造の設計
## Network Resilience：ネットワークの接続性・耐障害性・回復の分析

プログラミング演習Ⅰ　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と、同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。**
> - **学生が実装する関数は、すべてこの Notebook の中**にあります（「【学生実装課題】」のセル）。`.py` ファイルを編集する必要はありません。
> - この教材の「障害」「攻撃」は、**グラフからノードやエッジを取り除く抽象的なモデル**です。実際のネットワークへの攻撃・通信妨害・機器の停止は行いません。
> - データはすべて教材用に作った**合成ネットワーク**です。実在する通信網・交通網の観測データではありません。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　チーム課題の目的と進め方

## 0.1 この課題で学ぶこと

通信網・電力網・交通網・物流網などのネットワークは、一部の機器や道路が使えなくなっても、できるだけ機能を保つ必要があります。
この課題では、ネットワークを**グラフ**（ノードとエッジ）として Python で表し、**BFS・DFS** で接続性を調べ、
ノードやエッジの障害で接続性がどう低下するか、どのような構造が障害に強いか、どう回復させるとよいかを、実験で調べます。

### C-1 との違い

| | C-1 サイバー攻撃の検出 | **C-2 障害に強いネットワーク構造（この課題）** |
| --- | --- | --- |
| 対象 | 通信の記録（ログ・トラフィック） | ネットワークの**つながり方（構造）** |
| 問い | 攻撃・異常をどう見つけるか | 障害が起きたとき、つながりをどれだけ保てるか、どう回復するか |
| 主な方法 | 集計・文字列処理・しきい値 | グラフ・BFS・DFS・連結成分・障害シミュレーション |

## 0.2 Research Question（RQ）

| RQ | 問い | 章 |
| --- | --- | --- |
| RQ1 ネットワークの表現 | ネットワークを Python でどう表すか（隣接リスト・隣接行列、list・dict・set）。次数とは何か | 第2〜3章 |
| RQ2 接続性 | BFS・DFS で到達できるノードをどう調べるか。連結成分・最大連結成分とは何か。接続性をどう数値で表すか | 第4章 |
| RQ3 障害による機能低下 | ノード障害・エッジ障害、ランダム障害と次数の大きいノードの障害で、接続性はどう変わるか | 第5章 |
| RQ4 構造と耐障害性 | リング・スター・メッシュ・ランダム・スモールワールド・スケールフリー型で耐障害性はどう違うか。規模と密度の影響は | 第6章 |
| RQ5 回復と改善 | どこから復旧すると効果的か。エッジを少し追加するならどこか。耐障害性とコストのトレードオフは | 第7章・第9章 |

> 改訂前の C2 の問い（RQ1 構造と接続性、RQ2 障害・攻撃への耐性、RQ3 DFS・BFS の活用）は、
> 新しい RQ1・RQ4（旧 RQ1）、RQ3・RQ4（旧 RQ2）、RQ2（旧 RQ3）に含まれています（README の対応表）。

## 0.3 Robustness・Recovery・Resilience

| 言葉 | 意味 |
| --- | --- |
| **Robustness（頑健性・耐障害性）** | 障害が起きたとき、ネットワークがどの程度機能を保てるか |
| **Recovery（回復）** | 障害で低下した機能が、復旧の操作でどの程度戻るか |
| **Resilience（レジリエンス）** | 障害への抵抗・機能の維持・障害後の回復を含む、より広い考え方 |

この演習では、**構造的な接続性**（どれだけのノードがつながったまま残るか）を、機能の**代わりの指標**として使います。
最大連結成分が大きいことは、通信の速さ・電力の供給量・道路の交通量・物流の能力まで保証するものではありません。
実際の機能を評価するには、用途に応じた需要・容量・重み・復旧時間などの情報が必要です。

## 0.4 Level と進め方

| Level | 内容 | 扱い | 章 |
| --- | --- | --- | --- |
| Level 0 | 教員提供コードで、小さなネットワークを表示・変更して理解する（予測してから実行） | 全員 | 第1〜3章 |
| Level 1 | 隣接リスト・次数・BFS・DFS・連結成分・最大連結成分・ノード/エッジの除去（10 関数） | **必須** | 第3〜5章 |
| Level 2 | **必須 4 関数**：ランダム障害の順番・次数の大きい順の順番・耐障害性の指標・障害の曲線。**選択 4 関数**：グラフの要約・エッジの一覧・エッジ障害の曲線・次数を計算し直す順番 | 必須 4 ＋ 選択 4 | 第5〜6章 |
| Level 3 | 回復（`restore_nodes` ほか）・冗長エッジの追加・重要ノード/エッジの分析・コストの最適化 | 選択（1 つ以上） | 第7章・第9章 |
| 独自開発 | チームで企画する機能・分析 | **必須**（1 つ以上） | 第9章 |

1. この Notebook を上から順に実行します（第1〜2章は、何も実装しなくても動きます）。
2. 【学生実装課題】のセルの TODO を **1 つずつ** 実装し、そのセルを実行（関数を定義）してから、下の【動作確認】セルを実行します。
3. すべて `[OK]` になったら次の課題へ。`[NG]`・`[エラー]` のときは、表示された内容を見て直します。
4. 後の章の実験は、前の章の関数を使います。前の関数が未実装なら「[スキップ]」と表示されます。
5. **Kernel を再起動したとき**は、上から順に実行し直します（VS Code の「再起動」→「すべて実行」）。学生実装課題のセルも実行し直さないと、関数が定義されません。
6. 保存（Ctrl+S）すると、ターミナルで `python -m unittest discover -s tests -v` を実行して、保存した Notebook の関数をテストすることもできます。

## 0.5 教員提供コードと学生実装

| 場所 | 内容 | 担当 |
| --- | --- | --- |
| この Notebook の【学生実装課題】セル | Level 1・2・3 の関数（合計 19 個。**必須 14 個**：Level 1 の 10 個と Level 2 の 4 個） | **学生** |
| `netdata.py` | Mini グラフ、ネットワークの生成（パス・リング・スター・格子・完全・ランダム・スモールワールド・BA）、CSV の読み込み | 教員提供（編集しない） |
| `netviz.py` | ネットワークの図、折れ線グラフ、座標（レイアウト） | 教員提供 |
| `netcheck.py` | 動作確認（`[OK]`・`[NG]`・`[未実装]`・`[エラー]`） | 教員提供 |
| `netbench.py` | 実行時間の測定、表の表示、統計の要約 | 教員提供 |
| `data/` | Tiny・Small の合成ネットワーク（CSV） | 教員提供 |

## 0.6 チームでの進め方（3〜4 名の例。固定しすぎない）

| メンバー | 主な担当 |
| --- | --- |
| A：表現・探索 | 第3〜4章（隣接リスト、BFS、DFS、連結成分） |
| B：障害シミュレーション | 第5章（ノード・エッジの除去、ランダム障害、次数による障害、指標） |
| C：回復・改善 | 第7章・第9章（復旧、冗長エッジの追加、独自の改善策） |
| D：評価・可視化 | 第6章・第8章（構造の比較、統計、測定、グラフ） |

3 名の場合は C と D をまとめます。**全員が Level 1 のコードを説明できる**ようになることを目指し、少なくとも一部の実装とテストに関わるようにしましょう。

**Notebook の衝突を避ける方法**：Notebook は 1 つのファイルなので、同時に編集して Git で merge すると壊れやすくなります。
(1) 担当者ごとに Notebook のコピー（例：`work_memberA.ipynb`）で試し、(2) できた関数を**統合担当者**が本体の Notebook に移す、
(3) branch を分けて、本体の Notebook を編集するのは 1 人ずつにする、のどれかで進めてください。
独自開発の大きなコードは、`.py` ファイルに分けてもかまいません。

## 0.7 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜2章（Level 0・環境構築） | 2〜3 時間 |
| 第3〜4章（Level 1 の前半） | 4〜6 時間 |
| 第5章（Level 1 の後半・Level 2 の前半） | 4〜6 時間 |
| 第6〜8章（Level 2 の後半・実験・考察） | 4〜6 時間 |
| 第9章（Level 3・独自開発・発表準備） | チームの計画による |
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　Python 実行環境の確認

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code 右下・「Python: Select Interpreter」で選ぶ） |
| **Jupyter Kernel** | この Notebook のセルを実行する Python（VS Code 右上の「カーネルの選択」で選ぶ）。Interpreter とは別に選ぶ |
| **ipykernel** | その Python を Notebook の Kernel として使うためのパッケージ。入っていないと Kernel として選べない |
| **pip** | パッケージをインストールするコマンド。**インストール先は、そのコマンドを実行した Python** |

下のセルの `Python executable` に、この課題用の仮想環境（`.venv`）が表示されていれば正しく選べています。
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
if not Path("netdata.py").exists() and Path("c2-network-resilience", "netdata.py").exists():
    os.chdir("c2-network-resilience")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing_files = [f for f in ["netdata.py", "netviz.py", "netcheck.py", "netbench.py", "visual_style.py",
                             "data/tiny/cycle_10_nodes.csv", "data/small/er_400_edges.csv"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing_files else f"見つかりません {missing_files}")
for package, purpose in [("matplotlib", "図の表示（なくても文字で表示して進められます）"),
                         ("networkx", "Level 3 の比較だけで使う任意のパッケージ")]:
    found = importlib.util.find_spec(package) is not None
    print(f"[確認] {package}: {'あり' if found else 'なし'}（{purpose}）")
if importlib.util.find_spec("matplotlib") is None:
    print("  → この Kernel の Python に入れるには、新しいセルで  %pip install matplotlib  を実行します")
    print("    （ターミナルなら  .\\\\.venv\\\\Scripts\\\\python.exe -m pip install -r requirements.txt ）")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import netbench
import netcheck
import netdata
import netviz
from netcheck import check, check_raises, run_if_implemented

FONT = netviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("準備ができました。図の日本語表示:", "あり" if netviz.label("あ", "") else "なし（英語で表示します）")
""")
md("""
**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。
""")
code("""
# 【学生実装課題の準備】
import random
from collections import deque
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　ネットワークとグラフの基本概念（Level 0）

**学修目標**：ノード・エッジ・次数・経路・閉路・連結・連結成分を、図と隣接リストで説明できる。

| 用語 | 意味 | ネットワークでの例 |
| --- | --- | --- |
| ノード（頂点） | つながる対象 | ルーター、変電所、駅、倉庫 |
| エッジ（辺・リンク） | 2 つのノードのつながり | 通信回線、送電線、線路、道路 |
| 隣接ノード | エッジで直接つながっているノード | 直接通信できる相手 |
| 次数 | 1 つのノードにつながっているエッジの数 | ルーターの接続先の数 |
| 経路 | エッジをたどってノードからノードへ行く道 | 通信の経路 |
| 閉路（サイクル） | 出発したノードに戻ってくる経路 | 迂回路があるリング |
| 連結グラフ | どの 2 ノードの間にも経路がある | 全体が通信できる |
| 非連結グラフ | 経路がない 2 ノードがある | 島に分かれている |
| 孤立ノード | エッジが 1 本もないノード（次数 0） | すべての回線が切れた機器 |
| 連結成分 | 互いに行き来できるノードの、それ以上広げられない集まり | 分断後の「島」 |
| 最大連結成分 | ノード数が最も多い連結成分 | 一番大きな島 |

この教材の基本演習は、**無向**（どちら向きにも通れる）・**重みなし**（距離やコストを考えない）・**単純グラフ**（自己ループ・重複エッジなし）を扱います。
""")
md("""
## 2.1 小さなネットワークを見る

Mini グラフ `bridge` は、2 つの三角形（A・B・C と E・F・G）を C — D — E の道でつなぎ、G に H をつないだネットワークです。
""")
md(TEACHER)
code("""
nodes, edges = netdata.mini_graph("bridge")
print("ノード:", nodes)
print("エッジ:", edges)
print(netdata.describe(nodes, edges))
bridge_pos = netviz.layout_spring(nodes, edges, seed=1)      # 座標は 1 回だけ作り、この後も使い回す
netviz.draw_graph(nodes, edges, bridge_pos, title="bridge");
""")
md(f"""
{PREDICT} 次の (1)〜(3) を予測してから、下のセルを実行してください。

1. 次数が最も大きいノードはどれか（いくつあるか）。
2. ノード **D** が故障して使えなくなると、ネットワークはいくつの島に分かれるか。
3. ノード **A** が故障した場合はどうか。
""")
md(TEACHER + "（ノードを取り除いた図を、**同じ座標**で描きます）")
code("""
for failed in ["D", "A"]:
    rest_nodes = [v for v in nodes if v != failed]
    rest_edges = [(u, v) for u, v in edges if failed not in (u, v)]
    cut_edges = [(u, v) for u, v in edges if failed in (u, v)]
    print(f"{failed} の障害：残りのノード {len(rest_nodes)}、残りのエッジ {len(rest_edges)}、失われたエッジ {cut_edges}")
    netviz.draw_graph(rest_nodes, rest_edges, bridge_pos, title=f"bridge - {failed}",
                      removed_nodes=[failed], removed_edges=cut_edges)
""")
md(f"""
## 2.2 典型的なネットワーク構造

| 構造 | 作り方（`netdata`） | ノード数 n のときのエッジ数 | 特徴 |
| --- | --- | --- | --- |
| パス型 | `path_graph(n)` | n − 1 | 一列。途中が 1 つ切れると分断 |
| リング型 | `cycle_graph(n)` | n | 輪。1 本切れても迂回できる |
| スター型 | `star_graph(n)` | n − 1 | 中心（ノード 0）にすべてがつながる。**中心が単一障害点** |
| メッシュ型（格子） | `grid_graph(rows, cols)` | rows(cols−1) + cols(rows−1) | **上下左右の隣どうしだけ**をつなぐ。全部をつなぐ完全グラフではない |
| 完全グラフ（フルメッシュ） | `complete_graph(n)` | n(n−1)/2 | すべての組をつなぐ。エッジが非常に多い |

{PREDICT} ノード数 9 のとき、それぞれのエッジ数はいくつか。メッシュ型は 3×3 とします。
""")
md(TEACHER)
code("""
structures = {
    "path": netdata.path_graph(9),
    "cycle": netdata.cycle_graph(9),
    "star": netdata.star_graph(9),
    "grid 3x3": netdata.grid_graph(3, 3),
    "complete": netdata.complete_graph(9),
}
for name, (ns, es) in structures.items():
    print(f"{name:<9} {netdata.describe(ns, es)}")
ns, es = structures["grid 3x3"]
netviz.draw_graph(ns, es, netviz.layout_grid(ns, 3), title="grid 3x3（メッシュ型）")
ns, es = structures["star"]
netviz.draw_graph(ns, es, netviz.layout_circle(ns), title="star");
""")
md(f"""
{THINK}
- スター型の中心と末端のノードが故障したとき、それぞれ何が起きるか。リング型でエッジが 1 本・2 本切れたときはどうか。
- 完全グラフが障害に強いのは「構造がよいから」か「エッジが多いから」か。どうすれば区別できるか（第6章）。
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　グラフのデータ構造と基本操作

**学修目標**：隣接リストと隣接行列の違いを説明し、ノードとエッジの一覧から隣接リストを作れる。（授業との関連：リスト・辞書・set）

## 3.1 隣接リストと隣接行列

```python
graph = {               # 隣接リスト（dict：ノード → 隣接ノードのリスト）
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D"],
    "D": ["B", "C"],
}
#      A  B  C  D       # 隣接行列（つながっていれば 1）
#  A [ 0, 1, 1, 0 ]
#  B [ 1, 0, 0, 1 ]
#  C [ 1, 0, 0, 1 ]
#  D [ 0, 1, 1, 0 ]
```

| | 隣接リスト | 隣接行列 |
| --- | --- | --- |
| メモリ | ノード数 + エッジ数 に比例 | **ノード数の 2 乗**に比例（1 万ノードで 1 億マス） |
| 隣接ノードの列挙 | 速い（隣接ノードの数だけ） | 行の全体（ノード数）を調べる |
| 「u と v はつながっているか」 | リストなら線形探索、set なら速い | 1 マスを見るだけ |

この教材は**隣接リスト**を使います。隣接ノードを list で持つと順番が決まるので、**探索の順番が毎回同じ**になります。
set で持つと「入っているか」は速く調べられますが、取り出す順番は決まっていないので、探索の順番が同じになるとは限りません。

## 3.2 この教材の隣接リストの約束

| 項目 | 約束 |
| --- | --- |
| 形 | `dict`：ノード → 隣接ノードの `list`。隣接ノードは**小さい順**（文字なら辞書順）に並べる |
| 無向 | エッジ (u, v) は、u の隣接リストに v、v の隣接リストに u の**両方**を登録する |
| 重複エッジ | 同じエッジ（(u, v) と (v, u) を含む）は 1 本として扱う |
| 自己ループ | (u, u) は登録しない |
| 孤立ノード | エッジがないノードも `[]` として残す |
| 存在しないノード | エッジの端がノード一覧にない、ないノードを除去する、などは `ValueError` |
| 空のグラフ | ノードがなければ `{}` |
| 元のグラフ | 関数の中で**変更しない**（除去・回復の関数は新しい dict を返す） |
""")
md(f"""
## 3.3 Level 0：隣接リストを手で変更してみる

{PREDICT} 下の `my_graph` にノード `E`（エッジなし）と、エッジ `D — E` を追加すると、隣接リストはどうなるか。
""")
md(TEACHER)
code("""
my_graph = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]}
copy_graph = {node: list(adj) for node, adj in my_graph.items()}   # 元を変えないよう、コピーを変更する
copy_graph["E"] = []                       # 孤立ノードの追加
print("E を追加:", copy_graph)
copy_graph["D"].append("E")                # 無向なので両方に登録する
copy_graph["E"].append("D")
print("D—E を追加:", copy_graph)
print("元の my_graph は変わらない:", my_graph)
""")

md("""
## 3.4 C2-L1-1　隣接リストの作成 `build_adjacency_list(nodes, edges)`

- **入力**：`nodes`（ノードのリスト）、`edges`（`(u, v)` のタプルのリスト）
- **出力**：隣接リスト（dict）。キーは `nodes` の順番、隣接ノードは小さい順
- **例**：`build_adjacency_list(["A", "B", "C"], [("A", "B")])` → `{"A": ["B"], "B": ["A"], "C": []}`
- **約束**：3.2 の表のとおり（重複・自己ループは無視、ノード一覧にない端は `ValueError`、引数を変更しない）
""")
task(1, "C2-L1-1", "辞書・リスト・set", '''
def build_adjacency_list(nodes, edges):
    """ノードの一覧とエッジの一覧から、隣接リスト（dict：ノード → 隣接ノードの小さい順のリスト）を作る"""
    # TODO: すべてのノードを（エッジがなくても）登録し、各エッジを両方向に登録する
    raise NotImplementedError("学生実装課題")
''')
hints(
    "まず全ノードを「隣接ノードなし」で登録します（孤立ノードを失わないため）。次に各エッジを両方向に登録します。重複を防ぐには、作る途中は set を使い、最後に並べたリストにすると簡単です。",
    "dict の内包表記または for 文、`set()` と `add()`、`sorted()`、`raise ValueError(\"...\")`、`if u == v: continue`。",
    """
    隣接 ← 空の辞書
    各ノード について：隣接[ノード] ← 空の集合（すでにあれば何もしない）
    各エッジ (u, v) について：
        u か v が 隣接 になければ → ValueError
        u と v が同じなら → 次へ
        隣接[u] に v、隣接[v] に u を加える
    各ノードの集合を、小さい順のリストに直した辞書を返す
    """)
md(CHECK)
code("""
check("例", build_adjacency_list, (["A", "B", "C"], [("A", "B")]), {"A": ["B"], "B": ["A"], "C": []})
check("square（両方向・小さい順）", build_adjacency_list, netdata.mini_graph("square"),
      {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]})
check("重複エッジ・逆向き・自己ループ", build_adjacency_list,
      ([1, 2, 3], [(1, 2), (2, 1), (1, 2), (3, 3)]), {1: [2], 2: [1], 3: []})
check("孤立ノード G を残す", build_adjacency_list, netdata.mini_graph("islands"),
      {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "D": ["E"], "E": ["D", "F"], "F": ["E"], "G": []})
check("空のグラフ", build_adjacency_list, ([], []), {})
check_raises("ノード一覧にない端 → ValueError", build_adjacency_list, (["A"], [("A", "Z")]), ValueError)
""")

md("""
## 3.5 C2-L1-2　次数 `degree_table(graph)`・`highest_degree_nodes(graph)`

- `degree_table(graph)`：`{ノード: 次数}`（キーは graph と同じ順）。例：square → `{"A": 2, "B": 2, "C": 2, "D": 2}`
- `highest_degree_nodes(graph)`：次数が最大のノードを**小さい順のリスト**で返す（同じ次数が複数あればすべて）。空のグラフは `[]`
""")
task(1, "C2-L1-2a", "辞書・for 文", '''
def degree_table(graph):
    """各ノードの次数（隣接ノードの数）を {ノード: 次数} で返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "C2-L1-2b", "線形探索（最大値）", '''
def highest_degree_nodes(graph):
    """次数が最大のノードを、小さい順のリストで返す（空のグラフは []）"""
    # TODO: degree_table を使ってよい
    raise NotImplementedError("学生実装課題")
''')
hints(
    "次数は「隣接リストの長さ」です。最大の次数を先に求めてから、その次数を持つノードを集めます。",
    "`len()`、`max()`（空のリストに使うとエラーになるので、先に空かどうかを調べる）、リスト内包表記、`sorted()`。",
    """
    degree_table：各ノードについて、表[ノード] ← 隣接リストの長さ
    highest_degree_nodes：
        グラフが空なら → 空のリスト
        最大 ← 表の値の最大
        表の中で値が 最大 のノードを集めて、小さい順にして返す
    """)
md(CHECK)
code("""
bridge_literal = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B", "D"], "D": ["C", "E"], "E": ["D", "F", "G"],
                  "F": ["E", "G"], "G": ["E", "F", "H"], "H": ["G"]}   # 動作確認用（学生の関数を使わずに用意）
check("bridge の次数", degree_table, (bridge_literal,),
      {"A": 2, "B": 2, "C": 3, "D": 2, "E": 3, "F": 2, "G": 3, "H": 1})
check("次数が最大のノード（同じ次数が 3 つ）", highest_degree_nodes, (bridge_literal,), ["C", "E", "G"])
check("スター型の中心", highest_degree_nodes, ({0: [1, 2, 3], 1: [0], 2: [0], 3: [0]},), [0])
check("空のグラフ", highest_degree_nodes, ({},), [])
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　BFS・DFS と連結成分

**学修目標**：キュー（FIFO）を使う BFS とスタック（LIFO）を使う DFS を実装し、連結成分と最大連結成分を求められる。

## 4.1 キューとスタック（授業の復習）

| | BFS（幅優先探索） | DFS（深さ優先探索） |
| --- | --- | --- |
| 使うデータ構造 | **キュー**（FIFO：先に入れたものを先に出す） | **スタック**（LIFO：後に入れたものを先に出す） |
| Python | `collections.deque`：`append()` で入れ、`popleft()` で取り出す | `list`：`append()` で積み、`pop()` で取り出す |
| 調べる順番 | 開始ノードに**近い順**（1 ホップ、2 ホップ、…） | 1 つの経路を**深く**進み、行き止まりで戻る |
| わかること | 到達できるノード、**重みなしグラフの最短ホップ数** | 到達できるノード、連結成分 |

- `list.pop(0)` で先頭を取り出すと、後ろの要素をすべて 1 つずつ前にずらすので、要素数に比例した時間がかかります。`deque.popleft()` はずらしません（第8章で測ります）。
- 授業の**リングバッファー**によるキューも、先頭と末尾の位置を覚えて、ずらさずに取り出します。ただし `collections.deque` は、容量を決めた固定長のリングバッファーそのものではありません。
- **visited（訪問済み）**：一度見たノードを `set` に記録します。記録しないと、閉路（輪）のあるグラフで同じノードを何度も調べ、終わらなくなることがあります。`set` の `in` はハッシュ法で速く調べられます（list の `in` は線形探索）。

**計算量**：隣接リストを使う BFS・DFS は O(V + E)（V：ノード数、E：エッジ数）。各ノードを 1 回取り出し、各エッジを両側から 1 回ずつ（合計 2E 回）調べるからです。
""")
md(TEACHER + "（キューとスタックの取り出す順番）")
code("""
queue = deque(["A", "B", "C"])
print("キュー popleft():", [queue.popleft() for _ in range(3)])
stack = ["A", "B", "C"]
print("スタック pop()  :", [stack.pop() for _ in range(3)])
""")
md("""
## 4.2 C2-L1-3　BFS `bfs_order(graph, start)`・`bfs_distances(graph, start)`

- `bfs_order`：`start` から到達できるノードを、**BFS で訪問した順**のリストで返す
- `bfs_distances`：`{ノード: start からの最短ホップ数}`（到達できるノードだけ）
- **約束**：隣接ノードは隣接リストの順に調べる。ノードは**キューに入れるときに**訪問済みにする。`start` がグラフになければ `ValueError`
- **例**：square で `bfs_order(g, "A")` → `["A", "B", "C", "D"]`、`bfs_distances(g, "A")` → `{"A": 0, "B": 1, "C": 1, "D": 2}`
""")
task(1, "C2-L1-3a", "キュー（FIFO）・deque・set", '''
def bfs_order(graph, start):
    """幅優先探索で start から到達できるノードを、訪問した順のリストで返す"""
    # TODO: deque を使う。キューに入れるときに visited に記録する
    raise NotImplementedError("学生実装課題")
''')
task(1, "C2-L1-3b", "キュー・辞書", '''
def bfs_distances(graph, start):
    """start から各ノードへの最短ホップ数を {ノード: ホップ数} で返す（到達できるノードだけ）"""
    # TODO: bfs_order と同じ流れで、新しく見つけたノードのホップ数を「取り出したノードのホップ数 + 1」にする
    raise NotImplementedError("学生実装課題")
''')
hints(
    "キューの先頭から取り出したノードの隣を順に見て、まだ見ていないノードを末尾に入れます。先に見つけたノードほど先に取り出されるので、近い順になります。",
    "`deque([start])`、`while queue:`、`popleft()`、`append()`、`set` の `in` と `add()`。ホップ数は dict に記録すると visited を兼ねられます。",
    """
    start がグラフになければ → ValueError
    順番 ← 空、 訪問済み ← {start}、 キュー ← [start]
    キューが空でない間：
        先頭から 1 つ取り出し、順番 に加える
        その隣接ノードを順に：まだ訪問済みでなければ、訪問済みにしてキューの末尾へ
    順番 を返す
    """)
md(CHECK)
code("""
square = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]}
grid33 = {0: [1, 3], 1: [0, 2, 4], 2: [1, 5], 3: [0, 4, 6], 4: [1, 3, 5, 7], 5: [2, 4, 8], 6: [3, 7], 7: [4, 6, 8], 8: [5, 7]}
islands = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "D": ["E"], "E": ["D", "F"], "F": ["E"], "G": []}
check("square の BFS", bfs_order, (square, "A"), ["A", "B", "C", "D"])
check("格子 3×3 の BFS（近い順）", bfs_order, (grid33, 0), [0, 1, 3, 2, 4, 6, 5, 7, 8])
check("非連結：到達できる島だけ", bfs_order, (islands, "D"), ["D", "E", "F"])
check("孤立ノードから", bfs_order, (islands, "G"), ["G"])
check("bridge の最短ホップ数", bfs_distances, (bridge_literal, "A"),
      {"A": 0, "B": 1, "C": 1, "D": 2, "E": 3, "F": 4, "G": 4, "H": 5})
check_raises("ないノードから → ValueError", bfs_order, (square, "Z"), ValueError)
""")
md("""
## 4.3 C2-L1-4　DFS `dfs_order(graph, start)`

- **出力**：`start` から到達できるノードを、**DFS で訪問した順**のリストで返す
- **約束**（この順番で動作確認します）：
  1. スタックに `start` を積む。
  2. スタックの**最後**から取り出す。訪問済みなら飛ばす。まだなら訪問済みにして、順番に加える。
  3. その隣接ノードのうち未訪問のものを、**隣接リストの逆順に**積む（小さいノードが先に取り出されるように）。
- **例**：square で `dfs_order(g, "A")` → `["A", "B", "D", "C"]`（BFS とは順番が違うが、到達できるノードの集合は同じ）
""")
task(1, "C2-L1-4", "スタック（LIFO）・list の append/pop・set", '''
def dfs_order(graph, start):
    """深さ優先探索で start から到達できるノードを、訪問した順のリストで返す"""
    # TODO: list をスタックとして使う。取り出したときに訪問済みかを調べる
    raise NotImplementedError("学生実装課題")
''')
hints(
    "BFS との違いは「最後に入れたものを先に取り出す」ことです。これで、見つけたばかりの隣のノードへ先に進み、深く探索します。",
    "`stack = [start]`、`stack.pop()`、`reversed(リスト)`、`continue`。",
    """
    start がグラフになければ → ValueError
    順番 ← 空、 訪問済み ← 空、 スタック ← [start]
    スタックが空でない間：
        最後から 1 つ取り出す。訪問済みなら次へ
        訪問済みにして 順番 に加える
        隣接ノードを逆順に見て、未訪問なら積む
    順番 を返す
    """)
md(CHECK)
code("""
check("square の DFS", dfs_order, (square, "A"), ["A", "B", "D", "C"])
check("格子 3×3 の DFS（深く進む）", dfs_order, (grid33, 0), [0, 1, 2, 5, 4, 3, 6, 7, 8])
check("BFS と DFS で到達できるノードの集合は同じ", lambda g, s: set(dfs_order(g, s)) == set(bfs_order(g, s)),
      (bridge_literal, "H"), True)
check("非連結：到達できる島だけ", dfs_order, (islands, "E"), ["E", "D", "F"])
check_raises("ないノードから → ValueError", dfs_order, (square, "Z"), ValueError)
""")
md("""
## 4.4 C2-L1-5　連結成分 `connected_components(graph)`

- **出力**：連結成分のリスト。各成分はノードの**小さい順のリスト**。成分の並びは、graph のキーの順に見て、**初めて出てきた順**
- **方法**：graph のノードを順に見て、まだどの成分にも入っていないノードから BFS（または DFS）を行い、到達できたノードを 1 つの成分にする
- **例**：islands → `[["A", "B", "C"], ["D", "E", "F"], ["G"]]`

## 4.5 C2-L1-6　最大連結成分 `largest_component_size(graph)`

- **出力**：最大連結成分のノード数（ノードがなければ 0）。最大の成分が複数あっても、そのノード数を返す
""")
task(1, "C2-L1-5", "BFS・DFS のくり返し・set", '''
def connected_components(graph):
    """連結成分のリスト（各成分は小さい順のリスト、成分は graph のキーの順に初めて出てきた順）を返す"""
    # TODO: bfs_order（または dfs_order）を、まだ調べていないノードから何度も行う
    raise NotImplementedError("学生実装課題")
''')
task(1, "C2-L1-6", "線形探索（最大値）", '''
def largest_component_size(graph):
    """最大連結成分のノード数（空のグラフは 0）"""
    # TODO: connected_components を使ってよい
    raise NotImplementedError("学生実装課題")
''')
hints(
    "1 回の BFS では、開始ノードと同じ島のノードしか見つかりません。島の数だけ BFS をくり返します。すでにどこかの島に入ったノードからは始めません。",
    "`set` で「調べ済み」を管理し、`update()` でまとめて加える。`sorted()`。最大は `max()`（空のときに注意）。",
    """
    調べ済み ← 空、 成分の一覧 ← 空
    graph の各ノードを順に：
        調べ済みでなければ：
            島 ← そのノードからの BFS の結果
            調べ済み に島のノードを加え、島を小さい順にして 成分の一覧 に加える
    成分の一覧 を返す
    """)
md(CHECK)
code("""
check("islands の連結成分", connected_components, (islands,), [["A", "B", "C"], ["D", "E", "F"], ["G"]])
check("連結なグラフは 1 つ", connected_components, (square,), [["A", "B", "C", "D"]])
check("すべて孤立ノード", connected_components, ({3: [], 1: [], 2: []},), [[3], [1], [2]])
check("空のグラフ", connected_components, ({},), [])
check("最大連結成分", largest_component_size, (islands,), 3)
check("最大が 2 つある場合", largest_component_size, ({1: [2], 2: [1], 3: [4], 4: [3]},), 2)
check("空のグラフ → 0", largest_component_size, ({},), 0)
""")
md(f"{TEACHER} 連結成分ごとに色と形を変えて描きます（学生の関数を使います。未実装なら [スキップ]）。")
code("""
def show_components():
    ns, es = netdata.load_network("islands_12")
    comps = connected_components(build_adjacency_list(ns, es))
    print("連結成分:", comps)
    netviz.draw_graph(ns, es, netviz.layout_spring(ns, es, seed=3), title="islands_12", groups=comps)


run_if_implemented(show_components)
""")
md(f"""
{THINK}
- 格子 3×3 で BFS と DFS の訪問順が違うのはなぜか。キューとスタックの中身を順に書いて説明する。
- 連結成分を求める処理全体の計算量が O(V + E) になるのはなぜか（BFS を何回も行うのに）。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　ノード障害・エッジ障害のシミュレーション

**学修目標**：ノード・エッジの除去を元のグラフを変えずに実装し、障害の規模と接続性の関係を指標と曲線で表せる。

## 5.1 C2-L1-7　ノードとエッジの除去

- `remove_nodes(graph, nodes_to_remove)`：指定したノードと、そのノードにつながるエッジを除いた**新しい**グラフ（キーの順は元のまま）
- `remove_edges(graph, edges_to_remove)`：指定したエッジ（`(u, v)` でも `(v, u)` でもよい）を両方向とも除いた**新しい**グラフ（ノードは残る）
- **約束**：元のグラフを変更しない。グラフにないノード・エッジ、同じものを 2 回指定した場合は `ValueError`
""")
task(1, "C2-L1-7a", "辞書・リストの内包表記・set", '''
def remove_nodes(graph, nodes_to_remove):
    """指定したノードと、それにつながるエッジを除いた新しいグラフを返す（元のグラフは変更しない）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "C2-L1-7b", "辞書・set", '''
def remove_edges(graph, edges_to_remove):
    """指定したエッジを両方向とも除いた新しいグラフを返す（ノードは残す。元のグラフは変更しない）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "元の dict や list に `del` や `remove` をすると、元のグラフが壊れます。残すノード・残す隣接ノードだけで、新しい dict と新しい list を作ります。",
    "除くものを `set` にすると `in` が速い。エッジは向きがないので `frozenset((u, v))` や `(min, max)` で同じものとして扱える。`raise ValueError(...)`。",
    """
    remove_nodes：
        除くノードを 1 つずつ確かめる（グラフにない・2 回目 → ValueError）
        新しい辞書に、除かないノードだけを入れる。隣接ノードも、除かないものだけの新しいリストにする
    remove_edges：
        除くエッジを 1 つずつ確かめ、向きを区別しない形で記録する
        新しい辞書に全ノードを入れ、隣接ノードのうち記録したエッジでつながるものを除く
    """)
md(CHECK)
code("""
check("bridge から D を除く", remove_nodes, (bridge_literal, ["D"]),
      {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "E": ["F", "G"], "F": ["E", "G"], "G": ["E", "F", "H"], "H": ["G"]})
check("何も除かない（新しいグラフ）", lambda g, r: remove_nodes(g, r) == g and remove_nodes(g, r) is not g,
      (square, []), True)
check("全ノードを除く", remove_nodes, (square, ["A", "B", "C", "D"]), {})
check("エッジ C—D を除く（逆向きで指定してもよい）", remove_edges, (bridge_literal, [("D", "C")]),
      {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "D": ["E"], "E": ["D", "F", "G"],
       "F": ["E", "G"], "G": ["E", "F", "H"], "H": ["G"]})
check_raises("ないノード → ValueError", remove_nodes, (square, ["Z"]), ValueError)
check_raises("同じノードを 2 回 → ValueError", remove_nodes, (square, ["A", "A"]), ValueError)
check_raises("ないエッジ → ValueError", remove_edges, (square, [("A", "D")]), ValueError)
""")
md("""
## 5.2 耐障害性の指標

| 指標 | 定義 |
| --- | --- |
| 最大連結成分のサイズ `largest` | 障害後の最大連結成分のノード数 |
| **S_initial** `s_initial` | largest ÷ **障害前の**ノード数。ノードの喪失と分断の**両方**を反映する |
| **S_remaining** `s_remaining` | largest ÷ **障害後に残った**ノード数。残ったノードどうしのつながりだけを表す |
| 連結成分数 `components` | いくつの島に分かれたか |
| 孤立ノード数 `isolated` | 次数 0 になったノードの数 |
| 平均次数 `average_degree` | 2 × エッジ数 ÷ ノード数（構造の変化を見る補助の指標） |

**例**：100 ノード中 50 ノードが失われ、残り 50 ノードがすべてつながっている → S_initial = 0.5、S_remaining = 1.0。**2 つを混同しないこと。**
分母が 0 のとき（障害前のノードがない、すべてのノードが失われた）は、その割合を **0.0** とします。

## 5.3 C2-L2-3a　指標の計算 `resilience_metrics(graph, initial_node_count)`

- **出力**：`{"nodes", "edges", "components", "largest", "s_initial", "s_remaining", "isolated", "average_degree"}` の dict
""")
task(2, "C2-L2-3a", "辞書・関数の組み合わせ", '''
def resilience_metrics(graph, initial_node_count):
    """障害後のグラフの指標を dict で返す（キー：nodes, edges, components, largest, s_initial, s_remaining, isolated, average_degree）"""
    # TODO: connected_components・largest_component_size を使ってよい。分母が 0 のときは 0.0
    raise NotImplementedError("学生実装課題")
''')
hints(
    "エッジ数は「隣接リストの長さの合計 ÷ 2」です（無向なので各エッジを 2 回数えている）。2 つの割合の分母が違うことに注意します。",
    "`sum()`、`len()`、条件式 `a / b if b > 0 else 0.0`、dict のリテラル。",
    """
    ノード数、エッジ数、連結成分の数、最大連結成分の大きさを求める
    s_initial ← 最大 ÷ 障害前のノード数（0 なら 0.0）
    s_remaining ← 最大 ÷ 今のノード数（0 なら 0.0）
    孤立ノード数 ← 隣接リストが空のノードの数
    平均次数 ← 2 × エッジ数 ÷ ノード数（0 なら 0.0）
    これらを辞書にして返す
    """)
md(CHECK)
code("""
after_d = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "E": ["F", "G"], "F": ["E", "G"], "G": ["E", "F", "H"], "H": ["G"]}
check("bridge から D を除いた後", resilience_metrics, (after_d, 8),
      {"nodes": 7, "edges": 7, "components": 2, "largest": 4, "s_initial": 0.5, "s_remaining": 4 / 7,
       "isolated": 0, "average_degree": 2.0})
check("100 中 50 が残り全部つながる例（S_initial と S_remaining）",
      lambda: (lambda m: (m["s_initial"], m["s_remaining"]))(resilience_metrics({i: [j for j in (i - 1, i + 1) if 0 <= j < 50] for i in range(50)}, 100)),
      (), (0.5, 1.0))
check("すべて失われた（分母 0）", resilience_metrics, ({}, 8),
      {"nodes": 0, "edges": 0, "components": 0, "largest": 0, "s_initial": 0.0, "s_remaining": 0.0,
       "isolated": 0, "average_degree": 0.0})
""")
md("""
## 5.4 障害の順番（障害系列）

基本実験は、**1 つの障害の順番（系列）**を決めて、その先頭から k 個を除くことを k = 0, 1, 2, … とくり返します。
同じ系列を使うので、「k 個除いた状態」は「k − 1 個除いた状態」からさらに 1 つ除いた状態になります。
（除去率ごとに別々にランダムに選ぶ方法とは違います。どちらを使ったかを記録します。）

### C2-L2-1　ランダム障害の順番 `random_failure_order(items, seed)`

- **出力**：`items`（ノードまたはエッジのリスト）を**小さい順に並べてから**、`random.Random(seed)` の `shuffle` で並べかえた新しいリスト
- 同じ `seed` なら毎回同じ順番。**同じものが 2 回出てこない**（重複除去が起きない）。`items` は変更しない

### C2-L2-2　次数の大きいノードからの障害 `degree_attack_order(graph)`

- **出力**：**障害前の次数**が大きい順に並べたノードのリスト。次数が同じなら**ノードの小さい順**
- 抽象的な「重要ノードの障害」のモデルです（実際の攻撃方法を再現するものではありません）

> **この教材の基本は「固定順位方式」**です：障害の**前**に 1 回だけ次数を計算して順番を決め、その順番のまま除きます。
> 除くたびに残ったグラフで次数を計算し直す「適応的順位方式」は、結果が変わることがある別の方法です（選択課題 L2-2b、または独自開発の候補）。
> 実験の報告には、どちらの方式か、同じ次数のノードをどう並べたか（この教材はノードの小さい順）を必ず書きます。
""")
task(2, "C2-L2-1", "乱数・seed・リストのコピー", '''
def random_failure_order(items, seed):
    """items を小さい順に並べてから、random.Random(seed) で shuffle した新しいリストを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "C2-L2-2a", "ソート（キー）", '''
def degree_attack_order(graph):
    """障害前の次数が大きい順（同じなら小さいノードから）に並べたノードのリストを返す"""
    # TODO: degree_table を使ってよい
    raise NotImplementedError("学生実装課題")
''')
md("""
### C2-L2-2b（選択）　除去のたびに次数を計算し直す `adaptive_degree_attack_order(graph)`

1 つ除くたびに、残ったグラフで次数を計算し直し、その時点で次数が最大のノード（同じなら小さいノード）を次に除きます。
**障害前の次数で順番を固定する方法（L2-2a）とは別の方法**です。どちらを使ったかを必ず書きます。
""")
task(2, "C2-L2-2b（選択）", "ソート・くり返し", '''
def adaptive_degree_attack_order(graph):
    """除くたびに次数を計算し直して、次に除くノードを選んだ順番のリストを返す"""
    # TODO: remove_nodes・degree_table を使ってよい
    raise NotImplementedError("学生実装課題")
''')
hints(
    "random_failure_order は「並べる → 混ぜる」の 2 段階です。元のリストを混ぜると元が変わってしまうので、新しいリストを混ぜます。degree_attack_order は、2 つの条件（次数は大きい順、ノードは小さい順）で並べかえます。",
    "`sorted()` は新しいリストを返す。`rng = random.Random(seed)`、`rng.shuffle(リスト)`。`sorted(graph, key=lambda v: (-次数, v))` のように、マイナスを付けると大きい順になる。",
    """
    random_failure_order：
        新しいリスト ← items を小さい順に並べたもの
        seed から乱数の生成器を作り、新しいリストを混ぜて返す
    degree_attack_order：
        次数の表を作る
        ノードを（次数の大きい順、同じならノードの小さい順）に並べて返す
    adaptive（選択）：
        グラフが空になるまで：今の次数で最大のノードを選んで順番に加え、そのノードを除いたグラフにする
    """)
md(CHECK)
code("""
path5 = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2, 4], 4: [3]}
check("seed 1 で 5 ノードを並べかえる", random_failure_order, (["E", "C", "A", "D", "B"], 1), ["C", "D", "E", "A", "B"])
check("同じ seed なら同じ順番", lambda items: random_failure_order(items, 7) == random_failure_order(items, 7),
      (list(range(20)),), True)
check("重複がない（全部 1 回ずつ）", lambda items: sorted(random_failure_order(items, 3)) == sorted(items),
      (list(range(30)),), True)
check("bridge の次数の大きい順", degree_attack_order, (bridge_literal,), ["C", "E", "G", "A", "B", "D", "F", "H"])
check("パス型 5 ノード（障害前の次数で固定）", degree_attack_order, (path5,), [1, 2, 3, 0, 4])
check("（選択）パス型 5 ノード（毎回計算し直す）", adaptive_degree_attack_order, (path5,), [1, 3, 0, 2, 4])
""")
md("""
## 5.5 C2-L2-3b　障害の曲線 `node_failure_curve(graph, order, counts)`

- **入力**：`order`（除く順番。L2-1・L2-2 で作る）、`counts`（除く数のリスト。例：`[0, 2, 4, 6]`）
- **出力**：`counts` の各 k について、`order` の先頭から k 個を除いたグラフの行（dict）のリスト。
  各行は `{"removed": k, "removal_rate": k ÷ 障害前のノード数, **resilience_metrics(除いた後, 障害前のノード数)}`
- **除去率の分母は障害前のノード数**です（残ったノード数ではありません）。k が `order` の長さより大きければ `ValueError`
""")
task(2, "C2-L2-3b", "for 文・リストのスライス・辞書", '''
def node_failure_curve(graph, order, counts):
    """order の先頭から k 個（k は counts の各値）のノードを除いたときの指標の行のリストを返す"""
    # TODO: remove_nodes と resilience_metrics を使う
    raise NotImplementedError("学生実装課題")
''')
hints(
    "k ごとに、元のグラフから「順番の先頭 k 個」を除いたグラフを作り、指標を計算します。元のグラフは変えないので、毎回同じ元のグラフから作れます。",
    "リストのスライス `order[:k]`、`dict.update()` または `{**a, **b}`。",
    """
    障害前のノード数 ← グラフのノード数
    各 k について：
        k が範囲外なら → ValueError
        除いた後 ← 元のグラフから order の先頭 k 個を除いたもの
        行 ← {除いた数, 除去率（k ÷ 障害前のノード数）} に、除いた後の指標を加えたもの
    行のリストを返す
    """)
md(CHECK)
code("""
check("bridge：除く数ごとの最大連結成分", node_failure_curve, (bridge_literal, ["C", "E", "G", "A", "B", "D", "F", "H"], [0, 1, 2, 3]),
      predicate=lambda r: [row["largest"] for row in r] == [8, 5, 3, 2])
check("bridge：S_initial", node_failure_curve, (bridge_literal, ["C", "E", "G"], [0, 1, 2, 3]),
      predicate=lambda r: [round(row["s_initial"], 3) for row in r] == [1.0, 0.625, 0.375, 0.25])
check("bridge：除去率・孤立ノード数", node_failure_curve, (bridge_literal, ["C", "E", "G"], [3]),
      predicate=lambda r: (r[0]["removal_rate"], r[0]["isolated"], r[0]["components"]) == (3 / 8, 3, 4))
check_raises("order より多く除く → ValueError", node_failure_curve, (square, ["A"], [2]), ValueError)
""")
md(f"""
{EXPERIMENT} **ランダム障害と次数の大きいノードの障害**（Tiny：BA 型 30 ノード）。除去率と S_initial の曲線を描きます。
""")
code("""
def compare_failures_ba30():
    ba30 = build_adjacency_list(*netdata.load_network("ba_30"))
    counts = list(range(0, 31, 3))
    random_rows = node_failure_curve(ba30, random_failure_order(list(ba30), seed=1), counts)
    attack_rows = node_failure_curve(ba30, degree_attack_order(ba30), counts)
    netbench.print_table(attack_rows, ["removed", "removal_rate", "nodes", "largest", "s_initial", "s_remaining", "components"])
    netviz.plot_curves({
        netviz.label("ランダム（seed 1）", "random (seed 1)"): ([r["removal_rate"] for r in random_rows], [r["s_initial"] for r in random_rows]),
        netviz.label("次数の大きい順", "highest degree first"): ([r["removal_rate"] for r in attack_rows], [r["s_initial"] for r in attack_rows]),
    }, xlabel=netviz.label("ノード除去率", "node removal rate"), ylabel="S_initial", title="ba_30")


run_if_implemented(compare_failures_ba30)
""")
md("""
## 5.6 エッジ障害（C2-L2-5、選択）

この節は**選択課題**です。取り組まなくても、第6章以降の必須の実験は実行できます。

- `edge_list(graph)`：エッジを `(u, v)`（u < v）のタプルの**小さい順のリスト**で返す（各エッジは 1 回だけ）
- `edge_failure_curve(graph, edge_order, counts)`：エッジの順番の先頭から k 本を除いた行のリスト。
  各行は `{"removed": k, "removal_rate": k ÷ 障害前の**エッジ数**, **resilience_metrics(除いた後, 障害前のノード数)}`

> **ノード除去率とエッジ除去率は別の量です。** ノードを 1 つ除くと、つながっていたエッジもすべて失われます。
> 「同じ 10%」でも、障害の規模や必要なコストが同じとは限りません。
""")
task(2, "C2-L2-5a（選択）", "リスト・タプル・ソート", '''
def edge_list(graph):
    """エッジを (u, v)（u < v）のタプルの小さい順のリストで返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "C2-L2-5b（選択）", "for 文・スライス・辞書", '''
def edge_failure_curve(graph, edge_order, counts):
    """edge_order の先頭から k 本のエッジを除いたときの指標の行のリストを返す（除去率の分母は障害前のエッジ数）"""
    # TODO: remove_edges・edge_list・resilience_metrics を使う
    raise NotImplementedError("学生実装課題")
''')
hints(
    "無向グラフでは、エッジ u—v は u の隣接リストにも v の隣接リストにもあります。u < v のときだけ取り出せば 1 回ずつになります。曲線は node_failure_curve と同じ形で、除くものと除去率の分母だけが違います。",
    "二重の for 文、`if u < v:`、`sorted()`、`order[:k]`。",
    """
    edge_list：各ノード u の各隣接ノード v について、u < v なら (u, v) を加え、並べて返す
    edge_failure_curve：
        障害前のノード数とエッジ数を求める
        各 k について：範囲を確かめ、先頭 k 本を除き、行（除いた数・除去率・指標）を作る
    """)
md(CHECK)
code("""
check("（選択）square のエッジ", edge_list, (square,), [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")])
check("（選択）孤立ノードだけ", edge_list, ({1: [], 2: []},), [])
check("（選択）square：A—B と C—D を除く", edge_failure_curve, (square, [("A", "B"), ("C", "D")], [0, 1, 2]),
      predicate=lambda r: [(row["removal_rate"], row["largest"], row["components"]) for row in r]
      == [(0.0, 4, 1), (0.25, 4, 1), (0.5, 2, 2)])
check("（選択）bridge（ノード 8・エッジ 9）：除去率の分母はエッジ数", edge_failure_curve, (bridge_literal, [("C", "D"), ("G", "H"), ("A", "B")], [3]),
      predicate=lambda r: (round(r[0]["removal_rate"], 4), r[0]["components"], r[0]["isolated"]) == (round(3 / 9, 4), 3, 1))
check("（選択）エッジ障害ではノード数は減らない", edge_failure_curve, (square, [("A", "B"), ("C", "D")], [2]),
      predicate=lambda r: (r[0]["nodes"], r[0]["s_initial"], r[0]["s_remaining"]) == (4, 0.5, 0.5))
""")
md(f"""
{THINK}
- BA 型 30 ノードで、ランダム障害と次数の大きい順の障害の曲線はどう違うか。その理由を次数の分布から説明する。
- ランダム障害の結果は seed によって変わる。1 回の結果から結論を出してよいか（第6章で複数回の試行を行う）。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　ネットワーク構造と耐障害性の比較

**学修目標**：ネットワークの大きさ・エッジ数をそろえて構造を比べ、ランダム障害を複数回の試行で統計的に評価できる。

## 6.1 C2-L2-4（選択）　グラフの要約 `graph_summary(graph)`

この節は**選択課題**です（必須の比較実験では、教員提供コードがノード数・エッジ数などを表示します）。

- **出力**：`{"nodes", "edges", "average_degree", "density", "components", "largest"}`
- 密度（density）＝ エッジ数 ÷ (n(n−1)/2)。完全グラフなら 1。ノードが 2 未満なら 0.0
""")
task(2, "C2-L2-4（選択）", "辞書・関数の組み合わせ", '''
def graph_summary(graph):
    """グラフの要約を dict で返す（キー：nodes, edges, average_degree, density, components, largest）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "第5章の resilience_metrics とほぼ同じ計算に、密度を加えます。",
    "`len()`、`sum()`、条件式。",
    """
    ノード数 n、エッジ数 m を求める
    平均次数 ← 2m ÷ n（n が 0 なら 0.0）、 密度 ← 2m ÷ (n(n−1))（n が 2 未満なら 0.0）
    連結成分の数と最大連結成分の大きさを加えて、辞書で返す
    """)
md(CHECK)
code("""
check("（選択）islands の要約", graph_summary, (islands,),
      {"nodes": 7, "edges": 5, "average_degree": 10 / 7, "density": 10 / 42, "components": 3, "largest": 3})
check("（選択）完全グラフ 4 ノードの密度は 1", lambda g: graph_summary(g)["density"],
      ({0: [1, 2, 3], 1: [0, 2, 3], 2: [0, 1, 3], 3: [0, 1, 2]},), 1.0)
check("（選択）1 ノード", graph_summary, ({0: []},),
      {"nodes": 1, "edges": 0, "average_degree": 0.0, "density": 0.0, "components": 1, "largest": 1})
""")
md("""
## 6.2 2 種類の比較

| 比較 | 目的 | 注意 |
| --- | --- | --- |
| **(1) 典型的な構造をそのまま比べる**（Tiny） | 構造の違いを直感的に理解する | ノード数・エッジ数が違うので、「構造の違い」と「エッジの数の違い」を切り分けられない |
| **(2) ノード数とエッジ数をそろえて比べる**（Small） | 構造の影響を定量的に比べる | 400 ノード、エッジ 760〜800 本にそろえてある。乱数で作ったネットワークは seed も記録する |

> 例えば、スター型と完全グラフを比べて完全グラフのほうが強かったとしても、それはエッジが多いからかもしれません。
> 初めから非連結なネットワークでは、障害前の最大連結成分も記録し、**初めの状態の違いを障害の影響と混同しない**ようにします。

**Small のネットワーク**（`data/small/`、すべて合成データ）

| 名前 | モデル | 作り方の要点 |
| --- | --- | --- |
| `grid_20x20` | 格子（メッシュ型） | 20×20 のマス目の上下左右をつなぐ |
| `er_400` | Erdős–Rényi 型 G(n, m) | 異なるノードの組を、ちょうど 800 本ランダムに選ぶ |
| `ws_400` | Watts–Strogatz 型（スモールワールド） | リング状に近い 4 ノードとつなぎ、各エッジを確率 0.1 でつなぎかえる |
| `ba_400` | Barabási–Albert 型（優先的選択） | 新しいノードが、次数の大きいノードほど選ばれやすい確率で 2 本つなぐ。**ハブ**ができやすい |

> BA 型は「スケールフリー型」と呼ばれますが、400 ノードの 1 つのグラフで、次数分布を確かめずに厳密にスケールフリーだと言うことはできません。
""")
md(f"{TEACHER} (1) Tiny の典型的な構造を比べます（学生の関数を使います）。")
code("""
def compare_tiny():
    rows = []
    for name in ["path_10", "cycle_10", "star_10", "grid_4x5", "complete_8", "er_30", "ws_30", "ba_30"]:
        nodes, edges = netdata.load_network(name)
        g = build_adjacency_list(nodes, edges)
        curve = node_failure_curve(g, degree_attack_order(g), [0, 1])      # 0 個と、次数が最大のノードを 1 つ除いた場合
        rows.append({"network": name, "nodes": len(nodes), "edges": len(edges),
                     "average_degree": curve[0]["average_degree"], "largest@0": curve[0]["largest"],
                     "s_initial_after_top1": curve[1]["s_initial"]})
    netbench.print_table(rows)


run_if_implemented(compare_tiny)
""")
md(f"""
{EXPERIMENT} (2) Small（400 ノード）で、**ランダム障害を 10 回**と、次数の大きい順の障害（固定順位方式）を比べます。

| 実験条件 | この教材の値 |
| --- | --- |
| 障害を選ぶ seed | 0〜9 の 10 試行（`random_failure_order(list(g), seed=s)`） |
| ネットワークを作った seed | er_400：201、ws_400：202、ba_400：203（`data/data_dictionary.md`）。**障害の seed とは別**。10 試行は同じネットワークに対するばらつき |
| 除き方 | 1 つの試行の中では、同じ順番の先頭から 0, 40, 80, …, 400 個を段階的に除く |
| 平均 | 各除去数での S_initial の算術平均（10 試行） |
| ばらつき | 標準偏差（`statistics.stdev`、n − 1 で割る標本標準偏差）・最小・最大 |

> **比較の注意**：4 つのネットワークのエッジ数は 760〜800 本で、完全には同じではありません（格子 760、BA 796、ER・WS 800）。平均次数・最大次数も違います。
> `er_400` は障害の前から 10 個の連結成分に分かれていて、最大連結成分は 391 です（`largest@0%`）。
> この結果は、この 4 つの合成ネットワーク（400 ノード、平均次数約 4）での結果で、**ほかの大きさ・密度・実在のネットワークにそのまま一般化できません**。
""")
code("""
TRIALS = 10                                        # 【実験条件】ランダム障害の試行回数（10〜30 が目安）
COUNTS = list(range(0, 401, 40))                   # 【実験条件】除くノードの数
small = {}                                         # 第7章でも使う


def compare_small():
    series, stats, table, spread = {}, [], [], []
    for name in ["grid_20x20", "er_400", "ws_400", "ba_400"]:
        nodes, edges = netdata.load_network(name, "small")
        g = build_adjacency_list(nodes, edges)
        small[name] = g
        # 障害の順番：ランダムは seed 0〜9（ネットワークを作った seed とは別）、各試行の中では同じ順番の先頭から段階的に除く
        rnd = [node_failure_curve(g, random_failure_order(list(g), seed=s), COUNTS) for s in range(TRIALS)]
        att = node_failure_curve(g, degree_attack_order(g), COUNTS)          # 障害前の次数で順番を固定（同じ次数は小さいノードから）
        stats.append({"network": name, **netdata.edge_stats(nodes, edges), "largest@0%": att[0]["largest"]})
        mean_curve = [sum(trial[i]["s_initial"] for trial in rnd) / TRIALS for i in range(len(COUNTS))]   # 各除去数での算術平均
        at20 = netbench.summarize(trial[2]["s_initial"] for trial in rnd)        # 除去率 20%（80 ノード）
        table.append({"network": name, "random_mean@20%": at20["mean"], "random_sd@20%": at20["stdev"],
                      "random_min@20%": at20["min"], "random_max@20%": at20["max"], "attack@20%": att[2]["s_initial"]})
        for i in (1, 2, 4, 6):                                                 # 除去率 10%・20%・40%・60%
            s = netbench.summarize(trial[i]["s_initial"] for trial in rnd)
            spread.append({"network": name, "removal_rate": COUNTS[i] / len(g), "mean": s["mean"], "sd": s["stdev"],
                           "min": s["min"], "max": s["max"], "attack": att[i]["s_initial"]})
        rates = [k / len(g) for k in COUNTS]
        series[f"{name} random"] = (rates, mean_curve)
        series[f"{name} degree"] = (rates, [r["s_initial"] for r in att])
    print("ネットワークの条件（エッジ数・平均次数は完全には同じでない）")
    netbench.print_table(stats)
    print()
    print("除去率 20% の S_initial（ランダムは 10 試行）")
    netbench.print_table(table)
    print()
    print("除去率ごとのランダム障害のばらつき（10 試行）と、次数の大きい順の障害")
    netbench.print_table(spread)
    netviz.plot_curves(series, xlabel=netviz.label("ノード除去率", "node removal rate"), ylabel="S_initial",
                       title=netviz.label("400 ノード：ランダム（10 回の平均）と次数の大きい順", "400 nodes: random (mean of 10) vs degree"))


run_if_implemented(compare_small)
""")
md(f"""
{THINK}
- どの構造がランダム障害に強く、どの構造が次数の大きい順の障害に弱いか。表の平均とばらつき（標準偏差・最小値）を使って説明する。
- `er_400` は障害の前から少し分断されている（`largest@0%` が 400 ではない）。この違いを、障害の影響と混同していないか。
- 「どの構造が常に最も強い」と言えるか。障害のモデル・エッジの数・ネットワークの大きさ・指標を変えると、結果はどう変わりそうか。
- 平均次数（エッジの数）を増やすと、同じ構造でも結果は変わるか。`netdata.random_gnm(400, 1200, seed=…)` などで確かめる。
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　障害からの回復とネットワークの改善（Level 3 を含む）

**学修目標**：除去したノードを元のエッジに従って正しく復旧させ、復旧の順番によって回復の速さが変わることを確かめる。

## 7.1 復旧のルール

- 障害前のネットワーク（`original`）、障害後のネットワーク（`current`）、除去したノードを保持しておきます。
- ノードを復旧するときは、`original` にあったエッジのうち、**両端がどちらも存在するもの**だけを戻します。
  **まだ復旧していないノードへのエッジは戻しません**（その先のノードがないため）。
- `current` で除かれていたエッジ（エッジ障害）は、両端のノードが残っていれば、ノードの復旧では戻しません。
- 「元のネットワークに戻すこと（復旧）」と「新しいエッジを追加して改善すること」は別の操作です。
- 復旧操作の回数を「時間」の代わりに使えますが、実際の復旧時間を測ったものではありません。

## 7.2 C2-L3-1　ノードの復旧 `restore_nodes(original, current, nodes_to_restore)`（Level 3・選択）

- **出力**：`current` に `nodes_to_restore` を戻した新しいグラフ。キーの順は `original` の順
- `original` にないノード、すでに `current` にあるノードは `ValueError`
""")
task(3, "C2-L3-1（選択）", "辞書・set・条件分岐", '''
def restore_nodes(original, current, nodes_to_restore):
    """current に nodes_to_restore を戻した新しいグラフを返す（戻すエッジは、両端がそろった original のエッジだけ）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "復旧した後に存在するノードの集合を先に作ります。復旧したノードについては original の隣接ノードのうち存在するものを、もともとあったノードについては current の隣接ノードに、復旧したノードとのエッジを加えます。",
    "`set` の和、`in`、`sorted()`、original の順に辞書を作る。",
    """
    存在するノード ← current のノード ＋ 戻すノード（確かめながら）
    original の順に、存在するノードについて：
        もとからあったノード：current の隣接ノード ＋ 戻したノードのうち original で隣だったもの
        戻したノード：original の隣接ノードのうち、存在するもの
    新しい辞書を返す
    """)
md(CHECK)
code("""
failed = {"A": ["B"], "B": ["A"], "F": ["G"], "G": ["F", "H"], "H": ["G"]}        # bridge から C・D・E を除いた状態
check("（選択）D を戻す（C・E はまだないので D は孤立）", restore_nodes, (bridge_literal, failed, ["D"]),
      {"A": ["B"], "B": ["A"], "D": [], "F": ["G"], "G": ["F", "H"], "H": ["G"]})
check("（選択）C と D を戻す", restore_nodes, (bridge_literal, failed, ["C", "D"]),
      {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B", "D"], "D": ["C"], "F": ["G"], "G": ["F", "H"], "H": ["G"]})
check("（選択）全部戻すと元に戻る", restore_nodes, (bridge_literal, failed, ["C", "D", "E"]), bridge_literal)
check("（選択）エッジ障害で除いたエッジは戻さない", restore_nodes,
      (square, {"A": ["C"], "B": [], "C": ["A"]}, ["D"]), {"A": ["C"], "B": ["D"], "C": ["A", "D"], "D": ["B", "C"]})
check_raises("（選択）すでにあるノード → ValueError", restore_nodes, (bridge_literal, failed, ["A"]), ValueError)
check_raises("（選択）original にないノード → ValueError", restore_nodes, (bridge_literal, failed, ["Z"]), ValueError)
""")
md(f"""
{EXPERIMENT} **復旧の順番の比較**（Small の BA 型。次数の大きい順に 40% のノードを除いた後、1 つずつ復旧する）。
ランダムな順番と、障害前の次数が大きい順の復旧を比べます（`restore_nodes` が未実装なら [スキップ]）。
""")
code("""
def compare_recovery():
    g = build_adjacency_list(*netdata.load_network("ba_400", "small"))
    removed = degree_attack_order(g)[:160]                           # 次数の大きい順に 40% を除く
    damaged = remove_nodes(g, removed)
    strategies = {"random": random_failure_order(removed, seed=5),
                  "degree": sorted(removed, key=lambda v: (-len(g[v]), v))}  # 障害前の次数が大きい順に戻す
    curves = {}
    for name, order in strategies.items():
        current, ys = damaged, [resilience_metrics(damaged, len(g))["s_initial"]]
        for i in range(0, len(order), 16):                            # 16 ノードずつ戻す
            current = restore_nodes(g, current, order[i:i + 16])
            ys.append(resilience_metrics(current, len(g))["s_initial"])
        curves[name] = ([16 * i for i in range(len(ys))], ys)
    netviz.plot_curves(curves, xlabel=netviz.label("復旧したノード数（操作の回数）", "restored nodes"),
                       ylabel="S_initial", title="ba_400 recovery")


run_if_implemented(compare_recovery)
""")
md(f"""
## 7.3 そのほかの Level 3 の課題（選択。1 つ以上）

{LEVEL3} 完成コードはありません。目的・方法・評価の方法（何を測って何と比べるか）を決めて取り組みます。

| No. | テーマ | 内容 |
| --- | --- | --- |
| L3-2 | 優先順位に基づく復旧 | 「復旧で最大連結成分が最も増えるノード」から戻す（貪欲法）。ランダム・次数の順と比べる。復旧コストを付けてもよい |
| L3-3 | 冗長エッジの追加 | 限られた本数のエッジを追加し、障害の曲線がどれだけ改善するかを測る（どこに追加するかの方法を比べる） |
| L3-4 | 重要ノード・重要エッジ | 関節点（取り除くと連結成分が増えるノード）・橋（同じくエッジ）を、まず「1 つずつ除いて調べる」素朴な方法で求める。Betweenness centrality（NetworkX）と比べる |
| L3-5 | 耐障害性とコスト | 追加エッジの数や距離に比例するコストの上限の中で、改善を最大にする（総当たりと貪欲法の比較） |
| L3-6 | 平均最短経路長・Global efficiency | 非連結グラフでは、到達できないペアの扱いを決める（除外する／距離を ∞ として 1/距離 を 0 にする） |
| L3-7 | NetworkX との比較 | 自分の BFS・連結成分の結果が NetworkX と一致することを確かめてから、大きなネットワークや高度な指標に進む |

> 計算量に注意：全ノードのペアの最短経路や Betweenness centrality は、ノード数が増えると急に重くなります（BFS を V 回で O(V(V + E))）。
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　Benchmark・結果の可視化・考察

**学修目標**：探索の時間を公平な条件で測り、O(V + E) と比べられる。データ構造の選び方が速さに与える影響を説明できる。

**測定のルール**：同じグラフ・同じ開始ノードで比べる／グラフの生成・表示・print の時間を含めない／複数回測って中央値（`netbench.timed`）／
結果が正しい（BFS と DFS で到達できるノードの集合が同じ）ことを確かめてから速さを比べる／PC・Python のバージョン・測定日を記録する。

| 比較（必須の実験） | 条件 |
| --- | --- |
| BFS と DFS | 格子 20×20・40×40・60×60、開始ノード 0、各 3 回の中央値（秒）。グラフの生成は含めない |
| list と set の `in` | 同じ中身（0〜n−1 の整数）の list と set に、**同じ検索値**（0, 50, 100, …：n ÷ 50 回）を調べる。各 3 回の中央値（ミリ秒）。list・set を作る時間は含めない |
| `list.pop(0)` と `deque.popleft()` | 同じ n 個の要素を**すべて取り出す**時間。各 3 回の中央値（ミリ秒）。毎回作り直す list・deque の生成時間は含めない（`netbench.timed_with_setup`） |

> **BFS と DFS の計算量**：隣接リストを使う標準的な BFS・DFS は、どちらも O(V + E) です。測った時間に差があっても、それは計算量の違いではなく、
> この実装の細かな違い（DFS はスタックに同じノードを何度も積むことがある、など）による定数の違いです。
> `collections.deque` は、授業のリングバッファーのような固定長のキューそのものではありません（どちらも先頭から速く取り出せる点が共通です）。
""")
md(f"""
{EXPERIMENT} 格子グラフの大きさを変えて、BFS・DFS・連結成分の時間を測ります。最初は 3,600 ノードまでにしてあります。
大きくするときは `netbench.MAX_BENCH_NODES`（20,000）の範囲で、少しずつ増やしてください。
""")
code("""
SIDES = [20, 40, 60]                    # 【実験条件】格子の一辺（ノード数は一辺の 2 乗）
def benchmark_search():
    rows = []
    for side in SIDES:
        netbench.check_size(side * side)
        g = build_adjacency_list(*netdata.grid_graph(side, side))     # 生成は測定に含めない
        reached_bfs, t_bfs = netbench.timed(bfs_order, g, 0, repeat=3)
        reached_dfs, t_dfs = netbench.timed(dfs_order, g, 0, repeat=3)
        _, t_cc = netbench.timed(connected_components, g, repeat=3)
        rows.append({"V": len(g), "E": side * (side - 1) * 2, "same_set": set(reached_bfs) == set(reached_dfs),
                     "bfs_sec": t_bfs, "dfs_sec": t_dfs, "components_sec": t_cc})
    netbench.print_table(rows)


run_if_implemented(benchmark_search)
""")
md(f"{TEACHER} visited を list と set で持つときの `in` の速さ、キューの `list.pop(0)` と `deque.popleft()` の速さを比べます（探索そのものではなく、データ構造の操作だけを測ります）。")
code("""
for n in [1_000, 5_000, 20_000]:
    as_list, as_set = list(range(n)), set(range(n))
    _, t_list = netbench.timed(lambda: sum(1 for x in range(0, n, 50) if x in as_list), repeat=3)
    _, t_set = netbench.timed(lambda: sum(1 for x in range(0, n, 50) if x in as_set), repeat=3)
    def drain_list(q):
        while q:
            q.pop(0)
    def drain_deque(q):
        while q:
            q.popleft()
    t_l = netbench.timed_with_setup(lambda: list(range(n)), drain_list, repeat=3)       # 作る時間は含めない
    t_d = netbench.timed_with_setup(lambda: deque(range(n)), drain_deque, repeat=3)
    print(f"n={n:>6,}（検索 {len(range(0, n, 50))} 回）: in（list）{t_list * 1000:.3f} ms / in（set）{t_set * 1000:.3f} ms / "
          f"{n:,} 個を取り出す pop(0) {t_l * 1000:.3f} ms / popleft() {t_d * 1000:.3f} ms")
""")
md(f"""
{THINK}（結果の表を README やレポートに貼り、次を説明する）
- ノード数を約 4 倍にすると、BFS の時間は約何倍になったか。O(V + E) と比べる（格子では E は約 2V）。
- BFS と DFS の訪問順は違うのに、到達できるノードの集合が同じ（`same_set` が True）なのはなぜか。
- BFS の visited を list にすると、計算量はどう変わるか。キューを `list.pop(0)` にするとどうか。上の測定と結びつけて説明する。
- 第6章の結果について：除去率と S_initial の曲線から、各構造の特徴をまとめる。S_remaining も描くと何がわかるか。
- この演習の指標（構造的な接続性）で評価できることと、できないこと（通信速度・容量・復旧時間など）を整理する。
""")

# ======================================================================
# 第9章
# ======================================================================
md("""
# 第9章　発展課題とチーム独自開発

## 9.1 Level 3（第7章 7.3 の表から 1 つ以上）

NetworkX を使う場合は、`requirements.txt` には入っていないので、各自の仮想環境に入れます（新しいセルで `%pip install networkx`）。
**基本課題（BFS・DFS・連結成分など）を NetworkX の関数で置き換えてはいけません。** 自作の結果と一致することを確かめてから、発展的な分析に使います。
""")
code("""
# NetworkX との比較の例（NetworkX がない、または自作の関数が未実装なら何もしない）
if importlib.util.find_spec("networkx") is not None:
    import networkx as nx
    ns, es = netdata.load_network("er_400", "small")
    G = nx.Graph()
    G.add_nodes_from(ns)
    G.add_edges_from(es)
    mine = run_if_implemented(lambda: largest_component_size(build_adjacency_list(ns, es)))
    print("最大連結成分：自作", mine, "/ NetworkX", len(max(nx.connected_components(G), key=len)))
else:
    print("NetworkX は入っていません（Level 3 で使う場合だけ入れてください）。")
""")
md("""
## 9.2 チーム独自開発（**必須**：1 つ以上）

| 候補 | 例 |
| --- | --- |
| 設計 | 障害に強い通信ネットワークの設計、冗長経路の最適配置、耐障害性と構築コストの比較 |
| 社会的な応用 | 交通ネットワークの分断と復旧、物流ネットワークの代替経路（抽象化したグラフで何が評価でき、何が評価できないかを説明する） |
| 分析 | ノード障害とエッジ障害の比較、複数の中心性指標の比較、障害に弱いノード・重要エッジの自動検出 |
| 回復 | 復旧順序の最適化、ネットワーク構造の自動改善 |
| 拡張 | 有向グラフ・重み付きグラフへの拡張 |
| 可視化 | 障害・復旧のアニメーション、シミュレーション用の GUI |

企画書には、**目的・実装する内容・評価の指標・テストの方法**を書いてください。
例えば「除くたびに次数を計算し直す適応的な障害（L2-2b）と固定順位方式の比較」も独自開発のテーマにできます。
結果の CSV などは `results/` に保存できます（Git で追跡しない設定です）。

## 9.3 発表で説明すること

1. ネットワークの表し方と、BFS・DFS・連結成分の仕組み（RQ1・RQ2）
2. 障害のモデル・指標（S_initial と S_remaining の違い）・実験の条件（seed・試行回数・除去率の分母）
3. 構造の比較の結果と、公平な比較のための工夫（RQ3・RQ4）
4. 回復・改善の結果（RQ5、選んだ場合）と、チーム独自開発
5. この評価の限界（構造的な接続性は機能そのものではない）
""")
md("**【教員提供コード】** 最後に、学生実装課題の状況をまとめて確かめます（必須 14 関数 ＋ 選択 5 関数。選択課題は未実装なら [未実装] と表示されます）。")
code("""
netcheck.reset()
check("L1-1 build_adjacency_list", build_adjacency_list, (["A", "B"], [("A", "B")]), {"A": ["B"], "B": ["A"]})
check("L1-2a degree_table", degree_table, (square,), {"A": 2, "B": 2, "C": 2, "D": 2})
check("L1-2b highest_degree_nodes", highest_degree_nodes, (bridge_literal,), ["C", "E", "G"])
check("L1-3a bfs_order", bfs_order, (square, "A"), ["A", "B", "C", "D"])
check("L1-3b bfs_distances", bfs_distances, (square, "A"), {"A": 0, "B": 1, "C": 1, "D": 2})
check("L1-4 dfs_order", dfs_order, (square, "A"), ["A", "B", "D", "C"])
check("L1-5 connected_components", connected_components, (islands,), [["A", "B", "C"], ["D", "E", "F"], ["G"]])
check("L1-6 largest_component_size", largest_component_size, (islands,), 3)
check("L1-7a remove_nodes", lambda: len(remove_nodes(bridge_literal, ["D"])), (), 7)
check("L1-7b remove_edges", lambda: remove_edges(square, [("A", "B")])["A"], (), ["C"])
check("L2-1 random_failure_order", random_failure_order, (["E", "C", "A", "D", "B"], 1), ["C", "D", "E", "A", "B"])
check("L2-2a degree_attack_order", degree_attack_order, (path5,), [1, 2, 3, 0, 4])
check("L2-3a resilience_metrics", lambda: resilience_metrics(after_d, 8)["largest"], (), 4)
check("L2-3b node_failure_curve", lambda: [r["largest"] for r in node_failure_curve(bridge_literal, ["C"], [0, 1])], (), [8, 5])
check("（選択）L2-4 graph_summary", lambda: graph_summary(islands)["components"], (), 3)
check("（選択）L2-5a edge_list", edge_list, (square,), [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")])
check("（選択）L2-5b edge_failure_curve", lambda: edge_failure_curve(square, [("A", "B")], [1])[0]["largest"], (), 4)
check("（選択）L2-2b adaptive_degree_attack_order", adaptive_degree_attack_order, (path5,), [1, 3, 0, 2, 4])
check("（選択）L3-1 restore_nodes", lambda: restore_nodes(square, {"A": ["C"], "C": ["A"]}, ["B"])["B"], (), ["A"])
netcheck.summary()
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
    parser = argparse.ArgumentParser(description="C-2 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir c2-network-resilience --notebook main\n"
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
