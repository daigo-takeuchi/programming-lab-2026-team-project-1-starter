"""E2：メモリの見積もり・安全上限・計測（【教員提供コード】このファイルは編集しなくてよい）

■ 計測の範囲の違い（とても大切）
  nbytes / numel × element_size : 配列・Tensor の**データ本体**だけ（ヘッダ・ライブラリの作業領域は含まない）
  sys.getsizeof                 : Python のオブジェクト**1 つ**の大きさ。list なら「参照（ポインタ）の配列」の分だけで、
                                  **中の要素（int・float のオブジェクト）は含まない** → deep_sizeof は要素も足す（共有された要素は 1 回）
  tracemalloc                   : Python のメモリ管理を通った確保だけ（NumPy の配列の本体は通常含まれる。BLAS・GPU の領域は含まない）
  RSS（resident set size）       : プロセスが実際に使っている物理メモリ（Python 以外も含む。ほかの要因で増減する）
  GPU allocated / reserved      : PyTorch のメモリプールが Tensor に割り当てた量 / プールが GPU から確保している量（reserved ≥ allocated）
  **測れない値は None（または "not_measured"）にする。0 を入れて測れたことにしない。**

■ 安全上限（Run All で大きな配列を作らない）
  default_limit()                 : ローカル：min(128 MiB, 利用可能な RAM の 10 %)、Colab：min(512 MiB, 利用可能な RAM の 10 %)
  check_budget(nbytes, label)     : 見積もりが上限を超えるなら MemoryBudgetExceeded を出す（実行の前に確かめる）
  estimate_array_bytes(shape, itemsize) / human(nbytes)
"""

import math
import os
import sys
import tracemalloc

MIB = 2 ** 20
LOCAL_LIMIT = 128 * MIB
COLAB_LIMIT = 512 * MIB


class MemoryBudgetExceeded(Exception):
    """見積もったメモリが安全上限を超える（実行しない）"""


def human(nbytes):
    if nbytes is None:
        return "not_measured"
    for unit, scale in (("GiB", 2 ** 30), ("MiB", 2 ** 20), ("KiB", 2 ** 10)):
        if abs(nbytes) >= scale:
            return f"{nbytes / scale:.2f} {unit}"
    return f"{nbytes} B"


def _available_ram():
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return None


def default_limit(colab=None):
    if colab is None:
        colab = "google.colab" in sys.modules or "COLAB_RELEASE_TAG" in os.environ
    cap = COLAB_LIMIT if colab else LOCAL_LIMIT
    avail = _available_ram()
    return min(cap, avail // 10) if avail else cap


def estimate_array_bytes(shape, itemsize):
    n = 1
    for s in shape:
        if s < 0:
            raise ValueError("shape に負の値")
        n *= s
    return n * itemsize


def check_budget(nbytes, label="", limit=None):
    """nbytes（見積もり）が上限以下なら nbytes を返す。超えるなら MemoryBudgetExceeded（何も確保しない）"""
    limit = default_limit() if limit is None else limit
    if nbytes > limit:
        raise MemoryBudgetExceeded(f"{label}：見積もり {human(nbytes)} が安全上限 {human(limit)} を超えるので実行しません")
    return nbytes


def deep_sizeof(obj, _seen=None):
    """list・tuple・dict・set を中まで数えた大きさ [バイト]（同じオブジェクトは 1 回だけ数える）。
    小さな int（-5〜256）など Python が共有するオブジェクトも、出会った 1 回目は数える（近似）"""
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


def traced_peak(func, *args, **kwargs):
    """func(*args) を tracemalloc で計測して (結果, ピーク [バイト]) を返す。
    **tracemalloc は処理を遅くする**ので、時間の計測とは別に実行する。既に tracemalloc が動いていれば、その中で差を測る"""
    started = not tracemalloc.is_tracing()
    if started:
        tracemalloc.start()
    tracemalloc.reset_peak()
    base, _ = tracemalloc.get_traced_memory()
    try:
        result = func(*args, **kwargs)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        if started:
            tracemalloc.stop()
    return result, max(0, peak - base)


def rss_bytes():
    """今の RSS [バイト]（Linux の /proc。取れなければ None）"""
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return None


def peak_rss_bytes():
    """プロセスの開始からの最大 RSS [バイト]（取れなければ None）。プロセス全体の値なので、1 つの処理の値ではない"""
    try:
        import resource
        value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return value if sys.platform == "darwin" else value * 1024
    except (ImportError, OSError):
        return None


def gpu_memory_stats(torch_module=None):
    """PyTorch CUDA のメモリの統計（allocated・reserved・peak_allocated）。GPU がなければ None"""
    torch = torch_module
    if torch is None:
        try:
            import torch                       # noqa: F811
        except ImportError:
            return None
    try:
        if not torch.cuda.is_available():
            return None
        return {"allocated": torch.cuda.memory_allocated(), "reserved": torch.cuda.memory_reserved(),
                "peak_allocated": torch.cuda.max_memory_allocated()}
    except Exception:          # noqa: BLE001
        return None


def reset_gpu_peak(torch_module=None):
    """GPU のピークの統計をリセットする（計測の前に呼ぶ）。できなければ False"""
    torch = torch_module
    if torch is None:
        try:
            import torch                       # noqa: F811
        except ImportError:
            return False
    try:
        if not torch.cuda.is_available():
            return False
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
        return True
    except Exception:          # noqa: BLE001
        return False


def list_vs_array_bytes(n):
    """N 個の float を Python の list と NumPy の float64 配列で持つときの大きさ（データ構造による違いの例）"""
    import numpy as np
    check_budget(n * 40, "list と配列の比較")
    values = [float(i) + 0.5 for i in range(n)]
    arr = np.asarray(values, dtype=np.float64)
    return {"n": n, "list_getsizeof": sys.getsizeof(values), "list_deep": deep_sizeof(values),
            "ndarray_nbytes": arr.nbytes, "ndarray_getsizeof": sys.getsizeof(arr),
            "per_element_list": deep_sizeof(values) / max(n, 1), "per_element_ndarray": arr.nbytes / max(n, 1)}


def log2_ceil(n):
    return 0 if n <= 1 else math.ceil(math.log2(n))
