"""【教員用】E1 の地図・動的シナリオ・マニフェストを決定的に生成する（配布しない）

- すべて人工的に作った地図（synthetic）。実際に測った環境のデータ・公開ベンチマーク（Moving AI など）は含めない。
- 乱数は random.Random(固定の seed) だけ。同じスクリプトから同じファイルができる（--check で確かめる）。
- 旧 E1 のサンプル地図 3 つ（simple・maze・blocked）は legacy として新しい形式に変換して引き継ぐ（docs/legacy/maps/ が原本）。

使い方（e1-robot-path-planning ディレクトリで）: python3 scripts/make_maps.py [--check]
"""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA = PROJECT_DIR / "data"
SEED = 20261202


def rect(cells, r0, c0, r1, c1, v="#"):
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1):
            cells[r][c] = v


def blank(h, w):
    cells = [["."] * w for _ in range(h)]
    rect(cells, 0, 0, 0, w - 1)
    rect(cells, h - 1, 0, h - 1, w - 1)
    rect(cells, 0, 0, h - 1, 0)
    rect(cells, 0, w - 1, h - 1, w - 1)
    return cells


def safe_cell(cells, desired, res, min_clear=0.25):
    """desired に最も近い（同じ距離なら行・列の小さい）セルのうち、中心から障害物・地図の辺まで min_clear [m] 以上離れたもの"""
    h, w = len(cells), len(cells[0])
    occ = [(r, c) for r in range(h) for c in range(w) if cells[r][c] == "#"]

    def clear(r, c):
        x, y = (c + 0.5) * res, (h - r - 0.5) * res
        d = min(x, w * res - x, y, h * res - y)
        for orow, ocol in occ:
            dx = max(ocol * res - x, 0.0, x - (ocol + 1) * res)
            dy = max((h - orow - 1) * res - y, 0.0, y - (h - orow) * res)
            d = min(d, (dx * dx + dy * dy) ** 0.5)
        return d
    order = sorted(((r - desired[0]) ** 2 + (c - desired[1]) ** 2, r, c) for r in range(h) for c in range(w) if cells[r][c] == ".")
    for _, r, c in order:
        if clear(r, c) >= min_clear - 1e-9:
            return (r, c)
    raise ValueError("余裕のあるセルがありません")


def safe_queries(cells, wanted, res):
    return [(safe_cell(cells, a, res), safe_cell(cells, b, res)) for a, b in wanted]


def put(cells, s, g):
    cells[s[0]][s[1]] = "S"
    cells[g[0]][g[1]] = "G"
    return ["".join(r) for r in cells]


def tiny_maps():
    m = {}
    m["tiny_open"] = (["S..", "...", "..G"], 1.0, "障害物なし。4 近傍 4 手・8 近傍 2 手（コスト 2√2）")
    m["tiny_wall"] = (["S.#..", "..#..", "....G"], 1.0, "壁を回り込む。4 近傍で 6 手")
    m["tiny_blocked"] = (["S.#..", "..#.G", "..#.."], 1.0, "壁で分断。到達不能")
    m["tiny_corner"] = (["S#", "#G"], 1.0, "角の斜めのすり抜け（corner cutting）を禁止すると到達不能")
    m["tiny_corner_side"] = (["S.", "#G"], 1.0, "片側が障害物の斜め移動は禁止。S→右→G の 2 手（コスト 2）")
    m["tiny_weighted"] = ([".....", "S#...", "....G"], 1.0, "8 近傍：BFS は 5 手・コスト 3+2√2、Dijkstra は 5 手・コスト 5")
    m["tiny_narrow"] = (["#######", "#S...G#", "#######"], 0.1, "幅 1 セル（0.1 m）の通路。質点なら通れるが、半径 0.05 m 以上の円は通れない（接触も衝突）")
    return m


def small_maps(rng):
    m = {}
    c = blank(20, 30)
    for r0, c0, r1, c1 in ((4, 5, 7, 10), (11, 14, 15, 17), (4, 20, 6, 25), (13, 4, 16, 8)):
        rect(c, r0, c0, r1, c1)
    m["room"] = (put(c, (2, 2), (17, 27)), 0.1, "部屋の中に机などの障害物 4 つ")
    c = blank(12, 40)
    rect(c, 5, 1, 6, 38)
    for door in (6, 20, 33):
        rect(c, 5, door, 6, door + 2, ".")
    m["corridor"] = (put(c, (2, 2), (9, 37)), 0.1, "上下 2 本の廊下を 3 つの扉（幅 0.3 m）でつなぐ")
    c = blank(30, 40)
    for r0 in range(4, 26, 5):
        for c0 in (4, 22):
            rect(c, r0, c0, r0 + 1, c0 + 13)
    m["warehouse"] = (put(c, (1, 1), (28, 38)), 0.1, "棚の列（通路の幅 0.3 m）")
    c = blank(25, 35)
    for _ in range(14):
        h, w = rng.randint(2, 4), rng.randint(2, 5)
        r0, c0 = rng.randint(2, 25 - 2 - h), rng.randint(3, 35 - 3 - w)
        rect(c, r0, c0, r0 + h - 1, c0 + w - 1)
    m["multi_obstacle"] = (put(c, (1, 1), (23, 33)), 0.1, "大きさの違う長方形の障害物 14 個（乱数、seed 固定）")
    return m


def legacy_maps():
    m = {}
    for name in ("simple", "maze", "blocked"):
        rows = [r for r in (PROJECT_DIR / "docs" / "legacy" / "maps" / f"{name}_map.txt").read_text(encoding="utf-8").splitlines() if r]
        m[f"legacy_{name}"] = (rows, 0.2, f"旧 E1 の {name}_map.txt（4 近傍・コスト 1 の教材）を変換")
    return m


def realistic_maps(rng):
    m = {}
    # オフィス：上下に部屋が並び、中央に廊下。扉の幅 0.8 m（8 セル）
    c = blank(40, 60)
    rect(c, 15, 1, 15, 58)
    rect(c, 24, 1, 24, 58)
    for x in range(12, 60, 12):
        rect(c, 1, x, 14, x)
        rect(c, 25, x, 38, x)
    for x0 in range(2, 58, 12):
        rect(c, 15, x0 + 2, 15, x0 + 9, ".")
        rect(c, 24, x0 + 2, 24, x0 + 9, ".")
    for x0 in range(2, 58, 12):
        rect(c, 4, x0 + 2, 6, x0 + 6)
        rect(c, 30, x0 + 3, 32, x0 + 7)
    q = safe_queries(c, [((2, 2), (37, 57)), ((37, 2), (2, 57)), ((20, 2), (8, 40)), ((10, 15), (33, 45))], 0.1)
    m["office"] = (put(c, *q[0]), 0.1, "人工のオフィス（部屋・机・廊下・幅 0.8 m の扉）。開始・目標は障害物から 0.25 m 以上離れたセル", q)
    c = blank(50, 70)
    for r0 in range(5, 45, 6):
        for c0 in (5, 25, 45):
            rect(c, r0, c0, r0 + 2, c0 + 15)
    rect(c, 20, 40, 30, 43)
    q = safe_queries(c, [((1, 1), (48, 68)), ((48, 1), (1, 68)), ((24, 1), (24, 68)), ((3, 35), (46, 35))], 0.1)
    m["warehouse_large"] = (put(c, *q[0]), 0.1, "人工の倉庫（棚の列・通路の幅 0.3 m・柱）。開始・目標は障害物から 0.25 m 以上離れたセル", q)
    c = blank(40, 60)
    rect(c, 13, 1, 13, 58)
    rect(c, 26, 1, 26, 58)
    for x in range(10, 60, 10):
        rect(c, 1, x, 12, x)
        rect(c, 27, x, 38, x)
    for x0 in range(1, 59, 10):
        rect(c, 13, x0 + 3, 13, x0 + 6, ".")
        rect(c, 26, x0 + 3, 26, x0 + 6, ".")
    for _ in range(10):
        r0, c0 = rng.randint(16, 22), rng.randint(5, 55)
        rect(c, r0, c0, r0 + 1, c0 + 1)
    q = safe_queries(c, [((19, 2), (19, 57)), ((5, 3), (33, 55)), ((33, 5), (5, 53)), ((19, 30), (3, 3))], 0.1)
    m["hospital"] = (put(c, *q[0]), 0.1, "人工の病棟（病室・扉の幅 0.4 m・廊下の台車などの障害物 10 個）。開始・目標は障害物から 0.25 m 以上離れたセル", q)
    return m


def arm_map():
    c = [["."] * 40 for _ in range(30)]
    rect(c, 8, 5, 12, 10)
    rect(c, 6, 26, 10, 31)
    rect(c, 0, 0, 0, 39)
    return (["".join(r) for r in c], 0.1, "Route D（発展）：2 リンクのアームの作業空間（障害物 2 つ。アームの根元は (2.0, 0.3) m）")


def scenarios():
    s = {}
    c = blank(9, 20)
    s["dyn_appear"] = {"rows": put(c, (4, 1), (4, 18)), "resolution": 0.1, "sensor_range": 3.0, "max_steps": 80, "hidden": [],
                       "events": [{"t": 6, "cells": [[r, 10] for r in range(2, 7)], "value": 1}],
                       "description": "時刻 6 に、まっすぐの経路の上に壁（5 セル）が出現する"}
    c = blank(11, 22)
    rect(c, 5, 1, 5, 20)
    rect(c, 5, 2, 5, 3, ".")
    rect(c, 5, 18, 5, 19, ".")
    s["dyn_closure"] = {"rows": put(c, (2, 2), (2, 19)), "resolution": 0.1, "sensor_range": 2.5, "max_steps": 120, "hidden": [],
                        "events": [{"t": 4, "cells": [[r, 11] for r in range(1, 5)], "value": 1}],
                        "description": "上の通路が時刻 4 に閉鎖される。下の通路を回る必要がある"}
    c = blank(11, 20)
    ev = []
    wave = list(range(1, 8)) + list(range(8, 1, -1))          # 行 1→8→2 の往復（周期 14）
    prev = []
    for t in range(0, 60):
        r = wave[(t + 10) % 14]
        cells = [[r, 9], [r, 10], [r + 1, 9], [r + 1, 10]]
        if prev:
            ev.append({"t": t, "cells": prev, "value": 0})
        ev.append({"t": t, "cells": cells, "value": 1})
        prev = cells
    s["dyn_moving"] = {"rows": put(c, (5, 1), (5, 18)), "resolution": 0.1, "sensor_range": 2.0, "max_steps": 120, "hidden": [],
                       "events": ev, "description": "2×2 セルの障害物が、列 9〜10 を上下に往復する（1 ステップに 1 セル。初めの計画のまま進むと時刻 8 にぶつかる）"}
    c = blank(13, 24)
    s["dyn_hidden"] = {"rows": put(c, (6, 1), (6, 22)), "resolution": 0.1, "sensor_range": 2.0, "max_steps": 150,
                       "hidden": [[r, 12] for r in range(1, 11)] + [[r, 17] for r in range(3, 12)], "events": [],
                       "description": "地図にない静的な壁 2 枚（初めの地図では自由に見える）。観測して初めて分かる"}
    c = blank(9, 20)
    rect(c, 1, 9, 7, 9)
    rect(c, 4, 9, 4, 9, ".")
    s["dyn_dead_end"] = {"rows": put(c, (4, 2), (4, 17)), "resolution": 0.1, "sensor_range": 3.0, "max_steps": 80, "hidden": [],
                         "events": [{"t": 3, "cells": [[4, 9]], "value": 1}],
                         "description": "唯一の通り道が時刻 3 に閉じる。到達不能（安全に停止するのが正しい振る舞い）"}
    return s


def dump(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def density(rows):
    cells = "".join(rows)
    return round(cells.count("#") / len(cells), 4)


def build():
    rng = random.Random(SEED)
    files, manifest = {}, {"seed": SEED, "generator": "教員用の生成スクリプト（配布しない）", "origin": "すべて人工（synthetic）。実測の環境データ・公開ベンチマークは含まない",
                           "maps": {}, "scenarios": {}}
    groups = [("tiny", tiny_maps()), ("small", small_maps(rng)), ("legacy", legacy_maps()), ("realistic", realistic_maps(rng))]
    groups.append(("arm", {"arm_cell": arm_map()}))
    for kind, maps in groups:
        for name, spec in maps.items():
            rows, res, desc = spec[:3]
            queries = spec[3] if len(spec) > 3 else []
            obj = {"name": name, "kind": kind, "resolution": res, "origin": [0.0, 0.0], "description": desc,
                   "source": "synthetic" if kind != "legacy" else "synthetic（旧 E1 の教材の地図を変換）",
                   "queries": [[list(a), list(b)] for a, b in queries], "rows": rows}
            data = dump(obj)
            files[f"maps/{name}.json"] = data
            manifest["maps"][name] = {"kind": kind, "height": len(rows), "width": len(rows[0]), "resolution_m": res,
                                      "density": density(rows), "description": desc, "queries": len(queries),
                                      "sha256": hashlib.sha256(data).hexdigest()}
    for name, sc in scenarios().items():
        data = dump(dict(sc, name=name))
        files[f"scenarios/{name}.json"] = data
        manifest["scenarios"][name] = {"description": sc["description"], "events": len(sc["events"]), "hidden": len(sc["hidden"]),
                                       "sha256": hashlib.sha256(data).hexdigest()}
    files["manifest.json"] = dump(manifest)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = build()
    if args.check:
        diff = [k for k, v in files.items() if not (DATA / k).exists() or (DATA / k).read_bytes() != v]
        print("一致" if not diff else f"違う: {diff}")
        return 1 if diff else 0
    for rel, data in files.items():
        (DATA / rel).parent.mkdir(parents=True, exist_ok=True)
        (DATA / rel).write_bytes(data)
    print(f"地図 {sum(k.startswith('maps/') for k in files)}、シナリオ {sum(k.startswith('scenarios/') for k in files)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
