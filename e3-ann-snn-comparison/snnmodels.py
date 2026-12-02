"""E3：実験の進行・比較用の教員提供モデル（【教員提供コード】このファイルは編集しなくてよい）

**学生実装課題の完成解答は入っていません。** 学生の関数（lif_step、compare_anchor_pairs など）が必要な処理は、
その関数を**引数で受け取って呼び出す**だけです（実験の管理と、学生の実装そのものを分けています）。

■ 主な内容
  導入デモ用の別モデル ： demo_threshold_unit（2 入力の閾値素子）、demo_integrate_and_fire（漏れのない積分発火。LIF とは別のモデル）
  LIF の時間発展       ： simulate_lif(currents, lif_step, params)、lif_latencies（入力の強さ → 最初の発火の時刻）
  スパイク列の集計     ： spike_counts、first_spike_latencies（無発火は大きな潜時、複数発火は最初のスパイク：原典 VIII-E の扱い）
  分類の比較（同一タスク）： nearest_centroid_*（潜時ベクトルの通常の分類器）、LabelLUT（anchor pair と LUT による分類。学習データだけで作る）
  演算の回数           ： ann_layer_counts、lut_transform_counts（理論式）、cost_model（任意単位の仮想コスト。ジュールではない）
  神経回路（Route B）   ： run_network（時刻ごとに状態を更新する clock-driven のシミュレーション。伝達の方式を引数で選ぶ）
  Hopfield（Route C）   ： recall_trace（掃引ごとの状態・エネルギー・反転数の記録）
  Reservoir（Route D）  ： fit_ridge、r2_score、delay_line_features、run_delay_task（学習区間だけで readout を fit する）
  発展                 ： simulate_izhikevich、spiking_reservoir_features
"""

import math

DEFAULT_LIF = {"dt": 1.0, "tau": 10.0, "v_rest": 0.0, "v_reset": 0.0, "v_th": 1.0, "R": 1.0, "v0": 0.0}


# ---------------------------------------------------------------------- 導入デモ用の別モデル（学生の課題とは別の、より単純なモデル）

def demo_threshold_unit(x, w, theta):
    """2 入力（など）の閾値素子：Σ w_i x_i ≥ theta なら 1、それ以外は 0（McCulloch–Pitts 型。Demo 1 用）"""
    return 1 if sum(wi * xi for wi, xi in zip(w, x)) >= theta else 0


def demo_integrate_and_fire(currents, threshold=1.0):
    """**漏れのない**積分発火モデル（Demo 2・4 用）：v ← v + I、v ≥ threshold で発火して v = 0

    LIF（漏れ leak あり）とは別のモデルです。戻り値 {"v": リセット後の膜電位の列, "spikes": 0/1 の列}
    """
    v, vs, spikes = 0.0, [], []
    for current in currents:
        v += current
        fired = v >= threshold
        if fired:
            v = 0.0
        vs.append(v)
        spikes.append(1 if fired else 0)
    return {"v": vs, "spikes": spikes}


# ---------------------------------------------------------------------- LIF の時間発展（学生の lif_step を呼ぶ）

def simulate_lif(currents, lif_step, params=None):
    """入力電流の列で LIF ニューロンを動かす。各ステップで lif_step(v, I, params) を 1 回呼ぶ

    戻り値 {"v": 各ステップの後の膜電位（**リセット後の値**）, "spikes": 0/1, "spike_times": 発火した時刻のリスト}
    時刻 t の入力 I(t) で更新した結果を時刻 t の値として記録する。
    """
    p = dict(DEFAULT_LIF, **(params or {}))
    v = p["v0"]
    vs, spikes, times = [], [], []
    for t, current in enumerate(currents):
        v, fired = lif_step(v, current, p)
        vs.append(v)
        spikes.append(1 if fired else 0)
        if fired:
            times.append(t)
    return {"v": vs, "spikes": spikes, "spike_times": times}


def lif_latencies(values, lif_step, params=None, n_steps=50, silent_latency=None):
    """各値を一定の入力電流として LIF を動かし、**最初に発火した時刻**（潜時）のリストを返す

    強い入力ほど早く発火する（原典 Fig. 18 の性質を LIF で確かめる）。発火しなければ silent_latency（既定 n_steps）。
    """
    silent = n_steps if silent_latency is None else silent_latency
    result = []
    for value in values:
        times = simulate_lif([value] * n_steps, lif_step, params)["spike_times"]
        result.append(times[0] if times else silent)
    return result


# ---------------------------------------------------------------------- スパイク列の集計

def spike_counts(events, n_neurons):
    """ニューロンごとの発火回数（rate 表現）"""
    counts = [0] * n_neurons
    for _, n in events:
        counts[n] += 1
    return counts


def first_spike_latencies(events, n_neurons, silent_latency=math.inf):
    """各ニューロンの**最初の**発火時刻の潜時ベクトル。発火しないニューロンは silent_latency

    原典 VIII-E の扱い（無発火は大きな潜時、バーストは最初のスパイク）。**基本モデル（各ニューロンがちょうど 1 回発火）の教育上の拡張**。
    """
    x = [silent_latency] * n_neurons
    for t, n in events:
        if t < x[n]:
            x[n] = t
    return x


# ---------------------------------------------------------------------- 同一タスクでの分類の比較

def nearest_centroid_fit(xs, ys):
    """潜時ベクトルの「通常の分類器」：クラスごとの平均ベクトル（重心）。学習データだけを使う"""
    sums, counts = {}, {}
    for x, y in zip(xs, ys):
        if y not in sums:
            sums[y] = [0.0] * len(x)
            counts[y] = 0
        sums[y] = [s + v for s, v in zip(sums[y], x)]
        counts[y] += 1
    return {y: [s / counts[y] for s in sums[y]] for y in sums}


def nearest_centroid_predict(model, xs):
    """最も近い重心（ユークリッド距離）のクラス。距離が同じなら小さいラベル"""
    preds = []
    for x in xs:
        best = min(sorted(model), key=lambda y: sum((a - b) ** 2 for a, b in zip(x, model[y])))
        preds.append(best)
    return preds


def majority_label(ys):
    """最も多いラベル（同数なら小さいラベル）。発火回数（rate）しか使えない比較用の基準"""
    counts = {}
    for y in ys:
        counts[y] = counts.get(y, 0) + 1
    return min(counts, key=lambda y: (-counts[y], y))


class LabelLUT:
    """anchor pair と LUT による分類（実験 A4・C4）。**学習データだけ**で各表の「行 → ラベルの票」を作る

    compare(x, anchors) と to_index(bits) は学生の compare_anchor_pairs・bits_to_index を渡す。
    予測：各表で選ばれた行の票を合計し、最も多いラベル。どの表でも未登録の行なら None（未知のパターン）。
    """

    def __init__(self, anchor_sets, compare, to_index):
        self.anchor_sets = [list(a) for a in anchor_sets]
        self.compare, self.to_index = compare, to_index
        self.votes = [dict() for _ in self.anchor_sets]      # 表ごとに {行番号: {ラベル: 票}}
        self.n_train = 0

    def fit(self, xs, ys):
        for x, y in zip(xs, ys):
            for table, anchors in zip(self.votes, self.anchor_sets):
                row = table.setdefault(self.to_index(self.compare(x, anchors)), {})
                row[y] = row.get(y, 0) + 1
        self.n_train += len(xs)
        return self

    def predict(self, xs):
        preds = []
        for x in xs:
            total = {}
            for table, anchors in zip(self.votes, self.anchor_sets):
                for y, k in table.get(self.to_index(self.compare(x, anchors)), {}).items():
                    total[y] = total.get(y, 0) + k
            preds.append(min(total, key=lambda y: (-total[y], y)) if total else None)
        return preds

    def used_rows(self):
        """表ごとの「学習データで使われた行の数」と「行の総数 2^C」"""
        return [(len(t), 2 ** len(a)) for t, a in zip(self.votes, self.anchor_sets)]


def accuracy(preds, ys):
    """正解率と「答えた割合」（None＝未知のパターンは不正解として数える）"""
    n = len(ys)
    correct = sum(1 for p, y in zip(preds, ys) if p == y)
    answered = sum(1 for p in preds if p is not None)
    return {"accuracy": correct / n if n else float("nan"), "coverage": answered / n if n else float("nan")}


def train_test_split_indices(n, train_fraction=0.5):
    """先頭の train_fraction を学習、残りを評価にする（データはすでにシャッフル済み）。重なりはない"""
    k = int(n * train_fraction)
    return list(range(k)), list(range(k, n))


# ---------------------------------------------------------------------- 演算の回数（理論式）と仮想コスト

def ann_layer_counts(n_in, n_out):
    """全結合層 1 層（y = ReLU(Wx + b)）の演算の回数とパラメータの数（理論式）"""
    return {"乗算": n_in * n_out, "加算": n_in * n_out, "比較（ReLU）": n_out, "パラメータ": n_in * n_out + n_out,
            "1 回で読む値": n_in * n_out + n_out}


def lut_transform_counts(n_tables, n_comparisons, out_dim):
    """L 個の LUT（各 C 比較・D 列）による変換 y = Σ S_i[H_i(x)] の演算の回数と記憶量（理論式）

    比較 L·C、インデックスの計算（ビットの連結）L·C、行の読み出し L·D 個の値、加算 L·D（0 から足す数え方）。乗算 0。
    保存する値 L·2^C·D（ほとんどは 1 回の計算で読まれない）。
    """
    L, C, D = n_tables, n_comparisons, out_dim
    return {"乗算": 0, "加算": L * D, "比較": L * C, "インデックス計算": L * C, "参照（行の選択）": L,
            "1 回で読む値": L * D, "保存する値": L * (2 ** C) * D, "anchor の記録": 2 * L * C}


def cost_model(counts, coefficients):
    """**仮想コスト（任意単位）**：Σ 係数 × 回数。係数は仮定した値で、実測した消費エネルギー（ジュール）ではない"""
    return sum(coefficients.get(k, 0.0) * v for k, v in counts.items())


# ---------------------------------------------------------------------- 神経回路の時間発展（Route B）

def run_network(W_or_adj, external, lif_step, propagate, params=None, record_v=False):
    """N 個の LIF ニューロンの回路を、時刻ごとに全ニューロンの状態を更新する方式（clock-driven）で動かす

    external : T 行 × N 列の外部入力電流
    propagate(W_or_adj, spikes) → (synaptic_input, ops)：前の時刻の発火（0/1 のリスト）から、各ニューロンへのシナプス入力を作る
               （学生の propagate_dense、または propagate_sparse_events を包んだ関数を渡す）
    シナプスの遅延は 1 ステップ（時刻 t の発火は、時刻 t+1 の入力になる）。
    戻り値 {"events": [(t, n)], "synaptic_ops": 伝達で数えた回数の合計, "neuron_updates": T·N}
    record_v=True なら "v_history"（各ステップの後の全ニューロンの膜電位、T 行 × N 列。リセット後の値）も返す（記憶量 O(T·N)）。
    """
    p = dict(DEFAULT_LIF, **(params or {}))
    n = len(external[0]) if external else 0
    v = [p["v0"]] * n
    spikes = [0] * n
    events, ops_total = [], 0
    v_history = [] if record_v else None
    for t, ext in enumerate(external):
        syn, ops = propagate(W_or_adj, spikes)
        ops_total += ops
        new_spikes = [0] * n
        for i in range(n):
            v[i], fired = lif_step(v[i], ext[i] + syn[i], p)
            if fired:
                new_spikes[i] = 1
                events.append((t, i))
        spikes = new_spikes
        if record_v:
            v_history.append(list(v))
    out = {"events": events, "synaptic_ops": ops_total, "neuron_updates": len(external) * n}
    if record_v:
        out["v_history"] = v_history
    return out


# ---------------------------------------------------------------------- Hopfield（Route C）

def recall_trace(state, W, order, hopfield_update, hopfield_energy, max_sweeps=20):
    """非同期の掃引をくり返し、掃引ごとの状態・エネルギー・反転数を記録する（学生の関数を呼ぶ）

    戻り値 {"states": [初期状態, 1 回目の後, …], "energies": [...], "flips": [...]}。反転 0 の掃引で止める。
    """
    states, energies, flips = [list(state)], [hopfield_energy(state, W)], []
    s = list(state)
    for _ in range(max_sweeps):
        s, k = hopfield_update(s, W, order)
        states.append(list(s))
        energies.append(hopfield_energy(s, W))
        flips.append(k)
        if k == 0:
            break
    return {"states": states, "energies": energies, "flips": flips}


# ---------------------------------------------------------------------- Reservoir（Route D）

def fit_ridge(X, y, lam=1e-6):
    """リッジ回帰 y ≈ X w + c（c は正則化しない）。X は行が時刻の特徴量の表。NumPy で閉形式で解く。戻り値 (w のリスト, c)"""
    import numpy as np
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    if X.ndim != 2 or len(X) != len(y) or len(y) == 0:
        raise ValueError("X は（時刻の数）行の表、y は同じ長さにしてください")
    xm, ym = X.mean(axis=0), y.mean()
    Xc, yc = X - xm, y - ym
    w = np.linalg.solve(Xc.T @ Xc + lam * np.eye(X.shape[1]), Xc.T @ yc)
    return [float(v) for v in w], float(ym - xm @ w)


def r2_score(pred, target):
    """決定係数 R² = 1 − Σ(誤差²) / Σ(target − 平均)²（1 が完全、0 は平均を答えるのと同じ、負もあり得る）"""
    n = len(target)
    if n == 0 or len(pred) != n:
        raise ValueError("pred と target は同じ長さ（1 以上）にしてください")
    mean = sum(target) / n
    ss_tot = sum((t - mean) ** 2 for t in target)
    ss_res = sum((p - t) ** 2 for p, t in zip(pred, target))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")


def delay_line_features(inputs, k_max):
    """比較用の基準：過去 k_max ステップの入力をそのまま保存した特徴量 [u(t), u(t−1), …, u(t−k_max)]（t < k のぶんは 0）

    **履歴の保存という記憶のコスト**（k_max+1 個の値）を明示的に払う方式。
    """
    return [[inputs[t - k] if t - k >= 0 else 0.0 for k in range(k_max + 1)] for t in range(len(inputs))]


def run_delay_task(features, inputs, delay, washout, n_train, build_delay_targets, split_train_test, predict_readout, lam=1e-6):
    """遅延記憶課題：時刻 t の特徴量から u(t − delay) を予測する

    features：時刻ごとの特徴量（reservoir の状態、または比較用の特徴量）。学生の build_delay_targets・split_train_test・predict_readout を使う。
    **readout は学習区間だけで fit し、評価区間は予測にだけ使う。** 戻り値 {"r2_train", "r2_test", "n_train", "n_test", "w_out", "c"}
    """
    targets = build_delay_targets(inputs, delay)
    train_idx, test_idx = split_train_test(len(inputs), washout, delay, n_train)
    if set(train_idx) & set(test_idx):
        raise ValueError("学習区間と評価区間が重なっています")
    if any(targets[t] is None for t in list(train_idx) + list(test_idx)):
        raise ValueError("目標値のない時刻（t < delay）が学習・評価に含まれています")
    w_out, c = fit_ridge([features[t] for t in train_idx], [targets[t] for t in train_idx], lam)
    pred = predict_readout(features, w_out, c)
    return {"r2_train": r2_score([pred[t] for t in train_idx], [targets[t] for t in train_idx]),
            "r2_test": r2_score([pred[t] for t in test_idx], [targets[t] for t in test_idx]),
            "n_train": len(train_idx), "n_test": len(test_idx), "w_out": w_out, "c": c}


# ---------------------------------------------------------------------- 発展

IZHIKEVICH_TYPES = {      # Izhikevich (2003) の Fig. 2 などで使われる代表的なパラメータ (a, b, c, d)
    "regular spiking": (0.02, 0.2, -65.0, 8.0),
    "fast spiking": (0.1, 0.2, -65.0, 2.0),
    "chattering（bursting）": (0.02, 0.2, -50.0, 2.0),
}


def simulate_izhikevich(currents, izhikevich_step, a, b, c, d, v0=-65.0):
    """Izhikevich モデルを 1 ms ごとに動かす（学生の izhikevich_step を呼ぶ）。戻り値 {"v": [...], "spike_times": [...]}"""
    v, u = v0, b * v0
    vs, times = [], []
    for t, current in enumerate(currents):
        v, u, fired = izhikevich_step(v, u, current, a, b, c, d)
        vs.append(30.0 if fired else v)        # 図では発火を 30 mV の山として描く
        if fired:
            times.append(t)
    return {"v": vs, "spike_times": times}


def spiking_reservoir_features(inputs, lif_step, n_res=30, density=0.2, input_scale=1.5, window=5, seed=0, params=None):
    """発展：LIF ニューロンの再帰結合の回路（spiking reservoir）の特徴量

    各時刻の入力 u(t) を各ニューロンへ w_in で入れ、結合 W[src][dst] で 1 ステップ遅れて伝える（学生の lif_step を使う）。
    特徴量：直近 window ステップの各ニューロンの発火回数（記憶：window × n_res の 0/1 の履歴）と膜電位（n_res 個）。
    """
    import random
    import numpy as np
    rng = random.Random(seed)
    W = [[(rng.uniform(-0.6, 0.6) if (i != j and rng.random() < density) else 0.0) for j in range(n_res)] for i in range(n_res)]
    w_in = [rng.uniform(0.0, input_scale) for _ in range(n_res)]
    p = dict(DEFAULT_LIF, **(params or {}))
    v = [p["v0"]] * n_res
    prev = [0] * n_res
    history, features = [], []
    W_np = np.array(W, dtype=float)
    for u in inputs:
        syn = (np.array(prev, dtype=float) @ W_np).tolist()        # 行列の計算は NumPy（比較用。Route B の課題とは別の方法）
        now = [0] * n_res
        for j in range(n_res):
            v[j], fired = lif_step(v[j], w_in[j] * (u + 1.0) / 2 + syn[j], p)
            now[j] = 1 if fired else 0
        history.append(now)
        prev = now
        recent = history[-window:]
        features.append([sum(h[j] for h in recent) for j in range(n_res)] + list(v))
    return features
