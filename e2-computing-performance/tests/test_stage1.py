"""Stage 1（全員必須）：スタック・キュー・探索・グラフ・BFS・DFS・6 つのソート"""

import bisect
import collections
import random
import unittest

import perfcheck
import perfdata
from tests.common import E2TestCase, inversions, student

G6 = [[1, 2], [0, 3], [0, 3], [1, 2, 4], [3], []]


class TestArrayStack(E2TestCase):
    def test_hand_example(self):
        s = student.ArrayStack(2)
        for x in (1, 2, 3):
            s.push(x)
        self.assertEqual((len(s), s.capacity, s.resizes, s.copied, s.peek()), (3, 4, 1, 2, 3))
        self.assertEqual(s._data, [1, 2, 3, None])
        self.assertEqual([s.pop(), s.pop(), s.pop()], [3, 2, 1])
        self.assertTrue(s.is_empty())
        self.assertEqual(s.max_size, 3)
        self.assertEqual(s._data, [None, None, None, None], "pop した場所は None に戻す")
        self.assertEqual(s.capacity, 4, "pop で配列を小さくしない")

    def test_empty_errors(self):
        s = student.ArrayStack(1)
        self.assertTrue(s.is_empty())
        with self.assertRaises(IndexError):
            s.pop()
        with self.assertRaises(IndexError):
            s.peek()
        self.assertEqual((len(s), s.max_size), (0, 0))

    def test_amortized_growth(self):
        s = student.ArrayStack(1)
        for i in range(100):
            s.push(i)
        self.assertEqual((s.resizes, s.copied, s.capacity, len(s), s.max_size), (7, 127, 128, 100, 100))
        s2 = student.ArrayStack(4)
        for i in range(4):
            s2.push(i)
        self.assertEqual((s2.resizes, s2.copied, s2.capacity), (0, 0, 4), "満杯になるまでは作り直さない")

    def test_peek_and_is_empty_do_not_change(self):
        s = student.ArrayStack(3)
        s.push("a")
        s.push("b")
        self.assertEqual(s.peek(), "b")
        self.assertEqual(s.peek(), "b")
        self.assertFalse(s.is_empty())
        self.assertEqual(len(s), 2)
        self.assertEqual(s._data, ["a", "b", None])

    def test_random_operations_match_list_model(self):
        rng = random.Random(11)
        s = student.ArrayStack(1)
        model, peak = [], 0
        for _ in range(600):
            if model and rng.random() < 0.45:
                self.assertEqual(s.pop(), model.pop())
            else:
                x = rng.randrange(1000)
                s.push(x)
                model.append(x)
            peak = max(peak, len(model))
            self.assertEqual(len(s), len(model))
            self.assertEqual(s.is_empty(), not model)
            if model:
                self.assertEqual(s.peek(), model[-1])
            self.assertEqual(s._data[:len(model)], model)
            self.assertTrue(all(v is None for v in s._data[len(model):]))
        self.assertEqual(s.max_size, peak)


class TestRingQueue(E2TestCase):
    def test_wrap_around_fixed(self):
        q = student.RingQueue(3, growable=False)
        for x in (1, 2, 3):
            q.enqueue(x)
        self.assertEqual(q.dequeue(), 1)
        self.assertEqual((q._data, q._head, len(q)), ([None, 2, 3], 1, 2))
        q.enqueue(4)
        self.assertEqual((q._data, q._head, len(q)), ([4, 2, 3], 1, 3))
        self.assertEqual(q.peek(), 2)
        self.assertEqual([q.dequeue() for _ in range(3)], [2, 3, 4])
        self.assertTrue(q.is_empty())
        self.assertEqual(q._head, 1)
        self.assertEqual(q._data, [None, None, None])
        self.assertEqual((q.resizes, q.copied, q.max_size), (0, 0, 3))

    def test_overflow_keeps_state(self):
        q = student.RingQueue(2, growable=False)
        q.enqueue("a")
        q.enqueue("b")
        with self.assertRaises(OverflowError):
            q.enqueue("c")
        self.assertEqual((q._data, q._head, len(q), q.capacity), (["a", "b"], 0, 2, 2))

    def test_empty_errors(self):
        q = student.RingQueue(2)
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.peek()
        self.assertTrue(q.is_empty())

    def test_growth_after_wrap(self):
        q = student.RingQueue(2)
        q.enqueue("a")
        q.enqueue("b")
        q.dequeue()
        q.enqueue("c")
        self.assertEqual((q._data, q._head), (["c", "b"], 1))
        q.enqueue("d")
        self.assertEqual((q._data, q._head, q.resizes, q.copied, len(q)), (["b", "c", "d", None], 0, 1, 2, 3))
        self.assertEqual([q.dequeue() for _ in range(3)], ["b", "c", "d"])
        self.assertEqual(q.max_size, 3)

    def test_growth_middle_head(self):
        q = student.RingQueue(3)
        for x in range(3):
            q.enqueue(x)
        q.dequeue()
        q.dequeue()
        for x in (3, 4, 5):
            q.enqueue(x)
        self.assertEqual((q._data, q._head, len(q), q.resizes, q.copied, q.max_size), ([2, 3, 4, 5, None, None], 0, 4, 1, 3, 4))

    def test_random_operations_match_deque(self):
        rng = random.Random(5)
        q = student.RingQueue(1)
        model, peak = collections.deque(), 0
        for _ in range(800):
            if model and rng.random() < 0.48:
                self.assertEqual(q.dequeue(), model.popleft())
            else:
                x = rng.randrange(1000)
                q.enqueue(x)
                model.append(x)
            peak = max(peak, len(model))
            self.assertEqual(len(q), len(model))
            if model:
                self.assertEqual(q.peek(), model[0])
            cap = q.capacity
            self.assertEqual([q._data[(q._head + i) % cap] for i in range(len(model))], list(model))
            self.assertEqual(sum(v is not None for v in q._data), len(model), "取り出した場所は None にする")
        self.assertEqual(q.max_size, peak)


class TestSearch(E2TestCase):
    def test_linear_hand(self):
        self.assertEqual(self.call_unchanged(student.linear_search, [5, 3, 7, 3], 3), (1, 2))
        self.assertEqual(student.linear_search([5, 3, 7, 3], 5), (0, 1))
        self.assertEqual(student.linear_search([5, 3, 7, 3], 9), (-1, 4))
        self.assertEqual(student.linear_search([], 1), (-1, 0))

    def test_linear_random(self):
        rng = random.Random(3)
        for _ in range(60):
            a = [rng.randrange(20) for _ in range(rng.randrange(0, 30))]
            key = rng.randrange(25)
            idx = a.index(key) if key in a else -1
            self.assertEqual(student.linear_search(a, key), (idx, idx + 1 if idx >= 0 else len(a)))

    def test_binary_hand(self):
        A = [1, 3, 3, 3, 5, 8]
        self.assertEqual(self.call_unchanged(student.binary_search, A, 3), (1, 4))
        cases = {1: (0, 4), 5: (4, 4), 8: (5, 4), 2: (-1, 4), 6: (-1, 4), 4: (-1, 4), 9: (-1, 2), 0: (-1, 4)}
        for key, expected in cases.items():
            self.assertEqual(student.binary_search(A, key), expected, f"key={key}")
        self.assertEqual(student.binary_search([], 1), (-1, 0))
        self.assertEqual(student.binary_search([2] * 7, 2), (0, 4))
        self.assertEqual(student.binary_search([1, 2, 2, 2, 2, 2, 2, 9], 2), (1, 5))

    def test_binary_counts_100(self):
        a = perfdata.sorted_unique(100, 9)
        got = [student.binary_search(a, k) for k in (a[0], a[37], a[-1], a[-1] + 1, a[0] - 1)]
        self.assertEqual(got, [(0, 8), (37, 8), (99, 8), (-1, 6), (-1, 8)])

    def test_binary_random_vs_bisect(self):
        rng = random.Random(4)
        for _ in range(80):
            a = sorted(rng.randrange(15) for _ in range(rng.randrange(0, 40)))
            key = rng.randrange(-1, 17)
            pos = bisect.bisect_left(a, key)
            idx, cmp_ = student.binary_search(a, key)
            self.assertEqual(idx, pos if pos < len(a) and a[pos] == key else -1)
            self.assertLessEqual(cmp_, len(a).bit_length() + 1)


class TestGraph(E2TestCase):
    def test_build_graph(self):
        adj, M = self.call_unchanged(student.build_graph, 4, [(0, 1), (1, 2), (0, 1), (3, 3)])
        self.assertEqual(adj, [[1], [0, 2], [1], [3]])
        self.assertEqual(M, [[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
        self.assertEqual(student.build_graph(3, [(0, 1), (2, 1)], True), ([[1], [], [1]], [[0, 1, 0], [0, 0, 0], [0, 1, 0]]))
        self.assertEqual(student.build_graph(3, [(2, 0), (1, 0)]), ([[1, 2], [0], [0]], [[0, 1, 1], [1, 0, 0], [1, 0, 0]]))
        self.assertEqual(student.build_graph(2, []), ([[], []], [[0, 0], [0, 0]]))
        for bad in ([(0, 3)], [(-1, 0)], [(3, 0)]):
            with self.assertRaises(ValueError):
                student.build_graph(3, bad)

    def test_build_graph_random_vs_sets(self):
        rng = random.Random(8)
        for directed in (False, True):
            n = 12
            edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(30)]
            adj, M = student.build_graph(n, edges, directed)
            sets = [set() for _ in range(n)]
            for u, v in edges:
                sets[u].add(v)
                if not directed:
                    sets[v].add(u)
            self.assertEqual(adj, [sorted(s) for s in sets])
            self.assertEqual(M, [[1 if j in sets[i] else 0 for j in range(n)] for i in range(n)])

    def test_bfs_hand(self):
        r = self.call_unchanged(student.bfs, G6, 0)
        self.assertEqual(r, {"order": [0, 1, 2, 3, 4], "dist": [0, 1, 1, 2, 3, -1], "max_queue": 2, "enqueues": 5})
        self.assertEqual(student.bfs([[1, 2, 3, 4], [0], [0], [0], [0]], 0)["max_queue"], 4)
        self.assertEqual(student.bfs([[]], 0), {"order": [0], "dist": [0], "max_queue": 1, "enqueues": 1})
        with self.assertRaises(ValueError):
            student.bfs(G6, 6)
        with self.assertRaises(ValueError):
            student.bfs(G6, -1)

    def test_bfs_shapes(self):
        shapes = perfdata.graph_shapes(30, seed=5)
        expected = {"path": (1, 30), "star": (29, 30), "tree": (15, 30), "grid": (5, 25), "random": (19, 30)}
        for name, (nv, edges) in shapes.items():
            adj, _ = student.build_graph(nv, edges)
            r = student.bfs(adj, 0)
            self.assertEqual((r["max_queue"], r["enqueues"]), expected[name], name)
            self.assertEqual(r["dist"], perfcheck.reachable_distances(adj, 0), name)
            self.assertTrue(perfcheck.is_valid_traversal(adj, 0, r["order"]), name)
            self.assertEqual([r["dist"][v] for v in r["order"]], sorted(r["dist"][v] for v in r["order"]), "BFS は距離の順に訪問する")
        adj, _ = student.build_graph(*shapes["grid"])
        self.assertEqual(student.bfs(adj, 0)["order"], [0, 1, 5, 2, 6, 10, 3, 7, 11, 15, 4, 8, 12, 16, 20, 9, 13, 17, 21, 14, 18, 22, 19, 23, 24])

    def test_dfs_hand(self):
        self.assertEqual(self.call_unchanged(student.dfs, G6, 0), {"order": [0, 1, 3, 2, 4], "max_stack": 3, "pushes": 6})
        self.assertEqual(student.dfs([[]], 0), {"order": [0], "max_stack": 1, "pushes": 1})
        with self.assertRaises(ValueError):
            student.dfs(G6, 6)
        with self.assertRaises(ValueError):
            student.dfs(G6, -1)

    def test_dfs_shapes(self):
        shapes = perfdata.graph_shapes(30, seed=5)
        expected = {"path": (1, 30), "star": (29, 30), "tree": (5, 30), "grid": (17, 41), "random": (64, 91)}
        orders = {"tree": [0, 1, 3, 7, 15, 16, 8, 17, 18, 4, 9, 19, 20, 10, 21, 22, 2, 5, 11, 23, 24, 12, 25, 26, 6, 13, 27, 28, 14, 29],
                  "grid": [0, 1, 2, 3, 4, 9, 8, 7, 6, 5, 10, 11, 12, 13, 14, 19, 18, 17, 16, 15, 20, 21, 22, 23, 24],
                  "random": [0, 6, 2, 10, 5, 8, 1, 12, 7, 18, 3, 11, 9, 21, 20, 14, 19, 4, 13, 23, 24, 26, 29, 17, 25, 22, 15, 27, 28, 16]}
        for name, (nv, edges) in shapes.items():
            adj, _ = student.build_graph(nv, edges)
            r = student.dfs(adj, 0)
            self.assertEqual((r["max_stack"], r["pushes"]), expected[name], name)
            self.assertTrue(perfcheck.is_valid_traversal(adj, 0, r["order"]), name)
            if name in orders:
                self.assertEqual(r["order"], orders[name], name)

    def test_dfs_deep_path(self):
        n = 3000
        adj = [[1]] + [[i - 1, i + 1] for i in range(1, n - 1)] + [[n - 2]]
        r = student.dfs(adj, 0)
        self.assertEqual((r["order"], r["max_stack"], r["pushes"]), (list(range(n)), 1, n))


SORT_NAMES = ["bubble_sort", "selection_sort", "insertion_sort", "merge_sort", "quick_sort", "heap_sort"]
HAND = {
    "bubble_sort": {"comparisons": 3, "swaps": 2, "passes": 2},
    "selection_sort": {"comparisons": 3, "swaps": 2},
    "insertion_sort": {"comparisons": 3, "shifts": 2},
    "merge_sort": {"comparisons": 3, "writes": 5, "max_depth": 3, "aux_cells": 3},
    "quick_sort": {"comparisons": 3, "swaps": 4, "max_depth": 1},
    "heap_sort": {"comparisons": 3, "swaps": 2, "build_comparisons": 2},
}
# 仕様の手順で数えた回数（教材の作成時に [3, 1, 2]・[2, 1] の手計算と照合した数え方で求めた値）
FIXTURES = {
    "r20s0": (lambda: perfdata.random_ints(20, 0), {
        "bubble_sort": {"comparisons": 190, "swaps": 112, "passes": 19}, "selection_sort": {"comparisons": 190, "swaps": 18},
        "insertion_sort": {"comparisons": 130, "shifts": 112}, "merge_sort": {"comparisons": 67, "writes": 88, "max_depth": 6, "aux_cells": 20},
        "quick_sort": {"comparisons": 66, "swaps": 39, "max_depth": 3}, "heap_sort": {"comparisons": 116, "swaps": 71, "build_comparisons": 31}}),
    "r50s1": (lambda: perfdata.random_ints(50, 1), {
        "bubble_sort": {"comparisons": 1204, "swaps": 608, "passes": 43}, "selection_sort": {"comparisons": 1225, "swaps": 44},
        "insertion_sort": {"comparisons": 654, "shifts": 608}, "merge_sort": {"comparisons": 217, "writes": 286, "max_depth": 7, "aux_cells": 50},
        "quick_sort": {"comparisons": 264, "swaps": 166, "max_depth": 3}, "heap_sort": {"comparisons": 405, "swaps": 235, "build_comparisons": 81}}),
    "dup30": (lambda: perfdata.many_duplicates(30, 2), {
        "bubble_sort": {"comparisons": 399, "swaps": 135, "passes": 21}, "selection_sort": {"comparisons": 435, "swaps": 19},
        "insertion_sort": {"comparisons": 164, "shifts": 135}, "merge_sort": {"comparisons": 103, "writes": 148, "max_depth": 6, "aux_cells": 30},
        "quick_sort": {"comparisons": 138, "swaps": 74, "max_depth": 3}, "heap_sort": {"comparisons": 202, "swaps": 112, "build_comparisons": 51}}),
    "rev15": (lambda: perfdata.reverse_sorted(15, 3), {
        "bubble_sort": {"comparisons": 105, "swaps": 104, "passes": 14}, "selection_sort": {"comparisons": 105, "swaps": 7},
        "insertion_sort": {"comparisons": 105, "shifts": 104}, "merge_sort": {"comparisons": 31, "writes": 59, "max_depth": 5, "aux_cells": 15},
        "quick_sort": {"comparisons": 36, "swaps": 30, "max_depth": 3}, "heap_sort": {"comparisons": 66, "swaps": 39, "build_comparisons": 14}}),
    "srt10": (lambda: sorted(perfdata.random_ints(10, 4)), {
        "bubble_sort": {"comparisons": 9, "swaps": 0, "passes": 1}, "selection_sort": {"comparisons": 45, "swaps": 0},
        "insertion_sort": {"comparisons": 9, "shifts": 0}, "merge_sort": {"comparisons": 15, "writes": 34, "max_depth": 5, "aux_cells": 10},
        "quick_sort": {"comparisons": 19, "swaps": 12, "max_depth": 2}, "heap_sort": {"comparisons": 41, "swaps": 30, "build_comparisons": 14}}),
    "n2": (lambda: [2, 1], {
        "bubble_sort": {"comparisons": 1, "swaps": 1, "passes": 1}, "selection_sort": {"comparisons": 1, "swaps": 1},
        "insertion_sort": {"comparisons": 1, "shifts": 1}, "merge_sort": {"comparisons": 1, "writes": 2, "max_depth": 2, "aux_cells": 2},
        "quick_sort": {"comparisons": 1, "swaps": 1, "max_depth": 1}, "heap_sort": {"comparisons": 1, "swaps": 1, "build_comparisons": 1}}),
}
EMPTY = {"bubble_sort": {"comparisons": 0, "swaps": 0, "passes": 0}, "selection_sort": {"comparisons": 0, "swaps": 0},
         "insertion_sort": {"comparisons": 0, "shifts": 0}, "merge_sort": {"comparisons": 0, "writes": 0, "max_depth": 1, "aux_cells": 0},
         "quick_sort": {"comparisons": 0, "swaps": 0, "max_depth": 0}, "heap_sort": {"comparisons": 0, "swaps": 0, "build_comparisons": 0}}


class _WriteCountingList(list):
    """テスト専用：a[index] = value（__setitem__）の呼び出しの回数を数える list。

    数えるのは Python のレベルの**論理的な書き込みの回数**で、CPU の物理的なメモリアクセス・キャッシュミス・実行時間ではない。
    """

    def __init__(self, data):
        super().__init__(data)
        self.writes = 0

    def __setitem__(self, index, value):
        self.writes += 1
        super().__setitem__(index, value)


class TestSorts(E2TestCase):
    def run_sort(self, name, data):
        a = list(data)
        stats = getattr(student, name)(a)
        return a, stats

    def test_hand_counts(self):
        for name in SORT_NAMES:
            with self.subTest(name):
                self.assertEqual(self.run_sort(name, [3, 1, 2]), ([1, 2, 3], HAND[name]))

    def test_fixture_counts(self):
        for name in SORT_NAMES:
            for key, (make, expected) in FIXTURES.items():
                with self.subTest(name=name, data=key):
                    data = make()
                    a, stats = self.run_sort(name, data)
                    self.assertEqual(a, sorted(data))
                    self.assertEqual(stats, expected[name])

    def test_insertion_shift_writes(self):
        """insertion_sort は仕様の「ずらし」で挿入する：大きい要素を a[j] = a[j−1] で 1 回ずつ書いてずらし、最後に a[j] = tmp を 1 回書く。

        したがって配列への書き込みは、多くても shifts + (n − 1) 回（最後の書き込みを省く正しい書き方は、もっと少なくてもよい）。
        隣どうしの交換（a[j], a[j−1] = a[j−1], a[j]）で挿入すると、並べた結果・比較・移動の回数は同じでも、
        1 回の移動に 2 回書くので、この上限を超える。最終結果だけを見るテストでは、この 2 つの方式は区別できない。
        """
        for data in ([5, 4, 3, 2, 1, 0], [2, 9, 1, 8, 0, 7, 3, 3, 6], list(range(12, 0, -1)), [1, 2, 3]):
            with self.subTest(data=data):
                a = _WriteCountingList(data)
                stats = student.insertion_sort(a)
                self.assertEqual(list(a), sorted(data))
                self.assertEqual(stats["shifts"], inversions(data))
                limit = stats["shifts"] + len(data) - 1
                self.assertLessEqual(
                    a.writes, limit,
                    f"配列への書き込みが {a.writes} 回で、仕様の「ずらし」の上限 {limit} 回（shifts + n − 1）を超えています。"
                    "隣どうしの交換ではなく、a[j] = a[j − 1] でずらし、最後に a[j] = tmp を書いてください")

    def test_empty_and_single(self):
        for name in SORT_NAMES:
            with self.subTest(name):
                self.assertEqual(self.run_sort(name, []), ([], EMPTY[name]))
                a, stats = self.run_sort(name, [5])
                self.assertEqual(a, [5])
                self.assertEqual(stats, dict(EMPTY[name], aux_cells=1) if name == "merge_sort" else EMPTY[name])

    def test_random_inputs_sorted(self):
        rng = random.Random(21)
        for name in SORT_NAMES:
            for trial in range(25):
                data = [rng.randrange(-30, 30) for _ in range(rng.randrange(0, 45))]
                with self.subTest(name=name, trial=trial):
                    a, stats = self.run_sort(name, data)
                    self.assertTrue(perfcheck.is_sorted_permutation(data, a))
                    n = len(data)
                    if name in ("bubble_sort", "insertion_sort"):
                        self.assertEqual(stats["swaps" if name == "bubble_sort" else "shifts"], inversions(data), "交換・ずらしの回数は転倒数と等しい")
                    if name == "selection_sort":
                        self.assertEqual(stats["comparisons"], n * (n - 1) // 2)
                    if name == "insertion_sort":
                        self.assertLessEqual(stats["comparisons"], inversions(data) + max(n - 1, 0))
                    if name == "merge_sort" and n:
                        self.assertEqual(stats["aux_cells"], n)
                        self.assertEqual(stats["max_depth"], (n - 1).bit_length() + 1)
                    if name == "quick_sort" and n > 1:
                        self.assertLessEqual(stats["max_depth"], n.bit_length())

    def test_sort_kinds(self):
        for name in SORT_NAMES:
            for kind, data in perfdata.sort_inputs(64, seed=7).items():
                with self.subTest(name=name, kind=kind):
                    a, _ = self.run_sort(name, data)
                    self.assertEqual(a, sorted(data))

    def test_stability(self):
        for name in ("bubble_sort", "insertion_sort", "merge_sort"):
            with self.subTest(name):
                recs = perfdata.keyed_records(80, seed=3, keys=5)
                a, _ = self.run_sort(name, recs)
                self.assertEqual([(x.key, x.tag) for x in a], sorted((x.key, x.tag) for x in recs))

    def test_quick_depth_bound_on_sorted(self):
        a, stats = self.run_sort("quick_sort", list(range(500)))
        self.assertEqual(a, list(range(500)))
        self.assertLessEqual(stats["max_depth"], 9)


if __name__ == "__main__":
    unittest.main()
