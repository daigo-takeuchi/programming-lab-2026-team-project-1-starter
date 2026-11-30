"""C-5：条件検索と並べ替え（C5-L1-5・L2-1・L2-2）のテスト

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_filters -v
"""

import unittest

import ecdata
from tests.common import ids, item, tiny
from tests.notebook_tasks import student


class TestCategory(unittest.TestCase):

    def test_tiny(self):
        self.assertEqual(ids(student.filter_by_category(tiny(), "Furniture")), [1019, 1017, 1020, 1014])
        self.assertEqual(ids(student.filter_by_category(tiny(), "Kitchen")), [1008, 1003, 1010, 1009])
        self.assertEqual(len(student.filter_by_category(tiny(), "Stationery")), 6)
        self.assertEqual(student.filter_by_category(tiny(), "Toys"), [])
        self.assertEqual(student.filter_by_category(tiny(), "kitchen"), [])            # 大文字・小文字は区別する
        self.assertEqual(student.filter_by_category([], "Kitchen"), [])

    def test_includes_zero_stock_and_no_copy(self):
        products = tiny()
        found = student.filter_by_category(products, "Kitchen")
        self.assertIn(1010, ids(found))                                               # 在庫 0 も含む
        self.assertTrue(all(any(p is q for q in products) for p in found))
        self.assertEqual(products, tiny())

    def test_generated_property(self):
        products = ecdata.generate_products(1000, seed=2)
        for cat in ecdata.CATEGORIES:
            found = student.filter_by_category(products, cat)
            self.assertTrue(all(p["category"] == cat for p in found))
            self.assertEqual(len(found), sum(1 for p in products if p["category"] == cat))
            positions = [products.index(p) for p in found]
            self.assertEqual(positions, sorted(positions))                            # 元の順番


class TestPrice(unittest.TestCase):

    def test_tiny(self):
        self.assertEqual(ids(student.filter_by_price(tiny(), 1200, 1800)), [1003, 1010, 1014, 1015])
        self.assertEqual(ids(student.filter_by_price(tiny(), 120, 120)), [1002, 1006])   # 両端を含む
        self.assertEqual(ids(student.filter_by_price(tiny(), 121, 149)), [])
        self.assertEqual(ids(student.filter_by_price(tiny(), 9800, 100000)), [1020, 1017])
        self.assertEqual(student.filter_by_price(tiny(), 500, 100), [])
        self.assertEqual(student.filter_by_price([], 0, 100), [])

    def test_boundaries_exact(self):
        products = [item(1, price=99), item(2, price=100), item(3, price=200), item(4, price=201), item(5, price=100)]
        self.assertEqual(ids(student.filter_by_price(products, 100, 200)), [2, 5, 3])

    def test_generated_property(self):
        products = ecdata.generate_products(1000, seed=3)
        found = student.filter_by_price(products, 3000, 6000)
        self.assertTrue(all(3000 <= p["price"] <= 6000 for p in found))
        self.assertEqual(len(found), sum(1 for p in products if 3000 <= p["price"] <= 6000))
        keys = [(p["price"], p["id"]) for p in found]
        self.assertTrue(all(a < b for a, b in zip(keys, keys[1:])))
        self.assertEqual(products, ecdata.generate_products(1000, seed=3))


class TestSortByPrice(unittest.TestCase):

    def test_ascending(self):
        result = student.sort_by_price(tiny())
        self.assertEqual(ids(result[:5]), [1002, 1006, 1012, 1018, 1001])
        self.assertEqual(ids(result[-3:]), [1016, 1020, 1017])
        self.assertEqual(len(result), 20)

    def test_descending_ties_by_id(self):
        result = student.sort_by_price(tiny(), descending=True)
        self.assertEqual(ids(result[:4]), [1017, 1020, 1016, 1013])
        self.assertEqual(ids(result[-2:]), [1002, 1006])                              # 同じ価格は ID の小さい順
        self.assertEqual(ids(student.sort_by_price(tiny(), True))[8:10], [1003, 1010])   # 1200 円の 2 件

    def test_original_unchanged_and_empty(self):
        products = tiny()
        student.sort_by_price(products, descending=True)
        self.assertEqual(products, tiny())
        self.assertEqual(student.sort_by_price([]), [])

    def test_generated_property(self):
        products = ecdata.generate_products(800, seed=4)
        asc = student.sort_by_price(products)
        desc = student.sort_by_price(products, descending=True)
        for result, sign in [(asc, 1), (desc, -1)]:
            keys = [(sign * p["price"], p["id"]) for p in result]
            self.assertTrue(all(a < b for a, b in zip(keys, keys[1:])))
            self.assertEqual(sorted(p["id"] for p in result), sorted(p["id"] for p in products))


if __name__ == "__main__":
    unittest.main()
