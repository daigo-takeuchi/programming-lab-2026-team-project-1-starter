"""F5：運動制御の共通基盤（【教員提供コード】このファイルは編集しなくてよい）

Stage 1 の制御対象：**1 自由度の回転関節**（数理モデル。MuJoCo・実機は不要）

    J·dω/dt = u − b·ω − g_l·sin θ + d(t)        dθ/dt = ω

    状態   x = (θ [rad], ω [rad/s])            制御入力 u：関節トルク [N·m]（全制御器で共通の単位）
    J      慣性モーメント [kg·m²]              b：粘性摩擦係数 [N·m·s/rad]
    g_l    重力トルクの係数 m·g·l [N·m]（0 なら線形モデル、> 0 なら非線形モデル）
    d(t)   外乱トルク [N·m]                     u_max：トルクの上限 [N·m]（飽和はこのモジュールが全制御器で共通に行う）

物理の時間刻み（dt_phys、既定 1 ms）と制御周期（period、既定 10 ms ＝ 100 Hz）を分ける。制御入力は制御周期の間、一定（零次ホールド）。
1 ステップの積分（学生課題 plant_step）は半陰的 Euler 法。

■ 制御の階層（この教材での分け方）
    自然言語の解釈 → タスク・動作系列（robotenv）→ 目標状態・軌道（このモジュールの reference_*）
    → 運動制御入力の計算（Controller：PID・LQR・ANN・SNN）→ 物理ダイナミクス（plant_step）→ 観測（センサーノイズ）とフィードバック
  生成 AI が作るのは高レベルの目標（タスク・目標角度）だけで、トルクなどの制御信号は作らない。

■ 主なもの
    PLANT_DEFAULT・plant_params(...)        : 制御対象のパラメータ
    linear_model(params)                     : 線形化モデル（θ=0 のまわり、重力を除く）の連続時間 A・B
    discretize(A, B, period)                 : 零次ホールドの離散化（行列指数関数の級数）
    dlqr(Ad, Bd, Q, R)                       : **離散時間** LQR のゲイン（Riccati の差分方程式を収束まで反復。学生の課題ではない）
    load_gains()                             : data/control/gains.json（教員が計算したゲインと計算条件）
    Controller と PIDController・LQRController・ANNController・SNNController : 共通の制御器インターフェース
        reset() / step(x, x_ref) → 飽和後の u / resources() / stateful（内部状態を持つか）
    simulate(plant_step, controller, scenario) : 閉ループのシミュレーション（制御器の呼び出し時間を分けて計る）
    SCENARIOS                                 : 実験の条件（目標・外乱・パラメータの変化・ノイズ・制御周期）

■ 計測の注意
  - 時間は制御器の step の呼び出しだけを time.perf_counter で計る（物理の積分・記録・可視化は含めない）。
  - 通常の Python・Windows・WSL での計測は、ハードリアルタイム性の保証ではない（OS のスケジューリング・GC の影響を受ける）。
"""

import math
import random
import statistics
import time

LIMITS = {"max_steps": 20000, "max_neurons": 512, "max_internal_steps": 100, "max_duration_s": 20.0}
PLANT_DEFAULT = {"J": 0.02, "b": 0.05, "g_l": 0.0, "u_max": 1.0, "dt_phys": 0.001}


def plant_params(**changes):
    p = dict(PLANT_DEFAULT)
    p.update(changes)
    if p["J"] <= 0 or p["b"] < 0 or p["dt_phys"] <= 0 or p["u_max"] <= 0:
        raise ValueError("J・dt_phys・u_max は正、b は 0 以上")
    return p


# ----------------------------------------------------------------------
# 小さな行列の計算（標準ライブラリだけ。LQR のゲインの事前計算用）
# ----------------------------------------------------------------------
def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def matadd(A, B, s=1.0):
    return [[A[i][j] + s * B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def transpose(A):
    return [list(r) for r in zip(*A)]


def eye(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def inverse(A):
    """ガウス・ジョルダン法（部分ピボット）"""
    n = len(A)
    M = [list(map(float, A[i])) + eye(n)[i] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-14:
            raise ValueError("特異な行列")
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v / piv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0.0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return [row[n:] for row in M]


def linear_model(params):
    """θ=0 のまわりの線形化モデル（重力は sin θ ≈ θ。g_l=0 なら厳密）。連続時間の A（2×2）・B（2×1）"""
    J, b, g = params["J"], params["b"], params["g_l"]
    return [[0.0, 1.0], [-g / J, -b / J]], [[0.0], [1.0 / J]]


def discretize(A, B, period, terms=30):
    """零次ホールドの離散化：[[Ad, Bd], [0, I]] = exp([[A, B], [0, 0]]·T)（級数で計算）"""
    n, m = len(A), len(B[0])
    M = [[A[i][j] * period for j in range(n)] + [B[i][j] * period for j in range(m)] for i in range(n)]
    M += [[0.0] * (n + m) for _ in range(m)]
    E, term = eye(n + m), eye(n + m)
    for k in range(1, terms):
        term = [[v / k for v in row] for row in matmul(term, M)]
        E = matadd(E, term)
    return [row[:n] for row in E[:n]], [row[n:] for row in E[:n]]


def dlqr(Ad, Bd, Q, R, tol=1e-12, max_iter=100000):
    """離散時間 LQR：J = Σ (xᵀQx + uᵀRu) を最小にする u = −K x の K。P を Riccati の差分方程式で収束まで反復する"""
    P = [row[:] for row in Q]
    At, Bt = transpose(Ad), transpose(Bd)
    for _ in range(max_iter):
        BtP = matmul(Bt, P)
        S = matadd(R, matmul(BtP, Bd))
        K = matmul(inverse(S), matmul(BtP, Ad))
        Pn = matadd(Q, matadd(matmul(matmul(At, P), Ad), matmul(matmul(At, matmul(P, Bd)), K), -1.0))
        if max(abs(Pn[i][j] - P[i][j]) for i in range(len(P)) for j in range(len(P))) < tol:
            return K, Pn
        P = Pn
    raise ValueError("Riccati の反復が収束しませんでした")


def load_gains():
    import json
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parent / "data" / "control" / "gains.json").read_text(encoding="utf-8"))


# ----------------------------------------------------------------------
# 目標・外乱・シナリオ
# ----------------------------------------------------------------------
def reference_step(target=0.5):
    return lambda t: (target, 0.0)


def reference_sine(amplitude=0.4, freq_hz=0.5):
    w = 2 * math.pi * freq_hz
    return lambda t: (amplitude * math.sin(w * t), amplitude * w * math.cos(w * t))


def disturbance_pulse(t0=1.0, width=0.05, torque=0.5):
    return lambda t: torque if t0 <= t < t0 + width else 0.0


SCENARIOS = {
    "step": {"reference": ("step", {"target": 0.5}), "duration": 2.0, "plant": {}, "disturbance": None, "noise_std": 0.0},
    "sine": {"reference": ("sine", {"amplitude": 0.4, "freq_hz": 0.5}), "duration": 4.0, "plant": {}, "disturbance": None, "noise_std": 0.0},
    "disturbance": {"reference": ("step", {"target": 0.5}), "duration": 3.0, "plant": {},
                    "disturbance": {"t0": 1.5, "width": 0.05, "torque": 0.8}, "noise_std": 0.0, "event_time": 1.5},
    "inertia_x2": {"reference": ("step", {"target": 0.5}), "duration": 2.0, "plant": {"J": 0.04}, "disturbance": None, "noise_std": 0.0},
    "inertia_x0.5": {"reference": ("step", {"target": 0.5}), "duration": 2.0, "plant": {"J": 0.01}, "disturbance": None, "noise_std": 0.0},
    "friction_x4": {"reference": ("step", {"target": 0.5}), "duration": 2.0, "plant": {"b": 0.2}, "disturbance": None, "noise_std": 0.0},
    "gravity": {"reference": ("step", {"target": 0.5}), "duration": 3.0, "plant": {"g_l": 0.3}, "disturbance": None, "noise_std": 0.0},
    "noise": {"reference": ("step", {"target": 0.5}), "duration": 2.0, "plant": {}, "disturbance": None, "noise_std": 0.01},
}


def make_reference(spec):
    kind, kw = spec
    return reference_step(**kw) if kind == "step" else reference_sine(**kw)


# ----------------------------------------------------------------------
# 共通の制御器インターフェース
# ----------------------------------------------------------------------
class Controller:
    """step(x, x_ref) → 飽和後の制御入力 u [N·m]。飽和（±u_max）はこのクラスが全制御器で共通に行う"""
    name = "controller"
    stateful = False

    def __init__(self, u_max=PLANT_DEFAULT["u_max"], period=0.01):
        self.u_max = u_max
        self.period = period
        self.saturated = False

    def reset(self):
        self.saturated = False

    def raw(self, x, x_ref):
        raise NotImplementedError

    def step(self, x, x_ref):
        u = self.raw(x, x_ref)
        if not isinstance(u, (int, float)) or math.isnan(u) or math.isinf(u):
            raise FloatingPointError(f"{self.name}: 制御入力が数値ではない（{u!r}）")
        self.saturated = abs(u) > self.u_max
        return max(-self.u_max, min(self.u_max, float(u)))

    def resources(self):
        """パラメータの数・内部状態の数・1 回の step の演算数の情報（演算数は学生の estimate_operation_count で計算する）"""
        return {"name": self.name, "stateful": self.stateful, "parameters": 0, "state_variables": 0}


class PIDController(Controller):
    name, stateful = "PID", True

    def __init__(self, pid_step, gains, **kw):
        super().__init__(**kw)
        self.pid_step, self.gains = pid_step, dict(gains)
        self.reset()

    def reset(self):
        super().reset()
        self.state = {"integral": 0.0, "prev_error": None}

    def raw(self, x, x_ref):
        u, self.state = self.pid_step(x_ref[0] - x[0], self.state, self.gains, self.period)
        return u

    def resources(self):
        return dict(super().resources(), parameters=len(self.gains), state_variables=2)


class LQRController(Controller):
    name = "LQR"

    def __init__(self, lqr_step, K, **kw):
        super().__init__(**kw)
        self.lqr_step, self.K = lqr_step, [list(r) for r in K]

    def raw(self, x, x_ref):
        return self.lqr_step(list(x), list(x_ref), self.K)

    def resources(self):
        return dict(super().resources(), parameters=sum(len(r) for r in self.K))


FEATURE_SCALE = (1.0, 5.0)        # 神経回路への入力：誤差 (θ−θ_ref)/1 rad、(ω−ω_ref)/5 rad/s


def features(x, x_ref):
    return [(x[0] - x_ref[0]) / FEATURE_SCALE[0], (x[1] - x_ref[1]) / FEATURE_SCALE[1]]


class ANNController(Controller):
    name = "ANN"

    def __init__(self, ann_forward, layers, **kw):
        super().__init__(**kw)
        self.ann_forward, self.layers = ann_forward, layers

    def raw(self, x, x_ref):
        return self.ann_forward(features(x, x_ref), self.layers)[0]

    def resources(self):
        return dict(super().resources(), parameters=sum(len(L["W"]) * len(L["W"][0]) + len(L["b"]) for L in self.layers))


class SNNController(Controller):
    """keep_state=False：制御ステップごとに膜電位をリセット（学習時と同じ条件）。True：制御ステップの間で保持する"""
    name, stateful = "SNN", True

    def __init__(self, snn_step, decode_spikes, net, readout, keep_state=False, synapse=None, **kw):
        super().__init__(**kw)
        self.snn_step, self.decode_spikes, self.net, self.readout = snn_step, decode_spikes, net, readout
        self.keep_state, self.synapse = keep_state, synapse
        self.reset()

    def reset(self):
        super().reset()
        self.state = None
        self.last_stats = {"spikes": 0, "synaptic_events": 0}
        self.totals = {"spikes": 0, "synaptic_events": 0, "calls": 0}

    def raw(self, x, x_ref):
        state = self.state if self.keep_state else None
        counts, new_state, stats = self.snn_step(features(x, x_ref), self.net, state, self.synapse)
        self.state = new_state
        self.last_stats = stats
        self.totals["spikes"] += stats["spikes"]
        self.totals["synaptic_events"] += stats["synaptic_events"]
        self.totals["calls"] += 1
        return self.decode_spikes(counts, self.net["K"], self.readout)

    def resources(self):
        N = len(self.net["W_in"])
        rec = sum(len(a) for a in self.net["adjacency"]) if self.net.get("adjacency") else 0
        return dict(super().resources(), parameters=N * len(self.net["W_in"][0]) + N + rec + len(self.readout["w"]) + 1,
                    state_variables=N if self.keep_state else 0)


# ----------------------------------------------------------------------
# 閉ループのシミュレーション
# ----------------------------------------------------------------------
def simulate(plant_step, controller, scenario="step", period=None, seed=0, record_timing=True):
    """plant_step(x, u, params, dt) を物理の時間刻みで呼び、controller.step を制御周期ごとに呼ぶ。

    戻り値の trace：{"t", "theta", "omega", "ref", "u", "saturated", "disturbance", "diverged", "step_times", "cpu_time",
                    "period", "scenario"}（時刻は制御周期ごと）
    θ が 100 rad を超える・数値でなくなったら diverged=True で打ち切る（失敗した実行の時間を 0 として扱わない）。
    """
    sc = SCENARIOS[scenario] if isinstance(scenario, str) else scenario
    params = plant_params(**sc.get("plant", {}))
    period = period or controller.period
    controller.period = period
    controller.u_max = params["u_max"]
    sub = max(1, round(period / params["dt_phys"]))
    dt = period / sub
    n = int(round(sc["duration"] / period))
    if n > LIMITS["max_steps"] or sc["duration"] > LIMITS["max_duration_s"]:
        raise ValueError("シミュレーションが長すぎます（LIMITS）")
    ref = make_reference(sc["reference"])
    dist = disturbance_pulse(**sc["disturbance"]) if sc.get("disturbance") else (lambda t: 0.0)
    rng = random.Random(seed)
    controller.reset()
    x = (0.0, 0.0)
    tr = {k: [] for k in ("t", "theta", "omega", "ref", "u", "saturated", "disturbance", "step_times")}
    tr.update(diverged=False, period=period, scenario=sc, plant=params)
    cpu0 = time.process_time()
    for k in range(n):
        t = k * period
        r = ref(t)
        obs = (x[0] + rng.gauss(0, sc["noise_std"]), x[1] + rng.gauss(0, sc["noise_std"] * 10)) if sc["noise_std"] else x
        t0 = time.perf_counter()
        u = controller.step(obs, r)
        if record_timing:
            tr["step_times"].append(time.perf_counter() - t0)
        for s in range(sub):
            x = tuple(plant_step(list(x), u + dist(t + s * dt), params, dt))
        for key, val in (("t", t), ("theta", x[0]), ("omega", x[1]), ("ref", r[0]), ("u", u),
                         ("saturated", controller.saturated), ("disturbance", dist(t))):
            tr[key].append(val)
        if not all(math.isfinite(v) for v in x) or abs(x[0]) > 100:
            tr["diverged"] = True
            break
    tr["cpu_time"] = time.process_time() - cpu0
    return tr


def timing_summary(step_times, period, budget_fraction=1.0):
    """1 回の step の時間の統計と、締め切り（period × budget_fraction）を超えた割合"""
    if not step_times:
        return {"n": 0}
    s = sorted(step_times)
    q = lambda p: s[min(len(s) - 1, int(math.ceil(p * len(s))) - 1)]   # noqa: E731
    limit = period * budget_fraction
    return {"n": len(s), "mean_us": statistics.fmean(s) * 1e6, "median_us": statistics.median(s) * 1e6, "p95_us": q(0.95) * 1e6,
            "p99_us": q(0.99) * 1e6, "max_us": s[-1] * 1e6, "deadline_us": limit * 1e6,
            "deadline_miss_rate": sum(v > limit for v in s) / len(s)}


def profile_calls(func, inputs, repeat=3, period=0.01, budget_fraction=1.0):
    """func(x) を inputs の各 x について repeat 回呼び、1 回ごとの時間（perf_counter）・CPU 時間（process_time）・
    締め切りを超えた割合と、tracemalloc による 1 回の呼び出しのメモリの最大値を返す（メモリの計測は時間の計測と別に行う）"""
    times = []
    cpu0 = time.process_time()
    for _ in range(repeat):
        for x in inputs:
            t0 = time.perf_counter()
            func(x)
            times.append(time.perf_counter() - t0)
    cpu = time.process_time() - cpu0
    out = timing_summary(times, period, budget_fraction)
    out["cpu_us_per_call"] = cpu / max(1, len(times)) * 1e6
    out["peak_bytes"] = max(peak_memory(func, x) for x in inputs[:3])
    return out


def peak_memory(func, *args):
    """tracemalloc で、func(*args) の実行中に Python が確保したメモリの最大値 [B]。
    ネイティブのライブラリ（C で書かれた部分）が直接確保したメモリは含まれない。計測中は遅くなるので、時間の計測とは分ける。"""
    import tracemalloc
    tracemalloc.start()
    tracemalloc.reset_peak()
    try:
        func(*args)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()


def deep_size(obj, seen=None):
    """Python のオブジェクトの大きさ（sys.getsizeof の再帰の合計）[B]。パラメータ・状態のメモリの目安"""
    import sys
    seen = set() if seen is None else seen
    if id(obj) in seen:
        return 0
    seen.add(id(obj))
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_size(k, seen) + deep_size(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set)):
        size += sum(deep_size(v, seen) for v in obj)
    return size
