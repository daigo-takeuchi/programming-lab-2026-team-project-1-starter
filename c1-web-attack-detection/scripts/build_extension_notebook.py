"""【教員用】C-1 リアルデータ発展演習 Notebook（C1_real_data_extension.ipynb）を生成する

- 基本課題の Notebook（C1_cybersecurity_starter.ipynb）は変更しない。共通関数（第3章 3.7・3.8）は、
  生成時に基本課題の Notebook から**そのまま複製**する（内容を同じにするため）。
- 学生が基本課題で実装した関数は、Notebook の `def` だけを取り出して読み込む（F-1 v1.2 と同じ方式）。
  Notebook 全体は実行しない。これは安全のための仕組み（サンドボックス）ではない。
- 学生用 TODO の参照解答は入れない。この Notebook の新しい課題（R1〜R3）も未実装（NotImplementedError）のまま。
- 生成後に編集・実行された Notebook には上書きしない（--force で強制）。

使い方（c1-web-attack-detection ディレクトリで）:
    .venv/bin/python scripts/build_extension_notebook.py [--output C1_real_data_extension.ipynb] [--force]
"""

import argparse
import hashlib
import json
from pathlib import Path

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_DIR = Path(__file__).resolve().parent.parent
MAIN_NOTEBOOK = PROJECT_DIR / "C1_cybersecurity_starter.ipynb"
OUTPUT = PROJECT_DIR / "C1_real_data_extension.ipynb"
GENERATOR_KEY = "c1_extension_generator"
TEACHER = "【教員提供コード】"
STUDENT_FUNCTIONS = [
    # C-1A
    "count_connections", "summarize_connections_baseline", "detect_high_frequency_sources",
    "summarize_connections_optimized", "count_unique_ports", "detect_port_scan_candidates",
    # C-1C
    "get_url_length", "detect_long_urls", "contains_any_pattern", "detect_suspicious_requests",
    "calculate_risk_score", "detect_by_score",
    # C-1E
    "sum_transfer_bytes", "summarize_transfer_baseline", "detect_large_transfers",
    "summarize_transfer_optimized", "summarize_by_destination",
]

cells = []


def md(text):
    cells.append(new_markdown_cell(text.strip("\n")))


def code(text):
    cells.append(new_code_cell(text.strip("\n")))


def main_cell(marker):
    """基本課題の Notebook から、marker で始まるコードセルの内容を返す（共通関数の複製に使う）"""
    nb = json.loads(MAIN_NOTEBOOK.read_text(encoding="utf-8"))
    found = [("".join(c["source"])) for c in nb["cells"] if c["cell_type"] == "code"
             and "".join(c["source"]).startswith(marker)]
    if len(found) != 1:
        raise SystemExit(f"基本課題の Notebook に「{marker}」のセルが 1 つだけあることを確認できません")
    return found[0]


# ======================================================================
# 0. はじめに
# ======================================================================
md("""
# C-1 リアルデータ発展演習（Level 3・任意）

## ― 実際の通信記録・アクセスログで、自分たちの検出プログラムを試す ―

この Notebook は、基本課題の Notebook（`C1_cybersecurity_starter.ipynb`）とは**別の冊子**です。
**取り組むかどうかは任意**で、基本課題（Level 1・2）の内容と評価は変わりません。

| テーマ | この Notebook のリアルデータ | できること | このデータでは**できない**こと |
| --- | --- | --- | --- |
| C-1A ネットワーク | CTU-13 Scenario 11（大学の実際の通信＋管理された環境で感染させたボット） | 通信回数・閾値による検出と評価（Precision・Recall）、時間窓、検出の遅れ、実行時間（4 章・7 章） | **ポートスキャン**の検出の評価（データにポートスキャンがない。人工データで行う） |
| C-1B 認証 | なし（基本課題の Notebook の Level 3 は、授業で配布された場合のみ Loghub OpenSSH を使う） | — | — |
| C-1C Web | NASA-HTTP（1995 年の実際の Web サーバーのアクセスログ） | アクセス件数の時間変化、URL の判定ルールの適用、実行時間（6 章・7 章） | 攻撃の**正解ラベル**による評価（ラベルがない）、利用者ごとの分析（接続元は配布していない） |
| C-1D システム | なし（基本課題の Notebook の Level 3 は、授業で配布された場合のみ Loghub Linux を使う） | — | — |
| C-1E 情報流出 | CTU-13 Scenario 11（C-1A と同じ通信を送信量の形にしたもの） | 送信量の集計・閾値、実行時間（5 章・7 章） | **情報流出**の検出の評価（情報流出のラベルがない） |
| 共通 | 上のデータ | 新しい課題 R1〜R3（時間窓・スライディングウィンドウ）で、短時間の集中と検出の遅れを調べる（3 章） | — |

自分たちのテーマの節だけに取り組んでかまいません。

### この Notebook の約束

- **すべて保存済みのデータの分析です。** 実際のネットワーク・Web サイトに通信を送ってはいけません。
- 検出結果は「攻撃」ではなく「**調べる必要がある候補**」と表現します。
- `label` 列（答え）は、検出の**入力に使いません**。検出が終わった後の答え合わせだけに使います。
- うまく検出できないことも、大事な研究結果です。「なぜ見つからないのか」を説明できれば十分です。
""")

# ======================================================================
# 1. 準備
# ======================================================================
md("""
## 1. 準備

### 1.1 データフォルダと共通関数

**【教員提供コード】** 上から順に実行してください。共通関数は、基本課題の第3章（3.7・3.8）と同じものです。
""")
code(main_cell("# 【教員提供コード】基本的な import"))
code(f'''
# {TEACHER}データフォルダの場所と、この Notebook で使う標準ライブラリ
import ast
import builtins
import json
import tracemalloc
from collections import Counter, deque
from datetime import datetime, timezone

BASE_DIR = Path.cwd()
for folder in ["c1-cybersecurity-starter", "c1-web-attack-detection"]:
    if not (BASE_DIR / "data").exists() and (BASE_DIR / folder / "data").exists():
        BASE_DIR = BASE_DIR / folder
DATA_DIR = BASE_DIR / "data"
print("データフォルダ:", DATA_DIR, "（OK）" if DATA_DIR.exists() else "（見つかりません）")
''')
code(main_cell("# 【教員提供コード】グラフの日本語表示の設定"))
code(main_cell("# 【教員提供コード】共通関数（データの読み込み・表示・動作確認）"))
code(main_cell("# 【教員提供コード】評価とグラフの共通関数"))

md("""
### 1.2 基本課題で作った関数を読み込む

次のセルは、`C1_cybersecurity_starter.ipynb` の中から、下の一覧にある関数の **`def` の部分だけ**を読み込みます。

- 基本課題の Notebook は**実行も変更もしません**。保存されている内容を読むだけです（先に基本課題の Notebook を保存してください）。
- `raise NotImplementedError` が残っている関数は「未実装」として読み込みません。その関数を使う実験は飛ばします。
- 関数の中で、ここにない名前（自作の補助関数・定数など）を使っているときは、理由を表示して読み込みません。1.3 に必要な定義を貼り付けてください。
- **注意**：これは安全のための仕組み（サンドボックス）ではありません。読み込んだ関数は、呼び出すとこの環境で実行されます。自分たちのチームの Notebook だけを読み込んでください。
- 基本課題の Notebook の名前や場所を変えた場合は、`STUDENT_NOTEBOOK` を書き換えます。
""")
code(f'''
# {TEACHER}学生実装関数の読み込み（def だけを取り出す。Notebook 全体は実行しない）
STUDENT_NOTEBOOK = "C1_cybersecurity_starter.ipynb"
STUDENT_FUNCTIONS = {STUDENT_FUNCTIONS!r}


def load_student_functions(path, names=STUDENT_FUNCTIONS):
    """path の Notebook から、names にある関数の def だけを読み込む。戻り値：(関数の辞書, 状態の辞書)

    注意：これは安全のための仕組み（サンドボックス）ではありません。読み込んだ関数を呼ぶと、その中身がこの環境で実行されます。
    """
    path = Path(path)
    if not path.exists() and (BASE_DIR / path).exists():
        path = BASE_DIR / path
    status = dict.fromkeys(names, "見つからない")
    if not path.exists():
        print(f"[注意] {{path}} がありません。STUDENT_NOTEBOOK を確認するか、1.3 のセルに関数を貼り付けてください。")
        return {{}}, status
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
        cells = [c for c in nb["cells"] if c.get("cell_type") == "code"]
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"[注意] {{path}} を Notebook として読めません（{{type(e).__name__}}）。")
        return {{}}, status
    found, broken = {{}}, []
    for number, cell in enumerate(cells, start=1):
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        # %matplotlib・!pip などの Jupyter の特別な行は Python の文法ではないので、空行にして読む（行番号は変えない）
        src = "\\n".join("" if ln.lstrip().startswith(("%", "!")) else ln for ln in src.splitlines())
        try:
            tree = ast.parse(src)
        except SyntaxError as e:
            broken.append(f"コードのセル {{number}} 個目の {{e.lineno}} 行目（{{e.msg}}）")
            continue
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name in names:
                found[node.name] = node                # 下のセルの定義で上書き（上から実行したときと同じ）
    if broken:
        status.update({{n: "見つからない（文法の誤りがあるセルの中かもしれない）" for n in names}})
    namespace = {{}}
    for name, node in found.items():
        if node.decorator_list:
            status[name] = "読み込まない（デコレーター @... が付いている）"
            continue
        try:                                           # 既定値は数・文字列・None・タプルなどの値だけ（式は実行しない）
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                ast.literal_eval(d)
        except (ValueError, TypeError, SyntaxError):
            status[name] = "読み込まない（引数の既定値に変数・関数の呼び出しがある）"
            continue
        if any(isinstance(n, ast.Raise) and "NotImplementedError" in ast.unparse(n) for n in ast.walk(node)):
            status[name] = "未実装"
            continue
        for a in ast.walk(node):                       # 型注釈は使わない（読み込みのときに評価しない）
            if isinstance(a, ast.arg):
                a.annotation = None
            elif isinstance(a, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a.returns = None
            elif isinstance(a, ast.AnnAssign):
                a.annotation = ast.Constant(None)
        status[name] = "定義あり"
    defined = {{n for n in names if status[n] == "定義あり"}}
    known = set(dir(builtins)) | set(namespace) | defined
    for name in sorted(defined):                       # 関数の中で使う名前が、ここで全部そろうかを確かめる
        node = found[name]
        local = {{a.arg for a in ast.walk(node) if isinstance(a, ast.arg)}}
        local |= {{n.id for n in ast.walk(node) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load)}}
        local |= {{(al.asname or al.name).split(".")[0] for n in ast.walk(node)
                  if isinstance(n, (ast.Import, ast.ImportFrom)) for al in n.names}}
        local |= {{n.name for n in ast.walk(node) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}}
        used = {{n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}}
        missing = sorted(used - local - known)
        if missing:
            others = [m for m in missing if m in names]
            helpers = [m for m in missing if m not in names]
            why = [f"使っている関数 {{', '.join(others)}} が未実装・読み込めない"] if others else []
            why += [f"この Notebook にない名前 {{', '.join(helpers)}}"] if helpers else []
            status[name] = "読み込まない（" + "／".join(why) + "。1.3 に必要な定義を貼り付ける）"
    changed = True
    while changed:                                     # 読み込まない関数を使う関数も読み込まない
        changed = False
        for name in sorted(n for n in names if status[n] == "定義あり"):
            bad = sorted(n.id for n in ast.walk(found[name]) if isinstance(n, ast.Name) and n.id in names
                         and n.id != name and status[n.id] != "定義あり")
            if bad:
                status[name] = f"読み込まない（使っている関数 {{', '.join(bad)}} が読み込めない）"
                changed = True
    for name in sorted(n for n in names if status[n] == "定義あり"):
        exec(compile(ast.Module(body=[found[name]], type_ignores=[]), f"<{{path.name}}:{{name}}>", "exec"), namespace)
        status[name] = "読み込み済み"
    if broken:
        print("[注意] 文法の誤り（SyntaxError）があって読めなかったセル：" + "、".join(broken))
    functions = {{n: namespace[n] for n in names if status[n] == "読み込み済み"}}
    return functions, status


student_functions, student_status = load_student_functions(STUDENT_NOTEBOOK)
globals().update(student_functions)
for name in STUDENT_FUNCTIONS:
    print(f"{{student_status[name]:<10}} {{name}}")
print(f"\\n読み込み済み {{len(student_functions)}} / {{len(STUDENT_FUNCTIONS)}} 関数（自分たちのテーマの関数がそろっていれば十分です）")
''')

md("""
### 1.3 （任意）関数を貼り付ける場合

基本課題の Notebook から読み込めない関数があるときは、下のセルに**自分たちの**関数の定義を貼り付けて実行します。
**参照解答や他のチームのコードを貼り付けないでください。**
""")
code('''
# 【学生が書く場所（任意）】ここに貼り付けた関数は、1.2 で読み込んだ関数より優先されます。
''')
code(f'''
# {TEACHER}使う関数がそろっているかを確かめる関数（足りなければ、その実験は飛ばす）
def is_stub(func):
    """この Notebook の課題のひな形（raise NotImplementedError("学生実装課題") だけ）のままなら True"""
    code_obj = getattr(func, "__code__", None)
    return (code_obj is not None and "NotImplementedError" in code_obj.co_names
            and "学生実装課題" in code_obj.co_consts)


def ready(*names):
    missing = [n for n in names if not callable(globals().get(n)) or is_stub(globals()[n])]
    if missing:
        print(f"[未実装] {{', '.join(missing)}} が使えないため、この実験は飛ばします"
              "（基本課題・この Notebook の課題で実装すると実行できます）。")
        return False
    return True


print("準備ができました。基本課題の【動作確認】が [OK] になった関数を使ってください。")
''')

# ======================================================================
# 2. データの説明
# ======================================================================
md("""
## 2. この Notebook で使うデータ

### 2.1 人工データとリアルデータの違い

| | 基本課題の Mini・Tiny | この Notebook のデータ |
| --- | --- | --- |
| 作り方 | 教材のために作った**人工データ** | 研究者・管理者が**実際に記録して公開したデータ**を、教員が小さく加工 |
| 異常の場所 | 分かっている（`label` で確認できる） | 分からないことが多い（`unknown`）。答えがあっても一部だけ |
| 結果 | きれいに検出できるように作ってある | 誤検出・検出漏れが多くても、おかしくない |

### 2.2 データファイル

| ファイル | 件数 | 元のデータ | 正解ラベル |
| --- | ---: | --- | --- |
| `data/c1a/network_flows_small.csv`（Evaluation Dataset） | 3,301 | CTU-13 Scenario 11（2011 年 8 月 18 日、約 7 分間）。送信元単位で抽出 | `benign` 1,861／`botnet` 836／`unknown` 604 |
| `data/c1a/network_flows_extended.csv`（Evaluation Dataset） | 32,670 | 同じ記録の全時間（約 16 分間）。送信元単位で抽出 | `benign` 2,718／`botnet` 8,164／`unknown` 21,788 |
| `data/c1a/network_flows_window.csv`（Traffic Dataset） | 24,560 | 同じ記録の 15:52:00〜15:55:00 の**全フロー**（間引きなし） | `benign` 1,342／`botnet` 8,143／`unknown` 15,075 |
| `data/c1e/data_transfer_small.csv` | 3,301 | `network_flows_small.csv` と同じ通信を、送信量の形にしたもの | 同上 |
| `data/c1c/web_access_log_small.csv` | 4,808 | NASA-HTTP（1995 年 7 月 13 日 9:30〜9:50、全リクエスト） | すべて `unknown`（ラベルなし） |
| `data/c1c/web_access_log_extended.csv` | 36,221 | 同じ日の 6:00〜10:00（全リクエスト） | すべて `unknown`（ラベルなし） |

### 2.3 CTU-13（C-1A・C-1E）

| 項目 | 内容 |
| --- | --- |
| 正式名称・提供元 | CTU-13 Dataset（Scenario 11）。チェコ工科大学（CTU）の Stratosphere Laboratory |
| どんなデータか | 大学のネットワークの**実際の通信**の記録に、研究者が管理された環境で**ボット（Botnet）に感染させたコンピュータ**の通信を加えたもの。この Scenario では、感染したコンピュータが 1 台の相手に大量の ICMP の通信を送る（DDoS の一種） |
| 1 行の意味 | 1 つの**フロー（Flow）**。同じ相手との一続きの通信をまとめた記録で、パケットそのものではない |
| `label` | `botnet`：感染したコンピュータからの通信／`benign`：提供者が正常と確認したコンピュータの通信／`unknown`：それ以外（**確認されていない**。正常とは限らない） |
| 匿名化 | IP アドレスは `host-00123` のような番号に置き換えています（同じアドレスは同じ番号。番号の大小に意味はない） |
| 行の選び方 | 下の「2 種類のデータ」を見てください |
| ポート | ICMP などポート番号のない通信は、`src_port`・`dst_port` を **`-1`** にしています。`-1` はポート番号ではありません |
| 時刻 | 元のデータに時間帯（タイムゾーン）の記載がないため、タイムゾーンは付けていません |
| 利用条件 | CC BY（出典を書けば利用・再配布できる）。論文：Garcia ほか（2014） |

主な列：`src_ip`・`dst_ip`（匿名化した送信元・宛先）、`protocol`（`TCP`・`UDP`・`ICMP` など）、`packet_count`（パケット数、双方向の合計）、
`byte_count`（バイト数、**双方向の合計**）、`src_bytes`（送信元が送ったバイト数）、`duration`（フローの長さ、秒）、
`ctu_label`（元のラベルの文字列）、`source_line`（元のファイルの行番号）。
`data_transfer_small.csv` の `byte_count` は、元のデータの `SrcBytes`（**送信元が送ったバイト数**）です。

| 項目 | 内容 |
| --- | --- |
| できる分析 | 送信元ごとの通信回数・送信量、時間ごとの件数、答えが分かる送信元（`benign` 5 台・`botnet` 3 台）での評価 |
| できない分析 | ポートスキャン・情報流出の検出の評価（含まれていない）、多くの攻撃の種類での評価（この Scenario は ICMP の DDoS が中心） |
| 解釈の注意 | `botnet` は 3 台、`benign` は 5 台だけです。この結果を「一般的な攻撃の検出性能」と考えてはいけません |

**2 種類のデータ（混ぜて使わないこと）**

| | Evaluation Dataset（`network_flows_small.csv`・`network_flows_extended.csv`） | Traffic Dataset（`network_flows_window.csv`） |
| --- | --- | --- |
| 目的 | 答えが分かる送信元（`benign`・`botnet`）の**比較と評価** | 連続した 3 分間の**通信の様子**（時間の順序、通信量、相手との関係） |
| 行の選び方 | **送信元のコンピュータ単位**で選びました。`benign`・`botnet` の通信をしたコンピュータはすべて残し、`unknown` だけのコンピュータは一部（Small 3.5%、Extended 12%）だけを決まった方法で選んでいます。選んだコンピュータの通信は、時間内のものを**全部**残しています（そのコンピュータの回数・時刻は正しい） | 15:52:00〜15:55:00 の**すべてのフロー**（間引きなし。`unknown` もすべて残す） |
| `unknown` の割合 | Small 18.3%、Extended 66.7%（**元のデータは 89.9%**。抽出によって小さくなっている） | 61.4%（この 3 分間は DDoS が起きていて `botnet` が多い） |
| 匿名 ID | `host-00123` | `node-00123`（`host-` の番号とは**対応しません**） |
| 注意 | 元の通信全体での割合・通信量の分布・相手との関係は表していません | 3 分間だけなので、記録全体を代表するとは限りません |

### 2.4 NASA-HTTP（C-1C）

| 項目 | 内容 |
| --- | --- |
| 正式名称・提供元 | NASA-HTTP。NASA ケネディ宇宙センターの Web サーバーのアクセスログ（Internet Traffic Archive で公開） |
| どんなデータか | **実際に運用されていた Web サーバー**の、すべてのリクエストの記録（1995 年）。**攻撃の正解ラベルはありません** |
| ラベル | `label` はすべて `unknown`。攻撃がなかったことも、すべてが正常なアクセスだったことも、**確認されていません** |
| この日のできごと | 1995 年 7 月 13 日 9:41:55（米国東部夏時間、EDT）に、スペースシャトル STS-70 が打ち上げられました（NASA の公式ページによる）。この日の朝は、**アクセス件数の増加が観測されています**。増加の理由は記録からは確かめられません |
| 接続元 | **配布していません**（下の利用条件に合わせ、利用者ごとの分析ができないようにしています） |
| URL | パスの部分だけです。`?` から後ろ（検索した言葉など）は削除し、削除した行は `query_removed` が `yes` です。個人のページの名前（`/~名前/`）は `/~user/` に置き換えています |
| 時刻 | 元のデータどおり、米国東部夏時間（`-04:00`） |
| 利用条件 | 再配布は自由（"The traces may be freely redistributed."）。ただし提供者は "Please do not however attempt any analysis beyond general traffic patterns."（**一般的な通信の傾向より詳しい分析はしないでください**）と求めています |
| できる分析 | 時間ごとの件数、ステータスコード・URL の種類の割合、URL の判定ルールに当てはまる件数（一般的な傾向として） |
| できない分析 | 攻撃の検出性能の評価（ラベルなし）、利用者ごとの分析、`?` から後ろを使う分析 |
| 偏り | 打ち上げのある特別な日の朝 4 時間だけです。1995 年の Web は、今の Web・API と使われ方が大きく違います |
""")

code(f'''
# {TEACHER}データを読み込む（ファイルがなくても止まらない）
FLOW_INT = ["record_id", "src_port", "dst_port", "packet_count", "byte_count", "src_bytes", "source_line"]


def load_if_exists(relative, int_columns):
    path = DATA_DIR / relative
    if not path.exists():
        print(f"[注意] {{relative}} がありません（この Notebook と同じ場所に data フォルダがあるか確認してください）")
        return []
    records = load_csv(path, int_columns=int_columns)
    print(f"{{relative:38s}} {{len(records):>7,}} 件")
    return records


flows_small = load_if_exists("c1a/network_flows_small.csv", FLOW_INT)
flows_ext = load_if_exists("c1a/network_flows_extended.csv", FLOW_INT)
flows_win = load_if_exists("c1a/network_flows_window.csv", FLOW_INT)
transfer_small = load_if_exists("c1e/data_transfer_small.csv", ["record_id", "byte_count", "source_line"])
web_small = load_if_exists("c1c/web_access_log_small.csv", ["request_id", "source_line", "status"])
web_ext = load_if_exists("c1c/web_access_log_extended.csv", ["request_id", "source_line", "status"])
''')

md("""
### 2.5 基本統計量の確認

**【教員提供コード】** 件数・時間の範囲・ラベル・プロトコル・ステータスコードを確認します（答え合わせ用の `label` も、ここでは数を見るだけです）。
""")
code(f'''
# {TEACHER}基本統計量
def overview(name, records, columns):
    if not records:
        return
    print(f"■ {{name}}：{{len(records):,}} 件、{{records[0]['timestamp']}} 〜 {{records[-1]['timestamp']}}")
    for column in columns:
        counts = Counter(r[column] for r in records)
        print(f"  {{column}}: " + "、".join(f"{{k}} {{v:,}}" for k, v in counts.most_common(6)))


overview("network_flows_small", flows_small, ["label", "protocol"])
overview("network_flows_extended", flows_ext, ["label", "protocol"])
overview("network_flows_window", flows_win, ["label", "protocol"])
overview("web_access_log_small", web_small, ["status", "method", "query_removed"])
overview("web_access_log_extended", web_ext, ["status", "method", "query_removed"])
if flows_small:
    print("\\n例（network_flows_small の最初の 3 件）:")
    show_records(flows_small, limit=3)
if web_small:
    print("\\n例（web_access_log_small の最初の 3 件）:")
    show_records(web_small, limit=3)
''')

# ======================================================================
# 3. 時間窓の課題（R1〜R3）
# ======================================================================
md("""
## 3. 新しい課題：時間窓で数える（R1〜R3、全テーマ共通・任意）

実際のログでは「**いつ**増えたか」が大切です。ここで 3 つの小さな関数を作り、4〜6 章で使います。

| 課題 | 関数 | 内容 |
| --- | --- | --- |
| R1 | `count_per_minute(records)` | 1 分ごとの件数を数える（固定時間窓、Fixed Window） |
| R2 | `max_in_sliding_window(times, window_seconds)` | 「直近 `window_seconds` 秒」の件数の最大値（スライディングウィンドウ） |
| R3 | `first_alert_time(times, window_seconds, threshold)` | 直近の件数が初めて `threshold` 以上になった時刻 |

R2・R3 の `times` は、**小さい順に並んだ**秒の数のリストです（下の `to_seconds` で作ります）。
""")
code(f'''
# {TEACHER}時刻の文字列を秒の数にする（差を計算するためだけに使う）
def to_seconds(timestamp):
    """"2011-08-18T15:47:00.123456" や "1995-07-13T09:30:00-04:00" を秒の数にする。
    タイムゾーンのない時刻は、計算のためだけに UTC とみなす（差は正しく求まる）。"""
    t = datetime.fromisoformat(timestamp)
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return t.timestamp()


print(to_seconds("2011-08-18T15:47:30") - to_seconds("2011-08-18T15:47:00"), "秒")
''')

md("""
### 課題 R1：1 分ごとの件数を数える

**【発展課題：Level 3】**

- 関数名：`count_per_minute(records)`
- 引数：`records`（`timestamp` 列のある辞書のリスト）
- 戻り値：`{"分を表す文字列": 件数, ...}` の辞書。分を表す文字列は、`timestamp` の**先頭 16 文字**（例：`"2011-08-18T15:47"`）
- 例：時刻が `"2011-08-18T15:47:01"`、`"2011-08-18T15:47:59"`、`"2011-08-18T15:48:00"` の 3 件 → `{"2011-08-18T15:47": 2, "2011-08-18T15:48": 1}`

**【ヒント】** 1：文字列の先頭 16 文字は `text[:16]`。 2：基本課題の「辞書で数える」改良版と同じ形です。 3：`counts[key] = counts.get(key, 0) + 1`
""")
code('''
# 【発展課題：Level 3】R1
def count_per_minute(records):
    """1 分ごとの件数を数える（timestamp の先頭 16 文字ごと）。"""
    # TODO: ここに処理を書く
    raise NotImplementedError("学生実装課題")
''')
md("""
### 課題 R2：スライディングウィンドウで最大の件数を求める

**【発展課題：Level 3】**

- 関数名：`max_in_sliding_window(times, window_seconds)`
- 引数：`times`（小さい順に並んだ秒の数のリスト）、`window_seconds`（窓の長さ、秒）
- 戻り値：ある時刻 `t` について「`t - window_seconds` より大きく、`t` 以下」の範囲に入る件数の、**最大値**（整数）。`times` が空なら 0
- 例：`max_in_sliding_window([0, 10, 20, 65, 70, 200], 60)` → `3`（0・10・20 や 20・65・70 など、60 秒の中に最大 3 件）

**【ヒント】** 1：窓の中の時刻を、キュー（Queue）に入れておく。 2：新しい時刻を入れたら、古すぎる時刻を先頭から取り出す（`collections.deque` の `popleft()`、またはリストと位置の番号）。 3：毎回の窓の中の件数の最大値を記録する。全部の組み合わせを調べる二重ループは、件数が多いと遅くなります。
""")
code('''
# 【発展課題：Level 3】R2
def max_in_sliding_window(times, window_seconds):
    """直近 window_seconds 秒の件数の最大値を返す（times は小さい順）。"""
    # TODO: ここに処理を書く
    raise NotImplementedError("学生実装課題")
''')
md("""
### 課題 R3：初めて閾値に達した時刻を求める

**【発展課題：Level 3】**

- 関数名：`first_alert_time(times, window_seconds, threshold)`
- 戻り値：R2 と同じ窓で、窓の中の件数が**初めて `threshold` 以上になった時刻**（`times` の値）。一度もなければ `None`
- 例：`first_alert_time([0, 10, 20, 65, 70, 200], 60, 3)` → `20`（20 の時点で、0・10・20 の 3 件が窓の中にある）

**【ヒント】** R2 とほとんど同じです。最大値を記録する代わりに、条件を満たした時点で `return` します。
""")
code('''
# 【発展課題：Level 3】R3
def first_alert_time(times, window_seconds, threshold):
    """窓の中の件数が初めて threshold 以上になった時刻を返す（なければ None）。"""
    # TODO: ここに処理を書く
    raise NotImplementedError("学生実装課題")
''')
code('''
# 【動作確認】R1〜R3
mini_times = [{"timestamp": "2011-08-18T15:47:01"}, {"timestamp": "2011-08-18T15:47:59"},
              {"timestamp": "2011-08-18T15:48:00"}]
check("R1 count_per_minute", count_per_minute, [mini_times], {"2011-08-18T15:47": 2, "2011-08-18T15:48": 1})
check("R1 count_per_minute（空）", count_per_minute, [[]], {})
check("R2 max_in_sliding_window", max_in_sliding_window, [[0, 10, 20, 65, 70, 200], 60], 3)
check("R2 max_in_sliding_window（ちょうど 60 秒離れた時刻は同じ窓に入らない）", max_in_sliding_window, [[0, 60, 120], 60], 1)
check("R2 max_in_sliding_window（空）", max_in_sliding_window, [[], 60], 0)
check("R3 first_alert_time", first_alert_time, [[0, 10, 20, 65, 70, 200], 60, 3], 20)
check("R3 first_alert_time（窓から古い時刻が外れる）", first_alert_time, [[0, 50, 100, 130, 140], 60, 3], 140)
check("R3 first_alert_time（達しない）", first_alert_time, [[0, 100, 200], 60, 2], None)
''')

# ======================================================================
# 4. C-1A
# ======================================================================
md("""
## 4. C-1A：実際の通信記録で、通信回数・ポートの種類数による検出を試す

### 4.1 答え合わせの単位と答え（教員提供）

基本課題と同じく、評価の単位は「**送信元（`src_ip`）**」です。送信元ごとの答えを、次の決まりで作ります。

- `botnet`：その送信元の通信に `botnet` が 1 件でもある
- `benign`：その送信元の通信が**すべて** `benign`
- `unknown`：それ以外（確認されていない通信を含む）→ **評価から除きます**（正常とも異常とも言えないため）

**注意：** `unknown` を「正常」として数えると、検出した `unknown` がすべて誤検出（FP）になり、結果が不当に悪く見えます。
逆に `unknown` を「異常」として数えるのも誤りです。

| 項目 | この Notebook での決まり |
| --- | --- |
| 評価の単位 | 送信元（コンピュータ）。フロー 1 件ずつではない |
| TP（正しく検出） | 候補になった `botnet` の送信元 |
| FP（誤検出） | 候補になった `benign` の送信元 |
| FN（検出漏れ） | 候補にならなかった `botnet` の送信元 |
| TN | 候補にならなかった `benign` の送信元 |
| `unknown` の送信元 | 評価から除く。候補になった数は「**評価の外の候補**（調べる必要がある候補）」として別に表示する |
| 評価する送信元の数 | Small・Extended とも `benign` 5 台・`botnet` 3 台の **8 台だけ**（1 台違うと Precision・Recall が大きく変わる） |
""")
code(f'''
# {TEACHER}送信元ごとの答え（評価のためだけに使う。検出の入力には使わない）
def source_answers(records, source_column="src_ip"):
    labels = {{}}
    for r in records:
        labels.setdefault(r[source_column], set()).add(r["label"])
    answers = {{}}
    for src, s in labels.items():
        answers[src] = "botnet" if "botnet" in s else ("benign" if s == {{"benign"}} else "unknown")
    return answers


answers_small = source_answers(flows_small)
answers_ext = source_answers(flows_ext)
for name, ans in [("Small", answers_small), ("Extended", answers_ext)]:
    if ans:
        print(f"{{name}}: 送信元 {{len(ans):,}}（" + "、".join(f"{{k}} {{v:,}}" for k, v in Counter(ans.values()).most_common()) + "）")
''')

md("""
### 4.2 通信回数による検出（課題3・4、改良課題A）

**【教員提供コード】** 自分たちの `summarize_connections_optimized`（なければ `summarize_connections_baseline`）と
`detect_high_frequency_sources` を、閾値を変えながら使います。
""")
code(f'''
# {TEACHER}閾値を変えたときの検出結果（評価は benign・botnet の送信元だけ）
def connection_summary(records):
    if callable(globals().get("summarize_connections_optimized")):
        return list(summarize_connections_optimized(records).items())
    return summarize_connections_baseline(records)


def sweep(summary, answers, detect, thresholds, unit):
    known = {{s for s, a in answers.items() if a != "unknown"}}
    actual = {{s for s, a in answers.items() if a == "botnet"}}
    rows = []
    for th in thresholds:
        found = set(detect(summary, th))
        result = evaluate_detection(found & known, actual, known)
        rows.append((th, len(found), len(found - known), result))
        p = "-" if result["Precision"] is None else f"{{result['Precision']:.2f}}"
        r = "-" if result["Recall"] is None else f"{{result['Recall']:.2f}}"
        print(f"閾値 {{th:>8,}}：候補 {{len(found):>4}}（うち unknown {{len(found - known):>3}}）"
              f"　TP {{result['TP']}}  FP {{result['FP']}}  FN {{result['FN']}}  TN {{result['TN']}}"
              f"　Precision {{p}}  Recall {{r}}")
    print(f"評価の単位：{{unit}}（unknown の送信元は評価から除く）")
    return rows


THRESHOLDS_C1A = [20, 50, 100, 200, 500, 1000]
if flows_small and (ready("summarize_connections_optimized") or ready("summarize_connections_baseline", "count_connections")) \\
        and ready("detect_high_frequency_sources"):
    summary_small = connection_summary(flows_small)
    top = sorted(summary_small, key=lambda x: -x[1])[:8]
    print("通信回数が多い送信元（上位 8）:")
    for src, n in top:
        print(f"  {{src}}  {{n:>6,}} 回  答え：{{answers_small[src]}}")
    print()
    rows_c1a = sweep(summary_small, answers_small, detect_high_frequency_sources, THRESHOLDS_C1A, "送信元（Small）")
''')
md("""
**【教員提供コード】閾値を決める区間と、評価する区間を分ける**

上の表は、答えを見ながら閾値を選べてしまいます。次のセルでは、**評価に使わない時間帯**（Extended の 15:47:00 より前）で閾値を決めます。
この時間帯には `botnet` の通信がまだないので、「`benign` の送信元の最大の通信回数（1 秒あたり）を超えたら候補」という規則にします。
同じコンピュータの別の時間帯なので、**独立したコンピュータでの評価ではない**ことに注意してください。
""")
code(f'''
# {TEACHER}閾値の設定用（15:47:00 より前）と評価用（Small：15:47:00〜15:54:15）の区間を分ける
if flows_ext and flows_small and (ready("summarize_connections_optimized") or
                                  ready("summarize_connections_baseline", "count_connections")) \\
        and ready("detect_high_frequency_sources"):
    tune = [r for r in flows_ext if r["timestamp"] < "2011-08-18T15:47:00"]
    answers_tune = source_answers(tune)
    tune_counts = dict(connection_summary(tune))
    tune_seconds = to_seconds(tune[-1]["timestamp"]) - to_seconds(tune[0]["timestamp"])
    eval_seconds = to_seconds("2011-08-18T15:54:15") - to_seconds("2011-08-18T15:47:00")
    benign_max = max(n for s, n in tune_counts.items() if answers_tune[s] == "benign")
    threshold = int(benign_max / tune_seconds * eval_seconds) + 1
    print(f"設定用の区間：{{len(tune):,}} フロー、送信元の答え " + "、".join(f"{{k}} {{v}}" for k, v in Counter(answers_tune.values()).most_common()))
    print(f"benign の最大 {{benign_max}} 回（{{tune_seconds:.0f}} 秒）→ 評価用の区間（{{eval_seconds:.0f}} 秒）に換算した閾値 {{threshold}}")
    sweep(connection_summary(flows_small), answers_small, detect_high_frequency_sources, [threshold], "送信元（Small、評価用の区間）")
''')
md("""
**【考察課題】**

1. 通信回数が多い送信元の中に、`benign`（正常と確認された）のコンピュータはありますか？ それはなぜだと思いますか？
2. `botnet` なのに見つからない送信元はありますか？ その送信元は、どんな通信をしていたでしょうか（`ctu_label` 列を見てみましょう）。
3. 閾値を上げると、誤検出（FP）と検出漏れ（FN）はそれぞれどう変わりますか？
""")

md("""
### 4.3 ポートの種類数による検出（改良課題B）

このデータの `botnet` は、**ポートスキャンをしていません**（ICMP で 1 台の相手に大量に送る通信です）。
この教材には、ポートスキャンの答えが付いた実データはありません（教員が CTU-13 のほかの Scenario も確かめましたが、
提供者のラベルにポートスキャンはありませんでした）。ポートスキャンの検出の評価は、基本課題の人工データで行います。
ICMP にはポート番号がないので、`dst_port` は `-1` です。ポートの種類数による検出で何が見つかるかを確かめましょう。
""")
code(f'''
# {TEACHER}ポートの種類数（改良課題B の関数を使う）
if flows_small and ready("count_unique_ports", "detect_port_scan_candidates"):
    ports_small = count_unique_ports(flows_small)
    print("宛先ポートの種類数が多い送信元（上位 6）:")
    for src, n in sorted(ports_small.items(), key=lambda x: -x[1])[:6]:
        print(f"  {{src}}  {{n:>4}} 種類  答え：{{answers_small[src]}}")
    print("botnet の送信元の種類数:", {{s: ports_small[s] for s, a in answers_small.items() if a == "botnet"}})
    print("候補（10 種類以上）:", detect_port_scan_candidates(ports_small, 10))
    print("ICMP の通信（ポートは -1）:", sum(1 for r in flows_small if r["protocol"] == "ICMP"), "件")
''')
md("""
**【考察課題】** ポートの種類数による方法は、どんな攻撃を見つけるための方法でしたか？ このデータの `botnet` が見つからないのは、方法の失敗でしょうか、データとの組み合わせの問題でしょうか？
もし `dst_port` の `-1` を除かずに、元のデータの ICMP の値（種類を表す番号）をポートとして数えていたら、どうなっていたでしょうか？
""")

md("""
### 4.4 時間の集中と、検出の遅れ（R1〜R3）

DDoS は、ある時刻から急に始まります。**通信回数の合計**ではなく「**直近 60 秒の回数**」で判定すると、どのくらい早く気づけるでしょうか。
検出の遅れ（Detection Delay）は、「いつから数えるか（起点）」で大きく変わります。ここでは 2 つを比べます。

| 起点 | 意味 |
| --- | --- |
| A：最初の `botnet` の通信 | その送信元が感染した後の最初の通信（`ctu_label` を見ると、DNS などの小さな通信） |
| B：最初の攻撃の通信 | DDoS（`ctu_label` に `ICMP` を含む通信）が始まった時刻 |

どちらも答え（`label`・`ctu_label`）を使うので、**評価のためだけ**に使います。
""")
code(f'''
# {TEACHER}1 分ごとの通信の数（R1 を使う）
if flows_ext and ready("count_per_minute"):
    per_minute = count_per_minute(flows_ext)
    per_minute_bot = count_per_minute([r for r in flows_ext if r["label"] == "botnet"])   # 答え（比べるためだけ）
    print("分          全体    （うち botnet）")
    for minute in sorted(per_minute):
        print(f"{{minute[11:]}}  {{per_minute[minute]:>7,}}  （{{per_minute_bot.get(minute, 0):>6,}}）")
    plot_bars([m[11:] for m in sorted(per_minute)], [per_minute[m] for m in sorted(per_minute)],
              jp("1 分ごとのフローの数（Extended）", "Flows per minute (extended)"), jp("フローの数", "flows"))
''')
code(f'''
# {TEACHER}送信元ごとの「直近 60 秒」の最大回数と、初めて閾値に達した時刻（R2・R3 を使う）
WINDOW = 60
ALERT_THRESHOLD = 100   # 教育用の仮の値（実際の基準ではない）
if flows_ext and ready("max_in_sliding_window", "first_alert_time"):
    times_by_src = {{}}
    for r in flows_ext:
        times_by_src.setdefault(r["src_ip"], []).append(to_seconds(r["timestamp"]))
    first_bot, first_attack = {{}}, {{}}
    for r in flows_ext:
        if r["label"] == "botnet" and r["src_ip"] not in first_bot:
            first_bot[r["src_ip"]] = to_seconds(r["timestamp"])
        if r["label"] == "botnet" and "ICMP" in r["ctu_label"] and r["src_ip"] not in first_attack:
            first_attack[r["src_ip"]] = to_seconds(r["timestamp"])
    known = [s for s, a in answers_ext.items() if a != "unknown"]
    print(f"送信元（答えが分かるものだけ）　直近 {{WINDOW}} 秒の最大　アラーム（閾値 {{ALERT_THRESHOLD}}）")
    for src in sorted(known, key=lambda s: answers_ext[s]):
        times = sorted(times_by_src[src])
        peak = max_in_sliding_window(times, WINDOW)
        alert = first_alert_time(times, WINDOW, ALERT_THRESHOLD)
        delay = ""
        if alert is not None and src in first_bot:
            delay = f"　遅れ A {{alert - first_bot[src]:.0f}} 秒"
            if src in first_attack:
                delay += f"／B {{alert - first_attack[src]:.0f}} 秒"
        alert_text = "なし" if alert is None else datetime.fromtimestamp(alert, timezone.utc).strftime("%H:%M:%S")
        print(f"  {{src}}（{{answers_ext[src]:6s}}）  {{peak:>6,}}　{{alert_text}}{{delay}}")
    flagged_unknown = sum(1 for s, a in answers_ext.items() if a == "unknown"
                          and first_alert_time(sorted(times_by_src[s]), WINDOW, ALERT_THRESHOLD) is not None)
    print(f"unknown の送信元でアラームになったもの：{{flagged_unknown}}（答えがないので、調べる必要がある候補）")
''')
md("""
**【考察課題】**

1. 起点 A と起点 B で、遅れはどれだけ違いましたか？ 「検出が遅い」と言うときは、どちらの起点を使うべきでしょうか。
   攻撃（DDoS）をしなかった `botnet` の送信元は、この方法で見つけられましたか？
2. 閾値（`ALERT_THRESHOLD`）や窓の長さ（`WINDOW`）を変えると、遅れと誤検出はどう変わりますか？
3. この Scenario の DDoS は、**2 台**のコンピュータからの通信です。インターネット上の大規模な DDoS とは何が違うでしょうか？
4. アラームになった `benign`・`unknown` の送信元は、`botnet` より先でしたか、後でしたか？
""")

md("""
### 4.5 Traffic Dataset：間引いていない 3 分間の通信

**【教員提供コード】** `network_flows_window.csv` は、15:52:00〜15:55:00 の**すべてのフロー**です（`unknown` も間引いていません）。
同じ「直近 60 秒・閾値 100」の規則を使うと、アラームの数はどう変わるでしょうか。
このデータの番号（`node-00123`）は、Evaluation Dataset の番号（`host-00123`）とは**対応しません**。2 つのデータを混ぜないでください。
""")
code(f'''
# {TEACHER}Traffic Dataset（間引きなし）での 1 分ごとの件数と、直近 60 秒のアラーム（R1・R3 を使う）
if flows_win and ready("count_per_minute", "first_alert_time"):
    print("1 分ごとのフローの数:", {{m[11:]: n for m, n in sorted(count_per_minute(flows_win).items())}})
    answers_win = source_answers(flows_win)
    times_win = {{}}
    for r in flows_win:
        times_win.setdefault(r["src_ip"], []).append(to_seconds(r["timestamp"]))
    alerts_win = {{s: first_alert_time(sorted(t), WINDOW, ALERT_THRESHOLD) for s, t in times_win.items()}}
    flagged = [s for s, a in alerts_win.items() if a is not None]
    print(f"送信元 {{len(answers_win):,}}（" + "、".join(f"{{k}} {{v:,}}" for k, v in Counter(answers_win.values()).most_common()) + "）")
    print("アラームになった送信元:", dict(Counter(answers_win[s] for s in flagged)))
''')
md("""
**【考察課題】** Evaluation Dataset（`unknown` だけの送信元を一部しか残していない）と比べて、`unknown` のアラームの数はどう違いましたか？
実際の運用では、どちらの状況に近いでしょうか。
""")

# ======================================================================
# 5. C-1E
# ======================================================================
md("""
## 5. C-1E：送信量による検出を試す

`data_transfer_small.csv` の `byte_count` は、送信元が送ったバイト数です。
**注意：このデータの `botnet` は「情報流出」ではありません**（DDoS などの通信です）。情報流出の正解はこのデータにはありません。
ここでは「送信量が多い送信元は何者か」を調べ、**送信量が多い ＝ 情報流出 ではない**ことを確かめます。
""")
code(f'''
# {TEACHER}送信量の多い送信元（課題3・4、改良課題A を使う）
if transfer_small and (ready("summarize_transfer_optimized") or ready("summarize_transfer_baseline", "sum_transfer_bytes")) \\
        and ready("detect_large_transfers"):
    if callable(globals().get("summarize_transfer_optimized")):
        transfer_summary = list(summarize_transfer_optimized(transfer_small).items())
    else:
        transfer_summary = summarize_transfer_baseline(transfer_small)
    answers_tr = source_answers(transfer_small, "src_host")
    print("送信量が多い送信元（上位 8）:")
    for host, total in sorted(transfer_summary, key=lambda x: -x[1])[:8]:
        print(f"  {{host}}  {{total:>14,}} バイト  答え：{{answers_tr[host]}}")
    for th in [100_000, 1_000_000, 10_000_000]:
        found = detect_large_transfers(transfer_summary, th)
        print(f"閾値 {{th:>12,}} バイト：候補 {{len(found)}}（" +
              "、".join(f"{{k}} {{v}}" for k, v in Counter(answers_tr[h] for h in found).most_common()) + "）")
if transfer_small and ready("summarize_by_destination"):
    by_dst = summarize_by_destination(transfer_small)
    print("\\n受信量が多い通信先（上位 3）:", sorted(by_dst.items(), key=lambda x: -x[1])[:3])
''')
md("""
**【考察課題】**

1. 送信量が多い送信元は、どんな通信をしていましたか？ `botnet` の通信は、なぜ送信量が多いのでしょうか（1 回ごとの通信は小さいことに注意）。
2. 情報流出を見つけたいとき、送信量の合計のほかに、どんな情報が必要ですか？（通信先、時間帯、いつもとの違い など）
""")

# ======================================================================
# 6. C-1C
# ======================================================================
md("""
## 6. C-1C：実際の Web サーバーのアクセスログを調べる

### 6.1 打ち上げ日の朝に観測されたアクセス件数の増加

このログには攻撃の答えがありません。まず、時間ごとのアクセスの数を見ます（R1 を使う）。
STS-70 の打ち上げは 9:41:55（米国東部夏時間）です。ログの時刻も同じ米国東部夏時間（`-04:00`）です。
""")
code(f'''
# {TEACHER}1 時間ごと・1 分ごとのアクセスの数（R1 を使う）
if web_ext and ready("count_per_minute"):
    web_per_minute = count_per_minute(web_ext)
    per_hour = {{}}
    for minute, n in web_per_minute.items():
        per_hour[minute[:13]] = per_hour.get(minute[:13], 0) + n
    for hour in sorted(per_hour):
        print(f"{{hour[11:13]}} 時台：{{per_hour[hour]:>6,}} 件")
    small_minutes = count_per_minute(web_small) if web_small else {{}}
    if small_minutes:
        print("\\n9:30〜9:50 の 1 分ごと（Small）：最大", max(small_minutes.values()), "件／最小", min(small_minutes.values()), "件")
        plot_bars([m[11:] for m in sorted(small_minutes)], [small_minutes[m] for m in sorted(small_minutes)],
                  jp("1 分ごとのアクセス数（1995-07-13 9:30〜9:50）", "Requests per minute"), jp("件数", "requests"))
''')
md("""
**【考察課題】**

1. 6 時台から 9 時台にかけて、アクセスは何倍になりましたか？ この増加の理由として何が考えられますか？
   答えのラベルはないので、「記録から確かめられること」と「推測」を分けて書きましょう。
2. 9:30〜9:50 の 1 分ごとの件数には、急に少なくなる分があります。理由は記録からは分かりません。どんな可能性が考えられるでしょうか？
3. 「アクセスが急に増えた」ことだけで攻撃と判断すると、どんな問題が起きますか？
""")
md("""
### 6.2 URL の判定ルールを実際のログに使う（課題1〜4、改良課題A）

このログでは、1 件ずつの URL に判定ルールを当てるのは、**全体の傾向を数えるための途中の処理**です。結果は**件数**（規則ごと・時間帯ごと）で見ます。
答えのラベルはないので、**規則に当てはまった件数は、攻撃の件数ではありません**。
（提供者の求め「一般的な通信の傾向より詳しい分析はしない」に合わせています。利用者の情報はデータにありません。）
""")
code(f'''
# {TEACHER}規則に当てはまる件数（自分たちの関数を使う。結果は件数だけを表示する）
PATTERNS = ["'", "<script", "../"]
if web_ext and ready("detect_suspicious_requests"):
    for name, records in [("Small", web_small), ("Extended", web_ext)]:
        found = detect_suspicious_requests(records, 100, PATTERNS)
        print(f"{{name}}：{{len(records):,}} 件のうち、規則に当てはまる件数 {{len(found)}}")
if web_ext and ready("get_url_length", "contains_any_pattern"):
    by_rule = {{"長さ 100 文字より長い": sum(1 for r in web_ext if get_url_length(r["url"]) > 100)}}
    for pattern in PATTERNS:
        by_rule[f"「{{pattern}}」を含む"] = sum(1 for r in web_ext if contains_any_pattern(r["url"], [pattern]))
    print("規則ごとの件数（Extended）:", by_rule)
    per_hour = Counter(r["timestamp"][11:13] for r in web_ext
                       if get_url_length(r["url"]) > 100 or contains_any_pattern(r["url"], PATTERNS))
    print("時間帯ごとの件数（Extended）:", {{f"{{h}} 時台": n for h, n in sorted(per_hour.items())}})
    lengths = [get_url_length(r["url"]) for r in web_ext]
    print("URL の文字数：最大", max(lengths), "／中央値", statistics.median(lengths))
if web_ext and ready("detect_by_score"):
    rules = [("'", 3), ("<script", 3), ("../", 2), ("select", 2), ("union", 2), ("%27", 2), ("%3c", 2)]
    print("スコア 2 以上の件数（Extended）:", len(detect_by_score(web_ext, rules, 2)))
''')
code(f'''
# {TEACHER}URL の種類ごとの割合（時間帯別。一般的な傾向として見る）
def url_kind(url):
    name = url.lower().rsplit("/", 1)[-1]
    if url.endswith("/"):
        return "ディレクトリ"
    extension = name.rsplit(".", 1)[-1] if "." in name else ""
    if extension in ("gif", "jpg", "jpeg", "xbm"):
        return "画像"
    if extension in ("html", "htm"):
        return "HTML"
    return "その他"


if web_ext:
    table = {{}}
    for r in web_ext:
        hour = r["timestamp"][11:13]
        table.setdefault(hour, Counter())[url_kind(r["url"])] += 1
    for hour in sorted(table):
        total = sum(table[hour].values())
        print(f"{{hour}} 時台（{{total:>6,}} 件）：" + "、".join(f"{{k}} {{v / total:.0%}}" for k, v in table[hour].most_common()))
''')
md("""
**【考察課題】**

1. 規則に当てはまった件数は、攻撃の件数と言えるでしょうか？ 答えのラベルがないデータで言えること・言えないことを分けて説明しましょう。
2. 人工データ（Tiny Dataset）でうまくいったルールが、このログではほとんど何も見つけません。なぜでしょうか？
   このログが記録された 1995 年の Web と、今の Web・API の違いも考えてみましょう。
3. `?` から後ろを削除したことで、見つけられなくなった攻撃はあるでしょうか？（このデータの限界）
""")

md("""
### 6.3 正常な急増と DDoS を比べるときの注意

NASA で観測された増加（ラベルなし）と、CTU-13 の DDoS（`botnet`）を比べたくなるかもしれません。
ただし、2 つは**記録した年・場所・方法・単位（リクエストとフロー）がまったく違う**データです。
2 つを混ぜて「正常」と「攻撃」を見分ける規則を作ると、攻撃の特徴ではなく「**データの違い**」を見分けてしまいます。
比べるときは、それぞれのデータの中での変化（いつもの何倍か）を比べるようにしましょう。
""")
code(f'''
# {TEACHER}それぞれのデータの中で「いちばん多い 1 分」は「中央値の 1 分」の何倍か（R1 を使う）
if flows_ext and web_ext and ready("count_per_minute"):
    for name, records in [("CTU-13（フロー）", flows_ext), ("NASA（リクエスト）", web_ext)]:
        values = sorted(count_per_minute(records).values())
        print(f"{{name}}：最大 {{values[-1]:,}}／中央値 {{statistics.median(values):,.0f}}"
              f"（{{values[-1] / statistics.median(values):.1f}} 倍）")
''')

# ======================================================================
# 7. 計算性能
# ======================================================================
md("""
## 7. データの規模と実行時間

基本課題では、人工の Benchmark Dataset で基本版と改良版を比べました。ここでは**実際のデータ**の先頭から N 件を使います。
（基本版は送信元の種類が多いと遅くなります。2 秒を超えたら、それより大きい N は試しません。）
""")
code(f'''
# {TEACHER}C-1A：通信回数の集計（基本版と改良版）
if flows_ext and ready("summarize_connections_baseline", "summarize_connections_optimized"):
    speed_c1a = compare_speed(summarize_connections_baseline, summarize_connections_optimized,
                              lambda n: (flows_ext[:n],), [1_000, 4_000, 16_000, len(flows_ext)],
                              same=lambda base, improved: dict(base) == improved, repeat=1)
    plot_speed(speed_c1a, jp("C-1A：実データでの実行時間", "C-1A: time on real data"))
''')
code(f'''
# {TEACHER}C-1E：送信量の集計（基本版と改良版。Extended から送信量の形の記録を作る）
transfer_ext = [{{"record_id": r["record_id"], "timestamp": r["timestamp"], "src_host": r["src_ip"],
                 "dst_host": r["dst_ip"], "byte_count": r["src_bytes"]}} for r in flows_ext]
if transfer_ext and ready("summarize_transfer_baseline", "summarize_transfer_optimized"):
    speed_c1e = compare_speed(summarize_transfer_baseline, summarize_transfer_optimized,
                              lambda n: (transfer_ext[:n],), [1_000, 4_000, 16_000, len(transfer_ext)],
                              same=lambda base, improved: dict(base) == improved, repeat=1)
    plot_speed(speed_c1e, jp("C-1E：実データでの実行時間", "C-1E: time on real data"))
''')
code(f'''
# {TEACHER}C-1C：URL の判定（1 件ずつ調べるので、件数に比例して時間が増える）と、データの読み込みに使うメモリ
if web_ext and ready("detect_suspicious_requests"):
    for records in (web_small, web_ext):
        seconds = measure_time(detect_suspicious_requests, (records, 100, PATTERNS), repeat=3)
        print(f"{{len(records):>7,}} 件：{{seconds:.4f}} 秒")
for relative, ints in [("c1a/network_flows_extended.csv", FLOW_INT),
                       ("c1c/web_access_log_extended.csv", ["request_id", "source_line", "status"])]:
    if (DATA_DIR / relative).exists():
        tracemalloc.start()
        load_csv(DATA_DIR / relative, int_columns=ints)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print(f"{{relative}}：ファイル {{(DATA_DIR / relative).stat().st_size / 1e6:.1f}} MB、読み込みのメモリの最大 {{peak / 1e6:.1f}} MB")
''')
md("""
**計り方の注意：** 時間にはデータの読み込みを含みません（読み込んだ後のリストを使います）。基本版と改良版には同じ入力を渡し、
出力が同じであることを `compare_speed` が確かめています。とても短い時間（改良版）は測るたびに変わるので、
「何倍速いか」は測るたびに大きく変わります。倍率の細かい数字より、**N を増やしたときの増え方**（基本版は送信元の種類の数 U に対して N × U、改良版は N に比例）を見ましょう。

**【考察課題】** 人工の Benchmark Dataset と比べて、基本版の遅さは同じでしたか？ 基本版の時間は「件数」だけでなく「**送信元の種類の数**」にも関係します。実際のデータでは送信元の種類はどのくらいありましたか？
""")

# ======================================================================
# 8. 評価の注意・限界・研究課題・出典
# ======================================================================
md("""
## 8. 評価の注意（データリーク）

| 注意すること | この Notebook での扱い |
| --- | --- |
| `label`・`ctu_label` を検出の入力に使わない | 答え合わせだけに使っています。`ctu_label` には `Botnet` などの答えの文字が入っています |
| `unknown` を正常（または異常）とみなさない | 評価から除いています（4.1） |
| 送信元の番号（`host-00123`）で判定しない | 番号は匿名化のためのもので、意味はありません。「この番号は botnet」と覚えて判定すると、別のデータでは使えません |
| 閾値を、答えを見ながら細かく調整しない | 答えに合わせた閾値は、同じデータではよく見えても、新しいデータではうまくいかないことがあります。閾値を決める時間帯と、評価する時間帯を分けます（4.2） |
| 違うデータを混ぜない | 6.3 を見てください。CTU-13 の Evaluation Dataset と Traffic Dataset も混ぜません（4.5） |
| 少ない数で一般化しない | 評価できる送信元は 8 台だけです。結果を「攻撃一般の検出性能」と考えない |
| Accuracy（正解率）だけで評価しない | 正常が多いデータでは、何も検出しなくても Accuracy が高くなります。Precision・Recall・誤検出の数を見ます |

## 9. データの限界

- **CTU-13**：記録は 2011 年の大学のネットワークの約 16 分間です。`botnet` は実験のために感染させた 3 台で、攻撃はおもに ICMP による DDoS です。
  ポートスキャン・情報流出は含まれていません。`unknown` の通信は確認されていないだけで、正常とは限りません。
  Evaluation Dataset は `unknown` だけの送信元を一部しか選んでいないので、**元のデータ（89.9%）より `unknown` が少ない**です。
  Traffic Dataset は 3 分間だけです。（`benign` の送信元も 5 台だけで、少ない数での評価です。）
- **NASA-HTTP**：1995 年の Web サーバーの記録で、攻撃の答えはありません。URL の `?` から後ろと、接続元は配布していません。
  今の Web サイト・API とは、使われ方が大きく違います。
- どちらも、人工データより結果が悪く見えることがありますが、それは**実際のデータの難しさ**を表しています。

## 10. 追加の研究課題（例）

1. 4.2 とは別の分け方（例：Extended の 15:47〜15:51 で閾値を決め、15:51 以降で評価する）を試し、結果がどれだけ変わるかを比べる。
2. 「直近 60 秒の回数」と「通信先（`dst_ip`）ごとの送信元の種類数」を組み合わせて、DDoS の候補を探す。
3. NASA のログで、ステータスコード（200・304・404 など）や URL の種類（画像・HTML など）の割合が、時間とともにどう変わるかを調べる（一般的な傾向として）。
4. 1 分ごとの件数の「いつもの値」（移動平均）を求め、その何倍かを閾値にする（動的閾値）。
5. Small と Extended で、同じ方法の結果（候補の数、実行時間）がどう変わるかを比べる。

## 11. 出典の書き方

- CTU-13：Sebastian Garcia, Martin Grill, Jan Stiborek, Alejandro Zunino. "An empirical comparison of botnet detection methods." Computers and Security 45 (2014) 100–123.
  データ：Stratosphere Laboratory, CTU-13 Dataset（https://www.stratosphereips.org/datasets-ctu13 ）、CC BY。**教員が加工（匿名化・抽出）したもの**です。
- NASA-HTTP：Internet Traffic Archive, NASA-HTTP（https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html ）。
  ログの収集：Jim Dumoulin（Kennedy Space Center）、提供：Martin Arlitt・Carey Williamson（University of Saskatchewan）。**教員が加工（接続元の削除・クエリの削除・抽出）したもの**です。
- STS-70 の打ち上げ時刻：NASA, STS-70（https://www.nasa.gov/mission/sts-70/ ）。

詳しくは `REAL_DATA_ADDON.md` と `data/real_data_manifest.json` を見てください。
""")


# ======================================================================
# 書き出し
# ======================================================================
def _vlembed():
    """v1.3（Phase 1.6b）：図表を挿入する教員用ツール tools/visual_learning/vlembed.py を読み込む"""
    import sys as _s
    path = str(PROJECT_DIR.parent / "tools" / "visual_learning")
    if path not in _s.path:
        _s.path.insert(0, path)
    import vlembed
    return vlembed


def embed_figures(output, notebook_key):
    """v1.3（Phase 1.6b、教員承認 B-4）：図表入りの版を正本にする。

    生成した Notebook に、figure_manifest.json の図表（Base64 の画像・表）を vlembed で挿入して書き直す。
    図表なしの版はリポジトリに残さない（同じ版を 2 つ管理しない）。図表の PNG は manifest の SHA-256 で確かめる。
    """
    if not (PROJECT_DIR / "figure_manifest.json").exists():
        return 0
    vlembed = _vlembed()
    nb = json.loads(Path(output).read_text(encoding="utf-8"))
    new = vlembed.embed(nb, vlembed.load_manifest(PROJECT_DIR), PROJECT_DIR, notebook_key)
    Path(output).write_text(vlembed.dump_nb(new), encoding="utf-8")
    return sum(vlembed.is_vl_cell(c) for c in new["cells"])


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
    # 図表セル（vlembed が挿入する vl- セル）は生成スクリプトの外で足すので、指紋の比較から除く（Phase 1.6b）
    if source_fingerprint([c for c in existing.cells if not _vlembed().is_vl_cell(c)]) != stored:
        return "生成した後にセルの内容が編集されています"
    return None


def build():
    nb = new_notebook(cells=cells)
    for i, cell in enumerate(nb.cells, start=1):
        cell.id = f"c1ext-{i:03d}"
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    nb.metadata[GENERATOR_KEY] = {
        "note": "scripts/build_extension_notebook.py で生成。再生成時に、生成後の編集を検出するための指紋。",
        "source_fingerprint": source_fingerprint(nb.cells),
    }
    nbformat.validate(nb)
    return nb


def main():
    parser = argparse.ArgumentParser(description="C-1 リアルデータ発展演習 Notebook の生成（教員用）")
    parser.add_argument("--output", default=str(OUTPUT))
    parser.add_argument("--force", action="store_true", help="編集・実行された Notebook でも上書きする")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.force:
        problem = overwrite_problem(output)
        if problem:
            raise SystemExit(f"{output.name}：{problem}。上書きしません（--output で別の場所に出力するか --force）。")
    nb = build()
    nbformat.write(nb, output)
    n_figures = embed_figures(output, "ext")
    print(f"図表: {n_figures} 個を挿入（figure_manifest.json・vlembed。図表入りの版が正本）")
    print(f"作成: {output.name}（Markdown {sum(c.cell_type == 'markdown' for c in cells)}、"
          f"コード {sum(c.cell_type == 'code' for c in cells)}）")


if __name__ == "__main__":
    main()
