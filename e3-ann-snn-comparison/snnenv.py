"""E3：実行環境の確認と研究ルートの選択（【教員提供コード】このファイルは編集しなくてよい）

  describe()            ： Python・OS・NumPy・matplotlib・PyTorch の有無、Colab かどうか、GPU が実際に計算できるか
  gpu_status()          ： GPU の状態（"OK"・"NOT_RUN"（GPU なし）・"SKIP"（PyTorch なし））。**GPU の値を作らない**
  normalize_routes(s)   ： "A" "A,C" などをルートのリストにする（A〜D のみ。未選択は空）
  results_dir()         ： 実験結果を保存するフォルダ（results/。Git 管理外）

Run All でインストール・ダウンロード・Google Drive のマウント・認証は行いません。
"""

import importlib
import os
import platform
import sys
from pathlib import Path

ROUTES = {"A": "Manifesto 型スパイク計算（時間符号・anchor pair・LUT）",
          "B": "疎な表現とイベント駆動の計算",
          "C": "Hopfield ネットワークと連想記憶",
          "D": "Reservoir computing と時間的な記憶"}


def _version(name):
    try:
        module = importlib.import_module(name)
        return getattr(module, "__version__", "あり")
    except Exception:          # noqa: BLE001
        return None


def in_colab():
    return "google.colab" in sys.modules or "COLAB_RELEASE_TAG" in os.environ


def gpu_status():
    """GPU が**実際に小さな計算をできるか**で判定する。戻り値 {"status", "name", "reason"}"""
    try:
        import torch
    except Exception as error:          # noqa: BLE001
        return {"status": "SKIP", "name": None, "reason": f"PyTorch が使えません（{type(error).__name__}）"}
    if not torch.cuda.is_available():
        return {"status": "NOT_RUN", "name": None, "reason": "CUDA の GPU が割り当てられていません（CPU だけで必修の課題を進められます）"}
    try:
        y = (torch.ones(4, device="cuda") * 2).sum().item()
        torch.cuda.synchronize()
        if y != 8.0:
            return {"status": "NOT_RUN", "name": None, "reason": "GPU の計算結果が正しくありません"}
        return {"status": "OK", "name": torch.cuda.get_device_name(0), "reason": ""}
    except Exception as error:          # noqa: BLE001
        return {"status": "NOT_RUN", "name": None, "reason": f"GPU で計算できません（{type(error).__name__}: {error}）"}


def describe():
    info = {
        "Python": platform.python_version(),
        "OS": f"{platform.system()} {platform.release()}",
        "Colab": "はい" if in_colab() else "いいえ",
        "NumPy": _version("numpy") or "なし（Route D の一部と NumPy の比較が使えません）",
        "matplotlib": _version("matplotlib") or "なし（図の代わりに表で表示します）",
        "PyTorch": _version("torch") or "なし（GPU の任意実験はスキップ）",
    }
    gpu = gpu_status()
    info["GPU"] = f"{gpu['status']} {gpu['name'] or ''} {gpu['reason']}".strip()
    for k, v in info.items():
        print(f"{k:>10}: {v}")
    return info


def normalize_routes(text):
    """"A" や "A, C" をルートのリストにする。A〜D 以外は ValueError"""
    routes = [r.strip().upper() for r in str(text or "").replace("、", ",").split(",") if r.strip()]
    bad = [r for r in routes if r not in ROUTES]
    if bad:
        raise ValueError(f"ルートは A〜D から選んでください（{bad}）")
    return sorted(set(routes))


def results_dir(base=None):
    path = Path(base or Path(__file__).resolve().parent) / "results"
    path.mkdir(exist_ok=True)
    return path
