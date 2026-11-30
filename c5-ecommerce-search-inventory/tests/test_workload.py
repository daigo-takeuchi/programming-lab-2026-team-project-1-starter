"""C-5：検索と更新が混ざった業務（ecbench.run_workload）で、3 方式の結果が一致するかのテスト

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_workload -v
第8章の実験 4・5 と同じ方法で、操作ごとの結果と最後の商品データを比べる（時間は比べない）。
"""

import unittest

import ecbench
import ecdata
from tests.notebook_tasks import student


class TestWorkload(unittest.TestCase):

    def run_all(self, products, ops):
        funcs = student.funcs()
        return {m: ecbench.run_workload(m, products, ops, funcs) for m in ecbench.METHODS}

    def test_three_methods_agree(self):
        products = ecdata.generate_products(400, seed=21)
        for read_ratio in [0.95, 0.5, 0.1, 0.0]:
            with self.subTest(read_ratio=read_ratio):
                ops = ecdata.make_workload(products, 800, read_ratio, seed=22)
                results = self.run_all(products, ops)
                logs = [r["log"] for r in results.values()]
                finals = [r["final"] for r in results.values()]
                self.assertEqual(logs[0], logs[1])
                self.assertEqual(logs[0], logs[2])
                self.assertEqual(finals[0], finals[1])
                self.assertEqual(finals[0], finals[2])
                self.assertTrue(all(row[4] >= 0 for row in finals[0]))              # 在庫は負にならない

    def test_does_not_share_state(self):
        products = ecdata.generate_products(100, seed=1)
        ops = ecdata.make_workload(products, 300, 0.3, seed=2)
        self.run_all(products, ops)
        self.assertEqual(products, ecdata.generate_products(100, seed=1))
        self.assertEqual(ops, ecdata.make_workload(products, 300, 0.3, seed=2))

    def test_expected_counts(self):
        products = ecdata.generate_products(200, seed=3)
        ops = ecdata.make_workload(products, 400, 0.5, seed=4)
        result = ecbench.run_workload("sorted", products, ops, student.funcs())
        counts = ecdata.workload_counts(ops)
        self.assertEqual(len(result["final"]), 200 + counts["insert"] - counts["delete"])
        searches = [log for op, log in zip(ops, result["log"]) if op[0] == "search"]
        self.assertEqual(sum(x is not None for x in searches), sum(1 for op, x in zip(ops, result["log"]) if op[0] == "search" and x == op[1]))

    def test_compare_workload_table(self):
        products = ecdata.generate_products(300, seed=5)
        ops = ecdata.make_workload(products, 300, 0.5, seed=6)
        rows, consistent = ecbench.compare_workload(products, ops, student.funcs(), repeat=1)
        self.assertTrue(consistent)
        self.assertEqual([r["method"] for r in rows], list(ecbench.METHODS))
        self.assertTrue(all(r["total_ms"] >= r["search_ms"] for r in rows))


if __name__ == "__main__":
    unittest.main()
