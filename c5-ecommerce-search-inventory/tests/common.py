"""テストで共通に使うデータ（【教員提供コード】）"""

import copy
from pathlib import Path

import ecdata

PROJECT_DIR = Path(__file__).resolve().parent.parent
TINY_CSV = PROJECT_DIR / "data" / "sample_products.csv"
TINY_IDS_IN_FILE_ORDER = [1007, 1002, 1015, 1004, 1011, 1001, 1019, 1008, 1003, 1013,
                          1006, 1017, 1010, 1005, 1020, 1012, 1009, 1016, 1014, 1018]


def tiny():
    """Tiny データ（20 件）の新しいコピー"""
    return ecdata.load_products(TINY_CSV)


def item(pid, price=100, stock=1, name=None, category="Test"):
    return {"id": pid, "name": name or f"Item {pid}", "category": category, "price": price, "stock": stock}


def ids(products):
    return [p["id"] for p in products]


def deep(x):
    return copy.deepcopy(x)
