"""D2：配送データの読み込みと生成（【教員提供コード】このファイルは編集しなくてよい）

■ 共通の表し方（Notebook・テスト・実験で共通）
  地点        : 番号 0, 1, ..., n−1。points[i] = (x, y)。**番号 0 が配送拠点（depot）**（別の番号を depot に指定してもよい）
  コスト行列  : cost[i][j] = 地点 i から地点 j へ行くコスト（距離・時間）。cost[i][i] = 0。到達できなければ math.inf
                非対称でもよい（cost[i][j] != cost[j][i]）
  ルート      : 配送先の**訪問順**のリスト（拠点を含めない）。例 [3, 1, 2] は 拠点 → 3 → 1 → 2 → 拠点
  N           : **配送先の数**（拠点を除く）。地点の数は N + 1
  注文        : orders[i] = {"earliest", "latest", "service", "demand"}（地点 i での配送。どれも省略可）

■ 単位（混ぜない）
  Synthetic の座標・距離：km（平面座標）。時間：分（min）。重さ・量：個数または kg（関数ごとに明記）
  Amazon：移動時間は秒（s）、座標は拠点からの相対的な km
  日本の道路：長さは m、ノードの座標は緯度経度（度）と、局所的な平面座標 x_m・y_m（m）
  ドローン：距離 m、エネルギー Wh、電力 W、積載 g

■ 主な関数
  load_tiny(name) / TINY_NAMES                 : 手で確かめられる小さなデータ（期待値つき）
  make_points(n, distribution, seed, ...)      : Synthetic な配送地点（uniform・cluster・center）
  make_orders(points, seed, ...)               : Synthetic な注文（時間帯・サービス時間・需要）
  load_amazon_routes() / amazon_instance(i)    : Amazon Last Mile の実際の配送ルート 3 本（CC BY-NC 4.0）
  load_drone_flights() / load_drone_example()  : ドローンの実測飛行の要約と 1 便の時系列（CC BY 4.0）
  read_tsplib(path)                            : （任意）各自が取得した TSPLIB 形式のファイルを読む（同梱はしていない）
  tsplib_distance(a, b, edge_weight_type)      : TSPLIB の距離の規則（EUC_2D・CEIL_2D・GEO・ATT）

このファイルには、学生が実装する距離行列・ルート評価・探索の処理は書いていない
（tsplib_distance は TSPLIB の公式の距離の規則で、実験の距離行列は学生の build_cost_matrix で作る）。
"""

import csv
import json
import math
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
TINY_FILE = DATA_DIR / "tiny" / "tiny_instances.json"
AMAZON_FILE = DATA_DIR / "real" / "amazon" / "amazon_routes_small.json"
DRONE_SUMMARY = DATA_DIR / "real" / "drone" / "drone_flights_summary.csv"
DRONE_EXAMPLE = DATA_DIR / "real" / "drone" / "drone_flight_148_1hz.csv"
DISTRIBUTIONS = ("uniform", "cluster", "center")


# ---------------------------------------------------------------------------
# Tiny（手で確かめられるデータ）
# ---------------------------------------------------------------------------
def _load_tiny_file():
    return json.loads(TINY_FILE.read_text(encoding="utf-8"))["instances"]


TINY_NAMES = tuple(sorted(_load_tiny_file()))


def load_tiny(name):
    """Tiny のデータの辞書（コピー）。キーはデータごとに違う（説明は data/tiny/README.md と各データの "note"）"""
    data = _load_tiny_file()
    if name not in data:
        raise KeyError(f"Tiny のデータ {name!r} はありません（{', '.join(sorted(data))}）")
    inst = data[name]
    if "points" in inst:
        inst["points"] = [tuple(p) for p in inst["points"]]
    if "cost" in inst:
        inst["cost"] = [[math.inf if v is None else v for v in row] for row in inst["cost"]]
    if "graph" in inst:
        inst["graph"] = {u: [tuple(e) for e in nbrs] for u, nbrs in inst["graph"].items()}
    if "orders" in inst:
        inst["orders"] = {int(k): v for k, v in inst["orders"].items()}
    if "demands" in inst:
        inst["demands"] = {int(k): v for k, v in inst["demands"].items()}
    return inst


# ---------------------------------------------------------------------------
# Synthetic（再現できる人工データ）
# ---------------------------------------------------------------------------
def make_points(n, distribution="uniform", seed=0, size=10.0, depot="center", n_clusters=4, spread=0.8):
    """配送拠点（番号 0）と配送先 n 件の座標のリスト [(x, y), ...]（km）。同じ引数なら毎回同じ

    distribution : "uniform"（一様）、"cluster"（n_clusters 個のまとまり、標準偏差 spread km）、
                   "center"（中心に集中：正規分布、標準偏差 size/6 km。郊外ほど少ない）
    depot        : "center"（中央）・"corner"（左下の角）・"edge"（下の辺の中央）
    座標は 0〜size km の正方形の中に収める（はみ出した点は境界に寄せる）。
    """
    if not isinstance(n, int) or n < 0:
        raise ValueError("n は 0 以上の整数")
    if distribution not in DISTRIBUTIONS:
        raise ValueError(f"distribution は {DISTRIBUTIONS} のどれか")
    rng = random.Random(f"points-{distribution}-{seed}")
    clip = lambda v: min(size, max(0.0, v))    # noqa: E731
    base = {"center": (size / 2, size / 2), "corner": (0.0, 0.0), "edge": (size / 2, 0.0)}
    if depot not in base:
        raise ValueError("depot は 'center'・'corner'・'edge' のどれか")
    pts = [base[depot]]
    if distribution == "uniform":
        pts += [(rng.uniform(0, size), rng.uniform(0, size)) for _ in range(n)]
    elif distribution == "cluster":
        centers = [(rng.uniform(0.15 * size, 0.85 * size), rng.uniform(0.15 * size, 0.85 * size)) for _ in range(n_clusters)]
        for i in range(n):
            cx, cy = centers[i % n_clusters]
            pts.append((clip(rng.gauss(cx, spread)), clip(rng.gauss(cy, spread))))
    else:
        pts += [(clip(rng.gauss(size / 2, size / 6)), clip(rng.gauss(size / 2, size / 6))) for _ in range(n)]
    return [(round(x, 4), round(y, 4)) for x, y in pts]


def make_orders(n, seed=0, horizon=240.0, window=60.0, service=(2.0, 6.0), demand=(1, 4), tight_share=0.5):
    """配送先 1..n の注文 {i: {"earliest", "latest", "service", "demand"}}（Synthetic。時間は分、需要は個）

    - earliest はその時刻より前にサービスを始められない時刻、latest は**サービスを開始する**期限（分、出発時刻 0 から）
    - tight_share の割合の注文は、幅 window 分の時間帯を持つ。残りは時間帯なし（earliest 0、latest は math.inf）
    - service はサービス時間（分）、demand は荷物の量（個）
    """
    rng = random.Random(f"orders-{seed}")
    orders = {}
    for i in range(1, n + 1):
        o = {"service": round(rng.uniform(*service), 1), "demand": rng.randint(*demand)}
        if rng.random() < tight_share:
            start = round(rng.uniform(0, horizon - window), 1)
            o.update(earliest=start, latest=round(start + window, 1))
        else:
            o.update(earliest=0.0, latest=math.inf)
        orders[i] = o
    return orders


# ---------------------------------------------------------------------------
# Real-world（実配送の記録・実測）
# ---------------------------------------------------------------------------
def load_amazon_routes():
    """Amazon Last Mile Routing Research Challenge（2018 年の米国の実際の配送ルート）の抜粋 3 本

    戻り値：{"license", "changes", "routes": [...]}。各ルートは
      station_code・date・executor_capacity_cm3・stops（0 番が拠点。x_km・y_km は拠点からの相対座標）・
      actual_sequence（配送員が**実際に回った順**。0 番から始まる地点番号のリスト）・travel_time_s（非対称な移動時間 [s]）
    ライセンス：CC BY-NC 4.0（非営利）。出典・変更点は data/dataset_sources.md。
    """
    return json.loads(AMAZON_FILE.read_text(encoding="utf-8"))


def amazon_instance(index=0, n_stops=None):
    """Amazon のルート index（0〜2）を、教材の共通の形 {"points", "cost", "actual_route", "stops", ...} にする

    n_stops を指定すると、**実際の配送順の最初の n_stops 件**だけを残した小さな問題にする（部分問題。
    元のルート全体との比較とは別物）。cost は移動時間 [s]（非対称）。actual_route は拠点を含めない訪問順。
    """
    r = load_amazon_routes()["routes"][index]
    seq = r["actual_sequence"]
    if seq[0] != 0:
        raise ValueError("実際の配送順が拠点から始まっていません")
    chosen = seq[1:] if n_stops is None else seq[1:1 + n_stops]
    # 番号は元の地点の順（stop ID の順）で振り直す。実際の配送順で番号を振ると、番号の順から実際の順が分かってしまう（情報の漏れ）
    keep = [0] + sorted(chosen)
    pos = {old: new for new, old in enumerate(keep)}
    stops = [r["stops"][i] for i in keep]
    cost = [[r["travel_time_s"][a][b] if a != b else 0.0 for b in keep] for a in keep]
    return {"name": f"amazon_{r['station_code']}_{r['date']}", "station_code": r["station_code"], "date": r["date"],
            "points": [(s["x_km"], s["y_km"]) for s in stops], "cost": cost, "stops": stops,
            "actual_route": [pos[i] for i in chosen], "capacity_cm3": r["executor_capacity_cm3"],
            "subproblem": n_stops is not None}


def load_drone_flights():
    """ドローン（DJI Matrice 100）の実測飛行 30 便の要約（Rodrigues ほか 2021、CC BY 4.0）

    各行：flight・speed_mps（設定の巡航速度）・payload_g（積載）・altitude_m・duration_s・horizontal_distance_m
          （GNSS の位置の間の Haversine 距離の合計）・energy_Wh（電圧 × 電流 を時間で積分した値）・mean_power_W・mean_wind_mps
    すべて同じ経路 R1・高度 50 m の飛行（離陸・上昇・巡航・着陸を含む 1 便全体の値）。
    """
    with open(DRONE_SUMMARY, encoding="utf-8", newline="") as fp:
        return [{k: (r[k] if k in ("route", "date") else float(r[k])) for k in r} for r in csv.DictReader(fp)]


def load_drone_example():
    """1 便（flight 148、積載 0 g・巡航 4 m/s）の 1 秒ごとの記録 [{"time_s", "battery_voltage_V", "battery_current_A", ...}]"""
    with open(DRONE_EXAMPLE, encoding="utf-8", newline="") as fp:
        return [{k: float(v) for k, v in r.items()} for r in csv.DictReader(fp)]


# ---------------------------------------------------------------------------
# Benchmark（TSPLIB 形式。ファイルは同梱していない）
# ---------------------------------------------------------------------------
def tsplib_distance(a, b, edge_weight_type="EUC_2D"):
    """TSPLIB の距離の規則（TSPLIB95 の文書・FAQ に従う）。EUC_2D は四捨五入した整数（nint）"""
    if edge_weight_type == "EUC_2D":
        return int(math.hypot(a[0] - b[0], a[1] - b[1]) + 0.5)
    if edge_weight_type == "CEIL_2D":
        return int(math.ceil(math.hypot(a[0] - b[0], a[1] - b[1])))
    if edge_weight_type == "ATT":
        r = math.sqrt(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) / 10.0)
        t = int(r + 0.5)
        return t + 1 if t < r else t
    if edge_weight_type == "GEO":
        def rad(x):
            deg = int(x)
            return 3.141592 * (deg + 5.0 * (x - deg) / 3.0) / 180.0
        lat_a, lon_a, lat_b, lon_b = rad(a[0]), rad(a[1]), rad(b[0]), rad(b[1])
        q1, q2, q3 = math.cos(lon_a - lon_b), math.cos(lat_a - lat_b), math.cos(lat_a + lat_b)
        return int(6378.388 * math.acos(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)) + 1.0)
    raise ValueError(f"この教材では EDGE_WEIGHT_TYPE {edge_weight_type!r} に対応していません")


def read_tsplib(path):
    """（任意）TSPLIB の .tsp ファイル（NODE_COORD_SECTION の形）を読む → {"name", "type", "edge_weight_type", "points", "cost"}

    ファイルは同梱していない（再配布の条件を確認できなかったため。data/optional/README.md）。cost は tsplib_distance で作る。
    """
    header, points, in_coords = {}, [], False
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line == "EOF":
            continue
        if line.startswith("NODE_COORD_SECTION"):
            in_coords = True
            continue
        if in_coords:
            parts = line.split()
            if len(parts) >= 3 and parts[0].lstrip("-").isdigit():
                points.append((float(parts[1]), float(parts[2])))
                continue
            in_coords = False
        if ":" in line:
            k, v = line.split(":", 1)
            header[k.strip().upper()] = v.strip()
    ewt = header.get("EDGE_WEIGHT_TYPE", "EUC_2D")
    if not points:
        raise ValueError("NODE_COORD_SECTION がありません（EXPLICIT 形式などには対応していません）")
    cost = [[0 if i == j else tsplib_distance(a, b, ewt) for j, b in enumerate(points)] for i, a in enumerate(points)]
    return {"name": header.get("NAME", Path(path).stem), "type": header.get("TYPE"), "edge_weight_type": ewt,
            "points": points, "cost": cost}
