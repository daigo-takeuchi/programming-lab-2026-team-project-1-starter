"""統合 Notebook（B1_rubiks_cube_starter.ipynb）を生成するスクリプト（教員用マスター）

- Notebook の内容は、このスクリプトの中に Python の文字列として書いてある。
  教材を直すときは、このスクリプトを直してから Notebook を再生成する（ipynb を直接編集しない）。
- 学生が実装する関数は search.py にある（Notebook の中には書かない）。Notebook は説明・実行例・動作確認・実験・考察を担当する。
  学生が編集した Notebook に上書きしないよう、次の場合は上書きを拒否する（--force で強制）。
    * 実行結果（outputs）が残っている
    * 生成時の指紋（metadata.b1_generator.source_fingerprint）がない、または内容と一致しない
- F-1 の scripts/build_notebook.py の仕組み（md/code/hints、セル ID の連番固定、指紋による上書き防止）を
  B-1 向けに書き直したもの。F-1 のファイルには依存しない。このスクリプトは学生に配布しない。

使い方（b1-rubiks-cube-solving ディレクトリで実行する）:
    <python> scripts/build_notebook.py                    # 教員用マスターを再生成する
    <python> scripts/build_notebook.py --output x.ipynb   # 別のファイルに書き出す

必要なライブラリ: nbformat（教員の開発環境のみ。学生には不要）
"""

import argparse
import hashlib
import json
import textwrap
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT_DIR / "B1_rubiks_cube_starter.ipynb"
GENERATOR_KEY = "b1_generator"

TEACHER = "**【教員提供コード】** そのまま実行してください。"
TASK1 = "**【学生実装課題：Level 1】** `search.py` の関数を編集します（このセルは編集しません）。"
TASK2 = "**【学生実装課題：Level 2】** `search.py` の関数を編集します（このセルは編集しません）。"
LEVEL3 = "**【発展課題：Level 3】**"
CHECK = ("**【動作確認】** `search.py` を保存してから実行してください（セルの最初で `search.py` を読み込み直します）。"
         "未実装のときは「[未実装]」と表示されます。")
PREDICT = "**【予測してから実行】**"
PRACTICE = "**【練習】** このセルの `None` を書きかえます。"
HINT = "**【ヒント】**"
THINK = "**【考察課題】**"
EXPERIMENT = "**【実験】**"

RELOAD = "search = importlib.reload(search)   # 保存した search.py を読み込み直す"

cells = []


def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


def hints(h1, h2, h3):
    """3 段階のヒントを、折りたたみ表示の Markdown として追加する（完成解答は書かない）"""
    md(f"""
    {HINT}（分からないときだけ、順番に開いてください）

    <details><summary>ヒント1：考え方</summary>

    {h1}

    </details>
    <details><summary>ヒント2：使う文法・データ構造</summary>

    {h2}

    </details>
    <details><summary>ヒント3：処理の手順（疑似コード）</summary>

    ```text
    {textwrap.indent(textwrap.dedent(h3).strip(), "    ").lstrip()}
    ```

    </details>
    """)


# ======================================================================
# 表紙・第0章
# ======================================================================
md("""
# B-1：ルービックキューブの解法アルゴリズムと計算量の比較
## Rubik's Cube Solving: State Space Search and Computational Complexity

プログラミング演習Ⅰ　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この教材は、GitHub から取得したファイルと Python だけで進められます。**教科書のサンプルコードをダウンロードする必要はありません。**
> - 学生が実装する関数は **`search.py`** にあります。VS Code で `search.py` を開いて編集し、この Notebook の【動作確認】セルで確かめます。
> - 3×3×3 キューブの状態は約 4.3 × 10¹⁹ 個あります。**探索は必ず制限（深さ・ノード数・時間）を付けて実行します。** 制限を大きくしすぎると、PC のメモリが足りなくなります。
> - この教材の目的は、完全なルービックキューブのソルバーを作ることではありません。**状態空間探索の考え方と、計算量の増え方**を、自分のコードと実験で理解することです。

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

ルービックキューブを解くことは、「スクランブルされた状態」から「完成状態」までの**操作の列（手順）を探す問題**です。
この課題では、キューブを Python のデータで表し、**キュー・スタック・ハッシュ（set・dict）**を使って探索アルゴリズムを作ります。

- 状態をタプル（tuple）で表し、`set` や `dict` のキーにする（ハッシュ法の応用）
- 幅優先探索（BFS）：キュー（FIFO）を使い、浅い状態から順に調べる
- 深さ優先探索（DFS）：スタック（LIFO）を使い、1 つの経路を深く調べる
- 探索した状態の数・時間・メモリを測り、**状態空間の大きさと計算量**を考える

## 0.2 Research Question（RQ）

| RQ | 問い | 主な章 |
| --- | --- | --- |
| RQ1 状態表現 | キューブの状態を Python でどう表すか。回転で状態はどう変わるか。異なる操作列が同じ状態になることはあるか。 | 第2〜4章 |
| RQ2 探索による解法 | 解法を状態空間探索としてどう定式化するか。BFS と DFS の探索順序はどう違うか。探索候補と訪問済み状態をどう管理するか。BFS が最短の操作列を見つけるのはどんな条件のときか。 | 第4〜6章 |
| RQ3 探索性能と計算量 | スクランブルが長くなると、探索ノード数・時間・メモリはどう増えるか。BFS・DFS・双方向探索の特性はどう違うか。重複探索を防ぐ効果はどのくらいか。 | 第7章 |
| RQ4 状態空間の規模と一般化 | 2×2×2・3×3×3・4×4×4 で状態数はどれほど違うか。N×N×N に一般化すると何が変わるか。なぜ単純な全探索では解けないのか。A*・IDA*・段階的解法が必要になるのはなぜか。 | 第8〜9章 |

> 改訂前の B1 の問い（RQ1 状態空間の巨大化、RQ2 N×N×N への一般化、RQ3 探索アルゴリズムの効率）は、
> RQ4（旧 RQ1・RQ2）と RQ2・RQ3（旧 RQ3）に含まれています。対応は README の表を見てください。

## 0.3 課題の Level

| Level | 内容 | 扱い | 章 |
| --- | --- | --- | --- |
| Level 0 | 提供コードを動かして、キューブの状態と回転を理解する | 全員 | 第1〜4章 |
| Level 1 | 完成判定・状態キー・次の状態の生成・経路の復元・BFS を実装する（5 関数） | **必須** | 第5章 |
| Level 2 | 深さ制限付き DFS・深さごとの状態数（必須）、双方向 BFS（選択） | 必須 2 ＋ 選択 1 | 第6〜7章 |
| Level 3 | A*・IDA*・ヒューリスティック・枝刈り・リングバッファーなどから選ぶ | 選択 | 第9章 |
| 独自開発 | チームで企画する機能・分析（可視化、比較実験など） | 1 つ以上を推奨 | 第9章 |

## 0.4 教員提供コードと学生実装コード

| ファイル | 内容 | 担当 |
| --- | --- | --- |
| `cube.py` | 状態の表し方、回転操作、逆操作、スクランブル | 教員提供（編集しない） |
| `visualization.py` | 展開図の表示（文字・色付き） | 教員提供 |
| `search_common.py` | 探索結果の形（`SearchResult`）、制限の管理（`SearchMonitor`） | 教員提供 |
| `benchmark.py` | 性能の測定・表の表示・CSV の保存 | 教員提供 |
| `checker.py` | この Notebook の動作確認 | 教員提供 |
| `state_space.py` | 状態数の計算（`states_nxnxn` だけは Level 3 の課題） | 教員提供 |
| **`search.py`** | **Level 1・2 の 8 関数** | **学生が実装** |
| `advanced_search.py` | Level 3 のひな形 | 学生（選択） |

## 0.5 進め方

1. この Notebook を上から順に実行する（第1〜4章は、実装しなくても動きます）。
2. 第5章から、`search.py` の関数を **1 つずつ** 実装する → 保存する → この Notebook の【動作確認】セルを実行する。
3. すべて `[OK]` になったら次の関数へ。`[NG]`・`[エラー]` のときは、表示された値を見て直す。
4. 第7章で実験し、結果を表にまとめて考察する。第9章で発展課題・独自開発を企画する。

> **Kernel を再起動したとき**は、第1章の準備のセルから順に実行し直してください（「すべて実行」でもかまいません）。

### Notebook と `search.py` の使い方

| 項目 | 内容 |
| --- | --- |
| 最初に開くファイル | `B1_rubiks_cube_starter.ipynb`（この Notebook）。上から順に実行する |
| 学生が編集するファイル | **`search.py`**（Level 1・2 の 8 関数）。Level 3 を選んだら `advanced_search.py`（N×N×N の状態数は `state_space.py` の `states_nxnxn`） |
| Notebook の中で編集するところ | 第8章の【練習】セル 2 つ（`None` を書きかえる）だけ |
| 編集しないファイル | `cube.py`・`visualization.py`・`search_common.py`・`benchmark.py`・`checker.py`（教員提供） |
| つながり方 | Notebook は、同じフォルダの `search.py` などを `import search` で読み込んで実行する。Notebook に関数をコピーする必要はない |
| 変更を反映させる | `search.py` を**保存（Ctrl+S）してから**、Notebook のセルを実行する。準備のセルで自動読み込み（`%autoreload 2`）を有効にしてあり、【動作確認】セルも最初に `importlib.reload(search)` で読み込み直す |
| それでも変わらないとき | Notebook の上の「再起動」（Restart）で Kernel を再起動し、「すべて実行」（Run All）で上から実行し直す |

| 課題 | 実装する場所 | 確かめる場所 |
| --- | --- | --- |
| B1-L1-1〜L1-4b（5 関数） | `search.py` | Notebook 第5章の【動作確認】、`python -m unittest tests.test_search -v` |
| B1-L2-1〜L2-3（3 関数） | `search.py` | 第6章の【動作確認】、同じテスト |
| 第8章の練習（3 か所） | Notebook のセル | 同じセルの確認 |
| Level 3 | `advanced_search.py`・`state_space.py` | 自分で書くテスト・実験 |

## 0.6 3 名チームの役割分担の例（固定しすぎない）

| メンバー | 主な担当 | 例 |
| --- | --- | --- |
| A | 状態表現・回転・表示 | 第2〜4章の説明、表示機能の拡張、独自開発の可視化 |
| B | 探索アルゴリズム | BFS・DFS・双方向 BFS、訪問済みの管理、経路の復元 |
| C | 性能評価・理論 | 第7章の実験、第8章の状態数、グラフ・表、考察 |

全員が Level 1 のコードを読んで説明できるようになることを目指し、少なくとも 1 つの関数の実装とテストに関わるようにしましょう。
Notebook を同時に編集すると Git で衝突しやすいので、**コードは `.py` ファイルに書き、Notebook は担当者を決めて編集**するのがおすすめです。

## 0.7 想定作業時間（設計上の見積もり。実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜4章（Level 0） | 2〜3 時間 |
| 第5章（Level 1） | 4〜6 時間 |
| 第6〜7章（Level 2・実験） | 4〜6 時間 |
| 第8章（理論） | 2〜3 時間 |
| 第9章（Level 3・独自開発・発表準備） | チームの計画による |
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　Python 実行環境の確認

VS Code の右上で選んだ Kernel（Python）が、この課題用の仮想環境（`.venv`）になっているかを確かめます。
`sys.executable` に `.venv` が含まれていれば正しく選べています（Python 3.10 以上が必要です）。
""")
md(TEACHER)
code("""
import sys
from pathlib import Path

print(sys.version)
print(sys.executable)
print("作業ディレクトリ:", Path.cwd())
if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください。")
missing = [f for f in ["cube.py", "search.py", "search_common.py", "benchmark.py", "checker.py",
                       "visualization.py", "state_space.py", "data/scramble_cases.json"] if not Path(f).exists()]
if missing:
    print("[注意] 次のファイルが見つかりません。b1-rubiks-cube-solving フォルダの Notebook を開いているか確かめてください:", missing)
else:
    print("[確認] 必要なファイルがそろっています。")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込みます。Kernel を再起動したら、まずこのセルを実行します。"
   "`%autoreload 2` は、保存した `.py` ファイルの変更を、セルを実行するときに自動で読み込み直す設定です。"
   "この設定を使えない環境（Google Colab の一部など）では、設定を省略してそのまま続けます"
   "（【動作確認】セルは最初に `search.py` を読み込み直すので、課題の進め方は同じです）。")
code("""
# 自動読み込み（autoreload）の設定。使えない環境では省略して続ける
try:
    _ipython = get_ipython()
except NameError:  # IPython（Jupyter・Colab）の外で実行したとき
    _ipython = None
if _ipython is None:
    print("[準備] IPython の外で実行しているため、自動読み込み（autoreload）は使いません。")
else:
    try:
        if _ipython.find_line_magic("autoreload") is None:
            _ipython.run_line_magic("load_ext", "autoreload")
        _ipython.run_line_magic("autoreload", "2")
    except ImportError as error:  # 例：No module named 'imp'（Python 3.12 以降と古い IPython の組み合わせ）
        print(f"[準備] この環境では自動読み込み（autoreload）を使えないため、省略しました（{type(error).__name__}: {error}）。")
        print("       【動作確認】セルは最初に search.py を読み込み直すので、このまま進めてかまいません。")
        print("       search.py 以外の .py を編集したときは、Kernel を再起動して上から実行し直してください。")
    else:
        print("[準備] 自動読み込み（autoreload）を有効にしました。")

import importlib
import json

import benchmark
import checker
import cube
import search
import search_common
import state_space
import visualization
from search_common import DEPTH_LIMIT, NODE_LIMIT, NOT_FOUND, SOLVED, TIME_LIMIT

print("準備ができました。")
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　ルービックキューブの基本構造

## 2.1 面の名前と色

キューブには 6 つの面があります。この教材では、面を英語の頭文字で呼びます。

| 面 | 意味 | 完成状態の色 | 色の文字 |
| --- | --- | --- | --- |
| U | 上（Up） | 白 | W |
| D | 下（Down） | 黄 | Y |
| F | 前（Front） | 緑 | G |
| B | 後（Back） | 青 | B |
| R | 右（Right） | 赤 | R |
| L | 左（Left） | 橙（オレンジ） | O |

> 文字 **B** は、面の名前では「後面（Back）」、色では「青（Blue）」です。どちらの意味かに注意してください。
> 色が見分けにくい人も確認できるよう、表示ではいつも**色の文字**も書きます。

## 2.2 展開図

キューブの 6 面を、次のように平面に広げて表示します。各面は、その面を**正面から見た**ときの向きです
（U は上から見て後ろが上、D は下から見て前が上）。

```text
        U
      L F R B
        D
```
""")
md(TEACHER)
code("""
visualization.legend()
print()
visualization.print_cube(cube.solved_state(), "3×3×3 の完成状態（文字の表示）")
""")
code("""
visualization.show_cube(cube.solved_state(), "3×3×3 の完成状態（色付きの表示）")
""")
md("""
## 2.3 回転の表記

| 表記 | 意味 |
| --- | --- |
| `U` `D` `L` `R` `F` `B` | その面を、**その面の正面から見て時計回り**に 90 度回す |
| `U'` `D'` … | 反時計回りに 90 度回す（`U` の**逆操作**） |
| `U2` `D2` … | 180 度回す（`U U` と同じ。`U2` の逆操作は `U2`） |

回すのは外側の 1 層だけです。真ん中の層の回転や、キューブ全体の持ち替えは扱いません。
3×3×3 では、面の中心（センター）は回しても動かないので、**キューブの向きは決まったまま**です。

## 2.4 2×2×2 キューブ

探索の練習・比較のために、2×2×2 キューブも使えます。2×2×2 には動かないセンターがないので、
**左・下・後ろのコーナーを動かさない**と決めて、`R`・`U`・`F` 系の 9 種類の操作だけを使います。
""")
md(TEACHER)
code("""
visualization.print_cube(cube.solved_state(2), "2×2×2 の完成状態")
print("2×2×2 で使う操作:", cube.default_moves(2))
print("3×3×3 で使う操作:", cube.default_moves(3))
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　状態表現と回転操作（Level 0）

## 3.1 状態をどんなデータで表すか

| 表し方 | 例 | 良い点 | 注意点 |
| --- | --- | --- | --- |
| 面ごとの二次元リスト | `{"U": [["W","W","W"], ...], ...}` | 見た目と対応して分かりやすい | 変更できる（mutable）ので set・dict のキーにできない。コピーを忘れると元の状態が壊れる |
| 6 面をつなげた一次元のタプル | `('W', 'W', ..., 'B')`（54 個） | 変更できない（immutable）。`==` で比べられ、**set・dict のキーにできる** | 何番目がどの面のどこかを覚える必要がある |
| 1 つの文字列 | `"WWWWWWWWWRRR..."` | タプルより小さく、比較が速いことが多い | 1 文字の色にしか使えない |
| パーツ（キュービー）ごと | コーナー 8 個とエッジ 12 個の位置と向き | 状態数の計算や高度なソルバーに向く | 初学者には難しい |

この教材は、**6 面をつなげた一次元のタプル**を使います（`cube.py`）。探索では、たくさんの状態を
`set`（訪問済み）や `dict`（どこから来たか）に入れる必要があるからです。
並び順は U, R, F, D, L, B 面の順で、各面の中は展開図で「左上から右へ、上の行から下の行へ」です。
""")
md(TEACHER)
code("""
solved = cube.solved_state()
print("型:", type(solved).__name__, " 長さ:", len(solved))
print("先頭の 12 個:", solved[:12])
print("F 面のステッカー:", cube.face_stickers(solved, "F"))
print("F 面を二次元リストで:", cube.face_rows(solved, "F"))
""")
md(f"""
## 3.2 1 回の回転

{PREDICT} 完成状態で `R`（右面を時計回り）を 1 回回すと、**U 面の右の列**は何色になるでしょうか。
予測をノートに書いてから、次のセルを実行してください。
""")
code("""
after_r = cube.apply_move(cube.solved_state(), "R")
visualization.print_cube(after_r, "R を 1 回")
print()
print("U 面の右の列:", [row[2] for row in cube.face_rows(after_r, "U")])
""")
md("""
**元の状態は変わらない**：`cube.apply_move` は、新しいタプルを作って返します。元の状態（`solved`）は変わりません。
探索では、1 つの状態から 18 通りの次の状態を作るので、**元の状態を壊さない**ことがとても大切です。
""")
md(TEACHER)
code("""
before = cube.solved_state()
after = cube.apply_move(before, "U")
print("元の状態は完成状態のまま:", before == cube.solved_state())
print("新しい状態は別のもの    :", after != before)
try:
    before[0] = "R"
except TypeError as e:
    print("タプルは変更できない     :", type(e).__name__)
""")
md(f"""
## 3.3 ステッカーの動きを追う

色だけでは、どのステッカーがどこへ動いたか分かりません。そこで、各ステッカーに「面の名前 + 番号」の
**名札**（`U1`〜`B9`）を付けた状態を使います。番号は各面の読む順（1〜9）です。

{PREDICT} `R` を 1 回回すと、`F3`（前面の右上）はどこへ動くでしょうか。
""")
code("""
labeled = cube.labeled_state()
visualization.print_cube(labeled, "名札を付けた完成状態")
print()
visualization.print_cube(cube.apply_move(labeled, "R"), "R を 1 回")
""")
md(f"""
## 3.4 回転の性質を確かめる

{PREDICT} 次の (1)〜(5) の結果を予測してから実行してください。

1. `R` の後に `R'` を回すと、完成状態に戻るか。
2. `R` を 4 回回すと、完成状態に戻るか。2 回や 3 回ではどうか。
3. `R2` と `R R` は同じ状態になるか。
4. `R U` と `U R` は同じ状態になるか。
5. `R L` と `L R` は同じ状態になるか。
""")
code("""
s = cube.solved_state()
print("(1) R R'          →", cube.apply_moves(s, "R R'") == s)
for k in (2, 3, 4):
    print(f"(2) R を {k} 回      →", cube.apply_moves(s, ["R"] * k) == s)
print("(3) R2 と R R     →", cube.apply_moves(s, "R2") == cube.apply_moves(s, "R R"))
print("(4) R U と U R    →", cube.apply_moves(s, "R U") == cube.apply_moves(s, "U R"))
print("(5) R L と L R    →", cube.apply_moves(s, "R L") == cube.apply_moves(s, "L R"))
print("逆操作の列:", "R U F' →", cube.inverse_moves("R U F'"))
""")
md(f"""
{THINK}
- (4) と (5) の結果が違うのはなぜか。どの面とどの面なら、順番を入れ替えても同じになるか。
- 操作の列 `R U F'` を元に戻す操作の列が `F U' R'`（逆の順番）になるのはなぜか。靴下と靴の例で説明してみよう。
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　スクランブルと状態空間（Level 0）

## 4.1 再現できるスクランブル

ランダムなスクランブルは、`seed`（乱数の種）を決めると毎回同じになります。**実験では seed を記録してください。**
""")
md(TEACHER)
code("""
for seed in (1, 1, 2):
    print(f"seed={seed}:", " ".join(cube.random_scramble(6, seed=seed)))
""")
md("""
テスト用のスクランブルは `data/scramble_cases.json` にあります。`optimal_htm` は、教員が確かめた**最短の手数**です（`null` は求めていません）。
""")
md(TEACHER)
code("""
cases = benchmark.load_scramble_cases()
print(f"{'id':<22} {'サイズ':>4} {'手数':>4} {'最短':>4}  スクランブル")
for case in cases:
    optimal = "-" if case["optimal_htm"] is None else case["optimal_htm"]
    print(f"{case['id']:<22} {case['size']:>4} {case['scramble_length']:>4} {optimal:>4}  {case['scramble']}")
""")
md("""
> **スクランブルの手数 ≠ 最短の手数**：`R R` は 2 手のスクランブルですが、`R2` の 1 手で同じ状態になります。
> `R L R'` は `L` の 1 手と同じです。スクランブルの手数を「最短の手数」と考えてはいけません。
>
> **スクランブルを逆にした手順は、探索の結果ではありません。** 探索関数には、スクランブルの操作列ではなく、
> **スクランブル後の状態**だけを渡します（実際にキューブを渡されたとき、どう崩したかは分かりません）。

## 4.2 状態空間はグラフ

| グラフ探索の言葉 | ルービックキューブ |
| --- | --- |
| ノード（頂点） | キューブの状態 |
| エッジ（辺） | 1 回の回転操作 |
| 初期状態 | スクランブルされた状態 |
| 目標状態 | 完成状態 |
| 経路 | 回転操作の列 |
| 経路の長さ | 回転操作の回数 |
| 探索候補（フロンティア） | まだ展開していない状態（キュー・スタックの中身） |
| visited（訪問済み） | すでに見つけた・調べた状態 |

この状態空間は「木」ではなく、**同じ状態に戻る道（閉路）や、同じ状態に着く別の道**があるグラフです。
例えば `R` の後に `R'` を回すと元に戻ります。訪問済みの状態を覚えておかないと、同じ状態を何度も調べてしまいます。
""")
md(TEACHER)
code("""
with open("data/scramble_cases.json", encoding="utf-8") as f:
    pairs = json.load(f)["same_state_pairs"]
for pair in pairs:
    same = cube.scramble(pair["a"]) == cube.scramble(pair["b"])
    a = pair["a"] if len(pair["a"]) < 30 else pair["a"][:27] + "..."
    print(f"{a:<32} と {pair['b'] or '（何もしない）':<10} → 同じ状態: {same}（{pair['note']}）")
""")
md("""
## 4.3 1 手の数え方（メトリック）

| メトリック | 1 手と数える操作 | 3×3×3 の操作の数 |
| --- | --- | --- |
| HTM（Half Turn Metric） | 90 度回転と 180 度回転（`R`, `R'`, `R2`） | 18 |
| QTM（Quarter Turn Metric） | 90 度回転だけ（`R2` は 2 手） | 12 |

**この教材の基本演習は HTM（18 種類の操作）に統一します。** 理由：

- 表記 `R2` を 1 つの操作として扱え、手順を読みやすい。
- どの状態も 20 手以内で解けることが証明されている（2010 年）のは HTM での値で、比べやすい。
- 18 種類の操作がすべて**同じコスト（1 手）**なので、BFS が見つける解は、その操作の集合での最短になる。

> 操作の集合やメトリックが違う結果を、そのまま比べてはいけません（`R2` を含む解の手数は、HTM と QTM で違います）。
> QTM で実験するときは `cube.MOVE_SETS["3x3x3-QTM"]` を使い、表に「QTM」と書いてください。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　Level 1 基本実装課題

`search.py` を VS Code で開き、次の 5 つの関数を**上から順に**実装します。

| 課題 | 関数 | 内容 |
| --- | --- | --- |
| B1-L1-1 | `is_solved(state)` | 完成状態の判定 |
| B1-L1-2 | `state_key(state)` | 状態キー（set・dict のキー） |
| B1-L1-3 | `successors(state, moves)` | 探索候補（次の状態）の生成 |
| B1-L1-4a | `reconstruct_path(parent, goal_key)` | 探索経路の復元 |
| B1-L1-4b | `bfs(start, ...)` | 幅優先探索（BFS） |

各関数の docstring（`\"\"\"` で囲んだ説明）が仕様です。実装したら保存して、この章の【動作確認】セルを実行します。
コマンドで確かめる場合は、ターミナルで `python -m unittest tests.test_search -v` を実行します。
""")

# ---- L1-1
md(f"""
## 5.1 B1-L1-1　完成状態の判定 `is_solved(state)`

{TASK1}

- **目的**：探索のたびに「完成したか」を判定する関数を作る。
- **入力**：`state`（タプルまたはリスト。2×2×2 でも 3×3×3 でもよい）
- **出力**：6 つの面がすべて 1 色なら `True`、そうでなければ `False`
- **例**：`is_solved(cube.solved_state())` → `True`、`is_solved(cube.scramble("R"))` → `False`
""")
hints(
    "完成状態とは「どの面も 1 色だけ」の状態です。6 つの面を 1 つずつ調べ、1 つでも 2 色以上の面があれば完成していません。",
    "`for face in cube.FACES:` で面をくり返す。`cube.face_stickers(state, face)` でその面のステッカーのリストが取れる。"
    "リストを `set()` にすると、重複が消えて「何色あるか」が分かる。",
    """
    6 つの面 face について くり返す:
        その面のステッカーの集合を作る
        集合の大きさが 1 でなければ → False を返す
    くり返しが終わったら → True を返す
    """)
md(CHECK)
code(f"""
{RELOAD}
one_wrong = list(cube.solved_state())
one_wrong[cube.sticker_index("D", 2, 2)] = "W"          # D 面の右下だけ白にした（実物では作れない状態）
before = list(cube.scramble("R U"))
checker.check("完成状態 → True", lambda: search.is_solved(cube.solved_state()), True)
checker.check("R を 1 回 → False", lambda: search.is_solved(cube.scramble("R")), False)
checker.check("2×2×2 の完成状態 → True", lambda: search.is_solved(cube.solved_state(2)), True)
checker.check("1 枚だけ違う → False", lambda: search.is_solved(tuple(one_wrong)), False)
checker.check("リストを渡しても変更しない", lambda: (search.is_solved(before), before == list(cube.scramble("R U"))),
              (False, True))
""")

# ---- L1-2
md(f"""
## 5.2 B1-L1-2　状態キーと状態の比較 `state_key(state)`

{TASK1}

探索では、見つけた状態を `set`（訪問済み）や `dict`（どこから来たか）に入れます。
`set` や `dict` のキーにできるのは、**ハッシュ可能な（変更できない）値**だけです。リストはキーにできません。

- **入力**：`state`（タプルまたはリスト。各ステッカーは 1 文字の色）
- **出力**：ハッシュ可能な値。**同じ状態なら同じキー、違う状態なら違うキー**。
- **例**：`state_key(cube.scramble("R R")) == state_key(cube.scramble("R2"))` → `True`

> ハッシュ法の復習：`set` や `dict` は、キーからハッシュ値を計算して保存場所を決めるので、
> 「入っているか」（`in`）をほぼ一定の時間で調べられます。リストで線形探索すると、要素数に比例した時間がかかります。
""")
md(TEACHER + "（リストがキーにできないことを確かめる）")
code("""
try:
    {["W", "R"]}
except TypeError as e:
    print("リストは set に入れられない:", e)
print("タプルは入れられる:", {("W", "R")})
""")
hints(
    "リストで渡されても、タプルで渡されても、同じ状態なら同じキーになるようにします。変更できない形（タプル・文字列）に変換すれば、ハッシュ可能になります。",
    "`tuple(リスト)` でタプルに、`\"\".join(文字のリスト)` で 1 つの文字列にできます。どちらを選んでもよいです（文字列のほうが小さく速いことが多い）。",
    """
    state を 変更できない形（タプル または 文字列）に変換する
    変換した値を返す
    """)
md(CHECK)
code(f"""
{RELOAD}
checker.check("R R と R2 は同じキー", lambda: search.state_key(cube.scramble("R R")) == search.state_key(cube.scramble("R2")), True)
checker.check("R と R' は違うキー", lambda: search.state_key(cube.scramble("R")) != search.state_key(cube.scramble("R'")), True)
checker.check("18 種類の 1 手の状態は 18 個の異なるキー",
              lambda: len({{search.state_key(cube.scramble(m)) for m in cube.ALL_MOVES}}), 18)
checker.check("リストでもタプルでも同じキー",
              lambda: search.state_key(list(cube.scramble("F"))) == search.state_key(cube.scramble("F")), True)
""")
md(f"{EXPERIMENT} 第4章の「同じ状態になる操作列」を、状態キーの `set` で数えてみます（RQ1）。")
code(f"""
{RELOAD}
sequences = ["R R", "R2", "R L", "L R", "U D'", "D' U", "", "R U R' U' " * 6]
keys = checker.run_if_implemented("状態キー", lambda: {{search.state_key(cube.scramble(s)) for s in sequences}})
if keys is not None:
    print(f"操作列は {{len(sequences)}} 個、異なる状態は {{len(keys)}} 個")
""")

# ---- L1-3
md(f"""
## 5.3 B1-L1-3　探索候補の生成 `successors(state, moves)`

{TASK1}

- **入力**：`state`（状態）、`moves`（使ってよい操作のリスト。例：`cube.default_moves(3)` の 18 種類）
- **出力**：`(操作, 次の状態)` のタプルのリスト（`moves` と同じ順番）
- **例**：`successors(cube.solved_state(), ["R", "U"])` → `[("R", Rを回した状態), ("U", Uを回した状態)]`
- **注意**：どの操作も、**元の `state` に**適用します（前の操作の結果に続けて回すのではありません）。
""")
hints(
    "1 つの状態から、操作の数だけ「次の状態」ができます。グラフで言えば、ノードから出ているエッジの先をすべて列挙することです。",
    "結果を入れる空のリストを作り、`for move in moves:` でくり返します。`cube.apply_move(state, move)` は元の状態を変えずに新しい状態を返します。リストへの追加は `append`。",
    """
    結果 ← 空のリスト
    moves の各 move について:
        次の状態 ← state に move を適用した状態
        (move, 次の状態) を 結果 に追加する
    結果 を返す
    """)
md(CHECK)
code(f"""
{RELOAD}
checker.check("3×3×3 の完成状態から 18 個", lambda: len(search.successors(cube.solved_state(), cube.ALL_MOVES)), 18)
checker.check("moves と同じ順番", lambda: [m for m, _ in search.successors(cube.solved_state(), ["U", "R"])], ["U", "R"])
checker.check("R の次の状態が正しい",
              lambda: tuple(search.successors(cube.solved_state(), ["R"])[0][1]) == cube.scramble("R"), True)
checker.check("2 番目の操作も、元の状態に適用している",
              lambda: tuple(search.successors(cube.solved_state(), ["R", "U"])[1][1]) == cube.scramble("U"), True)
""")

# ---- L1-4 queue
md("""
## 5.4 BFS の準備：キュー（FIFO）

幅優先探索（BFS）は、**キュー**（先に入れたものを先に取り出す。FIFO：First In, First Out）を使います。
Python では `collections.deque` を使い、`append` で末尾に入れ、`popleft()` で先頭から取り出します。

| 方法 | 先頭の取り出し | 時間 |
| --- | --- | --- |
| `list.pop(0)` | 後ろの要素をすべて 1 つずつ前にずらす | 要素数に比例（O(n)） |
| `deque.popleft()` | ずらさない | ほぼ一定（O(1)） |

授業で学んだ**リングバッファー**によるキューも、先頭と末尾の位置を覚えることで、ずらさずに取り出します。
ただし、Python の `collections.deque` は、固定長のリングバッファーそのものではありません（容量を決めずに伸び縮みします）。
リングバッファーのキューを自分で作って BFS に使うのは、Level 3 の発展課題です（第9章）。
""")
md(TEACHER)
code("""
from collections import deque

queue = deque()
for state_name in ["A", "B", "C"]:
    queue.append(state_name)          # 末尾に入れる
print("取り出す順（FIFO）:", [queue.popleft() for _ in range(3)])

stack = []
for state_name in ["A", "B", "C"]:
    stack.append(state_name)          # 末尾に積む
print("取り出す順（LIFO）:", [stack.pop() for _ in range(3)])
""")

# ---- L1-4a
md(f"""
## 5.5 B1-L1-4a　探索経路の復元 `reconstruct_path(parent, goal_key)`

{TASK1}

BFS では、新しい状態を見つけるたびに「**どの状態から、どの操作で来たか**」を `parent`（dict）に記録します。
完成状態を見つけたら、`parent` を**完成状態から開始状態へ逆にたどって**、操作の列を作ります。

- **入力**：`parent`（`parent[キー] = (1 つ前の状態のキー, 操作)`、開始状態だけは `None`）、`goal_key`
- **出力**：操作のリスト（**開始状態 → goal_key の順**）
- **例**：`parent = {{"S": None, "A": ("S", "R"), "B": ("A", "U")}}` のとき `reconstruct_path(parent, "B")` → `["R", "U"]`

```text
  S --R--> A --U--> B        parent["B"] = ("A", "U")、parent["A"] = ("S", "R")、parent["S"] = None
```
""")
hints(
    "goal_key から 1 つずつ親をたどると、操作は「最後の操作から最初の操作へ」の順に見つかります。最後に順番を逆にします。",
    "`while parent[key] is not None:` のくり返し。タプルは `前のキー, 操作 = parent[key]` のように 2 つの変数に分けられます。リストの順番を逆にするには `reverse()` または `[::-1]`。",
    """
    経路 ← 空のリスト、 key ← goal_key
    parent[key] が None でない間 くり返す:
        (前のキー, 操作) ← parent[key]
        経路 に 操作 を追加し、key を 前のキー にする
    経路 を逆順にして返す
    """)
md(CHECK)
code(f"""
{RELOAD}
parent = {{"S": None, "A": ("S", "R"), "B": ("A", "U"), "C": ("B", "F'"), "D": ("S", "L2")}}
checker.check("S → A → B", lambda: search.reconstruct_path(parent, "B"), ["R", "U"])
checker.check("S → A → B → C", lambda: search.reconstruct_path(parent, "C"), ["R", "U", "F'"])
checker.check("S → D", lambda: search.reconstruct_path(parent, "D"), ["L2"])
checker.check("開始状態そのもの", lambda: search.reconstruct_path(parent, "S"), [])
checker.check("parent を変更しない", lambda: (search.reconstruct_path(parent, "C"), len(parent))[1], 5)
""")

# ---- L1-4b BFS
md(f"""
## 5.6 B1-L1-4b　幅優先探索 `bfs(start, moves, max_depth, max_nodes, timeout_seconds)`

{TASK1}

これまでの 4 つの関数を組み合わせて BFS を作ります。手順は `search.py` の docstring に番号付きで書いてあります。

```text
開始状態 ──展開──> 1 手の状態（18 個）──展開──> 2 手の状態（243 個）──> ...
          キュー：[開始] → [1手, 1手, ..., 1手] → [1手, ..., 2手, 2手, ...]（先頭から取り出し、末尾に入れる）
```

| 小課題 | 使うもの | ポイント |
| --- | --- | --- |
| キューへの追加 | `deque.append((状態, 深さ))` | 深さ（開始状態からの手数）も一緒に入れる |
| キューからの取り出し | `deque.popleft()` | **先頭から**取り出す（`pop()` だと DFS になってしまう） |
| 訪問済みの管理 | `parent`（dict） | 見つけた状態はすぐ記録する。記録済みなら `monitor.on_duplicate()` で飛ばす |
| 目標の判定 | `is_solved` | **次の状態を作ったとき**に判定する |
| 経路の復元 | `reconstruct_path` | `parent` を逆にたどる |
| 安全な停止 | `monitor.stop_reason()`・`max_depth` | 制限に達したら、理由を status にして終わる |

**BFS が最短の解を見つける理由**：BFS は「0 手 → 1 手 → 2 手 → …」の順に状態を調べます。
すべての操作のコストが同じ（どれも 1 手）なので、最初に見つけた完成状態までの手数が最短です。
操作によってコストが違う場合（例：QTM で `R2` を 2 手と数えるのに、`R2` を 1 つの操作として使う）には、この理由は成り立ちません。

**探索の制限**：3×3×3 では、最短でちょうど 5 手の状態が 574,908 個、6 手の状態が 7,618,438 個あります（公表されている値）。制限なしで探索すると、
PC のメモリが足りなくなります。`max_depth`（深さ）・`max_nodes`（生成状態数）・`timeout_seconds`（時間）を必ず使います。
制限で止まったこと（`depth_limit`・`node_limit`・`time_limit`）は、「解が存在しない」ことの証明ではありません。
""")
hints(
    "キューには「まだ展開していない状態」が、見つけた順に並んでいます。先頭から取り出して、その次の状態を末尾に入れることをくり返すと、浅い状態から順に調べられます。",
    "`deque([(start, 0)])` でキューを作る。dict の `in` で記録済みかを調べる。`SearchMonitor` の `stop_reason()`・`on_expand(depth)`・`on_generate()`・"
    "`on_duplicate()`・`on_frontier(len(queue))`・`finish(status, solution, visited=len(parent))` を docstring の順番で呼ぶ。",
    """
    制限を確かめ、monitor を作る
    開始状態が完成状態なら → SOLVED（0 手）
    キュー ← [(開始状態, 0)]、parent ← {開始状態のキー: なし}
    キューが空でない間:
        制限に達していたら → その理由で終わる
        (状態, 深さ) ← キューの先頭
        深さが制限に達していたら → 覚えておいて次へ
        次の状態をそれぞれ:
            記録済みなら → 重複として数えて次へ
            記録する。完成なら → 経路を復元して SOLVED
            キューの末尾へ（深さ + 1）
    深さ制限にかかったことがあれば DEPTH_LIMIT、なければ NOT_FOUND
    """)
md(CHECK)
code(f"""
{RELOAD}
three = cube.scramble("R U F'")
checker.check("完成状態 → 0 手", lambda: search.bfs(cube.solved_state()).solution, [])
checker.check("R → R'", lambda: search.bfs(cube.scramble("R")).solution, ["R'"])
checker.check("R R → R2（スクランブルより短い）", lambda: search.bfs(cube.scramble("R R")).solution, ["R2"])
checker.check("R U F' → 3 手で、適用すると完成する",
              lambda: search.bfs(three), predicate=lambda r: r.status == SOLVED and len(r.solution) == 3
              and cube.apply_moves(three, r.solution) == cube.solved_state())
checker.check("深さ 2 まで → depth_limit、展開 19・生成 342・訪問済み 262",
              lambda: (lambda r: (r.status, r.expanded, r.generated, r.visited))(search.bfs(three, max_depth=2)),
              (DEPTH_LIMIT, 19, 342, 262))
checker.check("浅い状態から順に展開している（FIFO）",
              lambda: search.bfs(three).expanded_depths, predicate=lambda d: d == sorted(d) and d[:2] == [0, 1])
checker.check("生成状態数の制限 → node_limit",
              lambda: search.bfs(cube.scramble("R U F' D2"), max_nodes=1000).status, NODE_LIMIT)
checker.check("U だけでは R を戻せない → not_found",
              lambda: search.bfs(cube.scramble("R"), moves=["U", "U'", "U2"], max_depth=10).status, NOT_FOUND)
checker.check("max_depth が負 → ValueError",
              lambda: checker.raises(ValueError, lambda: search.bfs(three, max_depth=-1)), True)
checker.summary()
""")
md(f"{EXPERIMENT} BFS で解いて、解を 1 手ずつ表示します（BFS が未実装なら [スキップ]）。")
code(f"""
{RELOAD}
start = cube.scramble("R U F'")
result = checker.run_if_implemented("BFS", lambda: search.bfs(start))
if result is not None:
    print(result.summary())
    if result.solution is not None:
        visualization.show_moves(start, result.solution)
""")
md(f"""
{THINK}
- `R U F'` の BFS で、展開ノード数・生成状態数・訪問済み状態数はそれぞれいくつか。3 つが違う数になるのはなぜか。
- 重複状態数（`duplicates`）が 0 にならないのはなぜか。どんな操作の組み合わせが重複を作るか（第3章の (1)・(5) を思い出す）。
- キューから `pop()`（末尾）で取り出すと、何が変わるか。最短の解は保証されるか。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　Level 2 探索アルゴリズム

| 課題 | 関数 | 扱い |
| --- | --- | --- |
| B1-L2-1 | `depth_limited_dfs(start, ...)` | 必須 |
| B1-L2-2 | `bidirectional_bfs(start, ...)` | 選択（難しい。取り組まなくても第7章は実行できます） |
| B1-L2-3 | `count_states_by_depth(start, ...)` | 必須 |
""")
md(f"""
## 6.1 B1-L2-1　深さ制限付き深さ優先探索 `depth_limited_dfs`

{TASK2}

DFS は**スタック**（後に入れたものを先に取り出す。LIFO）を使い、1 つの経路を深さ制限まで進んでから戻ります。
**無制限の DFS は実行しません**（キューブの状態空間には閉路があり、終わらないことがあります）。

| | BFS | DFS（深さ制限付き） |
| --- | --- | --- |
| 探索候補 | キュー（FIFO）`popleft()` | スタック（LIFO）`pop()` |
| 調べる順番 | 浅い状態から順に | 1 つの経路を深く |
| 見つかる解 | 最短 | 最短とは限らない（制限以内の長さ） |
| 探索候補の数 | 1 つの深さの状態がすべて入るので多い | 経路の長さ × 18 程度で少ない |

**訪問済みの管理の注意**：単純な `visited`（set）で「一度見た状態は二度と調べない」とすると、
DFS では**深い経路で先に見つけた状態に、後から浅い経路で来ても調べ直せない**ため、深さ制限の中にある解を見落とすことがあります。
そこで `best_depth`（dict：状態キー → 到達した最も浅い深さ）を使い、**今のほうが浅ければもう一度調べます**。
""")
hints(
    "BFS とほとんど同じ形です。違うのは (1) 取り出す場所（末尾）、(2) 経路を状態と一緒にスタックに入れること、(3) 訪問済みを「深さ付き」で覚えることです。",
    "スタックは普通のリスト。`stack.append((状態, 深さ, 経路のリスト))`、`stack.pop()`。経路は `path + [move]` で新しいリストを作る（同じリストを共有しない）。dict の `get(key)` で記録された深さを取り出せる。",
    """
    （BFS と同じ準備。キューの代わりに スタック ← [(開始状態, 0, [])]、best_depth ← {開始状態のキー: 0}）
    スタックが空でない間:
        制限を確かめる。(状態, 深さ, 経路) ← スタックの末尾
        深さが制限に達していたら → 覚えておいて次へ
        次の状態をそれぞれ:
            記録された深さ ≤ 深さ + 1 なら → 重複として次へ
            best_depth を 深さ + 1 にする。完成なら → 経路 + [操作] で SOLVED
            スタックに積む
    """)
md(CHECK)
code(f"""
{RELOAD}
three = cube.scramble("R U F'")
checker.check("R U F'（深さ 3 まで）→ 3 手以内の解で、適用すると完成する",
              lambda: search.depth_limited_dfs(three, max_depth=3),
              predicate=lambda r: r.status == SOLVED and len(r.solution) <= 3
              and cube.apply_moves(three, r.solution) == cube.solved_state())
checker.check("1 つの経路を深く進む（展開の深さが 0, 1, 2 の順）",
              lambda: search.depth_limited_dfs(cube.scramble("R U F' D"), max_depth=3).expanded_depths[:3], [0, 1, 2])
checker.check("探索候補（スタック）は小さい（54 以下）",
              lambda: search.depth_limited_dfs(cube.scramble("R U F' D"), max_depth=3).max_frontier, predicate=lambda m: m <= 54)
checker.check("深さ 2 まで → depth_limit、訪問済み 262",
              lambda: (lambda r: (r.status, r.visited))(search.depth_limited_dfs(three, max_depth=2)), (DEPTH_LIMIT, 262))
checker.check("U' F' B（深さ 3 まで）→ 浅い経路から来た状態を調べ直し、解を見落とさない",
              lambda: search.depth_limited_dfs(cube.scramble("U' F' B"), max_depth=3).status, SOLVED)
checker.check("生成状態数の制限 → node_limit",
              lambda: search.depth_limited_dfs(cube.scramble("R U F' D2 L"), max_depth=5, max_nodes=500).status, NODE_LIMIT)
""")
md(f"""
## 6.2 B1-L2-2　双方向 BFS `bidirectional_bfs`（選択）

{TASK2}

開始状態からの BFS と、**完成状態からの BFS** を同時に進め、両側の探索が出会ったところで経路をつなぎます。
片側だけで深さ d まで調べる代わりに、両側から深さ d/2 ずつ調べればよいので、調べる状態の数を大きく減らせます。

```text
 開始状態 ○──○──○──◎──○──○──○ 完成状態
          前から →      ← 後ろから（逆操作で戻る）
```

注意すること：
- 完成状態側で操作 `m` を使って進んだ道は、開始状態側から見ると**逆操作** `cube.inverse_move(m)` で戻る道です。
- **1 層（同じ深さの状態すべて）ずつ**交互に広げます。1 状態ずつ交互に広げて、最初に出会った経路をすぐ返すと、
  最短でない解になることがあります（2×2×2 の `F' R2 F2` は最短 3 手なのに、4 手の解が返ることがあります）。
  出会った経路が見つかったら、その層を最後まで調べて、最も短い経路を選ぶと安全です。
- 18 種類の操作は、どれも逆操作が操作の集合に含まれています。含まれていない操作の集合では使えません。
""")
hints(
    "2 つの BFS を 1 層ずつ交互に進めます。生成した状態が「反対側の parent」にあれば、2 つの経路がつながります。",
    "`parent` を 2 つ（開始側・完成側）。1 層分の状態をリストに入れ、そのリストを全部展開して次の層のリストを作る。逆操作は `cube.inverse_move`。",
    """
    （準備）両側の parent と、両側の「今の層」のリストを作る
    両側の層が空でない間:
        深さの合計が上限なら → DEPTH_LIMIT
        状態が少ない側の層を全部展開して、次の層を作る
            新しい状態が反対側の parent にあれば、つながった経路の長さを比べて最短を覚える
        最短の経路を覚えていれば → SOLVED
    → NOT_FOUND
    経路 = 開始側の復元 + （完成側を逆にたどった逆操作の列）
    """)
md(CHECK)
code(f"""
{RELOAD}
five = cube.scramble("R U F' D2 L")
checker.check("R U F' D2 L → 5 手で、適用すると完成する", lambda: search.bidirectional_bfs(five),
              predicate=lambda r: r.status == SOLVED and len(r.solution) == 5
              and cube.apply_moves(five, r.solution) == cube.solved_state())
checker.check("R R → R2（最短）", lambda: search.bidirectional_bfs(cube.scramble("R R")).solution, ["R2"])
checker.check("2×2×2 の F' R2 F2 → 3 手（1 層ずつ広げないと 4 手になることがある）",
              lambda: len(search.bidirectional_bfs(cube.scramble("F' R2 F2", 2)).solution), 3)
checker.check("逆操作がない操作の集合 → ValueError",
              lambda: checker.raises(ValueError, lambda: search.bidirectional_bfs(five, moves=["R", "U"])), True)
""")
md(f"""
## 6.3 B1-L2-3　深さごとの状態数 `count_states_by_depth`

{TASK2}

開始状態から**最短でちょうど d 手**で着く、互いに異なる状態の数を数えます（d = 0, 1, …, max_depth）。
第8章で、探索木のノード数（18、18 × 18、…）と比べるために使います。

- **出力の例**：`count_states_by_depth(cube.solved_state(), max_depth=2)` → `[1, 18, 243]`
- 1 層ずつ数える。記録した状態の数が `max_nodes` を超えたら、その層は数えずに、数え終わった層だけを返す。
""")
hints(
    "BFS を 1 層ずつ進めるのと同じです。「今の層」の状態から次の状態を作り、まだ見ていない状態だけを「次の層」に入れます。次の層の大きさが、その深さの状態数です。",
    "見た状態は `set` に入れる（`state_key` を使う）。層はリストで持つ。`len()` で数える。",
    """
    見た ← {開始状態}、今の層 ← [開始状態]、数 ← [1]
    max_depth 回 くり返す:
        次の層 ← 今の層の各状態の、まだ見ていない次の状態（見たら記録）
        記録した数が max_nodes を超えたら → 数 を返す（この層は入れない）
        数 に 次の層の大きさ を追加し、今の層 ← 次の層
    数 を返す
    """)
md(CHECK)
code(f"""
{RELOAD}
checker.check("3×3×3、深さ 3 まで", lambda: search.count_states_by_depth(cube.solved_state(), max_depth=3), [1, 18, 243, 3240])
checker.check("2×2×2、深さ 4 まで", lambda: search.count_states_by_depth(cube.solved_state(2), max_depth=4), [1, 9, 54, 321, 1847])
checker.check("U の操作だけ", lambda: search.count_states_by_depth(cube.solved_state(), ["U", "U'", "U2"], max_depth=3), [1, 3, 0, 0])
checker.check("max_nodes=100 で打ち切り", lambda: search.count_states_by_depth(cube.solved_state(), max_depth=3, max_nodes=100), [1, 18])
checker.summary()
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　探索性能の測定と比較

## 7.1 公平な比較の条件

- **同じ開始状態**（`data/scramble_cases.json` の id または seed を記録）、**同じ操作の集合**（HTM の 18 種類）、**同じ制限**で比べる。
- 先に**解が正しいか**（適用すると完成するか）を確かめてから、速さを比べる（`verified` 列）。
- 時間は 3 回測って**中央値**。表示や状態の生成の時間は含めない（`benchmark.py` が探索関数の中の時間だけを使う）。
- PC・Python のバージョン・測定日を記録する。**実際に測っていない数値を、結果として書かない。**

| 列 | 意味 |
| --- | --- |
| `status` | 結果（solved / not_found / depth_limit / node_limit / time_limit） |
| `solution_length` | 解の手数（HTM） |
| `expanded` | 展開ノード数 |
| `generated` | 生成状態数 |
| `duplicates` | 重複状態数（生成したが記録済みだった数） |
| `max_frontier` | 探索候補（キュー・スタック）の最大の大きさ |
| `visited` | 訪問済み状態数（記録した状態の数） |
| `time_median` | 探索時間の中央値（秒） |
""")
md(f"{TEACHER} BFS・DFS・双方向 BFS を、同じ条件（深さ 4 まで、生成状態数 20 万まで）で比べます。未実装のアルゴリズムは飛ばします。")
code(f"""
{RELOAD}
algorithms = {{"BFS": search.bfs, "DFS": search.depth_limited_dfs, "BiBFS": search.bidirectional_bfs}}
case_ids = ["one_R", "two_R_U", "three_R_U_Fp", "four_mixed", "2x2_four_sexy"]
rows = benchmark.run_benchmark(algorithms, [benchmark.find_case(c) for c in case_ids],
                               max_depth=4, max_nodes=200_000, timeout_seconds=10, repeat=3)
benchmark.print_table(rows)
""")
md(f"""
{EXPERIMENT} **スクランブルの長さと探索の量**（RQ3）。seed を固定したランダムなスクランブルで、BFS の量がどう増えるかを測ります。
最初は 1〜4 手にしてあります。**5 手以上は、`max_nodes` と PC のメモリに注意して、少しずつ増やしてください**
（3×3×3 の BFS は、5 手で約 40 万の状態を生成します）。
""")
code(f"""
{RELOAD}
LENGTHS = [1, 2, 3, 4]          # 【実験条件】スクランブルの長さ
SEEDS = [1, 2, 3]               # 【実験条件】seed（同じ長さで 3 種類）
growth_cases = [{{"id": f"len{{n}}_seed{{s}}", "size": 3, "scramble": " ".join(cube.random_scramble(n, seed=s))}}
                for n in LENGTHS for s in SEEDS]
growth_rows = benchmark.run_benchmark({{"BFS": search.bfs}}, growth_cases, max_depth=4, max_nodes=200_000, repeat=1)
benchmark.print_table(growth_rows, columns=("case_id", "scramble_length", "status", "solution_length",
                                            "expanded", "generated", "visited", "time_median"))
""")
md(f"""
{EXPERIMENT} **重複を防ぐ効果**。重複状態を記録しない「木の探索」なら、深さ d までに生成する状態の数は 18 + 18² + … になります。
実際の BFS の生成状態数・訪問済み状態数と比べます。
""")
code(f"""
{RELOAD}
if not growth_rows:
    print("[スキップ] BFS が未実装のため、上の実験の結果がありません")
for row in growth_rows:
    if row["status"] == SOLVED and row["solution_length"]:
        d = row["solution_length"]
        tree = sum(18 ** k for k in range(1, d + 1))
        print(f"{{row['case_id']:<12}} 最短 {{d}} 手: 木なら最大 {{tree:>9,}} 個を生成 / BFS の生成 {{row['generated']:>7,}}"
              f"（うち重複 {{row['duplicates']:>6,}}）/ 記録した状態 {{row['visited']:>7,}}")
""")
md(f"{TEACHER} `list.pop(0)` と `deque.popleft()` の速さの違い（キューの実装の影響）。")
code("""
import time
from collections import deque

for n in (20_000, 40_000, 80_000):
    data = list(range(n))
    t = time.perf_counter()
    while data:
        data.pop(0)
    t_list = time.perf_counter() - t
    data = deque(range(n))
    t = time.perf_counter()
    while data:
        data.popleft()
    t_deque = time.perf_counter() - t
    print(f"n={n:>6,}: list.pop(0) {t_list:.4f} 秒 / deque.popleft() {t_deque:.4f} 秒")
""")
md(f"""
{TEACHER} **メモリの使用量**（`tracemalloc`）。探索 1 回で Python が確保したメモリの最大値を測ります。
`tracemalloc` を使うと探索が遅くなるので、時間とは別に測ります。プロセス全体のメモリ使用量とは一致しません。
""")
code(f"""
{RELOAD}
start = benchmark.case_state(benchmark.find_case("four_mixed"))
for name, func in [("BFS", search.bfs), ("DFS", search.depth_limited_dfs)]:
    measured = checker.run_if_implemented(name, lambda: benchmark.measure_peak_memory(func, start, max_depth=4))
    if measured is not None:
        result, peak = measured
        print(f"{{name}}: {{result.status}}、最大候補数 {{result.max_frontier:,}}、訪問済み {{result.visited:,}}、"
              f"メモリの最大 {{peak / 1024 / 1024:.1f}} MB")
""")
md(f"""
{THINK}（結果の表を README またはレポートに貼り、次を説明する）
- スクランブルの長さ（最短手数）が 1 増えると、BFS の生成状態数はおよそ何倍になるか。第8章の分岐数と比べる。
- BFS と DFS で、`max_frontier`・`visited`・メモリの最大値はどう違うか。DFS の `visited` が小さくならないのはなぜか（`best_depth` を使っているため）。
- DFS が見つけた解は最短か。最短でないなら、その理由は何か。
- 双方向 BFS を実装した場合、BFS と比べて生成状態数はどのくらい減ったか。理論（b^d と 2 × b^(d/2)）と比べる。
- `node_limit` や `time_limit` で止まった結果を、「解がない」と書いていないか。
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　状態数と計算量の理論的分析

## 8.1 色の塗り方の数と、到達できる状態の数

**色の塗り方の数**（6 色を 9 枚ずつ、54 マスに塗る方法）と、**面を回して実際に到達できる状態の数**は、まったく違う量です。
色をはがして貼り直さない限り、ほとんどの塗り方は作れません。
""")
md(TEACHER)
code("""
for n in (2, 3):
    print(f"{n}×{n}×{n}: 色の塗り方 {state_space.sticker_colorings(n):.3e} 通り")
print()
print(f"2×2×2 の到達可能な状態数: {state_space.states_2x2x2():,}")
print(f"3×3×3 の到達可能な状態数: {state_space.states_3x3x3():,}")
print(f"4×4×4 の到達可能な状態数: {state_space.states_4x4x4():,}")
print(f"4×4×4 / 3×3×3 = 約 {state_space.states_4x4x4() / state_space.states_3x3x3():.2e} 倍")
""")
md("""
## 8.2 3×3×3 の状態数 43,252,003,274,489,856,000 の意味

**数え方の前提**：面を回す操作だけで到達できる状態を数える。センターは固定されている（キューブ全体の向きは数えない）。

| 部分 | 数 | 理由 |
| --- | --- | --- |
| コーナー 8 個の並べ方 | 8! | 8 個の位置への並べ方（**順列**） |
| コーナーの向き | 3⁷ | 1 個に 3 通り。ただし最後の 1 個の向きは、他の 7 個で決まる |
| エッジ 12 個の並べ方 | 12! | 順列 |
| エッジの向き | 2¹¹ | 1 個に 2 通り。最後の 1 個は他の 11 個で決まる |
| **パリティ制約** | ÷ 2 | コーナーの並べ替えとエッジの並べ替えの偶奇（偶置換か奇置換か）は必ず一致する |

8! × 3⁷ × 12! × 2¹¹ ÷ 2 = 43,252,003,274,489,856,000（約 4.33 × 10¹⁹）

**ほかのサイズ**（前提：キューブ全体の向きの違いは同じ状態とみなす。4×4×4 は同じ色のセンターを区別しない）

| サイズ | 式 | 状態数 |
| --- | --- | --- |
| 2×2×2 | 8! × 3⁷ ÷ 24 | 3,674,160 |
| 4×4×4 | 8! × 3⁷ × 24!² ÷ ((4!)⁶ × 24) | 約 7.40 × 10⁴⁵ |

- 2×2×2・4×4×4 には動かないセンターがないので、キューブ全体の向き（24 通り）で割っています。
- 前提を変えると数が変わります（例：3×3×3 で全体の向きを区別すると 24 倍）。**前提の違う数を並べて比べないでください。**
- 出典：Wikipedia（英語版）"Pocket Cube"・"Rubik's Cube"・"Rubik's Revenge"（2026 年 11 月参照）。研究で使うときは、自分でも出典を確認してください。

## 8.3 N×N×N のパーツの数

| | 2×2×2 | 3×3×3 | 4×4×4 | 5×5×5 | N×N×N |
| --- | ---: | ---: | ---: | ---: | --- |
| コーナー | 8 | 8 | 8 | 8 | 8 |
| エッジ | 0 | 12 | 24 | 36 | 12(N−2) |
| センター | 0 | 6 | 24 | 54 | 6(N−2)² |

- 奇数 N には面の中心に動かないセンターがあり、偶数 N にはない。偶数 N では全体の向きの扱いが問題になる。
- N ≥ 4 では同じ色のセンターが複数あり、見分けられない。区別するかどうかで数が変わる。
- 内側の層も回せるようになり、操作の種類が増える（この教材の `cube.py` は外側の面の回転だけ）。
- **状態数の一般式は、この教材では提供していません**（`state_space.states_nxnxn` は Level 3 の課題）。文献で確かめ、出典と前提を書いてください。
""")
md(f"""
## 8.4 探索木のノード数と、実際の状態数

{PRACTICE} 重複を考えない**探索木**で、深さ d にあるノードの数を計算します。

- 何も工夫しない場合：深さ d のノード数は 18^d
- 同じ面を続けて回さない場合（例：`R` の直後に `R`・`R'`・`R2` を使わない）：深さ 1 は 18、深さ 2 以降は前の深さの 15 倍

`tree_nodes` と `pruned_nodes` を、深さ 0〜5 のリストにしてください（深さ 0 は 1）。
""")
code("""
tree_nodes = None      # TODO: [1, 18, 18**2, ...]（深さ 0〜5 の 6 個）
pruned_nodes = None    # TODO: [1, 18, 18*15, ...]（深さ 0〜5 の 6 個）

checker.check("tree_nodes の深さ 2", lambda: checker.todo(tree_nodes)[2], 324)
checker.check("pruned_nodes の深さ 3", lambda: checker.todo(pruned_nodes)[3], 4050)
""")
md(f"{TEACHER} 実際の状態数（`count_states_by_depth`、第6章）と比べます。深さ 5 は約 57 万の状態を記録するので、ここでは深さ 4 までにしています。")
code(f"""
{RELOAD}
actual = checker.run_if_implemented("count_states_by_depth",
                                    lambda: search.count_states_by_depth(cube.solved_state(), max_depth=4))
if actual is not None and isinstance(tree_nodes, list) and isinstance(pruned_nodes, list):
    print(f"{{'深さ':>4}} {{'木（18^d）':>12}} {{'枝刈りした木':>12}} {{'実際の状態数':>12}}")
    for d, count in enumerate(actual):
        print(f"{{d:>4}} {{tree_nodes[d]:>12,}} {{pruned_nodes[d]:>12,}} {{count:>12,}}")
elif actual is not None:
    print("実際の状態数:", actual, "（tree_nodes・pruned_nodes の練習を終えると、並べて表示します）")
""")
md(f"""
## 8.5 分岐数と探索の量

分岐数（1 つの状態から次に進める状態の数）を b、解の深さを d とすると、単純化した探索木のモデルでは：

| アルゴリズム | 時間 | 探索候補・記録のメモリ |
| --- | --- | --- |
| BFS | O(b^d) | O(b^d) |
| 深さ制限付き DFS | O(b^d) | 探索候補は O(b·d)（ただし `best_depth` を使うと記録は O(b^d)） |
| 双方向 BFS | 条件が整えば O(b^(d/2)) | O(b^(d/2)) |

実際のキューブでは、重複や「打ち消し合う操作」があるので、実測値は理論値と一致しません（8.4 の表）。

**全探索の限界**：3×3×3 のどの状態も 20 手（HTM）以内で解けることが 2010 年に証明されています。
しかし、深さ 20 まで BFS で調べるには、ほぼすべての状態（約 4.3 × 10¹⁹）を記録する必要があります。
""")
md(f"{PRACTICE} 1 秒間に 100 万状態を調べられるとして、3×3×3 の全状態を調べるのに何年かかるかを計算します（1 年 = 365 日とする）。")
code("""
states_per_second = 1_000_000
years = None     # TODO: state_space.states_3x3x3() と states_per_second から計算する

checker.check("全状態を調べる年数（約 137 万年）", lambda: round(checker.todo(years) / 10_000) * 10_000, 1_370_000)
""")
md(f"""
{THINK}
- 1 状態を 54 バイトで保存するとしたら、3×3×3 の全状態の保存に何バイト必要か。今の PC のメモリと比べる。
- 「状態数が多いこと」と「最短解が長いこと」は同じではない。3×3×3 は状態が約 4.3 × 10¹⁹ 個あるのに、20 手以内で解ける理由を考える。
- 4×4×4 の状態数は 3×3×3 の約 1.7 × 10²⁶ 倍。BFS では、どの深さで PC のメモリが足りなくなるか、8.4 の増え方から見積もる。
- だから、A*・IDA*（ヒューリスティックで探す範囲を絞る）や、段階的解法（問題を小さな問題に分ける）が必要になる。第9章を読んで説明する。
""")

# ======================================================================
# 第9章
# ======================================================================
md(f"""
# 第9章　Level 3 発展課題とチーム独自開発

## 9.1 Level 3 発展課題（選択。1 つ以上）

{LEVEL3} ひな形は `advanced_search.py` にあります（完成コードはありません）。

| No. | テーマ | 内容・評価方法 |
| --- | --- | --- |
| L3-1 | 反復深化 DFS（IDDFS） | 深さ制限を 0, 1, 2, … と増やす。最初の解が最短になる理由を説明し、BFS と時間・メモリを比べる |
| L3-2 | ヒューリスティック関数の設計 | 「色が違うステッカーの数」をそのまま残り手数とすると、**許容的でない**（実際より大きくなる）ことを示す |
| L3-3 | 許容的なヒューリスティック | 実際の残り手数を決して超えない h(n) を作る。BFS の最短手数と比べて確かめる |
| L3-4 | A* 探索 | f = g + h が小さい状態から展開（`heapq`）。h が許容的なら最短解。h = 0 なら BFS と同じ手数 |
| L3-5 | IDA* | f のしきい値を増やす DFS。A* とメモリを比べる |
| L3-6 | 回転操作の枝刈り | 同じ面の連続・向かい合う面の順番を除く。最短解を見落とさない理由と、生成状態数の減り方を示す |
| L3-7 | リングバッファーのキュー | 自分で作ったキューで BFS を動かし、`deque` と `list.pop(0)` と速さを比べる |
| L3-8 | 双方向探索の改善 | 双方向 BFS で、メモリや展開数をさらに減らす工夫 |
| L3-9 | 状態表現の効率化 | 状態キーを文字列・整数などにして、メモリと時間を比べる |
| L3-10 | 2×2×2 と 3×3×3 の比較 | 同じアルゴリズムで、深さごとの状態数・時間を比べる。2×2×2 の結果を 3×3×3 の性能と考えない |
| L3-11 | 段階的解法の調査 | 4×4×4 の Reduction Method（センター → エッジのペア → 3×3×3 として解く → パリティの処理）を調べ、探索アルゴリズムとの目的の違いを説明する |
| L3-12 | N×N×N の一般化 | `state_space.states_nxnxn(n)` を、文献で確かめた式で実装する（出典と前提を書く） |

> **ヒューリスティックの許容性**：A* や IDA* が最短解を保証するのは、h(n) が実際の残り手数を**決して超えない**（許容的な）ときだけです。
> 3×3×3 の 1 回の操作で位置が変わるステッカーは 20 枚なので、「色が違うステッカーの数」をそのまま使うと許容的ではありません。
> 許容的だと主張するときは、理由（証明）と実験の両方を示してください。

> **段階的解法**は、BFS や A* のような「経路を探す方法」ではなく、「問題を小さな問題に分ける戦略」です。
> 一般に最短解は保証しませんが、各段階の状態空間が小さくなるので、現実的な時間で解けます。

## 9.2 チーム独自開発（1 つ以上を推奨）

提供された TODO を実装するだけで終わらず、チームで 1 つ以上の機能や分析を企画してください。

| 候補 | 例 |
| --- | --- |
| 操作インターフェース | 操作を入力して、展開図を更新しながら遊べるプログラム |
| 可視化 | 解法のアニメーション、探索ノード数のグラフ、3D 表示（matplotlib などを自分で追加する） |
| 分析 | スクランブルの難しさ（最短手数）の分布、深さと計算時間の関係、2×2×2 と 3×3×3 の比較 |
| アルゴリズム | 探索アルゴリズムの追加、重複探索を減らす工夫、ヒューリスティックの比較 |
| 入力の検証 | ユーザーが入力した状態が、色の数などの点で正しいかを調べる |

企画書には、**目的・実装する内容・テストの方法・評価の方法（何を測って、何と比べるか）**を書いてください。
実験の結果を CSV にするときは `benchmark.save_csv(rows, "results/xxx.csv")` を使えます（`results/` は Git で追跡しない設定です）。

## 9.3 発表で説明すること

1. 状態の表し方と、そのデータ構造を選んだ理由（RQ1）
2. BFS・DFS の仕組みと違い、訪問済みの管理、最短性の条件（RQ2）
3. 実験の条件と結果の表、計算量との比較（RQ3）
4. 状態空間の大きさと、全探索の限界、発展的な方法が必要な理由（RQ4）
5. チーム独自開発の目的・方法・結果・限界
""")
md("**【教員提供コード】** 最後に、`search.py` の実装状況をまとめて確かめます。")
code(f"""
{RELOAD}
checker.reset()
checker.check("L1-1 is_solved", lambda: search.is_solved(cube.solved_state()), True)
checker.check("L1-2 state_key", lambda: search.state_key(cube.scramble("R R")) == search.state_key(cube.scramble("R2")), True)
checker.check("L1-3 successors", lambda: len(search.successors(cube.solved_state(), cube.ALL_MOVES)), 18)
checker.check("L1-4a reconstruct_path", lambda: search.reconstruct_path({{"S": None, "A": ("S", "R")}}, "A"), ["R"])
checker.check("L1-4b bfs", lambda: len(search.bfs(cube.scramble("R U F'")).solution), 3)
checker.check("L2-1 depth_limited_dfs", lambda: search.depth_limited_dfs(cube.scramble("R U"), max_depth=2).status, SOLVED)
checker.check("L2-2 bidirectional_bfs（選択）", lambda: len(search.bidirectional_bfs(cube.scramble("R U F'")).solution), 3)
checker.check("L2-3 count_states_by_depth", lambda: search.count_states_by_depth(cube.solved_state(), max_depth=2), [1, 18, 243])
checker.summary()
""")


# ======================================================================
# 書き出し
# ======================================================================
def source_fingerprint(nb_cells):
    """セルの種類と内容（source）だけから作る指紋。メタデータや実行結果は含めない。"""
    payload = json.dumps([[c["cell_type"], c["source"]] for c in nb_cells], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def overwrite_problem(path):
    """path の Notebook を上書きしてはいけない理由を返す（上書きしてよければ None）。"""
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
        cell.id = f"cell-{i:03d}"   # 再生成しても同じ内容になるよう、セル ID を連番で固定する
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    nb.metadata[GENERATOR_KEY] = {
        "note": "scripts/build_notebook.py で生成。再生成時に、生成後の編集を検出するための指紋。",
        "source_fingerprint": source_fingerprint(nb.cells),
    }
    nbformat.validate(nb)
    return nb


def main():
    parser = argparse.ArgumentParser(description="B-1 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT), help="出力先（既定：B1_rubiks_cube_starter.ipynb）")
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir b1-rubiks-cube-solving --notebook main\n"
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
    n_check = sum(c.cell_type == "markdown" and c.source.startswith(CHECK) for c in cells)
    n_todo = sum(c.cell_type == "code" and "TODO" in c.source for c in cells)
    print(f"作成: {output.name}（Markdown セル {n_md} 個、コードセル {n_code} 個、動作確認 {n_check} か所、"
          f"Notebook 内の練習の TODO セル {n_todo} 個）")


if __name__ == "__main__":
    main()
