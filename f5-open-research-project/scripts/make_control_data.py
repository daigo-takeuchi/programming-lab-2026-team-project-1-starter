"""【教員用】運動制御のデータ（data/control/）を決定的に生成する

- gains.json：制御周期ごとの離散時間 LQR のゲイン（robotcontrol.discretize・dlqr。SciPy は使わない）と PID のゲイン、計算の条件
- imitation_train.json・imitation_eval.json：LQR を教師とする模倣学習のデータ（入力の特徴と、飽和を含む教師の制御入力）。
  学習用と評価用は別の乱数（seed）で作る。評価用には、学習の範囲の外の点（外挿）も一部含め、印を付ける。
  教師の制御入力は、LQR の制御則 u = −K(x − x_ref)（飽和させない。制御則は Notebook の式と同じ）。

使い方（f5-open-research-project ディレクトリで）: python3 scripts/make_control_data.py [--check]
"""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))
import robotcontrol as rc  # noqa: E402

OUT = PROJECT_DIR / "data" / "control"
PERIODS = [0.002, 0.005, 0.01, 0.02]
Q = [[100.0, 0.0], [0.0, 1.0]]
R = [[1.0]]
PID = {"kp": 6.0, "ki": 6.0, "kd": 0.35, "i_limit": 0.5}
SEED_TRAIN, SEED_EVAL = 101, 202


def gains():
    p = rc.plant_params()
    A, B = rc.linear_model(p)
    lqr = {}
    for T in PERIODS:
        Ad, Bd = rc.discretize(A, B, T)
        K, _ = rc.dlqr(Ad, Bd, Q, R)
        lqr[f"{T:g}"] = {"K": [[round(v, 10) for v in K[0]]], "Ad": Ad, "Bd": Bd}
    return {"note": "教員が計算したゲイン。LQR は θ=0 のまわりの線形モデル（重力なし）を零次ホールドで離散化し、"
                    "離散時間の Riccati 方程式を反復して求めた（SciPy は使っていない）。重力のあるモデル（非線形）には同じゲインを使い、"
                    "重力は外乱として残る（設計モデルと実際の制御対象の違い）。PID は教員が手で調整した値。",
            "plant": p, "Q": Q, "R": R, "lqr": lqr, "pid": PID, "default_period": 0.01,
            "method": {"discretization": "行列指数関数の級数（30 項）", "riccati": "P ← Q + AᵀPA − AᵀPB(R + BᵀPB)⁻¹BᵀPA を差が 1e-12 未満まで"}}


def imitation(seed, n, K, extrapolate=0):
    """7 割は原点の近く（θ 誤差 ±0.25 rad・ω 誤差 ±1.5 rad/s）、3 割は広い範囲（±1 rad・±5 rad/s）。教師は飽和させない u = −K e
    （飽和は全制御器で共通の Controller が行う）。extrapolate 個は範囲の外（±1.6 倍の広い範囲）"""
    rng = random.Random(seed)
    xs, us, flags = [], [], []
    for i in range(n + extrapolate):
        if i >= n:
            s = (1.6, 8.0)
        else:
            s = (0.25, 1.5) if i % 10 < 7 else (1.0, 5.0)
        e_th = rng.uniform(-s[0], s[0])
        e_om = rng.uniform(-s[1], s[1])
        u = -(K[0][0] * e_th + K[0][1] * e_om)
        xs.append([e_th / rc.FEATURE_SCALE[0], e_om / rc.FEATURE_SCALE[1]])
        us.append(u)
        flags.append(i >= n)
    return {"x": xs, "u": us, "extrapolation": flags}


def build():
    g = gains()
    K = g["lqr"]["0.01"]["K"]
    common = {"teacher": "LQR（制御周期 0.01 s のゲイン）の飽和させない制御入力 u = −K e [N·m]", "feature_scale": rc.FEATURE_SCALE,
              "range": "7 割：θ 誤差 ±0.25 rad・ω 誤差 ±1.5 rad/s、3 割：±1 rad・±5 rad/s の一様乱数（評価用の外挿：±1.6 rad・±8 rad/s）",
              "source": "synthetic（スクリプトで生成）"}
    train = dict(common, split="train", seed=SEED_TRAIN, **imitation(SEED_TRAIN, 600, K))
    ev = dict(common, split="eval", seed=SEED_EVAL, **imitation(SEED_EVAL, 300, K, extrapolate=60))
    dump = lambda o: (json.dumps(o, ensure_ascii=False, indent=1) + "\n").encode("utf-8")   # noqa: E731
    return {"gains.json": dump(g), "imitation_train.json": dump(train), "imitation_eval.json": dump(ev)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = build()
    if args.check:
        diff = [k for k, v in files.items() if not (OUT / k).exists() or (OUT / k).read_bytes() != v]
        print("一致" if not diff else f"違う: {diff}")
        return 1 if diff else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in files.items():
        (OUT / k).write_bytes(v)
        print(k, len(v), hashlib.sha256(v).hexdigest()[:12])
    print("K:", {k: v["K"] for k, v in json.loads(files["gains.json"])["lqr"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
