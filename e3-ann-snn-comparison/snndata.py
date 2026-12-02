"""E3：教材用の合成データ（【教員提供コード】このファイルは編集しなくてよい）

すべてのデータは、このファイルの規則と固定した乱数の seed で**この場で作る**合成データです（外部のダウンロードは不要）。
**実際の脳の活動の計測データではありません。** 研究室の非公開データも使っていません。生成規則は DATA_SOURCES.md にもまとめています。

乱数は Python 標準の random.Random(seed) を使います（NumPy がなくても同じデータになります）。

■ サイズの区分（SIZE_TIERS）
  Tiny：手計算・目で確かめられる大きさ ／ Small：すぐに終わる大きさ ／ Benchmark：計算量の比較用 ／ Advanced：明示的に選んだときだけ
"""

import math
import random

SIZE_TIERS = {
    "tiny": {"n_neurons": 4, "n_steps": 10},
    "small": {"n_neurons": 20, "n_steps": 100},
    "benchmark": {"n_neurons": 200, "n_steps": 200},
    "advanced": {"n_neurons": 1000, "n_steps": 500},
}
MAX_NEURONS = 5000          # これより大きなネットワークは作らない（メモリの安全のため）
MAX_STEPS = 100000
MAX_LUT_ROWS = 2 ** 16      # 1 つの LUT の行数の上限（C ≤ 16）


def _check_size(n_neurons=1, n_steps=1):
    if not (1 <= n_neurons <= MAX_NEURONS):
        raise ValueError(f"ニューロン数は 1〜{MAX_NEURONS} にしてください（{n_neurons}）")
    if not (1 <= n_steps <= MAX_STEPS):
        raise ValueError(f"ステップ数は 1〜{MAX_STEPS} にしてください（{n_steps}）")


# ---------------------------------------------------------------------- 入力電流（無次元）

def constant_current(n_steps, amplitude):
    """一定の入力電流（長さ n_steps のリスト）"""
    _check_size(1, n_steps)
    return [float(amplitude)] * n_steps


def pulse_current(n_steps, start, width, amplitude, baseline=0.0):
    """時刻 start から width ステップだけ amplitude、それ以外は baseline"""
    _check_size(1, n_steps)
    return [float(amplitude) if start <= t < start + width else float(baseline) for t in range(n_steps)]


def history_pair(n_steps=30, probe_time=20, probe_amplitude=0.5):
    """C5・Demo 4 用：「最後の入力（時刻 probe_time）が同じで、それより前の入力が違う」2 つの入力電流

    A：前半に入力なし。B：前半（5〜13 の 9 ステップ）に強い入力（漏れのない積分では膜電位 0.9 が残る）。時刻 probe_time の入力はどちらも probe_amplitude。
    """
    a = [0.0] * n_steps
    b = [0.0] * n_steps
    for t in range(5, 14):
        b[t] = 0.9
    a[probe_time] = b[probe_time] = probe_amplitude
    return a, b


# ---------------------------------------------------------------------- スパイク列

def random_events(n_neurons, n_steps, rate, seed=0):
    """各ニューロン・各ステップで確率 rate で発火するランダムなイベント列 [(t, n), …]（t 昇順・n 昇順、重複なし）"""
    _check_size(n_neurons, n_steps)
    if not (0.0 <= rate <= 1.0):
        raise ValueError("rate は 0〜1 にしてください")
    rng = random.Random(seed)
    return [(t, n) for t in range(n_steps) for n in range(n_neurons) if rng.random() < rate]


def same_count_patterns():
    """C2・Demo 3 用：**各ニューロンの発火回数が同じで、発火の順序だけが違う** 3 つのパターン（4 ニューロン・10 ステップ）

    戻り値：{名前: イベント列 [(t, n), …]}。どのパターンも各ニューロンが 1 回ずつ発火する。
    「pattern_C」は 0 と 2 が同時に発火する（同時発火の扱いを確かめるため）。
    """
    return {
        "pattern_A": [(1, 0), (3, 1), (5, 2), (7, 3)],     # 0 → 1 → 2 → 3
        "pattern_B": [(1, 3), (3, 2), (5, 1), (7, 0)],     # 3 → 2 → 1 → 0
        "pattern_C": [(2, 1), (4, 0), (4, 2), (8, 3)],     # 1 → {0, 2} → 3
    }


def permutation_latencies(n_neurons, seed=0, spacing=1.0):
    """各ニューロンが 1 回ずつ、同時発火なしで発火する潜時ベクトル（0, spacing, 2·spacing, … を並べかえたもの）"""
    _check_size(n_neurons, 1)
    rng = random.Random(seed)
    order = list(range(n_neurons))
    rng.shuffle(order)
    x = [0.0] * n_neurons
    for rank, neuron in enumerate(order):
        x[neuron] = rank * spacing
    return x


def jitter(x, sigma, n_samples, seed=0):
    """潜時ベクトル x に、標準偏差 sigma の正規分布の時間ノイズを加えたものを n_samples 個作る（元の x は変えない）"""
    if sigma < 0:
        raise ValueError("sigma は 0 以上にしてください")
    rng = random.Random(seed)
    return [[xi + rng.gauss(0.0, sigma) for xi in x] for _ in range(n_samples)]


def latency_dataset(n_neurons=8, n_classes=4, n_per_class=30, sigma=0.3, seed=0):
    """同一タスクの比較（Route A・実験 A4）用：潜時ベクトルの分類データ

    各クラスの「原型」は、各ニューロンが 1 回ずつ発火する潜時ベクトル（0〜n−1 の並べかえ）。
    サンプルは原型に時間ノイズ（標準偏差 sigma）を加えたもの。**どのサンプルも各ニューロンが 1 回ずつ発火する**ので、
    発火回数（rate）だけではクラスを区別できない（これは課題の設計によるもので、ANN 一般の能力不足を示すものではない）。

    戻り値：{"x": [潜時ベクトル], "y": [ラベル], "prototypes": [原型]}。並び順はシャッフル済み（seed 固定）。
    """
    rng = random.Random(seed)
    prototypes = [permutation_latencies(n_neurons, seed=seed * 1000 + c) for c in range(n_classes)]
    xs, ys = [], []
    for c, proto in enumerate(prototypes):
        for x in jitter(proto, sigma, n_per_class, seed=seed * 1000 + 100 + c):
            xs.append(x)
            ys.append(c)
    order = list(range(len(xs)))
    rng.shuffle(order)
    return {"x": [xs[i] for i in order], "y": [ys[i] for i in order], "prototypes": prototypes}


# ---------------------------------------------------------------------- LUT（固定の教材用テーブル）

def make_lut(n_inputs, n_comparisons, out_dim, seed=0, value_range=(0.0, 1.0), distinct_pairs=True):
    """1 つの LUT：{"anchors": [(a, b), …], "table": 2^C 行 × out_dim 列}。値は小数第 2 位に丸めた一様乱数

    anchor pair は異なる 2 つのニューロン (a, b)、a ≠ b。distinct_pairs=True なら同じ組を 2 回使わない。
    行数 2^C が MAX_LUT_ROWS を超える場合は作らない（ValueError）。
    """
    if n_inputs < 2:
        raise ValueError("anchor pair を作るには 2 つ以上の入力が必要です")
    if not (0 <= n_comparisons) or 2 ** n_comparisons > MAX_LUT_ROWS:
        raise ValueError(f"比較の数 C は 0〜{int(math.log2(MAX_LUT_ROWS))} にしてください（行数 2^C の上限）")
    rng = random.Random(seed)
    pairs = []
    while len(pairs) < n_comparisons:
        a, b = rng.sample(range(n_inputs), 2)
        if distinct_pairs and ((a, b) in pairs or (b, a) in pairs) and len(pairs) < n_inputs * (n_inputs - 1) // 2:
            continue
        pairs.append((a, b))
    lo, hi = value_range
    table = [[round(rng.uniform(lo, hi), 2) for _ in range(out_dim)] for _ in range(2 ** n_comparisons)]
    return {"anchors": pairs, "table": table}


def make_luts(n_inputs, n_tables, n_comparisons, out_dim, seed=0, value_range=(0.0, 1.0)):
    """n_tables 個の LUT（それぞれ別の anchor pair を持つ）のリスト"""
    return [make_lut(n_inputs, n_comparisons, out_dim, seed=seed * 100 + i, value_range=value_range) for i in range(n_tables)]


def figure6_like_example():
    """原典 Fig. 6 と同じ「形」の小さな例（10 ニューロン、3 つの表、各 3 比較）。**値は教材用の独自のもの**（原典の値ではない）

    原典の 1 つ目の表の anchor pair (x1,x2)、(x2,x3)、(x3,x5) を、0 始まりの番号で (0,1)、(1,2)、(2,4) と書いたもの。
    """
    luts = make_luts(10, 3, 3, 10, seed=6)
    luts[0]["anchors"] = [(0, 1), (1, 2), (2, 4)]
    x = [2.0, 1.0, 3.0, 5.0, 4.0, 0.0, 6.0, 7.5, 7.0, 9.0]   # x0>x1 は真、x1>x2 は偽、x2>x4 は偽 → 100₂ = 4
    return {"x": x, "luts": luts}


# ---------------------------------------------------------------------- 3×3 の二値画像（原典 Fig. 16 に対応する独自の例）

def image_3x3_patterns(seed=0):
    """3×3 の二値画像（0/1、行のリスト）。左上から右へ、行ごとに読んで 9 bit にする（1 つ目が最上位 bit）"""
    rng = random.Random(seed)
    return {
        "水平線（下の段）": [[0, 0, 0], [0, 0, 0], [1, 1, 1]],
        "水平線（中央）": [[0, 0, 0], [1, 1, 1], [0, 0, 0]],
        "垂直線（中央）": [[0, 1, 0], [0, 1, 0], [0, 1, 0]],
        "斜線（左上→右下）": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        "斜線（右上→左下）": [[0, 0, 1], [0, 1, 0], [1, 0, 0]],
        "全 0": [[0, 0, 0], [0, 0, 0], [0, 0, 0]],
        "全 1": [[1, 1, 1], [1, 1, 1], [1, 1, 1]],
        "ランダム": [[rng.randint(0, 1) for _ in range(3)] for _ in range(3)],
    }


def flatten_image(image):
    """2 次元の画像（行のリスト）を 1 次元のリストにする（左上から右へ、行ごと）"""
    return [v for row in image for v in row]


# ---------------------------------------------------------------------- 神経回路の結合（Route B）

def random_network(n_neurons, density, seed=0, weight_range=(-0.5, 1.0), self_loops=False):
    """重み行列 W[src][dst]（**行が送り手 source、列が受け手 target**）。確率 density で結合があり、重みは一様乱数（負を含む）

    結合がない場所は 0.0。重みは小数第 2 位に丸め、丸めて 0 になった場合は 0.01 にする（「結合あり」と「0」を区別するため）。
    """
    _check_size(n_neurons, 1)
    if not (0.0 <= density <= 1.0):
        raise ValueError("density は 0〜1 にしてください")
    rng = random.Random(seed)
    lo, hi = weight_range
    W = [[0.0] * n_neurons for _ in range(n_neurons)]
    for i in range(n_neurons):
        for j in range(n_neurons):
            if (i != j or self_loops) and rng.random() < density:
                w = round(rng.uniform(lo, hi), 2)
                W[i][j] = w if w != 0.0 else 0.01
    return W


def tiny_network():
    """手計算用の 4 ニューロンの結合（W[src][dst]、負の重みと非対称な結合を含む）"""
    return [
        [0.0, 0.5, 0.0, -0.3],   # 0 → 1（+0.5）、0 → 3（−0.3）
        [0.0, 0.0, 1.0, 0.0],    # 1 → 2（+1.0）
        [0.2, 0.0, 0.0, 0.0],    # 2 → 0（+0.2）
        [0.0, 0.0, 0.0, 0.0],    # 3 は出力の結合なし
    ]


# ---------------------------------------------------------------------- Hopfield（Route C）：5×5 の二値画像（+1 / −1）

_HOPFIELD_SHAPES = {
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "L": ["#....", "#....", "#....", "#....", "#####"],
    "X": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", ".###."],
    "十": ["..#..", "..#..", "#####", "..#..", "..#.."],
    "I": ["..#..", "..#..", "..#..", "..#..", "..#.."],
}


def hopfield_patterns(names=("T", "L", "X", "O")):
    """5×5 の独自の図形を +1（#）／−1（.）の長さ 25 のリストにしたもの。{名前: パターン}

    「十」と「T」、「I」と「T」は重なる部分が多い（記憶の混同・失敗の例を観察するため）。
    """
    unknown = [n for n in names if n not in _HOPFIELD_SHAPES]
    if unknown:
        raise ValueError(f"図形がありません: {unknown}（使える図形: {list(_HOPFIELD_SHAPES)}）")
    return {n: [1 if ch == "#" else -1 for row in _HOPFIELD_SHAPES[n] for ch in row] for n in names}


def flip_noise(pattern, rate, seed=0):
    """+1/−1 のパターンの各要素を確率 rate で反転したコピー（元のパターンは変えない）"""
    if not (0.0 <= rate <= 1.0):
        raise ValueError("rate は 0〜1 にしてください")
    rng = random.Random(seed)
    return [-v if rng.random() < rate else v for v in pattern]


def random_order(n, seed=0):
    """0〜n−1 の並べかえ（Hopfield の非同期更新の順序）"""
    order = list(range(n))
    random.Random(seed).shuffle(order)
    return order


# ---------------------------------------------------------------------- Reservoir（Route D）

def delay_task_series(n_steps, seed=0, kind="uniform"):
    """遅延記憶課題の入力系列 u(0)…u(T−1)。kind="uniform"：[−1, 1] の一様乱数、"periodic"：周期 12 の正弦波＋小さなノイズ"""
    _check_size(1, n_steps)
    rng = random.Random(seed)
    if kind == "uniform":
        return [rng.uniform(-1.0, 1.0) for _ in range(n_steps)]
    if kind == "periodic":
        return [math.sin(2 * math.pi * t / 12) + rng.gauss(0.0, 0.05) for t in range(n_steps)]
    raise ValueError("kind は 'uniform' か 'periodic' です")


def reservoir_parameters(n_res, spectral_radius=0.9, input_scale=0.5, density=0.2, seed=0, bias_scale=0.1):
    """ESN のパラメータ {"W_res", "w_in", "bias"}（リスト）。W_res は固有値の絶対値の最大（spectral radius）が指定値になるよう拡大縮小

    spectral_radius=0 なら W_res はすべて 0（**再帰結合なし**の対照条件）。NumPy が必要（固有値の計算）。
    spectral radius は直感的な目安で、これだけで Echo State Property が保証されるわけではない。
    """
    _check_size(n_res, 1)
    rng = random.Random(seed)
    W = [[(rng.uniform(-1.0, 1.0) if rng.random() < density else 0.0) for _ in range(n_res)] for _ in range(n_res)]
    if spectral_radius == 0:
        W = [[0.0] * n_res for _ in range(n_res)]
    else:
        import numpy as np
        rho = max(abs(np.linalg.eigvals(np.array(W, dtype=float))))
        if rho == 0:
            raise ValueError("ランダムな行列の固有値がすべて 0 です（density を上げてください）")
        W = [[w * spectral_radius / float(rho) for w in row] for row in W]
    w_in = [rng.uniform(-input_scale, input_scale) for _ in range(n_res)]
    bias = [rng.uniform(-bias_scale, bias_scale) for _ in range(n_res)]
    return {"W_res": W, "w_in": w_in, "bias": bias}
