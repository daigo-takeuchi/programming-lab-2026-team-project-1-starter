"""C-5：在庫管理（C5-L1-6・L1-7・L2-3・L2-7）のテスト

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_inventory -v
「失敗した処理はデータを変えない」ことも確かめる。
"""

import unittest

from tests.common import deep, ids, item, tiny
from tests.notebook_tasks import student

BAD_QUANTITIES = [0, -1, -10, 1.0, 2.5, True, False, "3", None]


class TestRestock(unittest.TestCase):

    def test_normal(self):
        p = item(1, stock=10)
        self.assertEqual(student.restock_product(p, 5), 15)
        self.assertEqual(p["stock"], 15)
        p0 = item(2, stock=0)
        self.assertEqual(student.restock_product(p0, 1), 1)

    def test_bad_quantity_unchanged(self):
        for q in BAD_QUANTITIES:
            with self.subTest(quantity=q):
                p = item(1, stock=10)
                with self.assertRaises(ValueError):
                    student.restock_product(p, q)
                self.assertEqual(p, item(1, stock=10))

    def test_only_stock_changes(self):
        p = item(1, price=500, stock=3)
        student.restock_product(p, 2)
        self.assertEqual(p, item(1, price=500, stock=5))


class TestSell(unittest.TestCase):

    def test_normal(self):
        p = item(1, stock=10)
        self.assertIs(student.sell_product(p, 3), True)
        self.assertEqual(p["stock"], 7)

    def test_exact_stock_becomes_zero(self):
        p = item(1, stock=4)
        self.assertIs(student.sell_product(p, 4), True)
        self.assertEqual(p["stock"], 0)
        self.assertIs(student.sell_product(p, 1), False)                        # 欠品
        self.assertEqual(p["stock"], 0)

    def test_insufficient_unchanged(self):
        for stock, q in [(2, 3), (0, 1), (5, 6), (1, 100)]:
            with self.subTest(stock=stock, quantity=q):
                p = item(1, stock=stock)
                self.assertIs(student.sell_product(p, q), False)
                self.assertEqual(p, item(1, stock=stock))

    def test_bad_quantity_unchanged(self):
        for q in BAD_QUANTITIES:
            with self.subTest(quantity=q):
                p = item(1, stock=10)
                with self.assertRaises(ValueError):
                    student.sell_product(p, q)
                self.assertEqual(p["stock"], 10)

    def test_sequence_never_negative(self):
        p = item(1, stock=10)
        results = [student.sell_product(p, q) for q in [3, 3, 3, 3, 1, 1]]
        self.assertEqual(results, [True, True, True, False, True, False])
        self.assertEqual(p["stock"], 0)
        student.restock_product(p, 5)
        self.assertIs(student.sell_product(p, 5), True)
        self.assertEqual(p["stock"], 0)


class TestLowStock(unittest.TestCase):

    def test_tiny(self):
        self.assertEqual(ids(student.find_low_stock_products(tiny(), 0)), [1010, 1016, 1019])
        self.assertEqual(ids(student.find_low_stock_products(tiny(), 3)), [1010, 1016, 1019, 1020, 1017])
        self.assertEqual(ids(student.find_low_stock_products(tiny(), 5)), [1010, 1016, 1019, 1020, 1017, 1013])
        self.assertEqual(len(student.find_low_stock_products(tiny(), 1000)), 20)
        self.assertEqual(student.find_low_stock_products([], 3), [])

    def test_ties_by_id_and_unchanged(self):
        products = [item(9, stock=1), item(3, stock=1), item(5, stock=0), item(7, stock=2)]
        before = deep(products)
        self.assertEqual(ids(student.find_low_stock_products(products, 1)), [5, 3, 9])
        self.assertEqual(products, before)

    def test_bad_threshold(self):
        for t in [-1, 1.5, "3", None, True]:
            with self.subTest(threshold=t):
                with self.assertRaises(ValueError):
                    student.find_low_stock_products(tiny(), t)


class TestUpdateProduct(unittest.TestCase):

    def test_update(self):
        p = item(1, price=500, stock=3)
        result = student.update_product(p, {"price": 980, "stock": 0, "name": "New Name", "category": "Books"})
        self.assertIs(result, p)
        self.assertEqual(p, {"id": 1, "name": "New Name", "category": "Books", "price": 980, "stock": 0})
        self.assertIs(student.update_product(p, {}), p)

    def test_rejects_without_change(self):
        cases = [{"id": 2}, {"color": "red"}, {"price": -1}, {"price": 99.5}, {"stock": -3}, {"stock": "5"},
                 {"name": ""}, {"category": None}, {"price": 50, "stock": -1}, {"stock": 4, "id": 9}, {"price": True}]
        for changes in cases:
            with self.subTest(changes=changes):
                p = item(1, price=500, stock=3)
                with self.assertRaises(ValueError):
                    student.update_product(p, changes)
                self.assertEqual(p, item(1, price=500, stock=3))


if __name__ == "__main__":
    unittest.main()
