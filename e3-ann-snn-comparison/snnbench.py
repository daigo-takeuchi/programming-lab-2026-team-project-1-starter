"""E3：実行時間・記憶量の測定（【教員提供コード】このファイルは編集しなくてよい）

  time_call(func, *args, repeat=5, warmup=1)  ： 実行時間の中央値・最小・最大（秒、time.perf_counter）。実装・環境で変わる「実測値」
  deep_sizeof(obj)                            ： Python のオブジェクト（リスト・タプル・辞書・数値）が使うメモリの合計の目安（sys.getsizeof の合計）
  numpy_nbytes(array)                         ： NumPy 配列の**データ部分**のバイト数（配列のヘッダーなどは含まない）
  traced_peak(func, *args)                    ： tracemalloc で、func の実行中に Python が確保したメモリの最大（GPU・ライブラリ内部のメモリは測れない）
  check_budget(n_values, bytes_per_value, limit_mb)： 作る前に大きさを見積もり、上限を超えるなら ValueError（巨大なデータを作らない）
  gpu_lut_vs_matmul(...)                      ： 任意：PyTorch があれば、LUT の行の読み出し（gather）と行列積を CPU・GPU で比べる

■ 測っているもの・測っていないもの
  - 測る：Python での実行時間、Python オブジェクト・NumPy 配列の大きさ。
  - 測らない：**消費電力・消費エネルギー**、GPU のメモリの内訳、キャッシュ・メモリ帯域の詳細。
"""

import statistics
import sys
import time
import tracemalloc

DEFAULT_LIMIT_MB = 200


def time_call(func, *args, repeat=5, warmup=1, **kwargs):
    """func(*args) の実行時間を repeat 回測る。最初の warmup 回は測らない。戻り値 {"median", "min", "max", "repeat", "result"}"""
    result = None
    for _ in range(warmup):
        result = func(*args, **kwargs)
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = func(*args, **kwargs)
        times.append(time.perf_counter() - t0)
    return {"median": statistics.median(times), "min": min(times), "max": max(times), "repeat": repeat, "result": result}


def deep_sizeof(obj, _seen=None):
    """リスト・タプル・辞書・集合・数値・文字列が使うメモリ（バイト）の合計の目安。同じオブジェクトは 1 回だけ数える

    Python の小さな整数（−5〜256）や True/False は共有されるので、実際の増加量はこれより小さいことがある。
    """
    seen = set() if _seen is None else _seen
    if id(obj) in seen:
        return 0
    seen.add(id(obj))
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        size += sum(deep_sizeof(k, seen) + deep_sizeof(v, seen) for k, v in obj.items())
    elif isinstance(obj, (list, tuple, set, frozenset)):
        size += sum(deep_sizeof(x, seen) for x in obj)
    return size


def numpy_nbytes(array):
    """NumPy 配列のデータ部分のバイト数（要素数 × 1 要素のバイト数）"""
    return int(array.nbytes)


def traced_peak(func, *args, **kwargs):
    """func(*args) の実行中に Python（tracemalloc）が確保したメモリの最大（バイト）。戻り値 (結果, ピーク)"""
    was = tracemalloc.is_tracing()
    if not was:
        tracemalloc.start()
    tracemalloc.reset_peak()
    base = tracemalloc.get_traced_memory()[0]
    result = func(*args, **kwargs)
    peak = tracemalloc.get_traced_memory()[1] - base
    if not was:
        tracemalloc.stop()
    return result, max(0, peak)


def check_budget(n_values, bytes_per_value=8, limit_mb=DEFAULT_LIMIT_MB, what="データ"):
    """n_values 個の値（1 個 bytes_per_value バイト）を作ってよいか。上限を超えるなら ValueError。見積もり（MB）を返す"""
    mb = n_values * bytes_per_value / 2 ** 20
    if mb > limit_mb:
        raise ValueError(f"{what} の見積もり {mb:,.1f} MB が上限 {limit_mb} MB を超えるので作りません（サイズを小さくしてください）")
    return mb


def gpu_lut_vs_matmul(n_in=64, out_dim=64, n_tables=8, n_comparisons=8, batch=1024, repeat=5, seed=0):
    """任意の発展実験：PyTorch で「行列積（ANN）」と「LUT の行の読み出し（gather）＋加算」を CPU・GPU で比べる

    - PyTorch がなければ {"status": "SKIP", ...}。GPU（CUDA）がなければ GPU の行は "NOT_RUN"（**CPU の結果を GPU として報告しない**）。
    - GPU では warmup の後、torch.cuda.synchronize() で計算の終わりを待ってから時間を測る（データの転送は含まない＝デバイス上の計算だけ）。
    - 2 つの方式は**同じ関数を計算していない**（計算のカーネルの比較）。速さは実装・GPU・大きさで変わり、どちらが速いとは決まっていない。
    """
    try:
        import torch
    except Exception as error:          # noqa: BLE001
        return {"status": "SKIP", "reason": f"PyTorch が使えません（{type(error).__name__}）", "rows": []}
    check_budget(n_tables * 2 ** n_comparisons * out_dim + n_in * out_dim + batch * (n_in + out_dim), 4, what="GPU 実験のテンソル")
    g = torch.Generator().manual_seed(seed)
    x = torch.rand(batch, n_in, generator=g)
    W = torch.rand(n_in, out_dim, generator=g)
    tables = torch.rand(n_tables, 2 ** n_comparisons, out_dim, generator=g)
    anchors = torch.randint(0, n_in, (n_tables, n_comparisons, 2), generator=g)
    weights = 2 ** torch.arange(n_comparisons - 1, -1, -1)

    def ann(x, W):
        return torch.relu(x @ W)

    def lut(x, tables, anchors, weights):
        bits = (x[:, anchors[..., 0]] > x[:, anchors[..., 1]]).long()        # (batch, L, C)
        idx = (bits * weights).sum(-1)                                        # (batch, L)
        rows = tables[torch.arange(tables.shape[0]), idx]                     # (batch, L, D)
        return rows.sum(1)

    rows = []
    devices = ["cpu"] + (["cuda"] if torch.cuda.is_available() else [])
    for dev in devices:
        args_ann = (x.to(dev), W.to(dev))
        args_lut = (x.to(dev), tables.to(dev), anchors.to(dev), weights.to(dev))
        for name, f, a in (("ANN 行列積＋ReLU", ann, args_ann), ("LUT 比較＋gather＋加算", lut, args_lut)):
            f(*a)
            if dev == "cuda":
                torch.cuda.synchronize()
            ts = []
            for _ in range(repeat):
                t0 = time.perf_counter()
                out = f(*a)
                if dev == "cuda":
                    torch.cuda.synchronize()
                ts.append(time.perf_counter() - t0)
            rows.append({"device": dev, "方式": name, "median_s": statistics.median(ts), "shape": tuple(out.shape)})
    if "cuda" not in devices:
        rows.append({"device": "cuda", "方式": "（GPU なし）", "median_s": None, "shape": "NOT_RUN"})
    return {"status": "OK", "rows": rows,
            "note": "デバイス上の計算時間（転送を含まない）。2 つの方式は同じ関数ではない。消費エネルギーは測っていない。"}
