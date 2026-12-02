"""Route B（疎な表現とイベント駆動）の 4 課題のテスト。期待値は手計算と NumPy（独立した計算）"""

import random

from tests.common import E3TestCase, student

W4 = [[0.0, 0.5, 0.0, -0.3], [0.0, 0.0, 1.0, 0.0], [0.2, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 0.0]]
ADJ4 = [[(1, 0.5), (3, -0.3)], [(2, 1.0)], [(0, 0.2)], []]


def _adj(result):
    return [[tuple(e) for e in row] for row in result]


class TestAdjacency(E3TestCase):
    def test_tiny(self):
        self.assertEqual(_adj(self.call_unchanged(student.matrix_to_adjacency_list, W4)), ADJ4)

    def test_negative_kept_zero_dropped(self):
        self.assertEqual(_adj(student.matrix_to_adjacency_list([[0.0, -1.0], [0.0, 0.0]])), [[(1, -1.0)], []])

    def test_random_against_nonzero_scan(self):
        import snndata
        W = snndata.random_network(15, 0.3, seed=1)
        adj = _adj(student.matrix_to_adjacency_list(W))
        self.assertEqual(len(adj), 15)
        for src in range(15):
            self.assertEqual(adj[src], [(d, W[src][d]) for d in range(15) if W[src][d] != 0])

    def test_not_square(self):
        with self.assertRaises(ValueError):
            student.matrix_to_adjacency_list([[0.0, 1.0]])


class TestPropagate(E3TestCase):
    def test_dense_tiny(self):
        inputs, reads = self.call_unchanged(student.propagate_dense, W4, [1, 0, 1, 0])
        self.assertClose(inputs, [0.2, 0.5, 0.0, -0.3])
        self.assertEqual(reads, 16)

    def test_direction_src_to_dst(self):
        # 0 → 1 だけの結合：0 が発火すると 1 に入る（逆向きではない）
        inputs, _ = student.propagate_dense([[0.0, 2.0], [0.0, 0.0]], [1, 0])
        self.assertClose(inputs, [0.0, 2.0])
        inputs, _ = student.propagate_dense([[0.0, 2.0], [0.0, 0.0]], [0, 1])
        self.assertClose(inputs, [0.0, 0.0])

    def test_dense_errors(self):
        with self.assertRaises(ValueError):
            student.propagate_dense(W4, [1, 0])

    def test_sparse_tiny(self):
        inputs, n = self.call_unchanged(student.propagate_sparse_events, ADJ4, [0, 2], 4)
        self.assertClose(inputs, [0.2, 0.5, 0.0, -0.3])
        self.assertEqual(n, 3)
        inputs, n = student.propagate_sparse_events(ADJ4, [], 4)
        self.assertClose(inputs, [0.0] * 4)
        self.assertEqual(n, 0)
        inputs, n = student.propagate_sparse_events(ADJ4, [3], 4)
        self.assertEqual(n, 0)

    def test_sparse_errors(self):
        for ids in ([0, 0], [4], [-1]):
            with self.assertRaises(ValueError, msg=ids):
                student.propagate_sparse_events(ADJ4, ids, 4)

    def test_random_equivalence_with_numpy(self):
        import numpy as np
        import snndata
        rng = random.Random(2)
        for density, rate in ((0.05, 0.1), (0.3, 0.5), (0.8, 0.9)):
            W = snndata.random_network(25, density, seed=int(density * 100))
            spikes = [1 if rng.random() < rate else 0 for _ in range(25)]
            want = (np.array(spikes, dtype=float) @ np.array(W)).tolist()
            d_in, reads = student.propagate_dense(W, spikes)
            self.assertClose(d_in, want, 1e-9, 1e-12)
            self.assertEqual(reads, 625)
            adj = student.matrix_to_adjacency_list(W)
            ids = [i for i, s in enumerate(spikes) if s]
            s_in, n = student.propagate_sparse_events(adj, ids, 25)
            self.assertClose(s_in, want, 1e-9, 1e-12)
            self.assertEqual(n, sum(1 for i in ids for w in W[i] if w != 0))


class TestCountOperations(E3TestCase):
    def test_hand_example(self):
        r = self.call_unchanged(student.count_synaptic_operations, ADJ4, [(0, 0), (0, 2), (1, 1), (3, 3)], 4)
        self.assertEqual(r, {"dense": 64, "all_edges": 16, "event_driven": 4, "n_events": 4})

    def test_repeated_firing_counts_each_time(self):
        r = student.count_synaptic_operations(ADJ4, [(0, 0), (1, 0), (2, 0)], 3)
        self.assertEqual((r["event_driven"], r["n_events"], r["dense"], r["all_edges"]), (6, 3, 48, 12))

    def test_edges_differ_from_neurons(self):
        adj = [[(1, 0.5), (2, 0.1), (3, -0.3)], [(2, 1.0)], [(0, 0.2)], []]      # N=4, E=5
        r = student.count_synaptic_operations(adj, [(0, 0), (1, 2)], 2)
        self.assertEqual(r, {"dense": 32, "all_edges": 10, "event_driven": 4, "n_events": 2})

    def test_no_events(self):
        self.assertEqual(student.count_synaptic_operations(ADJ4, [], 5)["event_driven"], 0)

    def test_errors(self):
        for ev in ([(4, 0)], [(-1, 0)], [(0, 4)]):
            with self.assertRaises(ValueError, msg=ev):
                student.count_synaptic_operations(ADJ4, ev, 4)
