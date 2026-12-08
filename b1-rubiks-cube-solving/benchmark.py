"""B-1：探索性能の測定（【教員提供コード】このファイルは編集しなくてよい）

- load_scramble_cases()       : data/scramble_cases.json のテスト用スクランブルを読む
- run_benchmark(...)          : 同じ条件で複数の探索アルゴリズムを実行し、結果を表（dict のリスト）にする
- print_table(rows)           : 結果の表を表示する
- save_csv(rows, path)        : 結果を CSV に保存する（results/ など。大きな結果を commit しない）
- measure_peak_memory(...)    : tracemalloc で、探索 1 回のメモリ使用量の最大値を測る

測定のルール:
  - 探索関数には、スクランブルの操作列ではなく**スクランブル後の状態**を渡す。
  - 時間は探索関数の中で time.perf_counter() で測る（状態の生成・表示・検証の時間は含まない）。
  - repeat 回測って、時間は中央値を使う。展開ノード数などは毎回同じになるはず（違えばエラーにする）。
  - 解が見つかったときは、解を開始状態に適用して完成状態になるかを確かめる（verified 列）。
    正しくない解の行は、性能を比べる前に直すこと。
  - 未実装（NotImplementedError）のアルゴリズムは、[未実装] と表示して飛ばす。
"""

import csv
import json
import statistics
import tracemalloc
from pathlib import Path

import cube
from search_common import DEFAULT_MAX_DEPTH, DEFAULT_MAX_NODES, DEFAULT_TIMEOUT, SOLVED

CASES_PATH = Path(__file__).resolve().parent / "data" / "scramble_cases.json"

COLUMNS = ["size", "case_id", "scramble_length", "algorithm", "move_set", "max_depth", "max_nodes",
           "status", "solution_length", "verified", "expanded", "generated", "duplicates",
           "max_frontier", "visited", "time_median"]


def load_scramble_cases(path=CASES_PATH):
    """テスト用スクランブルを読む。戻り値は dict のリスト（id, size, scramble, ...）"""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["cases"]


def find_case(case_id, path=CASES_PATH):
    """id でテスト用スクランブルを 1 つ探す"""
    for case in load_scramble_cases(path):
        if case["id"] == case_id:
            return case
    raise KeyError(f"テスト用スクランブルがありません: {case_id}")


def case_state(case):
    """テスト用スクランブルの、スクランブル後の状態を返す"""
    return cube.scramble(case["scramble"], case["size"])


def _move_set_name(moves):
    for name, move_set in cube.MOVE_SETS.items():
        if tuple(moves) == move_set:
            return name
    return "custom(" + " ".join(moves) + ")"


def _solves(start, solution):
    state = cube.apply_moves(start, solution)
    return all(len(set(cube.face_stickers(state, f))) == 1 for f in cube.FACES)


def run_benchmark(algorithms, cases, moves=None, max_depth=DEFAULT_MAX_DEPTH, max_nodes=DEFAULT_MAX_NODES,
                  timeout_seconds=DEFAULT_TIMEOUT, repeat=3, quiet=False):
    """同じ条件で、複数の探索アルゴリズムを実行する

    algorithms : {"名前": 探索関数} の dict（例: {"BFS": search.bfs, "DFS": search.depth_limited_dfs}）
    cases      : テスト用スクランブル（load_scramble_cases() の要素）のリスト
    moves      : 操作の集合（None ならキューブのサイズの標準。すべてのアルゴリズムで同じものを使う）
    戻り値     : 結果の行（dict）のリスト。列は COLUMNS。
    """
    rows = []
    for case in cases:
        start = case_state(case)
        case_moves = tuple(moves) if moves is not None else cube.default_moves(case["size"])
        for name, func in algorithms.items():
            results = []
            try:
                for _ in range(repeat):
                    results.append(func(start, case_moves, max_depth=max_depth, max_nodes=max_nodes,
                                        timeout_seconds=timeout_seconds))
            except NotImplementedError:
                if not quiet:
                    print(f"[未実装] {name} は未実装なので飛ばします")
                continue
            first = results[0]
            keys = [(r.status, r.solution, r.expanded, r.generated) for r in results]
            if first.status == SOLVED and any(k != keys[0] for k in keys):
                raise RuntimeError(f"{name} の結果が実行ごとに違います（{case['id']}）")
            verified = None if first.solution is None else _solves(start, first.solution)
            rows.append({
                "size": case["size"], "case_id": case["id"], "scramble_length": len(cube.parse_moves(case["scramble"])),
                "algorithm": name, "move_set": _move_set_name(case_moves), "max_depth": max_depth,
                "max_nodes": max_nodes, "status": first.status, "solution_length": first.solution_length,
                "verified": verified, "expanded": first.expanded, "generated": first.generated,
                "duplicates": first.duplicates, "max_frontier": first.max_frontier, "visited": first.visited,
                "time_median": statistics.median(r.elapsed for r in results),
            })
            if verified is False and not quiet:
                print(f"[NG] {name} の解を適用しても完成状態になりません（{case['id']}）。性能を比べる前に直してください。")
    return rows


def _in_notebook():
    try:
        from IPython import get_ipython
        ip = get_ipython()
        return ip is not None and "IPKernelApp" in ip.config
    except Exception:          # noqa: BLE001
        return False


def _html_table(table):
    """Notebook の中の表（HTML。数値は右寄せ）。表示だけで、値・列は文字の表と同じ"""
    import html
    from IPython.display import HTML, display

    def num(v):
        try:
            float(v.replace(",", ""))
            return True
        except ValueError:
            return False
    th = "".join(f'<th style="text-align:center;padding:4px 10px;border-bottom:2px solid #555">{html.escape(c)}</th>' for c in table[0])
    body = "".join("<tr>" + "".join(f'<td style="text-align:{"right" if num(v) else "left"};padding:3px 10px;border-bottom:1px solid #ddd">'
                                    f'{html.escape(v)}</td>' for v in r) + "</tr>" for r in table[1:])
    display(HTML(f'<table style="border-collapse:collapse;font-size:14px;margin:6px 0"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'))


def print_table(rows, columns=("case_id", "scramble_length", "algorithm", "status", "solution_length",
                               "verified", "expanded", "generated", "duplicates", "max_frontier",
                               "visited", "time_median")):
    """結果の表を表示する（Notebook の中では HTML の表。それ以外は文字の表。値・列は同じ）"""
    if not rows:
        print("（結果がありません）")
        return

    def fmt(value):
        if isinstance(value, float):
            return f"{value:.4f}"
        if isinstance(value, int) and not isinstance(value, bool):
            return f"{value:,}"
        return "-" if value is None else str(value)

    table = [list(columns)] + [[fmt(row[c]) for c in columns] for row in rows]
    if _in_notebook():          # v1.2 Visual Learning Edition：Notebook の中では HTML の表
        return _html_table(table)
    widths = [max(len(r[i]) for r in table) for i in range(len(columns))]
    for i, r in enumerate(table):
        print("  ".join(v.rjust(w) if i else v.ljust(w) for v, w in zip(r, widths)))
        if i == 0:
            print("  ".join("-" * w for w in widths))


def save_csv(rows, path):
    """結果を CSV に保存する（フォルダがなければ作る）"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def measure_peak_memory(func, start, *args, **kwargs):
    """tracemalloc で探索 1 回のメモリ使用量の最大値（バイト）を測る。(結果, 最大値) を返す。

    注意: tracemalloc を使うと探索が数倍遅くなるので、時間の測定とは別に実行する。
          測れるのは Python が確保したメモリだけで、プロセス全体のメモリ使用量とは一致しない。
    """
    tracemalloc.start()
    try:
        result = func(start, *args, **kwargs)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return result, peak
