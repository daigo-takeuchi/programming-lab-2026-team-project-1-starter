"""E3：Notebook の動作確認とテストの実行（【教員提供コード】このファイルは編集しなくてよい）

■ 動作確認（ほかのトピックと同じ記号）
  check(label, func, args, expected=None, predicate=None, mutates=False)
      [OK] 期待どおり ／ [NG] 結果が違う・変えてはいけない引数が変わった ／ [未実装] NotImplementedError ／
      [エラー] それ以外の例外（実装の誤り。種類・メッセージ・場所を表示する）
  check_raises(label, func, args, error_type) ： error_type の例外が出て、引数が変わっていなければ [OK]
  check_state(label, func, args, predicate)   ： 実行した後の結果と引数を predicate(結果, 引数) で確かめる
  run_if_implemented(func, *args)             ： 未実装なら [スキップ] と表示して None（実験用。ほかの例外は隠さない）
  summary() / reset()

  args には「引数のタプルを作る関数」も渡せる（その中の未実装は [未実装] と表示される）。
  1 回の確認には時間の上限（TIME_LIMIT_S 秒）がある（Linux・macOS・Colab。Windows では上限なし）。

■ 数値の比較
  close(a, b, rtol, atol) ： 浮動小数点の比較（入れ子のリストにも使える）

■ 進み具合とテスト
  progress(namespace, routes)    ： 必須の課題（共通 Core と選んだルート）のうち、まだ未実装のものの一覧
  run_tests(namespace=globals()) ： **今のカーネルの関数**で tests/ の unittest を実行する（保存していない変更も対象。Colab 用）
  run_tests()                    ： 保存された Notebook のファイルの関数で実行する（コマンドの python -m unittest と同じ）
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

# 課題の一覧（tests/notebook_tasks.py と同じ。Notebook の課題のセルの関数名）
REQUIRED_CORE = ["ann_forward", "lif_step", "dense_to_events", "events_to_dense", "temporal_signature",
                 "compare_anchor_pairs", "bits_to_index", "select_lut_row", "latency_transform"]
ROUTE_TASKS = {
    "A": ["multi_lut_transform", "quantize_latency", "quantized_lut_index", "estimate_lut_storage", "index_change_rate"],
    "B": ["matrix_to_adjacency_list", "propagate_dense", "propagate_sparse_events", "count_synaptic_operations"],
    "C": ["build_hopfield_weights", "hopfield_update", "hopfield_energy", "recall_pattern", "hamming_distance"],
    "D": ["reservoir_step", "collect_reservoir_states", "build_delay_targets", "split_train_test", "predict_readout"],
}
OPTIONAL = ["izhikevich_step", "stdp_weight_change", "compute_arrival_times", "recurrent_lut_run"]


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
    own = [f for f in frames if not f.filename.endswith("snncheck.py")]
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


def implemented(namespace, name):
    """namespace の name が実装済みなら True。未実装（本体が NotImplementedError だけ）・見つからないなら False

    関数を実行せずに、ソースの本体（docstring を除く）が raise NotImplementedError だけかで判定する
    （実装の誤りは動作確認と unittest で見つける）。ソースが読めない場合は実装済みとみなす。
    """
    import ast
    import inspect
    import textwrap
    func = namespace.get(name)
    if func is None:
        return False
    try:
        tree = ast.parse(textwrap.dedent(inspect.getsource(func)))
    except (OSError, TypeError, SyntaxError):
        return True
    node = tree.body[0]
    body = node.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant):
        body = body[1:]
    if len(body) != 1 or not isinstance(body[0], ast.Raise):
        return True
    exc = body[0].exc
    target = exc.func if isinstance(exc, ast.Call) else exc
    return not (isinstance(target, ast.Name) and target.id == "NotImplementedError")


def progress(namespace, routes=()):
    """必須（共通 Core と選んだルート）の課題のうち、未実装のものを表示する。すべて実装済みなら True"""
    routes = [r for r in routes if r in ROUTE_TASKS]
    required = REQUIRED_CORE + [n for r in sorted(routes) for n in ROUTE_TASKS[r]]
    missing = [n for n in required if not implemented(namespace, n)]
    optional = [n for r in ROUTE_TASKS for n in ROUTE_TASKS[r] if n not in required] + OPTIONAL
    done_opt = [n for n in optional if implemented(namespace, n)]
    print(f"必須の課題（共通 Core と Route {', '.join(sorted(routes)) or '未選択'}）："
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
