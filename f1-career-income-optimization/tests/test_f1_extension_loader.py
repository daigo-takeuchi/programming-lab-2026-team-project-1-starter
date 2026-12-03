"""別冊 Notebook（F1_real_data_extension.ipynb）の「学生実装関数の def だけを読み込む」仕組みのテスト

- 生成済みの Notebook から読み込み用の関数（load_student_functions）のコードを取り出し、テスト用の小さな Notebook
  （一時フォルダ）に対して実行する。実際の学生の Notebook・参照解答は使わない。
- 確かめること：import・共通の定数・補助関数・関数どうしの依存・型注釈・デコレーター・既定値・同じ名前の関数・
  学生が編集した関数・一部が未実装・文法の誤り・Notebook がない／壊れている・Notebook のほかのコードを実行しないこと。
- これは安全のための仕組み（サンドボックス）ではない。読み込んだ関数を呼べば中身が実行される（Notebook にもそう書いてある）。

実行：<python> -m unittest tests.test_f1_extension_loader（f1-career-income-optimization ディレクトリで）
"""

import ast
import builtins
import contextlib
import io
import json
import math
import tempfile
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
EXTENSION = PROJECT_DIR / "F1_real_data_extension.ipynb"


def loader_namespace():
    """Notebook の読み込みセルから、定義の部分（load_student_functions まで）だけを実行した名前空間"""
    cells = json.loads(EXTENSION.read_text(encoding="utf-8"))["cells"]
    src = next("".join(c["source"]) for c in cells
               if c["cell_type"] == "code" and "def load_student_functions" in "".join(c["source"]))
    src = src[:src.index("student_functions, student_status = load_student_functions(")]
    ns = {"ast": ast, "builtins": builtins, "json": json, "math": math, "Path": Path, "HOURS_PER_WEEK": 168}
    exec(compile(src, "<loader>", "exec"), ns)
    return ns


def notebook(*cells):
    return {"cells": [{"cell_type": "code", "metadata": {}, "outputs": [], "execution_count": None,
                       "source": src} for src in cells],
            "metadata": {}, "nbformat": 4, "nbformat_minor": 5}


STUB = 'def {name}({args}):\n    # TODO\n    raise NotImplementedError("学生実装課題")\n'


class LoaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = loader_namespace()

    def load(self, nb, raw=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "F1_life_planning_starter.ipynb"
            if raw is not None:
                path.write_text(raw, encoding="utf-8")
            elif nb is not None:
                path.write_text(json.dumps(nb, ensure_ascii=False), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                funcs, status = self.ns["load_student_functions"](path)
        return funcs, status, buf.getvalue()

    def test_missing_notebook(self):
        funcs, status, out = self.load(None)
        self.assertEqual(funcs, {})
        self.assertIn("がありません", out)
        self.assertEqual(set(status.values()), {"見つからない"})

    def test_broken_json(self):
        funcs, status, out = self.load(None, raw="{ これは JSON ではない")
        self.assertEqual(funcs, {})
        self.assertIn("Notebook として読めません", out)

    def test_implemented_global_constant_and_partial(self):
        nb = notebook("HOURS_PER_WEEK = 168\nprint('setup')\n",
                      "def free_hours(weekly_work_hours, weekly_care_hours, basic_hours):\n"
                      "    return HOURS_PER_WEEK - weekly_work_hours - weekly_care_hours - basic_hours\n",
                      STUB.format(name="annual_rent", args="monthly_rent"))
        funcs, status, _ = self.load(nb)
        self.assertEqual(funcs["free_hours"](40, 15, 77), 36)          # 共通の定数 HOURS_PER_WEEK を使える
        self.assertEqual(status["annual_rent"], "未実装")
        self.assertNotIn("annual_rent", funcs)

    def test_other_top_level_code_is_not_executed(self):
        nb = notebook("raise SystemExit('Notebook 全体を実行してはいけない')\n",
                      "import os\nos.environ['F1_LOADER_SIDE_EFFECT'] = '1'\n"
                      "def annual_rent(monthly_rent):\n    return monthly_rent * 12\n")
        funcs, status, _ = self.load(nb)
        self.assertEqual(funcs["annual_rent"](10), 120)
        import os
        self.assertNotIn("F1_LOADER_SIDE_EFFECT", os.environ)

    def test_syntax_error_cell_is_reported(self):
        nb = notebook("def annual_rent(monthly_rent):\n    return monthly_rent * 12\n",
                      "def free_hours(a, b, c)\n    return 1\n")
        funcs, status, out = self.load(nb)
        self.assertIn("annual_rent", funcs)
        self.assertIn("コードのセル 2 個目の 1 行目", out)
        self.assertIn("見つからない（文法の誤りがあるセルの中かもしれない）", status["free_hours"])

    def test_magic_lines_are_ignored(self):
        nb = notebook("%matplotlib inline\n!pip list\ndef annual_rent(monthly_rent):\n    return monthly_rent * 12\n")
        funcs, _, out = self.load(nb)
        self.assertEqual(funcs["annual_rent"](2), 24)
        self.assertNotIn("文法の誤り", out)

    def test_annotations_are_not_evaluated(self):
        nb = notebook("def sort_by_price(options: pd.DataFrame) -> list[dict]:\n"
                      "    return sorted(options, key=lambda o: o['purchase_price'])\n")
        funcs, status, _ = self.load(nb)
        self.assertEqual(status["sort_by_price"], "読み込み済み")
        self.assertEqual(funcs["sort_by_price"]([{"purchase_price": 2}, {"purchase_price": 1}])[0]["purchase_price"], 1)

    def test_decorator_and_default_values(self):
        nb = notebook("import functools\n@functools.lru_cache\ndef annual_rent(monthly_rent):\n    return monthly_rent * 12\n",
                      "def cumulative_rent(monthly_rent, years=-1, *, note=(1, 'a'), extra=None):\n"
                      "    return monthly_rent * 12 * years\n",
                      "BASIC = 77\ndef free_hours(a, b, basic_hours=BASIC):\n    return 168 - a - b - basic_hours\n")
        funcs, status, _ = self.load(nb)
        self.assertIn("デコレーター", status["annual_rent"])
        self.assertIn("既定値", status["free_hours"])
        self.assertEqual(status["cumulative_rent"], "読み込み済み")     # -1・タプル・None の既定値は読める
        self.assertEqual(funcs["cumulative_rent"](1, 2), 24)

    def test_dependencies_and_helpers(self):
        nb = notebook(STUB.format(name="annual_rent", args="monthly_rent"),
                      "def cumulative_rent(monthly_rent, years):\n    return annual_rent(monthly_rent) * years\n",
                      "def count_affordable(sorted_prices, budget):\n    return sum(1 for p in sorted_prices if p <= budget)\n",
                      "def affordable_ids_binary(sorted_options, budget):\n"
                      "    k = count_affordable([o['purchase_price'] for o in sorted_options], budget)\n"
                      "    return [o['housing_id'] for o in sorted_options[:k]]\n",
                      "def my_helper(x):\n    return x\n"
                      "def ownership_cost(option, years):\n    return my_helper(option['purchase_price']) + YEARLY * years\n",
                      "def household_income(a, b):\n    import statistics\n    return statistics.fsum([a['annual_income'], b['annual_income']])\n")
        funcs, status, _ = self.load(nb)
        self.assertIn("使っている関数 annual_rent が未実装・読み込めない", status["cumulative_rent"])
        self.assertEqual(funcs["affordable_ids_binary"]([{"housing_id": "A", "purchase_price": 1},
                                                        {"housing_id": "B", "purchase_price": 5}], 3), ["A"])
        self.assertIn("この Notebook にない名前 YEARLY, my_helper", status["ownership_cost"])
        self.assertNotIn("ownership_cost", funcs)
        self.assertEqual(funcs["household_income"]({"annual_income": 1}, {"annual_income": 2}), 3)  # 関数の中の import

    def test_transitive_dependency(self):
        nb = notebook("def annual_rent(monthly_rent):\n    return monthly_rent * RATE\n",
                      "def cumulative_rent(monthly_rent, years):\n    return annual_rent(monthly_rent) * years\n")
        _, status, _ = self.load(nb)
        self.assertIn("RATE", status["annual_rent"])
        self.assertIn("annual_rent", status["cumulative_rent"])

    def test_duplicate_and_edited_functions_use_last_definition(self):
        nb = notebook("def annual_rent(monthly_rent):\n    return 0\n",
                      "def annual_rent(monthly_rent):\n    # チームで書き直した\n    return monthly_rent * 12 + 1\n")
        funcs, _, _ = self.load(nb)
        self.assertEqual(funcs["annual_rent"](1), 13)          # 下のセルの定義（上から実行したときと同じ）。正誤は判定しない

    def test_generated_notebook_states_it_is_not_a_sandbox(self):
        text = EXTENSION.read_text(encoding="utf-8")
        self.assertIn("サンドボックス）ではありません", text)


if __name__ == "__main__":
    unittest.main()
