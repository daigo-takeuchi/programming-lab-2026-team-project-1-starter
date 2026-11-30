"""C-5：Level 3（選択）C5-L3-1〜4 のテスト。未実装ならスキップされる（選択課題なので、スキップのままでよい）

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_advanced -v
"""

import unittest

import ecdata
from tests.common import deep, ids, item, tiny
from tests.notebook_tasks import student


class TestSearchByName(unittest.TestCase):

    def test_partial_match(self):
        self.assertEqual(ids(student.search_by_name(tiny(), "mouse")), [1015, 1005])
        self.assertEqual(ids(student.search_by_name(tiny(), "  MOUSE ")), [1015, 1005])
        self.assertEqual(ids(student.search_by_name(tiny(), "book")), [1007, 1020])     # Notebook・Bookshelf
        self.assertEqual(student.search_by_name(tiny(), "laptop"), [])
        same = [item(1, name="Pen"), item(2, name="Red Pen"), item(3, name="Pencil")]
        self.assertEqual(ids(student.search_by_name(same, "pen")), [1, 2, 3])

    def test_empty_keyword(self):
        for word in ["", "   "]:
            with self.assertRaises(ValueError):
                student.search_by_name(tiny(), word)


class TestCategoryIndex(unittest.TestCase):

    def test_index(self):
        index = student.build_category_index(tiny())
        self.assertEqual(sorted(index), ["Electronics", "Furniture", "Kitchen", "Stationery"])
        self.assertEqual(ids(index["Furniture"]), [1019, 1017, 1020, 1014])
        self.assertEqual(sum(len(v) for v in index.values()), 20)
        self.assertEqual(student.build_category_index([]), {})

    def test_matches_filter(self):
        products = ecdata.generate_products(500, seed=9)
        index = student.build_category_index(products)
        for cat, found in index.items():
            self.assertEqual(found, student.filter_by_category(products, cat))


class TestSearchProducts(unittest.TestCase):

    def test_and_conditions(self):
        p = tiny()
        self.assertEqual(ids(student.search_products(p, category="Electronics", high=1000)), [1005, 1011])
        self.assertEqual(ids(student.search_products(p, category="Kitchen", in_stock_only=True)), [1009, 1008, 1003])
        self.assertEqual(ids(student.search_products(p, low=1800, high=1800)), [1014, 1015])
        self.assertEqual(ids(student.search_products(p, keyword="mouse", low=1000)), [1015])     # AND（OR ではない）
        self.assertEqual(student.search_products(p, category="Furniture", high=100), [])
        self.assertEqual(len(student.search_products(p)), 20)

    def test_generated_property(self):
        products = ecdata.generate_products(800, seed=10)
        found = student.search_products(products, category="Books", low=1000, high=8000, in_stock_only=True)
        self.assertTrue(all(x["category"] == "Books" and 1000 <= x["price"] <= 8000 and x["stock"] > 0 for x in found))
        self.assertEqual(len(found), sum(1 for x in products if x["category"] == "Books" and 1000 <= x["price"] <= 8000 and x["stock"] > 0))


class TestSellCart(unittest.TestCase):

    def index(self):
        return {p["id"]: p for p in tiny()}

    def test_all_or_nothing(self):
        by_id = self.index()
        self.assertIs(student.sell_cart(by_id, [(1007, 2), (1002, 5)]), True)
        self.assertEqual((by_id[1007]["stock"], by_id[1002]["stock"]), (18, 45))
        by_id = self.index()
        before = deep(by_id)
        self.assertIs(student.sell_cart(by_id, [(1007, 2), (1020, 3)]), False)
        self.assertEqual(by_id, before)
        self.assertIs(student.sell_cart(by_id, [(1020, 1), (1020, 2)]), False)       # 同じ商品は合計して判断
        self.assertEqual(by_id, before)
        self.assertIs(student.sell_cart(by_id, [(1020, 1), (1020, 1)]), True)
        self.assertEqual(by_id[1020]["stock"], 0)
        self.assertIs(student.sell_cart(self.index(), []), True)

    def test_errors_without_change(self):
        for items, error in [([(1007, 1), (2000, 1)], KeyError), ([(1007, 1), (1002, 0)], ValueError),
                             ([(1007, 1), (1002, 1.5)], ValueError)]:
            with self.subTest(items=items):
                by_id = self.index()
                before = deep(by_id)
                with self.assertRaises(error):
                    student.sell_cart(by_id, items)
                self.assertEqual(by_id, before)


if __name__ == "__main__":
    unittest.main()
