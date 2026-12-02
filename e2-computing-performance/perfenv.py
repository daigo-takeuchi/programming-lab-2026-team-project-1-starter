"""E2：実行環境の確認と記録・Starter の安全な展開（【教員提供コード】このファイルは編集しなくてよい）

  is_colab()                         : Google Colab の中で動いているか
  environment_info(backends=None)    : OS・Python・CPU・RAM・NumPy（BLAS）・GPU などの情報（取れない値は "unknown"）
  print_environment(info)            : 表で表示
  new_run_id(prefix="run")           : 実験の記録に付ける ID（日時と乱数。個人情報は含めない）
  save_json(obj, path)               : JSON で保存（記録用）
  safe_extract_zip(zip_path, dest)   : ZIP を dest の中だけに展開する（危険なエントリ・既存のファイルの上書きを拒否）

**個人情報（氏名・Google アカウント・IP アドレス・ホスト名・ユーザー名・認証情報）は記録しません。**
GPU の情報は perfbackend.probe_gpu() の結果（実際に GPU のメモリを確保して計算できたか）を使います。ライブラリの import の成否だけでは判断しません。
"""

import json
import os
import platform
import random
import sys
import time
import zipfile
from pathlib import Path, PurePosixPath

UNKNOWN = "unknown"


def is_colab():
    return "google.colab" in sys.modules or "COLAB_RELEASE_TAG" in os.environ or "COLAB_GPU" in os.environ


def _cpu_model():
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or UNKNOWN


def _physical_cores():
    try:
        pairs = set()
        phys = core = None
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for line in f:
                if line.startswith("physical id"):
                    phys = line.split(":", 1)[1].strip()
                elif line.startswith("core id"):
                    core = line.split(":", 1)[1].strip()
                elif not line.strip():
                    if core is not None:
                        pairs.add((phys, core))
                    phys = core = None
        return len(pairs) or UNKNOWN
    except OSError:
        return UNKNOWN


def memory_info():
    """(合計 RAM, 利用可能な RAM) [バイト]。取れなければ "unknown" """
    try:
        values = {}
        with open("/proc/meminfo", encoding="utf-8") as f:
            for line in f:
                key, rest = line.split(":", 1)
                values[key] = int(rest.split()[0]) * 1024
        return values.get("MemTotal", UNKNOWN), values.get("MemAvailable", UNKNOWN)
    except (OSError, ValueError):
        return UNKNOWN, UNKNOWN


def _blas_info():
    """NumPy が使う BLAS の名前（取れなければ unknown）。表示を捕まえずに、設定の辞書から読む"""
    try:
        import numpy as np
        config = np.show_config(mode="dicts") if "mode" in np.show_config.__code__.co_varnames else None
        if config:
            blas = config.get("Build Dependencies", {}).get("blas", {})
            return f"{blas.get('name', UNKNOWN)} {blas.get('version', '')}".strip()
    except Exception:          # noqa: BLE001  情報が取れないだけ（測定には影響しない）
        pass
    return UNKNOWN


def _thread_env():
    keys = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
    return {k: os.environ.get(k, "not set") for k in keys}


def environment_info(backends=None, dtype="float64", seed=None, config=None, starter_version="1.0"):
    """実行環境の情報（辞書）。backends に perfbackend.available_backends() の結果を渡すと GPU の情報も入れる"""
    total, avail = memory_info()
    info = {
        "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "starter": f"E2 Integrated Starter v{starter_version}",
        "environment": "google_colab" if is_colab() else "local",
        "os": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "cpu_model": _cpu_model(),
        "cpu_arch": platform.machine() or UNKNOWN,
        "physical_cores": _physical_cores(),
        "logical_cores": os.cpu_count() or UNKNOWN,
        "ram_total_bytes": total,
        "ram_available_bytes": avail,
        "thread_env": _thread_env(),
        "dtype": dtype,
        "seed": seed,
    }
    try:
        import numpy as np
        info["numpy"] = np.__version__
        info["blas"] = _blas_info()
    except ImportError:
        info["numpy"] = "not installed"
        info["blas"] = UNKNOWN
    try:
        import torch
        info["torch"] = torch.__version__
        info["torch_cpu_threads"] = torch.get_num_threads()
        info["cuda_runtime"] = getattr(torch.version, "cuda", None) or UNKNOWN
    except ImportError:
        info["torch"] = "not installed"
    except Exception as error:      # noqa: BLE001
        info["torch"] = f"import error: {type(error).__name__}"
    try:
        import cupy
        info["cupy"] = cupy.__version__
    except ImportError:
        info["cupy"] = "not installed"
    except Exception as error:      # noqa: BLE001
        info["cupy"] = f"import error: {type(error).__name__}"
    if backends is not None:
        info["backends"] = {k: v["status"] for k, v in backends.items()}
        gpu = next((v for k, v in backends.items() if k in ("torch-cuda", "cupy") and v["status"] == "available"), None)
        info["gpu_available"] = gpu is not None
        info["gpu_model"] = gpu.get("device", UNKNOWN) if gpu else None
        info["gpu_memory_total_bytes"] = gpu.get("memory_total", UNKNOWN) if gpu else None
        info["gpu_memory_free_bytes"] = gpu.get("memory_free", UNKNOWN) if gpu else None
    if config:
        info["config"] = config
    return info


def print_environment(info):
    def fmt(v):
        if isinstance(v, int) and not isinstance(v, bool) and v > 10 ** 6:
            return f"{v / 2 ** 30:.2f} GiB"
        return str(v)
    width = max(len(k) for k in info)
    for k, v in info.items():
        print(f"  {k:<{width}} : {fmt(v)}")


def new_run_id(prefix="run"):
    """日時と乱数の ID（例 run_20261202_131500_a1b2）。個人を特定する情報を含めない"""
    return f"{prefix}_{time.strftime('%Y%m%d_%H%M%S')}_{random.SystemRandom().randrange(16 ** 4):04x}"


def save_json(obj, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    return path


class UnsafeArchive(Exception):
    """ZIP に危険なエントリ（絶対パス・.. ・リンク）がある、または既存のファイルを上書きしようとした"""


def safe_extract_zip(zip_path, dest, max_files=500, max_bytes=50_000_000):
    """ZIP を dest の中に展開して、展開したファイルの数を返す。

    次の場合は**何も書き込まずに** UnsafeArchive を出す：絶対パス・ドライブ名・「..」を含むエントリ、シンボリックリンク、
    dest の外を指すエントリ、既にあるファイル（上書きしない）、ファイルの数・展開後の大きさが上限を超える。
    """
    dest = Path(dest).resolve()
    with zipfile.ZipFile(zip_path) as zf:
        infos = zf.infolist()
        if len(infos) > max_files or sum(i.file_size for i in infos) > max_bytes:
            raise UnsafeArchive("ZIP のファイルの数・大きさが上限を超えています")
        plan = []
        for info in infos:
            name = info.filename
            parts = PurePosixPath(name.replace("\\", "/")).parts
            if not name or name.startswith(("/", "\\")) or (parts and ":" in parts[0]) or ".." in parts:
                raise UnsafeArchive(f"危険なパスのエントリ: {name!r}")
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise UnsafeArchive(f"シンボリックリンクのエントリ: {name!r}")
            target = (dest / Path(*parts)).resolve() if parts else dest
            if target != dest and dest not in target.parents:
                raise UnsafeArchive(f"展開先の外を指すエントリ: {name!r}")
            if info.is_dir():
                continue
            if target.exists():
                raise UnsafeArchive(f"既にあるファイルは上書きしません: {target}")
            plan.append((info, target))
        for info, target in plan:
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(target, "xb") as out:
                out.write(src.read())
    return len(plan)
