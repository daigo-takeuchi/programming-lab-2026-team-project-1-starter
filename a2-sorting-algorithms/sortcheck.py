"""A-2：Notebook の動作確認（【教員提供コード】このファイルは編集しなくてよい）

  check(label, func, args, expected, predicate=None, mutates=False)
      func(*args) の結果を expected と比べて（または predicate(結果) で判定して）、次のどれかを表示する
      [OK]      期待どおり
      [NG]      結果が違う。または、変更してはいけない引数（元のリストなど）が関数の中で書き換えられた
      [未実装]  NotImplementedError が出た（まだ TODO のまま）
      [エラー]  それ以外の例外が出た（実装の誤り。隠さずに種類・メッセージ・場所を表示する）
      mutates=True は、引数を書き換えるのが仕様の関数（in-place のソート関数など）に使う。
  check_raises(label, func, args, error_type)
      func(*args) が error_type の例外を出し、**しかも引数が変更されていなければ** [OK]
      （失敗した処理がデータを途中まで変えてしまう誤りも [NG] にする）
  check_state(label, func, args, predicate)
      func(*args) を実行した**後の引数**を predicate(結果, 引数) で確かめる（更新の結果の確認用）
  check_sort(label, sort_func, values, in_place=True)
      ソート関数を values のコピーで実行し、昇順に並んだか・要素が増えたり減ったりしていないか・
      in-place の関数は戻り値が None でリスト自体が並んだか／out-of-place の関数は新しいリストを返し元を変えないか、を確かめる
  check_stable(label, sort_func, records, in_place=True)
      sortdata.Record（キーだけで大小を比べるレコード）を並べ、同じキーの要素の元の順番が保たれたか（安定か）を確かめる
  run_if_implemented(func, *args) : 未実装なら「[スキップ]」と表示して None を返す（実験用。ほかの例外は隠さない）
  summary() / reset()             : 集計

args には、引数のタプルの代わりに「引数のタプルを作る関数」（例：lambda: (索引を作る(),)）も渡せる。
その関数の中で未実装の関数を呼んでも、[未実装] として表示される（セルが止まらない）。
表示の記号は既存の統合 Starter と同じ（[OK]・[NG]・[未実装]・[スキップ]・[エラー]）。
"""

import copy
import traceback

_counts = {"OK": 0, "NG": 0, "未実装": 0, "エラー": 0}


def _short(value, limit=200):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " ..."


def _same(expected, actual):
    if isinstance(expected, float) and isinstance(actual, (int, float)) and not isinstance(actual, bool):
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
    frame = traceback.extract_tb(error.__traceback__)[-1]
    return [f"{type(error).__name__}: {error}", f"場所: {frame.name}() の中の「{frame.line}」"]


def _prepare(label, args):
    """(引数のタプル, None) または (None, 表示した状態)。args が関数なら、ここで呼んで引数を作る"""
    if not callable(args):
        return args, None
    try:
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


def _run_sort(sort_func, values, in_place):
    """(並べた結果, 問題点のリスト) を返す。ソート関数の例外はそのまま上に出す"""
    data = list(values)
    original = list(values)
    returned = sort_func(data)
    problems = []
    if in_place:
        if returned is not None:
            problems.append("in-place の関数は None を返す仕様です（並べたのは引数のリスト自体）")
        result = data
    else:
        if returned is data or not isinstance(returned, list):
            problems.append("out-of-place の関数は新しいリストを返す仕様です")
        if data != original:
            problems.append("out-of-place の関数が元のリストを変更しています")
        result = returned if isinstance(returned, list) else []
    return result, problems


def check_sort(label, sort_func, values, in_place=True):
    """sort_func で values のコピーを並べ、sorted(values) と一致するか（要素の過不足も含めて）確かめる"""
    try:
        result, problems = _run_sort(sort_func, values, in_place)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except RecursionError as error:
        return _record("エラー", label, ["RecursionError：再帰が深すぎます（終了条件・再帰の範囲を確かめる）"] + _error_lines(error))
    except Exception as error:        # noqa: BLE001
        return _record("エラー", label, ["実行中にエラーが起きました（未実装ではなく、実装の中に問題があります）"]
                       + _error_lines(error))
    expected = sorted(values)
    if len(result) != len(expected):
        problems.append(f"要素の数が変わりました（{len(values)} 個 → {len(result)} 個）")
    elif list(result) != expected:
        problems.append(f"期待される結果: {_short(expected)}")
        problems.append(f"実際の結果    : {_short(list(result))}")
    if problems:
        return _record("NG", label, problems)
    return _record("OK", label)


def check_stable(label, sort_func, records, in_place=True):
    """同じキーの Record の元の順番（tag の順）が、並べた後も保たれていれば [OK]"""
    try:
        result, problems = _run_sort(sort_func, records, in_place)
    except NotImplementedError:
        return _record("未実装", label, ["まだ実装されていません"])
    except Exception as error:        # noqa: BLE001
        return _record("エラー", label, ["実行中にエラーが起きました"] + _error_lines(error))
    expected = [r.tag for r in sorted(records)]          # Python の sorted は安定なので、正解の順番になる
    actual = [getattr(r, "tag", r) for r in result]
    if problems or actual != expected:
        return _record("NG", label, problems + [f"期待される順番: {_short(expected)}", f"実際の順番    : {_short(actual)}",
                                               "同じキーの要素の順番が入れかわっています（安定ではありません）" if not problems else ""])
    return _record("OK", label)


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
