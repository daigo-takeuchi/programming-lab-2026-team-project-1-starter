"""F-1 リアルデータ発展演習 Notebook（F1_real_data_extension.ipynb）の生成（教員用マスター）

- 既存の F1_life_planning_starter.ipynb とは**別のファイル**。学生が編集している既存の Notebook を上書きしない。
- 学生が実装した関数は、学生自身の F1_life_planning_starter.ipynb から ast で `def` だけを取り出して使う
  （Notebook 全体は実行しない。同じアルゴリズムを二重に実装させない）。参照解答は含めない。
- 発展演習（Level 3、任意）。実データの読み込み・変換・実験の枠組みは教員提供コード。考察は学生が書く。
- 生成は決定的（セル ID を連番で固定）。生成後に編集・実行された Notebook は、--force なしでは上書きしない。

使い方（f1-career-income-optimization ディレクトリで）:
    python scripts/build_extension_notebook.py [--output F1_real_data_extension.ipynb] [--force]
必要なライブラリ: nbformat（教員の開発環境のみ）
"""

import argparse
import hashlib
import json
import textwrap
from pathlib import Path

import nbformat

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "visual_learning"))
from vl_notebook_cells import FONT_CELL, TABLE_HELPERS  # noqa: E402  Phase 1.5：表示の共通セルの正本（教員用、配布しない）
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT = PROJECT_DIR / "F1_real_data_extension.ipynb"
GENERATOR_KEY = "f1_extension_generator"
THINK = "**【考察課題】**"
TEACHER = "【教員提供コード】"

STUDENT_FUNCTIONS = [
    "calculate_working_years", "salary_at_age", "lifetime_income", "summarize_careers", "filter_careers",
    "rank_careers", "find_payback_age",
    "household_income", "household_expense", "annual_balance", "free_hours", "generate_work_pairs",
    "find_feasible_plans", "rank_plans",
    "annual_rent", "cumulative_rent", "ownership_cost", "find_candidates", "sort_by_price", "count_affordable",
    "affordable_ids_binary",
    "annual_balance_of", "transfer", "update_assets", "simulate_transfer", "generate_transfer_scenarios",
    "count_shortage_years", "find_feasible_transfers",
]

cells = []


def md(text):
    cells.append(new_markdown_cell(textwrap.dedent(text).strip()))


def code(text):
    cells.append(new_code_cell(textwrap.dedent(text).strip()))


# ======================================================================
# 0. はじめに
# ======================================================================
md("""
# F-1 リアルデータ発展演習（Level 3・任意）

この Notebook は、**自分たちで実装したアルゴリズム**（`F1_life_planning_starter.ipynb` の学生実装課題）を、
政府・公的機関の公開データに当てはめて、比較・感度分析・考察を行うための**別冊**です。

- 基本課題（Level 1・2）とは独立しています。この Notebook を使わなくても、基本課題の評価には影響しません。
- 既存の `F1_life_planning_starter.ipynb` は**変更しません**。そこに書いた関数の `def` だけを読み込んで使います（同じ関数を二度書く必要はありません）。
- データの読み込み・単位の変換・実験の枠組みは【教員提供コード】です。**結果の解釈・モデルの改善・考察はチームで行います。**
- 完成した解答（参照実装）は含まれていません。関数が未実装のときは、その実験を飛ばしてメッセージを表示します。

| 節 | ルート | 使う実データ | 使う自分たちの関数 |
| --- | --- | --- | --- |
| 1 | 共通 | ― | 学生実装関数の読み込みと簡単な確認 |
| 2 | F-1A | 賃金構造基本統計調査（2025） | `summarize_careers`、`find_payback_age` |
| 3 | F-1B | 家計調査（2025）、社会生活基本調査（2021） | `generate_work_pairs`、`find_feasible_plans`、`rank_plans`、`annual_balance`、`free_hours` |
| 4 | F-1C | 地価公示（2025）、不動産取引価格（2025年第3〜4四半期、1都3県）、不動産価格指数、住宅・土地統計調査（2023） | `sort_by_price`、`count_affordable`、`affordable_ids_binary`、`cumulative_rent`、`ownership_cost` |
| 5 | F-1D | 全国家計構造調査（2024）、子供の学習費調査（2023） | `generate_transfer_scenarios`、`find_feasible_transfers` |
| 6 | 共通 | ― | データとモデルの限界、出典の書き方 |

**研究の進め方**：① 実データを読む → ② モデルの入力に変換する（仮定を書く） → ③ 自分たちのアルゴリズムで計算する →
④ 結果がおかしい・解がないときは、**データの意味**と**モデルの仮定**を見直す → ⑤ モデルを改訂して比べる → ⑥ 限界を書く。
「実行可能な解がない」という結果も、モデルの限界を示す大切な研究結果です。
""")

# ======================================================================
# 1. 準備
# ======================================================================
md("""
## 1. 準備

### 1.1 共通の設定とデータの読み込み
""")
code('''
# 【教員提供コード】共通の設定（標準ライブラリだけで動く。グラフは matplotlib がある場合だけ）
import ast
import builtins
import csv
import json
import math
import random
import statistics
import time
from pathlib import Path

DATA = Path("data")
HOURS_PER_WEEK = 168        # 1 人が 1 週間に使える時間（基本課題と同じ）
BASIC_HOURS = 77            # 基本生活時間（基本課題と同じ仮定値。変えて試してよい）
CARE_SPLITS = [(30, 0), (20, 10), (15, 15), (10, 20), (0, 30), (10, 10)]   # 基本課題の分担の候補（変えない）

try:
    import matplotlib
    import matplotlib.pyplot as plt
    HAS_PLT = True
except ImportError:
    HAS_PLT = False
    print("matplotlib がないため、グラフは表示しません（計算はすべて実行できます）。")
HAS_MATPLOTLIB = HAS_PLT
''' + FONT_CELL + '''


def jp(japanese, english):
    """日本語フォントがあれば日本語、なければ英語のラベルを返す（日本語フォントがない環境では、以前と同じ英語の表示）"""
    return japanese if JAPANESE_FONT else english


def load_csv(path, int_columns=(), float_columns=()):
    """CSV を辞書のリストで読み込む。数値の列の空欄は None（0 ではない）。ファイルがなければ空のリスト。"""
    path = Path(path)
    if not path.exists():
        print(f"[注意] ファイルが見つかりません: {path}")
        return []
    with open(path, encoding="utf-8", newline="") as f:
        records = list(csv.DictReader(f))
    for r in records:
        for c in int_columns:
            r[c] = int(r[c]) if r[c] != "" else None
        for c in float_columns:
            r[c] = float(r[c]) if r[c] != "" else None
    return records


def describe(values, label="", unit=""):
    """基礎統計量（件数・最小・中央値・平均・最大）。None は除いて数え、除いた数も表示する。"""
    vals = [v for v in values if v is not None]
    missing = len(values) - len(vals)
    if not vals:
        print(f"{label}: 値がありません（空欄 {missing}）")
        return None
    print(f"{label}: 件数 {len(vals)}（空欄 {missing}）  最小 {min(vals):,.1f}  中央値 {statistics.median(vals):,.1f}  "
          f"平均 {statistics.mean(vals):,.1f}  最大 {max(vals):,.1f} {unit}")
    return {"n": len(vals), "min": min(vals), "median": statistics.median(vals), "mean": statistics.mean(vals),
            "max": max(vals)}


TIME_COLS = ["sleep", "personal_care", "meals", "commuting", "work", "schoolwork", "housework", "caring_nursing",
             "childcare", "shopping", "primary_activities", "secondary_activities", "tertiary_activities"]
salary_small = load_csv(DATA / "f1a/salary_by_age_small.csv", ["age_min", "age_max", "survey_year"],
                        ["mean_age", "monthly_cash_earnings", "monthly_scheduled_earnings", "annual_special_earnings",
                         "workers_10"])
expense_small = load_csv(DATA / "f1b/household_expenses_small.csv", ["survey_year"], ["value"])
time_use_small = load_csv(DATA / "f1b/time_use_small.csv", ["is_regrouped", "survey_year"] + TIME_COLS,
                          ["population_thousand", "sample_size"])
land_small = load_csv(DATA / "f1c/land_price_points_small.csv",
                      ["survey_year", "price_per_m2", "selection_status", "land_area_m2", "station_distance_m",
                       "building_coverage_pct", "floor_area_ratio_pct", "price_per_m2_2020", "price_per_m2_2015"],
                      ["change_rate_pct"])
price_index_small = load_csv(DATA / "f1c/housing_price_index_small.csv",
                             ["residential_total_samples", "residential_land_samples", "detached_house_samples",
                              "condominium_samples"],
                             ["residential_total", "residential_land", "detached_house", "condominium"])
rent_small = load_csv(DATA / "f1c/rent_by_floor_area_small.csv",
                      ["rental_units", "rent_unknown_units", "avg_rent_yen_incl_zero", "avg_rent_yen_excl_zero",
                       "floor_area_min_m2", "floor_area_max_m2", "survey_year"])
TX_INT = ["trade_year", "trade_quarter", "building_year", "land_area_is_censored", "duplicate_count", "price_outlier",
          "price_per_floor_m2_yen", "station_minutes"]
TX_FLOAT = ["price", "floor_area", "land_area"]
transactions = load_csv(DATA / "f1c/housing_prices_small.csv", TX_INT, TX_FLOAT)          # 不動産取引価格 Real-Small
transactions_ext = load_csv(DATA / "f1c/housing_prices_extended.csv", TX_INT, TX_FLOAT)   # Real-Extended（性能の比較用）
assets_small = load_csv(DATA / "f1d/household_assets_small.csv", ["survey_year"],
                        ["head_mean_age", "household_size", "financial_assets", "financial_liabilities",
                         "housing_land_assets"])
learning_small = load_csv(DATA / "f1d/learning_cost_small.csv", [],
                          ["total_cost", "school_education_cost", "school_lunch_cost", "out_of_school_cost"])
for name, rows in [("賃金", salary_small), ("家計支出", expense_small), ("生活時間", time_use_small),
                   ("地価公示", land_small), ("価格指数", price_index_small), ("家賃", rent_small),
                   ("取引価格", transactions), ("取引価格（拡張）", transactions_ext), ("資産", assets_small),
                   ("学習費", learning_small)]:
    print(f"{name:<8} {len(rows):>5} 行")
''')

md(f"""
### 1.2 自分たちが実装した関数を読み込む

基本課題の Notebook（`F1_life_planning_starter.ipynb`）から、学生実装課題の関数の **`def` の部分だけ**を読み込みます。

- Notebook 全体は実行しません（データの読み込みや出力のセルは実行されない）。読み込むのは下の一覧にある 28 個の関数の定義だけです。
- 同じ名前の関数が複数のセルにあるときは、**下にあるセルの定義**を使います（Notebook を上から実行したときと同じ）。
- 関数の中で `raise NotImplementedError` が残っているものは「未実装」として読み込みません。その関数を使う実験は飛ばします。
- 関数の中で、この Notebook にない名前（自作の補助関数・定数・`import` したモジュールなど）や、読み込めない関数を使っているときは、理由を表示して読み込みません。必要な定義を 1.3 のセルに貼り付けてください。
- 文法の誤り（SyntaxError）があるセルは読めません。どのセルの何行目かを表示します。
- **注意**：これは安全のための仕組み（サンドボックス）ではありません。読み込んだ関数は、呼び出すとこの環境で実行されます。自分たちのチームの Notebook だけを読み込んでください。
- 基本課題の Notebook の名前や場所を変えた場合は、`STUDENT_NOTEBOOK` を書き換えます。
- 別の方法：基本課題の Notebook を使わず、1.3 のセルに自分たちの関数を貼り付けてもかまいません（そちらが優先されます）。
""")
code(f'''
# {TEACHER}学生実装関数の読み込み（def だけを取り出す。Notebook 全体は実行しない）
STUDENT_NOTEBOOK = "F1_life_planning_starter.ipynb"
STUDENT_FUNCTIONS = {STUDENT_FUNCTIONS!r}


def load_student_functions(path, names=STUDENT_FUNCTIONS):
    """path の Notebook から、names にある関数の def だけを読み込む。戻り値：(関数の辞書, 状態の辞書)

    注意：これは安全のための仕組み（サンドボックス）ではありません。読み込んだ関数を呼ぶと、その中身がこの環境で実行されます。
    自分たちのチームの Notebook だけを読み込んでください。
    """
    path = Path(path)
    status = dict.fromkeys(names, "見つからない")
    if not path.exists():
        print(f"[注意] {{path}} がありません。STUDENT_NOTEBOOK を確認するか、1.3 のセルに関数を貼り付けてください。")
        return {{}}, status
    try:
        nb = json.loads(path.read_text(encoding="utf-8"))
        cells = [c for c in nb["cells"] if c.get("cell_type") == "code"]
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"[注意] {{path}} を Notebook として読めません（{{type(e).__name__}}）。Jupyter で開けるか確かめてください。")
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
    namespace = {{"HOURS_PER_WEEK": HOURS_PER_WEEK, "math": math}}    # 基本課題の Notebook と同じ共通の定数・モジュール
    for name, node in found.items():
        if node.decorator_list:
            status[name] = "読み込まない（デコレーター @... が付いている）"
            continue
        try:                                           # 既定値は数・文字列・None・タプルなどの値だけ（式は実行しない）
            for d in node.args.defaults + [d for d in node.args.kw_defaults if d is not None]:
                ast.literal_eval(d)
        except (ValueError, TypeError, SyntaxError):
            status[name] = "読み込まない（引数の既定値に変数・関数の呼び出しがある。数・文字列・None にする）"
            continue
        if any(isinstance(n, ast.Raise) and "NotImplementedError" in ast.unparse(n) for n in ast.walk(node)):
            status[name] = "未実装"
            continue
        for a in ast.walk(node):                       # 型注釈は使わない（読み込みのときに評価せず、名前の確認にも含めない）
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
            why += [f"この Notebook にない名前 {{', '.join(helpers)}}（自作の補助関数・定数・import）"] if helpers else []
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
        node = found[name]
        exec(compile(ast.Module(body=[node], type_ignores=[]), f"<{{path.name}}:{{name}}>", "exec"), namespace)
        status[name] = "読み込み済み"
    if broken:
        print("[注意] 文法の誤り（SyntaxError）があって読めなかったセル：" + "、".join(broken))
        print("       基本課題の Notebook でそのセルを直して保存してから、このセルをもう一度実行してください。")
    functions = {{n: namespace[n] for n in names if status[n] == "読み込み済み"}}
    return functions, status


student_functions, student_status = load_student_functions(STUDENT_NOTEBOOK)
globals().update(student_functions)
for name in STUDENT_FUNCTIONS:
    print(f"{{student_status[name]:<10}} {{name}}")
print(f"\\n読み込み済み {{len(student_functions)}} / {{len(STUDENT_FUNCTIONS)}} 関数")
''')

md("""
### 1.3 （任意）関数を貼り付ける場合

基本課題の Notebook から読み込めない関数があるときは、下のセルに自分たちの関数の定義を貼り付けて実行します。
**参照解答や他のチームのコードを貼り付けないでください。**
""")
code('''
# 【学生が書く場所（任意）】ここに貼り付けた関数は、1.2 で読み込んだ関数より優先されます。
# 例：
# def free_hours(weekly_work_hours, weekly_care_hours, basic_hours):
#     ...
''')

code('''
# 【教員提供コード】使う関数がそろっているかの確認と、基本課題の動作確認と同じ値での簡単な確認
def ready(*names):
    """names の関数がすべて使えるとき True。足りなければ理由を表示して False（その実験は飛ばす）"""
    missing = [n for n in names if not callable(globals().get(n))]
    if missing:
        print(f"[未実装] {', '.join(missing)} が使えないため、この実験は飛ばします。"
              "基本課題で実装すると実行できます（読み込めない理由は 1.2 の一覧を見てください）。")
        return False
    return True


QUICK_CHECKS = [   # 基本課題の【動作確認】と同じ入力と期待値
    ("free_hours", (40, 15, 77), 36),
    ("household_income", ({"annual_income": 400}, {"annual_income": 280}), 680),
    ("cumulative_rent", (10, 3), 360),
    ("ownership_cost", ({"purchase_price": 2500, "annual_maintenance_cost": 20}, 10), 2700),
    ("count_affordable", ([2500, 2800, 3500, 3500, 4500], 3500), 4),
]
for name, args, expected in QUICK_CHECKS:
    if callable(globals().get(name)):
        try:
            got = globals()[name](*args)
            mark = "[OK]" if got == expected else "[NG]"
        except Exception as e:                    # 学生の関数のエラーをここで止めない
            got, mark = f"{type(e).__name__}: {e}", "[エラー]"
        print(f"{mark} {name}{args} → {got}（期待 {expected}）")
print("[NG]・[エラー] がある関数の結果は、基本課題の動作確認を直してから使ってください。")
''')

# ======================================================================
# 2. F-1A
# ======================================================================
md("""
## 2. F-1A：公開賃金統計で進路の生涯所得を比べる

`salary_small` は 2025 年の**異なる年齢の人たちの平均**（横断的なデータ）です。同じ人の生涯の推移ではありません。
ここでは、年齢階級の年額（月額 × 12 ＋ 年間賞与）から**初任給と一定の成長率を推定**し、基本課題のキャリアの辞書に変換します
（推定は 1 つのモデル化の方法です。チームで別の方法を考えてもかまいません）。
""")
code('''
# 【教員提供コード】F-1A：賃金統計 → キャリアの辞書（初任給・成長率を推定）。教育費・開始年齢はシナリオの値
def annual_earnings(r):
    if r["monthly_cash_earnings"] is None or r["annual_special_earnings"] is None:
        return None
    return r["monthly_cash_earnings"] * 12 + r["annual_special_earnings"]


def earnings_profile(code):
    """学歴 code の年齢 → 年額（万円）。端の年齢階級（～19歳・70歳～）は範囲がないので使わない"""
    table = {}
    for r in salary_small:
        if r["education_code"] == code and annual_earnings(r) is not None and r["age_min"] and r["age_max"]:
            for age in range(r["age_min"], r["age_max"] + 1):
                table[age] = annual_earnings(r)
    return table


EDUCATION_SCENARIO = {        # シナリオの値（統計ではない）：開始年齢と教育費（万円）
    "high_school": (18, 0), "vocational": (20, 240), "university": (22, 480)}
RETIREMENT_AGE = 65
careers_real = []
for code, (start, cost) in EDUCATION_SCENARIO.items():
    prof = earnings_profile(code)
    if not prof:
        continue
    first_age = min(a for a in prof if a >= start)
    peak_age = max(prof, key=prof.get)
    growth = (prof[peak_age] / prof[first_age]) ** (1 / (peak_age - first_age)) - 1   # 初めて値がある年齢〜最大の年齢
    careers_real.append({"career_id": "R_" + code, "career_name": code, "start_age": start,
                         "retirement_age": RETIREMENT_AGE, "initial_salary": round(prof[first_age], 1),
                         "annual_growth": round(growth, 4), "education_cost": cost})
    print(f"{code:<12} 初任給の推定 {prof[first_age]:6.1f} 万円（{first_age} 歳の年齢階級の値を {start} 歳から使う）  "
          f"成長率 {growth:.2%}（{first_age}〜{peak_age} 歳）  教育費 {cost}")
if HAS_PLT and salary_small:
    plt.figure(figsize=(8, 5), layout="constrained")
    for code in EDUCATION_SCENARIO:
        p = earnings_profile(code)
        plt.plot(sorted(p), [p[a] for a in sorted(p)], marker="o", markersize=5, label=code)
    plt.xlabel(jp("年齢（歳）", "age")); plt.ylabel(jp("年間の給与（万円）", "annual earnings (10k yen)"))
    plt.title(jp("賃金構造基本統計調査 2025（横断）", "Wage census 2025 (cross-section)")); plt.legend(); plt.grid(alpha=0.3); plt.show()
''')
code('''
# 【教員提供コード】F-1A：自分たちの関数で比べる（summarize_careers・find_payback_age）
if careers_real and ready("summarize_careers", "find_payback_age"):
    for s in summarize_careers(careers_real, RETIREMENT_AGE):
        print(s)
    base = careers_real[0]
    for c in careers_real[1:]:
        print(f"{c['career_id']} が {base['career_id']} に追いつく年齢:", find_payback_age(c, base, RETIREMENT_AGE))
    print("\\n感度分析：専門学校の教育費を変えたときの回収年齢")
    voc = next((c for c in careers_real if c["career_name"] == "vocational"), None)
    for cost in (0, 120, 240, 360, 480):
        if voc:
            print(f"  教育費 {cost:>3} 万円 → {find_payback_age(dict(voc, education_cost=cost), base, RETIREMENT_AGE)}")
''')
md(f"""
{THINK}

1. 成長率一定のモデルと、年齢階級の年額をそのまま使うモデル（自分たちで作る）で、結果はどう違いますか。
2. 「追いつかない（None）」という結果は、データの性質（横断的な平均）とモデルの仮定のどちらから来ていると考えられますか。
""")

# ======================================================================
# 3. F-1B
# ======================================================================
md("""
## 3. F-1B：生活時間の公開統計で、共働き世帯の時間の制約を調べる

### 3.1 統計の値の意味を確かめる（原典：総務省統計局「令和3年社会生活基本調査」）

| 項目 | 原典での定義 | モデルに使うときの注意 |
| --- | --- | --- |
| 総平均時間 | 該当する種類の行動を**しなかった人を含む全員**についての平均 | 育児をしなかった人の 0 分も平均に入る |
| 週全体 | 月曜日〜日曜日の曜日別平均を足して 7 で割った値（分／日） | 1 週間の時間 = 分／日 × 7 ÷ 60（時間／週） |
| 行動の記録 | 15 分ごとに、**同時に 2 種類以上の行動をした場合は主なもの 1 つ**を記録（調査票A） | 家事をしながらの育児などは「育児」に数えられないことがある |
| 育児 | 乳幼児の世話、子供のつきそい、勉強・遊びの相手、乳幼児の送迎、保護者会など。**就学後の子供の身の回りの世話は「家事」** | 末子が小学生以上では、育児の一部が家事に入る |
| 共働き | 夫と妻の**ふだんの**就業状態がともに有業 | 育児休業中の人も「有業」に入る |
| 表の区分 | 夫婦と子供の世帯の夫・妻を、**末子の年齢**で分けた平均。子供の人数では分けていない | 夫の表と妻の表は別々の平均。2 つを足すと「平均的な夫婦の合計」の近似 |
| 調査日 | 2021 年 10 月 16〜24 日のうち連続する 2 日（新型コロナウイルス感染症の影響がある時期） | 時期による違いがある |

下のセルで、末子 ０歳の「共働き」の妻の仕事時間を確かめます。
""")
code('''
# 【教員提供コード】F-1B：夫・妻の仕事・育児・家事の時間（分／日）と、週あたりの育児時間（夫＋妻）
def tu(spouse, status, age):
    return next((r for r in time_use_small if r["spouse_code"] == spouse and r["work_status_code"] == status
                 and r["youngest_child_age"] == age and r["is_regrouped"] == 0), None)


AGES = ["０歳", "１～２歳", "３～５歳", "６～８歳", "９～11歳", "12～14歳", "15～17歳"]
print("区分 | 末子 | 夫 仕事・育児・家事 | 妻 仕事・育児・家事 | 育児 夫＋妻（時間／週）")
for status in ("dual_earner", "husband_only_earner"):
    for age in AGES:
        h, w = tu("husband", status, age), tu("wife", status, age)
        if h and w:
            weekly = (h["childcare"] + w["childcare"]) * 7 / 60
            print(f"{status:<20} {age:<6} | {h['work']:>4} {h['childcare']:>4} {h['housework']:>4} | "
                  f"{w['work']:>4} {w['childcare']:>4} {w['housework']:>4} | {weekly:5.1f}")
''')
md("""
**読み取り**：末子 ０歳の「共働き」の妻の仕事時間は 1 日平均 30 分程度で、**育児休業中の人が多く含まれる**と考えられます。
したがって、末子 ０歳の「育児 夫＋妻 = 約 62.5 時間／週」は、「2 人ともフルタイムで働く世帯が必ず確保しなければならない時間」ではなく、
**主に一方が休業している世帯で観測された時間**です。これを必要な育児時間 `required_childcare_hours` とみなすのは**モデル上の仮定**です。

### 3.2 実データから「必要時間のシナリオ」を作る

- `NEED_FACTOR`：観測された育児時間（夫＋妻）のうち、2 人で確保しなければならない割合の**仮定**（1.0 = 観測値をそのまま必要時間とみなす）。
- 生活費は家計調査（二人以上の世帯、世帯主 34 歳以下）の消費支出 × 12。保育などの費用は `CHILDCARE_COST`（シナリオの値）。
""")
code('''
# 【教員提供コード】F-1B：実データ → household（基本課題と同じキー）
STATUS = "dual_earner"          # 時間の統計の区分（dual_earner：共働き）
NEED_FACTOR = 1.0               # 仮定：観測された育児時間のうち、必要時間とみなす割合
EXPENSE_AGE_GROUP = "～34歳"     # 家計調査の世帯主の年齢階級（expense_small の age_group の値）
CHILDCARE_COST = 0              # 仮定：育児の外部サービス以外の育児費用（万円／年）。シナリオの値


def living_cost_from_survey(age_group):
    row = next((r for r in expense_small if r["age_group"] == age_group and r["category_code"] == "consumption_total"), None)
    return None if row is None else round(row["value"] * 12, 1)


def make_households(status=STATUS, need_factor=NEED_FACTOR, ages=AGES):
    living = living_cost_from_survey(EXPENSE_AGE_GROUP)
    if living is None:
        groups = sorted({r["age_group"] for r in expense_small})
        print(f"[注意] 家計調査に年齢階級「{EXPENSE_AGE_GROUP}」がありません。EXPENSE_AGE_GROUP を次から選んでください: {groups}")
        return []
    result = []
    for age in ages:
        h, w = tu("husband", status, age), tu("wife", status, age)
        if not (h and w) or living is None:
            continue
        need = round((h["childcare"] + w["childcare"]) * 7 / 60 * need_factor, 1)
        result.append({"scenario_id": f"R_{age}", "living_cost": living, "childcare_cost": CHILDCARE_COST,
                       "eldercare_cost": 0, "required_childcare_hours": need, "required_eldercare_hours": 0})
    return result


households_real = make_households()
for hh in households_real:
    print(hh)
work_options_real = load_csv(DATA / "f1b/work_options_tiny.csv", [], ["annual_income", "weekly_work_hours"])
print("勤務形態の候補（Tiny Dataset の仮定値）:", [(o["option_id"], o["work_style"]) for o in work_options_real])
''')

md("""
### 3.3 実験 B1：基本課題のモデルのまま（`CARE_SPLITS`、2 人の合計は最大 30 時間／週）

制約を満たさない理由も数えます（赤字・育児時間の不足・残り時間がマイナス）。理由の数え方は「1 つの組合せが複数の理由に当てはまる」ことに注意します。
""")
code('''
# 【教員提供コード】F-1B 実験 B1：元のモデルで、末子の年齢ごとの実行可能な計画の数と、満たせない理由
def diagnose(pairs, hh, splits, basic_hours, min_free):
    """組合せごとに、どの制約を満たさないかを数える（find_feasible_plans の結果の説明用）"""
    need = hh["required_childcare_hours"] + hh["required_eldercare_hours"]
    count = {"deficit": 0, "care_short": 0, "free_short": 0}
    for a, b in pairs:
        deficit = annual_balance(a, b, hh) < 0
        for ca, cb in splits:
            count["deficit"] += deficit
            count["care_short"] += ca + cb < need
            count["free_short"] += (free_hours(a["weekly_work_hours"], ca, basic_hours) < min_free or
                                    free_hours(b["weekly_work_hours"], cb, basic_hours) < min_free)
    return count


B_RESULTS = {}
if not households_real:
    print("[注意] 必要時間のシナリオがありません（3.2 のセルの表示を確認してください）。実験 B1〜B3 は飛ばします。")
elif ready("generate_work_pairs", "find_feasible_plans", "rank_plans", "annual_balance", "free_hours"):
    pairs = generate_work_pairs(work_options_real)
    print(f"探索空間：勤務の組合せ {len(pairs)} × 分担 {len(CARE_SPLITS)} = {len(pairs) * len(CARE_SPLITS)}")
    for hh in households_real:
        t0 = time.perf_counter()
        plans = find_feasible_plans(pairs, hh, CARE_SPLITS, BASIC_HOURS, 0)
        dt = time.perf_counter() - t0
        why = diagnose(pairs, hh, CARE_SPLITS, BASIC_HOURS, 0)
        B_RESULTS.setdefault(hh["scenario_id"], {})["B1"] = len(plans)
        print(f"{hh['scenario_id']:<10} 必要 {hh['required_childcare_hours']:5.1f} 時間／週 → 実行可能 {len(plans):3} 件  "
              f"（赤字 {why['deficit']}、育児不足 {why['care_short']}、残り時間不足 {why['free_short']}）  {dt * 1000:.1f} ms")
''')

md("""
### 3.4 実験 B2：分担の探索空間を広げる

1 人あたりの育児時間の候補を `0, STEP, 2×STEP, …, MAX_CARE_EACH` 時間／週に広げます。1 週間の時間の制約（残り時間 ≥ `MIN_FREE_HOURS`）はそのままです。
探索空間の大きさと計算時間も比べます。
""")
code('''
# 【教員提供コード】F-1B 実験 B2：分担の候補を広げる（制約は変えない）
MAX_CARE_EACH = 70      # 1 人の育児時間の上限（時間／週）。変えて試してよい
STEP = 5                # 刻み（時間／週）
MIN_FREE_HOURS = 0      # 1 人の残り時間の下限（時間／週）


def care_grid(max_each=MAX_CARE_EACH, step=STEP):
    return [(a, b) for a in range(0, max_each + 1, step) for b in range(0, max_each + 1, step)]


if B_RESULTS:
    splits = care_grid()
    print(f"探索空間：勤務の組合せ {len(pairs)} × 分担 {len(splits)} = {len(pairs) * len(splits)}")
    for hh in households_real:
        t0 = time.perf_counter()
        plans = find_feasible_plans(pairs, hh, splits, BASIC_HOURS, MIN_FREE_HOURS)
        dt = time.perf_counter() - t0
        best = rank_plans(plans, "free_total")[0] if plans else None
        B_RESULTS[hh["scenario_id"]]["B2"] = len(plans)
        print(f"{hh['scenario_id']:<10} 実行可能 {len(plans):5} 件  {dt * 1000:6.1f} ms  "
              + (f"残り時間の合計が最大：{best['option_a']}+{best['option_b']} 育児 {best['care_a']}+{best['care_b']} "
                 f"収支 {best['balance']:.0f} 残り {best['free_a']:.0f}/{best['free_b']:.0f}" if best else "解なし"))
''')

md("""
### 3.5 実験 B3：外部の育児資源を入れる（任意の発展）

保育サービス・家族の支援などで、週 `x` 時間を 2 人以外が担うと考えます。モデルの関数は変えず、**入力を変換**して表します。

- 必要な育児時間：`required_childcare_hours − x`（0 未満にはしない）
- 費用：`childcare_cost + x × 52 × EXTERNAL_COST_PER_HOUR ÷ 10000`（万円／年）。`EXTERNAL_COST_PER_HOUR` は**シナリオの値**（円／時間）。家族の支援なら 0 円として試せます。

所得（勤務形態の選択）と時間（残り時間）のトレードオフを、`rank_plans` の基準を変えて比べます。
""")
code('''
# 【教員提供コード】F-1B 実験 B3：外部の育児資源（入力の変換だけで表す）
EXTERNAL_HOURS = [0, 10, 20, 30, 40]     # 週あたりの外部の育児時間（シナリオ）
EXTERNAL_COST_PER_HOUR = 1000            # 円／時間（シナリオの値。統計ではない）


def with_external(hh, hours, cost_per_hour=EXTERNAL_COST_PER_HOUR):
    out = dict(hh)
    out["required_childcare_hours"] = max(0, hh["required_childcare_hours"] - hours)
    out["childcare_cost"] = round(hh["childcare_cost"] + hours * 52 * cost_per_hour / 10000, 1)
    return out


B3_ROWS = []
if B_RESULTS:
    hh0 = households_real[0]                       # 末子 ０歳
    print(f"{hh0['scenario_id']}（必要 {hh0['required_childcare_hours']} 時間／週）")
    for x in EXTERNAL_HOURS:
        hx = with_external(hh0, x)
        plans_orig = find_feasible_plans(pairs, hx, CARE_SPLITS, BASIC_HOURS, MIN_FREE_HOURS)
        plans_grid = find_feasible_plans(pairs, hx, care_grid(), BASIC_HOURS, MIN_FREE_HOURS)
        rich = rank_plans(plans_grid, "balance")[0] if plans_grid else None
        free = rank_plans(plans_grid, "free_total")[0] if plans_grid else None
        B3_ROWS.append((x, hx["childcare_cost"], len(plans_orig), len(plans_grid)))
        print(f"  外部 {x:>2} 時間／週 費用 {hx['childcare_cost']:6.1f} 万円 | B1 の分担 {len(plans_orig):3} 件 | 広げた分担 {len(plans_grid):5} 件"
              + (f" | 収支最大 {rich['balance']:.0f}（残り {rich['free_total']:.0f}）| 残り最大 {free['free_total']:.0f}（収支 {free['balance']:.0f}）"
                 if rich else ""))
''')

md("""
### 3.6 感度分析と比較
""")
code('''
# 【教員提供コード】F-1B 感度分析：NEED_FACTOR・MIN_FREE_HOURS・BASIC_HOURS を変える（末子 ０歳・１～２歳）
if B_RESULTS:
    print("NEED_FACTOR × MIN_FREE_HOURS → 実行可能な計画の数（広げた分担、末子 ０歳）")
    for nf in (1.0, 0.75, 0.5):
        hh_nf = make_households(need_factor=nf, ages=["０歳"])[0]
        row = [len(find_feasible_plans(pairs, hh_nf, care_grid(), BASIC_HOURS, m)) for m in (0, 10, 20, 30)]
        print(f"  NEED_FACTOR {nf:4} （必要 {hh_nf['required_childcare_hours']:5.1f} 時間）: {row}  ← MIN_FREE 0/10/20/30")
    for basic in (70, 77, 84):
        hh1 = make_households(ages=["１～２歳"])[0]
        print(f"  BASIC_HOURS {basic}: 末子 １～２歳の実行可能 {len(find_feasible_plans(pairs, hh1, care_grid(), basic, 0))} 件")
    print()
    print("末子 | B1（元のモデル）| B2（分担を拡張）")
    for sid, r in B_RESULTS.items():
        print(f"{sid:<10} | {r.get('B1', '-'):>5} | {r.get('B2', '-'):>5}")
    if HAS_PLT:
        ids = list(B_RESULTS)
        x = range(len(ids))
        plt.figure(figsize=(8, 5), layout="constrained")
        plt.bar([i - 0.2 for i in x], [B_RESULTS[i].get("B1", 0) for i in ids], width=0.4, color="#4C78A8",
                label=jp("B1（元のモデル）", "B1 original model"))
        plt.bar([i + 0.2 for i in x], [B_RESULTS[i].get("B2", 0) for i in ids], width=0.4, color="#F58518", hatch="//",
                label=jp("B2（分担を拡張）", "B2 extended care splits"))
        plt.xticks(list(x), ["0", "1-2", "3-5", "6-8", "9-11", "12-14", "15-17"][:len(ids)])
        plt.ylabel(jp("実行可能な計画の数", "feasible plans")); plt.legend()
        plt.xlabel(jp("末子の年齢（歳）", "age of youngest child"))
        plt.title(jp("実際の育児時間での実行可能性", "Feasibility with observed childcare hours")); plt.show()
''')
md(f"""
{THINK}

1. 実験 B1 で実行可能な計画が 0 件になったのは、データの値が大きいからですか、モデルの候補が狭いからですか。3.1 の表の定義を使って説明してください。
2. B2 で解が見つかった計画は、現実的ですか（1 人の育児時間・残り時間を確かめる）。どこまで広げるのが妥当かを、根拠とともに書いてください。
3. B3 の外部資源の費用（`EXTERNAL_COST_PER_HOUR`）をいくつか変え、所得と時間のトレードオフを表にまとめてください。
4. 「観測された時間 = 必要な時間」という仮定をやめるなら、どんなデータやモデルが必要ですか。
""")

# ======================================================================
# 4. F-1C
# ======================================================================
md("""
## 4. F-1C：実際の価格・家賃のデータで住宅の選択と長期の家計を比べる

| データ | 中身 | 価格の意味 | この Notebook での使い方 |
| --- | --- | --- | --- |
| 地価公示（`land_small`） | 東京都の住宅地 1,661 地点 | 土地 1 ㎡の鑑定評価の価格（**建物を含まない**。取引価格ではない） | 探索・並べ替え（4.1） |
| 不動産価格指数（`price_index_small`） | 全国・南関東圏・東京都の月次指数 | 2010 年平均 = 100 の変化の割合（価格そのものではない） | 価値の変化のシナリオ（4.4） |
| 住宅・土地統計調査（`rent_small`） | 民営借家の延べ面積別の家賃 | 今住んでいる世帯の家賃の平均（共益費・管理費を含まない。募集家賃ではない） | 賃貸の費用（4.3） |
| 不動産取引価格（`transactions`・`transactions_ext`） | 1 都 3 県の中古マンション等・土地と建物（2025 年第3〜4四半期） | **過去に実際に取引された**総額（現在の売出価格・将来の予測ではない） | 探索・地域と種類の比較・規模による性能の比較（4.2）、購入価格の仮定（4.4） |
| 住宅ローン金利 | **収録していない**（再配布の条件のため） | ― | 自分たちで決めるシナリオの値（4.4） |

### 4.1 地価公示で予算内の地点を探す（課題5〜7 の関数）
""")
code('''
# 【教員提供コード】F-1C：地価公示 → 課題5〜7 の入力（土地代だけ。LAND_AREA はシナリオの値）
LAND_AREA = 100          # ㎡（仮定）
land_options = [{"housing_id": r["point_id"], "purchase_price": round(r["price_per_m2"] * LAND_AREA / 10000, 1),
                 "municipality": r["municipality"], "station_distance_m": r["station_distance_m"]} for r in land_small]
describe([o["purchase_price"] for o in land_options], f"土地代（{LAND_AREA} ㎡）", "万円")
if land_options and ready("sort_by_price", "count_affordable", "affordable_ids_binary"):
    t0 = time.perf_counter()
    land_sorted = sort_by_price(land_options)
    print(f"sort_by_price：{len(land_sorted)} 件 {time.perf_counter() - t0:.3f} 秒")
    prices = [o["purchase_price"] for o in land_sorted]
    for budget in (2000, 3000, 5000, 8000):
        linear = sorted(o["housing_id"] for o in land_options if o["purchase_price"] <= budget)
        binary = sorted(affordable_ids_binary(land_sorted, budget))
        k = count_affordable(prices, budget)
        near = sum(1 for o in land_sorted[:k] if o["station_distance_m"] is not None and o["station_distance_m"] <= 800)
        print(f"予算 {budget:>5} 万円：{k:>4} 地点（線形探索と一致: {linear == binary}）、うち駅 800 m 以内 {near}")
    budgets = list(range(1000, 11000, 100))
    t0 = time.perf_counter(); [sum(1 for p in prices if p <= b) for b in budgets]; t_lin = time.perf_counter() - t0
    t0 = time.perf_counter(); [count_affordable(prices, b) for b in budgets]; t_bin = time.perf_counter() - t0
    print(f"予算 {len(budgets)} 回：線形探索 {t_lin * 1000:.2f} ms、二分探索 {t_bin * 1000:.2f} ms")
    if HAS_PLT:
        plt.figure(figsize=(8, 5), layout="constrained"); plt.hist([p for p in prices if p <= 20000], bins=40, color="#4C78A8", edgecolor="white")
        plt.xlabel(jp(f"土地 {LAND_AREA} ㎡ の費用（万円）", f"land cost for {LAND_AREA} m2 (10k yen)")); plt.ylabel(jp("地点の数", "points"))
        plt.title(jp("地価公示 2025（東京都の住宅地）", "Land price 2025, Tokyo residential")); plt.show()
''')

md("""
### 4.2 不動産取引価格で予算内の取引を探す（課題5〜7 の関数）

`transactions`（Real-Small、2,000 件）と `transactions_ext`（Real-Extended、約 2.9 万件）は、国土交通省「不動産情報ライブラリ」の
不動産取引価格情報（東京都・神奈川県・埼玉県・千葉県、2025 年第3〜4四半期、中古マンション等と土地と建物）を加工したものです。
Real-Small は Real-Extended から、都県 × 種類 × 四半期の割合を保って無作為に選んだもの（シード固定）です。

| 列 | 意味 | 注意 |
| --- | --- | --- |
| `price` | 取引価格の総額（万円） | **過去に実際に取引された価格**。現在の売出価格でも、将来の価格の予測でもない。有効数字 2 桁に丸められている |
| `floor_area` | 床面積（㎡） | 中古マンション等＝住戸の面積、土地と建物＝建物の延床面積（`floor_area_basis`）。**種類で意味が違う** |
| `land_area` | 土地の面積（㎡） | 土地と建物だけ。中古マンション等は空欄。「2,000㎡以上」は空欄（`land_area_is_censored` = 1） |
| `building_year` | 建築年 | 空欄は「不明」または「戦前」（1945 年以前） |
| `station_minutes` | 最寄駅までの時間（分） | **通勤時間ではない**。30 分以上は範囲（`station_minutes_raw`。例「30分～60分」）で、数値は空欄 |
| `price_outlier` | 1 ＝ 床面積 1 ㎡あたりの価格が種類ごとの上下 0.5％ | 削除していない。含めるかどうかはチームで決めて理由を書く |
| `duplicate_count` | 全列が同じ行の数 | 別の取引か重複かは分からない |

- 取引の事情等（競売・関係者間の取引など）がある取引と、住宅以外の利用目的の取引は除いてあります（`data/data_dictionary.md`）。
  ただし、取引の事情等は**アンケートで分かった場合だけ**記載されるので、残った取引に特別な事情がなかったとは限りません。
- このデータで分かるのは「この予算で、過去にどんな取引があったか」です。**「将来この家を買えるか」の予測ではありません。**
  将来の購入の可能性は、4.4 の長期の家計のモデルで、金利などの仮定を置いて考えます。
- 家賃・通勤時間・ローン金利は含まれていません。実測値のように作り足さないでください。
""")
code('''
# 【教員提供コード】F-1C：不動産取引価格の分布と、地域・種類の比較（Real-Small、中央値）
TYPE_LABEL = {"condo": "中古マンション等", "house_with_land": "土地と建物"}
PREFS = ["東京都", "神奈川県", "埼玉県", "千葉県"]
if not transactions:
    print("不動産取引価格のデータ（data/f1c/housing_prices_small.csv）がありません。4.1 の地価公示で進めます。")
else:
    print(f"Real-Small {len(transactions)} 件、Real-Extended {len(transactions_ext)} 件")
    print("都県      種類              件数   価格（万円）  床面積（㎡）  床 1 ㎡あたり（円）")
    for pref in PREFS:
        for tcode, label in TYPE_LABEL.items():
            rows = [r for r in transactions if r["prefecture"] == pref and r["property_type_code"] == tcode]
            if rows:
                print(f"{pref:<6} {label:<10} {len(rows):>6} {statistics.median(r['price'] for r in rows):>12,.0f}"
                      f" {statistics.median(r['floor_area'] for r in rows):>12,.0f}"
                      f" {statistics.median(r['price_per_floor_m2_yen'] for r in rows):>18,.0f}")
    if HAS_PLT:
        plt.figure(figsize=(8, 5), layout="constrained")
        for tcode, color in zip(TYPE_LABEL, ["#4C78A8", "#F58518", "#54A24B", "#B279A2"]):
            plt.hist([r["price"] for r in transactions if r["property_type_code"] == tcode and r["price"] <= 20000],
                     bins=50, alpha=0.6, color=color, label=tcode)
        plt.xlabel(jp("取引価格（万円、20,000 まで）", "transaction price (10k yen, up to 20,000)")); plt.ylabel(jp("件数", "records")); plt.legend()
        plt.title(jp("不動産取引価格 2025 年第3〜4四半期（国土交通省、加工）", "Real estate transactions 2025Q3-Q4 (MLIT, processed)")); plt.show()
''')
code('''
# 【教員提供コード】F-1C：取引価格 → 課題5〜7 の入力に変換し、線形探索と二分探索の結果を比べる
TX_PREFECTURE = "東京都"          # 東京都・神奈川県・埼玉県・千葉県、または None（すべて）
TX_TYPE = "condo"                 # condo（中古マンション等）・house_with_land（土地と建物）、または None（両方）
INCLUDE_OUTLIERS = False          # price_outlier = 1 の行を含めるか（チームで決めて理由を書く）


def to_options(rows, prefecture=None, type_code=None, include_outliers=False):
    """取引のリスト → 課題5〜7 の入力（housing_id・purchase_price を持つ新しい辞書）。元のリストは変えない"""
    return [{"housing_id": r["record_id"], "purchase_price": r["price"], "floor_area": r["floor_area"],
             "station_minutes": r["station_minutes"], "municipality": r["municipality"]}
            for r in rows
            if (prefecture is None or r["prefecture"] == prefecture)
            and (type_code is None or r["property_type_code"] == type_code)
            and (include_outliers or r["price_outlier"] != 1)]


tx_options = to_options(transactions, TX_PREFECTURE, TX_TYPE, INCLUDE_OUTLIERS)
print(f"候補 {len(tx_options)} 件（{TX_PREFECTURE or 'すべての都県'}、{TX_TYPE or '両方の種類'}、"
      f"外れ値を{'含む' if INCLUDE_OUTLIERS else '除く'}）")
if tx_options and ready("sort_by_price", "count_affordable", "affordable_ids_binary"):
    t0 = time.perf_counter()
    tx_sorted = sort_by_price(tx_options)
    print(f"sort_by_price：{len(tx_sorted)} 件 {time.perf_counter() - t0:.3f} 秒")
    tx_prices = [o["purchase_price"] for o in tx_sorted]
    print("価格の並びが sorted() と同じ:", tx_prices == sorted(o["purchase_price"] for o in tx_options))
    for budget in (3000, 5000, 8000):
        linear = sorted(o["housing_id"] for o in tx_options if o["purchase_price"] <= budget)
        binary = sorted(affordable_ids_binary(tx_sorted, budget))
        k = count_affordable(tx_prices, budget)
        near = sum(1 for o in tx_sorted[:k] if o["station_minutes"] is not None and o["station_minutes"] <= 10)
        print(f"予算 {budget:>5} 万円以下：{k:>4} 件（線形探索と一致: {linear == binary}）、うち駅まで 10 分以内 {near} 件")
''')
code('''
# 【教員提供コード】F-1C：同じ予算で、地域・種類ごとに何件の取引があったかを比べる（sort_by_price・count_affordable）
REGION_BUDGET = 5000              # 万円（シナリオの値）
if transactions and ready("sort_by_price", "count_affordable"):
    print(f"予算 {REGION_BUDGET} 万円以下の取引の件数と割合（Real-Small、外れ値を除く）")
    for pref in PREFS:
        parts = []
        for tcode, label in TYPE_LABEL.items():
            prices = [o["purchase_price"] for o in sort_by_price(to_options(transactions, pref, tcode))]
            k = count_affordable(prices, REGION_BUDGET) if prices else 0
            parts.append(f"{label} {k:>4} / {len(prices):<4}（{k / len(prices):.0%}）" if prices else f"{label} ―")
        print(f"  {pref:<5} " + "   ".join(parts))
''')
code('''
# 【教員提供コード】F-1C：データの規模を変えて、並べ替えと探索の時間を比べる（Real-Extended）
SORT_LIMIT = 2.0                  # 秒。sort_by_price の 1 回がこれを超えたら、それより大きい規模では測らない
SIZES = [250, 500, 1000, 2000, 4000, 8000, 16000]
N_BUDGETS = 200                   # 予算を変えて探す回数
SCALE = []
if transactions_ext and ready("sort_by_price", "count_affordable"):
    pool = to_options(transactions_ext, include_outliers=True)
    rng = random.Random(0)        # シード固定：毎回同じ順番・同じ予算
    rng.shuffle(pool)
    budgets = [rng.randint(500, 20000) for _ in range(N_BUDGETS)]
    print(f"     N  sort_by_price   sorted()   線形探索×{N_BUDGETS}  二分探索×{N_BUDGETS}  件数が一致")
    measure_student = True
    for n in [m for m in SIZES if m < len(pool)] + [len(pool)]:
        sub = pool[:n]
        t_student = None
        if measure_student:
            t0 = time.perf_counter(); sort_by_price(sub); t_student = time.perf_counter() - t0
            measure_student = t_student <= SORT_LIMIT
        t0 = time.perf_counter(); prices = sorted(o["purchase_price"] for o in sub); t_builtin = time.perf_counter() - t0
        t0 = time.perf_counter(); lin = [sum(1 for p in prices if p <= b) for b in budgets]; t_lin = time.perf_counter() - t0
        t0 = time.perf_counter(); bins = [count_affordable(prices, b) for b in budgets]; t_bin = time.perf_counter() - t0
        SCALE.append({"n": n, "student_sort": t_student, "sorted": t_builtin, "linear": t_lin, "binary": t_bin})
        shown = "（省略）" if t_student is None else f"{t_student:.4f} 秒"
        print(f"{n:>6}  {shown:>13}  {t_builtin:.4f} 秒  {t_lin:.4f} 秒  {t_bin:.4f} 秒  {lin == bins}")
    print(f"sort_by_price は 1 回が {SORT_LIMIT} 秒を超えたら、それより大きい N では測っていません（省略）。")
    if HAS_PLT and SCALE:
        plt.figure(figsize=(8, 5), layout="constrained")
        for key, marker, ls in (("student_sort", "o", "-"), ("sorted", "s", "--"), ("linear", "^", "-."), ("binary", "D", ":")):
            pts = [(s["n"], s[key]) for s in SCALE if s[key]]
            plt.loglog([p[0] for p in pts], [p[1] for p in pts], marker=marker, linestyle=ls, label=key)
        plt.xlabel(jp("N（件数）", "N (records)")); plt.ylabel(jp("秒", "seconds")); plt.legend(); plt.grid(alpha=0.3, which="both")
        plt.title(jp("実際の取引データでの規模と時間", "Scaling on real transactions")); plt.show()
''')
md(f"""
{THINK}

1. 同じ予算でも、都県・種類によって取引の件数の割合が違います。床面積や駅までの時間の違いも合わせて、何が言えて何が言えないかを書いてください。
2. `INCLUDE_OUTLIERS` を変えると、予算内の件数や中央値はどう変わりましたか。どちらを選ぶか、理由を書いてください。
3. N を 2 倍にしたとき、`sort_by_price`・`sorted()`・線形探索・二分探索の時間はおよそ何倍になりましたか。計算量（O(N²)・O(N log N)・O(N)・O(log N)）と合っていますか。
4. 「予算 5,000 万円以下の取引が過去に X 件あった」ことと、「自分たちが将来 5,000 万円の住宅を買える」ことは、何が違いますか。4.4 の長期の家計のモデルとどうつなげますか。
5. Real-Small の中央値を Real-Extended で計算し直し、どのくらい違うかを確かめてください（抽出による誤差）。
""")

md("""
### 4.3 家賃の統計から賃貸の費用を作る（課題2）

地域・建て方・延べ面積の階級を選び、1 か月当たりの家賃（円）を万円に直して `cumulative_rent` に渡します。
戸数（`rental_units`）が少ない区分の平均は不安定なので、戸数も表示します。
""")
code('''
# 【教員提供コード】F-1C：家賃（住宅・土地統計調査 2023）
RENT_REGION = "13100"                 # 特別区部（地域コード。rent_small の region_code）
RENT_BUILDING = "apartment_non_wooden"
RENT_FLOOR_CLASS = "3"                # 50～69㎡


def rent_row(region, building, floor_class):
    return next((r for r in rent_small if r["region_code"] == region and r["building_type_code"] == building
                 and r["floor_area_code"] == floor_class), None)


print("地域別：共同住宅（非木造）50～69㎡ の 1 か月当たり家賃（家賃 0 円を含まない）")
for r in rent_small:
    if r["building_type_code"] == RENT_BUILDING and r["floor_area_code"] == RENT_FLOOR_CLASS and r["region_level"] in ("national", "prefecture", "major_city"):
        rent = r["avg_rent_yen_excl_zero"]
        print(f"  {r['region']:<8} {('—' if rent is None else f'{rent:,}'):>8} 円  （{r['rental_units'] or 0:,} 戸）")
chosen = rent_row(RENT_REGION, RENT_BUILDING, RENT_FLOOR_CLASS)
monthly_rent_man = None if not chosen or chosen["avg_rent_yen_excl_zero"] is None else round(chosen["avg_rent_yen_excl_zero"] / 10000, 2)
print("選んだ区分：", chosen["region"] if chosen else None, chosen["floor_area_class"] if chosen else None, "→", monthly_rent_man, "万円／月")
if monthly_rent_man is not None and ready("cumulative_rent"):
    for years in (10, 20, 30):
        print(f"  {years} 年の家賃の合計（家賃が変わらない仮定）：{cumulative_rent(monthly_rent_man, years):,.0f} 万円")
''')

md("""
### 4.4 購入と賃貸の長期比較：価格の変化と金利のシナリオ

- 購入価格：4.2 で選んだ都県・種類（`TX_PREFECTURE`・`TX_TYPE`）の**過去の取引価格の中央値**を、購入するときの価格の**仮定**として使う（データがなければ「地価公示の土地代の中央値 ＋ `BUILDING_COST`（建物の費用、**シナリオの値**）」）。将来の価格の予測ではない。
- 価値の変化：**土地**の部分は不動産価格指数（住宅地）の年平均の変化率から、低い・中央・高いのシナリオを作る（過去の変化が続くとは限らない）。
  **建物**の部分は `BUILDING_LIFE` 年で価値が 0 になるまで毎年同じ額ずつ減ると仮定する（シナリオの値。税法上の耐用年数は建物が使える年数そのものではない）。
- 金利：**シナリオの値**（`INTEREST_RATES`）。元利均等返済の利息の合計は下の教員提供の関数で計算します（基本課題の `ownership_cost` はローンを考えない）。
- 比較の指標：「購入の費用 ＋ 利息 − 比較期間の終わりの住宅の価値」と「家賃の合計」の差（＋なら賃貸のほうが安い）。
""")
code('''
# 【教員提供コード】F-1C：価格指数 → 年平均の変化率のシナリオ、ローン利息、長期比較
INDEX_REGION, INDEX_SERIES = "tokyo", "residential_land"    # 土地の価値の変化に使う系列（住宅地）
BUILDING_COST = 2000          # 万円（シナリオの値。建物の費用。取引価格を使う場合も、このうち建物の分とみなす額）
BUILDING_LIFE = 47            # 年（シナリオの値。建物の価値が 0 になるまでの年数。例：税法上の鉄筋コンクリート造の住宅の耐用年数）
MAINTENANCE = 30              # 万円／年（シナリオの値）
INTEREST_RATES = [0.005, 0.015, 0.03]   # 年利（シナリオの値。公式の値を参考にした場合は出典を書く）
LOAN_YEARS = 35
DOWN_PAYMENT_RATE = 0.1


def annual_index(region, series, adj="original"):
    years = {}
    for r in price_index_small:
        if r["region_code"] == region and r["adjustment_code"] == adj and r[series] is not None:
            years.setdefault(r["month"][:4], []).append(r[series])
    return {y: sum(v) / len(v) for y, v in sorted(years.items()) if len(v) == 12}


def loan_total_interest(principal, rate, years):
    """元利均等返済の利息の合計（万円）。rate は年利。"""
    n, m = years * 12, rate / 12
    if principal <= 0:
        return 0.0
    if m == 0:
        return 0.0
    payment = principal * m * (1 + m) ** n / ((1 + m) ** n - 1)
    return payment * n - principal


idx = annual_index(INDEX_REGION, INDEX_SERIES)
ys = sorted(idx)
changes = sorted(idx[ys[i]] / idx[ys[i - 1]] - 1 for i in range(1, len(ys)))
GROWTH = {"低い": changes[len(changes) // 10], "中央": changes[len(changes) // 2], "ゼロ": 0.0,
          "高い": changes[-1 - len(changes) // 10]} if changes else {"ゼロ": 0.0}
print(f"{INDEX_REGION} {INDEX_SERIES} の年平均指数 {ys[0]}〜{ys[-1]}：変化率のシナリオ",
      {k: f"{v:+.1%}" for k, v in GROWTH.items()})
if HAS_PLT and idx:
    plt.figure(figsize=(8, 5), layout="constrained")
    for reg, marker in (("japan", "o"), ("south_kanto", "s"), ("tokyo", "^")):
        a = annual_index(reg, INDEX_SERIES)                # 東京都の住宅地の指数がない年は描かれない
        plt.plot([int(y) for y in a], list(a.values()), marker=marker, markersize=5, label=reg)
    plt.ylabel(jp("指数（2010 年 = 100）", "index (2010 = 100)")); plt.grid(alpha=0.3)
    plt.title(jp(f"不動産価格指数（住宅）：{INDEX_SERIES}", f"Residential property price index: {INDEX_SERIES}")); plt.legend(); plt.show()

tx_selected = [o["purchase_price"] for o in to_options(transactions, TX_PREFECTURE, TX_TYPE)] if transactions else []
if tx_selected:
    base_price = statistics.median(tx_selected)
    price_note = f"過去の取引価格の中央値（{TX_PREFECTURE or 'すべての都県'}、{TX_TYPE or '両方の種類'}、外れ値を除く）"
elif land_options:
    base_price = statistics.median(o["purchase_price"] for o in land_options) + BUILDING_COST
    price_note = f"地価公示の土地代の中央値（{LAND_AREA} ㎡）＋ 建物 {BUILDING_COST}（仮定）"
else:
    base_price = None
print("購入価格：", base_price, "万円（", price_note if base_price else "データなし", "）")

COMPARE = []
if base_price and monthly_rent_man is not None and ready("ownership_cost", "cumulative_rent"):
    house = {"housing_id": "REAL", "purchase_price": round(base_price, 1), "annual_maintenance_cost": MAINTENANCE}
    loan = house["purchase_price"] * (1 - DOWN_PAYMENT_RATE)
    print("（購入の費用 ＋ 利息 − 終わりの価値）− 家賃の合計（万円）。＋なら賃貸のほうが安い")
    for rate in INTEREST_RATES:
        interest = loan_total_interest(loan, rate, LOAN_YEARS)
        for name, g in GROWTH.items():
            row = []
            for years in (10, 20, 35):
                paid_interest = interest * min(years, LOAN_YEARS) / LOAN_YEARS     # 近似：利息を期間で均等に割り振る
                land_part = max(0.0, house["purchase_price"] - BUILDING_COST)
                value = land_part * (1 + g) ** years + BUILDING_COST * max(0.0, 1 - years / BUILDING_LIFE)
                diff = ownership_cost(house, years) + paid_interest - value - cumulative_rent(monthly_rent_man, years)
                row.append(round(diff))
                COMPARE.append({"rate": rate, "growth": name, "years": years, "diff": round(diff)})
            print(f"  金利 {rate:.1%} 変化 {name}（{g:+.1%}）: 10 年 {row[0]:>7,}  20 年 {row[1]:>7,}  35 年 {row[2]:>7,}")
''')
md(f"""
{THINK}

1. 地価公示（土地だけ・鑑定評価）、取引価格（過去の取引）、価格指数（変化の割合）は、それぞれ何を表し、何を表しませんか。
2. `TX_PREFECTURE`・`TX_TYPE` を変えて購入価格の仮定を変えると、比較の結論はどう変わりますか。
3. 金利・価格の変化・期間のうち、比較の結論を最も大きく変えたのはどれですか。結論が変わる境目を調べてください。
4. 家賃は「今住んでいる世帯の平均」です。新しく借りる場合とどう違う可能性がありますか。
5. 利息を期間で均等に割り振る近似の誤差を、自分たちで月ごとの残高を計算して確かめてください（発展）。
6. このモデルに入っていない費用（固定資産税、修繕積立金、仲介手数料、家賃の更新料・値上がりなど）を 1 つ選び、入れると結論が変わるかを調べてください。
""")

# ======================================================================
# 5. F-1D
# ======================================================================
md("""
## 5. F-1D：資産と教育費の統計で、仮想の親子の資産移転を比べる

年齢階級の違う値は**別々の世帯の平均**です。親子の観測データではないので、「仮想の親子」として扱います。
""")
code('''
# 【教員提供コード】F-1D：資産・学習費 → 親子の辞書と移転額のシナリオ
PARENT_AGE_GROUP = "50～54歳"
PARENT_INCOME, PARENT_EXPENSE = 600, 480        # 万円／年（シナリオの値）
row = next((r for r in assets_small if r["household_type_code"] == "two_or_more" and r["head_age_group"] == PARENT_AGE_GROUP), None)
parent = child = None
if row:
    net = round(row["financial_assets"] - row["financial_liabilities"], 1)
    parent = {"person_id": "RP", "annual_income": PARENT_INCOME, "annual_expense": PARENT_EXPENSE, "initial_assets": net}
    child = {"person_id": "RC", "annual_income": 0, "annual_expense": 0, "initial_assets": 0}
    print(f"親の初期資産（{PARENT_AGE_GROUP} の金融資産 − 金融負債）：{net} 万円（住宅・宅地資産は含めない）")
hs = {r["ownership_code"]: r["total_cost"] for r in learning_small if r["school_type"].startswith("高等学校")}
print("高等学校の学習費（万円／年）:", hs)
if parent and hs and ready("generate_transfer_scenarios", "find_feasible_transfers"):
    scenarios = generate_transfer_scenarios([0, round(hs.get("public", 0)), round(hs.get("private", 0)), 150], [0, 3, 6])
    print("シナリオの数:", len(scenarios))
    for floor in (0, 500, 1000):
        ok = find_feasible_transfers(parent, child, scenarios, 10, floor)
        print(f"  親の最低資産 {floor:>4} 万円：実行可能 {len(ok)} 件")
''')
md(f"""
{THINK}

1. 平均値ではなく中央値を使うと、結論はどう変わると考えられますか（このデータに中央値はありません。限界として書きます）。
2. 移転額を学校段階ごとに変える（毎年同じでない）モデルを作るには、基本課題の関数をどう変えればよいですか。
""")

# ======================================================================
# 6. 限界と出典
# ======================================================================
md("""
## 6. データとモデルの限界、出典の書き方

| データ | 主な限界 |
| --- | --- |
| 賃金構造基本統計調査 | 横断的な平均。同じ人の推移ではない。学歴の差を因果関係と断定しない |
| 家計調査 | 二人以上の世帯の平均。世帯人員が年齢階級で違う |
| 社会生活基本調査 | 総平均時間（しなかった人を含む）。主な行動 1 つだけを記録。実際に使った時間で、必要な時間ではない。共働きはふだんの就業状態（休業中を含む）。2021 年はコロナ禍の時期 |
| 地価公示 | 土地 1 ㎡の鑑定評価。建物・取引の事情を含まない。東京都のみ |
| 不動産価格指数 | 変化の割合。1 つの物件の価格の変化ではない。最新月は改定される |
| 住宅・土地統計調査 | 今住んでいる世帯の家賃の平均。募集家賃ではない。戸数の少ない区分は不安定 |
| 不動産取引価格 | アンケートの回答に基づく過去の取引（全取引ではない。現在の売出価格・将来の予測ではない）。取引の事情等がある取引・住宅以外の利用目的は除いた（空欄でも特別な事情がないとは限らない）。面積の意味が種類で違う。駅までの時間は通勤時間ではない。1 都 3 県・2025 年第3〜4四半期だけ |
| 全国家計構造調査・子供の学習費調査 | 平均値。別々の世帯の平均で親子のデータではない |
| 住宅ローン金利 | 収録していない。シナリオの値 |

**出典の書き方（例）**：「出典：総務省統計局「令和3年社会生活基本調査」（政府統計の総合窓口(e-Stat)）を加工して作成」。
国土交通省のデータは「出典：「国土数値情報（地価公示データ）」（国土交通省）を加工して作成」、
不動産取引価格は「出典：国土交通省　不動産情報ライブラリ（https://www.reinfolib.mlit.go.jp/）を加工して作成」のように書きます。
詳しくは `data/dataset_sources.md` を見てください。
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
        cell.id = f"ext-{i:03d}"
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.metadata["language_info"] = {"name": "python"}
    nb.metadata[GENERATOR_KEY] = {
        "note": "scripts/build_extension_notebook.py で生成。再生成時に、生成後の編集を検出するための指紋。",
        "source_fingerprint": source_fingerprint(nb.cells),
    }
    nbformat.validate(nb)
    return nb


def main():
    parser = argparse.ArgumentParser(description="F-1 リアルデータ発展演習 Notebook の生成（教員用）")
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
