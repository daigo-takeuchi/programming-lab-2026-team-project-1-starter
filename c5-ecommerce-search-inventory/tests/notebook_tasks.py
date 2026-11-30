"""テスト用：保存された Notebook から、学生実装課題の関数を読み込む（【教員提供コード】編集しなくてよい）

Notebook の次のコードセルだけを、上から順に実行して関数を作る（ほかのセル（実験・図）は実行しない）。
  「# 【学生実装課題の準備】」「# 【学生実装課題：…】」「# 【教員提供：索引の組み合わせ】」
**Notebook を保存（Ctrl+S）してからテストを実行すること。**

環境変数 C5_NOTEBOOK で、別の Notebook を指定できる（教員の検証用）。
未実装の関数（NotImplementedError）を呼んだテストは「未実装」としてスキップされる。
"""

import functools
import json
import os
import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
NOTEBOOK = Path(os.environ.get("C5_NOTEBOOK", PROJECT_DIR / "C5_ec_search_inventory_starter.ipynb"))
TASK_PREFIXES = ("# 【学生実装課題の準備】", "# 【学生実装課題：", "# 【教員提供：索引の組み合わせ】")
FUNCS_FOR_WORKLOAD = ["linear_search_product", "build_sorted_index", "binary_search_product", "build_product_index",
                      "insert_sorted", "remove_sorted", "remove_from_list", "sell_product", "restock_product"]


def task_cells(path=NOTEBOOK):
    nb = json.loads(Path(path).read_text(encoding="utf-8"))
    result = []
    for i, cell in enumerate(nb["cells"]):
        source = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if cell["cell_type"] == "code" and source.lstrip().startswith(TASK_PREFIXES):
            result.append((i, source))
    return result


@functools.lru_cache(maxsize=None)
def load_namespace(path=str(NOTEBOOK)):
    namespace = {"__name__": "c5_notebook_tasks"}
    for i, source in task_cells(path):
        exec(compile(source, f"<Notebook のセル {i + 1}>", "exec"), namespace)
    return namespace


def _wrap(name, func):
    @functools.wraps(func)
    def call(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except NotImplementedError:
            raise unittest.SkipTest(f"{name}（またはその中で使う関数）が未実装") from None
    return call


class StudentFunctions:
    """student.関数名(...) で Notebook の関数を呼ぶ。未実装なら、そのテストをスキップする"""

    def __getattr__(self, name):
        namespace = load_namespace()
        if name not in namespace:
            raise unittest.SkipTest(f"{name} が Notebook にありません（セルを消していませんか）")
        return _wrap(name, namespace[name])

    def funcs(self):
        """ecbench.run_workload に渡す関数の辞書（未実装ならスキップ）"""
        return {name: getattr(self, name) for name in FUNCS_FOR_WORKLOAD}


student = StudentFunctions()
