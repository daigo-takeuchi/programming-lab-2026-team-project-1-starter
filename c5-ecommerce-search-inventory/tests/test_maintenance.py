"""C-5：索引の維持と整合性（C5-L2-4〜6 と、教員提供の索引の組み合わせ）のテスト

実行（c5-ecommerce-search-inventory ディレクトリで）:  python -m unittest tests.test_maintenance -v
ecdata.store_problems で、3 つの索引が食い違っていないことを確かめる。
"""

import random
import unittest

import ecdata
from tests.common import TINY_IDS_IN_FILE_ORDER, deep, ids, item, tiny
from tests.notebook_tasks import student


def pair(products=None):
    return student.build_sorted_index(tiny() if products is None else products)


class TestInsertSorted(unittest.TestCase):

    def assertConsistent(self, sorted_ids, sorted_products):
        self.assertTrue(all(a < b for a, b in zip(sorted_ids, sorted_ids[1:])), sorted_ids)
        self.assertEqual(sorted_ids, [p["id"] for p in sorted_products])

    def test_positions(self):
        base = [p for p in tiny() if p["id"] not in (1001, 1010, 1020)]
        for pid in (900, 1001, 1010, 1020, 5000):
            with self.subTest(pid=pid):
                sorted_ids, sorted_products = pair(deep(base))
                new = item(pid)
                self.assertIsNone(student.insert_sorted(sorted_ids, sorted_products, new))
                self.assertConsistent(sorted_ids, sorted_products)
                self.assertEqual(len(sorted_ids), 18)
                self.assertIs(sorted_products[sorted_ids.index(pid)], new)

    def test_empty_and_many(self):
        sorted_ids, sorted_products = [], []
        order = list(range(1, 101))
        random.Random(1).shuffle(order)
        for pid in order:
            student.insert_sorted(sorted_ids, sorted_products, item(pid))
        self.assertEqual(sorted_ids, list(range(1, 101)))
        self.assertConsistent(sorted_ids, sorted_products)

    def test_rejects_without_change(self):
        for bad in [item(1013), item(1001), item(1020), item(1500, price=-1), item(1500, stock=1.5), {"id": 1500}]:
            with self.subTest(product=bad):
                sorted_ids, sorted_products = pair()
                before = deep((sorted_ids, sorted_products))
                with self.assertRaises(ValueError):
                    student.insert_sorted(sorted_ids, sorted_products, bad)
                self.assertEqual((sorted_ids, sorted_products), before)


class TestRemove(unittest.TestCase):

    def test_remove_sorted_every_position(self):
        for pid in sorted(TINY_IDS_IN_FILE_ORDER):
            with self.subTest(pid=pid):
                sorted_ids, sorted_products = pair()
                removed = student.remove_sorted(sorted_ids, sorted_products, pid)
                self.assertEqual(removed["id"], pid)
                self.assertNotIn(pid, sorted_ids)
                self.assertEqual(len(sorted_products), 19)
                self.assertEqual(sorted_ids, [p["id"] for p in sorted_products])

    def test_remove_sorted_missing(self):
        for pid in [1000, 1021, 1500, 1010.5]:
            with self.subTest(pid=pid):
                sorted_ids, sorted_products = pair()
                before = deep((sorted_ids, sorted_products))
                with self.assertRaises(KeyError):
                    student.remove_sorted(sorted_ids, sorted_products, pid)
                self.assertEqual((sorted_ids, sorted_products), before)
        with self.assertRaises(KeyError):
            student.remove_sorted([], [], 1)

    def test_remove_sorted_twice(self):
        sorted_ids, sorted_products = pair()
        student.remove_sorted(sorted_ids, sorted_products, 1013)
        with self.assertRaises(KeyError):
            student.remove_sorted(sorted_ids, sorted_products, 1013)

    def test_remove_from_list(self):
        for pid in [1007, 1013, 1018]:                                           # 先頭・中央・末尾
            with self.subTest(pid=pid):
                products = tiny()
                target = products[TINY_IDS_IN_FILE_ORDER.index(pid)]
                self.assertIs(student.remove_from_list(products, pid), target)
                self.assertEqual(ids(products), [x for x in TINY_IDS_IN_FILE_ORDER if x != pid])
        products = tiny()
        with self.assertRaises(KeyError):
            student.remove_from_list(products, 2000)
        self.assertEqual(products, tiny())
        with self.assertRaises(KeyError):
            student.remove_from_list([], 1)


class TestStore(unittest.TestCase):
    """教員提供の make_store・register_product・delete_product など（学生の関数を組み合わせたもの）"""

    def test_initial_and_operations(self):
        store = student.make_store(tiny())
        self.assertEqual(ecdata.store_problems(store), [])
        student.register_product(store, item(1500, stock=4))
        self.assertIs(student.sell_by_id(store, 1500, 4), True)
        self.assertEqual(student.restock_by_id(store, 1007, 10), 30)
        student.update_by_id(store, 1013, {"price": 4500, "category": "Audio"})
        removed = student.delete_product(store, 1019)
        self.assertEqual(removed["id"], 1019)
        self.assertEqual(ecdata.store_problems(store), [])
        self.assertEqual(student.find_product(store, 1500)["stock"], 0)
        self.assertEqual(student.binary_search_product(store["sorted_ids"], store["sorted_products"], 1013)["price"], 4500)
        self.assertIsNone(student.linear_search_product(store["products"], 1019))
        self.assertIsNone(student.binary_search_product(store["sorted_ids"], store["sorted_products"], 1019))
        self.assertIsNone(student.find_product(store, 1019))

    def test_failures_leave_store_unchanged(self):
        store = student.make_store(tiny())
        before = deep(store)
        for action, error in [(lambda: student.register_product(store, item(1007)), ValueError),
                              (lambda: student.register_product(store, item(1500, price=-5)), ValueError),
                              (lambda: student.delete_product(store, 2000), KeyError),
                              (lambda: student.sell_by_id(store, 2000, 1), KeyError),
                              (lambda: student.sell_by_id(store, 1007, 0), ValueError),
                              (lambda: student.update_by_id(store, 1007, {"id": 1}), ValueError)]:
            with self.assertRaises(error):
                action()
            self.assertEqual(store, before)
        self.assertIs(student.sell_by_id(store, 1020, 3), False)                  # 在庫 2
        self.assertEqual(store, before)

    def test_random_operations_keep_consistency(self):
        rng = random.Random(7)
        store = student.make_store(ecdata.generate_products(300, seed=7))
        next_id = 10_000
        for step in range(600):
            kind = rng.choice(["insert", "delete", "sell", "restock", "update"])
            pids = list(store["by_id"])
            if kind == "insert" or not pids:
                student.register_product(store, item(next_id, price=rng.randrange(0, 5000), stock=rng.randrange(0, 10)))
                next_id += 1
            elif kind == "delete":
                student.delete_product(store, rng.choice(pids))
            elif kind == "sell":
                pid = rng.choice(pids)
                before = store["by_id"][pid]["stock"]
                ok = student.sell_by_id(store, pid, 3)
                self.assertEqual(store["by_id"][pid]["stock"], before - 3 if ok else before)
                self.assertEqual(ok, before >= 3)
            elif kind == "restock":
                student.restock_by_id(store, rng.choice(pids), 2)
            else:
                student.update_by_id(store, rng.choice(pids), {"price": rng.randrange(0, 9000)})
            if step % 50 == 0:
                self.assertEqual(ecdata.store_problems(store), [], f"{step} 回目の操作の後")
        self.assertEqual(ecdata.store_problems(store), [])
        self.assertTrue(all(p["stock"] >= 0 for p in store["products"]))


if __name__ == "__main__":
    unittest.main()
