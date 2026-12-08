"""統合 Notebook（A1_search_algorithms_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.a1_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- C-2 の build_notebook.py の仕組み（md/code/task/hints、セル ID の連番固定、指紋による上書き防止）を A-1 向けに書き直したもの。
- 学生実装課題のセルは「# 【学生実装課題：Level N】A1-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。

使い方（a1-search-algorithms ディレクトリで）:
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
OUTPUT = PROJECT_DIR / "A1_search_algorithms_starter.ipynb"
GENERATOR_KEY = "a1_generator"

TEACHER = "**【教員提供コード】** そのまま実行してください。"
CHECK = "**【動作確認】** 上の課題のセルを実行してから、このセルを実行します。未実装のときは「[未実装]」と表示されます。"
PREDICT = "**【予測してから実行】**"
HINT = "**【ヒント】**"
THINK = "**【考察課題】**"
EXPERIMENT = "**【実験】**"
STUB = 'raise NotImplementedError("学生実装課題")'

cells = []
def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


def task(level, task_id, lesson, body):
    """学生実装課題のセル。task_id に「（選択）」が付いていなければ必須"""
    kind = "選択" if "（選択）" in task_id else "必須"
    md(f"**【学生実装課題：Level {level}・{kind}】{task_id}** このセルの TODO を実装して、実行してください。（授業との関連：{lesson}）")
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
# A-1：線形探索と二分探索の性能比較
## Linear Search and Binary Search：探索回数・実行時間・前処理を含めた探索戦略

プログラミング演習　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。**
> - **学生が実装する関数は、すべてこの Notebook の中**にあります（「【学生実装課題】」のセル）。`.py` ファイルを編集する必要はありません。
> - 線形探索と二分探索は授業（`linear_search.ipynb`・`binary_search.ipynb`）で学びました。この課題は**その復習ではなく、探索アルゴリズムを使った研究**です。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　チーム課題の概要

## 0.1 研究テーマ

授業で学んだ線形探索（O(N)）と二分探索（O(log N)）を、**研究の道具**として使います。
「どれだけ速いか」だけでなく、**どんな条件で、どちらを選ぶべきか**を、探索回数・実行時間・理論値・前処理（ソート）のコストから調べます。

## 0.2 Research Question（RQ）

| RQ | 問い | 章 |
| --- | --- | --- |
| RQ1 探索アルゴリズムの原理 | 線形探索と二分探索は、どのような原理で動作するか | 第2〜3章 |
| RQ2 データ規模と計算コスト | データ件数 N が増えると、探索回数と実行時間はどう変わるか。理論値と実測値はどの程度対応するか | 第5章 |
| RQ3 データ条件と探索性能 | 探索対象の位置、成功・失敗、重複、探索要求の分布は、性能にどう影響するか | 第4章 |
| RQ4 前処理を含めた探索戦略 | 未整列のデータをそのまま線形探索する方法と、ソートしてから二分探索する方法は、どんな条件でどちらが有利か | 第6章 |
| RQ5 探索方法の選択と改善 | データの性質や使い方に応じて、どの探索方法・データ構造を選ぶべきか | 第7〜9章 |

> 改訂前の A1 の研究課題（動作の比較、N と実行時間、探索対象の位置、理論と実測、考察、ソートを含めた比較）は、上の RQ1〜RQ4 に含まれています（README の対応表）。

## 0.3 Level と必須・選択

| Level | 内容 | 扱い | 章 |
| --- | --- | --- | --- |
| Level 0 | 授業の復習（予測してから実行）：インデックス、探索範囲の変化、成功と失敗 | 全員 | 第2章 |
| Level 1 | `seq_search_count`・`bin_search_count`（探索回数つきの探索）、`binary_worst_count`（最悪の探索回数） | **必須 3** | 第3章 |
| Level 2 | `search_stats`（多数の探索の集計）、`strategy_total_times`（戦略の総時間）、`break_even_queries`（損益分岐点） | **必須 3** | 第4〜6章 |
| Level 3 | `lower_bound`・`upper_bound`・`range_search`・`interpolation_search_count`・`jump_search_count` | 選択 | 第7章 |
| 独自開発 | チームで研究仮説を立て、実装・比較実験・考察する | **必須** | 第9章 |

**必須の関数は 6 個**です。必須の関数だけで、データ条件の比較・理論値と実測値の比較・ソートを含めた探索戦略と損益分岐点（第4〜6章、第8章）まで、研究の流れがすべて実行できます。

## 0.4 作業の進め方

説明を読む → 結果を**予測**する → TODO を実装する → そのセルを実行する → 下の【動作確認】セルを実行する → 直す → 実験する → 考察する

| 項目 | 内容 |
| --- | --- |
| 学生が編集する場所 | この Notebook の【学生実装課題】セル**だけ**（`.py` は教員提供） |
| 関数を直したとき | 直したセルを実行してから、【動作確認】セルと、その関数を使う実験のセルを実行し直す |
| Kernel を再起動したとき | 「再起動」→「すべて実行」（学生実装課題のセルも実行し直さないと、関数が定義されない） |
| テスト | Notebook を保存（Ctrl+S）してから、ターミナルで `python -m unittest discover -s tests -v` |

## 0.5 チームでの進め方（例。固定しすぎない）

| 担当 | 3 人の例 | 4 人の場合 |
| --- | --- | --- |
| A | 探索アルゴリズムと正しさの検証（第3章・第7章） | 同じ |
| B | Benchmark と計算量の評価（第5章・第8章） | 同じ |
| C | 探索戦略の比較と独自開発（第6章・第9章） | 探索戦略と損益分岐点 |
| D | — | データ条件の設計と発展的な探索方法（第4章・第7章） |

**全員が何らかの形で実装とテストに関わるようにしましょう**（1 人だけが実装し、ほかの人は資料作りだけ、という分担は避けましょう）。
Notebook を複数人で同時に編集すると Git で衝突しやすいので、担当セルを決め、branch を分け、必要なら個人用の Notebook で試してから、統合担当者が本体に移します。
コミットする前に実行結果を消し（「出力をすべてクリア」）、統合した後は「再起動」→「すべて実行」で確かめます。

## 0.6 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜3章（環境・復習・Level 1） | 2〜4 時間 |
| 第4〜6章（Level 2・実験） | 4〜6 時間 |
| 第7〜8章（選択課題・Benchmark・考察） | 2〜4 時間 |
| 第9章（独自開発・発表準備） | チームの計画による |
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　実行環境の確認

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code の「Python: Select Interpreter」） |
| **Jupyter Kernel** | この Notebook のセルを実行する Python（右上の「カーネルの選択」）。Interpreter とは別に選ぶ |
| **ipykernel** | その Python を Kernel として使うためのパッケージ |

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
if not Path("searchdata.py").exists() and Path("a1-search-algorithms", "searchdata.py").exists():
    os.chdir("a1-search-algorithms")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing_files = [f for f in ["searchdata.py", "searchviz.py", "searchcheck.py", "searchbench.py", "visual_style.py",
                             "data/tiny/sorted_unique_20.json"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing_files else f"見つかりません {missing_files}")
found = importlib.util.find_spec("matplotlib") is not None
print(f"[確認] matplotlib: {'あり' if found else 'なし（図の代わりに文字で表示します）'}")
if not found:
    print("  → この Kernel の Python に入れるには、新しいセルで  %pip install matplotlib  を実行します")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします"
   "（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。"
   "インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import bisect
import random

import searchbench
import searchcheck
import searchdata
import searchviz
from searchcheck import check, check_raises, run_if_implemented

FONT = searchviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("準備ができました。図の日本語表示:", "あり" if searchviz.label("あ", "") else "なし（英語で表示します）")
""")
md("**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
import math
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　探索アルゴリズムの基礎（Level 0：授業の復習）

**学修目標**：線形探索と二分探索の手順を、探索範囲の変化と探索回数で説明できる。

| | 線形探索 | 二分探索 |
| --- | --- | --- |
| 前提 | なし（未整列でもよい） | **昇順に整列済み** |
| 手順 | 先頭から 1 つずつ調べる | 範囲の中央 `pc = (pl + pr) // 2` を調べ、範囲を半分にする |
| 見つかったとき | 最初に一致した位置 | 一致した位置（重複があると、どの位置になるかは決まっていない） |
| 見つからないとき | `-1` | `-1` |
| 最悪の探索回数 | N | ⌊log₂N⌋ + 1（N ≥ 1） |
| 計算量（最悪） | O(N) | O(log N) |

## 2.1 探索回数の定義（この課題で統一）

**探索回数 ＝ 探索値と比べるために調べたデータ要素の個数**です。
- 二分探索で、中央の要素について「等しいか・小さいか・大きいか」を判定しても、**中央の要素を 1 個調べた**ので 1 回と数えます（比較演算子の回数ではない）。
- ループの回数・実行時間とは別のものです。
- 空のリストは 0 回。探索失敗のときも、実際に調べた要素の数を数えます。
""")
md(f"""
{PREDICT} 未整列のリスト `[7, 3, 9, 3, 5, 1, 8]` で 3 を線形探索すると、何番目（添字）が返り、探索回数は何回でしょうか。1 を探すと？ 4 を探すと？
""")
md(TEACHER + "（下の表示は、予測を確かめるためのものです。調べた個数は手で数えた値を渡しています）")
code("""
mini = [7, 3, 9, 3, 5, 1, 8]
searchviz.show_checked(mini, 2, True)      # 3 を探す：先頭から 2 個調べて a[1] で見つかる
print()
searchviz.show_checked(mini, 7, False)     # 4 を探す：全部（7 個）調べて見つからない
""")
md(f"""
{PREDICT} 昇順のリスト `[4, 9, 13, 18, 22, 27, 31, 35, 42, 48, 56]`（11 個）で 35 を二分探索すると、`pc` はどう動くでしょうか。
1 回目の `pc` は (0 + 10) // 2 = 5（値 27）です。2 回目以降を紙に書いてから、下のセルを実行してください。6 を探す場合（探索失敗）はどうなるでしょうか。
""")
md(TEACHER + "（探索範囲の変化を、**手で求めた** (pl, pc, pr) の列で表示します）")
code("""
sorted_mini = [4, 9, 13, 18, 22, 27, 31, 35, 42, 48, 56]
searchviz.show_range_steps(sorted_mini, 35, [(0, 5, 10), (6, 8, 10), (6, 6, 7), (7, 7, 7)])
print()
searchviz.show_range_steps(sorted_mini, 6, [(0, 5, 10), (0, 2, 4), (0, 0, 1), (1, 1, 1)])
print("6 は 4 回調べた後、pl = 1 > pr = 0 となり探索範囲がなくなる（探索失敗）")
""")
md(f"""
{THINK}
- 二分探索に**整列していない**リストを渡すと、どんなことが起きるか（例：`[35, 4, 9, 13]` で 35 を探す）。
- 重複がある `[1, 3, 3, 3, 5]` で 3 を探すと、線形探索と二分探索で返る添字は同じか。どちらも「正しい」と言えるか。
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　Level 1：基本探索アルゴリズム（必須）

**学修目標**：探索回数を返す線形探索・二分探索を仕様どおりに実装し、二分探索の最悪の探索回数を理論から求められる。

## 3.1 A1-L1-1　`seq_search_count(a, key)`

- **入力**：リスト `a`（整列していなくてよい）、探索値 `key`
- **出力**：`(添字, 探索回数)`。見つかれば**最初に一致した**添字、見つからなければ `-1`
- **例**：`seq_search_count([7, 3, 9, 3], 3)` → `(1, 2)`、`seq_search_count([7, 3], 4)` → `(-1, 2)`、`seq_search_count([], 4)` → `(-1, 0)`
- `a` を変更しない
""")
task(1, "A1-L1-1", "線形探索・for 文", '''
def seq_search_count(a, key):
    """先頭から順に調べ、(最初に一致した添字 または -1, 調べた要素の個数) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 3.2 A1-L1-2　`bin_search_count(a, key)`

- **入力**：**昇順に整列済み**のリスト `a`、探索値 `key`
- **出力**：`(添字, 探索回数)`。見つかれば一致した添字（重複があるときは、どの一致位置でもよい）、見つからなければ `-1`
- **約束**：探索範囲を `pl`（先頭）・`pr`（末尾）で表し、中央は **`pc = (pl + pr) // 2`**。中央の要素を調べるたびに探索回数を 1 増やす
- **例**：`bin_search_count([4, 9, 13, 18, 22, 27, 31, 35, 42, 48, 56], 35)` → `(7, 4)`（第2章の表示と同じ）、空のリスト → `(-1, 0)`
- `a` を変更しない（中でソートしない）
""")
task(1, "A1-L1-2", "二分探索・while 文", '''
def bin_search_count(a, key):
    """昇順の a を二分探索し、(一致した添字 または -1, 調べた要素の個数) を返す"""
    # TODO: 空のリストで a[pc] を読まないように、ループの条件に注意する
    raise NotImplementedError("学生実装課題")
''')
md("""
## 3.3 A1-L1-3　二分探索の最悪の探索回数 `binary_worst_count(n)`

- **出力**：要素が n 個のとき、二分探索（3.2 の約束）の探索回数の最大値。**n ≥ 1 なら ⌊log₂n⌋ + 1、n = 0 なら 0**
- 負の数・整数でない値は `ValueError`
- `math.log2` は浮動小数点の誤差があるので、**整数の計算**（例：n を 2 で割り続けて回数を数える）で求めることを勧めます
- 最悪の回数を「log₂N」と同じだと考えない（N = 1000 なら log₂N ≈ 9.97 だが、最悪の探索回数は 10）
""")
task(1, "A1-L1-3", "while 文・整数の割り算", '''
def binary_worst_count(n):
    """要素数 n の二分探索の最悪の探索回数（n ≥ 1 なら ⌊log2 n⌋ + 1、n = 0 なら 0）を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "探索回数は「調べた要素の個数」です。線形探索はループの 1 回ごとに 1 個、二分探索は中央の要素を 1 個調べるごとに 1 回です。最悪の回数は、探索範囲が 1 個になるまで半分にできる回数に 1 を足したものです。",
    "`for i in range(len(a)):`、`while pl <= pr:`、`pc = (pl + pr) // 2`、タプルを返す `return i, count`、整数の割り算 `n // 2`。",
    """
    seq_search_count：回数 ← 0。先頭から順に、回数を 1 増やして、等しければ（位置, 回数）を返す。最後まで来たら（-1, 回数）
    bin_search_count：回数 ← 0、pl ← 0、pr ← 末尾の添字
        pl ≤ pr の間：中央を求め、回数を 1 増やす。等しければ返す。中央が小さければ pl を中央の次へ、大きければ pr を中央の前へ
        （-1, 回数）を返す
    binary_worst_count：入力を確かめる。回数 ← 0。n が 0 より大きい間、回数を 1 増やして n を半分（切り捨て）にする
    """)
md(CHECK)
code("""
sorted_mini = [4, 9, 13, 18, 22, 27, 31, 35, 42, 48, 56]
check("線形：最初の一致位置", seq_search_count, ([7, 3, 9, 3, 5, 1, 8], 3), (1, 2))
check("線形：末尾", seq_search_count, ([7, 3, 9, 3, 5, 1, 8], 8), (6, 7))
check("線形：探索失敗は全部調べる", seq_search_count, ([7, 3, 9, 3, 5, 1, 8], 4), (-1, 7))
check("線形：空のリスト", seq_search_count, ([], 4), (-1, 0))
check("二分：35（第2章と同じ 4 回）", bin_search_count, (sorted_mini, 35), (7, 4))
check("二分：6 は探索失敗（4 回）", bin_search_count, (sorted_mini, 6), (-1, 4))
check("二分：中央で 1 回", bin_search_count, (sorted_mini, 27), (5, 1))
check("二分：空のリスト", bin_search_count, ([], 4), (-1, 0))
check("二分：1 個（見つかる・見つからない）", lambda: (bin_search_count([5], 5), bin_search_count([5], 7)), (), ((0, 1), (-1, 1)))
check("二分：重複があるときは、どれかの一致位置", bin_search_count, ([1, 3, 3, 3, 5], 3), predicate=lambda r: r[0] in (1, 2, 3))
check("最悪の探索回数 n = 0, 1, 2, 3, 7, 8, 1000", lambda: [binary_worst_count(n) for n in [0, 1, 2, 3, 7, 8, 1000]], (), [0, 1, 2, 2, 3, 4, 10])
check("最悪の探索回数 n = 2**50 − 1（log2 の浮動小数点の誤差に注意）", binary_worst_count, (2 ** 50 - 1,), 50)
check_raises("負の n → ValueError", binary_worst_count, (-1,), ValueError)
""")
md(f"""
{TEACHER} 授業の関数名 `seq_search`・`bin_search`（添字だけを返す）は、自分の関数を使って用意します（同じ処理を 2 回書かないため）。
""")
code("""
def seq_search(a, key):
    return seq_search_count(a, key)[0]


def bin_search(a, key):
    return bin_search_count(a, key)[0]


print("seq_search・bin_search を用意しました（中身は自分の関数）。")
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　データ条件と探索性能（Level 2）

**学修目標**：探索対象の位置・成功と失敗・重複・探索要求の分布が、探索回数にどう影響するかを、多数の探索で調べられる。

## 4.1 A1-L2-1　多数の探索の集計 `search_stats(search_count, a, keys)`

- **入力**：探索回数つきの探索関数 `search_count`（`seq_search_count` など）、リスト `a`、探索値のリスト `keys`
- **出力**：`{"queries", "found", "success_rate", "total_count", "mean_count", "max_count"}`
  （探索の数、見つかった数、成功率、探索回数の合計・平均・最大。`keys` が空なら率と平均は 0.0、最大は 0）
""")
task(2, "A1-L2-1", "for 文・辞書・関数を引数にする", '''
def search_stats(search_count, a, keys):
    """keys のすべてを search_count(a, key) で探索し、集計した辞書を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "関数も値なので、引数で受け取って呼び出せます。探索のたびに、見つかったか（添字が -1 でないか）と探索回数を記録していきます。",
    "`index, count = search_count(a, key)`、`max()`、0 で割らないように `if q else 0.0`。",
    """
    見つかった数・合計・最大 ← 0
    各探索値について：探索して、見つかれば数を増やし、合計に回数を足し、最大を更新する
    探索の数で割って率と平均を求め（0 件なら 0.0）、辞書にして返す
    """)
md(CHECK)
code("""
check("線形：3 回の探索の集計", search_stats, (seq_search_count, [7, 3, 9], [7, 9, 4]),
      {"queries": 3, "found": 2, "success_rate": 2 / 3, "total_count": 1 + 3 + 3, "mean_count": 7 / 3, "max_count": 3})
check("空の探索要求", search_stats, (seq_search_count, [1, 2], []),
      {"queries": 0, "found": 0, "success_rate": 0.0, "total_count": 0, "mean_count": 0.0, "max_count": 0})
check("二分：最大は最悪の探索回数以下", search_stats, (bin_search_count, searchdata.sorted_unique(100), list(range(-1, 200))),
      predicate=lambda s: s["max_count"] <= 7 and s["found"] == 100)
""")
md(f"""
{EXPERIMENT} **探索対象の位置・成功と失敗・探索要求の分布**（N = 1,000、各 200 回。データは昇順・重複なし、同じデータと同じ探索要求を両方の方法に使う）
""")
code("""
def compare_conditions():
    a = searchdata.sorted_unique(1000)
    rows = []
    for kind in ["first", "middle", "last", "hit", "miss", "mixed", "skewed"]:
        keys = searchdata.make_queries(a, 200, kind, seed=1)
        lin = search_stats(seq_search_count, a, keys)
        bi = search_stats(bin_search_count, a, keys)
        rows.append({"queries": kind, "success_rate": lin["success_rate"], "linear_mean": lin["mean_count"],
                     "linear_max": lin["max_count"], "binary_mean": bi["mean_count"], "binary_max": bi["max_count"]})
    searchbench.print_table(rows)
    theory = searchdata.linear_theory(1000)
    print(f"理論値（N = 1,000）：線形の成功の平均 {theory['average_hit']}、線形の失敗 {theory['miss']}、二分の最悪 {binary_worst_count(1000)}")


run_if_implemented(compare_conditions)
""")
md(f"""
{EXPERIMENT} **重複のあるデータ**（30 個・8 種類の値）。線形探索と二分探索で、返る添字は同じか。どちらも「その位置の値が探索値と同じ」なら正しい結果です。
""")
code("""
def compare_duplicates():
    a = searchdata.load_tiny("sorted_duplicates_30")
    print("データ:", a)
    for key in sorted(set(a))[:4] + [5]:
        print(f"key={key:>3}: 線形 {seq_search_count(a, key)}、二分 {bin_search_count(a, key)}、"
              f"正しいか {searchbench.check_results(a, [key, key], [seq_search_count(a, key), bin_search_count(a, key)])}")


run_if_implemented(compare_duplicates)
""")
md(f"""
{THINK}
- 探索対象の位置によって、線形探索と二分探索の探索回数はどう変わったか。二分探索の「中央」が速いのはなぜか。
- 成功の平均（`hit`）と理論値 (N+1)/2 は近いか。`skewed`（一部の値に集中）では何が変わったか。
- **データの値の分布**と**探索要求（探索する値）の分布**の違いを説明する。普通の二分探索は添字の範囲を半分にするので、値が一様に並んでいる必要はない。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　性能評価：理論値と実測値（Level 2）

**学修目標**：N を変えて探索回数と実行時間を測り、理論値（O(N)・O(log N)）と比べて説明できる。

**測定のルール**：データと探索要求は先に作る（時間に含めない）／同じ探索要求を両方の方法に使う／正しいことを確かめてから測る／
1 回の探索は短すぎるので、**同じ探索要求 Q 回をまとめて測り、1 回あたりに換算**する（`searchbench.time_queries`）／3 回測って中央値。
両方とも探索回数を数える関数で測るので、数える処理のコストは両方に同じように入っています。

> 有限個の測定点だけで、計算量（漸近的な性質）を数学的に**証明**することはできません。実測は、理論と矛盾しないかを**確かめる**ものです。
""")
code("""
SIZES = [100, 1_000, 10_000, 100_000]     # 【実験条件】N（100 万は明示的な選択実験。下の注意を読む）
QUERIES = 100                             # 【実験条件】Q（"mixed"：1 回ごとに確率 50% で成功する値を選ぶ）


def measure_growth():
    rows = []
    for n in SIZES:
        searchbench.check_work(n, QUERIES)
        a = searchdata.sorted_unique(n)
        keys = searchdata.make_queries(a, QUERIES, "mixed", seed=2)
        lin_results = [seq_search_count(a, k) for k in keys]
        bin_results = [bin_search_count(a, k) for k in keys]
        if not (searchbench.check_results(a, keys, lin_results) and searchbench.check_results(a, keys, bin_results)):
            raise ValueError("探索の結果が正しくありません。第3章の関数を直してから測ってください。")
        lin, bi = search_stats(seq_search_count, a, keys), search_stats(bin_search_count, a, keys)
        rows.append({"N": n, "hits": lin["found"], "linear_mean_count": lin["mean_count"],
                     "linear_theory_p": searchdata.linear_expected(n, lin["success_rate"]),
                     "linear_theory_50": searchdata.linear_expected(n, 0.5),
                     "binary_max_count": bi["max_count"], "binary_worst_theory": binary_worst_count(n),
                     "linear_usec": searchbench.time_queries(seq_search_count, a, keys) * 1e6,
                     "binary_usec": searchbench.time_queries(bin_search_count, a, keys) * 1e6})
    searchbench.print_table(rows)
    ns = [r["N"] for r in rows]
    searchviz.plot_curves({searchviz.label("線形（実測の平均）", "linear measured"): (ns, [r["linear_mean_count"] for r in rows]),
                           searchviz.label("線形（理論・実際の成功率）", "linear theory"): (ns, [r["linear_theory_p"] for r in rows]),
                           searchviz.label("二分（実測の最大）", "binary measured max"): (ns, [r["binary_max_count"] for r in rows]),
                           searchviz.label("二分（理論の最悪）", "binary theory worst"): (ns, [r["binary_worst_theory"] for r in rows])},
                          xlabel="N", ylabel=searchviz.label("探索回数", "count"), title=searchviz.label("N と探索回数（両対数グラフ）", "Search count vs N (log-log)"), logx=True, logy=True)
    searchviz.plot_curves({"linear": (ns, [r["linear_usec"] for r in rows]), "binary": (ns, [r["binary_usec"] for r in rows])},
                          xlabel="N", ylabel=searchviz.label("1 回の時間 [µs]", "time per query [us]"), title=searchviz.label("N と 1 回の探索時間（両対数グラフ）", "Time per query vs N (log-log)"), logx=True, logy=True)


run_if_implemented(measure_growth)
""")
md("""
**線形探索の平均の探索回数の理論値**：重複のない N 個から、確率 p で成功する値（成功するときは位置を一様に選ぶ）を探すとき、

E[C] = p × (N+1)/2 + (1 − p) × N　　（p = 0.5 なら (3N+1)/4。例：N = 1,000 で 750.25、N = 100,000 で 75,000.25。0.75N はその近似）

表の `hits` は実際に成功した探索の数、`linear_theory_p` は**実際の成功率 p̂** を入れた理論値、`linear_theory_50` は p = 0.5 の理論値です（`searchdata.linear_expected`）。
"mixed" は 1 回ごとに確率 50% で成功・失敗を選ぶので、Q = 100 回では成功の数も、成功した値の位置もばらつきます。
実測の平均と理論値の差が、**成功率のずれ**（`linear_theory_50` と `linear_theory_p` の差）と、**成功した値の位置の偏り**（残りの差）のどちらによるものかを確かめてください。
重複のあるデータや偏った探索要求（"skewed"）には、この式をそのまま使えません。
**N = 1,000,000 の実験**は、線形探索だけで数秒〜数十秒かかるので自動では実行しません。行うときは `SIZES` に加え、`searchbench.check_work` の `limit` を意識して Q を小さくしてください。

**【考察課題】**
- N が 10 倍になると、線形探索と二分探索の探索回数・時間はそれぞれ約何倍になったか。O(N)・O(log N) と比べる。
- 二分探索の最大の探索回数は、⌊log₂N⌋ + 1 と一致したか。log₂N そのものと比べるとどうか。
- 探索回数の比と、実行時間の比は同じか。違うなら、その理由（1 回あたりの処理の重さ、Python の実行のしくみなど）を考える。
""")

md(f"{TEACHER} **理論値の式そのものを確かめる**（小さい N で、すべての値を 1 回ずつ探す。ばらつきがないので理論値と完全に一致するはず）")
code("""
def verify_linear_formula(n=1000):
    a = searchdata.sorted_unique(n)
    all_hits = search_stats(seq_search_count, a, list(a))                     # 成功：すべての位置を 1 回ずつ
    all_miss = search_stats(seq_search_count, a, [x + 1 for x in a])          # 失敗：奇数（必ず失敗）
    both = search_stats(seq_search_count, a, list(a) + [x + 1 for x in a])    # 成功と失敗をちょうど半分ずつ
    print(f"N = {n}：成功の平均 {all_hits['mean_count']}（理論 (N+1)/2 = {(n + 1) / 2}）、失敗 {all_miss['mean_count']}（理論 N = {n}）、"
          f"半分ずつ {both['mean_count']}（理論 (3N+1)/4 = {searchdata.linear_expected(n, 0.5)}）")


run_if_implemented(verify_linear_formula)
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　前処理（ソート）を含めた探索戦略（Level 2・必須の研究）

**学修目標**：未整列のデータで、線形探索を Q 回行う戦略と、ソートしてから二分探索を Q 回行う戦略の総時間を比べ、損益分岐点を求められる。

| 戦略 | 内容 | 総時間 |
| --- | --- | --- |
| A | 未整列のデータに線形探索を Q 回 | T_A(N, Q) = Q × t_linear(N) |
| B | 最初にソートして、二分探索を Q 回 | T_B(N, Q) = t_sort(N) + Q × t_binary(N) |

前提：探索している間、データは変わらない。ソートには Python の `sorted()`（元のリストを変えずに新しいリストを作る）を使います。
`list.sort()` は元のリストを書きかえます。`sorted()` の時間は、データの並び方（すでにほぼ整列しているか など）によって変わります。

t_linear > t_binary のとき、戦略 B が有利になる条件は **Q × (t_linear − t_binary) > t_sort**、境界は **Q\\* = t_sort ÷ (t_linear − t_binary)** です。
厳密に有利になる最小の整数は ⌊Q\\*⌋ + 1 です。t_linear ≤ t_binary なら、有限の損益分岐点はありません。

> 未整列のデータとソートしたデータでは添字の意味が違うので、結果の正しさは「その添字の値が探索値と同じか（失敗なら -1）」で確かめます（`searchbench.check_results`）。
> 元のデータの位置やレコードの ID が必要な応用では、ソートするときに元の添字や ID も一緒に持っておく必要があります。

## 6.1 A1-L2-2　`strategy_total_times(q, t_sort, t_linear, t_binary)`

- **出力**：`(T_A, T_B)`。q が 0 以上の整数でない、または時間が負なら `ValueError`

## 6.2 A1-L2-3　`break_even_queries(t_sort, t_linear, t_binary)`

- **出力**：`{"q_star": Q*, "min_q": ⌊Q*⌋ + 1}`。t_linear ≤ t_binary なら `{"q_star": None, "min_q": None}`（0 で割ったり、負の値を返したりしない）。時間が負なら `ValueError`
""")
task(2, "A1-L2-2", "式の計算・タプル", '''
def strategy_total_times(q, t_sort, t_linear, t_binary):
    """(戦略 A の総時間, 戦略 B の総時間) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "A1-L2-3", "条件分岐・0 で割らない", '''
def break_even_queries(t_sort, t_linear, t_binary):
    """{"q_star": 損益分岐点, "min_q": 戦略 B が有利になる最小の Q} を返す（ない場合は None）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "戦略 B は、最初に 1 回だけソートの時間がかかり、その後の 1 回あたりは速くなります。1 回あたりの差（t_linear − t_binary）でソートの時間を取り戻すには、何回探索すればよいかを考えます。",
    "条件分岐 `if t_linear <= t_binary:`、`math.floor()` または `// 1`、辞書のリテラル。",
    """
    strategy_total_times：入力を確かめ、A = Q × 線形、B = ソート + Q × 二分 を返す
    break_even_queries：
        時間が負なら ValueError
        線形 ≤ 二分なら、両方 None の辞書を返す
        Q* ← ソート ÷ (線形 − 二分)、最小の Q ← Q* の切り捨て + 1
    """)
md(CHECK)
code("""
check("q = 10 の総時間", strategy_total_times, (10, 0.01, 0.001, 0.0001), predicate=lambda r: abs(r[0] - 0.01) < 1e-12 and abs(r[1] - 0.011) < 1e-12)
check("q = 0（ソートの時間だけ）", strategy_total_times, (0, 2.0, 1.0, 0.5), (0.0, 2.0))
check("損益分岐点", break_even_queries, (0.01, 0.001, 0.0001), predicate=lambda r: abs(r["q_star"] - 0.01 / 0.0009) < 1e-9 and r["min_q"] == 12)
check("ちょうど整数の境界（Q* = 4 なら 5 回で有利）", break_even_queries, (4.0, 2.0, 1.0), {"q_star": 4.0, "min_q": 5})
check("線形のほうが速い → 損益分岐点なし", break_even_queries, (1.0, 1.0, 2.0), {"q_star": None, "min_q": None})
check("同じ速さ → 損益分岐点なし（0 で割らない）", break_even_queries, (1.0, 1.0, 1.0), {"q_star": None, "min_q": None})
check_raises("負の時間 → ValueError", break_even_queries, (-1.0, 2.0, 1.0), ValueError)
""")
md(f"""
{EXPERIMENT} **実測した t_sort・t_linear・t_binary から損益分岐点を求め、実際の総時間と比べる**（未整列のデータ、成功と失敗が半分ずつの探索要求）
""")
code("""
STRATEGY_SIZES = [1_000, 10_000, 100_000]     # 【実験条件】N
Q_VALUES = [1, 3, 10, 30]                     # 【実験条件】実際に総時間を測る Q


def compare_strategies():
    rows, totals = [], []
    for n in STRATEGY_SIZES:
        data = searchdata.shuffled_unique(n, seed=3)                    # 未整列（生成は測定に含めない）
        keys = searchdata.make_queries(data, 50, "mixed", seed=4)
        ordered = sorted(data)
        t_sort = searchbench.timed(sorted, data, repeat=5)[1]
        t_linear = searchbench.time_queries(seq_search_count, data, keys)
        t_binary = searchbench.time_queries(bin_search_count, ordered, keys)
        be = break_even_queries(t_sort, t_linear, t_binary)
        rows.append({"N": n, "t_sort_ms": t_sort * 1e3, "t_linear_us": t_linear * 1e6, "t_binary_us": t_binary * 1e6,
                     "q_star": be["q_star"], "min_q": be["min_q"]})
        for q in Q_VALUES:
            predicted = strategy_total_times(q, t_sort, t_linear, t_binary)
            measured = searchbench.measure_strategies(data, keys[:q], seq_search_count, bin_search_count)
            totals.append({"N": n, "Q": q, "A_predicted_ms": predicted[0] * 1e3, "A_measured_ms": measured["a_total"] * 1e3,
                           "B_predicted_ms": predicted[1] * 1e3, "B_measured_ms": measured["b_total"] * 1e3,
                           "faster": "A" if measured["a_total"] < measured["b_total"] else "B"})
    print("平均の時間から求めた損益分岐点（推定値。t_sort・t_linear・t_binary の測定値から計算したもの）")
    searchbench.print_table(rows)
    print()
    print("Q ごとの総時間（予測 = 平均の時間からの計算、実測 = 実際に Q 回探索した時間）")
    searchbench.print_table(totals)
    last = rows[-1]                                                     # 最も大きい N について、Q と総時間のグラフ
    qs = list(range(0, max(Q_VALUES) + 1))
    t_lin, t_bin, t_sort = last["t_linear_us"] / 1e6, last["t_binary_us"] / 1e6, last["t_sort_ms"] / 1e3
    measured = [t for t in totals if t["N"] == last["N"]]
    searchviz.plot_curves({searchviz.label("A 線形×Q（理論・予測）", "A predicted (theory)"): (qs, [q * t_lin * 1e3 for q in qs]),
                           searchviz.label("B ソート＋二分×Q（理論・予測）", "B predicted (theory)"): (qs, [(t_sort + q * t_bin) * 1e3 for q in qs]),
                           searchviz.label("A 実測", "A measured"): ([t["Q"] for t in measured], [t["A_measured_ms"] for t in measured]),
                           searchviz.label("B 実測", "B measured"): ([t["Q"] for t in measured], [t["B_measured_ms"] for t in measured])},
                          xlabel="Q", ylabel=searchviz.label("総時間 [ms]", "total time [ms]"),
                          title=searchviz.label("戦略 A・B の総時間：", "Total time, strategies A/B: ") + f"N = {last['N']:,}" + (f", Q* = {last['q_star']:.1f}" if last["q_star"] is not None else ""))


run_if_implemented(compare_strategies)
""")
md(f"""
{THINK}（必須）
- N が大きくなると、損益分岐点 Q\\* はどう変わったか。「1 回しか探さないならソートしないほうがよい」は正しいか。
- 予測（平均の時間から計算）と実測の総時間はどのくらい近いか。測定の誤差が大きいと、損益分岐点はどこまで信用できるか。
- 表の Q\\* は**平均の時間から計算した推定値**です。総時間を実際に測ったのは Q = 1・3・10・30 だけなので、実測から言えるのは「A と B の速さが入れかわるのは、この Q の間のどこか」までです（交差点がちょうど何回かは、この実験だけでは決まりません）。
- 今回の値は、この PC・この実装（Python の探索関数と C の `sorted()`）・この探索要求での値です。一般的な速度比や、どこでも成り立つ損益分岐点ではありません。
- `sorted()` の時間には、新しいリストを作る（元のデータをコピーする）時間も含まれています。`list.sort()` を使うとコピーはしないが、元のデータの並びが変わります。
- この実験では、`sorted()` は C 言語で書かれた速い処理で、線形探索は Python で書いた処理です。**実装のしかた**が損益分岐点にどう影響するか。
- データが途中で追加・削除される場合や、探索要求の分布が変わる場合、結論はどう変わりそうか。
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　探索アルゴリズムの拡張（Level 3・選択）

**この章の課題は選択です。** 取り組まなくても、第8章の必須の実験は実行できます。1 つ以上を選んで取り組むと、独自開発につなげやすくなります。

| 関数 | 仕様 |
| --- | --- |
| `lower_bound(a, key)` | 昇順の `a` で、**key 以上**になる最初の位置（0〜N）。すべて key より小さければ N |
| `upper_bound(a, key)` | 昇順の `a` で、**key より大きく**なる最初の位置（0〜N） |
| `range_search(a, low, high)` | low 以上 high 以下の値を、昇順のリストで返す（`low > high` なら `[]`）。境界を求めるのは O(log N)、K 件を取り出すので全体は **O(log N + K)** |
| `interpolation_search_count(a, key)` | 補間探索：値の大きさから位置を見積もる。`(添字, 探索回数)`。平均 O(log log N) は**値が一様に分布している**などの仮定のもとでの結果で、値が偏っていると最悪 O(N)。範囲の両端が同じ値のときは 0 で割らないようにする |
| `jump_search_count(a, key)` | ジャンプ探索：√N 個ずつ飛んで範囲を見つけ、その中を線形探索する。`(添字, 探索回数)`。幅を √N にしたとき最悪 O(√N) |

> `lower_bound` と `upper_bound` を使うと、重複した値の個数（`upper_bound − lower_bound`）が求められます。
> Python の `bisect.bisect_left`・`bisect_right` は結果の確認に使ってよいですが、自分で実装する関数の代わりに使わないでください。
> `bisect` で**挿入する位置を探す**のは O(log N) ですが、`list.insert` で実際に挿入すると後ろの要素を動かすので O(N) かかります（探すコストと挿入のコストを区別する）。
""")
task(3, "A1-L3-1（選択）", "二分探索の変形", '''
def lower_bound(a, key):
    """昇順の a で、key 以上になる最初の位置（0〜len(a)）を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "A1-L3-2（選択）", "二分探索の変形", '''
def upper_bound(a, key):
    """昇順の a で、key より大きくなる最初の位置（0〜len(a)）を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "A1-L3-3（選択）", "スライス", '''
def range_search(a, low, high):
    """昇順の a から、low 以上 high 以下の値のリストを返す"""
    # TODO: lower_bound・upper_bound を使う
    raise NotImplementedError("学生実装課題")
''')
task(3, "A1-L3-4（選択）", "補間", '''
def interpolation_search_count(a, key):
    """昇順の整数のリスト a を補間探索し、(添字 または -1, 調べた要素の個数) を返す"""
    # TODO: 範囲の両端の値が同じときに 0 で割らないようにする
    raise NotImplementedError("学生実装課題")
''')
task(3, "A1-L3-5（選択）", "ブロックと線形探索", '''
def jump_search_count(a, key):
    """昇順の a をジャンプ探索し、(添字 または -1, 調べた要素の個数) を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題。答えの確認には Python の bisect を使います）")
code("""
dup = [1, 3, 3, 3, 5, 8]
check("（選択）lower_bound", lambda: [lower_bound(dup, k) for k in [0, 1, 3, 4, 8, 9]], (), [bisect.bisect_left(dup, k) for k in [0, 1, 3, 4, 8, 9]])
check("（選択）upper_bound", lambda: [upper_bound(dup, k) for k in [0, 1, 3, 4, 8, 9]], (), [bisect.bisect_right(dup, k) for k in [0, 1, 3, 4, 8, 9]])
check("（選択）空のリスト", lambda: (lower_bound([], 3), upper_bound([], 3)), (), (0, 0))
check("（選択）重複の個数", lambda: upper_bound(dup, 3) - lower_bound(dup, 3), (), 3)
check("（選択）範囲検索 3〜6", range_search, (dup, 3, 6), [3, 3, 3, 5])
check("（選択）範囲検索 3〜5（high ちょうどの値も含む）", range_search, (dup, 3, 5), [3, 3, 3, 5])
check("（選択）範囲検索：該当なし・low > high", lambda: (range_search(dup, 6, 7), range_search(dup, 5, 3)), (), ([], []))
check("（選択）補間探索：見つかる・見つからない", lambda: (interpolation_search_count(searchdata.sorted_unique(100), 150)[0],
                                              interpolation_search_count(searchdata.sorted_unique(100), 151)[0]), (), (75, -1))
check("（選択）補間探索：すべて同じ値（0 で割らない）", lambda: interpolation_search_count([4, 4, 4], 4)[0] in (0, 1, 2), (), True)
check("（選択）ジャンプ探索", lambda: [jump_search_count(searchdata.sorted_unique(50), k)[0] for k in [0, 48, 98, 99, 200]], (), [0, 24, 49, -1, -1])
""")
md("""
**ハッシュ法（`set`・`dict`）との比較**（教員提供の比較。授業のハッシュ法とつながります）：
`set` の `in` は**平均的には**ほぼ一定の時間ですが、表を作る時間とメモリが必要で、ハッシュ値が衝突しやすい場合には遅くなることがあり、**範囲検索には向きません**。
「`set`・`dict` の探索は必ず O(1)」とは言えません。下の比較は、どちらも C で書かれた標準の処理どうしの比較です。前処理（表を作る・ソート）・メモリ・範囲検索への向き不向きも合わせて考察してください。
""")
code("""
def compare_hash():
    n = 100_000
    data = searchdata.shuffled_unique(n, seed=5)
    keys = searchdata.make_queries(data, 1000, "mixed", seed=6)
    table, t_build = searchbench.timed(lambda: set(data), repeat=3)
    ordered, t_sort = searchbench.timed(sorted, data, repeat=3)
    t_set = searchbench.time_queries(lambda s, k: k in s, table, keys)
    t_bisect = searchbench.time_queries(lambda a, k: bisect.bisect_left(a, k), ordered, keys)
    print(f"N = {n:,}：set を作る {t_build * 1e3:.2f} ms・1 回の in {t_set * 1e6:.3f} µs ／ "
          f"ソート {t_sort * 1e3:.2f} ms・1 回の bisect {t_bisect * 1e6:.3f} µs（どちらも C で書かれた標準の処理）")


compare_hash()
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　Benchmark と研究結果の整理

## 8.1 記録すべき実験条件

PC（CPU・メモリ）、OS、Python のバージョン、測定日／N・Q・探索要求の種類（`make_queries` の kind）・seed／データの種類（整列・未整列・重複）／
測定回数と代表値（中央値）／ソートの時間を含むか／比較した関数（探索回数を数える関数か）。

## 8.2 結果の整理の観点

| 観点 | 例 |
| --- | --- |
| 計算量 | 探索回数の増え方と O(N)・O(log N)、最悪の探索回数 ⌊log₂N⌋ + 1 |
| 実測値 | 1 回あたりの時間、N を 10 倍にしたときの比、ばらつき |
| 前処理 | ソートの時間、損益分岐点 Q\\*、予測と実測の差 |
| 条件 | 位置・成功と失敗・重複・探索要求の分布による違い |
| 限界 | 測定の誤差、PC の状態、Python と C の違い、データが変わる場合 |
| 再現性 | seed とデータの作り方、実験条件を書けば、ほかの人が同じ実験をできるか |
""")
md(f"{EXPERIMENT} 第5章・第6章の実験を、条件（`SIZES`・`QUERIES`・`STRATEGY_SIZES`・`Q_VALUES`・kind・seed）を変えて実行し、結果を表にまとめます。下のセルは結果を CSV に保存する例です（`results/` は Git で追跡しない設定です）。")
code("""
import csv


def save_rows(rows, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("保存しました:", path)


# 例：save_rows(rows, "results/growth.csv")   ← 自分の実験の rows を保存するときに使う
print("save_rows(rows, path) を用意しました。")
""")
md(f"""
{THINK}（必須。README またはレポートに書く）
- RQ1〜RQ4 に対する、チームの答え（根拠となる表・グラフを示す）。
- 理論値と実測値が一致した点・ずれた点と、その理由。
- 「どんな条件なら、どちらの探索方法（とデータ構造）を選ぶべきか」を、N・Q・データの変化・範囲検索の必要性などの条件ごとにまとめる。
""")

# ======================================================================
# 第9章
# ======================================================================
md("""
# 第9章　チーム独自開発（必須）

チームで**少なくとも 1 つの研究仮説**を立て、実装・比較実験・考察を行います。既存のコードを実行するだけでは、独自開発とはみなしません。

| 方向性の例 |
| --- |
| 探索条件（N・Q・データの変化）に応じた探索方法の自動選択器 |
| 線形探索・二分探索・ハッシュ法（`set`・`dict`）の比較（作る時間・探索の時間・メモリ・範囲検索への向き不向き） |
| よく探される値に適応する探索方法（よく使う値を前に移す など） |
| 架空の商品・書籍・顧客 ID の検索システム、価格の範囲検索 |
| 時系列データの区間検索、センサーデータのしきい値検索 |
| データの追加・削除の頻度と探索性能の関係（ソートを保つコスト） |
| 補間探索とデータの分布の関係、探索アルゴリズムの可視化ツール、時間とメモリのトレードオフ |

**企画書と報告に書くこと**：① 解決したい問題 ② 研究仮説 ③ 実装方法 ④ テスト ⑤ 実験条件 ⑥ 評価指標 ⑦ 結果 ⑧ 考察 ⑨ 限界と今後の課題

> 実在する人・顧客・学生の情報は使いません（`searchdata` などで合成データを作る）。

## 発表で説明すること

1. 線形探索・二分探索の原理と、探索回数の定義（RQ1）
2. N と探索回数・実行時間、理論値との比較（RQ2）
3. データ条件による違い（RQ3）
4. ソートを含めた探索戦略と損益分岐点（RQ4）
5. 探索方法の選び方と、独自開発（RQ5）
""")
md("**【教員提供コード】** 最後に、学生実装課題の状況をまとめて確かめます（必須 6 関数 ＋ 選択 5 関数。選択課題は未実装なら [未実装] と表示されます）。")
code("""
searchcheck.reset()
check("L1-1 seq_search_count", seq_search_count, ([5, 1, 5], 5), (0, 1))
check("L1-2 bin_search_count", bin_search_count, ([1, 3, 5, 7], 7), (3, 3))
check("L1-3 binary_worst_count", binary_worst_count, (16,), 5)
check("L2-1 search_stats", lambda: search_stats(seq_search_count, [1, 2], [2, 9])["total_count"], (), 4)
check("L2-2 strategy_total_times", strategy_total_times, (2, 3.0, 2.0, 1.0), (4.0, 5.0))
check("L2-3 break_even_queries", break_even_queries, (3.0, 2.0, 1.0), {"q_star": 3.0, "min_q": 4})
check("（選択）L3-1 lower_bound", lower_bound, ([1, 2, 2, 4], 2), 1)
check("（選択）L3-2 upper_bound", upper_bound, ([1, 2, 2, 4], 2), 3)
check("（選択）L3-3 range_search", range_search, ([1, 2, 2, 4], 2, 3), [2, 2])
check("（選択）L3-4 interpolation_search_count", lambda: interpolation_search_count([10, 20, 30], 20)[0], (), 1)
check("（選択）L3-5 jump_search_count", lambda: jump_search_count([10, 20, 30, 40], 40)[0], (), 3)
searchcheck.summary()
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
    parser = argparse.ArgumentParser(description="A-1 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir a1-search-algorithms --notebook main\n"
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
