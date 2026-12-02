"""テスト用：Notebook から学生実装課題の関数・クラスを読み込む（【教員提供コード】編集しなくてよい）

■ 保存された Notebook のファイルから読み込む（既定。コマンドの python -m unittest discover -s tests）
  Notebook の「# 【学生実装課題の準備】」と「# 【学生実装課題：…】」で始まるコードセルだけを、上から順に実行して関数・クラスを作る。
  （Notebook のほかのセル（実験・図）は実行しない。）**Notebook を保存（Ctrl+S）してからテストを実行すること。**
■ 今のカーネルの関数でテストする（Notebook の中の perfcheck.run_tests(globals())。Colab で使う）
  set_namespace(globals()) で、課題のセルにある名前だけを今のカーネルから取り出して使う（保存していない変更も対象になる）。

環境変数 E2_NOTEBOOK で、別の Notebook を指定できる（教員の検証用）。
未実装（NotImplementedError）のテストは「未実装」としてスキップされる。
**提出前の確認**：環境変数 E2_FINAL_ROUTES に選んだルート（例 "A"、2 つなら "A,C"）を入れると、必須の課題（Stage 1・2 と
そのルート）の未実装をスキップではなく**失敗**として数える（例：E2_FINAL_ROUTES=A python -m unittest discover -s tests）。
"""

import ast
import functools
import json
import os
import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
NOTEBOOK = Path(os.environ.get("E2_NOTEBOOK", PROJECT_DIR / "E2_cpu_gpu_computational_complexity_starter.ipynb"))
TASK_PREFIXES = ("# 【学生実装課題の準備】", "# 【学生実装課題：")
REQUIRED = ["ArrayStack", "RingQueue", "linear_search", "binary_search", "build_graph", "bfs", "dfs",
            "bubble_sort", "selection_sort", "insertion_sort", "merge_sort", "quick_sort", "heap_sort",
            "sequential_reduce", "tree_reduce", "matmul_naive", "estimate_workload", "roofline_point"]
ROUTE_TASKS = {
    "A": ["matmul_blocked", "conv2d_direct", "im2col", "conv2d_im2col"],
    "B": ["dense_to_csr", "csr_matvec", "edges_to_csr", "bfs_frontier"],
    "C": ["prefix_sum_sequential", "scan_hillis_steele", "scan_blelloch", "lcs_full_table", "lcs_rolling"],
    "D": ["axis_sums", "gather", "aos_to_soa", "tiled_transpose"],
}
OPTIONAL = ["apply_single_qubit_gate", "lif_event_step"]
ALL_NAMES = ["StackBase", "QueueBase"] + REQUIRED + [n for r in ROUTE_TASKS.values() for n in r] + OPTIONAL
_override = None


def task_cells(path=NOTEBOOK):
    nb = json.loads(Path(path).read_text(encoding="utf-8"))
    result = []
    for i, cell in enumerate(nb["cells"]):
        source = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        if cell["cell_type"] == "code" and source.lstrip().startswith(TASK_PREFIXES):
            result.append((i, source))
    return result


def task_names(path=NOTEBOOK):
    """課題のセル・準備のセルで定義される名前（関数・クラス）"""
    names = []
    for _, source in task_cells(path):
        for node in ast.parse(source).body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                names.append(node.name)
    return names


@functools.lru_cache(maxsize=None)
def _load_file(path):
    namespace = {"__name__": "e2_notebook_tasks"}
    for i, source in task_cells(path):
        exec(compile(source, f"<Notebook のセル {i + 1}>", "exec"), namespace)
    return namespace


def set_namespace(namespace):
    """namespace（例：Notebook の globals()）の関数・クラスでテストする。None で保存されたファイルに戻す"""
    global _override
    if namespace is None:
        _override = None
        return
    names = task_names() if NOTEBOOK.is_file() else ALL_NAMES     # Colab で Notebook のファイルが Starter のフォルダの外にある場合
    _override = {name: namespace[name] for name in names if name in namespace}


def load_namespace():
    return _override if _override is not None else _load_file(str(NOTEBOOK))


def final_required():
    routes = [r.strip() for r in os.environ.get("E2_FINAL_ROUTES", "").split(",") if r.strip()]
    if not routes:
        return set()
    return set(REQUIRED) | {n for r in routes for n in ROUTE_TASKS.get(r, [])}


def _missing(name, detail):
    if name in final_required():
        raise AssertionError(f"提出前の確認：必須の課題 {name} が未実装です（{detail}）")
    raise unittest.SkipTest(f"{name}（またはその中で使う関数）が未実装")


class StudentFunctions:
    """student.名前(...) で Notebook の関数・クラスを使う。未実装ならテストをスキップする（E2_FINAL_ROUTES では失敗）"""

    def __getattr__(self, name):
        namespace = load_namespace()
        if name not in namespace:
            if name in final_required():
                raise AssertionError(f"提出前の確認：{name} が Notebook にありません")
            raise unittest.SkipTest(f"{name} が Notebook にありません（セルを消していませんか）")
        obj = namespace[name]
        if isinstance(obj, type):
            return _wrap_class(name, obj)

        @functools.wraps(obj)
        def call(*args, **kwargs):
            try:
                return obj(*args, **kwargs)
            except NotImplementedError:
                _missing(name, "NotImplementedError")
        return call


def _wrap_class(name, cls):
    """クラスのメソッドの NotImplementedError をスキップに変える（インスタンスの型は元のクラスのまま）"""
    class Wrapped(cls):
        pass
    for attr, value in list(vars(cls).items()):
        if callable(value) and not attr.startswith("__"):
            def make(f, a=attr):
                @functools.wraps(f)
                def method(self, *args, **kwargs):
                    try:
                        return f(self, *args, **kwargs)
                    except NotImplementedError:
                        _missing(name, f"{a} が NotImplementedError")
                return method
            setattr(Wrapped, attr, make(value))
    Wrapped.__name__ = cls.__name__
    return Wrapped


student = StudentFunctions()
