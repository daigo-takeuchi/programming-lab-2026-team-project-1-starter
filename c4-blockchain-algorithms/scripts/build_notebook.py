"""統合 Notebook（C4_blockchain_starter.ipynb）を生成するスクリプト（教員用マスター）

- **教材の正本はこのスクリプト**。Notebook を直すときは、このスクリプトを直してから再生成する（ipynb を直接編集しない）。
- 学生が編集した Notebook に上書きしないよう、実行結果が残っている場合・生成時の指紋（metadata.c4_generator）と内容が違う場合は上書きを拒否する（--force で強制）。
- C-2 の build_notebook.py の仕組み（md/code/task/hints、セル ID の連番固定、指紋による上書き防止）を C-4 向けに書き直したもの。
- 学生実装課題のセルは「# 【学生実装課題：Level N】C4-…」で始め、関数の定義だけを書く（tests/notebook_tasks.py がこのセルを読み込んでテストする）。
- **このスクリプトに完成解答を書かない**（ヒントは日本語の手順だけ）。学生に配布しない。

使い方（c4-blockchain-algorithms ディレクトリで）:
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
OUTPUT = PROJECT_DIR / "C4_blockchain_starter.ipynb"
GENERATOR_KEY = "c4_generator"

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
# C-4：ブロックチェーンの仕組みと計算量
## Blockchain：ハッシュチェーン・改ざん検出・Proof of Work・Merkle Tree の計算コスト

プログラミング演習Ⅰ　チーム開発課題　統合 Starter Notebook

> **最初に読んでください**
> - この Notebook と同じフォルダのファイルだけで課題を進められます。**教科書のサンプルコードは不要です。**
> - **学生が実装する関数は、すべてこの Notebook の中**にあります（「【学生実装課題】」のセル）。`.py` ファイルを編集する必要はありません。
> - この教材のブロックチェーンは、**教材用のローカルのシミュレーション**です。暗号資産の売買・ウォレット・実際のマイニングやネットワークへの接続は行いません。
> - 取引データはすべて合成データで、金額は「教材ポイント」です。実在の通貨・暗号資産・個人の情報ではありません。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
md("""
# 第0章　課題の概要と進め方

## 0.1 研究テーマ

ブロックチェーンを「暗号資産のしくみ」としてではなく、**データの整合性を確かめるデータ構造**として調べます。
ハッシュ関数・ハッシュチェーン・改ざん検出・Proof of Work（PoW）・Merkle Tree を自分で実装し、
**何が検出できて何が検出できないか**、**検証や生成にどれだけ計算が必要か**を、実験と計算量で考えます。

### C-1・C-2 との違い

| 課題 | 中心となる問い |
| --- | --- |
| C-1 | ログや通信データから、異常や攻撃を**見つける** |
| C-2 | ネットワークの**つながり方**が、障害や攻撃にどれだけ強いか |
| **C-4（この課題）** | データや台帳が**変更されていないか**を確かめられるか（整合性・改ざん検出・信頼性） |

## 0.2 Research Question（RQ）

| RQ | 問い | 章 |
| --- | --- | --- |
| RQ1 データの同一性と変更の検証 | ハッシュ関数で、データが同じか・変更されたかをどう確かめるか | 第2〜3章 |
| RQ2 ブロックの連結と整合性 | ブロックをどうつなぎ、チェーン全体の整合性を保つか | 第3〜4章 |
| RQ3 改ざんの検出と限界 | どんな変更を検出できるか。単純なハッシュチェーンでは検出できないのはどんな場合か | 第5章 |
| RQ4 計算コストによるブロック生成の制御 | PoW の難易度と、ハッシュ計算の回数・時間にはどんな関係があるか | 第6・8章 |
| RQ5 信頼性・性能・分散化 | Merkle Tree・複数の台帳・合意などで、信頼性と性能をどう改善できるか | 第7・9章 |

> 改訂前の C4 の問い（RQ1 ハッシュによる改ざん検出、RQ2 Merkle Tree は何を効率化するか、RQ3 データ件数と計算量）は、
> 新しい RQ1〜RQ3（旧 RQ1）、RQ5 と第7章の Merkle Root（旧 RQ2）、第8章の Benchmark（旧 RQ3）に含まれています（README の対応表）。

## 0.3 Level と必須・選択

| Level | 内容 | 扱い | 章 |
| --- | --- | --- | --- |
| Level 0 | SHA-256・JSON・ブロックの形を、教員提供コードで確かめる（予測してから実行） | 全員 | 第1〜2章 |
| Level 1 | ハッシュ計算・Genesis Block・ブロックの生成と追加・検証・改ざん箇所の検出・後続の再計算（8 関数）、取引の探索（選択 1） | **必須 8** ＋ 選択 1 | 第3〜5章 |
| Level 2 | PoW の条件・マイニング・PoW 付きチェーンの検証（3 関数）、Merkle Root（1 関数） | **必須 4** | 第6〜7章 |
| Level 3 | PoW のやり直し、Merkle Proof の生成と検証、奇数個の Merkle Tree など（4 関数）と発展課題 | 選択 | 第7章 |
| 独自開発 | チームで研究課題を決め、実装・実験・考察する | **必須** | 第9章 |

学生が実装する関数は全部で 17 個、そのうち**必須は 12 個**です。必須の 12 個だけで、第8章の Benchmark まで研究の流れがすべて実行できます。

## 0.4 Notebook と .py ファイル

| 項目 | 内容 |
| --- | --- |
| 最初に開くファイル | この Notebook（`C4_blockchain_starter.ipynb`）。上から順に実行する |
| 学生が編集する場所 | この Notebook の【学生実装課題】セル**だけ**（`.py` ファイルは編集しない） |
| 教員提供のファイル | `bcdata.py`（仕様・シリアライズ・ハッシュ・データ）、`bcviz.py`（表示）、`bccheck.py`（動作確認）、`bcbench.py`（測定） |
| 進め方 | 課題のセルを実装して実行（関数を定義）→ 下の【動作確認】セルを実行 → すべて `[OK]` なら次へ |
| Kernel を再起動したとき | 「再起動」→「すべて実行」。学生実装課題のセルを実行し直さないと、関数が定義されない |
| テスト | Notebook を保存（Ctrl+S）してから、ターミナルで `python -m unittest discover -s tests -v` |

## 0.5 チームでの進め方（3 名の例。固定しすぎない）

| 担当 | 主な担当 |
| --- | --- |
| A：データ構造・ハッシュチェーン | 第2〜4章（ブロックの仕様、ハッシュ計算、ブロックの生成、チェーンの構築） |
| B：整合性検証・PoW | 第4〜6章（ブロック・チェーンの検証、改ざん実験、マイニング、PoW の検証） |
| C：実験・性能評価・独自開発 | 第7〜9章（Merkle Tree、Benchmark、理論値との比較、独自開発） |

**全員が何らかの形でコードの実装とテストに関わるようにしましょう**（資料作りだけの担当は作らないようにします）。
Notebook は 1 つのファイルなので、同時に編集して merge すると Git で衝突しやすくなります。担当するセルを決め、branch ごとに作業し、
試すときは作業用のコピー（例：`work_memberA.ipynb`）を使い、最後に統合担当者が本体の Notebook に移します。必須の実装の提出先は、本体の Notebook です。

## 0.6 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜2章（Level 0・環境構築） | 2〜3 時間 |
| 第3〜5章（Level 1・改ざん実験） | 5〜7 時間 |
| 第6〜7章（Level 2） | 3〜5 時間 |
| 第8章（Benchmark・考察） | 2〜4 時間 |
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
| **pip** | パッケージを入れるコマンド。入る先は、そのコマンドを実行した Python |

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
if not Path("bcdata.py").exists() and Path("c4-blockchain-algorithms", "bcdata.py").exists():
    os.chdir("c4-blockchain-algorithms")
    print("→ 教材のフォルダに移動しました:", Path.cwd())
if str(Path.cwd()) not in sys.path:
    sys.path.insert(0, str(Path.cwd()))

if sys.version_info < (3, 10):
    print("[注意] Python 3.10 以上を使ってください（授業の標準は 3.13）。")
missing_files = [f for f in ["bcdata.py", "bcviz.py", "visual_style.py", "bccheck.py", "bcbench.py",
                             "data/tiny/chain_valid.json", "data/tiny/expected_results.json"] if not Path(f).exists()]
print("[確認] 教材のファイル:", "そろっています" if not missing_files else f"見つかりません {missing_files}")
found = importlib.util.find_spec("matplotlib") is not None
print(f"[確認] matplotlib: {'あり' if found else 'なし（図の代わりに文字で表示します）'}")
if not found:
    print("  → この Kernel の Python に入れるには、新しいセルで  %pip install matplotlib  を実行します")
""")
md("**【教員提供コード】準備のセル** 教材のモジュールを読み込み、図の日本語フォントを準備します。Kernel を再起動したら、まずこのセルと上のセルを実行します。"
   "Google Colab で日本語フォントがないときだけ、OS のパッケージ（IPAex ゴシック、IPA フォントライセンス v1.0）をインストールします（インターネット接続を使い、数十秒かかることがあります。入れたくない場合は `install=False` にします）。インストールできなくても課題はそのまま進められます（図の文字が英語になります）。")
code("""
import hashlib
import json

import bcbench
import bccheck
import bcdata
import bcviz
from bccheck import check, check_raises, run_if_implemented

expected = bcdata.load_json("expected_results")      # Tiny データの期待される検証結果
FONT = bcviz.setup_japanese_font(install="colab")   # 図の日本語フォント（Colab の外ではインストールしない）
print("準備ができました。図の日本語表示:", "あり" if bcviz.label("あ", "") else "なし（英語で表示します）")
""")
md("**【学生実装課題の準備】** 学生実装課題で使ってよいモジュールを読み込みます（このセルは編集しません）。")
code("""
# 【学生実装課題の準備】
import copy
import time

import bcdata
""")

# ======================================================================
# 第2章
# ======================================================================
md("""
# 第2章　ハッシュ関数の基本（Level 0）

**学修目標**：SHA-256 の性質と、決定的なシリアライズが必要な理由を説明できる。

## 2.1 文字列・bytes・SHA-256

| 言葉 | 意味 |
| --- | --- |
| 文字列（str） | 人が読む文字の並び |
| bytes | コンピュータが扱う 0〜255 の数の並び。文字列は **UTF-8** という規則で bytes に変換する（`"abc".encode("utf-8")`） |
| `hashlib.sha256(bytes)` | SHA-256 のハッシュ値を計算する（Python の標準ライブラリ） |
| `hexdigest()` | ハッシュ値（**256 ビット** = 32 バイト）を、**16 進数 64 文字**の文字列にする |

**暗号学的ハッシュ関数の性質**（SHA-256 の場合）

| 性質 | 意味 |
| --- | --- |
| 決定的 | 同じ入力からは、必ず同じハッシュ値になる |
| 小さな変化で大きく変わる | 入力が 1 文字違うだけで、ハッシュ値はまったく違う値になる |
| 原像計算困難性 | ハッシュ値から元の入力を求めることは、現実的な計算量では非常に難しい |
| 衝突耐性 | 同じハッシュ値になる 2 つの異なる入力を見つけることは、現実的な計算量では非常に難しい |

> **衝突は「存在しない」のではなく「見つけるのが非常に難しい」のです。** 入力の種類は無限にあり、出力は 2²⁵⁶ 通りしかないので、衝突は数学的には必ず存在します。
> **ハッシュは暗号化ではありません。** 暗号化は鍵があれば元に戻せますが、ハッシュ値から元のデータに「復号」することはできません。

### 授業のハッシュ法との違い

| | 授業のハッシュ法（ハッシュ表） | 暗号学的ハッシュ関数（SHA-256） |
| --- | --- | --- |
| 目的 | キーから**表のどこに入れるか**を速く決める（`set`・`dict`） | データが**変わっていないか**を確かめる、改ざんを難しくする |
| 例 | キー % 表の大きさ | SHA-256 |
| 衝突 | よく起きる。チェイン法などで処理する | 見つけることが非常に難しいように作られている |
""")
md(f"{PREDICT} `\"abc\"` と `\"abd\"` のハッシュ値は、何文字くらい同じになると思いますか。予測してから実行します。")
md(TEACHER)
code("""
for text in ["abc", "abc", "abd", "", "ブロック"]:
    data = text.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    print(f"{text!r:<12} bytes={len(data):>2}  SHA-256={digest}")
a = hashlib.sha256(b"abc").hexdigest()
b = hashlib.sha256(b"abd").hexdigest()
print("abc と abd で同じ位置にある文字の数:", sum(x == y for x, y in zip(a, b)), "/ 64")
""")
md("""
## 2.2 辞書を JSON にする：決定的なシリアライズ

辞書をハッシュするには、まず**文字列（そして bytes）に変換**します。これを**シリアライズ**といいます。
キーの順番や空白が違うと、**同じ意味のデータでも違う文字列**になり、ハッシュ値も変わってしまいます。

この教材の規則（`bcdata.canonical_json`）：キーを辞書順に並べる（`sort_keys=True`）、空白を入れない（`separators=(",", ":")`）、
日本語はそのまま（`ensure_ascii=False`）、NaN・Infinity は使わない（`allow_nan=False`）、文字列は UTF-8 で bytes にする。
金額などは**整数**にします（`30` と `30.0` は別の文字列になるため）。

> この規則は教材のための約束で、どの言語・どのシステムでも同じになる国際標準の「canonical JSON」とは同じものではありません。
""")
md(f"{PREDICT} 下の `d1` と `d2` は同じ内容ですが、キーの順番が違います。`json.dumps` だけの場合と `canonical_json` の場合で、ハッシュ値は同じになるでしょうか。")
md(TEACHER)
code("""
d1 = {"tx_id": "T1", "amount": 30}
d2 = {"amount": 30, "tx_id": "T1"}
for name, func in [("json.dumps", json.dumps), ("canonical_json", bcdata.canonical_json)]:
    s1, s2 = func(d1), func(d2)
    print(f"{name:<15} {s1!r:<32} {s2!r:<32} 同じハッシュ値: {bcdata.sha256_hex(s1) == bcdata.sha256_hex(s2)}")
print("30 と 30.0     :", bcdata.canonical_json({"amount": 30}), bcdata.canonical_json({"amount": 30.0}))
""")
md("""
## 2.3 取引とブロックのデータ構造

**取引**：`{"tx_id": "T00001", "sender": "alice", "receiver": "bob", "amount": 30}`（金額は教材ポイントの正の整数）

**ブロック**：7 つのフィールドを持つ辞書。**チェーン**はブロックのリスト（先頭が Genesis Block）。

| フィールド | 型 | 意味 |
| --- | --- | --- |
| `index` | int | チェーンの中の位置（Genesis Block は 0） |
| `timestamp` | str | `"2026-04-01T09:00:00Z"` の形（教材では文字列として扱う） |
| `transactions` | list | 取引の辞書のリスト（空でもよい） |
| `previous_hash` | str | 直前のブロックの `hash`（16 進数 64 文字）。Genesis Block は `"0"` × 64 |
| `nonce` | int | PoW で変える 0 以上の整数（Level 1 では 0） |
| `difficulty` | int | PoW の難易度（0〜64。Level 1 では 0） |
| `hash` | str | このブロックのハッシュ値 |

**ハッシュ計算の対象は `hash` 以外の 6 つのフィールド**です（`bcdata.HASH_FIELDS`）。`hash` 自身は計算に含めません。
ハッシュ値 = SHA-256（6 つのフィールドだけの辞書を `canonical_json` にした文字列の UTF-8）。

**Genesis Block**：`index` 0、`timestamp` `"2026-04-01T00:00:00Z"`、`transactions` `[]`、`previous_hash` `"0"` × 64、`nonce` 0、`difficulty` 0。
Genesis Block は PoW の対象にしません。関数は、引数で受け取ったブロック・チェーン・取引を**変更しません**（新しいものを返します）。
""")
md(TEACHER + "（Tiny データの正常なチェーンを表示します）")
code("""
chain_valid = bcdata.load_json("chain_valid")
print(json.dumps(chain_valid[1], ensure_ascii=False, indent=1)[:600], "...")
print()
bcviz.show_chain(chain_valid)
""")

# ======================================================================
# 第3章
# ======================================================================
md("""
# 第3章　ブロックのデータ構造とハッシュ計算（Level 1 前半）

**学修目標**：ブロックのハッシュ値を仕様どおりに計算し、Genesis Block と新しいブロックを作れる。
""")
md("""
## 3.1 C4-L1-1　ブロックのハッシュ計算 `calculate_block_hash(block)`

- **入力**：ブロックの辞書（`hash` があってもなくてもよい）
- **出力**：`bcdata.HASH_FIELDS` の 6 つのフィールドだけで作った辞書を `bcdata.canonical_json` にし、`bcdata.sha256_hex` で計算した 16 進数 64 文字
- **境界**：6 つのフィールドのどれかがなければ `ValueError`。`block` は変更しない（`hash` を書き換えない）
""")
task(1, "C4-L1-1", "辞書・ハッシュ", '''
def calculate_block_hash(block):
    """block の hash 以外の 6 フィールドから SHA-256 のハッシュ値（16 進数 64 文字）を計算して返す"""
    # TODO: bcdata.HASH_FIELDS のフィールドだけを集めた新しい辞書を作る（hash は入れない）
    raise NotImplementedError("学生実装課題")
''')
hints(
    "ブロックの辞書をそのままシリアライズすると、hash 自身も含まれてしまいます。計算の対象のフィールドだけを集めた新しい辞書を作ってから、文字列にしてハッシュします。",
    "`for field in bcdata.HASH_FIELDS:`、`if field not in block:`、`raise ValueError(...)`、`bcdata.canonical_json(辞書)`、`bcdata.sha256_hex(文字列)`。",
    """
    対象 ← 空の辞書
    HASH_FIELDS の各フィールドについて：
        ブロックになければ → ValueError
        対象に、そのフィールドの値を入れる
    対象を決まった規則の文字列にして、SHA-256 の 16 進数を返す
    """)
md(CHECK)
code("""
genesis_like = {"index": 0, "timestamp": "2026-04-01T00:00:00Z", "transactions": [],
                "previous_hash": "0" * 64, "nonce": 0, "difficulty": 0}
check("Genesis と同じ内容のハッシュ値（hashlib で別に計算した値）", calculate_block_hash, (genesis_like,), expected["genesis_hash"])
check("hash フィールドは計算に含めない", calculate_block_hash, (dict(genesis_like, hash="x" * 64),), expected["genesis_hash"])
check("nonce が 1 変わるとハッシュ値が変わる", lambda b: calculate_block_hash(b) != calculate_block_hash(dict(b, nonce=1)),
      (genesis_like,), True)
check("16 進数 64 文字", calculate_block_hash, (chain_valid[1],), predicate=bcdata.is_hash_string)
check_raises("必要なフィールドがない → ValueError", calculate_block_hash, ({"index": 0},), ValueError)
""")
md("""
## 3.2 C4-L1-2・L1-3　Genesis Block と新しいブロック

- `create_genesis_block()`：2.3 の仕様の Genesis Block（`hash` も計算して入れる）
- `create_block(previous_block, transactions, timestamp)`：`index` は前のブロックの `index` + 1、`previous_hash` は前のブロックの `hash`、
  `nonce` 0、`difficulty` 0、`hash` は計算した値。`transactions` は**コピー**して入れる（後で元の取引リストを変えても、ブロックが変わらないように）。
  `transactions` がリストでない、`timestamp` が文字列でないときは `ValueError`
""")
task(1, "C4-L1-2", "辞書", '''
def create_genesis_block():
    """教材の仕様の Genesis Block（hash も入った辞書）を返す"""
    # TODO: bcdata.GENESIS_TIMESTAMP・bcdata.ZERO_HASH を使い、calculate_block_hash で hash を入れる
    raise NotImplementedError("学生実装課題")
''')
task(1, "C4-L1-3", "辞書・深いコピー", '''
def create_block(previous_block, transactions, timestamp):
    """previous_block の次のブロックを作って返す（nonce 0・difficulty 0。transactions はコピーして入れる）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "ブロックは 2.3 の表の 7 つのフィールドを持つ辞書です。hash 以外の 6 つを先に入れ、最後に hash を計算して入れます。取引のリストは、入れ子の辞書まで別のものにするために深いコピーをします。",
    "辞書のリテラル `{...}`、`copy.deepcopy(リスト)`（浅いコピー `list(...)` では中の辞書を共有してしまう）、`isinstance(x, list)`。",
    """
    create_genesis_block：6 つのフィールドを仕様の値で作り、hash を計算して加える
    create_block：
        取引がリストでない・時刻が文字列でない → ValueError
        index ← 前の index + 1、 previous_hash ← 前の hash、 取引 ← 深いコピー、 nonce・difficulty ← 0
        hash を計算して加えて返す
    """)
md(CHECK)
code("""
txs = bcdata.load_json("transactions_tiny")[:3]
check("Genesis Block は Tiny データの先頭と同じ", create_genesis_block, (), chain_valid[0])
check("Genesis の hash（独立に計算した値）", lambda: create_genesis_block()["hash"], (), expected["genesis_hash"])
check("Tiny の 1 番目のブロックを作る", create_block, (chain_valid[0], txs, "2026-04-01T01:00:00Z"), chain_valid[1])
check("index と previous_hash", create_block, (chain_valid[1], [], "2026-04-01T02:00:00Z"),
      predicate=lambda b: (b["index"], b["previous_hash"], b["nonce"], b["difficulty"]) == (2, chain_valid[1]["hash"], 0, 0))
def amount_after_changing_original():
    original = copy.deepcopy(txs)
    block = create_block(chain_valid[0], original, "2026-04-01T01:00:00Z")
    original[0]["amount"] = 999                       # ブロックを作った後で、元の取引を変える
    return block["transactions"][0]["amount"]


check("取引をコピーして入れる（後で元を変えてもブロックは変わらない）", amount_after_changing_original, (), txs[0]["amount"])
check_raises("取引がリストでない → ValueError", create_block, (chain_valid[0], "T1", "x"), ValueError)
""")

# ======================================================================
# 第4章
# ======================================================================
md("""
# 第4章　ブロックチェーンの構築と検証（Level 1 後半）

**学修目標**：ブロックを正しくつなぎ、チェーン全体の整合性を検証し、不整合の位置を見つけられる。

## 4.1 C4-L1-4　ブロックの追加 `append_block(chain, block)`

- **出力**：`chain` の末尾に `block` を加えた**新しいリスト**（`chain` 自体は変更しない。ブロックの辞書はコピーしない）
- 次のどれかなら `ValueError`：`chain` が空、`block["index"]` が最後のブロックの `index` + 1 でない、
  `block["previous_hash"]` が最後のブロックの `hash` と違う、`block["hash"]` が計算し直した値と違う

## 4.2 C4-L1-5　ブロックの検証 `validate_block(block)`

**True** になる条件（すべて満たす）：辞書である／7 つのフィールドがすべてある／型が `bcdata.FIELD_TYPES` のとおり（`True`・`False` は整数として認めない）／
`index`・`nonce` が 0 以上、`difficulty` が 0〜64／`previous_hash`・`hash` が 16 進数 64 文字（`bcdata.is_hash_string`）／**保存された `hash` が計算し直した値と同じ**。
条件を満たさなければ **False**（例外は出さない）。

## 4.3 C4-L1-6　チェーンの検証 `validate_chain(chain)`

**True** になる条件：リストで、空でない／先頭が `create_genesis_block()` と**まったく同じ**／すべてのブロックが `validate_block` を満たす／
位置 i のブロックの `index` が i／i ≥ 1 では `previous_hash` が位置 i − 1 のブロックの `hash` と同じ。**空のチェーンは False** です。
（PoW の条件はここでは調べません。第6章の `validate_pow_chain` で調べます。）
""")
task(1, "C4-L1-4", "リスト・条件分岐", '''
def append_block(chain, block):
    """chain の末尾に block を加えた新しいリストを返す（chain は変更しない。条件を満たさなければ ValueError）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(1, "C4-L1-5", "型の確認・条件分岐", '''
def validate_block(block):
    """1 つのブロックが仕様どおりで、保存された hash が正しければ True、そうでなければ False"""
    # TODO: bcdata.FIELD_TYPES・bcdata.is_hash_string・calculate_block_hash を使う
    raise NotImplementedError("学生実装課題")
''')
task(1, "C4-L1-6", "線形探索（全体の確認）", '''
def validate_chain(chain):
    """チェーン全体（Genesis・各ブロック・index・previous_hash）が正しければ True"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "検証は「おかしいところを 1 つでも見つけたら False」です。チェックを上から順に書き、全部通ったら最後に True を返します。保存された hash を信じずに、必ず計算し直して比べます。",
    "`isinstance(x, dict)`、`isinstance(True, int)` は True になるので `isinstance(v, bool)` も調べる、`for i, block in enumerate(chain):`、リストの連結 `chain + [block]`。",
    """
    append_block：空・index・previous_hash・hash の順に確かめ、だめなら ValueError。新しいリストを返す
    validate_block：辞書か → 各フィールドの有無と型 → 値の範囲 → 2 つのハッシュの形 → 保存した hash と計算し直した値
    validate_chain：
        リストで空でないか、先頭が Genesis Block と同じか
        各位置 i のブロックについて：ブロックとして正しいか、index が i か、i ≥ 1 なら前の hash とつながっているか
        すべて通ったら True
    """)
md(CHECK)
code("""
two = [chain_valid[0], chain_valid[1]]
check("正しいブロックを追加", append_block, (two, chain_valid[2]), chain_valid[:3])
check("元のチェーンは変わらない（新しいリスト）", lambda c: (append_block(c, chain_valid[2]), len(c))[1], (list(two),), 2)
check_raises("つながらないブロック → ValueError", append_block, (two, chain_valid[3]), ValueError)
check_raises("空のチェーン → ValueError", append_block, ([], chain_valid[0]), ValueError)
check("正しいブロック → True", validate_block, (chain_valid[2],), True)
check("取引を変えたブロック → False", validate_block, (bcdata.load_json("chain_tampered_amount")[2],), False)
check("フィールドがない → False", validate_block, (bcdata.load_json("chain_missing_field")[1],), False)
check("index が文字列 → False", validate_block, (bcdata.load_json("chain_wrong_type")[1],), False)
check("index が True（bool）→ False", validate_block, (dict(chain_valid[0], index=True),), False)
for name in ["chain_valid", "chain_tampered_amount", "chain_tampered_rehash_one", "chain_bad_previous_hash",
             "chain_bad_index", "chain_bad_genesis", "chain_deleted_block", "chain_swapped_blocks"]:
    check(f"validate_chain：{name}", validate_chain, (bcdata.load_json(name),), expected[name]["validate_chain"])
check("空のチェーン → False", validate_chain, ([],), False)
check("Genesis だけ → True", validate_chain, ([chain_valid[0]],), True)
""")
md("""
## 4.4 C4-L1-7　不整合の位置 `find_invalid_blocks(chain)`

- **出力**：不整合のあるブロックの**位置（0 から）**を小さい順に並べたリスト。問題がなければ `[]`（空のチェーンも `[]`）
- 位置 i を入れる条件：`validate_block` が False／`index` が i でない／i = 0 で Genesis Block と違う／i ≥ 1 で `previous_hash` が位置 i − 1 の `hash` と違う

> **検出された位置 ≠ 最初に改ざんされた位置** のことがあります。例えば、ブロック 2 を変えてその `hash` だけ計算し直すと、
> ブロック 2 自身は正しく見え、**ブロック 3 のつながり**が不整合として検出されます（第5章）。
""")
task(1, "C4-L1-7", "線形探索・リスト", '''
def find_invalid_blocks(chain):
    """不整合のあるブロックの位置（0 から）の小さい順のリストを返す（問題がなければ []）"""
    # TODO: validate_block・create_genesis_block を使う。dict.get を使うと、フィールドがなくても止まらない
    raise NotImplementedError("学生実装課題")
''')
hints(
    "validate_chain は最初の問題で False を返しますが、こちらは最後まで調べて、問題のある位置をすべて集めます。",
    "`positions.append(i)`、`block.get(\"index\")`（キーがなければ None）。",
    """
    位置のリスト ← 空
    各位置 i のブロックについて：
        おかしい ← ブロックとして正しくない、または index が i でない
        i が 0 で Genesis Block と違えば、おかしい
        i が 1 以上で前の hash とつながっていなければ、おかしい
        おかしければ、位置のリストに i を加える
    位置のリストを返す
    """)
md(CHECK)
code("""
for name in ["chain_valid", "chain_tampered_amount", "chain_tampered_rehash_one", "chain_bad_previous_hash",
             "chain_bad_index", "chain_missing_field", "chain_wrong_type", "chain_bad_genesis",
             "chain_deleted_block", "chain_swapped_blocks"]:
    check(f"find_invalid_blocks：{name}", find_invalid_blocks, (bcdata.load_json(name),), expected[name]["find_invalid_blocks"])
check("空のチェーン → []", find_invalid_blocks, ([],), [])
""")
md(f"{TEACHER} 自分の関数でチェーンを作って表示します（未実装なら [スキップ]）。")
code("""
def build_my_chain():
    chain = [create_genesis_block()]
    for i, group in enumerate(bcdata.split_into_blocks(bcdata.load_json("transactions_tiny"), 3), start=1):
        chain = append_block(chain, create_block(chain[-1], group, bcdata.block_timestamp(i)))
    print("validate_chain:", validate_chain(chain), " Tiny データと同じ:", chain == chain_valid)
    bcviz.draw_chain(chain, title="my chain")
    return chain


my_chain = run_if_implemented(build_my_chain)
""")

# ======================================================================
# 第5章
# ======================================================================
md("""
# 第5章　改ざん検出実験

**学修目標**：どんな変更が検出でき、単純なハッシュチェーンではどんな場合に検出できないかを、実験で説明できる。

すべて教材用の合成データとローカルのチェーンで行います。実在のブロックチェーンや他人のデータは対象にしません。

## 5.1 C4-L1-8　後続ブロックの再計算 `rehash_from(chain, position)`

改ざんを**隠そうとする**操作を、実験のために作ります。
- **出力**：`chain` を深くコピーし、位置 `position` から最後まで、順に `previous_hash`（position ≥ 1 なら直前のブロックの新しい `hash`）と `hash` を計算し直した**新しいチェーン**
- `position` が範囲外なら `ValueError`。元のチェーンは変更しない
""")
task(1, "C4-L1-8", "for 文・深いコピー", '''
def rehash_from(chain, position):
    """position から最後まで previous_hash と hash を計算し直した新しいチェーンを返す（元は変更しない）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "前から順に計算し直します。あるブロックの hash を変えると、次のブロックの previous_hash も変えなければならず、そのため次のブロックの hash も変わる、という連鎖です。",
    "`copy.deepcopy(chain)`、`range(position, len(chain))`。",
    """
    範囲を確かめる（だめなら ValueError）
    新しいチェーン ← 深いコピー
    位置 i を position から最後まで：
        i が 1 以上なら、previous_hash ← 新しいチェーンの位置 i − 1 の hash
        hash ← 計算し直した値
    新しいチェーンを返す
    """)
md(CHECK)
code("""
tampered = bcdata.load_json("chain_tampered_amount")
check("位置 2 から計算し直すと Tiny データ（rehash_all）と同じ", rehash_from, (tampered, 2), bcdata.load_json("chain_tampered_rehash_all"))
check("計算し直したチェーンは validate_chain を通る", lambda: validate_chain(rehash_from(tampered, 2)), (), True)
check("最後のブロックだけ計算し直す", lambda: find_invalid_blocks(rehash_from(tampered, 4)), (), [2])
check_raises("範囲外 → ValueError", rehash_from, (tampered, 9), ValueError)
""")
md(f"""
## 5.2 実験 A〜F

{PREDICT} 実験 B・C・D で、`validate_chain` と `find_invalid_blocks` はそれぞれどうなるか、予測を書いてから実行します。

| 実験 | 操作 | 調べること |
| --- | --- | --- |
| A | 正常なチェーン | 検証が成功する |
| B | ブロック 2 の取引の金額を変える（`hash` はそのまま） | 保存された hash と計算し直した値が合わない |
| C | B の後、ブロック 2 の `hash` だけ計算し直す | **次のブロック 3** とのつながりが切れる |
| D | B の後、ブロック 2 から最後まで計算し直す | **単純なハッシュチェーンの内部の検証は通ってしまう** |
| E | PoW 付きチェーンで同じことをする（第6章） | 変えたブロックから後ろを、**PoW の条件を満たすように計算し直す**必要がある |
| F | 信頼できる外部の記録（`checkpoint.json`）と比べる | 内部の検証だけでは分からない変更を見つけられる |
""")
code("""
def tamper_experiments():
    base = bcdata.load_json("chain_valid")
    b = copy.deepcopy(base)
    b[2]["transactions"][0]["amount"] = 999
    c = copy.deepcopy(b)
    c[2]["hash"] = calculate_block_hash(c[2])
    d = rehash_from(b, 2)
    rows = []
    for name, chain in [("A 正常", base), ("B 金額を変更", b), ("C そのブロックの hash だけ再計算", c), ("D 後続も再計算", d)]:
        rows.append({"experiment": name, "validate_chain": validate_chain(chain), "invalid_positions": find_invalid_blocks(chain)})
    bcbench.print_table(rows)
    bcviz.draw_chain(c, find_invalid_blocks(c), title="C")
    checkpoint = bcdata.load_json("checkpoint")
    print("実験 F：信頼できる記録の最後の hash と比べる")
    for name, chain in [("A 正常", base), ("D 後続も再計算", d)]:
        same = chain[-1]["hash"] == checkpoint["last_hash"] and len(chain) == checkpoint["length"]
        print(f"  {name}: 内部の検証 {validate_chain(chain)}、記録と一致 {same}")


run_if_implemented(tamper_experiments)
""")
md(f"""
## 5.3 ハッシュチェーンで分かること・分からないこと

| 言葉 | 意味 | ハッシュチェーンだけで保証されるか |
| --- | --- | --- |
| データの整合性 | 記録したときから**変わっていない** | 一部だけ。後続まで計算し直されると、内部の検証だけでは分からない（実験 D） |
| データの真正性 | その内容が**事実**である | されない。うその取引でも、正しくハッシュすれば検証は通る |
| 送信者の認証 | **本人**が作った取引である | されない（電子署名・公開鍵暗号が必要。発展課題） |
| 取引の妥当性 | 残高が足りる、二重に使っていない など | されない（別のルールで調べる必要がある） |
| 改ざんの検出 | 変更が**分かる** | 信頼できる外部の記録（実験 F）や、多くの台帳との比較があると強くなる |
| 改ざんのコスト | 変更に必要な計算量 | PoW で**大きくできる**が、ゼロではない（第6章） |
| 分散型の合意 | どのチェーンを正しいとするかを多数で決める | この教材の範囲外（発展課題） |

{THINK}
- 実験 C で、改ざんしたのはブロック 2 なのに、不整合として見つかったのがブロック 3 なのはなぜか。
- 実験 D のチェーンが「正しい」と判定されてしまうのはなぜか。どんな情報があれば見破れるか（実験 F）。
- 「ハッシュ値が一致すれば、取引の内容が事実である」と言えるか。理由とともに説明する。
""")

# ======================================================================
# 第6章
# ======================================================================
md("""
# 第6章　Proof of Work（Level 2）

**学修目標**：PoW の条件を判定し、上限付きでマイニングを実装し、難易度の規則を外から決めて検証できる。

## 6.1 この教材の PoW の約束

- 条件：ブロックの `hash`（16 進数）の**先頭に `difficulty` 個の "0"** が並ぶこと（difficulty は 0〜64 の整数）
- マイニング：`nonce` を **0, 1, 2, …** と変えながら `hash` を計算し、条件を満たす `nonce` を探す（ほかのフィールドは変えない）
- 上限：`max_attempts` 回計算して見つからなければ**打ち切り**（「解がない」のではなく、その範囲では見つからなかった）
- Level 1 のチェーン（difficulty 0）と、Level 2 の PoW 付きチェーンは別のものとして扱う

**理論**：ハッシュ値の各文字が一様にばらばらだと仮定すると、1 回の計算で条件を満たす確率は 16⁻ᵈ、
平均の試行回数は **16ᵈ** です（難易度が 1 上がると 16 倍）。実際の回数は確率的にばらつきます。
**この「先頭のゼロの数」は教材の簡易なモデル**で、Bitcoin の実際の難易度の決め方（目標値との比較・調整）とは違います。

**安全のため**：この Notebook の自動の実験は難易度 0〜3 です。難易度 4 は上限付きの追加実験（自分で実行を選ぶ）、5 以上は理論の計算で考えます。
""")
md("""
## 6.2 C4-L2-1　PoW の条件 `meets_difficulty(hash_value, difficulty)`

- **出力**：`hash_value` の先頭に `difficulty` 個の `"0"` が並べば True（difficulty 0 は常に True）
- `hash_value` が 16 進数 64 文字でない、`difficulty` が 0〜64 の整数でない（`bool` も不可）→ `ValueError`

## 6.3 C4-L2-2　マイニング `mine_block(block, difficulty, max_attempts)`

- **出力**：辞書 `{"success", "block", "nonce", "attempts", "elapsed"}`
  - 成功：`block` は `difficulty` を設定し、見つけた `nonce` と `hash` を入れた**新しい**ブロック、`attempts` = nonce + 1（計算した回数）
  - 打ち切り：`success` False、`block`・`nonce` は None、`attempts` = `max_attempts`
  - `elapsed`：`time.perf_counter()` で測った秒数
- `difficulty` が範囲外、`max_attempts` が 1 以上の整数でない → `ValueError`。元のブロックは変更しない

## 6.4 C4-L2-3　PoW 付きチェーンの検証 `validate_pow_chain(chain, difficulty_rule)`

- **True** の条件：`validate_chain(chain)` が True／index 1 以降のすべてのブロックで、**`difficulty` が `difficulty_rule` と同じ**で、`hash` が `meets_difficulty(hash, difficulty_rule)` を満たす
- `difficulty_rule` は**外から決めた規則**です。ブロックに保存された `difficulty` を信じるだけだと、改ざんした人が difficulty を下げて簡単に計算し直せてしまいます
- `difficulty_rule` が 0〜64 の整数でない → `ValueError`。Genesis Block は対象外
""")
task(2, "C4-L2-1", "文字列", '''
def meets_difficulty(hash_value, difficulty):
    """hash_value の先頭に difficulty 個の "0" が並べば True（入力がおかしければ ValueError）"""
    # TODO: bcdata.is_hash_string・bcdata.MAX_DIFFICULTY を使う
    raise NotImplementedError("学生実装課題")
''')
task(2, "C4-L2-2", "while／for 文・上限・時間の測定", '''
def mine_block(block, difficulty, max_attempts):
    """nonce を 0 から増やして PoW の条件を満たす hash を探す。結果の辞書を返す（元のブロックは変更しない）"""
    # TODO: 上限 max_attempts を必ず守る（無限ループにしない）
    raise NotImplementedError("学生実装課題")
''')
task(2, "C4-L2-3", "関数の組み合わせ", '''
def validate_pow_chain(chain, difficulty_rule):
    """validate_chain に加えて、index 1 以降が difficulty_rule の PoW を満たせば True"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
hints(
    "マイニングは「当たりが出るまでくじを引く」のと同じです。ただし引く回数の上限を決め、上限に達したら打ち切りとして結果を返します。検証では、ブロックに書かれた難易度ではなく、外から与えた規則で調べます。",
    "`str.startswith(\"0\" * d)`、`for nonce in range(max_attempts):`、`copy.deepcopy`、`time.perf_counter()`、`chain[1:]`。",
    """
    meets_difficulty：入力を確かめ、先頭が d 個の 0 で始まるかを返す
    mine_block：
        入力を確かめる。候補 ← 深いコピー、候補の difficulty ← d、開始時刻を記録
        nonce を 0 から max_attempts − 1 まで：
            候補の nonce を変えてハッシュを計算し、条件を満たせば hash を入れて成功の結果を返す（回数 = nonce + 1）
        ここまで来たら打ち切りの結果を返す（回数 = max_attempts）
    validate_pow_chain：規則を確かめ、チェーンの検証、index 1 以降の difficulty と条件を調べる
    """)
md(CHECK)
code("""
pow_chain = bcdata.load_json("chain_pow_d2")
zero = "0" * 64
check("difficulty 0 は常に True", meets_difficulty, ("f" * 64, 0), True)
check("先頭 2 個の 0", meets_difficulty, ("00" + "a" * 62, 2), True)
check("先頭 1 個しかない", meets_difficulty, ("0a" + "0" * 62, 2), False)
check_raises("difficulty が範囲外 → ValueError", meets_difficulty, (zero, 65), ValueError)
check_raises("difficulty が True → ValueError", meets_difficulty, (zero, True), ValueError)
check_raises("ハッシュの形でない → ValueError", meets_difficulty, ("00xyz", 1), ValueError)
check("マイニング（difficulty 2）で Tiny データと同じ nonce・hash", lambda: mine_block(dict(pow_chain[1], nonce=0, difficulty=0), 2, 100_000)["block"],
      (), pow_chain[1])
check("試行回数 = nonce + 1、成功", lambda: (lambda r: (r["success"], r["attempts"] == r["nonce"] + 1))(mine_block(chain_valid[1], 1, 10_000)), (), (True, True))
check("上限に達したら打ち切り（attempts = 上限、block は None）",
      lambda: (lambda r: (r["success"], r["attempts"], r["block"]))(mine_block(chain_valid[1], 64, 50)), (), (False, 50, None))
check("同じブロックなら同じ結果（再現性）", lambda: mine_block(chain_valid[2], 2, 100_000)["nonce"] == mine_block(chain_valid[2], 2, 100_000)["nonce"], (), True)
check_raises("max_attempts が 0 → ValueError", mine_block, (chain_valid[1], 1, 0), ValueError)
for name, rules in [("chain_pow_d2", expected["chain_pow_d2"]["validate_pow_chain"]),
                    ("chain_pow_bad_nonce", expected["chain_pow_bad_nonce"]["validate_pow_chain"]),
                    ("chain_pow_low_difficulty", expected["chain_pow_low_difficulty"]["validate_pow_chain"])]:
    for rule, value in rules.items():
        check(f"validate_pow_chain：{name}（規則 {rule}）", validate_pow_chain, (bcdata.load_json(name), int(rule)), value)
check("Level 1 のチェーンは PoW の規則 0 なら True", validate_pow_chain, (chain_valid, 0), True)
""")
md(f"""
{EXPERIMENT} **実験 E**：PoW 付きチェーン（difficulty 2）でブロック 2 の取引を変えると、どうなるか。
`chain_pow_low_difficulty` は、改ざんした後に**難易度を 1 に下げて**計算し直したチェーンです。内部の検証（`validate_chain`）は通りますが、
規則（difficulty 2）で調べると見破れます。
""")
code("""
def pow_tamper_experiment():
    for name in ["chain_pow_d2", "chain_pow_bad_nonce", "chain_pow_low_difficulty"]:
        chain = bcdata.load_json(name)
        print(f"{name:<26} validate_chain={validate_chain(chain)!s:<5}  validate_pow_chain(規則 2)={validate_pow_chain(chain, 2)}")
    changed = copy.deepcopy(bcdata.load_json("chain_pow_d2"))
    changed[2]["transactions"][0]["amount"] = 999
    redone = rehash_from(changed, 2)                       # PoW をやり直さずに計算し直しただけ
    print("後続を計算し直しただけ（PoW をやり直していない）: validate_chain =", validate_chain(redone),
          " validate_pow_chain(規則 2) =", validate_pow_chain(redone, 2))


run_if_implemented(pow_tamper_experiment)
""")
md(f"""
{EXPERIMENT} **難易度と試行回数**（難易度 0〜3、各 5 試行、上限 200,000 回）。試行ごとに、seed で取引の内容を変えたブロックを使います。
""")
code("""
POW_DIFFICULTIES = [0, 1, 2, 3]       # 【実験条件】自動で実行するのは 3 まで
POW_TRIALS = 5                        # 【実験条件】試行回数（seed 0〜4）
POW_MAX_ATTEMPTS = 200_000            # 【実験条件】1 回の上限


def pow_experiment():
    factory = bcbench.random_block_factory(create_genesis_block, create_block)
    rows = bcbench.run_mining_experiment(mine_block, factory, POW_DIFFICULTIES, POW_TRIALS, POW_MAX_ATTEMPTS, seed=0)
    bcbench.print_table(rows, ["difficulty", "trials", "successes", "censored", "total_attempts", "mean_attempts_ok", "sd_attempts_ok",
                               "estimated_expected", "theory_expected", "total_seconds", "hashes_per_sec"])
    bcviz.plot_curves({bcviz.label("実測（推定期待値）", "measured"): ([r["difficulty"] for r in rows], [r["estimated_expected"] for r in rows]),
                       bcviz.label("理論 16^d", "theory 16^d"): ([r["difficulty"] for r in rows], [r["theory_expected"] for r in rows])},
                      xlabel="difficulty", ylabel=bcviz.label("試行回数", "attempts"), title="PoW", logy=True)
    return rows


pow_rows = run_if_implemented(pow_experiment)
""")
md("""
**表の読み方**：`estimated_expected` は「総試行回数 ÷ 成功数」で、打ち切りも含めた期待試行回数の推定値です。
`mean_attempts_ok`（成功した試行だけの平均）は、打ち切りがあると小さめにかたよるので、期待値と同じではありません。
`successes`（成功数）・`censored`（打ち切り数）・`total_attempts`（打ち切りも含めた総試行回数）も記録します。

1 回の試行回数は、成功確率 16⁻ᵈ の**幾何分布**に従うと考えられ、ばらつきがとても大きい（標準偏差は平均と同じくらい）ので、
5 回程度の試行では、標本平均が理論値 16ᵈ から大きくずれることがあります。**試行数を増やすと、標本平均のばらつきは小さくなります**
（標本平均の標準誤差は、試行数の平方根に反比例）。試行数を増やす実験は、`POW_TRIALS` を変えて自分で実行してください
（Run All の時間が増えるので、増やすのは難易度 0〜2 から。難易度 3 は 1 回あたり平均 4,096 回の計算）。

**難易度 4 の追加実験**（自動では実行しません。実行するときは `RUN_DIFFICULTY_4 = True` にします。教員の PC で約 4 秒）
""")
code("""
RUN_DIFFICULTY_4 = False              # 【実験条件】True にすると難易度 4 を 5 試行（上限 1,000,000 回）
if RUN_DIFFICULTY_4:
    factory = run_if_implemented(lambda: bcbench.random_block_factory(create_genesis_block, create_block))
    if factory:
        bcbench.print_table(bcbench.run_mining_experiment(mine_block, factory, [4], 5, 1_000_000, seed=0))
else:
    print("難易度 4 の実験は実行していません（RUN_DIFFICULTY_4 = False）。")
for d in range(0, 9):
    print(f"difficulty {d}: 理論上の期待試行回数 16^{d} = {16 ** d:,}")
""")
md(f"""
{THINK}
- 難易度が 1 上がると試行回数は約何倍になったか。理論（16 倍）と比べ、ずれの理由を試行回数・ばらつきから説明する。
- 1 秒あたりのハッシュ計算回数（`hashes_per_sec`）から、難易度 6・8 のブロック 1 つに平均何秒かかるか見積もる（実行はしない）。
- PoW 付きチェーンでも、十分な計算資源と時間があれば、改ざん後に条件を満たす別のチェーンを作れる。PoW は何を「難しく」しているのか。
- 生成済みの PoW を**検証**するコスト（ハッシュ 1 回）と、**生成**するコスト（平均 16ᵈ 回）の違いを説明する。
""")

# ======================================================================
# 第7章
# ======================================================================
md("""
# 第7章　Merkle Tree と発展課題

**学修目標**：Merkle Root を作り、全件の検証と Merkle Proof による検証の計算量の違いを説明できる。

## 7.1 Merkle Tree

```text
          Root = H(0x01 + H01 + H23)
         /                         \\
   H01 = H(0x01+H0+H1)       H23 = H(0x01+H2+H3)
     /        \\                /        \\
 H0=H(0x00+A) H1=H(0x00+B)  H2=H(0x00+C) H3=H(0x00+D)
```

- 葉のハッシュ：`bcdata.merkle_leaf_hash(item)`、親のハッシュ：`bcdata.merkle_parent_hash(left, right)`（**左右の順番に意味がある**）
- 葉と内部のノードに別の接頭辞（0x00・0x01）を付けるのは、RFC 6962 と同じやり方です（葉と内部ノードの取り違えを防ぐ）

## 7.2 C4-L2-4　Merkle Root `merkle_root(items)`

- **入力**：取引などのリスト。**要素の数は 1, 2, 4, 8, …（2 のべき乗）**。それ以外（0 個を含む）は `ValueError`
- **出力**：Root のハッシュ値（16 進数 64 文字）。1 個なら、その葉のハッシュ値
""")
task(2, "C4-L2-4", "リスト・くり返し・木構造", '''
def merkle_root(items):
    """items（要素の数は 2 のべき乗）の Merkle Root を 16 進数 64 文字で返す"""
    # TODO: 葉のハッシュのリストを作り、隣どうしを親にする操作を 1 つになるまでくり返す
    raise NotImplementedError("学生実装課題")
''')
hints(
    "1 段ずつ上に上がります。今の段のハッシュを 2 つずつ組にして、親のハッシュの新しい段を作ります。段の長さは半分ずつになり、1 つになったら Root です。",
    "`len(items)`、2 のべき乗の判定（`n & (n - 1) == 0`）、`range(0, len(level), 2)`、`while len(level) > 1:`。",
    """
    要素の数が 0、または 2 のべき乗でなければ → ValueError
    段 ← 各要素の葉のハッシュのリスト
    段の長さが 1 より大きい間：
        新しい段 ← (0 と 1 番目の親)、(2 と 3 番目の親)、…
        段 ← 新しい段
    段のただ 1 つの値を返す
    """)
md(CHECK)
code("""
check("4 個の Root（hashlib で別に計算した値）", merkle_root, (["a", "b", "c", "d"],), "89a6845b1b624bffdbf451c5753859210fef34748e1e76646e6300cc07818c2a")
check("1 個は葉のハッシュ", merkle_root, (["a"],), "e443647f05b717a6cd8ce6095b83b61f2272f1a18c0220be64b7fd584f4851be")
check("2 個", merkle_root, (["a", "b"],), "fc692d1c7f1f6ea6759aaabf3050f8adab4d25b65fd9198f05832087fe1c35d2")
check("順番を変えると Root が変わる", lambda: merkle_root(["a", "b", "c", "d"]) != merkle_root(["b", "a", "c", "d"]), (), True)
check_raises("3 個 → ValueError", merkle_root, (["a", "b", "c"],), ValueError)
check_raises("0 個 → ValueError", merkle_root, ([],), ValueError)
""")
md("""
## 7.3 Merkle Tree は何を効率化するか（**必須**の理論比較と考察）

N が 2 のべき乗の完全二分木（高さ log₂N）で、**ハッシュ計算の回数**を数えます（1 回の時間はデータの長さによります）。

| 処理 | ハッシュ計算の回数 | 計算量 | 前提 |
| --- | --- | --- | --- |
| 葉のハッシュ | N | O(N) | — |
| 内部ノードのハッシュ | N − 1 | O(N) | — |
| **Root の構築**（全取引から作り直す場合も同じ） | **2N − 1** | **O(N)** | 全取引が手元にある |
| **包含証明（Merkle Proof）の検証** | **1 + log₂N**（葉 1 回 ＋ 兄弟と組み合わせて log₂N 回） | **O(log N)** | 信頼できる Root と、log₂N 個の兄弟ハッシュ（Proof）がある |
| 1 件の取引の更新（既存の木を保持している場合） | 1 + log₂N（その葉から Root までだけ計算し直す） | O(log N) | 木の全部の段を保持している |
| Proof の生成 | 保持している木から兄弟を読み出すだけなら 0 回。木を保持していなければ、作り直すため 2N − 1 回 | 木の持ち方による | — |

- **効率化されるのは「1 件の取引が含まれているかの確認」**です。全取引を受け取って Root を作り直す（O(N)）代わりに、log₂N 個のハッシュ（Proof）だけで確かめられます（O(log N)）。
- **N が 2 のべき乗でない場合**は、奇数個の段をどう処理するか（最後を複製する・そのまま上に上げる など）の規則で回数が変わるので、2N − 1 をそのまま使えません（選択課題 L3-4）。
- Merkle Root が一致して保証されるのは「Root を作ったときの取引の集まりと**同じ**（変更・追加・削除・順番の入れかえがない）」ことです。
  Proof は「この取引が**信頼できる Root** の木に含まれる」ことを示すだけで、取引の内容が正しいこと（妥当性）や送信者が本人であること（真正性）は示しません。Root そのものが偽物なら意味がありません。
""")
md(f"{TEACHER} 理論値の表（`bcbench.merkle_theory`）。これは**理論値**で、測った時間ではありません（実測は第8章の Benchmark 5）。")
code("""
bcbench.print_table([bcbench.merkle_theory(n) for n in [4, 16, 64, 256, 1024, 1_048_576]],
                    ["n", "height", "leaves", "internal_nodes", "hashes_build", "hashes_verify_proof", "hashes_update", "proof_bytes"])
""")
md(f"""
{THINK}（**必須**）
1. Merkle Root の構築に必要なハッシュ計算の回数は、N が増えるとどう変わるか（表の `hashes_build`）。
2. 全取引から Root を計算し直す方法と、包含証明で 1 件を検証する方法では、計算量がどう違うか（N = 1,048,576 の場合を例に）。
3. なぜ Merkle Tree を使うと、1 件の取引の検証を効率化できるのか（木の高さと Proof の長さの関係から）。
4. Merkle Root が一致すると、何が保証され、何が保証されないか（妥当性・真正性・Root の信頼）。
""")
md("""
## 7.4 選択課題（Level 1・3）

**選択課題は 1 つ以上を選んで取り組みます。取り組まなくても、第8章の必須の実験は実行できます。**
""")
md("""
### C4-L1-9（選択）　取引の探索 `find_transaction(chain, tx_id)`

チェーンを先頭から順に調べ、`tx_id` の取引を見つけたら `(ブロックの位置, 取引のコピー)` を、なければ `None` を返す（線形探索）。
""")
task(1, "C4-L1-9（選択）", "線形探索", '''
def find_transaction(chain, tx_id):
    """tx_id の取引を探し、(ブロックの位置, 取引のコピー) か None を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md("""
### C4-L3-1（選択）　PoW のやり直し `remine_from(chain, position, difficulty, max_attempts)`

位置 `position`（1 以上）から最後まで、`previous_hash` をつなぎ直して `mine_block` でマイニングし直す。
出力は `{"success", "chain", "attempts"}`（`attempts` は合計の試行回数。どこかで打ち切りになったら `success` False・`chain` None）。改ざんに必要な計算量を測るのに使う。

### C4-L3-2・L3-3（選択）　Merkle Proof `merkle_proof(items, index)`・`verify_merkle_proof(item, proof, root)`

- `merkle_proof`：`index` 番目の要素から Root までの兄弟のハッシュを `[(ハッシュ, "left" または "right"), …]`（葉に近い順）で返す（要素の数は 2 のべき乗）
- `verify_merkle_proof`：`item` の葉のハッシュから、proof を使って Root まで計算し、`root` と同じなら True

### C4-L3-4（選択）　奇数個の Merkle Root `merkle_root_any(items)`

要素の数が 2 のべき乗でなくてもよい版。**段の数が奇数のときは、最後のハッシュを複製して**組にする（1 個以上。0 個は `ValueError`）。
この方法では `[a, b, c]` と `[a, b, c, c]` の Root が同じになる。その問題点も考察する。
""")
task(3, "C4-L3-1（選択）", "関数の組み合わせ", '''
def remine_from(chain, position, difficulty, max_attempts):
    """position から最後までつなぎ直してマイニングし直す。{"success", "chain", "attempts"} を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "C4-L3-2（選択）", "木構造・リスト", '''
def merkle_proof(items, index):
    """index 番目の要素の Merkle Proof（[(兄弟のハッシュ, "left"/"right"), ...]）を返す"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "C4-L3-3（選択）", "木構造", '''
def verify_merkle_proof(item, proof, root):
    """item と proof から Root を計算し、root と同じなら True"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
task(3, "C4-L3-4（選択）", "木構造・条件分岐", '''
def merkle_root_any(items):
    """要素の数が 2 のべき乗でなくてもよい Merkle Root（奇数の段は最後を複製する）"""
    # TODO
    raise NotImplementedError("学生実装課題")
''')
md(CHECK + "（選択課題）")
code("""
check("（選択）T00004 はブロック 2 にある", find_transaction, (chain_valid, "T00004"), (2, bcdata.load_json("transactions_tiny")[3]))
check("（選択）ない取引 → None", find_transaction, (chain_valid, "T99999"), None)
check("（選択）difficulty 1 でやり直すと validate_pow_chain(規則 1) を満たす",
      lambda: (lambda r: r["success"] and validate_pow_chain([chain_valid[0]] + r["chain"][1:], 1))(remine_from(chain_valid, 1, 1, 100_000)), (), True)
check("（選択）Merkle Proof を検証できる", lambda: verify_merkle_proof("c", merkle_proof(["a", "b", "c", "d"], 2), merkle_root(["a", "b", "c", "d"])), (), True)
check("（選択）違うデータの Proof は拒否", lambda: verify_merkle_proof("x", merkle_proof(["a", "b", "c", "d"], 2), merkle_root(["a", "b", "c", "d"])), (), False)
check("（選択）Proof の長さは log2(N)", lambda: len(merkle_proof(list(range(16)), 5)), (), 4)
check("（選択）2 のべき乗なら merkle_root と同じ", lambda: merkle_root_any(["a", "b", "c", "d"]) == merkle_root(["a", "b", "c", "d"]), (), True)
check("（選択）[a, b, c] と [a, b, c, c] の Root は同じ（複製の問題点）", lambda: merkle_root_any(["a", "b", "c"]) == merkle_root(["a", "b", "c", "c"]), (), True)
""")
md("""
### そのほかの発展課題（選択。完成コードはありません）

| テーマ | 内容 |
| --- | --- |
| 取引探索の高速化 | 線形探索と、辞書のインデックス（`{tx_id: 位置}`）・ソートと二分探索を比べる。インデックスを作る時間と検索の時間を分ける |
| 分散型台帳 | 複数のノードが台帳のコピーを持つ簡易シミュレーション（通信は行わない） |
| フォークとコンセンサス | 2 つのチェーンができたときの選び方。難易度が違うときは「長さ」ではなく累積の計算量で考える。**単純な最長チェーンの規則がすべてのブロックチェーンの仕様ではない** |
| 取引の妥当性 | `transactions_invalid.json`（ID の重複・負の金額・自分への送金）を見つける。残高・二重使用の簡易モデル。電子署名がなければ送信者は保証できない |
| 台帳の同期 | ノードの停止・遅れ・不一致と再同期の簡易モデル |
| PoW の性能改善 | 不要なシリアライズの削減など。時間を比べる（GPU・実際のマイニング機器は使わない） |
""")

# ======================================================================
# 第8章
# ======================================================================
md("""
# 第8章　Benchmark と研究結果の分析

**測定のルール**：同じデータで比べる／測る前に結果が正しいことを確かめる／`time.perf_counter()` で、複数回測って中央値（`bcbench.timed`）／
データの生成・表示の時間を含めない（含めるときは明記する）／PC・Python のバージョン・測定日を記録する／**実際に測っていない数値を結果として書かない**。

**記号**：B = ブロック数、T = 取引の総数、L = シリアライズした総データ長（バイト）、d = PoW の難易度。
- チェーンの検証は、各ブロックのハッシュを 1 回ずつ計算するので、ブロックの大きさが一定なら**ほぼ B に比例**、大きさが違うなら**L に比例**します。
- PoW の**生成**は平均 16ᵈ 回のハッシュ計算、**検証**は 1 ブロックにつき 1 回です。
""")
md(f"{EXPERIMENT} **Benchmark 1：ブロック数と検証時間**（1 ブロック 4 取引。チェーンを作る時間は含めない）")
code("""
BLOCK_COUNTS = [50, 100, 200, 400]    # 【実験条件】


def make_chain(n_blocks, tx_per_block=4, seed=1):
    chain = [create_genesis_block()]
    groups = bcdata.split_into_blocks(bcdata.generate_transactions(n_blocks * tx_per_block, seed=seed), tx_per_block)
    for i, group in enumerate(groups, start=1):
        chain = append_block(chain, create_block(chain[-1], group, bcdata.block_timestamp(i)))
    return chain


def benchmark_chain_length():
    rows = []
    for b in BLOCK_COUNTS:
        chain = make_chain(b)                                   # 生成は測定に含めない
        ok, seconds = bcbench.timed(validate_chain, chain, repeat=5)
        rows.append({"blocks": b, "valid": ok, "median_sec": seconds, "usec_per_block": seconds / (b + 1) * 1e6})
    bcbench.print_table(rows)


run_if_implemented(benchmark_chain_length)
""")
md(f"""
{EXPERIMENT} **Benchmark 2：ブロックの大きさとハッシュ計算時間**（1 ブロックの取引数を変える。ブロックを作る時間は含めない）

- 測っているのは `calculate_block_hash` 全体の時間です。**シリアライズ（JSON への変換）と SHA-256 の両方**を含み、SHA-256 だけの速さではありません。
- `block_json_bytes` は**ブロック全体（hash を含む）の JSON のバイト数**で、大きさの目安です。実際にハッシュされるバイト数（hash を除いた 6 フィールド）とは少し違います（hash の分、約 80 バイト多い）。
- `usec_per_kb` は「`calculate_block_hash` の時間 ÷ `block_json_bytes`」を 1 KB あたりにした目安です。
""")
code("""
TX_PER_BLOCK = [1, 10, 100, 1000]     # 【実験条件】


def benchmark_block_size():
    rows = []
    genesis = create_genesis_block()
    for k in TX_PER_BLOCK:
        block = create_block(genesis, bcdata.generate_transactions(k, seed=2), bcdata.block_timestamp(1))
        size = len(bcdata.canonical_json(block).encode("utf-8"))      # ブロック全体（hash を含む）の JSON のバイト数（目安）
        _, seconds = bcbench.timed(calculate_block_hash, block, repeat=7)
        rows.append({"tx_per_block": k, "block_json_bytes": size, "median_sec": seconds, "usec_per_kb": seconds / size * 1024 * 1e6})
    bcbench.print_table(rows)


run_if_implemented(benchmark_block_size)
""")
md("""
**Benchmark 3：PoW の難易度と計算コスト**は、第6章の実験（`pow_rows`）を使います。試行回数・時間・成功率・打ち切り・理論値を表にまとめ、ばらつき（`sd_attempts_ok`）も報告します。

**Benchmark 4（選択・教員提供の比較）：取引の探索**。授業の線形探索と、ハッシュ法（`dict`）を比べます。インデックスを作る時間と検索の時間を分けます。
`dict` の検索は平均 O(1) ですが、キーのハッシュ計算にも時間がかかり、最悪の場合（衝突が多い場合）は遅くなることがあります。
""")
code("""
def benchmark_search():
    txs = bcdata.generate_transactions(10_000, seed=3)
    targets = [txs[i]["tx_id"] for i in range(0, 10_000, 100)]          # 同じ 100 個の tx_id を探す
    def linear(lst):
        return [next(t for t in lst if t["tx_id"] == x) for x in targets]
    _, t_linear = bcbench.timed(linear, txs, repeat=3)
    index, t_build = bcbench.timed(lambda: {t["tx_id"]: t for t in txs}, repeat=3)
    _, t_dict = bcbench.timed(lambda: [index[x] for x in targets], repeat=3)
    assert linear(txs) == [index[x] for x in targets]                    # 結果が同じことを先に確かめる
    print(f"取引 10,000 件から 100 件を探す：線形探索 {t_linear * 1000:.3f} ms / 辞書の作成 {t_build * 1000:.3f} ms ＋ 辞書の検索 {t_dict * 1000:.3f} ms")


benchmark_search()
""")
md(f"""
**Benchmark 5（選択）：Merkle Tree**。`merkle_root` の時間を N（2 のべき乗）で測り、選択課題の Proof の検証と比べます（7.2 の理論値と比較）。
""")
code("""
def benchmark_merkle():
    rows = []
    for n in [256, 1024, 4096]:
        items = bcdata.generate_transactions(n, seed=4)
        _, seconds = bcbench.timed(merkle_root, items, repeat=3)
        rows.append({"n": n, "root_sec": seconds, "theory_hashes": bcbench.merkle_theory(n)["hashes_build"]})
    bcbench.print_table(rows)


run_if_implemented(benchmark_merkle)
""")
md(f"""
{THINK}（結果の表を README やレポートに貼り、次を説明する）
- ブロック数を 2 倍にすると検証時間は約何倍になったか。O(B) と比べる。ブロックの大きさを変えたときは何に比例したか。
- PoW の生成と検証のコストの違い。難易度を上げると、改ざんする人と検証する人のそれぞれのコストはどう変わるか。
- 理論値と実測値がずれた点と、その理由（試行回数・ばらつき・打ち切り・PC の状態）。
- この教材のモデル（先頭のゼロの数、1 つの台帳、合意なし）で分かることと、実際のブロックチェーンとの違い。
""")

# ======================================================================
# 第9章
# ======================================================================
md("""
# 第9章　チーム独自開発（必須）

基本課題とは別に、チームで**1 つ以上の研究または機能開発**を行います。

| 候補 | 例 |
| --- | --- |
| 可視化 | ブロックチェーンの可視化ツール、改ざん箇所の可視化 |
| 性能 | PoW の難易度と計算時間、ブロックサイズと検証時間、取引探索の高速化、Merkle Tree による検証の効率化 |
| 分散 | 分散型台帳の簡易シミュレーション、フォークとチェーンの選択、台帳の同期・復旧 |
| 真正性 | 電子署名を使った真正性の検証（外部ライブラリが必要な場合は、必須の環境とは分けて使う） |
| 応用 | 教材用の証明書管理、学修履歴の整合性検証、物流履歴、IoT センサーデータ、ネットワークログの改ざん検出（**すべて合成データで**） |

**企画書と報告に書くこと**：① 解決したい問題 ② RQ または仮説 ③ 実装方法 ④ テスト ⑤ 実験条件 ⑥ 評価指標 ⑦ 結果 ⑧ 考察 ⑨ 限界と今後の課題

> 実際の個人情報・医療情報・学生の成績・秘密鍵などは使いません。
> 「その問題にブロックチェーンは本当に必要か」を、普通のデータベースや「ハッシュ付きのログ」と比べて考察してください。

## 発表で説明すること

1. ハッシュ関数・決定的なシリアライズ・ブロックの仕様（RQ1）
2. チェーンの構築と検証のしくみ（RQ2）
3. 改ざん実験の結果と、ハッシュチェーンで分かること・分からないこと（RQ3）
4. PoW の難易度とコスト（理論値と実測値）（RQ4）
5. Merkle Tree・発展課題・独自開発（RQ5）と、この評価の限界
""")
md("**【教員提供コード】** 最後に、学生実装課題の状況をまとめて確かめます（必須 12 関数 ＋ 選択 5 関数。選択課題は未実装なら [未実装] と表示されます）。")
code("""
bccheck.reset()
check("L1-1 calculate_block_hash", lambda: calculate_block_hash(chain_valid[0]), (), expected["genesis_hash"])
check("L1-2 create_genesis_block", create_genesis_block, (), chain_valid[0])
check("L1-3 create_block", lambda: create_block(chain_valid[0], bcdata.load_json("transactions_tiny")[:3], "2026-04-01T01:00:00Z"), (), chain_valid[1])
check("L1-4 append_block", lambda: len(append_block(chain_valid[:2], chain_valid[2])), (), 3)
check("L1-5 validate_block", validate_block, (chain_valid[3],), True)
check("L1-6 validate_chain", validate_chain, (bcdata.load_json("chain_tampered_amount"),), False)
check("L1-7 find_invalid_blocks", find_invalid_blocks, (bcdata.load_json("chain_tampered_rehash_one"),), [3])
check("L1-8 rehash_from", lambda: validate_chain(rehash_from(bcdata.load_json("chain_tampered_amount"), 2)), (), True)
check("L2-1 meets_difficulty", meets_difficulty, ("000" + "f" * 61, 3), True)
check("L2-2 mine_block", lambda: mine_block(chain_valid[1], 2, 100_000)["block"]["hash"].startswith("00"), (), True)
check("L2-3 validate_pow_chain", validate_pow_chain, (bcdata.load_json("chain_pow_low_difficulty"), 2), False)
check("L2-4 merkle_root", merkle_root, (["a"],), "e443647f05b717a6cd8ce6095b83b61f2272f1a18c0220be64b7fd584f4851be")
check("（選択）L1-9 find_transaction", find_transaction, (chain_valid, "T99999"), None)
check("（選択）L3-1 remine_from", lambda: remine_from(chain_valid, 3, 1, 100_000)["success"], (), True)
check("（選択）L3-2 merkle_proof", lambda: len(merkle_proof(["a", "b"], 0)), (), 1)
check("（選択）L3-3 verify_merkle_proof", lambda: verify_merkle_proof("a", [], merkle_root(["a"])), (), True)
check("（選択）L3-4 merkle_root_any", merkle_root_any, (["a"],), "e443647f05b717a6cd8ce6095b83b61f2272f1a18c0220be64b7fd584f4851be")
bccheck.summary()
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
    parser = argparse.ArgumentParser(description="C-4 統合 Notebook の生成（教員用マスター）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    parser.add_argument("--drop-figures", action="store_true", help="図表（vl- のセル）を含む Notebook を、図表なしで上書きしてよい")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.drop_figures and any(str(c.get("id", "")).startswith("vl-") for c in nbformat.read(output, as_version=4).cells):
        # Visual Learning Edition：このスクリプトは図表を扱わない。--force でも図表が消えないよう、ここで止める
        raise SystemExit(f"{output.name}：図表（vl- のセル）が入っています。再生成は starter リポジトリの直下で\n"
                         "  <python> tools/visual_learning/vlbuild.py --topic-dir c4-blockchain-algorithms --notebook main\n"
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
