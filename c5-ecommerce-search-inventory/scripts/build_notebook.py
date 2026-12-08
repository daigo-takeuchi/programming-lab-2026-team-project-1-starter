"""統合 Notebook（C5_ec_search_inventory_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.c5_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- A-1 の build_notebook.py の仕組み（md/code/task/hints、セル ID の連番固定、指紋による上書き防止）を C-5 向けに書き直したもの。
- 学生実装課題のセルは「# 【学生実装課題：Level N】C5-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- 「# 【教員提供：索引の組み合わせ】」のセルは、学生の関数を組み合わせた店舗データの操作（テストでも読み込む）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。

使い方（c5-ecommerce-search-inventory ディレクトリで）:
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
OUTPUT = PROJECT_DIR / "C5_ec_search_inventory_starter.ipynb"
GENERATOR_KEY = "c5_generator"
COMBINE_PREFIX = "# 【教員提供：索引の組み合わせ】"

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
# C-5：ECサイトの商品検索・在庫管理
## E-commerce Product Search and Inventory Management：検索・在庫更新・索引の維持のトレードオフ

プログラミング演習　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。** 外部のサイト・API・データベースにも接続しません。
> - **学生が実装する関数は、すべてこの Notebook の中**にあります（「【学生実装課題】」のセル）。`.py` ファイルは教員提供なので、編集する必要はありません。
> - 商品データはすべて**架空のもの（合成データ）**です。実在の顧客・購買履歴・企業のデータは使いません。決済・Web 画面・ログイン機能は作りません。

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

## 0.1 背景

EC サイト（通販サイト）では、商品ページを表示するとき・カートに入れるとき・注文を処理するときに、**商品IDから商品の情報を探す処理**が大量に行われます。
同時に、**購入・入荷による在庫の更新**や、**商品の登録・削除**も起こります。
検索を速くするための「索引（インデックス）」を作ると検索は速くなりますが、**作る時間・メモリ・更新のたびに索引を正しく保つ手間**がかかります。

## 0.2 中心の問い

> **検索と在庫更新が繰り返される EC サイトでは、どのデータ構造とアルゴリズムの組み合わせが、正確性と処理効率の両面から適切か？**

| RQ | 問い | 章 |
| --- | --- | --- |
| RQ1 商品検索の性能 | 線形探索・二分探索・辞書（dict）による商品IDの検索で、商品数 N・検索の成功率・前処理（索引の構築）によって、時間はどう違うか | 第3・4・8章 |
| RQ2 条件検索と並べ替え | カテゴリ・価格帯による検索と、価格順の並べ替えを、正しく（同じ価格の商品の順番も決めて）行えるか。ID の完全一致検索と何が違うか | 第5章 |
| RQ3 在庫更新と整合性 | 入荷・販売・商品の登録・削除で、在庫が負にならず、複数の索引が食い違わないようにするには、どうすればよいか | 第6・7章 |
| RQ4 検索と更新のトレードオフ | 検索と更新の比率が変わると、どの方式が有利になるか。前処理と索引の維持のコストは回収できるか | 第8章 |

> 改訂前の C5 の研究課題（RQ1 商品検索の性能差、RQ2 価格順ソート、RQ3 在庫更新とデータ構造）は、上の RQ1〜RQ3 に引き継いでいます。

## 0.3 Level と必須・選択

| Level | 内容 | 扱い | 章 |
| --- | --- | --- | --- |
| Level 0 | 商品データの形と、3 つの方式の考え方を理解する（予測してから実行） | 全員 | 第2章 |
| Level 1 | 線形探索・ソート済みの索引・二分探索・dict の索引・カテゴリ検索・入荷・販売 | **必須 7 関数** | 第3〜6章 |
| Level 2 | 価格帯検索・価格順の並べ替え・低在庫の抽出・ソート済みの索引への追加と削除・リストからの削除・商品情報の更新 | **必須 7 関数** | 第5〜7章 |
| Level 3 | 商品名の部分一致検索・カテゴリ別の索引・複数条件の検索・カートの一括購入 | 選択 4 関数 | 第5・6章 |
| 実験 | 商品数・成功率・前処理・更新コスト・検索と更新が混ざった業務（実験 1〜5） | **必須**（教員提供のコードで実行） | 第8章 |
| 独自研究 | チームで問いと仮説を立て、実装・実験・分析・考察する | **必須** | 第9章 |

**必須の関数は 14 個**です。必須の関数だけで、第8章の実験 1〜5 がすべて実行できます（選択の関数には依存しません）。

## 0.4 A1（線形探索と二分探索）との違い

A1 は探索アルゴリズム**そのもの**（探索回数・最悪の回数・ソートを含めた損益分岐点）を調べる課題です。
C5 は探索を**商品データの管理**に使います。属性の多いレコード、商品の追加・削除、在庫の変化、**索引を正しく保つコスト**、検索と更新の比率による優劣の変化が中心です。

## 0.5 作業の進め方

説明を読む → 結果を**予測**する → TODO を実装する → そのセルを実行する → すぐ下の【動作確認】セルを実行する → 直す → 実験する → 考察する

| 項目 | 内容 |
| --- | --- |
| 学生が編集する場所 | この Notebook の【学生実装課題】セル、第9〜11章の【記入欄】、独自研究のために追加するセル |
| 関数を直したとき | 直したセルを実行してから、【動作確認】セルと、その関数を使う実験のセルを実行し直す |
| Kernel を再起動したとき | 「再起動」→「すべて実行」（学生実装課題のセルも実行し直さないと、関数が定義されない） |
| テスト | Notebook を保存（Ctrl+S）してから、ターミナルで `python -m unittest discover -s tests -v` |

## 0.6 チームでの進め方（例。固定しすぎない）

| 担当 | 3 人の例 | 4 人の場合 |
| --- | --- | --- |
| A | 商品検索（第3・4章）と実験 1〜3 | 同じ |
| B | 条件検索・並べ替え（第5章）と Level 3 | 同じ |
| C | 在庫管理・索引の維持（第6・7章）と実験 4・5 | 在庫管理と索引の維持 |
| D | — | 実験 4・5 と独自研究の実験設計 |

**全員が何らかの形で実装・テスト・実験に関わるようにしましょう**（1 人だけが実装し、ほかの人は資料作りだけ、という分担は避けましょう）。
Notebook を複数人で同時に編集すると Git で衝突しやすいので、担当セルを決め、branch を分け、統合担当者が本体にまとめます。
コミットする前に実行結果を消し（「出力をすべてクリア」）、統合した後は「再起動」→「すべて実行」で確かめます。

## 0.7 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜4章（環境・データ・検索・索引） | 3〜5 時間 |
| 第5〜7章（条件検索・在庫管理・索引の維持） | 4〜6 時間 |
| 第8章（実験 1〜5・考察） | 3〜5 時間 |
| 第9〜11章（独自研究・まとめ・発表準備） | チームの計画による |
""")

# ======================================================================
# 第1章
# ======================================================================
md("""
# 第1章　実行環境の確認

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code の「Python: Select Interpreter」） |
| **Jupyter Kernel** | この Notebook のセルを実行する Python（右上の「カーネルの選択（Select Kernel）」）。Interpreter とは別に選ぶ |
| **ipykernel** | その Python を Kernel として使うためのパッケージ |

下のセルの `Python executable` に、この課題用の仮想環境（`.venv`）の Python が表示されていれば、正しく選べています。

**表示の意味**（この Notebook 全体で共通）

| 表示 | 意味 | すること |
| --- | --- | --- |
| `[OK]` | 期待どおり | 次へ進む |
| `[NG]` | 結果が期待と違う、または変えてはいけないデータが変わった | 実装を直す |
| `[未実装]` | `NotImplementedError`（まだ TODO のまま） | 課題を実装する |
| `[スキップ]` | 実験に必要な関数がまだ未実装なので、実験を実行しなかった | 必要な関数を実装してから実行し直す |
| `[エラー]` | 予期しない例外（実装の誤り）。種類・メッセージ・場所を表示する | 表示された場所を直す |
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
if not Path("ecdata.py").exists() and Path("c5-ecommerce-search-inventory", "ecdata.py").exists():
    os.chdir("c5-ecommerce-search-inventory")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing_files = [f for f in ["ecdata.py", "eccheck.py", "ecbench.py", "ecviz.py", "visual_style.py", "data/sample_products.csv"]
                 if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing_files else f"見つかりません {missing_files}")
found = importlib.util.find_spec("matplotlib") is not None
print(f"[確認] matplotlib: {'あり' if found else 'なし（図の代わりに文字で表示します）'}")
if not found:
    print("  → この Kernel の Python に入れるには、新しいセルで  %pip install matplotlib  を実行します")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import copy
import random
import tracemalloc

import ecbench
import eccheck
import ecdata
import ecviz
from eccheck import check, check_raises, check_state, run_if_implemented

FONT = ecviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("準備ができました。図の日本語表示:", "あり" if ecviz.label("あ", "") else "なし（英語で表示します）")
""")
md("**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
import bisect

import ecdata
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　商品データの理解（Level 0）

**学修目標**：商品レコードの属性と制約を説明でき、list と dict で商品を持つ方法の違いを説明できる。

## 2.1 商品レコード

1 つの商品を、1 つの辞書（dict）で表します。

```python
{"id": 1007, "name": "Notebook", "category": "Stationery", "price": 350, "stock": 20}
```

| 属性 | 意味 | 制約 | 一意か |
| --- | --- | --- | --- |
| `id` | 商品ID | 整数 | **一意**（同じ ID の商品は 2 つない） |
| `name` | 商品名 | 空でない文字列 | **一意とは限らない**（同じ名前の別商品があってよい） |
| `category` | カテゴリ | 空でない文字列 | 一意ではない（多くの商品が同じカテゴリ） |
| `price` | 価格（円） | **0 以上の整数**（金額に小数 float を使わない） | — |
| `stock` | 在庫数 | **0 以上の整数**（負にならない） | — |

商品IDの重複は**データの誤り**ですが、商品名やカテゴリの重複は**普通のこと**です。この区別が、検索方法の選び方に関係します。

## 2.2 Tiny データ（`data/sample_products.csv`、20 件）

架空の商品 20 件です。商品ID（1001〜1020）は**昇順に並んでいません**。同じ価格の商品・在庫 0 の商品・4 つのカテゴリがあります。
**手で検索結果を確かめられる大きさ**なので、関数の動作確認に使います。大きいデータ（100〜100,000 件）は、実験のときに `ecdata.generate_products(n, seed)` で作ります（固定の seed で、毎回同じデータ）。
""")
md(TEACHER)
code("""
TINY = ecdata.load_products("data/sample_products.csv")
print(f"{len(TINY)} 件")
ecbench.print_table(TINY)
print()
print("問題のある商品:", [p["id"] for p in TINY if ecdata.product_problems(p)] or "なし")
print("カテゴリ:", sorted({p["category"] for p in TINY}))
""")
md(f"""
{PREDICT}
- `ecdata.product_problems` は、次の商品にどんな問題を見つけるでしょうか。`{{"id": 9, "name": "Pen", "category": "Stationery", "price": -100, "stock": 2.5}}`
- 商品ID 1013 の商品を探すとき、このリストの先頭から何件調べれば見つかるでしょうか。存在しない商品ID 2000 なら何件でしょうか。
""")
md(TEACHER)
code("""
print(ecdata.product_problems({"id": 9, "name": "Pen", "category": "Stationery", "price": -100, "stock": 2.5}))
print("1013 は先頭から", [p["id"] for p in TINY].index(1013) + 1, "件目（確認用に list.index を使っています）")
""")
md("""
## 2.3 商品を持つ 3 つの方式

| 方式 | データ構造 | 商品IDの検索 | 前処理 |
| --- | --- | --- | --- |
| A：list | 商品のリスト（元の順番） | 先頭から順に調べる（線形探索） | なし |
| B：ソート済み list | 商品IDの昇順のリスト `sorted_ids` と、同じ順に並べた商品のリスト `sorted_products` | 二分探索 | ソート |
| C：dict | 商品ID → 商品 の辞書 `by_id` | キーで取り出す（ハッシュ表） | 辞書を作る |

**大事な約束**：商品の辞書そのものは**1 つの商品につき 1 つだけ**作り、3 つの方式はどれも**同じ辞書（同じオブジェクト）**を指します（コピーを作らない）。
こうしておくと、在庫を書き換えたとき、どの方式で検索しても同じ在庫数が返ります。

```text
方式 A  products[i]          ─┐
方式 B  sorted_products[j]    ─┼─▶  商品の辞書 {"id": 1007, ..., "stock": 20}（1 つだけ）
方式 C  by_id[1007]           ─┘
```

{THINK}
- 商品のコピーを方式ごとに作って、別々に在庫を更新すると、どんな問題が起こるか。
- 「商品名で探す」「カテゴリで探す」は、商品IDの検索と何が違うか（答えが 1 件とは限らない）。
""".replace("{THINK}", THINK))

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　基本的な商品検索（Level 1：必須）

**学修目標**：商品IDの完全一致検索を、線形探索と二分探索で実装し、ソート済みの索引の作り方と前提を説明できる。

共通の仕様：見つかれば**その商品の辞書**（コピーではなく、元の辞書そのもの）を返し、見つからなければ **`None`** を返します。引数のリストは変更しません。

## 3.1 C5-L1-1　`linear_search_product(products, product_id)`

- **入力**：商品のリスト `products`（順番はばらばらでよい）、商品ID
- **出力**：商品IDが一致する商品、なければ `None`
- **例**：`linear_search_product(TINY, 1013)["name"]` → `"Headphones"`、`linear_search_product(TINY, 2000)` → `None`、`linear_search_product([], 1)` → `None`
- 探索の失敗は、**全件を調べてから**分かります（最悪 O(N)）
""")
task(1, "C5-L1-1", "線形探索・for 文", '''
def linear_search_product(products, product_id):
    """products を先頭から調べ、商品IDが product_id の商品を返す（なければ None）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 3.2 C5-L1-2　`build_sorted_index(products)`：ソート済みの索引を作る

- **出力**：`(sorted_ids, sorted_products)` の組。`sorted_ids` は商品IDの**昇順**のリスト、`sorted_products` は**同じ順**に並べた商品のリスト（`sorted_ids[i] == sorted_products[i]["id"]`）
- `products` は変更しない（新しいリストを作る）。商品の辞書はコピーしない
- 商品IDが**重複**していたら `ValueError`（二分探索の索引が壊れるため）
- 並べ替えには Python の `sorted()`（`key=` を指定）を使ってよい（O(N log N)）
""")
task(1, "C5-L1-2", "sorted と key・2 つのリストの対応", '''
def build_sorted_index(products):
    """(商品IDの昇順のリスト, 同じ順に並べた商品のリスト) を返す。商品IDの重複は ValueError"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 3.3 C5-L1-3　`binary_search_product(sorted_ids, sorted_products, product_id)`

- **入力**：3.2 で作った索引と、商品ID
- **出力**：見つかれば `sorted_products` の中の商品、なければ `None`
- 探索範囲を `pl`（先頭）・`pr`（末尾）で表し、中央 `pc = (pl + pr) // 2` の商品IDと比べて範囲を半分にする（O(log N)）
- **自分で while 文で実装**します。`bisect` や `in`・`list.index` を代わりに使わないでください（結果の確認に使うのはよい）
- 空のリストで `sorted_ids[pc]` を読まないように注意
""")
task(1, "C5-L1-3", "二分探索・while 文", '''
def binary_search_product(sorted_ids, sorted_products, product_id):
    """昇順の sorted_ids を二分探索し、見つかった位置の商品を返す（なければ None）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "線形探索は 1 件ずつ商品IDを比べます。ソート済みの索引は、商品を ID の順に並べてから ID だけを取り出します。二分探索は、中央の ID と比べて、探す範囲を左半分か右半分に絞ります。",
    "`for product in products:`、`product[\"id\"]`、`sorted(products, key=...)`、リスト内包表記、`while pl <= pr:`、`pc = (pl + pr) // 2`。",
    """
    linear_search_product：先頭から順に、ID が等しければその商品を返す。最後まで来たら None
    build_sorted_index：商品を ID の順に並べた新しいリストを作る → そこから ID のリストを作る
        → 隣どうしの ID が同じなら ValueError → 2 つのリストを組にして返す
    binary_search_product：pl ← 0、pr ← 末尾の位置
        pl ≤ pr の間：中央を求める。等しければその位置の商品を返す。中央の ID が小さければ pl を中央の次へ、大きければ pr を中央の前へ
        None を返す
    """)
md(CHECK)
code("""
SORTED_IDS_TINY = sorted(p["id"] for p in TINY)
check("線形：1013 は Headphones", lambda: linear_search_product(TINY, 1013)["name"], (), "Headphones")
check("線形：先頭（1007）と末尾（1018）", lambda: (linear_search_product(TINY, 1007)["id"], linear_search_product(TINY, 1018)["id"]), (), (1007, 1018))
check("線形：存在しない ID → None", linear_search_product, (TINY, 2000), None)
check("線形：空のリスト → None", linear_search_product, ([], 1001), None)
check("線形：コピーではなく元の辞書を返す", lambda: linear_search_product(TINY, 1001) is TINY[5], (), True)
check("索引：ID が昇順", lambda: build_sorted_index(TINY)[0], (), SORTED_IDS_TINY)
check("索引：ID と商品の対応", lambda: all(i == p["id"] for i, p in zip(*build_sorted_index(TINY))), (), True)
check("索引：元のリストの順番を変えない", build_sorted_index, (TINY,), predicate=lambda r: len(r[1]) == 20)
check_raises("索引：ID の重複 → ValueError", build_sorted_index, ([{"id": 1, "name": "A", "category": "X", "price": 1, "stock": 1}] * 2,), ValueError)
check("二分：1013 は Headphones", lambda: binary_search_product(*build_sorted_index(TINY), 1013)["name"], (), "Headphones")
check("二分：最小（1001）・最大（1020）", lambda: [binary_search_product(*build_sorted_index(TINY), k)["id"] for k in (1001, 1020)], (), [1001, 1020])
check("二分：範囲の外（1000・1021）と間（1010.5）→ None", lambda: [binary_search_product(*build_sorted_index(TINY), k) for k in (1000, 1021, 1010.5)], (), [None, None, None])
check("二分：空・1 件", lambda: (binary_search_product([], [], 5), binary_search_product([5], [{"id": 5}], 5)), (), (None, {"id": 5}))
""")
md(f"""
{EXPERIMENT} **3 つの方式の結果が一致するか**（Tiny データのすべての ID と、存在しない ID）。性能を比べる前に、まず**正しさ**を確かめます。
""")
code("""
def compare_tiny():
    sorted_ids, sorted_products = build_sorted_index(TINY)
    keys = [p["id"] for p in TINY] + [999, 1000, 1021, 2000]
    same = all(linear_search_product(TINY, k) is binary_search_product(sorted_ids, sorted_products, k) for k in keys)
    print(f"{len(keys)} 個の ID で、線形探索と二分探索の結果が（同じ辞書を指すところまで）一致:", same)


run_if_implemented(compare_tiny)
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　検索インデックス（Level 1：必須）

**学修目標**：dict を商品IDの索引として使い、前処理（索引の構築）と検索のコストを区別して説明できる。

## 4.1 C5-L1-4　`build_product_index(products)`

- **出力**：`{商品ID: 商品}` の辞書（商品の辞書はコピーしない）
- 商品IDが**重複**していたら `ValueError`（後の商品で黙って上書きされるのを防ぐ）
- 作った後は、`by_id.get(product_id)` で検索できます（見つからなければ `None`）

> Python の dict は内部で**ハッシュ表**を使っているので、キーによる検索は**平均** O(1) です。ハッシュ値が衝突すると遅くなることがあり、「最悪でも必ず O(1)」ではありません。
> また、平均 O(1) なのは **キーの完全一致**の検索です。「名前に Mouse を含む商品」のような**部分一致**の検索は、dict を作っても速くなりません（第5章）。
""")
task(1, "C5-L1-4", "辞書・重複の確認", '''
def build_product_index(products):
    """{商品ID: 商品} の辞書を返す。商品IDの重複は ValueError"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "空の辞書から始めて、商品を 1 件ずつ登録します。登録する前に、その ID がすでに辞書にあるかを確かめます。",
    "`index = {}`、`if key in index:`、`index[key] = value`、`raise ValueError(...)`。",
    """
    空の辞書を用意する
    各商品について：ID がすでにあれば ValueError、なければ ID → 商品 を登録する
    辞書を返す
    """)
md(CHECK)
code("""
check("dict：20 件", lambda: len(build_product_index(TINY)), (), 20)
check("dict：1013 は Headphones", lambda: build_product_index(TINY)[1013]["name"], (), "Headphones")
check("dict：存在しない ID は get で None", lambda: build_product_index(TINY).get(2000), (), None)
check("dict：元の辞書を指す（コピーしない）", lambda: build_product_index(TINY)[1007] is TINY[0], (), True)
check("dict：空のリスト → 空の辞書", build_product_index, ([],), {})
check_raises("dict：ID の重複 → ValueError", build_product_index, ([{"id": 3, "name": "A", "category": "X", "price": 1, "stock": 1},
                                                              {"id": 3, "name": "B", "category": "X", "price": 2, "stock": 1}],), ValueError)
""")
md(f"""
{PREDICT} 商品 10 万件で、dict の索引を作る時間と、1 回の検索の時間は、どちらが大きいでしょうか。何回検索すれば、索引を作る時間を取り戻せるでしょうか（第8章 実験 3 で確かめます）。
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　条件検索と並べ替え（Level 1・2：必須、Level 3：選択）

**学修目標**：答えが複数になる検索（カテゴリ・価格帯）と価格順の並べ替えを、結果の順番まで決めて実装できる。

ID の完全一致検索（答えは 0 件か 1 件）と違い、条件検索の答えは**何件でもよい**リストです。
結果の**順番**を仕様で決めておかないと、テストも比較もできません。

| 関数 | 結果の順番 |
| --- | --- |
| `filter_by_category` | 元のリストの順番のまま |
| `filter_by_price` | 価格の安い順、同じ価格なら商品IDの小さい順 |
| `sort_by_price` | 昇順：価格の安い順（同じ価格は ID の小さい順）／降順：価格の高い順（同じ価格は ID の小さい順） |

どの関数も**新しいリスト**を返し、元のリストを変えません（中の商品の辞書はコピーしない）。

## 5.1 C5-L1-5　`filter_by_category(products, category)`

- カテゴリが一致する商品のリスト（元の順番）。一致がなければ `[]`
""")
task(1, "C5-L1-5", "条件による抽出", '''
def filter_by_category(products, category):
    """カテゴリが category の商品のリストを、元の順番で返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 5.2 C5-L2-1　`filter_by_price(products, low, high)`

- **low 以上 high 以下**（両端を含む）の商品を、価格の安い順（同じ価格は ID の小さい順）で返す
- `low > high` のときは `[]`
""")
task(2, "C5-L2-1", "範囲の条件・並べ替えのキー", '''
def filter_by_price(products, low, high):
    """価格が low 以上 high 以下の商品を、(価格, 商品ID) の順に並べたリストで返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
## 5.3 C5-L2-2　`sort_by_price(products, descending=False)`

- 価格順に並べた**新しいリスト**。同じ価格の商品は、**昇順でも降順でも商品IDの小さい順**（毎回同じ結果になるように）
- `sorted()` と `key=` を使ってよい（`reverse=True` だけで降順にすると、同じ価格の商品の順番が逆になることに注意）

> 「商品の価格順ソート」と「価格だけの数値リストのソート」は別物です。価格だけを並べると、どの価格がどの商品のものか分からなくなります。
""")
task(2, "C5-L2-2", "並べ替えのキー（タプル）", '''
def sort_by_price(products, descending=False):
    """価格順（同じ価格は商品IDの小さい順）に並べた新しいリストを返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "条件に合う商品だけを集め、必要なら並べ替えます。並べ替えのキーに (価格, 商品ID) の組を使うと、同じ価格のときに ID で順番が決まります。降順では、価格だけを逆にしたいので、価格の符号を工夫します。",
    "リスト内包表記 `[p for p in products if ...]`、`low <= x <= high`、`sorted(..., key=lambda p: (..., ...))`。",
    """
    filter_by_category：カテゴリが等しい商品だけを、元の順番で集める
    filter_by_price：low > high なら空のリスト。範囲内の商品を集めて、(価格, ID) の順に並べる
    sort_by_price：昇順なら (価格, ID)、降順なら (価格を逆の順にした値, ID) をキーにして並べる
    """)
md(CHECK)
code("""
ids = lambda products: [p["id"] for p in products]
check("カテゴリ：Furniture（元の順番）", lambda: ids(filter_by_category(TINY, "Furniture")), (), [1019, 1017, 1020, 1014])
check("カテゴリ：該当なし → []", filter_by_category, (TINY, "Toys"), [])
check("カテゴリ：大文字・小文字は区別する（kitchen → []）", filter_by_category, (TINY, "kitchen"), [])
check("価格帯：1200〜1800（両端を含む・同じ価格は ID 順）", lambda: ids(filter_by_price(TINY, 1200, 1800)), (), [1003, 1010, 1014, 1015])
check("価格帯：該当なし・low > high", lambda: (filter_by_price(TINY, 13000, 20000), filter_by_price(TINY, 500, 100)), (), ([], []))
check("価格帯：元のリストを変えない", filter_by_price, (TINY, 0, 500), predicate=lambda r: len(r) == 7)
check("価格順（安い順）の先頭 5 件", lambda: ids(sort_by_price(TINY)[:5]), (), [1002, 1006, 1012, 1018, 1001])
check("価格順（高い順）の先頭 4 件", lambda: ids(sort_by_price(TINY, descending=True)[:4]), (), [1017, 1020, 1016, 1013])
check("価格順（高い順）：同じ価格は ID の小さい順", lambda: ids(sort_by_price(TINY, True))[-2:], (), [1002, 1006])
check("価格順：元のリストの順番を変えない", sort_by_price, (TINY,), predicate=lambda r: len(r) == 20)
""")
md("""
## 5.4 Level 3（選択）：商品名・カテゴリ別の索引・複数条件

| 関数 | 仕様 |
| --- | --- |
| `search_by_name(products, keyword)` | 商品名に keyword を**含む**商品（大文字・小文字を区別しない、前後の空白は無視）を元の順番で。空のキーワードは `ValueError` |
| `build_category_index(products)` | `{カテゴリ: [そのカテゴリの商品（元の順番）]}` の辞書 |
| `search_products(products, category=None, low=None, high=None, keyword=None, in_stock_only=False)` | 指定した条件を**すべて満たす**（AND）商品を、(価格, ID) の順で。None の条件は使わない。`in_stock_only=True` なら在庫 0 の商品を除く |

> 部分一致検索は、dict の索引を作っても全件を調べる必要があります。前方一致なら、名前でソートしたリストと二分探索、Trie などが使えます（独自研究のテーマ C）。
""")
task(3, "C5-L3-1（選択）", "文字列の部分一致", '''
def search_by_name(products, keyword):
    """商品名に keyword を含む商品（大文字・小文字を区別しない）を元の順番で返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "C5-L3-2（選択）", "辞書の値をリストにする", '''
def build_category_index(products):
    """{カテゴリ: そのカテゴリの商品のリスト（元の順番）} を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "C5-L3-3（選択）", "複数条件の AND", '''
def search_products(products, category=None, low=None, high=None, keyword=None, in_stock_only=False):
    """すべての条件を満たす商品を (価格, 商品ID) の順で返す（None の条件は使わない）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
check("（選択）名前：mouse（大文字・小文字を区別しない）", lambda: ids(search_by_name(TINY, "mouse")), (), [1015, 1005])
check_raises("（選択）名前：空のキーワード → ValueError", search_by_name, (TINY, "  "), ValueError)
check("（選択）カテゴリ別の索引", lambda: {k: ids(v) for k, v in build_category_index(TINY).items()}["Kitchen"], (), [1008, 1003, 1010, 1009])
check("（選択）カテゴリ別の索引とカテゴリ検索の一致", lambda: all(ids(v) == ids(filter_by_category(TINY, k)) for k, v in build_category_index(TINY).items()), (), True)
check("（選択）複数条件：Electronics・1000 円以下", lambda: ids(search_products(TINY, category="Electronics", high=1000)), (), [1005, 1011])
check("（選択）複数条件：Kitchen・在庫あり（AND）", lambda: ids(search_products(TINY, category="Kitchen", in_stock_only=True)), (), [1009, 1008, 1003])
check("（選択）条件なし → すべて（価格順）", lambda: len(search_products(TINY)), (), 20)
""")
md(f"""
{THINK}
- カテゴリ検索を何度も行う場合、`filter_by_category` を毎回呼ぶ方法と、`build_category_index` を 1 回作る方法では、どちらが有利か。商品の追加・削除・カテゴリの変更があると、何が必要になるか。
- 複数条件の検索で、どの条件から先に絞り込むと効率がよいか。結果は変わるか。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　在庫管理（Level 1・2：必須、Level 3：選択）

**学修目標**：入荷・販売・低在庫の抽出を、在庫が負にならず、失敗したときにデータを変えないように実装できる。

## 6.1 在庫更新 ＝「探す」＋「書き換える」

在庫を更新するには、まず**商品IDから商品を探し**（方式によって O(N)・O(log N)・平均 O(1)）、その商品の `stock` を**書き換えます**（O(1)）。
この課題では 2 つを分けて、学生は**見つかった商品（辞書）の在庫を書き換える関数**を作ります。探す部分は第3・4章の関数を使います。

## 6.2 異常な入力の扱い（この教材全体で統一）

| 状況 | 扱い | データ |
| --- | --- | --- |
| 数量が正の整数でない（0、負の数、小数、`True` など） | `ValueError` | 変更しない |
| 在庫が足りない販売 | `False` を返す（**通常の結果**。例外にしない） | 変更しない |
| 存在しない商品ID | `KeyError`（索引の組み合わせの関数、7.3 節） | 変更しない |
| 商品IDの重複・不正な価格・不正な在庫数 | `ValueError` | 変更しない |

**失敗した処理は、データを途中まで変えてはいけません**（在庫を減らしてから足りないと気づく、などをしない）。

## 6.3 C5-L1-6　`restock_product(product, quantity)`：入荷

- 在庫を quantity だけ増やし、**増やした後の在庫数**を返す。数量が正の整数でなければ `ValueError`

## 6.4 C5-L1-7　`sell_product(product, quantity)`：販売

- 在庫が quantity 以上なら在庫を減らして `True`。足りなければ**何も変えずに** `False`。数量が正の整数でなければ `ValueError`
- 在庫と同じ数の販売は成功（在庫は 0 になる）
""")
task(1, "C5-L1-6", "入力の確認・辞書の値の更新", '''
def restock_product(product, quantity):
    """在庫を quantity だけ増やし、増やした後の在庫数を返す（数量が正の整数でなければ ValueError）"""
    # TODO: True も int の一種なので注意する
    raise NotImplementedError("学生実装課題")
''')
task(1, "C5-L1-7", "条件分岐・変更しない失敗", '''
def sell_product(product, quantity):
    """在庫が足りれば quantity だけ減らして True、足りなければ何も変えずに False を返す"""
    # TODO: 数量が正の整数でなければ ValueError
    raise NotImplementedError("学生実装課題")
''')
md("""
## 6.5 C5-L2-3　`find_low_stock_products(products, threshold)`：低在庫の抽出

- 在庫が **threshold 以下**の商品を、(在庫数, 商品ID) の順で返す（在庫 0 の欠品も含む）。threshold が 0 以上の整数でなければ `ValueError`
- 発注（仕入れ）が必要な商品を見つけるときに使います
""")
task(2, "C5-L2-3", "抽出と並べ替え", '''
def find_low_stock_products(products, threshold):
    """在庫が threshold 以下の商品を (在庫数, 商品ID) の順で返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "まず数量（しきい値）が正しいかを確かめ、正しくなければデータに触る前に例外を出します。販売は、在庫が足りるかを確かめてから減らします。",
    "`isinstance(x, int)`、`isinstance(x, bool)`（True・False も int とみなされる）、`product[\"stock\"] += q`、`return True`。",
    """
    restock_product：数量が正の整数でなければ ValueError → 在庫を増やす → 新しい在庫数を返す
    sell_product：数量を確かめる → 在庫 < 数量 なら（何も変えずに）False → 在庫を減らして True
    find_low_stock_products：しきい値を確かめる → 在庫がしきい値以下の商品を集める → (在庫, ID) の順に並べる
    """)
md(CHECK + "（毎回、新しい商品の辞書を作って試します）")
code("""
def item(stock=10):
    return {"id": 1, "name": "Test Item", "category": "Test", "price": 500, "stock": stock}


check("入荷：10 + 5 → 15", restock_product, (item(10), 5), 15, mutates=True)
check_state("入荷：在庫の値が変わる", restock_product, (item(0), 3), lambda r, a: a[0]["stock"] == 3)
check("販売：10 から 3 → True", sell_product, (item(10), 3), True, mutates=True)
check_state("販売：在庫は 7 になる", sell_product, (item(10), 3), lambda r, a: a[0]["stock"] == 7)
check_state("販売：在庫と同じ数 → True、在庫 0", sell_product, (item(4), 4), lambda r, a: r is True and a[0]["stock"] == 0)
check("販売：在庫を超える → False", sell_product, (item(2), 3), False)            # 何も変えないことも確かめる（mutates=False）
check("販売：在庫 0 → False", sell_product, (item(0), 1), False)
for bad in [0, -1, 2.0, True, "3"]:
    check_raises(f"入荷：数量 {bad!r} → ValueError（在庫は変わらない）", restock_product, (item(10), bad), ValueError)
    check_raises(f"販売：数量 {bad!r} → ValueError（在庫は変わらない）", sell_product, (item(10), bad), ValueError)
check("低在庫：在庫 0（欠品）", lambda: ids(find_low_stock_products(TINY, 0)), (), [1010, 1016, 1019])
check("低在庫：3 以下（在庫, ID の順）", lambda: ids(find_low_stock_products(TINY, 3)), (), [1010, 1016, 1019, 1020, 1017])
check_raises("低在庫：負のしきい値 → ValueError", find_low_stock_products, (TINY, -1), ValueError)
""")
md("""
## 6.6 Level 3（選択）C5-L3-4　`sell_cart(by_id, items)`：カートの一括購入

- `items` は `[(商品ID, 数量), ...]`。**すべての商品の在庫が足りるときだけ**全部を販売して `True`、1 つでも足りなければ**何も変えずに** `False`（全部か、何もしないか）
- 存在しない商品IDは `KeyError`、不正な数量は `ValueError`（どちらもデータを変えない）。同じ商品が 2 回出てきたら、数量を合計して判断する

> 実際の EC サイトでは、複数の人が同時に最後の 1 個を買おうとすることがあります（**同時アクセス**）。データベースの**トランザクション**や**排他制御**が必要になる理由を考えてみましょう（この課題では、決済や同時実行は実装しません）。
""")
task(3, "C5-L3-4（選択）", "全部か何もしないか（確認してから変更）", '''
def sell_cart(by_id, items):
    """カートの商品をまとめて販売する。すべて足りれば True、1 つでも足りなければ何も変えずに False"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
def cart_index():
    return build_product_index(copy.deepcopy(TINY))


check_state("（選択）カート：すべて足りる → True", sell_cart, lambda: (cart_index(), [(1007, 2), (1002, 5)]),
            lambda r, a: r is True and a[0][1007]["stock"] == 18 and a[0][1002]["stock"] == 45)
check("（選択）カート：1 つ足りない → False（何も変えない）", sell_cart, lambda: (cart_index(), [(1007, 2), (1020, 3)]), False)
check("（選択）カート：同じ商品を合計して判断", sell_cart, lambda: (cart_index(), [(1020, 1), (1020, 2)]), False)
check_raises("（選択）カート：存在しない商品 → KeyError", sell_cart, lambda: (cart_index(), [(1007, 1), (2000, 1)]), KeyError)
check_raises("（選択）カート：不正な数量 → ValueError", sell_cart, lambda: (cart_index(), [(1007, 1), (1002, 0)]), ValueError)
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　データの更新と整合性（Level 2：必須）

**学修目標**：商品の登録・削除・情報の更新で、3 つの索引が食い違わないように保つ方法と、そのコストを説明できる。

## 7.1 どの変更で、どの索引の更新が必要か

この課題の 3 つの索引は、どれも**商品ID**をキーにしています。商品の辞書は全員が共有しているので、

| 変更 | list（方式 A） | ソート済み list（方式 B） | dict（方式 C） | カテゴリ別の索引（Level 3） |
| --- | --- | --- | --- | --- |
| 在庫数・価格・商品名の変更 | 不要 | 不要 | 不要 | 不要 |
| カテゴリの変更 | 不要 | 不要 | 不要 | **必要**（古いカテゴリから外し、新しいカテゴリへ） |
| 商品の登録 | 末尾に追加 | **正しい位置に挿入** | キーを追加 | 該当カテゴリに追加 |
| 商品の削除 | 探して取り除く | 探して取り除く | キーを削除 | 該当カテゴリから取り除く |
| 商品IDの変更 | — | — | — | — |

商品IDの変更は、この課題では**許しません**（`update_product` で `ValueError`）。ID を変えたいときは「削除してから、新しい ID で登録」します。
**索引のキーになっている属性**が変わるときだけ、索引の更新が必要です。価格で並べた索引を作れば、価格の変更でもその索引の更新が必要になります。

## 7.2 ソート済み list への挿入・削除のコスト

`bisect.bisect_left(sorted_ids, x)` を使うと、挿入する**位置**は O(log N) で見つかります。
しかし `list.insert(pos, x)` や `del lst[pos]` は、その位置より後ろの要素を 1 つずつずらすので **O(N)** かかります。
**「位置を探すコスト」と「実際に挿入・削除するコスト」を区別してください**（二分探索が O(log N) でも、ソート済み list の更新は O(N)）。

| C5-L2-4〜7 | 仕様 |
| --- | --- |
| `insert_sorted(sorted_ids, sorted_products, product)` | 2 つのリストの**昇順と対応を保ったまま**商品を挿入する（戻り値なし）。`ecdata.product_problems(product)` が空でない、または ID がすでにあるときは `ValueError`（何も変えない）。位置を探すのに `bisect` を使ってよい |
| `remove_sorted(sorted_ids, sorted_products, product_id)` | 2 つのリストから商品を取り除き、**取り除いた商品**を返す。なければ `KeyError`（何も変えない）。位置は二分探索で探す |
| `remove_from_list(products, product_id)` | 商品のリストから商品を取り除き、取り除いた商品を返す。なければ `KeyError` |
| `update_product(product, changes)` | `changes`（例：`{"price": 980, "stock": 3}`）で商品の情報を更新して、その商品を返す。変えられるのは `name`・`category`・`price`・`stock` だけ。`id` やほかの項目は `ValueError`。**1 つでも不正な値があれば、どの項目も変えずに** `ValueError` |
""")
task(2, "C5-L2-4", "bisect で位置を探す・list.insert", '''
def insert_sorted(sorted_ids, sorted_products, product):
    """昇順を保ったまま、sorted_ids と sorted_products に商品を挿入する（重複・不正な商品は ValueError）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "C5-L2-5", "二分探索で位置を探す・del / pop", '''
def remove_sorted(sorted_ids, sorted_products, product_id):
    """sorted_ids と sorted_products から商品を取り除き、取り除いた商品を返す（なければ KeyError）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "C5-L2-6", "線形探索で位置を探す・pop", '''
def remove_from_list(products, product_id):
    """products から商品を取り除き、取り除いた商品を返す（なければ KeyError）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(2, "C5-L2-7", "確認してから変更する（全部か、何もしないか）", '''
def update_product(product, changes):
    """changes の項目（name・category・price・stock）で商品を更新して返す。不正なら何も変えずに ValueError"""
    # TODO: 変更した後の姿を、元の商品とは別に作って確かめてから、元の商品に反映する
    raise NotImplementedError("学生実装課題")
''')
hints(
    "挿入・削除は、2 つのリストの同じ位置を同時に変えるのがポイントです。どちらか一方だけを変えて例外が出ると、対応が崩れます。先に確認（不正な値・重複・存在しない ID）をすべて終えてから、変更します。",
    "`bisect.bisect_left(sorted_ids, x)`、`lst.insert(pos, x)`、`lst.pop(pos)`、`del lst[pos]`、`dict(product)`（浅いコピー）、`ecdata.product_problems(...)`。",
    """
    insert_sorted：商品の問題を確かめる → 挿入位置を二分探索で求める → その位置に同じ ID があれば ValueError → 2 つのリストの同じ位置に挿入
    remove_sorted：位置を二分探索で求める → その位置の ID が違う（またはリストの外）なら KeyError → 2 つのリストのその位置を取り除き、商品を返す
    remove_from_list：先頭から探し、見つかった位置を取り除いて返す。見つからなければ KeyError
    update_product：変えてよい項目かを確かめる → 元の商品の写しに変更を当てる → 写しの問題を確かめる → 問題がなければ元の商品に変更を当てる
    """)
md(CHECK)
code("""
def new_item(pid, price=100, stock=1):
    return {"id": pid, "name": f"New {pid}", "category": "Test", "price": price, "stock": stock}


def sorted_pair(exclude=()):
    return build_sorted_index([p for p in copy.deepcopy(TINY) if p["id"] not in exclude])


check_state("挿入：先頭（900）と末尾（1500）", lambda s: [insert_sorted(*s, new_item(k)) for k in (1500, 900)],
            lambda: (sorted_pair(),), lambda r, a: a[0][0][0] == 900 and a[0][0][-1] == 1500 and len(a[0][1]) == 22)
check_state("挿入：間（1010・1015 を除いた索引に戻す）でも昇順と対応を保つ", lambda s: [insert_sorted(*s, new_item(k)) for k in (1015, 1010)],
            lambda: (sorted_pair(exclude=(1010, 1015)),), lambda r, a: a[0][0] == list(range(1001, 1021)) and all(i == p["id"] for i, p in zip(*a[0])))
check_state("挿入：空の索引", lambda s: insert_sorted(*s, new_item(5)), (([], []),), lambda r, a: a[0] == ([5], [new_item(5)]))
check_raises("挿入：重複した ID → ValueError（変えない）", lambda s: insert_sorted(*s, new_item(1013)), lambda: (sorted_pair(),), ValueError)
check_raises("挿入：負の価格 → ValueError（変えない）", lambda s: insert_sorted(*s, new_item(1500, price=-1)), lambda: (sorted_pair(),), ValueError)
check_state("削除（ソート済み）：1013 を返し、残りは 19 件", lambda s: remove_sorted(*s, 1013), lambda: (sorted_pair(),),
            lambda r, a: r["id"] == 1013 and 1013 not in a[0][0] and len(a[0][1]) == 19 and all(i == p["id"] for i, p in zip(*a[0])))
check_state("削除（ソート済み）：先頭と末尾", lambda s: (remove_sorted(*s, 1001)["id"], remove_sorted(*s, 1020)["id"]), lambda: (sorted_pair(),),
            lambda r, a: r == (1001, 1020) and a[0][0][0] == 1002 and a[0][0][-1] == 1019)
check_raises("削除（ソート済み）：存在しない ID → KeyError（変えない）", lambda s: remove_sorted(*s, 1500), lambda: (sorted_pair(),), KeyError)
check_raises("削除（ソート済み）：空 → KeyError", lambda s: remove_sorted(*s, 1), (([], []),), KeyError)
check_state("削除（list）：1013 を返し、ほかの順番は保つ", remove_from_list, (copy.deepcopy(TINY), 1013),
            lambda r, a: r["id"] == 1013 and [p["id"] for p in a[0]] == [p["id"] for p in TINY if p["id"] != 1013])
check_raises("削除（list）：存在しない ID → KeyError", remove_from_list, (copy.deepcopy(TINY), 2000), KeyError)
check_state("更新：価格と在庫", update_product, (new_item(1), {"price": 980, "stock": 3}),
            lambda r, a: a[0]["price"] == 980 and a[0]["stock"] == 3 and r is a[0])
check_raises("更新：id は変えられない → ValueError", update_product, (new_item(1), {"id": 2}), ValueError)
check_raises("更新：知らない項目 → ValueError", update_product, (new_item(1), {"color": "red"}), ValueError)
check_raises("更新：1 つでも不正なら何も変えない（price は正しいが stock が負）", update_product, (new_item(1), {"price": 50, "stock": -1}), ValueError)
check_raises("更新：価格が小数 → ValueError", update_product, (new_item(1), {"price": 99.5}), ValueError)
""")
md("""
## 7.3 索引の組み合わせ（教員提供）

3 つの索引をまとめた「店舗データ」`store` を、あなたの関数を組み合わせて操作します。
**どの関数も、先にすべての確認（重複・存在・不正な値）を行ってから、3 つの索引を変更します。**

| 関数 | 内容 |
| --- | --- |
| `make_store(products)` | `{"products": list, "sorted_ids", "sorted_products", "by_id": dict}` を作る |
| `register_product(store, product)` | 3 つの索引に登録（不正な商品・重複した ID は `ValueError`） |
| `delete_product(store, product_id)` | 3 つの索引から削除して、その商品を返す（なければ `KeyError`） |
| `find_product(store, product_id)` | dict の索引で検索（なければ `None`） |
| `sell_by_id`・`restock_by_id`・`update_by_id` | 商品を探して（なければ `KeyError`）、あなたの関数で書き換える |
""")
md(TEACHER + "（テストもこのセルを読み込みます）")
code(COMBINE_PREFIX + """
def make_store(products):
    sorted_ids, sorted_products = build_sorted_index(products)
    return {"products": list(products), "sorted_ids": sorted_ids, "sorted_products": sorted_products,
            "by_id": build_product_index(products)}


def find_product(store, product_id):
    return store["by_id"].get(product_id)


def _found(store, product_id):
    product = find_product(store, product_id)
    if product is None:
        raise KeyError(f"商品ID {product_id} は存在しません")
    return product


def register_product(store, product):
    problems = ecdata.product_problems(product)
    if problems:
        raise ValueError("不正な商品: " + "、".join(problems))
    if product["id"] in store["by_id"]:
        raise ValueError(f"商品ID {product['id']} はすでに登録されています")
    insert_sorted(store["sorted_ids"], store["sorted_products"], product)   # 例外が出れば、ここまでで何も変わっていない
    store["products"].append(product)
    store["by_id"][product["id"]] = product


def delete_product(store, product_id):
    product = _found(store, product_id)
    remove_from_list(store["products"], product_id)
    remove_sorted(store["sorted_ids"], store["sorted_products"], product_id)
    del store["by_id"][product_id]
    return product


def sell_by_id(store, product_id, quantity):
    return sell_product(_found(store, product_id), quantity)


def restock_by_id(store, product_id, quantity):
    return restock_product(_found(store, product_id), quantity)


def update_by_id(store, product_id, changes):
    return update_product(_found(store, product_id), changes)
""")
md(f"""
{EXPERIMENT} **登録・販売・削除をくり返しても、3 つの索引が食い違わないか**（`ecdata.store_problems` で確かめます）
""")
code("""
def consistency_demo():
    store = make_store(copy.deepcopy(TINY))
    register_product(store, new_item(1500, price=2500, stock=4))
    sell_by_id(store, 1500, 4)
    restock_by_id(store, 1007, 10)
    update_by_id(store, 1013, {"price": 4500})
    delete_product(store, 1019)
    print("操作の後の問題:", ecdata.store_problems(store) or "なし")
    print("1500 の在庫（3 方式）:", [p["stock"] for p in (linear_search_product(store["products"], 1500),
                                                    binary_search_product(store["sorted_ids"], store["sorted_products"], 1500),
                                                    find_product(store, 1500))])
    print("削除した 1019 の検索（3 方式）:", [linear_search_product(store["products"], 1019),
                                         binary_search_product(store["sorted_ids"], store["sorted_products"], 1019),
                                         find_product(store, 1019)])
    for name, action, error in [("重複した登録", lambda: register_product(store, new_item(1007)), ValueError),
                                ("存在しない商品の販売", lambda: sell_by_id(store, 9999, 1), KeyError),
                                ("存在しない商品の削除", lambda: delete_product(store, 9999), KeyError)]:
        before = ecdata.snapshot(store["products"])
        try:
            action()
            print(f"{name}: 例外が出ませんでした（誤り）")
        except error:
            print(f"{name}: {error.__name__}、データの変化 {'なし' if ecdata.snapshot(store['products']) == before else 'あり（誤り）'}")
    print("最後の問題:", ecdata.store_problems(store) or "なし")

    print("\\n【不整合の例】list にだけ追加して、ほかの索引を更新し忘れると：")
    broken = make_store(copy.deepcopy(TINY))
    broken["products"].append(new_item(1600))
    print("  ", ecdata.store_problems(broken))
    print("   dict で検索すると 1600 は", find_product(broken, 1600), "→ 方式によって検索結果が違ってしまう")


run_if_implemented(consistency_demo)
""")
md(f"""
{THINK}
- 登録の途中で例外が出たとき、3 つの索引のどれか 1 つだけが変わっていると、どんな問題が起こるか。`register_product` は、なぜ確認をすべて先に行っているのか。
- 価格順に並べた索引（価格で二分探索して価格帯検索を速くする）を追加したら、価格の変更のたびに何が必要になるか。
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　性能評価（実験 1〜5：必須）

**学修目標**：検索時間だけでなく、索引の構築と維持のコストを測り、検索と更新の比率によって適した方式が変わるかを、理論と実測から説明できる。

## 8.1 理論の計算量（この課題の基本的な実装を仮定した例）

| 操作 | A：list | B：ソート済み list | C：dict |
| --- | --- | --- | --- |
| ID 検索 | O(N) | O(log N) | 平均 O(1) |
| 初期構築 | O(N)（リストを作るだけ） | O(N log N)（ソート） | 平均 O(N) |
| 新しい商品の登録 | 重複の確認 O(N) ＋ 末尾に追加 償却 O(1) | 位置 O(log N) ＋ 挿入 **O(N)** | 平均・償却 O(1) |
| ID による削除 | 探す O(N) ＋ 取り除く O(N) | 位置 O(log N) ＋ 取り除く **O(N)** | 平均 O(1) |
| ID 指定の在庫更新 | O(N)（探す）＋ O(1) | O(log N) ＋ O(1) | 平均 O(1) ＋ O(1) |
| カテゴリ・価格帯・部分一致の検索 | O(N)（全件を調べる） | O(N)（ID の順は役に立たない） | O(N)（ID のキーは役に立たない） |

- dict の O(1) は**平均**です。ハッシュ値の衝突が多いと遅くなり得ます。
- ソート済み list で二分探索が O(log N) でも、**挿入・削除は要素をずらすので O(N)** です。
- 重複の確認を含む登録、複数の索引の維持、ソートのキーの変更などを含めると、計算量は変わります。
- Big-O は N が大きいときの**増え方**の評価で、実測時間そのものではありません。

## 8.2 総コストのモデル

$$T_{total} = T_{build} + Q \\times t_{search} + U_{stock} \\times t_{stock} + U_{insert} \\times t_{insert} + U_{delete} \\times t_{delete}$$

（Q：検索の回数、U：種類ごとの更新の回数。t_insert・t_delete には索引の維持のコストが入っているので、別の項として二重に足さない）

## 8.3 測定のルール

データ・検索する ID・操作の列は**先に作る**（時間に含めない）／**同じデータ・同じ ID・同じ操作の列・同じ初期状態**を全方式に使う／**正しさを確かめてから**測る／
複数回測って**中央値**／print・グラフの時間を含めない／固定の seed。

> この実験では、線形探索・二分探索は **Python で書いた関数**、dict の検索や `sorted()` は **C 言語で書かれた Python の標準機能**です。
> 時間の差には、アルゴリズムの違いと**実装の違い**の両方が含まれます。計算量（理論）と実測時間を区別して考察してください。
> 1 回の実行だけで「どちらが速い」と結論しないでください。値はこの PC・この実装・この条件での測定値です。
""")
md(f"{TEACHER} 実験で使う関数をまとめます（未実装の関数があると、その関数を使う実験は [スキップ] になります）。")
code("""
FUNCS = {name: globals()[name] for name in ["linear_search_product", "build_sorted_index", "binary_search_product",
                                            "build_product_index", "insert_sorted", "remove_sorted", "remove_from_list",
                                            "sell_product", "restock_product"]}
RESULTS = {}            # 実験の結果（後の実験・考察で使う）
print("FUNCS:", list(FUNCS))
""")
md(f"""
## 実験 1：商品数 N と検索時間

{EXPERIMENT} N = 100, 1,000, 10,000, 100,000、検索 Q = 200 回（成功率 50%）。前処理（索引の構築）の時間は含めず、**1 回の検索あたり**の時間を比べます。
""")
code("""
EXP1_SIZES = [100, 1_000, 10_000, 100_000]     # 【実験条件】N（線形探索の仕事量 N × Q に上限があります）
EXP1_QUERIES = 200                              # 【実験条件】Q


def experiment1():
    rows = []
    for n in EXP1_SIZES:
        ecbench.check_work(n, EXP1_QUERIES)
        products = ecdata.generate_products(n, seed=2026)
        keys = ecdata.make_queries(products, EXP1_QUERIES, success_rate=0.5, seed=1)
        sorted_ids, sorted_products = build_sorted_index(products)
        by_id = build_product_index(products)
        finders = {"list": lambda k: linear_search_product(products, k),
                   "sorted": lambda k: binary_search_product(sorted_ids, sorted_products, k),
                   "dict": by_id.get}
        answers = [[None if f(k) is None else f(k)["id"] for k in keys] for f in finders.values()]
        if not answers[0] == answers[1] == answers[2]:
            raise ValueError("3 方式の検索結果が一致しません。第3・4章の関数を直してから測ってください。")
        row = {"N": n, "hits": sum(a is not None for a in answers[0])}
        for name, f in finders.items():
            row[f"{name}_us"] = ecbench.time_lookups(f, keys) * 1e6
        rows.append(row)
    RESULTS["exp1"] = rows
    ecbench.print_table(rows)
    ns = [r["N"] for r in rows]
    ecviz.plot_curves({m: (ns, [r[f"{m}_us"] for r in rows]) for m in ("list", "sorted", "dict")},
                      xlabel=ecviz.label("商品数 N", "number of products N"), ylabel=ecviz.label("1 回の検索 [µs]", "time per search [us]"),
                      title=ecviz.label("実験1：商品数と検索時間", "Exp.1 search time"), logx=True, logy=True)


run_if_implemented(experiment1)
""")
md(f"""
{THINK} N が 10 倍になると、各方式の検索時間は約何倍になったか。O(N)・O(log N)・平均 O(1) と比べる。dict の時間が N によって少し変わるなら、その理由（キャッシュ・メモリなど）を考える。
""")
md(f"""
## 実験 2：検索の成功率の影響

{EXPERIMENT} N = 10,000、Q = 400。存在する ID の割合を 0%・25%・50%・75%・100% に変えます。線形探索では、**存在しない ID の検索は全件を調べる**ので、成功率によって時間が変わるはずです。
""")
code("""
EXP2_N = 10_000
EXP2_RATES = [0.0, 0.25, 0.5, 0.75, 1.0]


def experiment2():
    products = ecdata.generate_products(EXP2_N, seed=2026)
    sorted_ids, sorted_products = build_sorted_index(products)
    by_id = build_product_index(products)
    rows = []
    for rate in EXP2_RATES:
        keys = ecdata.make_queries(products, 400, success_rate=rate, seed=2)
        rows.append({"success_rate": rate,
                     "list_us": ecbench.time_lookups(lambda k: linear_search_product(products, k), keys) * 1e6,
                     "sorted_us": ecbench.time_lookups(lambda k: binary_search_product(sorted_ids, sorted_products, k), keys) * 1e6,
                     "dict_us": ecbench.time_lookups(by_id.get, keys) * 1e6})
    RESULTS["exp2"] = rows
    ecbench.print_table(rows)
    rates = [r["success_rate"] for r in rows]
    ecviz.plot_curves({m: (rates, [r[f"{m}_us"] for r in rows]) for m in ("list", "sorted", "dict")},
                      xlabel=ecviz.label("検索の成功率", "success rate"), ylabel=ecviz.label("1 回の検索 [µs]", "time per search [us]"),
                      title=ecviz.label(f"実験2：成功率の影響（N = {EXP2_N:,}）", "Exp.2 success rate"), logy=True)


run_if_implemented(experiment2)
""")
md(f"""
{THINK} 線形探索の成功の平均は約 (N+1)/2 件、失敗は N 件を調べます。成功率 p のときの平均 p(N+1)/2 + (1−p)N と、実測の傾きを比べる。二分探索と dict は成功率の影響を受けたか。
""")
md(f"""
## 実験 3：索引の構築コストと、検索回数 Q による総コスト

{EXPERIMENT} 索引を作る時間（ソート済み list・dict）と、作った索引のメモリを測り、**T_build + Q × t_search** を Q = 1〜100,000 で比べます。
「索引を作る時間は、何回検索すれば取り戻せるか」を調べます（取り戻せない範囲があってもかまいません）。
""")
code("""
EXP3_SIZES = [1_000, 10_000, 100_000]
EXP3_Q = [1, 10, 100, 1_000, 10_000, 100_000]


def experiment3():
    rows, totals = [], []
    for n in EXP3_SIZES:
        products = ecdata.generate_products(n, seed=2026)
        keys = ecdata.make_queries(products, 200, success_rate=0.5, seed=3)
        _, t_sorted = ecbench.timed(build_sorted_index, products, repeat=5)
        _, t_dict = ecbench.timed(build_product_index, products, repeat=5)
        sorted_ids, sorted_products = build_sorted_index(products)
        by_id = build_product_index(products)
        search = {"list": ecbench.time_lookups(lambda k: linear_search_product(products, k), keys),
                  "sorted": ecbench.time_lookups(lambda k: binary_search_product(sorted_ids, sorted_products, k), keys),
                  "dict": ecbench.time_lookups(by_id.get, keys)}
        build = {"list": 0.0, "sorted": t_sorted, "dict": t_dict}
        memory = {}
        for name, builder in [("sorted", build_sorted_index), ("dict", build_product_index)]:
            tracemalloc.start()
            index = builder(products)
            memory[name] = tracemalloc.get_traced_memory()[0] / 1e6
            tracemalloc.stop()
            del index
        rows.append({"N": n, "sorted_build_ms": t_sorted * 1e3, "dict_build_ms": t_dict * 1e3,
                     "list_search_us": search["list"] * 1e6, "sorted_search_us": search["sorted"] * 1e6,
                     "dict_search_us": search["dict"] * 1e6, "sorted_index_MB": memory["sorted"], "dict_index_MB": memory["dict"]})
        for q in EXP3_Q:
            row = {"N": n, "Q": q}
            for m in ("list", "sorted", "dict"):
                row[f"{m}_total_ms"] = (build[m] + q * search[m]) * 1e3          # 予測（測った値からの計算）
            row["best"] = min(("list", "sorted", "dict"), key=lambda m: row[f"{m}_total_ms"])
            totals.append(row)
    RESULTS["exp3"] = rows
    print("索引の構築時間・1 回の検索時間・索引のメモリ（商品の辞書そのものは含めない）")
    ecbench.print_table(rows)
    print()
    print("T_build + Q × t_search（測った値から計算した予測）")
    ecbench.print_table(totals)
    ns = [r["N"] for r in rows]
    ecviz.plot_curves({"sorted": (ns, [r["sorted_build_ms"] for r in rows]), "dict": (ns, [r["dict_build_ms"] for r in rows])},
                      xlabel="N", ylabel=ecviz.label("索引の構築 [ms]", "build time [ms]"),
                      title=ecviz.label("実験3：索引の構築時間", "Exp.3 build time"), logx=True, logy=True)
    big = [t for t in totals if t["N"] == EXP3_SIZES[-1]]
    ecviz.plot_curves({m: ([t["Q"] for t in big], [t[f"{m}_total_ms"] for t in big]) for m in ("list", "sorted", "dict")},
                      xlabel=ecviz.label("検索回数 Q", "number of searches Q"), ylabel=ecviz.label("総コスト（予測）[ms]", "total (predicted) [ms]"),
                      title=f"N = {EXP3_SIZES[-1]:,}", logx=True, logy=True)


run_if_implemented(experiment3)
""")
md(f"""
{THINK}（必須）
- Q が小さいとき・大きいとき、どの方式の総コストが小さいか。「1 回しか検索しないなら索引を作らないほうがよい」は成り立ったか。
- 表の総コストは、測った T_build と t_search から**計算した予測**です。実際に Q 回検索した時間とは誤差があり得ます。
- メモリ（MB）の差は、検索の速さとどう引きかえになっているか。
""")
md(f"""
## 実験 4：更新のコスト（在庫の更新・登録・削除）

{EXPERIMENT} 種類ごとに、更新だけの操作の列（各 100 回）を作り、各方式で処理します。**在庫数の変更**は索引の更新が不要ですが、**登録・削除**は索引の維持が必要です。
処理の結果と最後の商品データが 3 方式で一致することを確かめてから、時間を比べます。
""")
code("""
EXP4_SIZES = [1_000, 10_000, 100_000]
EXP4_OPS = 100


def experiment4():
    rows = []
    for n in EXP4_SIZES:
        products = ecdata.generate_products(n, seed=2026)
        for kind in ("stock", "insert", "delete"):
            ops = ecdata.make_workload(products, EXP4_OPS, read_ratio=0.0, seed=4, update_mix={kind: 1.0})
            table, consistent = ecbench.compare_workload(products, ops, FUNCS, repeat=3)
            if not consistent:
                raise ValueError(f"{kind}：3 方式の結果が一致しません。第6・7章の関数を直してください。")
            row = {"N": n, "update": kind}
            for t in table:
                row[f"{t['method']}_us_per_op"] = t[f"{kind}_ms"] * 1e3 / EXP4_OPS
            rows.append(row)
    RESULTS["exp4"] = rows
    print("1 回の更新あたりの時間 [µs]（各 3 回の中央値、3 方式の結果の一致を確認済み）")
    ecbench.print_table(rows)
    for kind in ("stock", "insert", "delete"):
        sub = [r for r in rows if r["update"] == kind]
        ecviz.plot_curves({m: ([r["N"] for r in sub], [r[f"{m}_us_per_op"] for r in sub]) for m in ("list", "sorted", "dict")},
                          xlabel="N", ylabel=ecviz.label("1 回あたり [µs]", "time per op [us]"),
                          title=ecviz.label(f"実験4：{kind} のコスト", f"Exp.4 {kind}"), logx=True, logy=True)


run_if_implemented(experiment4)
""")
md(f"""
{THINK}（必須）
- 在庫の更新の時間は、各方式の**検索の時間**（実験 1）とどんな関係にあったか。在庫の更新で索引を作り直す必要がないのはなぜか。
- ソート済み list の登録・削除は、二分探索で位置が分かるのに N とともに時間が増えたか。7.2 節の説明と結びつけて考察する。
- list の登録は「末尾に追加」なのに遅いのはなぜか（重複の確認）。重複の確認をしなければ速くなるが、何が起こり得るか。
""")
md(f"""
## 実験 5：検索と更新が混ざった業務

{EXPERIMENT} N = 10,000 の同じ初期データに、同じ操作の列（2,000 回）を各方式で適用します（方式ごとに別のコピーを使い、変更は共有しません）。
更新の内訳は、在庫の更新 80%・登録 10%・削除 10%（`ecdata.DEFAULT_UPDATE_MIX`）です。

| 条件 | 検索 | 更新 |
| --- | ---: | ---: |
| Read-heavy | 95% | 5% |
| Balanced | 50% | 50% |
| Update-heavy | 10% | 90% |
""")
code("""
EXP5_N = 10_000
EXP5_OPS = 2_000
EXP5_MIXES = {"Read-heavy": 0.95, "Balanced": 0.5, "Update-heavy": 0.1}


def experiment5():
    products = ecdata.generate_products(EXP5_N, seed=2026)
    rows = []
    for label, read_ratio in EXP5_MIXES.items():
        ops = ecdata.make_workload(products, EXP5_OPS, read_ratio=read_ratio, seed=5)
        table, consistent = ecbench.compare_workload(products, ops, FUNCS, repeat=3)
        counts = ecdata.workload_counts(ops)
        print(f"{label}：操作の内訳 {counts}、3 方式の検索結果と最終の在庫データの一致: {consistent}")
        if not consistent:
            raise ValueError("3 方式の結果が一致しません。時間を比べる前に、第6・7章の関数を直してください。")
        for t in table:
            rows.append({"workload": label, **t})
    RESULTS["exp5"] = rows
    print()
    ecbench.print_table(rows)
    ecviz.plot_bars(list(EXP5_MIXES), {m: [r["total_ms"] for r in rows if r["method"] == m] for m in ("list", "sorted", "dict")},
                    xlabel=ecviz.label("業務の条件", "workload"), ylabel=ecviz.label("総処理時間 [ms]", "total time [ms]"),
                    title=ecviz.label(f"実験5：検索と更新の比率（N = {EXP5_N:,}）", "Exp.5 mixed workload"), logy=True)


run_if_implemented(experiment5)
""")
md(f"""
{TEACHER} **総コストのモデルによる予測と、実験 5 の実測の比較**（実験 1・3・4 の 1 回あたりの時間から、8.2 節の式で予測します。N = 10,000 の結果を使います）
""")
code("""
def predict_experiment5():
    need = [k for k in ("exp3", "exp4", "exp5") if k not in RESULTS]
    if need:
        print(f"[スキップ] 先に実験 {', '.join(k[-1] for k in need)} を実行してください。")
        return
    base = next((r for r in RESULTS["exp3"] if r["N"] == EXP5_N), None)
    unit = {r["update"]: r for r in RESULTS["exp4"] if r["N"] == EXP5_N}
    if base is None or len(unit) < 3:
        print(f"[スキップ] 実験 3・4 に N = {EXP5_N:,} の結果がありません。")
        return
    build = {"list": 0.0, "sorted": base["sorted_build_ms"], "dict": base["dict_build_ms"]}
    rows = []
    for label, read_ratio in EXP5_MIXES.items():
        counts = ecdata.workload_counts(ecdata.make_workload(ecdata.generate_products(EXP5_N, seed=2026), EXP5_OPS, read_ratio, seed=5))
        for m in ("list", "sorted", "dict"):
            predicted = (build[m] + counts["search"] * base[f"{m}_search_us"] / 1e3
                         + (counts["sell"] + counts["restock"]) * unit["stock"][f"{m}_us_per_op"] / 1e3
                         + counts["insert"] * unit["insert"][f"{m}_us_per_op"] / 1e3
                         + counts["delete"] * unit["delete"][f"{m}_us_per_op"] / 1e3)
            measured = next(r["total_ms"] for r in RESULTS["exp5"] if r["workload"] == label and r["method"] == m)
            rows.append({"workload": label, "method": m, "predicted_ms": predicted, "measured_ms": measured})
    ecbench.print_table(rows)


predict_experiment5()
""")
md(f"""
{THINK}（必須）
- 検索と更新の比率によって、方式の順位は入れかわったか。入れかわらなかった場合、どの条件なら入れかわりそうか（N・登録と削除の割合など）を、総コストのモデルから考える。
- この実験の検索は商品IDの完全一致だけです。価格帯の検索や「価格の安い順に上位 k 件」のように**順序を使う検索**が業務に含まれると、dict だけで足りるか。必要な検索の種類も条件に入れて考える（独自研究の候補 A・D・G につながる）。
- 予測と実測の差はどのくらいか。差の原因（測定の誤差、操作の途中で N が変わること、キャッシュなど）を考える。
- 「EC サイトでは、どの方式（またはその組み合わせ）を選ぶべきか」を、検索と更新の頻度・必要な検索の種類（ID・カテゴリ・価格帯）・メモリの条件ごとにまとめる。
""")

# ======================================================================
# 第9章
# ======================================================================
md("""
# 第9章　チーム独自の研究課題（必須）

チームで**少なくとも 1 つの研究上の問い**を立て、仮説・実装・実験・分析・考察を行います。既存のコードを実行するだけでは、独自研究とはみなしません。
下の候補から選んでも、教員の承認を得て独自のテーマを設定してもかまいません（**テーマはチームで決めます**）。

| 候補 | 問いの例 |
| --- | --- |
| A：検索と更新の最適なバランス | 検索と在庫更新の頻度・登録と削除の割合が変わると、最適なデータ構造は変わるか。逆転する条件はあるか |
| B：カテゴリ検索の高速化 | カテゴリ別の索引で、カテゴリ検索はどの程度速くなるか。索引の維持のコストは見合うか |
| C：商品名検索の高速化 | 前方一致・部分一致の検索に適したデータ構造（名前でソートしたリスト＋二分探索、Trie、転置インデックスなど）は何か |
| D：複数条件の検索 | カテゴリ・価格帯・在庫の有無を組み合わせるとき、どの検索順序や索引の構成が効率的か |
| E：在庫管理と発注点 | 在庫が発注点を下回った商品を、効率よく見つけ続ける方法は何か |
| F：キャッシュと人気商品の偏り | 一部の商品に検索が集中する場合、キャッシュは有効か |
| G：商品ランキング | 価格・在庫数などによる Top-k 検索を効率化できるか（全件のソートと比べて） |
| H：複数の索引の整合性 | 索引を複数持つとき、更新の後の整合性をどのように効率よく保てるか |
| I：ソートアルゴリズムの比較 | 価格順の並べ替えを、挿入ソートなど自分で実装したソートと `sorted()` で比べる（データの並び・同じ価格の多さ） |

**必ず守ること**：合成データ（`ecdata.generate_products` など）を使う／正しさを確かめてから測る／固定の seed／実験条件を記録する／大きい実験は時間とメモリに注意する。
独自の関数は、この章に新しいセルを追加して書くか、チームで決めた別の `.py` ファイルに書きます（別ファイルにした場合は、`importlib.reload(モジュール)` で読み込み直す）。
""")
md(WRITE + """

### 研究上の問い
（何を明らかにしたいのか）

### 背景
（EC サイトのどのような問題と関係するのか）

### 仮説
（どの方式が、どの条件で、なぜ優れていると予想するのか）

### 比較対象
（比べるアルゴリズム・データ構造）

### 独立変数
（変える条件：商品数、検索の頻度、更新の頻度、カテゴリの数 など）

### 従属変数
（測るもの：検索時間、更新時間、総処理時間、メモリ、正確さ など）

### 統制条件
（一定に保つ条件：データ、seed、操作の列、PC など）

### 実装
（Starter に対して追加・変更したもの）
""")
md(f"{TEACHER.replace('そのまま実行してください。', '')} 独自研究の実装・実験のセルは、この下に追加してください（例として、ひな形だけを置いています）。")
code("""
# 独自研究の実験（ひな形）：条件を変えて測り、結果を rows に集める
def my_experiment():
    rows = []
    # 例：for n in [1_000, 10_000]:
    #         products = ecdata.generate_products(n, seed=2026)
    #         ...（正しさを確かめる → 時間を測る）...
    #         rows.append({"N": n, ...})
    return rows


my_rows = my_experiment()
ecbench.print_table(my_rows)
""")
md(WRITE + """

### 実験結果
（表・グラフ・測定値。実験条件を一緒に書く）

### 考察
（仮説は支持されたか。なぜその結果になったか）

### 限界
（合成データ、実験条件、Python の実装、実際の EC サイトとの違い）

### 改善案
（次に何を改善するか）
""")

# ======================================================================
# 第10章・第11章
# ======================================================================
md("""
# 第10章　総合考察（必須）
""")
md(WRITE + """

### アルゴリズムの特徴
（線形探索・二分探索・ハッシュ表による検索の特徴を、理論と実測の両方から）

### データ構造の特徴
（list・ソート済み list・dict・カテゴリ別の索引などの、構築・検索・更新・メモリ）

### 検索と更新のトレードオフ
（実験 3〜5 の結果から）

### EC サイトの利用条件による最適な方式の違い
（検索中心・更新中心・条件検索が多い など）

### 実験の限界
（測定の誤差、合成データ、Python と C の実装の違い）

### 今後の改善案
""")
md("""
# 第11章　提出前チェック

- [ ] 必須の 14 関数を実装し、下の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する（選択課題のテストは、未実装ならスキップでよい）
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 実験 1〜5 の結果（表・グラフ）と実験条件（PC・Python のバージョン・N・Q・seed・測定回数）を記録した
- [ ] グラフの軸・単位・凡例が分かる。予測（計算）と実測を区別している
- [ ] 第3〜8章の考察課題、第9章（独自研究）、第10章（総合考察）を書いた
- [ ] チーム内の役割分担と、各メンバーが関わった実装・実験・検証を説明できる
- [ ] Git の履歴（branch・Pull Request・コミットのメッセージ）で、共同開発の経過が分かる
- [ ] コミットする前に Notebook の実行結果を消した。`.venv`・大きな実験結果・個人情報をコミットしていない
""")
md("**【教員提供コード】** 最後に、学生実装課題の状況をまとめて確かめます（必須 14 関数 ＋ 選択 4 関数。選択課題は未実装なら [未実装] と表示されます）。")
code("""
eccheck.reset()
sample = lambda: copy.deepcopy(TINY)
check("L1-1 linear_search_product", lambda: linear_search_product(sample(), 1013)["id"], (), 1013)
check("L1-2 build_sorted_index", lambda: build_sorted_index(sample())[0][:3], (), [1001, 1002, 1003])
check("L1-3 binary_search_product", lambda: binary_search_product(*build_sorted_index(sample()), 1020)["id"], (), 1020)
check("L1-4 build_product_index", lambda: sorted(build_product_index(sample()))[-1], (), 1020)
check("L1-5 filter_by_category", lambda: len(filter_by_category(sample(), "Kitchen")), (), 4)
check("L1-6 restock_product", lambda: restock_product(new_item(1, stock=2), 3), (), 5)
check("L1-7 sell_product", lambda: sell_product(new_item(1, stock=2), 3), (), False)
check("L2-1 filter_by_price", lambda: [p["id"] for p in filter_by_price(sample(), 100, 150)], (), [1002, 1006, 1012])
check("L2-2 sort_by_price", lambda: sort_by_price(sample(), True)[0]["id"], (), 1017)
check("L2-3 find_low_stock_products", lambda: len(find_low_stock_products(sample(), 0)), (), 3)
check("L2-4 insert_sorted", lambda: (lambda s: (insert_sorted(*s, new_item(1500)), s[0][-1])[1])(build_sorted_index(sample())), (), 1500)
check("L2-5 remove_sorted", lambda: remove_sorted(*build_sorted_index(sample()), 1001)["id"], (), 1001)
check("L2-6 remove_from_list", lambda: remove_from_list(sample(), 1020)["id"], (), 1020)
check("L2-7 update_product", lambda: update_product(new_item(1), {"stock": 9})["stock"], (), 9)
check("（選択）L3-1 search_by_name", lambda: len(search_by_name(sample(), "mouse")), (), 2)
check("（選択）L3-2 build_category_index", lambda: len(build_category_index(sample())), (), 4)
check("（選択）L3-3 search_products", lambda: len(search_products(sample(), category="Furniture", in_stock_only=True)), (), 3)
check("（選択）L3-4 sell_cart", lambda: sell_cart(build_product_index(sample()), [(1007, 20)]), (), True)
eccheck.summary()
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
    parser = argparse.ArgumentParser(description="C-5 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir c5-ecommerce-search-inventory --notebook main\n"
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
