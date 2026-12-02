"""E1：幾何の補助と、独立した衝突検証（【教員提供コード】このファイルは編集しなくてよい）

■ 衝突の定義（教材全体で共通）
    半径 r の円形ロボットが点 p にいるとき、**すべての障害物の box との距離が r より大きく**、かつ**地図の 4 辺との距離が r より大きい**なら衝突しない。
    距離がちょうど r（接している）・r より小さいときは衝突とする（安全側）。線分 p→q は、その上のすべての点が衝突しないとき衝突しない。

■ このモジュールの関数
    point_box_distance(p, box)           : 点と長方形の距離（長方形の中・辺の上なら 0）。学生の is_collision_free の中で使ってよい
    point_bounds_clearance(p, bounds)    : 点と地図の 4 辺の距離（地図の外なら負）
    clearance(p, boxes, bounds)          : 点のまわりの余裕（障害物と地図の辺までの最小の距離）
    verify_path(points, boxes, bounds, radius, step) :
        **学生の実装とは独立した検証**。各線分の上に間隔 step で点を取り、すべての点の clearance > radius かを確かめる。
        ⚠ 間隔をあけて調べるので、step より細い隙間・角をかすめる衝突を見逃す可能性がある（既定 step は解像度の 1/20）。
        厳密な線分の判定は学生の課題 is_collision_free（第1.4章）。両方を使って確かめる。
    path_length(points)                  : 折れ線の長さ
    angle_wrap(a)                        : 角度を (−π, π] に直す
"""

import math


def point_box_distance(p, box):
    xmin, ymin, xmax, ymax = box
    dx = max(xmin - p[0], 0.0, p[0] - xmax)
    dy = max(ymin - p[1], 0.0, p[1] - ymax)
    return math.hypot(dx, dy)


def point_bounds_clearance(p, bounds):
    xmin, ymin, xmax, ymax = bounds
    return min(p[0] - xmin, xmax - p[0], p[1] - ymin, ymax - p[1])


def clearance(p, boxes, bounds):
    d = point_bounds_clearance(p, bounds)
    for b in boxes:
        d = min(d, point_box_distance(p, b))
    return d


def verify_path(points, boxes, bounds, radius=0.0, step=None, resolution=0.1):
    """{"ok", "first_bad_segment", "min_clearance", "samples"}。points が None・空なら ok=False"""
    if not points:
        return {"ok": False, "first_bad_segment": None, "min_clearance": None, "samples": 0}
    step = step or resolution / 20.0
    best = math.inf
    samples = 0
    segs = list(zip(points, points[1:])) or [(points[0], points[0])]
    for i, (p, q) in enumerate(segs):
        n = max(1, int(math.ceil(math.dist(p, q) / step)))
        for k in range(n + 1):
            t = k / n
            pt = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            d = clearance(pt, boxes, bounds)
            samples += 1
            best = min(best, d)
            if d <= radius:
                return {"ok": False, "first_bad_segment": i, "min_clearance": best, "samples": samples}
    return {"ok": True, "first_bad_segment": None, "min_clearance": best, "samples": samples}


def path_length(points):
    if not points:
        return math.inf
    return sum(math.dist(p, q) for p, q in zip(points, points[1:]))


def angle_wrap(a):
    a = math.fmod(a + math.pi, 2 * math.pi)
    if a <= 0:
        a += 2 * math.pi
    return a - math.pi
