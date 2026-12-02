"""E1：Occupancy Grid と座標系（【教員提供コード】このファイルは編集しなくてよい）

■ Occupancy Grid（占有格子地図）
    grid.cells[r][c] の値：FREE（0、通れる）・OCCUPIED（1、障害物）・UNKNOWN（-1、まだ分からない）
    r は行（row、上から 0, 1, 2, …）、c は列（column、左から 0, 1, 2, …）。セルは (r, c) のタプルで表す。
    **探索で通れるのは FREE のセルだけ**（UNKNOWN は通れないものとして扱う。動的な再計画では別の扱いをする）。

■ 座標系（ワールド座標、単位 m）
    x は右向き、y は**上向き**。原点 origin = (x0, y0) は地図の**左下の角**。解像度 resolution [m/セル]。
    セル (r, c) の**中心**の座標：x = x0 + (c + 0.5)·res、 y = y0 + (H − r − 0.5)·res   （H は行の数）
    ⚠ 行の番号 r は上から数えるので、r が増えると y は**減る**。(r, c) と (x, y) を混同しないこと。
    セル (r, c) が占める正方形：x0 + c·res ≤ x ≤ x0 + (c+1)·res、 y0 + (H−r−1)·res ≤ y ≤ y0 + (H−r)·res

■ 連続空間（RRT・経路追従・衝突判定）
    障害物は、占有セルの正方形（軸に平行な長方形 box = (xmin, ymin, xmax, ymax)）の集まりとして表す（grid.boxes()）。
    地図の外は障害物とみなす（grid.bounds() の外へ出る経路は衝突）。

■ ヒューリスティック（A*）
    HEURISTICS["zero"・"manhattan"・"euclidean"・"octile"]：セルの単位（1 セル＝コスト 1）の推定コスト。
    4 近傍ではマンハッタン距離、8 近傍（斜め √2）ではオクタイル距離が「許容的かつ整合的」で最も情報が多い。
    8 近傍でマンハッタン距離を使うと許容的でなくなる（最短経路を見落とすことがある）。
"""

import json
import math

FREE, OCCUPIED, UNKNOWN = 0, 1, -1
SYMBOLS = {".": FREE, "#": OCCUPIED, "?": UNKNOWN}
TO_SYMBOL = {v: k for k, v in SYMBOLS.items()}
# 近傍の順序（固定）：上・右・下・左、つぎに 右上・右下・左下・左上（r の増加は「下」）
NEIGHBORS4 = [(-1, 0), (0, 1), (1, 0), (0, -1)]
NEIGHBORS8 = NEIGHBORS4 + [(-1, 1), (1, 1), (1, -1), (-1, -1)]
SQRT2 = math.sqrt(2.0)
LIMITS = {"max_cells": 250_000, "max_rrt_iterations": 20_000, "max_sim_steps": 5_000}


class GridMap:
    """Occupancy Grid。cells はタプルのタプル（変更できない）。変更したい場合は with_cells で新しい地図を作る"""

    def __init__(self, cells, resolution=0.1, origin=(0.0, 0.0), name="map"):
        rows = tuple(tuple(int(v) for v in row) for row in cells)
        if not rows or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
            raise ValueError("地図は空でない長方形の 2 次元配列にしてください")
        if any(v not in (FREE, OCCUPIED, UNKNOWN) for row in rows for v in row):
            raise ValueError("セルの値は FREE・OCCUPIED・UNKNOWN のどれか")
        if resolution <= 0:
            raise ValueError("resolution は正")
        if len(rows) * len(rows[0]) > LIMITS["max_cells"]:
            raise ValueError(f"地図が大きすぎます（{LIMITS['max_cells']} セルまで）")
        self.cells = rows
        self.height, self.width = len(rows), len(rows[0])
        self.resolution = float(resolution)
        self.origin = (float(origin[0]), float(origin[1]))
        self.name = name

    def __eq__(self, other):
        return isinstance(other, GridMap) and (self.cells, self.resolution, self.origin) == (other.cells, other.resolution, other.origin)

    __hash__ = None

    def __repr__(self):
        return f"GridMap({self.name}, {self.height}x{self.width}, res={self.resolution} m)"

    # ---- セル ----
    def in_bounds(self, cell):
        r, c = cell
        return 0 <= r < self.height and 0 <= c < self.width

    def value(self, cell):
        """地図の外は OCCUPIED"""
        return self.cells[cell[0]][cell[1]] if self.in_bounds(cell) else OCCUPIED

    def is_free(self, cell):
        return self.value(cell) == FREE

    def with_cells(self, changes):
        """{(r, c): 値} を反映した新しい地図（元の地図は変えない）"""
        rows = [list(r) for r in self.cells]
        for (r, c), v in changes.items():
            rows[r][c] = v
        return GridMap(rows, self.resolution, self.origin, self.name)

    def free_cells(self):
        return [(r, c) for r in range(self.height) for c in range(self.width) if self.cells[r][c] == FREE]

    def occupied_cells(self):
        return [(r, c) for r in range(self.height) for c in range(self.width) if self.cells[r][c] == OCCUPIED]

    def density(self):
        return len(self.occupied_cells()) / (self.height * self.width)

    # ---- 座標 ----
    def cell_to_world(self, cell):
        r, c = cell
        x0, y0 = self.origin
        return (x0 + (c + 0.5) * self.resolution, y0 + (self.height - r - 0.5) * self.resolution)

    def world_to_cell(self, point):
        """点を含むセル（境界上はセルの左・下の辺を含む側）。地図の外なら ValueError"""
        x0, y0 = self.origin
        c = math.floor((point[0] - x0) / self.resolution)
        r = self.height - 1 - math.floor((point[1] - y0) / self.resolution)
        if not self.in_bounds((r, c)):
            raise ValueError(f"地図の外の点: {point}")
        return (r, c)

    def cells_to_points(self, path):
        return None if path is None else [self.cell_to_world(c) for c in path]

    def cell_box(self, cell):
        r, c = cell
        x0, y0 = self.origin
        s = self.resolution
        return (x0 + c * s, y0 + (self.height - r - 1) * s, x0 + (c + 1) * s, y0 + (self.height - r) * s)

    def boxes(self, include_unknown=False):
        """障害物の正方形（box）のリスト。include_unknown=True なら UNKNOWN も障害物として含める"""
        kinds = (OCCUPIED, UNKNOWN) if include_unknown else (OCCUPIED,)
        return [self.cell_box((r, c)) for r in range(self.height) for c in range(self.width) if self.cells[r][c] in kinds]

    def bounds(self):
        x0, y0 = self.origin
        return (x0, y0, x0 + self.width * self.resolution, y0 + self.height * self.resolution)

    def render(self, path=None, marks=None):
        """文字の地図（# 障害物、. 自由、? 不明、* 経路、S・G）"""
        grid = [[TO_SYMBOL[v] for v in row] for row in self.cells]
        for cell in path or []:
            if self.in_bounds(cell):
                grid[cell[0]][cell[1]] = "*"
        for ch, cell in (marks or {}).items():
            if cell is not None and self.in_bounds(cell):
                grid[cell[0]][cell[1]] = ch
        return "\n".join("".join(row) for row in grid)


def parse_rows(rows, resolution=0.1, origin=(0.0, 0.0), name="map"):
    """文字の行（. # ? S G）から (GridMap, start, goal)。S・G は FREE のセル（なければ None）"""
    start = goal = None
    cells = []
    for r, line in enumerate(rows):
        row = []
        for c, ch in enumerate(line):
            if ch == "S":
                start, ch = (r, c), "."
            elif ch == "G":
                goal, ch = (r, c), "."
            if ch not in SYMBOLS:
                raise ValueError(f"不明な記号 {ch!r}（{r} 行 {c} 列）")
            row.append(SYMBOLS[ch])
        cells.append(row)
    return GridMap(cells, resolution, origin, name), start, goal


# ---- ヒューリスティック（セルの単位）----
def h_zero(a, b):
    return 0.0


def h_manhattan(a, b):
    return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))


def h_euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def h_octile(a, b):
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    return (SQRT2 - 1.0) * min(dr, dc) + max(dr, dc)


HEURISTICS = {"zero": h_zero, "manhattan": h_manhattan, "euclidean": h_euclidean, "octile": h_octile}


def to_json(grid, extra=None):
    return json.dumps(dict({"name": grid.name, "resolution": grid.resolution, "origin": list(grid.origin),
                            "rows": grid.render().split("\n")}, **(extra or {})), ensure_ascii=False)


def rrt_star_radius(n, gamma, eta):
    """RRT* の近傍の半径 r(n) = min(γ·sqrt(log n / n), η)（2 次元。n はノードの数、η は steer の最大距離）。
    漸近最適性の理論では γ が十分大きい（自由空間の面積で決まる下限より大きい）必要がある。教材では γ を実験の条件として扱う"""
    if n < 2:
        return eta
    return min(gamma * math.sqrt(math.log(n) / n), eta)
