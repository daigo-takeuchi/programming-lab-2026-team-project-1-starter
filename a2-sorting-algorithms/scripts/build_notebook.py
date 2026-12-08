"""統合 Notebook（A2_sorting_algorithms_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.a2_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- A-1 の build_notebook.py の仕組み（md/code/task/hints、セル ID の連番固定、指紋による上書き防止）を A-2 向けに書き直したもの。
- 学生実装課題のセルは「# 【学生実装課題：Level N】A2-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。

使い方（a2-sorting-algorithms ディレクトリで）:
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
OUTPUT = PROJECT_DIR / "A2_sorting_algorithms_starter.ipynb"
GENERATOR_KEY = "a2_generator"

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
# A-2：基本的なソートアルゴリズムの性能比較
## Sorting Algorithms：動作原理・計算量・入力データの特性・安定性・メモリ

プログラミング演習　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。**
> - **ソートアルゴリズムは、あなたが自分で実装します。** 学生が実装する関数は、すべてこの Notebook の中（「【学生実装課題】」のセル）にあります。`.py` ファイル（データ生成・動作確認・測定・図）は教員提供で、編集しません。
> - 学生が実装するソート関数の中では、`sorted()`・`list.sort()`・`heapq`・`bisect` などの並べかえの機能を**使いません**（正解の確認と、比較の対象としてだけ使います）。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　課題の概要と環境確認

## 0.1 研究の目的

ソート（整列）は、成績順の表示、価格順の一覧、二分探索の前処理など、多くの処理の土台です。
この課題では、基本的なソートアルゴリズムを**自分で実装**し、**データ数・入力データの並び方・重複**によって、
実行時間・比較回数・書き込み回数・メモリ・安定性がどう変わるかを実験で調べ、**どんな条件で、どのアルゴリズムを選ぶべきか**を考えます。

## 0.2 Research Question（RQ）

| RQ | 問い | 章 |
| --- | --- | --- |
| RQ1 データ数と計算量 | データ数 N が増えると、各アルゴリズムの実行時間と操作回数はどう増えるか | 第5章 実験 1・3 |
| RQ2 入力データの特性 | ランダム・整列済み・逆順・ほぼ整列済み・重複が多い・すべて同じ値で、性能はどう変わるか | 第5章 実験 2 |
| RQ3 理論計算量と実測 | 比較回数・書き込み回数・補助メモリ・実行時間には、どんな関係があるか。同じオーダーでも実測が違うのはなぜか | 第5章 実験 1・3・4・5 |
| RQ4 アルゴリズムの選択 | 入力の特性・安定性・メモリ・実行時間を考えると、どのアルゴリズムを選ぶのが合理的か | 第5章のまとめ・第7章 |

> 改訂前の A2 の必須の研究課題（3 つのソートの動作確認、N による時間の変化、ランダム・昇順・降順の比較、理論と実測の比較、グラフと考察）は、RQ1〜RQ3 に含まれています。
> 改訂前の発展課題（操作回数、改良版、Python 標準ソートとの比較、安定性）は、第5章の実験と第7章の独自研究に移しました。

## 0.3 Level と必須・選択

| Level | 内容 | 扱い | 章 |
| --- | --- | --- | --- |
| Level 1 | `bubble_sort`・`selection_sort`・`insertion_sort` | **必須 3** | 第3章 |
| Level 2 | `merge`・`merge_sort`・`partition`・`quick_sort`（分割統治と再帰） | **必須 4** | 第4章 |
| 実験 | 実験 1〜5（教員提供のコードが、あなたの関数を使って測る） | **必須** | 第5章 |
| Level 3 | `heap_sort`・`shell_sort`・`counting_sort`・`quick_sort_3way` | 選択（1 つ以上を推奨） | 第6章 |
| 独自研究 | チームで研究仮説を立て、実装・実験・考察する | **必須** | 第7章 |

**必須の関数は 7 個**です。必須の関数だけで、第5章の実験 1〜5 がすべて実行できます（選択の関数には依存しません）。

## 0.4 A1・C5 との違い

A1 は**探索**（探索回数・ソートを含めた探索戦略）、C5 は商品データの**管理**（検索・在庫・索引の維持）が中心です。
A2 は**ソートアルゴリズムそのもの**（動作原理・計算量・入力データの特性・安定性・メモリ）を詳しく比べます。

## 0.5 作業の進め方

説明を読む → 動きを**予測**する → TODO を実装する → そのセルを実行する → 下の【動作確認】セルを実行する → 直す → 実験する → 考察する

| 項目 | 内容 |
| --- | --- |
| 学生が編集する場所 | 【学生実装課題】セル、第7・8章の【記入欄】、独自研究のために追加するセル |
| 関数を直したとき | 直したセルを実行してから、【動作確認】セルと、その関数を使う実験を実行し直す |
| Kernel を再起動したとき | 「再起動」→「すべて実行」（学生実装課題のセルも実行し直さないと、関数が定義されない） |
| テスト | Notebook を保存（Ctrl+S）してから、ターミナルで `python -m unittest discover -s tests -v` |

## 0.6 チームでの進め方（例。固定しすぎない）

| 担当 | 3 人の例 | 4 人の場合 |
| --- | --- | --- |
| A | Level 1（第3章）と実験 2 | 同じ |
| B | Level 2（第4章）と実験 1・5 | 同じ |
| C | 操作回数・安定性・メモリ（実験 3・4）と独自研究の設計 | 同じ |
| D | — | Level 3（第6章）と独自研究の実装 |

**全員が何らかの形で実装・実験に関わるようにしましょう。** 同じ Notebook を複数人で同時に編集すると Git で衝突しやすいので、担当セルと統合担当者を決め、
小さな変更は main に直接 push してもかまいません。並行して作業するときは、branch を分け、Pull Request で確認してから統合する方法がおすすめです。独自研究の段階では、機能ごとに別の `.py` ファイルに分けてもかまいません。
コミットする前に実行結果を消し（「出力をすべてクリア」）、統合した後は「再起動」→「すべて実行」で確かめます。

## 0.7 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜3章（環境・基礎・Level 1） | 3〜5 時間 |
| 第4章（Level 2） | 3〜5 時間 |
| 第5章（実験 1〜5・考察） | 3〜5 時間 |
| 第6〜8章（Level 3・独自研究・まとめ） | チームの計画による |
""")
md("""
## 0.8 実行環境の確認

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code の「Python: Select Interpreter」） |
| **Jupyter Kernel** | この Notebook のセルを実行する Python（右上の「カーネルの選択（Select Kernel）」）。Interpreter とは別に選ぶ |
| **ipykernel** | その Python を Kernel として使うためのパッケージ |

| 表示 | 意味 | すること |
| --- | --- | --- |
| `[OK]` | 期待どおり | 次へ進む |
| `[NG]` | 結果が仕様と違う（並びが違う・要素が増減した・安定でない など） | 実装を直す |
| `[未実装]` | `NotImplementedError`（まだ TODO のまま） | 課題を実装する |
| `[スキップ]` | 実験に必要な関数がまだ未実装なので、実験を実行しなかった | 必要な関数を実装してから実行し直す |
| `[エラー]` | 予期しない例外（実装の誤り。RecursionError を含む）。種類・メッセージ・場所を表示する | 表示された場所を直す |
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
if not Path("sortdata.py").exists() and Path("a2-sorting-algorithms", "sortdata.py").exists():
    os.chdir("a2-sorting-algorithms")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing_files = [f for f in ["sortdata.py", "sortcheck.py", "sortbench.py", "sortviz.py", "visual_style.py", "data/tiny/mini_7.json"]
                 if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing_files else f"見つかりません {missing_files}")
found = importlib.util.find_spec("matplotlib") is not None
print(f"[確認] matplotlib: {'あり' if found else 'なし（図の代わりに文字で表示します）'}")
if not found:
    print("  → この Kernel の Python に入れるには、新しいセルで  %pip install matplotlib  を実行します")
print("[確認] 再帰の上限 sys.getrecursionlimit():", sys.getrecursionlimit(), "（この課題では変更しません）")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import math

import sortbench
import sortcheck
import sortdata
import sortviz
from sortcheck import check, check_raises, check_sort, check_stable, check_state, run_if_implemented

FONT = sortviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("準備ができました。図の日本語表示:", "あり" if sortviz.label("あ", "") else "なし（英語で表示します）")
""")
md("**【学生実装課題の準備】** 学生実装課題のセルの前に実行します（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
# 学生のソート関数の中では、sorted()・list.sort()・heapq・bisect を使いません（比較・交換・書き込みを自分で書く）。
import random
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　ソートアルゴリズムの基礎

**学修目標**：比較ソート・計算量・安定性・in-place と out-of-place の意味を説明できる。

## 1.1 ソートと比較ソート

ソートは、データを決まった順序（この課題では**昇順**）に並べ替える処理です。
要素どうしを `<`・`>` で**比較**して順序を決める方法を**比較ソート**といいます（バブル・選択・挿入・マージ・クイック・ヒープ・シェル）。
計数ソート（counting sort）は、値そのものを数える**比較しない**ソートです（第6章）。

## 1.2 この課題で数える操作（`sortbench.count_operations` が自動で数えます）

| 指標 | 定義 |
| --- | --- |
| 比較回数 | リストの**要素どうし**の比較（`<`・`<=`・`>`・`>=`・`==`・`!=`）の回数。添字どうしの比較（`i < n` など）は数えない |
| 書き込み回数 | **ソートしているリスト `a` への代入**の回数。`a[i] = x` は 1 回、`a[lo:hi] = 新しいリスト` はその長さの回数。一時変数への代入、補助リストへの追加は数えない |
| 交換回数 | 交換 `a[i], a[j] = a[j], a[i]` は**書き込み 2 回**。交換だけで並べるアルゴリズムでは「交換回数 ＝ 書き込み回数 ÷ 2」。挿入ソートの「ずらす」やマージの書き戻しは交換ではない |

数えるために要素を「数える箱」に入れるので、数えながら測った時間は普通の時間とは比べません（第5章で分けて測ります）。

## 1.3 計算量・安定性・in-place

| 言葉 | 意味 |
| --- | --- |
| 時間計算量 | N が大きくなったときの、操作回数の増え方（最良・平均・最悪を区別する）。実測時間そのものではない |
| 空間計算量 | 入力のほかに必要な**補助領域**（補助リスト・再帰の深さ）の増え方 |
| 安定（stable） | **同じキー**の要素の元の順番が、並べた後も保たれること。整数だけを並べた結果からは判定できない（第5章 実験 4） |
| in-place | 入力のリスト自体を並べ替える（戻り値は `None`）。例：`list.sort()` |
| out-of-place | 新しいリストを作って返す（入力は変えない）。例：`sorted()` |

**この課題の関数の約束**：Level 1・2 とヒープ・シェル・3-way クイックソートは **in-place**（引数のリスト `a` を並べ替え、`None` を返す）。
`merge` と `counting_sort` は **out-of-place**（新しいリストを返し、引数を変えない）。
`merge_sort` は結果を `a` に書き戻すので in-place の形ですが、途中で**補助リスト（O(N)）**を使います（補助領域を使わない、という意味の in-place ではありません）。
""")
md(f"""
{PREDICT} `sorted(x)` と `x.sort()` の違いを確かめます。下のセルを実行する前に、`result` と `x` がどうなるかを予測してください。
""")
md(TEACHER)
code("""
x = [3, 1, 2]
result = sorted(x)
print("sorted(x) の結果:", result, "／ x:", x)
result = x.sort()
print("x.sort() の戻り値:", result, "／ x:", x)
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　データの準備

**学修目標**：入力データの種類（並び方・重複）を区別し、同じ条件の入力を再現できる。

| kind | 内容 |
| --- | --- |
| `random` | ランダムな順（値は重複なし） |
| `sorted` | 昇順（`random` と**同じ値の集まり**） |
| `reversed` | 降順（同じ値の集まり） |
| `nearly_sorted` | 昇順の列に、**隣どうしの交換**を N × 5% 回行ったもの（同じ値の集まり） |
| `few_unique` | 値の種類が N/10 しかない（重複が多い。上の 4 つとは別の値の集まり） |
| `all_equal` | すべて同じ値 |
| `runs` | 昇順の区間が 4 つ（発展） |

- **並び方の実験**（random・sorted・reversed・nearly_sorted）は、同じ値の集まりを並べ替えただけなので、並び方の影響だけを比べられます。
- **重複の実験**（few_unique・all_equal）は値の集まりが違うので、並び方の実験とは分けて考えます。
- 乱れの程度は**転倒数**（i < j で a[i] > a[j] となる組の数）で表せます（`sortdata.inversions`）。隣どうしの交換 1 回で転倒数は 1 だけ変わるので、nearly_sorted の転倒数は交換の回数**以下**です（交換回数と転倒数は同じではありません）。
- 同じ n・kind・seed なら、毎回同じデータです（`sortdata.make_values(n, kind, seed)`）。
""")
md(TEACHER)
code("""
for name in sortdata.TINY_NAMES:
    print(f"{name:>14}: {sortdata.load_tiny(name)}")
print()
for kind in sortdata.KINDS:
    v = sortdata.make_values(12, kind, seed=1)
    print(f"{kind:>14}: {v}   転倒数 {sortdata.inversions(v)}")
print()
print("同じ値の集まりか（random と sorted）:", sorted(sortdata.make_values(1000, "random", 1)) == sortdata.make_values(1000, "sorted", 1))
v = sortdata.make_values(1000, "nearly_sorted", seed=1)
print(f"nearly_sorted（N = 1,000）：隣どうしの交換 {round(1000 * sortdata.NEARLY_SORTED_RATE)} 回、転倒数 {sortdata.inversions(v)}")
sortviz.show_array(sortdata.make_values(60, "nearly_sorted", seed=3), "nearly_sorted (N = 60)")
sortviz.show_array(sortdata.make_values(60, "runs", seed=3), "runs (N = 60)");
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　Level 1：基本的なソートアルゴリズム（必須）

**学修目標**：バブル・選択・挿入ソートを、比較・交換・ずらしを自分で書いて実装し、操作回数を理論と比べられる。

**3 つの関数の共通の仕様**

- 入力：比較できる要素のリスト `a`（整数、負の数、重複、`sortdata.Record` など）。空・1 件でもよい
- 処理：`a` 自体を**昇順**に並べ替える（**in-place**）。戻り値は `None`。要素を増やしたり減らしたりしない
- 使わないもの：`sorted()`・`list.sort()`・`min()`・`max()`・`list.insert`・`list.pop` など（`a` への代入と交換で並べる）

## 3.1 A2-L1-1　`bubble_sort(a)`：バブルソート（単純交換ソート）

- 隣どうしを比べ、**左のほうが大きい（`>`）ときだけ**交換することをくり返す
- 1 回の走査（パス）で、未整列の部分の最大値（または最小値）が端に確定する。パスは N − 1 回
- **早期終了はしない**（交換がなくても N − 1 回のパスを行う）。比較回数は並び方によらず **N(N−1)/2**、交換回数は転倒数と同じ
- 安定であること（同じ値どうしは交換しない）
- 早期終了をつけた版との比較は、独自研究の候補 A です
""")
task(1, "A2-L1-1", "二重ループ・隣どうしの交換", '''
def bubble_sort(a):
    """a を昇順に並べ替える（in-place、戻り値 None）。早期終了なし、安定"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 3.2 A2-L1-2　`selection_sort(a)`：選択ソート（単純選択ソート）

- 未整列の部分から**最小値の位置**を探し（同じ最小値が複数あれば**最初のもの**）、未整列の部分の先頭と交換する
- 最小値の位置を探すのに `min()` を使わない。比較回数は並び方によらず **N(N−1)/2**、交換は最大 N − 1 回
- 位置が同じときに交換するかどうかは自由（書き込み回数は最大 2(N − 1)）
- 安定である必要はない（安定でないことがある）
""")
task(1, "A2-L1-2", "最小値の位置を探す・交換", '''
def selection_sort(a):
    """a を昇順に並べ替える（in-place、戻り値 None）。最小値を選んで先頭と交換する"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 3.3 A2-L1-3　`insertion_sort(a)`：挿入ソート（単純挿入ソート）

- 先頭から整列済みの部分を広げる。次の要素 x を取り出し、**x より大きい（`>`）要素を 1 つずつ右へずらし**、空いた位置に x を書く
- 交換ではなく「ずらす」（書き込み 1 回ずつ）。ずらす回数の合計は転倒数と同じ
- 整列済みの入力では比較は N − 1 回（O(N)）、逆順では N(N−1)/2 回（O(N²)）
- 安定であること（等しい要素は追い越さない）
""")
task(1, "A2-L1-3", "while 文・要素をずらす", '''
def insertion_sort(a):
    """a を昇順に並べ替える（in-place、戻り値 None）。大きい要素を右へずらして挿入する、安定"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "3 つとも二重ループです。バブルは「隣どうし」、選択は「最小値の位置」、挿入は「取り出した値より大きいものを右へずらす」がポイントです。比較に `>` を使うか `>=` を使うかで、安定かどうかが変わります。",
    "`for i in range(n - 1):`、`a[i], a[j] = a[j], a[i]`（交換）、`while k > 0 and ...:`、`x = a[i]`（一時変数）。",
    """
    bubble_sort：パスを N−1 回くり返す。各パスで、まだ確定していない範囲の隣どうしを比べ、左が大きければ交換する
    selection_sort：先頭から順に、未整列の部分の最小値の位置を記録しながら探し、見つけた位置と未整列の先頭を交換する
    insertion_sort：2 番目から順に、その値を一時変数に取り出す → 左隣がその値より大きい間、左隣を 1 つ右へ写す
                    → 止まった位置に取り出した値を書く
    """)
md(CHECK)
code("""
LEVEL1 = [("bubble", lambda: bubble_sort), ("selection", lambda: selection_sort), ("insertion", lambda: insertion_sort)]


def sort_cases():
    return [("mini_7", sortdata.load_tiny("mini_7")), ("空", []), ("1 件", [42]), ("2 件（逆）", [2, 1]),
            ("重複", sortdata.load_tiny("duplicates_12")), ("負の数", sortdata.load_tiny("negatives_10")),
            ("逆順", sortdata.load_tiny("reversed_8")), ("すべて同じ", sortdata.load_tiny("same_6")),
            ("ランダム 50", sortdata.make_values(50, "random", 9))]


for name, get in LEVEL1:
    for label, values in sort_cases():
        check_sort(f"{name}：{label}", lambda a, get=get: get()(a), values)
check_stable("bubble：安定（同じ点数の順番を保つ）", lambda a: bubble_sort(a), sortdata.score_records())
check_stable("insertion：安定（同じ点数の順番を保つ）", lambda a: insertion_sort(a), sortdata.score_records())
check("bubble：比較 N(N−1)/2・交換＝転倒数（N = 30）", lambda: sortbench.count_operations(bubble_sort, sortdata.make_values(30, "random", 2)), (),
      predicate=lambda c: c["comparisons"] == 30 * 29 // 2 and c["writes"] == 2 * sortdata.inversions(sortdata.make_values(30, "random", 2)))
check("selection：比較 N(N−1)/2・書き込み 2(N−1) 以下", lambda: sortbench.count_operations(selection_sort, sortdata.make_values(30, "reversed", 2)), (),
      predicate=lambda c: c["comparisons"] == 435 and c["writes"] <= 58)
check("insertion：整列済みなら比較 N−1 回", lambda: sortbench.count_operations(insertion_sort, sortdata.make_values(30, "sorted", 2))["comparisons"], (), 29)
check("insertion：逆順なら比較 N(N−1)/2 回", lambda: sortbench.count_operations(insertion_sort, sortdata.make_values(30, "reversed", 2))["comparisons"], (), 435)
""")
md(f"""
{THINK}
- `[8, 3, 5, 1]` を 3 つのアルゴリズムで並べるとき、1 回のパス（または 1 回の挿入）ごとにリストがどう変わるかを紙に書き、比較回数と書き込み回数を数えて、`sortbench.count_operations` の結果と比べる。
- バブルソートの比較で `>` の代わりに `>=` を使うと、結果と安定性はどうなるか。
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　Level 2：効率的なソートアルゴリズム（必須）

**学修目標**：分割統治と再帰で、マージソートとクイックソートを実装し、終了条件・再帰の範囲・補助領域を説明できる。

**範囲の約束**：`merge_sort(a, lo, hi)`・`quick_sort(a, lo, hi)`・`partition(a, lo, hi)` は、`a[lo:hi]`（lo 以上 hi **未満**）の範囲だけを扱い、その外は変えない。
`hi` を省略すると `len(a)`。範囲の要素が 1 個以下なら、何もしない（**再帰の終了条件**）。

## 4.1 A2-L2-1　`merge(left, right)`：マージ（out-of-place）

- 昇順の 2 つのリストから、すべての要素を含む昇順の**新しいリスト**を返す（`left`・`right` は変えない）
- **安定**：同じ値なら `left` の要素を先にする（`right[j] < left[i]` のときだけ `right` から取る）
- 片方が空になったら、もう片方の残りをすべて後ろにつける。比較回数は len(left) + len(right) − 1 以下

## 4.2 A2-L2-2　`merge_sort(a, lo=0, hi=None)`：マージソート

- 範囲を中央 `mid = (lo + hi) // 2` で 2 つに分け、それぞれを `merge_sort` で並べ、**`merge` で 1 つにして `a[lo:hi]` に書き戻す**（in-place の形、戻り値 None）
- 安定。比較・書き込みは O(N log N)（N が 2 のべき乗なら、書き込みはちょうど N log₂N 回）。補助リストのために O(N) の領域を使う
""")
task(2, "A2-L2-1", "2 つの添字・残りの処理", '''
def merge(left, right):
    """昇順の left と right をまとめた、昇順の新しいリストを返す（安定：同じ値は left を先に）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "A2-L2-2", "分割統治・再帰・終了条件", '''
def merge_sort(a, lo=0, hi=None):
    """a[lo:hi] を昇順に並べ替える（in-place の形、戻り値 None）。merge を使い、安定"""
    # TODO: hi が None なら len(a) にする
    raise NotImplementedError("学生実装課題")
''')
md("""
## 4.3 A2-L2-3　`partition(a, lo, hi)`：分割（Lomuto 方式）

- **pivot（基準）は範囲の末尾の要素 `a[hi - 1]`**。pivot **より小さい**要素を範囲の左側に集め、最後に pivot をその直後に置いて、**pivot の位置 p** を返す
- 終わった後：`a[lo:p]` はすべて pivot 未満、`a[p]` は pivot、`a[p+1:hi]` はすべて pivot 以上。範囲の外は変えない
- 比較回数は範囲の長さ − 1 回（pivot と他の要素をそれぞれ 1 回比べる）

## 4.4 A2-L2-4　`quick_sort(a, lo=0, hi=None)`：クイックソート

- `partition` で分け、pivot の**左側 `[lo, p)` と右側 `[p+1, hi)`** をそれぞれ `quick_sort` で並べる（pivot 自身は含めない）。in-place、戻り値 None
- 末尾を pivot にするので、**整列済み・逆順・すべて同じ値**の入力では分割が偏り、比較は O(N²)、**再帰の深さは N** になる（Python の再帰の上限は約 1,000 なので、N が大きいと `RecursionError`）
- 安定ではない。`sys.setrecursionlimit` で上限を上げて回避しないこと（pivot の改良・3-way 分割は第6章・第7章）
""")
task(2, "A2-L2-3", "Lomuto の分割・境界", '''
def partition(a, lo, hi):
    """a[hi-1] を pivot として a[lo:hi] を分け、pivot の位置を返す（左は pivot 未満、右は pivot 以上）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "A2-L2-4", "分割統治・再帰の範囲", '''
def quick_sort(a, lo=0, hi=None):
    """a[lo:hi] を昇順に並べ替える（in-place、戻り値 None）。partition を使う"""
    # TODO: hi が None なら len(a) にする
    raise NotImplementedError("学生実装課題")
''')
hints(
    "どちらも「範囲を小さな問題に分け、同じ関数で解いて、組み合わせる」分割統治です。まず終了条件（範囲の要素が 1 個以下）を書きます。マージは 2 つの先頭どうしを比べて小さいほうを取り出し、パーティションは「pivot より小さい要素を置く位置」を 1 つの変数で管理します。",
    "`while i < len(left) and j < len(right):`、`out.append(...)`、`left[i:]`（残り）、`a[lo:mid]`（範囲のコピー）、`a[lo:hi] = ...`（書き戻し）、`return p`。",
    """
    merge：2 つの添字を 0 にする → 両方に要素が残っている間、小さいほう（同じなら左）を結果に加えて添字を進める → 残りを加える
    merge_sort：範囲が 1 個以下なら終わり → 中央で分ける → 左右をそれぞれ並べる → 2 つの範囲をマージした結果を範囲に書き戻す
    partition：pivot を範囲の末尾から読む → 「小さい要素を置く位置」を範囲の先頭にする
               → 末尾の 1 つ前まで順に見て、pivot より小さければその位置と交換して位置を進める → 最後に pivot を位置へ移す
    quick_sort：範囲が 1 個以下なら終わり → 分割して pivot の位置を得る → pivot の左と右をそれぞれ並べる
    """)
md(CHECK)
code("""
check("merge：基本", merge, ([1, 4, 6], [2, 3, 7, 9]), [1, 2, 3, 4, 6, 7, 9])
check("merge：片方が空・両方が空", lambda: (merge([], [2, 5]), merge([1, 3], []), merge([], [])), (), ([2, 5], [1, 3], []))
check("merge：残りをすべて後ろにつける", merge, ([5, 6, 7], [1]), [1, 5, 6, 7])
check("merge：重複・負の数", merge, ([-3, 2, 2], [-3, 0, 2]), [-3, -3, 0, 2, 2, 2])
check("merge：安定（同じ点数は left が先）", lambda: [r.tag for r in merge([sortdata.Record(1, "L1"), sortdata.Record(2, "L2")],
                                                                  [sortdata.Record(1, "R1"), sortdata.Record(2, "R2")])], (), ["L1", "R1", "L2", "R2"])
for label, values in sort_cases():
    check_sort(f"merge_sort：{label}", lambda a: merge_sort(a), values)
check_stable("merge_sort：安定", lambda a: merge_sort(a), sortdata.score_records())
check_state("merge_sort：範囲 a[2:6] だけを並べる", merge_sort, lambda: ([9, 8, 7, 3, 1, 2, 0, -1], 2, 6), lambda r, a: a[0] == [9, 8, 1, 2, 3, 7, 0, -1])
check("merge_sort：N = 64 で書き込み 64 × 6 回", lambda: sortbench.count_operations(merge_sort, sortdata.make_values(64, "random", 3))["writes"], (), 384)
check_state("partition：pivot 4 の位置と左右", partition, lambda: ([7, 2, 9, 1, 5, 4], 0, 6),
            lambda p, a: p == 2 and a[0][p] == 4 and sorted(a[0][:p]) == [1, 2] and sorted(a[0][p + 1:]) == [5, 7, 9])
check_state("partition：範囲の外を変えない", partition, lambda: ([100, 3, 1, 2, -100], 1, 4),
            lambda p, a: a[0][0] == 100 and a[0][4] == -100 and p == 2 and a[0][1:4] == [1, 2, 3])
check_state("partition：pivot が最小・最大", lambda: (partition([5, 6, 1], 0, 3), partition([1, 2, 9], 0, 3)), (), lambda r, a: r == (0, 2))
check_state("partition：同じ値（pivot 以上は右へ）", partition, lambda: ([3, 3, 3], 0, 3), lambda p, a: p == 0)
check("partition：比較は範囲の長さ − 1 回", lambda: sortbench.count_operations(lambda a: (partition(a, 0, len(a)), None)[1], list(range(20, 0, -1)))["comparisons"], (), 19)
for label, values in sort_cases():
    check_sort(f"quick_sort：{label}", lambda a: quick_sort(a), values)
check_state("quick_sort：範囲 a[1:5] だけを並べる", quick_sort, lambda: ([9, 4, 3, 2, 1, 0], 1, 5), lambda r, a: a[0] == [9, 1, 2, 3, 4, 0])
check("quick_sort：整列済み N = 100 は比較 N(N−1)/2 回（最悪の場合）",
      lambda: sortbench.count_operations(quick_sort, sortdata.make_values(100, "sorted", 1))["comparisons"], (), 4950)
""")
md(f"""
{THINK}
- マージソートの再帰の深さはどのくらいか（N = 1,000 なら？）。クイックソートの再帰の深さは、入力によってどう変わるか。
- `merge` で `<=` と `<` のどちらを使うかで、安定性はどう変わるか。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　性能評価（実験 1〜5：必須）

## 5.1 理論計算量（この課題の実装の場合）

| アルゴリズム | 最良 | 平均 | 最悪 | 補助領域 | 安定 |
| --- | --- | --- | --- | --- | --- |
| バブル（早期終了なし） | O(N²) | O(N²) | O(N²) | O(1) | 安定 |
| バブル（早期終了あり、独自研究 A） | O(N)（整列済み） | O(N²) | O(N²) | O(1) | 安定 |
| 選択 | O(N²)（比較は常に N(N−1)/2） | O(N²) | O(N²) | O(1) | 安定ではない |
| 挿入 | O(N)（整列済み） | O(N²) | O(N²) | O(1) | 安定 |
| マージ | O(N log N) | O(N log N) | O(N log N) | O(N)（補助リスト）＋ 再帰 O(log N) | 安定 |
| クイック（末尾 pivot） | O(N log N) | O(N log N) | O(N²)（整列済み・逆順・同じ値） | 再帰の深さ 平均 O(log N)・最悪 O(N) | 安定ではない |
| ヒープ（選択） | O(N log N) | O(N log N) | O(N log N) | O(1) | 安定ではない |
| 計数（選択） | O(N + K) | O(N + K) | O(N + K) | O(N + K)（K は値の範囲の大きさ） | 安定にできる |

- この表は**理論**（操作回数の増え方）です。Python の実行時間は、1 回の操作の重さ・メモリの使い方・インタープリタの仕組みにも左右されます。
- クイックソートの補助領域は、分割の方式・再帰の深さ・新しいリストを作るかどうかによって変わります（この課題の実装は、リストを作らず、再帰の深さだけを使う）。

## 5.2 測定のルール（`sortbench.time_sort`）

**同じ入力**をすべてのアルゴリズムに使う／**毎回、未整列のコピー**を測定の外で作る／測るのは**ソート関数の呼び出しだけ**（関数の中の補助リストの作成は含む）／
**正しさの確認・print・グラフは測定の外**／`time.perf_counter` で**複数回**測り、**中央値**を使う（最小・最大も見る）／最初に 1 回、測らずに実行する（ウォームアップ）／
固定の seed。とても短い処理では、時計を読む時間の影響が相対的に大きくなるので、N が小さい点は注意して読みます。
**操作回数の測定（数える箱を使う）と時間の測定は分けます。** 違う PC の時間は直接比べません。

**安全な N の上限**（`sortbench.check_size`）：O(N²) の 3 つは 3,000 まで、そのほかは 30,000 まで（大きい N は `allow_large=True` を明示したときだけ）。
""")
md(f"{TEACHER} 実験で使う関数をまとめます（未実装の関数があると、その関数を使う実験は [スキップ] になります）。")
code("""
SORTS = {"bubble": lambda a: bubble_sort(a), "selection": lambda a: selection_sort(a), "insertion": lambda a: insertion_sort(a),
         "merge": lambda a: merge_sort(a), "quick": lambda a: quick_sort(a)}
FAST = ["merge", "quick"]
BUILTIN = {"list.sort": sortbench.python_list_sort}
NAMES = {"bubble": "bubble_sort", "selection": "selection_sort", "insertion": "insertion_sort", "merge": "merge_sort", "quick": "quick_sort"}
RESULTS = {}


def require_all():
    \"\"\"必須の 7 関数が使えるか（未実装なら NotImplementedError を出して、実験を [スキップ] にする）\"\"\"
    for name, f in SORTS.items():
        f([2, 1])
    merge([1], [2])
    partition([2, 1], 0, 2)


def measure(sort_name, values, repeat=3):
    sortbench.check_size(NAMES.get(sort_name, sort_name), len(values))
    func = SORTS.get(sort_name) or BUILTIN[sort_name]
    r = sortbench.time_sort(func, values, repeat=repeat)
    if r["error"] is None and not r["correct"]:
        raise ValueError(f"{sort_name} の結果が正しくありません。第3・4章の関数を直してから測ってください。")
    return r


def ms(r, label):
    \"\"\"time_sort の結果をミリ秒に。RecursionError などで測定値がないときは [記録] と表示して None（表では -）\"\"\"
    if r["error"]:
        print(f"[記録] {label}：{r['error']}")
        return None
    return r["median"] * 1e3


print("SORTS:", list(SORTS), "／ 比較の対象:", list(BUILTIN))
""")
md(f"""
## 実験 1：データ数 N と実行時間（RQ1・RQ3）

{EXPERIMENT} ランダムな入力（seed 固定）、各 3 回の中央値。**共通の範囲 N = 100〜2,000** では 5 つのアルゴリズムと `list.sort()` を直接比べ、
**N = 3,000〜30,000** はマージ・クイック・`list.sort()` だけを測ります（O(N²) の 3 つは、この範囲では測りません）。
破線は、最初の点に合わせた**参考の曲線**（N² と N log N）で、実測値ではありません。
""")
code("""
EXP1_COMMON = [100, 300, 1_000, 2_000]          # 【実験条件】5 つのアルゴリズムを直接比べる範囲
EXP1_FAST = [3_000, 10_000, 30_000]             # 【実験条件】O(N log N) のアルゴリズムと list.sort だけ


def experiment1():
    require_all()
    rows = []
    for n in EXP1_COMMON + EXP1_FAST:
        values = sortdata.make_values(n, "random", seed=2026)
        row = {"N": n}
        for name in list(SORTS) + list(BUILTIN):
            if n in EXP1_FAST and name not in FAST + list(BUILTIN):
                row[f"{name}_ms"] = None                    # 測っていない（表は -、グラフには描かない）
                continue
            row[f"{name}_ms"] = ms(measure(name, values), f"{name}・N = {n:,}")
        rows.append(row)
    RESULTS["exp1"] = rows
    sortbench.print_table(rows)
    ns = [r["N"] for r in rows]
    series = {name: (ns, [r[f"{name}_ms"] for r in rows]) for name in list(SORTS) + list(BUILTIN)}
    b0, m0 = rows[0]["bubble_ms"], rows[0]["merge_ms"]
    n0 = ns[0]
    series[sortviz.label("参考 N²（bubble の最初の点に合わせた）", "reference N^2")] = (EXP1_COMMON, [b0 * (n / n0) ** 2 for n in EXP1_COMMON])
    series[sortviz.label("参考 N log N（merge の最初の点に合わせた）", "reference N log N")] = (ns, [m0 * (n * math.log2(n)) / (n0 * math.log2(n0)) for n in ns])
    sortviz.plot_curves(series, xlabel="N", ylabel=sortviz.label("実行時間 [ms]（中央値）", "time [ms] (median)"),
                        title=sortviz.label("実験1：N と実行時間（両対数軸）", "Exp.1 time vs N (log-log)"), logx=True, logy=True)
    sortviz.plot_curves({name: (EXP1_COMMON, [r[f"{name}_ms"] for r in rows if r["N"] in EXP1_COMMON]) for name in list(SORTS) + list(BUILTIN)},
                        xlabel="N", ylabel=sortviz.label("実行時間 [ms]（中央値）", "time [ms] (median)"),
                        title=sortviz.label("実験1：共通の範囲（線形軸）", "Exp.1 common range (linear)"))


run_if_implemented(experiment1)
""")
md(f"""
{THINK}（必須）N が 2 倍・10 倍になったとき、各アルゴリズムの時間は約何倍になったか。O(N²)・O(N log N) と比べる。同じ O(N²) の 3 つで時間が違うのはなぜか（1 回の操作の重さ、交換とずらしの違いなど）。
""")
md(f"""
## 実験 2：入力データの特性（RQ2）

{EXPERIMENT} N = 500（クイックソートの再帰が深くなっても上限を超えない大きさ）、7 種類の入力、各 5 回の中央値。
**並び方の実験**（random・sorted・reversed・nearly_sorted は同じ値の集まり）と**重複の実験**（few_unique・all_equal）を分けて読みます。
""")
code("""
EXP2_N = 500
EXP2_KINDS = sortdata.ORDER_KINDS + sortdata.DUPLICATE_KINDS + sortdata.EXTRA_KINDS


def experiment2():
    require_all()
    rows = []
    for kind in EXP2_KINDS:
        values = sortdata.make_values(EXP2_N, kind, seed=7)
        row = {"kind": kind, "inversions": sortdata.inversions(values)}
        for name in list(SORTS) + list(BUILTIN):
            row[f"{name}_ms"] = ms(measure(name, values, repeat=5), f"{name}・{kind}")
        rows.append(row)
    RESULTS["exp2"] = rows
    sortbench.print_table(rows)
    sortviz.plot_bars(EXP2_KINDS, {name: [r[f"{name}_ms"] for r in rows] for name in list(SORTS) + list(BUILTIN)},
                      xlabel=sortviz.label("入力の種類", "input kind"), ylabel=sortviz.label("実行時間 [ms]", "time [ms]"),
                      title=sortviz.label(f"実験2：入力の特性（N = {EXP2_N}）", f"Exp.2 input kinds (N = {EXP2_N})"), logy=True)


run_if_implemented(experiment2)
""")
md(f"""
{THINK}（必須）
- 挿入ソートは nearly_sorted・sorted でなぜ速いか（転倒数と結びつける）。選択ソートは並び方の影響を受けたか。
- クイックソート（末尾 pivot）は sorted・reversed・all_equal でどうなったか。few_unique ではどうか。pivot の選び方や分割の方式（3-way）で、何が変わりそうか。
- どのアルゴリズムが「いつも最速」とは限りません。条件ごとに、何が速さを決めているかを説明する。
""")
md(f"""
## 実験 3：操作回数（RQ1・RQ3）

{EXPERIMENT} 比較回数と書き込み回数を数えます（**時間は測りません**）。N = 8〜512 のランダムな入力と、N = 256 の入力の種類ごと。
理論値 N(N−1)/2 と N log₂N を並べて表示します（理論値は計算した値で、測定値ではありません）。
""")
code("""
EXP3_SIZES = [8, 16, 32, 64, 128, 256, 512]


def experiment3():
    require_all()
    rows = []
    for n in EXP3_SIZES:
        values = sortdata.make_values(n, "random", seed=11)
        row = {"N": n, "theory_N(N-1)/2": n * (n - 1) // 2, "theory_Nlog2N": round(n * math.log2(n)),
               "inversions": sortdata.inversions(values)}
        for name, f in SORTS.items():
            c = sortbench.count_operations(f, values)
            if not c["correct"]:
                raise ValueError(f"{name} の結果が正しくありません。")
            row[f"{name}_cmp"] = c["comparisons"]
            row[f"{name}_wr"] = c["writes"]
        rows.append(row)
    RESULTS["exp3"] = rows
    sortbench.print_table(rows, ["N", "theory_N(N-1)/2", "theory_Nlog2N", "inversions"] + [f"{s}_cmp" for s in SORTS])
    print()
    sortbench.print_table(rows, ["N", "inversions"] + [f"{s}_wr" for s in SORTS])
    ns = [r["N"] for r in rows]
    series = {name: (ns, [r[f"{name}_cmp"] for r in rows]) for name in SORTS}
    series[sortviz.label("理論 N(N−1)/2", "theory N(N-1)/2")] = (ns, [r["theory_N(N-1)/2"] for r in rows])
    series[sortviz.label("理論 N log₂N", "theory N log2 N")] = (ns, [r["theory_Nlog2N"] for r in rows])
    sortviz.plot_curves(series, xlabel="N", ylabel=sortviz.label("比較回数", "comparisons"),
                        title=sortviz.label("実験3：比較回数（ランダム）", "Exp.3 comparisons"), logx=True, logy=True)
    by_kind = []
    for kind in EXP2_KINDS:
        values = sortdata.make_values(256, kind, seed=11)
        row = {"kind": kind, "inversions": sortdata.inversions(values)}
        for name, f in SORTS.items():
            c = sortbench.count_operations(f, values)
            row[f"{name}_cmp"], row[f"{name}_wr"] = c["comparisons"], c["writes"]
        by_kind.append(row)
    print("\\nN = 256、入力の種類ごと（cmp：比較、wr：書き込み）")
    sortbench.print_table(by_kind)


run_if_implemented(experiment3)
""")
md(f"""
{THINK}（必須）
- バブルソートの書き込み回数 ÷ 2（交換回数）と、挿入ソートの書き込み回数は、転倒数とどんな関係にあるか。
- 比較回数と書き込み回数の比は、アルゴリズムによってどう違うか。実験 1 の時間の順位は、どちらの回数でよく説明できるか（できない部分は何によるか）。
- マージソートを「交換回数」だけで評価できないのはなぜか。
""")
md(f"""
## 実験 4：安定性とメモリ（RQ3・RQ4）

{EXPERIMENT} **安定性**：同じキー（点数）の `Record` の元の順番が保たれるか。整数だけの結果からは判定できません。
安定でないアルゴリズムでも、入力によっては**たまたま**順番が保たれることがあるので、いくつかの入力で確かめます。

**メモリ**：`tracemalloc` で、ソート中に Python が確保したメモリのピーク（N = 2,000、入力のコピーは測定の外）。
これは**プロセス全体のメモリではありません**。再帰の呼び出しに使うスタックなど、tracemalloc が追えないものは含まれません。時間の測定とは別に行います。
""")
code("""
def experiment4():
    require_all()
    stab = []
    for name, f in list(SORTS.items()) + [("list.sort", sortbench.python_list_sort)]:
        kept = 0
        trials = [sortdata.score_records()] + [sortdata.make_records(60, n_keys=4, seed=s) for s in range(5)]
        for records in trials:
            data = list(records)
            f(data)
            kept += [r.tag for r in data] == [r.tag for r in sorted(records)]
        stab.append({"algorithm": name, "stable_trials": f"{kept}/{len(trials)}"})
    print("安定性（同じキーの順番が保たれた入力の数）")
    sortbench.print_table(stab)
    mem = []
    values = sortdata.make_values(2_000, "random", seed=5)
    for name in list(SORTS) + list(BUILTIN) + ["sorted()"]:
        func = sortbench.python_sorted if name == "sorted()" else (SORTS.get(name) or BUILTIN[name])
        mem.append({"algorithm": name, "peak_KB": sortbench.peak_memory(func, values, in_place=(name != "sorted()")) / 1024})
    RESULTS["exp4"] = {"stability": stab, "memory": mem}
    print("\\nメモリのピーク（tracemalloc、N = 2,000）")
    sortbench.print_table(mem)
    sortviz.plot_bars(["N = 2,000"], {r["algorithm"]: [max(r["peak_KB"], 0.001)] for r in mem},
                      ylabel=sortviz.label("ピーク [KB]（tracemalloc）", "peak [KB] (tracemalloc)"),
                      title=sortviz.label("実験4：補助メモリ", "Exp.4 auxiliary memory"), logy=True)


run_if_implemented(experiment4)
""")
md(f"""
{THINK}（必須）
- 安定でないアルゴリズム（選択・クイック）が、ある入力では順番を保ったのはなぜか。「安定」はアルゴリズムの名前ではなく、**実装**の性質であることを説明する。
- 複数の属性（例：点数の順、同じ点数なら名前の順）で並べるとき、安定なソートが役に立つのはなぜか（独自研究の候補 F）。
- マージソートと `sorted()` のメモリが大きいのはなぜか。`list.sort()` はどうか。
""")
md(f"""
## 実験 5：Python 標準のソートとの比較（RQ3・RQ4）

{EXPERIMENT} `list.sort()`（in-place）と `sorted()`（新しいリストを返す）を、あなたのマージ・クイック・挿入ソートと比べます（各 3 回の中央値）。
整列済みの入力では、クイックソート（末尾 pivot）は再帰が深くなるので測りません（`-`）。runs（整列済みの区間がある入力）でも、N が大きいと再帰が深くなり `RecursionError` になることがあります（[記録] と表示し、表では `-`）。挿入ソートは整列済みと N = 1,000 のランダムだけ測ります。

> CPython の `list.sort()` と `sorted()` は、同じ**安定な適応型のマージソート**（Timsort。Python 3.11 以降は、run の併合の順番に Powersort の方法を使う）です。
> 入力の中の**すでに整列している区間（run）**を見つけて使い、短い区間は二分挿入ソートで伸ばします。C 言語で書かれているので、Python で書いた関数とは 1 回の操作の重さが違います。
> そのため、時間の差を**計算量の違いだけ**で説明することはできません。`sorted()` は新しいリストを作る分、`list.sort()` より少し時間とメモリを使います。
""")
code("""
EXP5_SIZES = [1_000, 10_000, 30_000]


def experiment5():
    require_all()
    rows = []
    for kind in ["random", "sorted", "runs"]:
        for n in EXP5_SIZES:
            values = sortdata.make_values(n, kind, seed=13)
            row = {"kind": kind, "N": n}
            label = f"{kind}・N = {n:,}"
            row["list.sort_ms"] = ms(sortbench.time_sort(sortbench.python_list_sort, values, repeat=3), f"list.sort・{label}")
            row["sorted()_ms"] = ms(sortbench.time_sort(sortbench.python_sorted, values, repeat=3, in_place=False), f"sorted()・{label}")
            row["merge_ms"] = ms(measure("merge", values), f"merge・{label}")
            row["quick_ms"] = None if kind == "sorted" else ms(measure("quick", values), f"quick・{label}")
            if kind == "sorted":            # 整列済みの挿入ソートは O(N) なので、O(N²) の上限（check_size）を使わずに測る
                row["insertion_ms"] = ms(sortbench.time_sort(SORTS["insertion"], values, repeat=3), f"insertion・{label}")
            else:
                row["insertion_ms"] = ms(measure("insertion", values), f"insertion・{label}") if n <= 1_000 else None
            rows.append(row)
    RESULTS["exp5"] = rows
    sortbench.print_table(rows)
    for kind in ["random", "sorted"]:
        sub = [r for r in rows if r["kind"] == kind]
        sortviz.plot_curves({k: ([r["N"] for r in sub], [r[f"{k}_ms"] for r in sub]) for k in ["list.sort", "sorted()", "merge", "quick", "insertion"]},
                            xlabel="N", ylabel=sortviz.label("実行時間 [ms]", "time [ms]"),
                            title=sortviz.label(f"実験5：Python 標準のソートとの比較（{kind}）", f"Exp.5 vs built-in ({kind})"), logx=True, logy=True)


run_if_implemented(experiment5)
""")
md(f"""
{THINK}（必須）
- `list.sort()` とあなたのマージソートは、同じ O(N log N) なのに、なぜ時間が大きく違うか（実装言語・1 回の操作の重さ・run の利用）。
- 整列済み・runs の入力で `list.sort()` が速くなったのはなぜか。挿入ソートの整列済みでの速さと比べる。
""")
md(f"""
## クイックソートの最悪の場合（安全な大きさで観察）

{TEACHER} 末尾 pivot のクイックソートは、整列済みの入力で比較が N(N−1)/2 回、再帰の深さが N になります。小さい N で比較回数を確かめ、
N = 1,500 では `RecursionError` になることを確かめます（**この結果は測定値として扱いません**。再帰の上限は変更しません）。
""")
code("""
def quick_worst_case():
    require_all()
    rows = []
    for n in [50, 100, 200, 400]:
        rows.append({"N": n, "sorted_cmp": sortbench.count_operations(SORTS["quick"], sortdata.make_values(n, "sorted", 1))["comparisons"],
                     "theory_N(N-1)/2": n * (n - 1) // 2,
                     "random_cmp": sortbench.count_operations(SORTS["quick"], sortdata.make_values(n, "random", 1))["comparisons"]})
    sortbench.print_table(rows)
    r = sortbench.time_sort(SORTS["quick"], sortdata.make_values(1_500, "sorted", 1), repeat=1, warmup=False)
    print("N = 1,500 の整列済み:", r["error"] or "（再帰の上限を超えずに終わりました。この環境の上限を確かめてください）")


run_if_implemented(quick_worst_case)
""")
md(f"""
{THINK}（必須。README またはレポートに書く）**RQ4：アルゴリズムの選択**　次の条件ごとに、どのアルゴリズムを選ぶのが合理的か、実験 1〜5 の結果を根拠にまとめる。
データが小さい／ほぼ整列済み／重複が多い／安定性が必要／補助メモリを増やせない／最悪の場合の時間を保証したい。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　Level 3：発展的なアルゴリズム（選択）

**この章の課題は選択です。** 取り組まなくても、第5章の必須の実験は実行できます。1 つ以上を選んで取り組むと、独自研究につなげやすくなります。

| 関数 | 仕様 |
| --- | --- |
| `heap_sort(a)` | ヒープソート（in-place、戻り値 None）。最大ヒープを作り、先頭（最大値）を末尾と交換して、残りのヒープを直すことをくり返す。最悪でも O(N log N)、補助領域 O(1)、安定ではない |
| `shell_sort(a)` | シェルソート（in-place、戻り値 None）。間隔 gap = N // 2, N // 4, ..., 1 で、間隔ごとの挿入ソートを行う。計算量は間隔の選び方による |
| `counting_sort(values)` | 計数ソート（**out-of-place**：新しいリストを返し、values を変えない）。整数（負の数も可）だけ。整数でない要素があれば `ValueError`。最小値〜最大値の個数を数える。O(N + K)（K = 最大値 − 最小値 + 1） |
| `quick_sort_3way(a, lo=0, hi=None)` | 3-way 分割のクイックソート（in-place）。pivot より小さい・等しい・大きいの 3 つに分け、等しい部分は再帰しない。pivot の選び方は自由。**すべて同じ値**や重複が多い入力でも、再帰が深くならないこと |
""")
task(3, "A2-L3-1（選択）", "ヒープ・下への移動", '''
def heap_sort(a):
    """a を昇順に並べ替える（in-place、戻り値 None）。最大ヒープを使う"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "A2-L3-2（選択）", "間隔つきの挿入ソート", '''
def shell_sort(a):
    """a を昇順に並べ替える（in-place、戻り値 None）。間隔は N // 2, N // 4, ..., 1"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "A2-L3-3（選択）", "比較しないソート・値の範囲", '''
def counting_sort(values):
    """整数のリストを昇順に並べた新しいリストを返す（values は変えない）。整数でない要素は ValueError"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "A2-L3-4（選択）", "3-way 分割・重複への対応", '''
def quick_sort_3way(a, lo=0, hi=None):
    """a[lo:hi] を昇順に並べ替える（in-place、戻り値 None）。3-way 分割で、同じ値の多い入力でも再帰が深くならない"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
for label, values in sort_cases():
    check_sort(f"（選択）heap_sort：{label}", lambda a: heap_sort(a), values)
    check_sort(f"（選択）shell_sort：{label}", lambda a: shell_sort(a), values)
    check_sort(f"（選択）counting_sort：{label}", lambda v: counting_sort(v), values, in_place=False)
    check_sort(f"（選択）quick_sort_3way：{label}", lambda a: quick_sort_3way(a), values)
check_raises("（選択）counting_sort：整数でない要素 → ValueError", counting_sort, ([3, 1.5, 2],), ValueError)
check_sort("（選択）quick_sort_3way：すべて同じ値 N = 3,000（再帰が深くならない）", lambda a: quick_sort_3way(a), sortdata.make_values(3_000, "all_equal", 1))
check_sort("（選択）heap_sort：N = 2,000", lambda a: heap_sort(a), sortdata.make_values(2_000, "random", 1))
""")
md(f"""
{EXPERIMENT}（選択）実装した Level 3 の関数を、マージ・クイックソートと比べます（N = 3,000、random と few_unique。実装していない関数は飛ばします）。
""")
code("""
def compare_level3():
    rows = []
    candidates = {"merge": SORTS["merge"], "quick": SORTS["quick"], "heap": lambda a: heap_sort(a), "shell": lambda a: shell_sort(a),
                  "quick_3way": lambda a: quick_sort_3way(a)}
    for kind in ["random", "few_unique"]:
        values = sortdata.make_values(3_000, kind, seed=17)
        row = {"kind": kind}
        for name, f in candidates.items():
            try:
                r = sortbench.time_sort(f, values, repeat=3)
            except NotImplementedError:
                row[f"{name}_ms"] = None
                continue
            row[f"{name}_ms"] = ms(r, f"{name}・{kind}")
        try:
            row["counting_ms"] = sortbench.time_sort(lambda v: counting_sort(v), values, repeat=3, in_place=False)["median"] * 1e3
        except NotImplementedError:
            row["counting_ms"] = None
        rows.append(row)
    sortbench.print_table(rows)
    print("（- は未実装、または測定値なし）")


run_if_implemented(compare_level3)
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　チーム独自研究（必須）

チームで**少なくとも 1 つの研究仮説**を立て、実装・実験・考察に取り組むことを目指します。必須の関数の実装だけで終わらず、できたところから仮説の検証に進んでみましょう。
下の候補から選んでも、チームで新しいテーマを提案してもかまいません（**テーマはチームで決めます**）。

| 候補 | テーマ |
| --- | --- |
| A | 早期終了の効果：通常のバブルソートと早期終了つきのバブルソート |
| B | ほぼ整列済みデータ：乱れの程度（転倒数・交換の割合）を連続的に変えて、挿入ソートと他の方式を比べる |
| C | クイックソートの pivot 戦略：先頭・末尾・ランダム・median-of-three |
| D | 重複値への対応：通常の分割と 3-way 分割 |
| E | ハイブリッドソート：マージ・クイックソートで、小さい範囲は挿入ソートに切り替える。切り替える大きさ（閾値）の検討 |
| F | 安定性と複数属性のソート：安定なソートを 2 回使う並べ方の意味 |
| G | 非比較ソート：計数ソートで、N と値の範囲 K の関係 |
| H | メモリと実行時間のトレードオフ：補助リストを使う方式と in-place の方式 |
| I | 入力に応じたアルゴリズムの選択：サイズ・乱れ・重複率からソートを選ぶ簡単なルール |
| J | ソートの可視化：比較・交換・書き込み・分割・マージの過程を図にして違いを分析する |

**必ず守ること**：自分たちで実装する（学生のソート関数の中で `sorted()`・`list.sort()` を使わない）／正しさを確かめてから測る／固定の seed／
実験条件を記録する／大きな N は時間とメモリに注意する（`sortbench.check_size`）／再帰の上限を上げて回避しない。
仮説と違う結果になっても、適切に分析・考察できれば研究の成果として認められます。
独自の関数は、この章に新しいセルを追加して書くか、チームで決めた別の `.py` ファイルに書きます（別ファイルにした場合は `importlib.reload(モジュール)` で読み込み直す）。
""")
md(WRITE + """

### 研究タイトル

### 研究背景

### Research Question

### 研究仮説
（どのアルゴリズム・方法が、どの条件で、なぜ有利になると予想するか）

### 比較対象

### 独立変数
（変える条件：N、乱れの程度、重複率、pivot の選び方、閾値 など）

### 従属変数
（測るもの：実行時間、比較回数、書き込み回数、メモリ、安定性 など）

### 統制変数
（一定に保つもの：入力の値の集まり、seed、測定回数、PC など）

### 実験条件
（N、反復回数、代表値の求め方、測定の範囲）

### 独自実装
（追加・変更した関数と、その正しさの確かめ方）
""")
md(f"{TEACHER.replace('そのまま実行してください。', '')} 独自研究の実装・実験のセルは、この下に追加してください（例として、ひな形だけを置いています）。")
code("""
# 独自研究の実験（ひな形）：条件を変えて測り、結果を rows に集める
def my_experiment():
    rows = []
    # 例：for n in [500, 1_000, 2_000]:
    #         values = sortdata.make_values(n, "nearly_sorted", seed=2026)
    #         ...（正しさを確かめる → sortbench.time_sort や count_operations で測る）...
    #         rows.append({"N": n, ...})
    return rows


my_rows = my_experiment()
sortbench.print_table(my_rows)
""")
md(WRITE + """

### 結果
（表・測定値。実験条件を一緒に書く）

### 図表
（軸・単位・凡例を明記する。参考の曲線と実測値を区別する）

### 仮説との対応
（仮説は支持されたか）

### 考察
（なぜその結果になったか）

### 限界
（測定の誤差、合成データ、Python の実装、PC の違い）

### 今後の改善
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　最終チェックと提出準備

- [ ] 必須の 7 関数を実装し、下の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する（選択課題のテストは、未実装ならスキップでよい）
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 実験 1〜5 の表・グラフと、実験条件（PC・OS・Python のバージョン・N・入力の種類・seed・反復回数・中央値）を記録した
- [ ] グラフの軸・単位・凡例が分かる。参考の曲線（理論）と実測値を区別している
- [ ] 第3〜5章の考察課題（RQ1〜RQ4 への答え）と、第7章の独自研究を書いた
- [ ] 再現性：seed と実験条件を書けば、ほかの人が同じ実験をできる
- [ ] チーム内の担当と、各メンバーが関わった実装・実験を、Git の履歴（branch・Pull Request）で説明できる
- [ ] コミットする前に Notebook の実行結果を消した。`.venv`・大きな実験結果をコミットしていない
""")
md("**【教員提供コード】** 最後に、学生実装課題の状況をまとめて確かめます（必須 7 関数 ＋ 選択 4 関数。選択課題は未実装なら [未実装] と表示されます）。")
code("""
sortcheck.reset()
final_values = sortdata.make_values(200, "random", seed=99)
check_sort("L1-1 bubble_sort", lambda a: bubble_sort(a), final_values)
check_sort("L1-2 selection_sort", lambda a: selection_sort(a), final_values)
check_sort("L1-3 insertion_sort", lambda a: insertion_sort(a), final_values)
check("L2-1 merge", merge, ([1, 3, 5], [2, 4]), [1, 2, 3, 4, 5])
check_sort("L2-2 merge_sort", lambda a: merge_sort(a), final_values)
check_state("L2-3 partition", partition, lambda: ([4, 1, 3], 0, 3), lambda p, a: p == 1 and a[0] == [1, 3, 4])
check_sort("L2-4 quick_sort", lambda a: quick_sort(a), final_values)
check_sort("（選択）L3-1 heap_sort", lambda a: heap_sort(a), final_values)
check_sort("（選択）L3-2 shell_sort", lambda a: shell_sort(a), final_values)
check_sort("（選択）L3-3 counting_sort", lambda v: counting_sort(v), final_values, in_place=False)
check_sort("（選択）L3-4 quick_sort_3way", lambda a: quick_sort_3way(a), final_values)
sortcheck.summary()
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
    parser = argparse.ArgumentParser(description="A-2 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir a2-sorting-algorithms --notebook main\n"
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
