"""C-5：Level 1 の商品検索と索引（C5-L1-1〜4）のテスト

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_search -v
期待値は Tiny データを手で確かめた値（リテラル）と、「返った商品の ID が探した ID と同じか」という性質で決めている。
"""

import unittest

import ecdata
from tests.common import TINY_IDS_IN_FILE_ORDER, deep, item, tiny
from tests.notebook_tasks import student

ALL_SORTED = sorted(TINY_IDS_IN_FILE_ORDER)
MISSING = [0, 999, 1000, 1021, 2000, -5]


class TestLinearSearch(unittest.TestCase):

    def test_first_middle_last(self):
        products = tiny()
        self.assertIs(student.linear_search_product(products, 1007), products[0])     # 先頭
        self.assertIs(student.linear_search_product(products, 1013), products[9])     # 中央
        self.assertIs(student.linear_search_product(products, 1018), products[19])    # 末尾

    def test_every_and_missing(self):
        products = tiny()
        for pid in TINY_IDS_IN_FILE_ORDER:
            with self.subTest(pid=pid):
                self.assertEqual(student.linear_search_product(products, pid)["id"], pid)
        for pid in MISSING:
            with self.subTest(missing=pid):
                self.assertIsNone(student.linear_search_product(products, pid))

    def test_empty_single_and_same_name(self):
        self.assertIsNone(student.linear_search_product([], 1))
        self.assertEqual(student.linear_search_product([item(5)], 5), item(5))
        self.assertIsNone(student.linear_search_product([item(5)], 6))
        same_name = [item(1, name="Pen"), item(2, name="Pen")]                       # 同じ名前の別商品
        self.assertIs(student.linear_search_product(same_name, 2), same_name[1])

    def test_does_not_modify(self):
        products = tiny()
        student.linear_search_product(products, 2000)
        self.assertEqual(products, tiny())


class TestSortedIndex(unittest.TestCase):

    def test_build(self):
        products = tiny()
        sorted_ids, sorted_products = student.build_sorted_index(products)
        self.assertEqual(sorted_ids, ALL_SORTED)
        self.assertEqual([p["id"] for p in sorted_products], ALL_SORTED)
        self.assertTrue(all(any(p is q for q in products) for p in sorted_products))   # コピーしない
        self.assertEqual([p["id"] for p in products], TINY_IDS_IN_FILE_ORDER)         # 元の順番のまま

    def test_empty_and_duplicate(self):
        self.assertEqual(tuple(student.build_sorted_index([])), ([], []))
        with self.assertRaises(ValueError):
            student.build_sorted_index([item(3), item(1), item(3)])

    def test_generated(self):
        products = ecdata.generate_products(1000, seed=8)
        sorted_ids, sorted_products = student.build_sorted_index(products)
        self.assertTrue(all(a < b for a, b in zip(sorted_ids, sorted_ids[1:])))
        self.assertEqual(len(sorted_ids), 1000)
        self.assertTrue(all(i == p["id"] for i, p in zip(sorted_ids, sorted_products)))


class TestBinarySearch(unittest.TestCase):

    def test_every_and_missing(self):
        sorted_ids, sorted_products = student.build_sorted_index(tiny())
        for pid in ALL_SORTED:
            with self.subTest(pid=pid):
                self.assertIs(student.binary_search_product(sorted_ids, sorted_products, pid),
                              sorted_products[ALL_SORTED.index(pid)])
        for pid in MISSING + [1010.5]:
            with self.subTest(missing=pid):
                self.assertIsNone(student.binary_search_product(sorted_ids, sorted_products, pid))

    def test_boundaries(self):
        self.assertIsNone(student.binary_search_product([], [], 1))
        self.assertEqual(student.binary_search_product([5], [item(5)], 5)["id"], 5)
        self.assertIsNone(student.binary_search_product([5], [item(5)], 4))
        self.assertIsNone(student.binary_search_product([5], [item(5)], 6))
        for n in range(1, 18):                                                       # 偶数・奇数の長さ、すべての位置と隙間
            keys = list(range(10, 10 * n + 1, 10))
            prods = [item(k) for k in keys]
            for k in keys:
                with self.subTest(n=n, key=k):
                    self.assertEqual(student.binary_search_product(keys, prods, k)["id"], k)
            for k in [5] + [x + 5 for x in keys]:
                with self.subTest(n=n, missing=k):
                    self.assertIsNone(student.binary_search_product(keys, prods, k))

    def test_matches_linear_on_generated(self):
        products = ecdata.generate_products(3000, seed=5)
        sorted_ids, sorted_products = student.build_sorted_index(products)
        for k in ecdata.make_queries(products, 300, 0.5, seed=6):
            with self.subTest(key=k):
                self.assertIs(student.binary_search_product(sorted_ids, sorted_products, k),
                              student.linear_search_product(products, k))


class TestDictIndex(unittest.TestCase):

    def test_build(self):
        products = tiny()
        by_id = student.build_product_index(products)
        self.assertEqual(sorted(by_id), ALL_SORTED)
        self.assertTrue(all(by_id[p["id"]] is p for p in products))
        self.assertIsNone(by_id.get(2000))
        self.assertEqual(student.build_product_index([]), {})

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            student.build_product_index([item(1), item(2), item(1, price=999)])

    def test_after_insert_and_delete(self):
        """dict の索引への追加・削除の後の検索（dict の操作そのもの）"""
        by_id = student.build_product_index(tiny())
        by_id[1500] = item(1500)
        del by_id[1013]
        self.assertEqual(by_id.get(1500)["id"], 1500)
        self.assertIsNone(by_id.get(1013))

    def test_three_methods_agree(self):
        products = ecdata.generate_products(2000, seed=11)
        sorted_ids, sorted_products = student.build_sorted_index(products)
        by_id = student.build_product_index(products)
        for k in ecdata.make_queries(products, 200, 0.5, seed=12):
            with self.subTest(key=k):
                a = student.linear_search_product(products, k)
                self.assertIs(student.binary_search_product(sorted_ids, sorted_products, k), a)
                self.assertIs(by_id.get(k), a)
        self.assertEqual(products, deep(ecdata.generate_products(2000, seed=11)))


if __name__ == "__main__":
    unittest.main()
