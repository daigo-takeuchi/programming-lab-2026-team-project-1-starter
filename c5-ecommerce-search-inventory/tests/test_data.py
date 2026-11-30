"""C-5：教員提供のデータ・測定のモジュールのテスト（学生の関数を使わないので、最初から成功する）

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_data -v
"""

import tempfile
import unittest
from pathlib import Path

import ecbench
import ecdata
from tests.common import TINY_IDS_IN_FILE_ORDER, item, tiny


class TestLoadProducts(unittest.TestCase):

    def write(self, text):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        return tmp.name

    def test_tiny(self):
        products = tiny()
        self.assertEqual([p["id"] for p in products], TINY_IDS_IN_FILE_ORDER)
        self.assertEqual(products[9], {"id": 1013, "name": "Headphones", "category": "Electronics", "price": 4800, "stock": 5})
        self.assertTrue(all(isinstance(p["price"], int) and isinstance(p["stock"], int) for p in products))
        self.assertEqual(sum(p["stock"] == 0 for p in products), 3)

    def test_invalid_rows(self):
        header = "id,name,category,price,stock\n"
        for row in ["1,A,X,-1,1", "1,A,X,1,-1", "1,A,X,abc,1", "x,A,X,1,1", "1,,X,1,1", "1,A,X,1.5,1"]:
            with self.subTest(row=row):
                with self.assertRaises(ValueError):
                    ecdata.load_products(self.write(header + row + "\n"))
        with self.assertRaises(ValueError):
            ecdata.load_products(self.write(header + "1,A,X,1,1\n1,B,Y,2,2\n"))      # ID の重複
        with self.assertRaises(ValueError):
            ecdata.load_products(self.write("id,name,price,stock\n1,A,1,1\n"))     # 列の不足

    def test_empty(self):
        self.assertEqual(ecdata.load_products(self.write("")), [])
        self.assertEqual(ecdata.load_products(self.write("id,name,category,price,stock\n")), [])

    def test_product_problems(self):
        self.assertEqual(ecdata.product_problems(item(1)), [])
        self.assertTrue(ecdata.product_problems(item(1, price=-1)))
        self.assertTrue(ecdata.product_problems(item(1, stock=2.5)))
        self.assertTrue(ecdata.product_problems(item(1, price=True)))
        self.assertTrue(ecdata.product_problems({"id": 1}))


class TestGenerated(unittest.TestCase):

    def test_reproducible(self):
        self.assertEqual(ecdata.generate_products(500, seed=3), ecdata.generate_products(500, seed=3))
        self.assertNotEqual(ecdata.generate_products(500, seed=3), ecdata.generate_products(500, seed=4))

    def test_valid_unique_unsorted(self):
        products = ecdata.generate_products(2000, seed=1)
        pids = [p["id"] for p in products]
        self.assertEqual(len(set(pids)), 2000)
        self.assertTrue(all(1 <= x <= 4000 for x in pids))
        self.assertNotEqual(pids, sorted(pids))
        self.assertTrue(all(not ecdata.product_problems(p) for p in products))
        names = [p["name"] for p in products]
        self.assertLess(len(set(names)), len(names))                               # 商品名は重複する
        self.assertEqual(ecdata.generate_products(0), [])

    def test_queries_success_rate(self):
        products = ecdata.generate_products(300, seed=1)
        present = {p["id"] for p in products}
        for rate in [0.0, 0.25, 0.5, 1.0]:
            with self.subTest(rate=rate):
                keys = ecdata.make_queries(products, 200, rate, seed=2)
                self.assertEqual(len(keys), 200)
                self.assertEqual(sum(k in present for k in keys), round(200 * rate))
        self.assertEqual(ecdata.make_queries(products, 50, 0.5, seed=9), ecdata.make_queries(products, 50, 0.5, seed=9))
        with self.assertRaises(ValueError):
            ecdata.make_queries(products, 10, 1.5)

    def test_workload_is_valid(self):
        products = ecdata.generate_products(200, seed=1)
        for read_ratio in [0.0, 0.5, 0.95, 1.0]:
            ops = ecdata.make_workload(products, 500, read_ratio, seed=3)
            self.assertEqual(ops, ecdata.make_workload(products, 500, read_ratio, seed=3))
            present = {p["id"] for p in products}
            for op in ops:                                                      # 集合だけで操作の列を追いかける
                if op[0] in ("sell", "restock"):
                    self.assertIn(op[1], present)
                    self.assertGreater(op[2], 0)
                elif op[0] == "delete":
                    self.assertIn(op[1], present)
                    present.remove(op[1])
                elif op[0] == "insert":
                    self.assertNotIn(op[1]["id"], present)
                    self.assertEqual(ecdata.product_problems(op[1]), [])
                    present.add(op[1]["id"])
            counts = ecdata.workload_counts(ops)
            self.assertEqual(sum(counts.values()), 500)
            if read_ratio == 1.0:
                self.assertEqual(counts["search"], 500)
            if read_ratio == 0.0:
                self.assertEqual(counts["search"], 0)
        only_insert = ecdata.workload_counts(ecdata.make_workload(products, 50, 0.0, seed=1, update_mix={"insert": 1.0}))
        self.assertEqual(only_insert["insert"], 50)

    def test_store_problems_detects(self):
        a, b = item(1), item(2)
        good = {"products": [b, a], "sorted_ids": [1, 2], "sorted_products": [a, b], "by_id": {1: a, 2: b}}
        self.assertEqual(ecdata.store_problems(good), [])
        cases = [
            {"products": [b, a, item(3)], "sorted_ids": [1, 2], "sorted_products": [a, b], "by_id": {1: a, 2: b}},
            {"products": [b, a], "sorted_ids": [2, 1], "sorted_products": [b, a], "by_id": {1: a, 2: b}},
            {"products": [b, a], "sorted_ids": [1, 2], "sorted_products": [b, a], "by_id": {1: a, 2: b}},
            {"products": [b, a], "sorted_ids": [1, 2], "sorted_products": [dict(a), b], "by_id": {1: a, 2: b}},
            {"products": [b, a], "sorted_ids": [1, 2], "sorted_products": [a, b], "by_id": {1: a}},
            {"products": [b, dict(a, stock=-1)], "sorted_ids": [1, 2], "sorted_products": [a, b], "by_id": {1: a, 2: b}},
        ]
        for i, store in enumerate(cases):
            with self.subTest(case=i):
                self.assertTrue(ecdata.store_problems(store))


class TestBench(unittest.TestCase):

    def test_timed_and_table(self):
        result, seconds = ecbench.timed(sum, [1, 2, 3], repeat=3)
        self.assertEqual(result, 6)
        self.assertGreaterEqual(seconds, 0.0)
        with self.assertRaises(ValueError):
            ecbench.check_work(10_000, 10_000)
        self.assertGreater(ecbench.time_lookups({1: 1}.get, [1, 2]), 0.0)

    def test_dict_only_workload_runs(self):
        """dict の方式は Python の dict の操作だけなので、学生の在庫の関数の代わりに簡単な関数で動くか確かめる"""
        def sell(product, q):
            return "sold"

        def restock(product, q):
            return "restocked"

        products = ecdata.generate_products(50, seed=1)
        ops = ecdata.make_workload(products, 200, 0.5, seed=2)
        result = ecbench.run_workload("dict", products, ops, {"build_product_index": lambda ps: {p["id"]: p for p in ps},
                                                              "sell_product": sell, "restock_product": restock})
        self.assertEqual(len(result["log"]), 200)
        self.assertEqual(products, ecdata.generate_products(50, seed=1))      # 元のデータは変わらない
        with self.assertRaises(ValueError):
            ecbench.run_workload("tree", products, ops, {})


if __name__ == "__main__":
    unittest.main()
