"""Route E・F 共通（ann_forward・lif_step・decode_spikes・snn_step）と Route F（rnn_step・event_driven_synapse・estimate_operation_count）。
未実装の課題はスキップ"""

import copy
import math
import random
import unittest

import robotneuro as rn
from tests.notebook_tasks import student

LP = {"dt": 0.001, "tau": 0.01, "threshold": 1.0, "v_reset": 0.0}
NET1 = {"W_in": [[1.0], [-1.0]], "b": [0.5, 0.5], "tau": 0.002, "dt": 0.001, "threshold": 1.0, "v_reset": 0.0, "K": 3, "adjacency": None}
L2 = [{"W": [[1.0, -1.0], [0.5, 0.5]], "b": [0.0, 0.1], "activation": "relu"}, {"W": [[2.0, -1.0]], "b": [0.5], "activation": "linear"}]


class TestANN(unittest.TestCase):
    def test_values(self):
        self.assertAlmostEqual(student.ann_forward([1.0, 0.5], L2)[0], 0.65)
        self.assertAlmostEqual(student.ann_forward([0.5], [{"W": [[1.0]], "b": [0.0], "activation": "tanh"}])[0], math.tanh(0.5))
        self.assertEqual(student.ann_forward([-1.0], [{"W": [[1.0]], "b": [0.0], "activation": "relu"}]), [0.0])
        self.assertEqual(student.ann_forward([0.0, 0.0], L2), [0.5 + 2 * 0.0 - 0.1])

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.ann_forward([1.0], L2)
        with self.assertRaises(ValueError):
            student.ann_forward([1.0], [{"W": [[1.0]], "b": [0.0], "activation": "sigmoid"}])
        with self.assertRaises(ValueError):
            student.ann_forward([1.0], [{"W": [[1.0]], "b": [0.0, 1.0], "activation": "linear"}])

    def test_no_mutation(self):
        layers = copy.deepcopy(L2)
        student.ann_forward([1.0, 0.5], layers)
        self.assertEqual(layers, L2)


class TestLIF(unittest.TestCase):
    def test_values(self):
        v, s = student.lif_step([0.0, 0.95, 0.5], [1.0, 2.0, -1.0], LP)
        self.assertEqual(s, [0, 1, 0])
        for a, b in zip(v, [0.1, 0.0, 0.35]):
            self.assertAlmostEqual(a, b)
        self.assertEqual(student.lif_step([0.5], [5.5], LP), ([0.0], [1]))
        self.assertEqual(student.lif_step([0.5], [5.5], dict(LP, v_reset=-0.2)), ([-0.2], [1]))

    def test_zero_input_decays(self):
        v, s = student.lif_step([0.5], [0.0], LP)
        self.assertAlmostEqual(v[0], 0.45)
        self.assertEqual(s, [0])

    def test_errors(self):
        with self.assertRaises(ValueError):
            student.lif_step([0.0], [1.0], dict(LP, dt=0.02))
        with self.assertRaises(ValueError):
            student.lif_step([0.0, 0.0], [1.0], LP)


class TestDecodeAndSNN(unittest.TestCase):
    def test_decode(self):
        ro = {"w": [1.0, -1.0, 0.5], "b": 0.1}
        self.assertAlmostEqual(student.decode_spikes([2, 0, 4], 4, ro), 1.1)
        self.assertAlmostEqual(student.decode_spikes([0, 4, 0], 4, ro), -0.9)
        self.assertAlmostEqual(student.decode_spikes([0, 0, 0], 4, ro), 0.1)
        with self.assertRaises(ValueError):
            student.decode_spikes([1, 1, 1], 0, ro)
        with self.assertRaises(ValueError):
            student.decode_spikes([1, 1], 4, ro)

    def test_snn_from_reset(self):
        counts, state, stats = student.snn_step([1.5], NET1, None)
        self.assertEqual(counts, [3, 0])
        self.assertEqual(state["spikes"], [1, 0])
        self.assertAlmostEqual(state["v"][1], -0.875)
        self.assertEqual(stats, {"spikes": 3, "synaptic_events": 0, "internal_steps": 3})

    def test_snn_keeps_state(self):
        counts, state, _ = student.snn_step([0.6], NET1, {"v": [0.6, 0.0], "spikes": [0, 0]})
        self.assertEqual(counts, [1, 0])
        self.assertAlmostEqual(state["v"][1], -0.0875)
        st = {"v": [0.6, 0.0], "spikes": [0, 0]}
        student.snn_step([0.6], NET1, st)
        self.assertEqual(st, {"v": [0.6, 0.0], "spikes": [0, 0]})

    def test_snn_recurrent_uses_previous_spikes(self):
        net = dict(NET1, adjacency=[[(1, 2.0)], []])
        seen = []

        def syn(spikes, n):
            seen.append(list(spikes))
            return [0.0, 4.0 * spikes[0]], 1
        counts, _, stats = student.snn_step([1.5], net, None, syn)
        self.assertEqual((counts, stats["synaptic_events"]), ([3, 2], 3))
        self.assertEqual(seen, [[0, 0], [1, 0], [1, 1]])
        with self.assertRaises(ValueError):
            student.snn_step([1.5], net, None)

    def test_snn_reproducible_and_dense_equals_event_teacher(self):
        net = rn.init_snn(2, 16, seed=4, density=0.3, bias=3.0)
        a = student.snn_step([0.2, -0.1], net, None, rn.dense_synapse)
        b = student.snn_step([0.2, -0.1], net, None, rn.dense_synapse)
        self.assertEqual(a[0], b[0])
        self.assertEqual(a[2]["synaptic_events"], net["K"] * 16 * 16)

    def test_rate_bounded(self):
        net = rn.init_snn(2, 8, seed=2, bias=50.0)
        counts, _, _ = student.snn_step([1.0, 1.0], net, None)
        self.assertTrue(all(0 <= c <= net["K"] for c in counts))


class TestRouteF(unittest.TestCase):
    RP = {"W_x": [[1.0], [0.0]], "W_h": [[0.0, 0.5], [1.0, 0.0]], "b": [0.0, 0.2]}

    def test_rnn(self):
        h = student.rnn_step([0.5], [0.2, -0.4], self.RP)
        self.assertAlmostEqual(h[0], math.tanh(0.3))
        self.assertAlmostEqual(h[1], math.tanh(0.4))
        h0 = [0.2, -0.4]
        student.rnn_step([0.5], h0, self.RP)
        self.assertEqual(h0, [0.2, -0.4])
        with self.assertRaises(ValueError):
            student.rnn_step([0.5], [0.2], self.RP)

    def test_event_driven_basic(self):
        net = {"adjacency": [[(1, 0.5), (2, -1.0)], [(0, 3.0)], [(1, 0.25)]]}
        cur, ev = student.event_driven_synapse([1, 0, 1], net)
        self.assertEqual(ev, 3)
        for a, b in zip(cur, [0.0, 0.75, -1.0]):
            self.assertAlmostEqual(a, b)
        self.assertEqual(student.event_driven_synapse([0, 0, 0], net), ([0.0, 0.0, 0.0], 0))

    def test_event_driven_matches_dense_random(self):
        rng = random.Random(0)
        for seed in range(5):
            net = rn.init_snn(2, 30, seed=seed, density=rng.choice([0.05, 0.3, 1.0]))
            spikes = [rng.randint(0, 1) for _ in range(30)]
            cur, ev = student.event_driven_synapse(spikes, net)
            dense, _ = rn.dense_synapse(spikes, net)
            for a, b in zip(cur, dense):
                self.assertAlmostEqual(a, b)
            self.assertEqual(ev, sum(len(net["adjacency"][i]) for i, s in enumerate(spikes) if s))

    def test_operation_counts(self):
        f = student.estimate_operation_count
        self.assertEqual(f("pid", {}), {"mac": 3, "neuron_updates": 0})
        self.assertEqual(f("lqr", {"n_state": 2, "n_input": 1}), {"mac": 2, "neuron_updates": 0})
        self.assertEqual(f("ann", {"layers": [2, 32, 1]}), {"mac": 96, "neuron_updates": 0})
        self.assertEqual(f("ann", {"layers": [3, 4, 5, 2]}), {"mac": 42, "neuron_updates": 0})
        self.assertEqual(f("rnn", {"n_in": 2, "n_hidden": 8, "n_out": 1}), {"mac": 88, "neuron_updates": 0})
        self.assertEqual(f("snn_dense", {"n_in": 2, "n_neurons": 10, "n_out": 1, "K": 5, "recurrent": True}), {"mac": 530, "neuron_updates": 50})
        self.assertEqual(f("snn_dense", {"n_in": 2, "n_neurons": 10, "n_out": 1, "K": 5, "recurrent": False}), {"mac": 30, "neuron_updates": 50})
        self.assertEqual(f("snn_event", {"n_in": 2, "n_neurons": 10, "n_out": 1, "K": 5, "synaptic_events": 37}), {"mac": 67, "neuron_updates": 50})
        with self.assertRaises(ValueError):
            f("transformer", {})

    def test_measured_events_consistent_with_count(self):
        net = rn.init_snn(2, 20, seed=7, density=0.2, bias=3.0)
        _, _, st = student.snn_step([0.1, 0.1], net, None, student.event_driven_synapse)
        ops = student.estimate_operation_count("snn_event", {"n_in": 2, "n_neurons": 20, "n_out": 1, "K": net["K"],
                                                             "synaptic_events": st["synaptic_events"]})
        self.assertEqual(ops["mac"], 20 * 2 + st["synaptic_events"] + 20)


class TestTeacherNeuro(unittest.TestCase):
    def test_ridge_fit_exact(self):
        X = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, 1.0]]
        y = [2 * a - 3 * b + 0.5 for a, b in X]
        w, b = rn.ridge_fit(X, y, lam=0.0)
        self.assertAlmostEqual(w[0], 2.0)
        self.assertAlmostEqual(w[1], -3.0)
        self.assertAlmostEqual(b, 0.5)

    def test_init_reproducible_and_limits(self):
        self.assertEqual(rn.init_snn(2, 8, seed=1), rn.init_snn(2, 8, seed=1))
        with self.assertRaises(ValueError):
            rn.init_snn(2, 1000)
        adj = rn.make_adjacency(20, 0.0, seed=0)
        self.assertEqual(sum(len(a) for a in adj), 0)

    def test_imitation_split(self):
        tr, ev = rn.load_imitation("train"), rn.load_imitation("eval")
        self.assertNotEqual(tr["seed"], ev["seed"])
        self.assertFalse(set(map(tuple, tr["x"])) & set(map(tuple, ev["x"])))
        self.assertEqual(len(ev["extrapolation"]), len(ev["x"]))


if __name__ == "__main__":
    unittest.main()
