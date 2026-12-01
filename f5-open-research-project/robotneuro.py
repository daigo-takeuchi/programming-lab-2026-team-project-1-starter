"""F5：神経回路型の制御器の準備と学習（【教員提供コード】このファイルは編集しなくてよい）

■ 学習の方式（ANN と SNN で同じにする）
  - 隠れ層（ANN：tanh、SNN：LIF ニューロン）の重みは**乱数で固定**（seed で再現できる）。
  - **出力層（線形の読み出し）だけ**を、LQR を教師とする模倣学習のデータ（data/control/imitation_*.json）で、
    リッジ回帰（最小二乗＋正則化）で学習する。学習データと評価データは別の乱数で作った別のファイル。
  - 学習の計算（特徴の計算・連立方程式）は学習時の計算資源で、オンラインの制御（1 回の step）の計算資源とは分けて記録する。
  - 隠れ層の特徴は、**学生が実装した** ann_forward・snn_step を引数で受け取って計算する（このモジュールに順伝播・LIF の完成コードはない）。
  - Surrogate gradient・強化学習・三因子学習などは選択の発展研究（この教材の必須にはしない）。

■ 主なもの
    load_imitation(split)                       : "train"・"eval" の (入力の特徴, 教師の制御入力) と、作成の条件
    init_ann(n_in, n_hidden, seed, scale)       : 隠れ層 1 つの ANN の層のリスト（出力層は未学習：重み 0）
    init_snn(n_in, n_neurons, seed, ...)        : LIF の SNN の dict（W_in・b・tau・dt・threshold・v_reset・K・adjacency）
    make_adjacency(n, density, seed, weight)    : 疎結合（隣接リスト：前のニューロンごとに [(後のニューロン, 重み), ...]）
    dense_synapse_numpy(spikes, net)            : 【基準・選択】NumPy の行列演算で同じ計算（NumPy があるときだけ）
    dense_synapse(spikes, net)                  : 【基準】密行列 net["W_rec"] でシナプス入力を計算する（発火の有無によらず N×N の積和）
    init_rnn(n_in, n_hidden, seed)              : RNN のパラメータ（Route F）
    ridge_fit(X, y, lam)                        : 正規方程式 (XᵀX + λI) w = Xᵀy をガウスの消去法で解く
    train_ann_readout(ann_forward, layers, data, lam) / train_snn_readout(snn_step, net, data, lam, synapse)
    train_rnn_readout(rnn_step, params, data, lam)
    readout_error(predict, data)                : 予測と教師の RMSE（開ループの評価）
"""

import json
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "control"


def load_imitation(split):
    d = json.loads((DATA / f"imitation_{split}.json").read_text(encoding="utf-8"))
    return d


def _rand_matrix(rows, cols, rng, scale):
    return [[rng.uniform(-scale, scale) for _ in range(cols)] for _ in range(rows)]


def init_ann(n_in, n_hidden, seed=0, scale=2.0, activation="tanh"):
    rng = random.Random(seed)
    hidden = {"W": _rand_matrix(n_hidden, n_in, rng, scale), "b": [rng.uniform(-1, 1) for _ in range(n_hidden)], "activation": activation}
    out = {"W": [[0.0] * n_hidden], "b": [0.0], "activation": "linear"}
    return [hidden, out]


def init_snn(n_in, n_neurons, seed=0, scale=3.0, bias=1.5, tau=0.02, dt=0.001, threshold=1.0, v_reset=0.0, K=20,
             density=0.0, rec_weight=0.3):
    """入力の電流 I = W_in·x + b（x は特徴）。density > 0 なら再帰結合（疎、隣接リスト）を持つ"""
    if n_neurons > 512 or K > 100:
        raise ValueError("ニューロンは 512 以下、内部ステップは 100 以下（実験の規模の上限）")
    rng = random.Random(seed)
    net = {"W_in": _rand_matrix(n_neurons, n_in, rng, scale), "b": [rng.uniform(0.5 * bias, 1.5 * bias) for _ in range(n_neurons)],
           "tau": tau, "dt": dt, "threshold": threshold, "v_reset": v_reset, "K": K, "adjacency": None, "W_rec": None}
    if density > 0:
        net["adjacency"] = make_adjacency(n_neurons, density, seed + 1, rec_weight)
        W = [[0.0] * n_neurons for _ in range(n_neurons)]      # 密行列の形（dense_synapse 用。初期化のときに 1 回だけ作る）
        for i, edges in enumerate(net["adjacency"]):
            for j, w in edges:
                W[i][j] = w
        net["W_rec"] = W
    return net


def make_adjacency(n, density, seed=0, weight=0.3):
    """前のニューロン i ごとの [(後のニューロン j, 重み), ...]。自己結合なし。結合の数の期待値は density × n × (n−1)"""
    rng = random.Random(seed)
    return [[(j, rng.uniform(-weight, weight)) for j in range(n) if j != i and rng.random() < density] for i in range(n)]


def dense_synapse(spikes, net):
    """【基準の実装】隣接リストを N×N の密行列とみなし、すべての (前, 後) の組を計算する。戻り値 (電流のリスト, 演算の数)"""
    n = len(spikes)
    W = net["W_rec"]
    currents = [0.0] * n
    for i in range(n):
        si = spikes[i]
        row = W[i]
        for j in range(n):
            currents[j] += row[j] * si
    return currents, n * n


def numpy_available():
    try:
        import numpy  # noqa: F401
        return True
    except Exception:         # noqa: BLE001
        return False


def dense_synapse_numpy(spikes, net):
    """【基準・選択】NumPy の行列ベクトル積で dense_synapse と同じ計算をする（NumPy がなければ ValueError）。
    理論の演算数（N×N）は同じでも、実装（C で書かれた行列演算）によって実測の時間が大きく変わることを確かめるため。"""
    if not numpy_available():
        raise ValueError("NumPy がありません")
    import numpy as np
    W = net.get("_W_rec_np")
    if W is None:
        W = np.asarray(net["W_rec"], dtype=float)
        net["_W_rec_np"] = W                   # 初回だけ変換してキャッシュする（net に教員用のキーを追加する）
    return (np.asarray(spikes, dtype=float) @ W).tolist(), len(spikes) * len(spikes)


def init_rnn(n_in, n_hidden, seed=0, scale=1.0, rec_scale=0.5):
    rng = random.Random(seed)
    return {"W_x": _rand_matrix(n_hidden, n_in, rng, scale), "W_h": _rand_matrix(n_hidden, n_hidden, rng, rec_scale / math.sqrt(n_hidden)),
            "b": [rng.uniform(-0.5, 0.5) for _ in range(n_hidden)]}


def ridge_fit(X, y, lam=1e-4):
    """最小二乗＋正則化。X は特徴の行のリスト（最後に 1 を足して切片も学習する）。戻り値 (重み, 切片)"""
    rows = [list(r) + [1.0] for r in X]
    d = len(rows[0])
    A = [[0.0] * d for _ in range(d)]
    rhs = [0.0] * d
    for r, t in zip(rows, y):
        for i in range(d):
            ri = r[i]
            if ri == 0.0:
                continue
            rhs[i] += ri * t
            Ai = A[i]
            for j in range(d):
                Ai[j] += ri * r[j]
    for i in range(d - 1):
        A[i][i] += lam * len(rows)
    M = [A[i] + [rhs[i]] for i in range(d)]
    for c in range(d):
        p = max(range(c, d), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12:
            continue
        for r in range(c + 1, d):
            f = M[r][c] / M[c][c]
            if f:
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    w = [0.0] * d
    for i in range(d - 1, -1, -1):
        if abs(M[i][i]) < 1e-12:
            continue
        w[i] = (M[i][d] - sum(M[i][j] * w[j] for j in range(i + 1, d))) / M[i][i]
    return w[:-1], w[-1]


def train_ann_readout(ann_forward, layers, data, lam=1e-4):
    """隠れ層（layers[:-1]）の出力を学生の ann_forward で計算し、出力層 layers[-1] をリッジ回帰で学習した新しい層のリスト"""
    feats = [ann_forward(x, layers[:-1]) for x in data["x"]]
    w, b = ridge_fit(feats, data["u"], lam)
    return layers[:-1] + [{"W": [w], "b": [b], "activation": "linear"}]


def train_snn_readout(snn_step, net, data, lam=1e-4, synapse=None):
    """各サンプルで、リセットした状態から snn_step を 1 回（K 内部ステップ）実行し、発火率（数/K）を特徴にして読み出しを学習する"""
    feats = []
    for x in data["x"]:
        counts, _, _ = snn_step(x, net, None, synapse)
        feats.append([c / net["K"] for c in counts])
    w, b = ridge_fit(feats, data["u"], lam)
    return {"w": w, "b": b}


def train_rnn_readout(rnn_step, params, data, lam=1e-4):
    """各サンプルで、h = 0 から rnn_step を 1 回だけ実行した h を特徴にして読み出しを学習する（静的な写像の模倣なので 1 ステップ）"""
    H = len(params["W_h"])
    feats = [rnn_step(x, [0.0] * H, params) for x in data["x"]]
    w, b = ridge_fit(feats, data["u"], lam)
    return {"w": w, "b": b}


def readout_error(predict, data):
    """開ループの評価：教師の制御入力との RMSE と最大誤差 [N·m]"""
    errs = [predict(x) - u for x, u in zip(data["x"], data["u"])]
    return {"rmse": math.sqrt(sum(e * e for e in errs) / len(errs)), "max_abs": max(abs(e) for e in errs), "n": len(errs)}
