"""Route B（Sparse and Irregular Computing）：dense_to_csr・csr_matvec・edges_to_csr・bfs_frontier"""

import random
import unittest

import numpy as np

import perfcheck
import perfdata
from tests.common import E2TestCase, student

G6_EDGES = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]


class TestCSR(E2TestCase):
    def test_dense_to_csr(self):
        self.assertEqual(self.call_unchanged(student.dense_to_csr, [[0, 2, 0], [0, 0, 0], [1, 0, 3]]), ([2, 1, 3], [1, 0, 2], [0, 1, 1, 3]))
        self.assertEqual(student.dense_to_csr([[0, 0], [0, 0]]), ([], [], [0, 0, 0]))
        self.assertEqual(student.dense_to_csr([[0.0, -1.5]]), ([-1.5], [1], [0, 1]))
        self.assertEqual(student.dense_to_csr([]), ([], [], [0]))

    def test_dense_to_csr_random(self):
        for density in (0.05, 0.3, 0.9):
            M = perfdata.sparse_dense(9, 7, density, 3)
            data, idx, ptr = student.dense_to_csr(M)
            back = [[0.0] * 7 for _ in range(9)]
            for i in range(9):
                for k in range(ptr[i], ptr[i + 1]):
                    back[i][idx[k]] = data[k]
            self.assertEqual(back, M)
            self.assertEqual(len(data), sum(x != 0 for row in M for x in row))
            for i in range(9):
                self.assertEqual(idx[ptr[i]:ptr[i + 1]], sorted(idx[ptr[i]:ptr[i + 1]]))

    def test_matvec(self):
        self.assertEqual(self.call_unchanged(student.csr_matvec, [2, 1, 3], [1, 0, 2], [0, 1, 1, 3], [1, 2, 3]), [4.0, 0.0, 10.0])
        self.assertEqual(student.csr_matvec([], [], [0, 0], [1.0]), [0.0])
        for bad in (([1.0], [0, 1], [0, 1], [1.0, 1.0]), ([1.0, 2.0], [0, 1], [0, 1], [1.0, 1.0]), ([1.0], [0], [0, 2], [1.0])):
            with self.assertRaises(ValueError):
                student.csr_matvec(*bad)

    def test_matvec_random(self):
        rng = random.Random(1)
        for pattern in ("random", "banded", "skewed"):
            M = perfdata.sparse_dense(15, 11, 0.2, 5, pattern)
            x = [rng.uniform(-1, 1) for _ in range(11)]
            data, idx, ptr = [], [], [0]
            for row in M:
                for j, v in enumerate(row):
                    if v != 0:
                        data.append(v)
                        idx.append(j)
                ptr.append(len(data))
            self.assertClose(student.csr_matvec(data, idx, ptr, x), (np.array(M) @ np.array(x)).tolist())

    def test_matvec_order(self):
        self.assertEqual(student.csr_matvec([1e16, 1.0, -1e16], [0, 1, 2], [0, 3], [1.0, 1.0, 1.0]), [((0.0 + 1e16) + 1.0) + -1e16])


class TestGraphCSR(E2TestCase):
    def test_edges_to_csr(self):
        self.assertEqual(self.call_unchanged(student.edges_to_csr, 4, [(0, 1), (1, 2), (0, 1), (2, 3)]), ([0, 1, 3, 5, 6], [1, 0, 2, 1, 3, 2]))
        self.assertEqual(student.edges_to_csr(3, [(0, 1), (2, 1)], True), ([0, 1, 1, 2], [1, 1]))
        self.assertEqual(student.edges_to_csr(3, [(1, 1), (2, 0)]), ([0, 1, 2, 3], [2, 1, 0]))
        self.assertEqual(student.edges_to_csr(2, []), ([0, 0, 0], []))
        for bad in ([(0, 2)], [(-1, 0)], [(2, 1)]):
            with self.assertRaises(ValueError):
                student.edges_to_csr(2, bad)

    def test_edges_to_csr_random(self):
        rng = random.Random(6)
        for directed in (False, True):
            n = 10
            edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(25)]
            ptr, idx = student.edges_to_csr(n, edges, directed)
            sets = [set() for _ in range(n)]
            for u, v in edges:
                sets[u].add(v)
                if not directed:
                    sets[v].add(u)
            self.assertEqual([idx[ptr[u]:ptr[u + 1]] for u in range(n)], [sorted(s) for s in sets])
            self.assertEqual(len(ptr), n + 1)

    def test_bfs_frontier(self):
        ptr, idx = [0, 2, 4, 6, 9, 10, 10], [1, 2, 0, 3, 0, 3, 1, 2, 4, 3]
        self.assertEqual(self.call_unchanged(student.bfs_frontier, ptr, idx, 0),
                         {"dist": [0, 1, 1, 2, 3, -1], "frontier_sizes": [1, 2, 1, 1], "edges_examined": 10})
        self.assertEqual(student.bfs_frontier([0, 5, 6, 7, 8, 9, 10], [1, 2, 3, 4, 5, 0, 0, 0, 0, 0], 0),
                         {"dist": [0, 1, 1, 1, 1, 1], "frontier_sizes": [1, 5], "edges_examined": 10})
        self.assertEqual(student.bfs_frontier([0, 1, 3, 5, 7, 8], [1, 0, 2, 1, 3, 2, 4, 3], 2),
                         {"dist": [2, 1, 0, 1, 2], "frontier_sizes": [1, 2, 2], "edges_examined": 8})
        self.assertEqual(student.bfs_frontier([0, 0], [], 0), {"dist": [0], "frontier_sizes": [1], "edges_examined": 0})
        for bad in (6, -1):
            with self.assertRaises(ValueError):
                student.bfs_frontier(ptr, idx, bad)

    def test_bfs_frontier_shapes(self):
        for name, (nv, edges) in perfdata.graph_shapes(40, seed=2).items():
            sets = [set() for _ in range(nv)]
            for u, v in edges:
                sets[u].add(v)
                sets[v].add(u)
            adj = [sorted(s) for s in sets]
            ptr = [0]
            for a in adj:
                ptr.append(ptr[-1] + len(a))
            idx = [w for a in adj for w in a]
            r = student.bfs_frontier(ptr, idx, 0)
            dist = perfcheck.reachable_distances(adj, 0)
            self.assertEqual(r["dist"], dist, name)
            levels = [sum(1 for d in dist if d == k) for k in range(max(dist) + 1)]
            self.assertEqual(r["frontier_sizes"], levels, name)
            self.assertEqual(r["edges_examined"], sum(len(adj[v]) for v in range(nv) if dist[v] >= 0), name)


if __name__ == "__main__":
    unittest.main()
