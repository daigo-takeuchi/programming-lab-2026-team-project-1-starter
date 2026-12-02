"""E1：データの読み込みと、規模を変えた地図の生成（【教員提供コード】このファイルは編集しなくてよい）

すべての地図は**人工的に作ったもの**です（実際に測った環境のデータではありません。公開ベンチマークも同梱していません）。
data/manifest.json に、名前・種類・大きさ・解像度・障害物の密度・開始と目標・生成の条件・由来を記録しています。

    list_maps(kind=None)          : 地図の名前のリスト（kind："tiny"・"small"・"realistic"・"legacy"・"arm"）
    load_map(name)                : (GridMap, start, goal, meta)。meta["queries"] は複数の開始・目標の組（realistic）
    load_scenario(name)           : 動的な環境のシナリオ（Route B）。true_map・initial_known は GridMap
    list_scenarios()
    make_random_map(h, w, density, seed, resolution) : 乱数の障害物の地図（外周は壁。開始は左上、目標は右下の近く）
    make_corridor_map(width_cells, length_cells, resolution) : 幅を変えた狭い通路の地図（RQ3・RQ5）
    ARM                            : Route D（発展）の 2 リンクのアームの寸法
"""

import json
import math
import random
from pathlib import Path

import pathenv

DATA = Path(__file__).resolve().parent / "data"
ARM = {"lengths": [1.0, 0.8], "base": (2.0, 0.3), "link_radius": 0.05,
       "limits": [(-0.2, math.pi + 0.2), (-2.6, 2.6)]}


def _manifest():
    return json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))


def list_maps(kind=None):
    return sorted(n for n, m in _manifest()["maps"].items() if kind is None or m["kind"] == kind)


def load_map(name):
    d = json.loads((DATA / "maps" / f"{name}.json").read_text(encoding="utf-8"))
    grid, start, goal = pathenv.parse_rows(d["rows"], d["resolution"], tuple(d["origin"]), name)
    meta = {k: v for k, v in d.items() if k != "rows"}
    meta["queries"] = [tuple(map(tuple, q)) for q in d.get("queries", [])]
    return grid, start, goal, meta


def list_scenarios():
    return sorted(p.stem for p in (DATA / "scenarios").glob("*.json"))


def load_scenario(name):
    d = json.loads((DATA / "scenarios" / f"{name}.json").read_text(encoding="utf-8"))
    true_map, start, goal = pathenv.parse_rows(d["rows"], d["resolution"], (0.0, 0.0), name)
    hidden = [tuple(c) for c in d.get("hidden", [])]
    true_map = true_map.with_cells({c: pathenv.OCCUPIED for c in hidden})
    initial_known = true_map.with_cells({c: pathenv.FREE for c in hidden})
    return {"name": name, "description": d["description"], "true_map": true_map, "initial_known": initial_known,
            "start": start, "goal": goal, "events": d["events"], "sensor_range": d["sensor_range"],
            "max_steps": d["max_steps"], "hidden": hidden}


def make_random_map(height, width, density, seed=0, resolution=0.1):
    """外周は壁。内側の各セルを確率 density で障害物にする。開始 (1, 1)・目標 (h−2, w−2) は必ず通れるセルにする
    （到達できるとは限らない。到達不能も実験の結果として数える）"""
    if not (3 <= height and 3 <= width and height * width <= pathenv.LIMITS["max_cells"]) or not 0 <= density < 1:
        raise ValueError("大きさ・密度が範囲外")
    rng = random.Random(seed)
    cells = [[1 if r in (0, height - 1) or c in (0, width - 1) or rng.random() < density else 0 for c in range(width)]
             for r in range(height)]
    start, goal = (1, 1), (height - 2, width - 2)
    cells[start[0]][start[1]] = cells[goal[0]][goal[1]] = 0
    return pathenv.GridMap(cells, resolution, (0.0, 0.0), f"random_{height}x{width}_d{density}_s{seed}"), start, goal


def make_corridor_map(width_cells, length_cells=30, resolution=0.1):
    """左右の部屋（9×9 セル）を、幅 width_cells・長さ length_cells の通路でつないだ地図。開始・目標は左右の部屋の中央のセル
    （部屋の壁から 0.45 m 離れているので、半径 0.4 m 程度までのロボットでも開始・目標が膨張した障害物に入らない）"""
    if width_cells < 1 or width_cells > 9 or length_cells < 1:
        raise ValueError("通路の幅は 1〜9 セル")
    room = 9
    H = room + 2
    W = 2 + room + length_cells + room
    cells = [[1] * W for _ in range(H)]
    for r in range(1, H - 1):
        for c in range(1, 1 + room):
            cells[r][c] = 0
        for c in range(W - 1 - room, W - 1):
            cells[r][c] = 0
    top = (H - width_cells) // 2
    for r in range(top, top + width_cells):
        for c in range(1 + room, W - 1 - room):
            cells[r][c] = 0
    mid = H // 2
    return (pathenv.GridMap(cells, resolution, (0.0, 0.0), f"corridor_w{width_cells}"), (mid, 1 + room // 2), (mid, W - 2 - room // 2))
