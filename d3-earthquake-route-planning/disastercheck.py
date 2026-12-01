"""D3：Notebook の動作確認（【教員提供コード】このファイルは編集しなくてよい）

  check(label, func, args, expected, predicate=None, mutates=False)
      func(*args) の結果を expected と比べて（または predicate(結果) で判定して）、次のどれかを表示する
      [OK]      期待どおり
      [NG]      結果が違う。または、変更してはいけない引数（元のグラフ・規制の表・イベントの列など）が関数の中で書き換えられた
      [未実装]  NotImplementedError が出た（まだ TODO のまま）
      [エラー]  それ以外の例外が出た（実装の誤り。隠さずに種類・メッセージ・場所を表示する）
      mutates=True は、引数を書き換えるのが仕様の関数（状態を更新する関数など）に使う。
  check_raises(label, func, args, error_type)
      func(*args) が error_type の例外を出し、**しかも引数が変更されていなければ** [OK]
      （失敗した処理がデータを途中まで変えてしまう誤りも [NG] にする）
  check_state(label, func, args, predicate)
      func(*args) を実行した**後の引数**を predicate(結果, 引数) で確かめる（更新の結果の確認用）
  run_if_implemented(func, *args) : 未実装なら「[スキップ]」と表示して None を返す（実験用。ほかの例外は隠さない）
  summary() / reset()             : 集計

確認の 1 回の実行には時間の上限（TIME_LIMIT_S = 10 秒）がある。超えると [エラー]（時間切れ：無限ループの可能性）と表示して、
カーネルを止めずに次の確認へ進む（Linux・macOS の SIGALRM を使う。Windows では上限なしで実行する）。

args には、引数のタプルの代わりに「引数のタプルを作る関数」（例：lambda: (索引を作る(),)）も渡せる。
その関数の中で未実装の関数を呼んでも、[未実装] として表示される（セルが止まらない）。
表示の記号は既存の統合 Starter と同じ（[OK]・[NG]・[未実装]・[スキップ]・[エラー]）。
"""

import contextlib
import copy
import math
import signal
import threading
import traceback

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
        if expected == actual:                     # math.inf どうし（inf − inf は nan になるので先に比べる）
            return True
        if math.isinf(expected) or math.isinf(actual) or math.isnan(actual):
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
    own = [f for f in frames if not f.filename.endswith("disastercheck.py")]      # 時間切れのときは、止まった学生のコードの行を示す
    frame = (own or frames)[-1]
    return [f"{type(error).__name__}: {error}", f"場所: {frame.name}() の中の「{frame.line}」"]


def _prepare(label, args):
    """(引数のタプル, None) または (None, 表示した状態)。args が関数なら、ここで呼んで引数を作る"""
    if not callable(args):
        return args, None
    try:
        with _limit():
            return args(), None
    except NotImplementedError:
        return None, _record("未実装", label, ["まだ実装されていません（確認用のデータを作る関数が未実装）"])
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
    except Exception as error:        # noqa: BLE001  学生のプログラムの誤りを表示するため
        return _record("エラー", label, ["実行中にエラーが起きました（未実装ではなく、実装の中に問題があります）"]
                       + _error_lines(error))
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
            return _record("NG", label, [f"{error_type.__name__} は出ましたが、その前にデータが変更されています（失敗した処理はデータを変えない仕様）"])
        return _record("OK", label)
    except Exception as error:        # noqa: BLE001
        return _record("NG", label, [f"{error_type.__name__} ではない例外が出ました"] + _error_lines(error))
    return _record("NG", label, [f"{error_type.__name__} が出ませんでした"])


def check_state(label, func, args, predicate):
    """func(*args) を実行した後、predicate(結果, args) が True なら [OK]（更新の後のデータの確認用）"""
    args, status = _prepare(label, args)
    if status:
        return status
    try:
        with _limit():
            actual = func(*args)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except Exception as error:        # noqa: BLE001
        return _record("エラー", label, ["実行中にエラーが起きました（未実装ではなく、実装の中に問題があります）"]
                       + _error_lines(error))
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


def reset():
    for k in _counts:
        _counts[k] = 0
