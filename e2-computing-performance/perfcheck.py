"""E2：Notebook の動作確認・独立した検証・テストの実行（【教員提供コード】このファイルは編集しなくてよい）

■ 動作確認（E1 と同じ記号）
  check(label, func, args, expected=None, predicate=None, mutates=False)
      [OK] 期待どおり ／ [NG] 結果が違う・変えてはいけない引数が変わった ／ [未実装] NotImplementedError ／
      [エラー] それ以外の例外（実装の誤り。種類・メッセージ・場所を表示する）
  check_raises(label, func, args, error_type) ： error_type の例外が出て、引数が変わっていなければ [OK]
  check_state(label, func, args, predicate)   ： 実行した後の引数・オブジェクトの状態を predicate(結果, 引数) で確かめる
  run_if_implemented(func, *args)             ： 未実装なら [スキップ] と表示して None（実験用。ほかの例外は隠さない）
  summary() / reset()

  args には「引数のタプルを作る関数」も渡せる（その中の未実装は [未実装] と表示される）。
  1 回の確認には時間の上限（TIME_LIMIT_S 秒）がある（Linux・macOS・Colab。Windows では上限なし）。

■ 独立した検証（課題の実装とは別の、単純な方法で確かめる）
  is_sorted_permutation(original, result) ： result が original の要素（多重集合）を保ったまま昇順か
  stable_order_kept(records, key_index)    ： 同じキーのレコードの順序（元の番号）が保たれているか
  reachable_distances(adj, start)          ： 辺の緩和をくり返す方法での距離（BFS とは別の方法。-1 は到達不能）
  is_valid_traversal(adj, start, order)    ： 到達できる頂点をちょうど 1 回ずつ含み、各頂点が前に訪問した頂点の隣か
  close(a, b, rtol, atol)                  ： 浮動小数点の比較（入れ子のリストにも使える）

■ テストの実行（Notebook の中から）
  run_tests(namespace=globals())  ： **今のカーネルの関数**で tests/ の unittest を実行する（保存していない変更も対象）
  run_tests()                     ： 保存された Notebook のファイルの関数で実行する（コマンドの python -m unittest と同じ）
  progress(namespace, routes)     ： 必須の課題のうち、まだ未実装のものの一覧
"""

import contextlib
import copy
import io
import math
import signal
import threading
import traceback
import unittest
from pathlib import Path

_counts = {"OK": 0, "NG": 0, "未実装": 0, "エラー": 0}
TIME_LIMIT_S = 10


class CheckTimeout(Exception):
    """確認の時間の上限を超えた（無限ループの可能性）"""


@contextlib.contextmanager
def _limit(seconds=None):
    seconds = TIME_LIMIT_S if seconds is None else seconds
    if not (seconds and hasattr(signal, "setitimer") and threading.current_thread() is threading.main_thread()):
        yield
        return

    def handler(signum, frame):
        raise CheckTimeout(f"{seconds} 秒以内に終わりませんでした（無限ループ・止まらないくり返しの可能性）")
    old = signal.signal(signal.SIGALRM, handler)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def _short(value, limit=200):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def _same(expected, actual):
    if isinstance(expected, float) and isinstance(actual, (int, float)) and not isinstance(actual, bool):
        if expected == actual:
            return True
        if math.isinf(expected) or math.isnan(expected) or math.isinf(actual) or math.isnan(actual):
            return False
        return abs(expected - actual) <= 1e-9 * max(1.0, abs(expected))
    if isinstance(expected, dict) and isinstance(actual, dict):
        return expected.keys() == actual.keys() and all(_same(expected[k], actual[k]) for k in expected)
    if isinstance(expected, (list, tuple)) and isinstance(actual, (list, tuple)):
        return (type(expected) is type(actual) and len(expected) == len(actual)
                and all(_same(e, a) for e, a in zip(expected, actual)))
    if isinstance(expected, bool) or isinstance(actual, bool):
        return type(expected) is type(actual) and expected == actual
    return expected == actual


def _record(status, label, lines=()):
    _counts[status] += 1
    print(f"[{status}] {label}")
    for line in lines:
        print("     " + line)
    return status


def _error_lines(error):
    frames = traceback.extract_tb(error.__traceback__)
    own = [f for f in frames if not f.filename.endswith("perfcheck.py")]
    frame = (own or frames)[-1] if (own or frames) else None
    where = f"場所: {frame.name}() の中の「{frame.line}」" if frame else "場所: 不明"
    return [f"{type(error).__name__}: {error}", where]


def _prepare(label, args):
    if not callable(args):
        return args, None
    try:
        with _limit():
            return args(), None
    except NotImplementedError:
        return None, _record("未実装", label, ["まだ実装されていません（確認用のデータを作る関数・クラスが未実装）"])
    except Exception as error:        # noqa: BLE001
        return None, _record("エラー", label, ["確認用のデータを作る途中でエラーが起きました"] + _error_lines(error))


def check(label, func, args, expected=None, predicate=None, mutates=False):
    """func(*args) を実行して確かめる。mutates=False なら、引数が書き換えられたときも [NG] にする"""
    args, status = _prepare(label, args)
    if status:
        return status
    snapshot = copy.deepcopy(args)
    try:
        with _limit():
            actual = func(*args)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except Exception as error:        # noqa: BLE001
        return _record("エラー", label, ["実行中にエラーが起きました（未実装ではなく、実装の中に問題があります）"] + _error_lines(error))
    if not mutates and args != snapshot:
        return _record("NG", label, ["関数の中で引数（元のデータ）が書き換えられています。この関数は元のデータを変えない仕様です"])
    try:
        ok = predicate(actual) if predicate is not None else _same(expected, actual)
    except Exception as error:        # noqa: BLE001
        return _record("NG", label, ["結果の確認中にエラー（結果の形が違います）"] + _error_lines(error))
    if ok:
        return _record("OK", label)
    lines = [f"実際の結果    : {_short(actual)}"]
    if predicate is None:
        lines.insert(0, f"期待される結果: {_short(expected)}")
    return _record("NG", label, lines)


def check_raises(label, func, args, error_type=ValueError):
    """func(*args) が error_type の例外を出し、引数（データ）が変わっていなければ [OK]"""
    args, status = _prepare(label, args)
    if status:
        return status
    snapshot = copy.deepcopy(args)
    try:
        with _limit():
            func(*args)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except error_type:
        if args != snapshot:
            return _record("NG", label, [f"{error_type.__name__} は出ましたが、その前にデータが変更されています"])
        return _record("OK", label)
    except Exception as error:        # noqa: BLE001
        return _record("NG", label, [f"{error_type.__name__} ではない例外が出ました"] + _error_lines(error))
    return _record("NG", label, [f"{error_type.__name__} が出ませんでした"])


def check_state(label, func, args, predicate):
    """func(*args) を実行した後、predicate(結果, args) が True なら [OK]（状態の変化の確認用）"""
    args, status = _prepare(label, args)
    if status:
        return status
    try:
        with _limit():
            actual = func(*args)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except Exception as error:        # noqa: BLE001
        return _record("エラー", label, ["実行中にエラーが起きました（未実装ではなく、実装の中に問題があります）"] + _error_lines(error))
    try:
        ok = predicate(actual, args)
    except Exception as error:        # noqa: BLE001
        return _record("NG", label, ["結果の確認中にエラー（結果やデータの形が違います）"] + _error_lines(error))
    if ok:
        return _record("OK", label)
    return _record("NG", label, [f"実行後の結果: {_short(actual)}", f"実行後のデータ: {_short(args)}"])


def run_if_implemented(func, *args, **kwargs):
    """func を実行して結果を返す。未実装なら [スキップ] と表示して None を返す（ほかの例外は隠さない）"""
    try:
        return func(*args, **kwargs)
    except NotImplementedError:
        name = getattr(func, "__name__", "関数")
        print(f"[スキップ] {name}()（またはその中で使う関数）がまだ未実装です。実装した後にもう一度実行してください。")
        return None


def summary():
    print("集計: " + " / ".join(f"[{k}] {v}" for k, v in _counts.items()))
    return dict(_counts)


def reset():
    for k in _counts:
        _counts[k] = 0


# ---------------------------------------------------------------------- 独立した検証
def is_sorted_permutation(original, result):
    """result が昇順で、original と同じ要素を同じ個数ずつ含むか（数え上げで確かめる。ソートの実装は使わない）"""
    if len(original) != len(result):
        return False
    if any(result[i] > result[i + 1] for i in range(len(result) - 1)):
        return False
    counts = {}
    for x in original:
        counts[x] = counts.get(x, 0) + 1
    for x in result:
        if counts.get(x, 0) == 0:
            return False
        counts[x] -= 1
    return True


def stable_order_kept(records, key_index=0, tag_index=1):
    """records（(キー, 元の番号) のような組）で、同じキーのものが元の番号の昇順のままか"""
    last = {}
    for rec in records:
        k, tag = rec[key_index], rec[tag_index]
        if k in last and last[k] > tag:
            return False
        last[k] = tag
    return True


def reachable_distances(adj, start):
    """すべての辺の緩和を、値が変わらなくなるまでくり返して求めた距離（遅いが、キューを使う BFS とは独立）"""
    n = len(adj)
    dist = [-1] * n
    dist[start] = 0
    changed = True
    while changed:
        changed = False
        for u in range(n):
            if dist[u] < 0:
                continue
            for w in adj[u]:
                if dist[w] < 0 or dist[u] + 1 < dist[w]:
                    dist[w] = dist[u] + 1
                    changed = True
    return dist


def is_valid_traversal(adj, start, order):
    """探索の順序として最低限の条件：start から始まり、到達できる頂点をちょうど 1 回ずつ含み、各頂点が前に訪問した頂点の隣"""
    reach = {v for v, d in enumerate(reachable_distances(adj, start)) if d >= 0}
    if not order or order[0] != start or len(order) != len(set(order)) or set(order) != reach:
        return False
    seen = {start}
    for v in order[1:]:
        if not any(v in adj[u] for u in seen):
            return False
        seen.add(v)
    return True


def close(a, b, rtol=1e-9, atol=1e-12):
    """数値・入れ子のリストを相対誤差 rtol・絶対誤差 atol で比べる（NaN・Inf は一致とみなさない）"""
    if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
        return (isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b)
                and all(close(x, y, rtol, atol) for x, y in zip(a, b)))
    try:
        a, b = complex(a), complex(b)
    except (TypeError, ValueError):
        return a == b
    if any(math.isnan(v) or math.isinf(v) for v in (a.real, a.imag, b.real, b.imag)):
        return False
    return abs(a - b) <= atol + rtol * max(abs(a), abs(b))


# ---------------------------------------------------------------------- テストの実行
REQUIRED_STAGE1 = ["ArrayStack", "RingQueue", "linear_search", "binary_search", "build_graph", "bfs", "dfs",
                   "bubble_sort", "selection_sort", "insertion_sort", "merge_sort", "quick_sort", "heap_sort"]
REQUIRED_STAGE2 = ["sequential_reduce", "tree_reduce", "matmul_naive", "estimate_workload", "roofline_point"]
ROUTE_TASKS = {
    "A": ["matmul_blocked", "conv2d_direct", "im2col", "conv2d_im2col"],
    "B": ["dense_to_csr", "csr_matvec", "edges_to_csr", "bfs_frontier"],
    "C": ["prefix_sum_sequential", "scan_hillis_steele", "scan_blelloch", "lcs_full_table", "lcs_rolling"],
    "D": ["axis_sums", "gather", "aos_to_soa", "tiled_transpose"],
    "E": ["apply_single_qubit_gate", "lif_event_step"],
}

# 未実装かどうかを確かめるための、とても小さな呼び出し（結果の正しさは確かめない。正しさは動作確認と unittest で確かめる）
_PROBES = {
    "ArrayStack": lambda f: f(2).push(1), "RingQueue": lambda f: f(2).enqueue(1),
    "linear_search": lambda f: f([1], 1), "binary_search": lambda f: f([1], 1),
    "build_graph": lambda f: f(1, []), "bfs": lambda f: f([[]], 0), "dfs": lambda f: f([[]], 0),
    "bubble_sort": lambda f: f([2, 1]), "selection_sort": lambda f: f([2, 1]), "insertion_sort": lambda f: f([2, 1]),
    "merge_sort": lambda f: f([2, 1]), "quick_sort": lambda f: f([2, 1]), "heap_sort": lambda f: f([2, 1]),
    "sequential_reduce": lambda f: f([1.0, 2.0]), "tree_reduce": lambda f: f([1.0, 2.0]),
    "matmul_naive": lambda f: f([[1.0]], [[1.0]]), "estimate_workload": lambda f: f("axpy", (1,)),
    "roofline_point": lambda f: f(1.0, 1.0, 1.0, 1.0),
    "matmul_blocked": lambda f: f([[1.0]], [[1.0]], 1), "conv2d_direct": lambda f: f([[1.0]], [[1.0]]),
    "im2col": lambda f: f([[1.0]], 1, 1), "conv2d_im2col": lambda f: f([[1.0]], [[1.0]]),
    "dense_to_csr": lambda f: f([[1.0]]), "csr_matvec": lambda f: f([1.0], [0], [0, 1], [1.0]),
    "edges_to_csr": lambda f: f(1, []), "bfs_frontier": lambda f: f([0, 0], [], 0),
    "prefix_sum_sequential": lambda f: f([1]), "scan_hillis_steele": lambda f: f([1]), "scan_blelloch": lambda f: f([1]),
    "lcs_full_table": lambda f: f("a", "a"), "lcs_rolling": lambda f: f("a", "a"),
    "axis_sums": lambda f: f([1.0], 1, 1, 0), "gather": lambda f: f([1], [0]), "aos_to_soa": lambda f: f([{"x": 1}], ["x"]),
    "tiled_transpose": lambda f: f([1], 1, 1, 1),
    "apply_single_qubit_gate": lambda f: f([1, 0], ((1, 0), (0, 1)), 0, 1),
    "lif_event_step": lambda f: f([0.0], [], [0, 0], [], [], 1.0, 0.5),
}


def implemented(namespace, name):
    """namespace の name が実装済みなら True、未実装（NotImplementedError）・見つからないなら False。ほかの例外は「実装済み（誤りあり）」"""
    if name not in namespace:
        return False
    try:
        _PROBES[name](namespace[name])
    except NotImplementedError:
        return False
    except Exception:          # noqa: BLE001  誤りがあっても「実装はされている」（誤りは動作確認と unittest で見つける）
        return True
    return True


def progress(namespace, routes=()):
    """必須（Stage 1・2 と選んだルート）の課題のうち、未実装のものを表示する。すべて実装済みなら True"""
    required = REQUIRED_STAGE1 + REQUIRED_STAGE2 + [n for r in sorted(routes) for n in ROUTE_TASKS.get(r, []) if r != "E"]
    missing = [n for n in required if not implemented(namespace, n)]
    optional = [n for r in ROUTE_TASKS for n in ROUTE_TASKS[r] if n not in required]
    done_opt = [n for n in optional if implemented(namespace, n)]
    print(f"必須の課題（Stage 1・2 と Route {', '.join(sorted(r for r in routes if r != 'E')) or 'なし'}）："
          f"{len(required) - len(missing)} / {len(required)} 実装済み")
    if missing:
        print("  未実装:", ", ".join(missing))
    print(f"選択（選んでいないルート・発展）の実装済み: {len(done_opt)} / {len(optional)}")
    return not missing


def run_tests(namespace=None, start_dir=None, verbosity=1, pattern="test*.py"):
    """tests/ の unittest を実行して結果の要約を表示する。

    namespace=globals() を渡すと、**今のカーネルにある関数・クラス**でテストする（Colab のように Notebook のファイルを
    保存しても手元の .ipynb が更新されない環境で使う）。namespace=None なら、保存された Notebook のファイルの関数でテストする。
    """
    import sys
    root = Path(start_dir) if start_dir else Path(__file__).resolve().parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from tests import notebook_tasks
    notebook_tasks.set_namespace(namespace)
    try:
        suite = unittest.defaultTestLoader.discover(str(root / "tests"), pattern=pattern, top_level_dir=str(root))
        stream = io.StringIO()
        result = unittest.TextTestRunner(stream=stream, verbosity=verbosity).run(suite)
    finally:
        notebook_tasks.set_namespace(None)
    source = "今のカーネルの関数" if namespace is not None else f"保存された Notebook（{notebook_tasks.NOTEBOOK.name}）"
    print(f"テストの対象: {source}")
    print(f"実行 {result.testsRun}・失敗 {len(result.failures)}・エラー {len(result.errors)}・スキップ {len(result.skipped)}")
    reasons = {}
    for _, reason in result.skipped:
        reasons[reason] = reasons.get(reason, 0) + 1
    for reason, k in sorted(reasons.items(), key=lambda x: -x[1])[:8]:
        print(f"  スキップ {k:>3}：{reason}")
    if result.failures or result.errors:
        print(stream.getvalue()[-4000:])
    return result
