"""E2：計算のバックエンド（NumPy・PyTorch CPU・PyTorch CUDA・CuPy）（【教員提供コード】このファイルは編集しなくてよい）

■ バックエンドの状態（available_backends() の status）
  available           : 使える（GPU は「実際にメモリを確保して計算し、同期して結果を CPU に戻せた」ときだけ）
  backend_unavailable : ライブラリがない（例：PyTorch・CuPy が入っていない）
  gpu_unavailable     : ライブラリはあるが GPU（CUDA）がない（Colab の CPU ランタイム・GPU が割り当てられなかった場合）
  allocation_failed   : GPU はあるが、メモリの確保・計算・同期のどこかで失敗した
  **import できただけで GPU が使えるとは判断しない。CPU で計算した結果を GPU の結果として扱わない**（to_device が CPU に落ちることはない）。

■ 比較に使うライブラリの処理（学生実装課題と同じ出力の仕様にそろえてある。ライブラリの内部のアルゴリズムは不明＝unknown）
  axpy(be, a, x, y)            : a·x + y（新しい配列）
  reduce_sum(be, x)            : 総和
  matmul(be, A, B)             : 行列積
  sort_copy(be, x)             : 昇順に並べた新しい配列
  searchsorted_left(be, s, q)  : 各クエリの lower_bound の位置（二分探索の Batch 版）
  first_match(be, x, key)      : 最初に一致する位置（なければ -1）。**配列全体を比べる**（早期終了しない）
  bfs_levels_dense(be, M, s)   : 隣接行列（0/1）と Boolean の frontier で BFS の距離を求める（各段で行列とベクトルの積：O(V²)／段）
  to_device(be, ndarray) / to_numpy(be, x) / sync(be)
"""

import numpy as np

BACKENDS = ("numpy", "torch-cpu", "torch-cuda", "cupy")
GPU_BACKENDS = ("torch-cuda", "cupy")

_torch = None
_cupy = None


def _import_torch():
    global _torch
    if _torch is None:
        import torch
        _torch = torch
    return _torch


def _import_cupy():
    global _cupy
    if _cupy is None:
        import cupy
        _cupy = cupy
    return _cupy


def probe_gpu(backend):
    """GPU のバックエンドを実際に使ってみる。{"status": ..., "device": ..., "memory_total": ..., "memory_free": ..., "detail": ...}"""
    info = {"status": "backend_unavailable", "device": None, "memory_total": None, "memory_free": None, "detail": ""}
    try:
        lib = _import_torch() if backend == "torch-cuda" else _import_cupy()
    except ImportError as error:
        info["detail"] = f"ライブラリがありません（{error}）"
        return info
    except Exception as error:     # noqa: BLE001
        info["detail"] = f"ライブラリの読み込みに失敗（{type(error).__name__}: {error}）"
        return info
    try:
        if backend == "torch-cuda":
            if not lib.cuda.is_available():
                info.update(status="gpu_unavailable", detail="torch.cuda.is_available() が False")
                return info
            x = lib.arange(1024, dtype=lib.float32, device="cuda")
            total = float((x * 2).sum().item())
            lib.cuda.synchronize()
            free, all_ = lib.cuda.mem_get_info()
            info.update(device=lib.cuda.get_device_name(0), memory_total=int(all_), memory_free=int(free))
        else:
            if lib.cuda.runtime.getDeviceCount() < 1:
                info.update(status="gpu_unavailable", detail="CUDA のデバイスがありません")
                return info
            x = lib.arange(1024, dtype=lib.float32)
            total = float((x * 2).sum().get())
            lib.cuda.Stream.null.synchronize()
            free, all_ = lib.cuda.runtime.memGetInfo()
            props = lib.cuda.runtime.getDeviceProperties(0)
            name = props.get("name", b"unknown")
            info.update(device=name.decode() if isinstance(name, bytes) else str(name), memory_total=int(all_), memory_free=int(free))
        if total != 1023.0 * 1024:
            info.update(status="allocation_failed", detail=f"小さな計算の結果が違う（{total}）")
            return info
        info["status"] = "available"
    except Exception as error:     # noqa: BLE001  GPU がない環境・割り当ての失敗（理由を表示する）
        name = type(error).__name__
        info.update(status="gpu_unavailable" if "driver" in str(error).lower() or "no cuda" in str(error).lower() else "allocation_failed",
                    detail=f"{name}: {str(error)[:200]}")
    return info


def available_backends():
    """各バックエンドの状態の辞書"""
    result = {"numpy": {"status": "available", "device": "CPU", "detail": f"NumPy {np.__version__}"}}
    try:
        torch = _import_torch()
        result["torch-cpu"] = {"status": "available", "device": "CPU", "detail": f"PyTorch {torch.__version__}"}
    except ImportError as error:
        result["torch-cpu"] = {"status": "backend_unavailable", "device": None, "detail": str(error)}
    except Exception as error:     # noqa: BLE001
        result["torch-cpu"] = {"status": "backend_unavailable", "device": None, "detail": f"{type(error).__name__}: {error}"}
    result["torch-cuda"] = probe_gpu("torch-cuda") if result["torch-cpu"]["status"] == "available" else \
        {"status": "backend_unavailable", "device": None, "detail": "PyTorch がありません"}
    result["cupy"] = probe_gpu("cupy")
    if result["torch-cuda"]["status"] == "available":
        torch = _import_torch()
        torch.backends.cuda.matmul.allow_tf32 = False     # TF32（精度を下げて速くする機能）を使わず、float32 のまま比べる
        torch.backends.cudnn.allow_tf32 = False
        result["torch-cuda"]["detail"] += " TF32=off"
    return result


def usable(backends):
    return [b for b in BACKENDS if backends.get(b, {}).get("status") == "available"]


def to_device(backend, array):
    """NumPy の配列を backend の配列に変える（GPU なら GPU のメモリに転送する。CPU に落とすことはない）"""
    if backend == "numpy":
        return np.asarray(array)
    if backend in ("torch-cpu", "torch-cuda"):
        torch = _import_torch()
        t = torch.from_numpy(np.ascontiguousarray(array))
        return t.to("cuda") if backend == "torch-cuda" else t
    if backend == "cupy":
        return _import_cupy().asarray(array)
    raise ValueError(f"未知のバックエンド: {backend}")


def to_numpy(backend, x):
    if backend == "numpy":
        return np.asarray(x)
    if backend in ("torch-cpu", "torch-cuda"):
        return x.detach().cpu().numpy()
    if backend == "cupy":
        return _import_cupy().asnumpy(x)
    raise ValueError(f"未知のバックエンド: {backend}")


def sync(backend):
    """非同期の GPU の計算の終わりを待つ（CPU のバックエンドでは何もしない）"""
    if backend == "torch-cuda":
        _import_torch().cuda.synchronize()
    elif backend == "cupy":
        _import_cupy().cuda.Stream.null.synchronize()


def is_gpu(backend):
    return backend in GPU_BACKENDS


def axpy(backend, a, x, y):
    return a * x + y


def reduce_sum(backend, x):
    return x.sum()


def matmul(backend, A, B):
    return A @ B


def sort_copy(backend, x):
    if backend in ("torch-cpu", "torch-cuda"):
        return _import_torch().sort(x).values
    if backend == "cupy":
        return _import_cupy().sort(x)
    return np.sort(x)


def searchsorted_left(backend, s, q):
    if backend in ("torch-cpu", "torch-cuda"):
        return _import_torch().searchsorted(s, q, right=False)
    if backend == "cupy":
        return _import_cupy().searchsorted(s, q, side="left")
    return np.searchsorted(s, q, side="left")


def first_match(backend, x, key):
    """最初に key と一致する位置（なければ -1）。配列全体を比べてから最初の位置を選ぶ（総演算量は N、早期終了しない）"""
    mask = x == key
    if backend in ("torch-cpu", "torch-cuda"):
        torch = _import_torch()
        if not bool(mask.any()):
            return -1
        return int(torch.argmax(mask.to(torch.int8)).item())
    lib = _import_cupy() if backend == "cupy" else np
    if not bool(mask.any()):
        return -1
    return int(lib.argmax(mask))


def bfs_levels_dense(backend, M, start):
    """M（V×V の 0/1、float32）と Boolean の frontier による BFS の距離（-1 は到達不能）。1 段に V² の積和"""
    n = M.shape[0]
    if backend in ("torch-cpu", "torch-cuda"):
        torch = _import_torch()
        dev = M.device
        dist = torch.full((n,), -1, dtype=torch.int64, device=dev)
        frontier = torch.zeros(n, dtype=M.dtype, device=dev)
        frontier[start] = 1
        dist[start] = 0
        level = 0
        while True:
            reach = (frontier @ M) > 0
            new = reach & (dist < 0)
            if not bool(new.any()):
                break
            level += 1
            dist[new] = level
            frontier = new.to(M.dtype)
        return dist
    lib = _import_cupy() if backend == "cupy" else np
    dist = lib.full(n, -1, dtype=np.int64)
    frontier = lib.zeros(n, dtype=M.dtype)
    frontier[start] = 1
    dist[start] = 0
    level = 0
    while True:
        reach = (frontier @ M) > 0
        new = reach & (dist < 0)
        if not bool(new.any()):
            break
        level += 1
        dist[new] = level
        frontier = new.astype(M.dtype)
    return dist
