"""テスト用：保存された Notebook から、学生実装課題の関数を読み込む（【教員提供コード】編集しなくてよい）

Notebook の「# 【学生実装課題の準備】」と「# 【学生実装課題：…】」で始まるコードセルだけを、上から順に実行して関数を作る。
（Notebook のほかのセル（図・実験）は実行しない。）**Notebook を保存（Ctrl+S）してからテストを実行すること。**

環境変数 D2_NOTEBOOK で、別の Notebook を指定できる（教員の検証用）。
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
NOTEBOOK = Path(os.environ.get("D2_NOTEBOOK", PROJECT_DIR / "D2_delivery_route_optimization_starter.ipynb"))
TASK_PREFIXES = ("# 【学生実装課題の準備】", "# 【学生実装課題：")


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
    namespace = {"__name__": "d2_notebook_tasks"}
    for i, source in task_cells(path):
        exec(compile(source, f"<Notebook のセル {i + 1}>", "exec"), namespace)
    return namespace


class StudentFunctions:
    """student.関数名(...) で Notebook の関数を呼ぶ。未実装なら、そのテストをスキップする"""

    def __getattr__(self, name):
        namespace = load_namespace()
        if name not in namespace:
            raise unittest.SkipTest(f"{name} が Notebook にありません（セルを消していませんか）")
        func = namespace[name]

        @functools.wraps(func)
        def call(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except NotImplementedError:
                raise unittest.SkipTest(f"{name}（またはその中で使う関数）が未実装") from None
        return call


student = StudentFunctions()
