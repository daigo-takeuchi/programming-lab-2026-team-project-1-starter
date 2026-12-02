"""教員提供コード（snndata・snnmodels・snncheck・snnviz・snnbench・snnenv）のテスト。学生の課題がなくても実行できる。

ここで使う「おもちゃの関数」（漏れのない積分・NumPy の行列積など）は、課題の完成したコードではありません。
"""

import io
import math
import random
import unittest
from contextlib import redirect_stdout

import snnbench
import snncheck
import snndata
import snnenv
import snnmodels
import snnviz


def toy_integrator(v, current, p):
    """漏れのない積分（LIF ではない）：v + I ≥ v_th で発火して v_reset"""
    v = v + current
    return (p["v_reset"], True) if v >= p["v_th"] else (v, False)


def toy_propagate(W, spikes):
    import numpy as np
    return (np.array(spikes, dtype=float) @ np.array(W, dtype=float)).tolist(), len(W) * len(W)


class TestData(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(snndata.random_events(10, 20, 0.1, seed=3), snndata.random_events(10, 20, 0.1, seed=3))
        self.assertEqual(snndata.make_luts(6, 3, 3, 4, seed=1), snndata.make_luts(6, 3, 3, 4, seed=1))
        self.assertEqual(snndata.latency_dataset(seed=2), snndata.latency_dataset(seed=2))
        self.assertEqual(snndata.reservoir_parameters(10, seed=4), snndata.reservoir_parameters(10, seed=4))

    def test_currents(self):
        self.assertEqual(snndata.constant_current(3, 0.5), [0.5, 0.5, 0.5])
        self.assertEqual(snndata.pulse_current(6, 2, 2, 1.0), [0.0, 0.0, 1.0, 1.0, 0.0, 0.0])
        a, b = snndata.history_pair()
        self.assertEqual(a[20], b[20])
        self.assertEqual(sum(a[:20]), 0.0)
        self.assertGreater(sum(b[:20]), 0.0)
        self.assertEqual(a[21:], b[21:])

    def test_random_events(self):
        ev = snndata.random_events(8, 30, 0.2, seed=1)
        self.assertEqual(ev, sorted(set(ev)))
        self.assertTrue(all(0 <= t < 30 and 0 <= n < 8 for t, n in ev))

    def test_same_count_patterns(self):
        pats = snndata.same_count_patterns()
        counts = {name: sorted(n for _, n in ev) for name, ev in pats.items()}
        self.assertEqual(len(set(map(tuple, counts.values()))), 1)
        orders = {name: tuple(n for _, n in sorted(ev)) for name, ev in pats.items()}
        self.assertEqual(len(set(orders.values())), len(pats))

    def test_latencies(self):
        x = snndata.permutation_latencies(6, seed=1)
        self.assertEqual(sorted(x), [0.0, 1.0, 2.0, 3.0, 4.0, 5.0])
        orig = list(x)
        noisy = snndata.jitter(x, 0.3, 4, seed=2)
        self.assertEqual(x, orig)
        self.assertEqual(len(noisy), 4)
        with self.assertRaises(ValueError):
            snndata.jitter(x, -1.0, 1)
        d = snndata.latency_dataset(n_neurons=5, n_classes=3, n_per_class=4, seed=1)
        self.assertEqual(len(d["x"]), 12)
        self.assertEqual(sorted(d["y"]), [0] * 4 + [1] * 4 + [2] * 4)

    def test_luts(self):
        lut = snndata.make_lut(5, 3, 2, seed=1)
        self.assertEqual(len(lut["table"]), 8)
        self.assertTrue(all(len(r) == 2 for r in lut["table"]))
        self.assertTrue(all(a != b and 0 <= a < 5 and 0 <= b < 5 for a, b in lut["anchors"]))
        self.assertEqual(len({frozenset(p) for p in lut["anchors"]}), 3)
        with self.assertRaises(ValueError):
            snndata.make_lut(5, 17, 1)
        with self.assertRaises(ValueError):
            snndata.make_lut(1, 1, 1)
        luts = snndata.make_luts(6, 3, 2, 4, seed=2)
        self.assertEqual(len(luts), 3)
        self.assertNotEqual(luts[0]["anchors"], luts[1]["anchors"])

    def test_figure6_like(self):
        ex = snndata.figure6_like_example()
        x, anchors = ex["x"], ex["luts"][0]["anchors"]
        self.assertEqual(anchors, [(0, 1), (1, 2), (2, 4)])
        self.assertEqual([x[a] > x[b] for a, b in anchors], [True, False, False])
        self.assertEqual(len(ex["luts"]), 3)

    def test_images(self):
        imgs = snndata.image_3x3_patterns()
        for img in imgs.values():
            self.assertEqual((len(img), len(img[0])), (3, 3))
            self.assertEqual(len(snndata.flatten_image(img)), 9)
        self.assertEqual(snndata.flatten_image([[0, 0, 0], [0, 0, 0], [1, 1, 1]]), [0, 0, 0, 0, 0, 0, 1, 1, 1])

    def test_networks(self):
        W = snndata.random_network(20, 0.3, seed=1)
        self.assertTrue(all(W[i][i] == 0.0 for i in range(20)))
        nz = sum(1 for r in W for w in r if w != 0)
        self.assertTrue(0.15 * 380 < nz < 0.45 * 380)
        self.assertTrue(any(w < 0 for r in W for w in r))
        self.assertEqual(snndata.random_network(5, 0.0), [[0.0] * 5 for _ in range(5)])
        with self.assertRaises(ValueError):
            snndata.random_network(5, 1.5)
        with self.assertRaises(ValueError):
            snndata.random_network(snndata.MAX_NEURONS + 1, 0.1)
        T = snndata.tiny_network()
        self.assertEqual(T[0][3], -0.3)
        self.assertEqual(T[3], [0.0] * 4)

    def test_hopfield_data(self):
        pats = snndata.hopfield_patterns(("T", "L", "X", "O", "十", "I"))
        self.assertTrue(all(len(p) == 25 and set(p) <= {1, -1} for p in pats.values()))
        with self.assertRaises(ValueError):
            snndata.hopfield_patterns(("Z",))
        p = pats["T"]
        self.assertEqual(snndata.flip_noise(p, 0.0), p)
        self.assertEqual(snndata.flip_noise(p, 1.0), [-v for v in p])
        self.assertEqual(sorted(snndata.random_order(7, seed=3)), list(range(7)))

    def test_reservoir_data(self):
        import numpy as np
        for sr in (0.5, 0.9, 1.2):
            P = snndata.reservoir_parameters(15, spectral_radius=sr, seed=1)
            self.assertAlmostEqual(max(abs(np.linalg.eigvals(np.array(P["W_res"])))), sr, places=9)
            self.assertEqual((len(P["w_in"]), len(P["bias"])), (15, 15))
        P0 = snndata.reservoir_parameters(6, spectral_radius=0.0)
        self.assertEqual(P0["W_res"], [[0.0] * 6 for _ in range(6)])
        u = snndata.delay_task_series(50, seed=1)
        self.assertTrue(all(-1 <= v <= 1 for v in u))
        self.assertEqual(len(snndata.delay_task_series(24, kind="periodic")), 24)


class TestModels(unittest.TestCase):
    def test_demo_models(self):
        self.assertEqual(snnmodels.demo_threshold_unit([1, 1], [1.0, 1.0], 1.5), 1)
        self.assertEqual(snnmodels.demo_threshold_unit([1, 0], [1.0, 1.0], 1.5), 0)
        out = snnmodels.demo_integrate_and_fire([0.6, 0.6, 0.6], 1.0)
        self.assertEqual(out["spikes"], [0, 1, 0])

    def test_simulate_with_toy(self):
        tr = snnmodels.simulate_lif([0.4] * 6, toy_integrator)
        self.assertEqual(tr["spike_times"], [2, 5])
        self.assertEqual(tr["spikes"], [0, 0, 1, 0, 0, 1])
        self.assertAlmostEqual(tr["v"][1], 0.8)
        self.assertEqual(tr["v"][2], 0.0)
        self.assertEqual(snnmodels.lif_latencies([0.5, 0.2, 0.0], toy_integrator, n_steps=4), [1, 4, 4])

    def test_spike_summaries(self):
        ev = [(0, 1), (2, 1), (3, 0)]
        self.assertEqual(snnmodels.spike_counts(ev, 3), [1, 2, 0])
        self.assertEqual(snnmodels.first_spike_latencies(ev, 3), [3, 0, math.inf])

    def test_classifiers(self):
        model = snnmodels.nearest_centroid_fit([[0.0, 0.0], [0.2, 0.0], [5.0, 5.0]], ["a", "a", "b"])
        self.assertEqual(snnmodels.nearest_centroid_predict(model, [[0.1, 0.1], [4.0, 4.0]]), ["a", "b"])
        self.assertEqual(snnmodels.majority_label([1, 2, 2]), 2)
        acc = snnmodels.accuracy([1, None, 2], [1, 2, 3])
        self.assertAlmostEqual(acc["accuracy"], 1 / 3)
        self.assertAlmostEqual(acc["coverage"], 2 / 3)
        tr, te = snnmodels.train_test_split_indices(10, 0.6)
        self.assertEqual((tr, te), (list(range(6)), list(range(6, 10))))

    def test_label_lut_with_toy_key(self):
        # 比較と番号の計算を「おもちゃ」で置きかえる（1 つ目の値が正かどうか）
        compare = lambda x, anchors: [1 if x[0] > 0 else 0]     # noqa: E731
        to_index = lambda bits: bits[0]                          # noqa: E731
        m = snnmodels.LabelLUT([[(0, 1)]], compare, to_index).fit([[1.0], [2.0], [-1.0]], ["p", "p", "n"])
        self.assertEqual(m.predict([[3.0], [-2.0]]), ["p", "n"])
        self.assertEqual(m.used_rows(), [(2, 2)])
        m2 = snnmodels.LabelLUT([[(0, 1)]], compare, to_index).fit([[1.0]], ["p"])
        self.assertEqual(m2.predict([[-5.0]]), [None])

    def test_counts_and_cost(self):
        a = snnmodels.ann_layer_counts(4, 3)
        self.assertEqual((a["乗算"], a["パラメータ"]), (12, 15))
        l = snnmodels.lut_transform_counts(2, 3, 5)
        self.assertEqual((l["比較"], l["加算"], l["保存する値"], l["乗算"]), (6, 10, 80, 0))
        self.assertEqual(snnmodels.cost_model({"乗算": 10, "加算": 4}, {"乗算": 2.0}), 20.0)

    def test_run_network_toy(self):
        W = [[0.0, 1.0], [0.0, 0.0]]
        ext = [[1.0, 0.0], [0.0, 0.0], [0.0, 0.0]]
        r = snnmodels.run_network(W, ext, toy_integrator, toy_propagate)
        self.assertEqual(r["events"], [(0, 0), (1, 1)])          # 遅延 1：0 の発火が時刻 1 に 1 へ届く
        self.assertEqual((r["synaptic_ops"], r["neuron_updates"]), (12, 6))
        self.assertNotIn("v_history", r)
        r = snnmodels.run_network(W, ext, toy_integrator, toy_propagate, record_v=True)
        self.assertEqual(r["v_history"], [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]])   # 発火した時刻はリセット後の値（0）
        self.assertEqual(r["events"], [(0, 0), (1, 1)])
        r = snnmodels.run_network([[0.0]], [[0.5], [0.25], [0.0]], toy_integrator, toy_propagate, record_v=True)
        self.assertEqual(r["v_history"], [[0.5], [0.75], [0.75]])

    def test_recall_trace_toy(self):
        def upd(s, W, order):
            return [1] * len(s), sum(1 for v in s if v != 1)
        tr = snnmodels.recall_trace([-1, 1], None, [0, 1], upd, lambda s, W: -sum(s))
        self.assertEqual(tr["flips"], [1, 0])
        self.assertEqual(tr["energies"], [0, -2, -2])

    def test_ridge_and_r2(self):
        import numpy as np
        rng = random.Random(1)
        X = [[rng.uniform(-1, 1) for _ in range(3)] for _ in range(50)]
        y = [2 * a - b + 0.5 * c + 3.0 for a, b, c in X]
        w, c = snnmodels.fit_ridge(X, y, lam=1e-12)
        self.assertTrue(np.allclose(w, [2, -1, 0.5], atol=1e-6) and abs(c - 3.0) < 1e-6)
        self.assertAlmostEqual(snnmodels.r2_score([1, 2, 3], [1, 2, 3]), 1.0)
        self.assertAlmostEqual(snnmodels.r2_score([2, 2, 2], [1, 2, 3]), 0.0)
        with self.assertRaises(ValueError):
            snnmodels.r2_score([1], [1, 2])
        with self.assertRaises(ValueError):
            snnmodels.fit_ridge([[1.0]], [1.0, 2.0])

    def test_delay_line(self):
        self.assertEqual(snnmodels.delay_line_features([1, 2, 3], 1), [[1, 0.0], [2, 1], [3, 2]])

    def test_run_delay_task_guards(self):
        u = snndata.delay_task_series(40, seed=1)
        targets = lambda inputs, d: [inputs[t - d] if t >= d else None for t in range(len(inputs))]    # noqa: E731
        readout = lambda S, w, c: [sum(a * b for a, b in zip(w, s)) + c for s in S]                 # noqa: E731
        with self.assertRaises(ValueError):
            snnmodels.run_delay_task([[v] for v in u], u, 2, 0, 10, targets, lambda n, w, d, k: ([5, 6], [6, 7]), readout)
        with self.assertRaises(ValueError):
            snnmodels.run_delay_task([[v] for v in u], u, 2, 0, 10, targets, lambda n, w, d, k: ([0, 1, 2, 3], [10, 11]), readout)
        r = snnmodels.run_delay_task(snnmodels.delay_line_features(u, 3), u, 2, 3, 20,
                                     targets, lambda n, w, d, k: (list(range(3, 23)), list(range(23, n))), readout)
        self.assertGreater(r["r2_test"], 0.999)

    def test_izhikevich_and_spiking_reservoir_with_toy(self):
        def toy_iz(v, u, I, a, b, c, d):
            v = v + I
            return (c, u + d, True) if v >= 30 else (v, u, False)
        tr = snnmodels.simulate_izhikevich([50.0] * 4, toy_iz, 0.02, 0.2, -65.0, 8.0)
        self.assertEqual(tr["spike_times"], [1, 3])
        F = snnmodels.spiking_reservoir_features([0.5] * 10, toy_integrator, n_res=6, window=3, seed=1)
        self.assertEqual(len(F), 10)
        self.assertEqual(len(F[0]), 12)


class TestNotebookCountsPreserved(unittest.TestCase):
    """回帰テスト（A-1）：テストの実行で、Notebook の動作確認の集計（snncheck._counts）が変わらないこと"""

    def test_counts_unchanged_by_check_tests(self):
        saved = dict(snncheck._counts)
        try:
            snncheck._counts.update({"OK": 7, "NG": 2, "未実装": 3, "エラー": 1})      # Notebook で動作確認をした後の状態のつもり
            before = dict(snncheck._counts)
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestCheckAndEnv)
            with redirect_stdout(io.StringIO()):
                result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
            self.assertTrue(result.wasSuccessful())
            self.assertGreater(result.testsRun, 0)
            self.assertEqual(snncheck._counts, before)
            with redirect_stdout(io.StringIO()) as buf:
                self.assertEqual(snncheck.summary(), before)
            self.assertIn("[OK] 7 / [NG] 2 / [未実装] 3 / [エラー] 1", buf.getvalue())
        finally:
            snncheck._counts.clear()
            snncheck._counts.update(saved)


class TestCheckAndEnv(unittest.TestCase):
    """snncheck の集計（_counts）は Notebook のカーネルと共有される。Notebook の中で run_tests(globals()) を実行しても
    学生の集計が消えたり増えたりしないように、各テストの前に保存して 0 から始め、後で元に戻す（テストの状態を独立させる）"""

    def setUp(self):
        self._saved_counts = dict(snncheck._counts)
        snncheck.reset()

    def tearDown(self):
        snncheck._counts.clear()
        snncheck._counts.update(self._saved_counts)

    def test_close(self):
        self.assertTrue(snncheck.close([1.0, [2.0]], [1.0 + 1e-13, [2.0]]))
        self.assertFalse(snncheck.close([1.0], [1.1]))
        self.assertFalse(snncheck.close([1.0], [1.0, 2.0]))
        self.assertFalse(snncheck.close(math.inf, math.inf))     # NaN・Inf は一致とみなさない（仕様）

    def test_implemented(self):
        import linecache
        src = 'def f(x):\n    """doc"""\n    raise NotImplementedError("学生実装課題")\n' "def g(x):\n    return x\n"
        fname = "<e3-test-implemented>"
        linecache.cache[fname] = (len(src), None, src.splitlines(True), fname)     # Notebook のセルと同じくソースを読めるようにする
        ns = {}
        exec(compile(src, fname, "exec"), ns)
        self.assertFalse(snncheck.implemented(ns, "f"))
        self.assertTrue(snncheck.implemented(ns, "g"))
        self.assertFalse(snncheck.implemented(ns, "missing"))

    def test_check_outputs(self):
        snncheck.reset()
        buf = io.StringIO()
        with redirect_stdout(buf):
            snncheck.check("ok", lambda a: a + 1, (1,), 2)
            snncheck.check("ng", lambda a: a + 1, (1,), 3)
            snncheck.check_raises("raises", lambda a: int("x"), (1,))
            snncheck.check("todo", lambda a: (_ for _ in ()).throw(NotImplementedError("学生実装課題")), (1,), 1)
        out = buf.getvalue()
        self.assertIn("[OK]", out)
        self.assertIn("[NG]", out)
        self.assertIn("[未実装]", out)
        snncheck.reset()

    def test_check_detects_mutation(self):
        snncheck.reset()
        buf = io.StringIO()

        def mutating(a):
            a.append(1)
            return len(a)
        with redirect_stdout(buf):
            snncheck.check("mut", mutating, ([0],), 2)
        self.assertIn("[NG]", buf.getvalue())
        snncheck.reset()

    def test_routes(self):
        self.assertEqual(snnenv.normalize_routes("c, a"), ["A", "C"])
        with self.assertRaises(ValueError):
            snnenv.normalize_routes("E")
        self.assertEqual(set(snnenv.ROUTES), {"A", "B", "C", "D"})
        self.assertEqual(set(snncheck.ROUTE_TASKS), {"A", "B", "C", "D"})
        self.assertEqual(len(snncheck.REQUIRED_CORE), 9)

    def test_gpu_status_shape(self):
        st = snnenv.gpu_status()
        self.assertIn(st["status"], ("OK", "NOT_RUN", "SKIP"))
        with redirect_stdout(io.StringIO()):
            self.assertIsInstance(snnenv.describe(), dict)

    def test_bench(self):
        r = snnbench.time_call(sum, [1, 2, 3], repeat=3)
        self.assertEqual(r["repeat"], 3)
        self.assertEqual(r["result"], 6)
        self.assertGreaterEqual(r["median"], 0.0)
        self.assertGreater(snnbench.deep_sizeof([[1, 2], [3]]), snnbench.deep_sizeof([]))
        with self.assertRaises(ValueError):
            snnbench.check_budget(10 ** 12)
        snnbench.check_budget(10)
        res = snnbench.gpu_lut_vs_matmul(batch=8, repeat=1)
        self.assertIn(res["status"], ("OK", "NOT_RUN", "SKIP"))
        if res["status"] != "OK":
            self.assertFalse(any(r["device"] == "cuda" and r["median_s"] is not None for r in res["rows"]))

    def test_viz_text_mode(self):
        old = snnviz.USE_TEXT
        snnviz.USE_TEXT = True
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                snnviz.table([[1, 2.5]], ["a", "b"])
                snnviz.raster([(0, 1), (2, 0)], 2, 3)
                snnviz.show_images({"x": [1, -1, 1, -1]}, (2, 2))
                snnviz.plot_series({"s": [1, 2, 3]}, "x", "y")
                snnviz.plot_bars({"a": 1.0})
                snnviz.show_matrix([[0.0, 1.0], [1.0, 0.0]])
                snnviz.plot_lif({"v": [0.1, 0.0], "spikes": [0, 1], "spike_times": [1]}, [1.0, 1.0])
            self.assertIn("a", buf.getvalue())
        finally:
            snnviz.USE_TEXT = old


if __name__ == "__main__":
    unittest.main()
