"""教員提供のモジュール（perfenv・perfmemory・perfbench・perfdata・perfmodels・perfbackend・perfcheck・perfviz）のテスト。
GPU がない環境でも実行できる（GPU の部分は偽物のライブラリ（mock）で確かめる）"""

import csv
import io
import json
import math
import sys
import tempfile
import types
import unittest
import zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import numpy as np

import perfbackend
import perfbench
import perfcheck
import perfdata
import perfenv
import perfmemory
import perfmodels
import perfviz


def _zip(path, entries, symlink=None):
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in entries:
            zf.writestr(name, data)
        if symlink:
            info = zipfile.ZipInfo(symlink)
            info.external_attr = (0o120777 << 16)
            zf.writestr(info, "target")


class TestSafeExtract(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_normal(self):
        z = self.root / "ok.zip"
        _zip(z, [("pkg/a.txt", "A"), ("pkg/sub/b.txt", "B")])
        dest = self.root / "out"
        self.assertEqual(perfenv.safe_extract_zip(z, dest), 2)
        self.assertEqual((dest / "pkg" / "sub" / "b.txt").read_text(), "B")

    def test_rejects_dangerous(self):
        for i, name in enumerate(["../evil.txt", "/abs.txt", "C:/win.txt", "a/../../x.txt", "a/../inside.txt", "\\\\server\\x"]):
            z = self.root / f"bad{i}.zip"
            _zip(z, [("safe.txt", "s"), (name, "x")])
            dest = self.root / f"out{i}"
            with self.assertRaises(perfenv.UnsafeArchive, msg=name):
                perfenv.safe_extract_zip(z, dest)
            self.assertFalse((dest / "safe.txt").exists(), "危険なエントリがあれば何も書かない")

    def test_rejects_symlink_and_overwrite_and_size(self):
        z = self.root / "link.zip"
        _zip(z, [("a.txt", "a")], symlink="link")
        with self.assertRaises(perfenv.UnsafeArchive):
            perfenv.safe_extract_zip(z, self.root / "o1")
        z2 = self.root / "dup.zip"
        _zip(z2, [("a.txt", "new")])
        dest = self.root / "o2"
        dest.mkdir()
        (dest / "a.txt").write_text("old")
        with self.assertRaises(perfenv.UnsafeArchive):
            perfenv.safe_extract_zip(z2, dest)
        self.assertEqual((dest / "a.txt").read_text(), "old")
        z3 = self.root / "many.zip"
        _zip(z3, [(f"f{i}.txt", "x") for i in range(5)])
        with self.assertRaises(perfenv.UnsafeArchive):
            perfenv.safe_extract_zip(z3, self.root / "o3", max_files=4)
        with self.assertRaises(perfenv.UnsafeArchive):
            perfenv.safe_extract_zip(z3, self.root / "o4", max_bytes=4)


class TestEnvironment(unittest.TestCase):
    def test_environment_info_has_no_personal_fields(self):
        info = perfenv.environment_info({"numpy": {"status": "available"}}, seed=1)
        text = json.dumps(info, default=str).lower()
        for key in ("hostname", "username", "user_name", "email", "ip_address"):
            self.assertNotIn(key, text)
        for key in ("python", "numpy", "os"):
            self.assertTrue(any(key in k.lower() for k in info), key)

    def test_run_id(self):
        a, b = perfenv.new_run_id("e2"), perfenv.new_run_id("e2")
        self.assertTrue(a.startswith("e2_"))
        self.assertRegex(a, r"^e2_\d{8}_\d{6}_[0-9a-f]{4}$")
        self.assertIsInstance(b, str)

    def test_is_colab_env(self):
        with mock.patch.dict("os.environ", {"COLAB_RELEASE_TAG": "x"}):
            self.assertTrue(perfenv.is_colab())


class TestMemory(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(perfmemory.check_budget(10, "x", 100), 10)
        with self.assertRaises(perfmemory.MemoryBudgetExceeded):
            perfmemory.check_budget(101, "x", 100)
        self.assertLessEqual(perfmemory.default_limit(False), perfmemory.LOCAL_LIMIT)
        self.assertLessEqual(perfmemory.default_limit(True), perfmemory.COLAB_LIMIT)

    def test_estimates(self):
        self.assertEqual(perfmemory.estimate_array_bytes((3, 4), 8), 96)
        with self.assertRaises(ValueError):
            perfmemory.estimate_array_bytes((-1, 2), 8)
        self.assertEqual(perfmemory.human(None), "not_measured")
        self.assertEqual(perfmemory.human(2048), "2.00 KiB")
        self.assertEqual([perfmemory.log2_ceil(n) for n in (0, 1, 2, 3, 4, 5, 1024, 1025)], [0, 0, 1, 2, 2, 3, 10, 11])

    def test_sizes(self):
        r = perfmemory.list_vs_array_bytes(1000)
        self.assertEqual(r["ndarray_nbytes"], 8000)
        self.assertGreater(r["list_deep"], r["list_getsizeof"])
        self.assertGreater(perfmemory.deep_sizeof([[1.5] * 3, [2.5]]), sys.getsizeof([]))
        _, peak = perfmemory.traced_peak(lambda: np.ones(100_000))
        self.assertGreaterEqual(peak, 800_000)

    def test_gpu_stats_without_gpu(self):
        fake = types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda: False))
        self.assertIsNone(perfmemory.gpu_memory_stats(fake))
        self.assertFalse(perfmemory.reset_gpu_peak(fake))


class TestBench(unittest.TestCase):
    def test_stats(self):
        s = perfbench.stats([3.0, 1.0, 2.0, 4.0])
        self.assertEqual((s["median"], s["min"], s["max"], s["n"]), (2.5, 1.0, 4.0, 4))
        self.assertEqual(perfbench.stats([1.0, 2.0, 30.0])["median"], 2.0)   # 平均（11.0）とは違う
        self.assertAlmostEqual(s["iqr"], 1.5)
        self.assertAlmostEqual(s["p95"], 3.85)
        self.assertEqual(perfbench.stats([5.0])["std"], 0.0)
        with self.assertRaises(ValueError):
            perfbench.stats([])

    def test_measure_setup_and_sync(self):
        calls = {"setup": 0, "sync": 0}

        def setup():
            calls["setup"] += 1
            return [3, 1, 2]
        m = perfbench.measure(lambda a: sorted(a), repeats=3, warmup=1, setup=setup, sync=lambda: calls.__setitem__("sync", calls["sync"] + 1),
                              number=2)
        self.assertEqual(m["result"], [1, 2, 3])
        self.assertEqual(m["number"], 2)
        self.assertEqual(m["wall"]["n"], 3)
        self.assertEqual(calls["setup"], 1 + 3 * 2)
        self.assertEqual(calls["sync"], 1 + 3)
        with self.assertRaises(ValueError):
            perfbench.measure(lambda: None, repeats=0)

    def test_gpu_time_without_gpu(self):
        fake = types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda: False))
        self.assertIsNone(perfbench.gpu_time(lambda: None, torch_module=fake))

    def test_recorder(self):
        with tempfile.TemporaryDirectory() as d:
            r = perfbench.Recorder("run_x", d)
            r.add("A", {"n": 1, "t": 0.5, "lst": [1, 2]})
            r.add("B", {"n": 2, "extra": "y"})
            r.add("M", {"bytes": 10}, kind="memory")
            files = r.save({"python": "3"}, {"quick": True})
            names = sorted(p.name for p in files)
            self.assertEqual(names, ["benchmark_results.csv", "environment.json", "experiment_config.json", "memory_results.csv"])
            with open(Path(d) / "run_x" / "benchmark_results.csv", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual([r_["experiment"] for r_ in rows], ["A", "B"])
            self.assertNotIn("lst", rows[0])
            self.assertEqual(rows[1]["extra"], "y")

    def test_table_and_fmt(self):
        self.assertIn("n", perfbench.table([{"n": 1, "t": 0.001}]))
        self.assertEqual(perfbench.fmt_seconds(None), "-")
        self.assertEqual(perfbench.fmt_seconds(0.0015), "1.5 ms")
        self.assertIsInstance(perfbench.fmt_seconds(1.5e-6), str)
        t = perfbench.table([{"run_id": "r", "experiment": "e", "time_s": 0.002, "GB_per_s": 12.5}, {"time_s": 1.0, "extra": 3}])
        self.assertNotIn("run_id", t)
        self.assertIn("2 ms", t)
        self.assertIn("12.5", t)
        self.assertIn("extra", t)


class TestData(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(perfdata.random_ints(20, 3), perfdata.random_ints(20, 3))
        self.assertNotEqual(perfdata.random_ints(20, 3), perfdata.random_ints(20, 4))
        self.assertTrue(np.array_equal(perfdata.dense_np((3, 3), 1), perfdata.dense_np((3, 3), 1)))
        self.assertEqual(perfdata.graph_shapes(30, 5), perfdata.graph_shapes(30, 5))

    def test_shapes(self):
        a = perfdata.sorted_unique(50, 1)
        self.assertTrue(all(x < y for x, y in zip(a, a[1:])))
        arr, qs = perfdata.search_case(100, 40, 2, hit_rate=0.5)
        present = set(arr)
        self.assertTrue(any(q in present for q in qs) and any(q not in present for q in qs))
        nv, edges = perfdata.random_graph(10, 20, 1)
        self.assertEqual(len(set(edges)), 20)
        self.assertTrue(all(u < v for u, v in edges))
        self.assertEqual(sorted(perfdata.access_indices(50, "strided", stride=7)), list(range(50)))
        self.assertEqual(sorted(perfdata.access_indices(50, "random", 3)), list(range(50)))
        with self.assertRaises(ValueError):
            perfdata.access_indices(5, "zigzag")
        M = perfdata.sparse_dense(20, 20, 0.1, 1)
        self.assertEqual(sum(x != 0 for r in M for x in r), 40)
        self.assertEqual(perfdata.describe()["external_data"], "none")
        k = perfdata.keyed_records(10, 1, 2)
        self.assertTrue(k[0] == perfdata.Keyed(k[0].key, -1))


class TestModels(unittest.TestCase):
    def test_formulas(self):
        self.assertAlmostEqual(perfmodels.amdahl_speedup(0.95, 1e12), 20.0, places=6)
        self.assertEqual(perfmodels.amdahl_speedup(0.0, 8), 1.0)
        with self.assertRaises(ValueError):
            perfmodels.amdahl_speedup(1.5, 2)
        self.assertEqual(perfmodels.work_span_bound(100, 10, 4), 25.0)
        self.assertEqual(perfmodels.work_span_bound(100, 10, 50), 10)
        self.assertEqual(perfmodels.parallelism(100, 0), math.inf)
        self.assertEqual(perfmodels.speedup(2.0, 0.5), 4.0)
        self.assertIsNone(perfmodels.speedup(2.0, 0))
        self.assertEqual(perfmodels.efficiency(4.0, 8), 0.5)

    def test_fit_and_pareto(self):
        a, p, r2 = perfmodels.fit_power_law([10, 20, 40, 80], [3 * n ** 2 for n in (10, 20, 40, 80)])
        self.assertAlmostEqual(p, 2.0)
        self.assertAlmostEqual(a, 3.0)
        self.assertAlmostEqual(r2, 1.0)
        self.assertIsNone(perfmodels.fit_power_law([10], [1.0]))
        pts = [{"t": 1, "m": 5}, {"t": 2, "m": 2}, {"t": 3, "m": 3}, {"t": 1, "m": 6}, {"t": None, "m": 0}]
        self.assertEqual(perfmodels.pareto_front(pts, ["t", "m"]), [{"t": 1, "m": 5}, {"t": 2, "m": 2}])
        b = perfmodels.comparison_bounds(4)
        self.assertEqual(b["quadratic"], 6)
        self.assertAlmostEqual(b["lower_bound_log2_factorial"], math.log2(24))
        for v in perfmodels.VIRTUAL_MACHINES.values():
            self.assertTrue(v["note"].startswith("仮想"))


class FakeCuda:
    def __init__(self, available=True, fail=False):
        self._available, self._fail = available, fail

    def is_available(self):
        return self._available

    def synchronize(self):
        if self._fail:
            raise RuntimeError("CUDA error: out of memory")

    def mem_get_info(self):
        return (1000, 2000)

    def get_device_name(self, i):
        return "FakeGPU"


class FakeTensor:
    def __init__(self, values):
        self.values = values

    def __mul__(self, k):
        return FakeTensor([v * k for v in self.values])

    def sum(self):
        return types.SimpleNamespace(item=lambda: float(sum(self.values)))


def fake_torch(available=True, fail=False, wrong=False):
    t = types.SimpleNamespace(__version__="0.0-fake", float32="float32", cuda=FakeCuda(available, fail))
    t.arange = lambda n, dtype=None, device=None: FakeTensor([0.0] * n if wrong else list(range(n)))
    return t


class TestBackendProbe(unittest.TestCase):
    def setUp(self):
        self.saved = perfbackend._torch

    def tearDown(self):
        perfbackend._torch = self.saved

    def test_status_values(self):
        perfbackend._torch = fake_torch(available=False)
        self.assertEqual(perfbackend.probe_gpu("torch-cuda")["status"], "gpu_unavailable")
        perfbackend._torch = fake_torch(available=True)
        info = perfbackend.probe_gpu("torch-cuda")
        self.assertEqual((info["status"], info["device"], info["memory_total"], info["memory_free"]), ("available", "FakeGPU", 2000, 1000))
        perfbackend._torch = fake_torch(available=True, fail=True)
        self.assertEqual(perfbackend.probe_gpu("torch-cuda")["status"], "allocation_failed")
        perfbackend._torch = fake_torch(available=True, wrong=True)
        self.assertEqual(perfbackend.probe_gpu("torch-cuda")["status"], "allocation_failed")

    def test_missing_library(self):
        with mock.patch.object(perfbackend, "_import_cupy", side_effect=ImportError("No module named 'cupy'")):
            self.assertEqual(perfbackend.probe_gpu("cupy")["status"], "backend_unavailable")

    def test_available_backends_without_torch(self):
        with mock.patch.object(perfbackend, "_import_torch", side_effect=ImportError("no torch")), \
                mock.patch.object(perfbackend, "_import_cupy", side_effect=ImportError("no cupy")):
            b = perfbackend.available_backends()
        self.assertEqual(b["numpy"]["status"], "available")
        self.assertEqual(b["torch-cpu"]["status"], "backend_unavailable")
        self.assertEqual(b["torch-cuda"]["status"], "backend_unavailable")
        self.assertEqual(perfbackend.usable(b), ["numpy"])

    def test_numpy_ops(self):
        x = np.array([3.0, 1.0, 2.0])
        self.assertEqual(perfbackend.axpy("numpy", 2.0, x, x).tolist(), [9.0, 3.0, 6.0])
        self.assertEqual(float(perfbackend.reduce_sum("numpy", x)), 6.0)
        self.assertEqual(perfbackend.sort_copy("numpy", x).tolist(), [1.0, 2.0, 3.0])
        self.assertEqual(perfbackend.searchsorted_left("numpy", np.array([1, 3, 3, 5]), np.array([3, 4, 0])).tolist(), [1, 3, 0])
        self.assertEqual(perfbackend.first_match("numpy", np.array([5, 3, 7, 3]), 3), 1)
        self.assertEqual(perfbackend.first_match("numpy", np.array([5, 3]), 9), -1)
        M = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=np.float32)
        self.assertEqual(perfbackend.bfs_levels_dense("numpy", M, 0).tolist(), [0, 1, 2])
        with self.assertRaises(ValueError):
            perfbackend.to_device("tpu", x)
        self.assertFalse(perfbackend.is_gpu("numpy"))


class TestCheck(unittest.TestCase):
    def test_check_marks(self):
        saved = dict(perfcheck._counts)          # Notebook の中で実行しても、Notebook の集計を変えない
        self.addCleanup(perfcheck._counts.update, saved)
        perfcheck.reset()
        with redirect_stdout(io.StringIO()):
            perfcheck.check("ok", lambda a: a + 1, (1,), expected=2)
            perfcheck.check("ng", lambda a: a, (1,), expected=2)

            def todo(a):
                raise NotImplementedError

            def mutate(a):
                a.append(1)
                return a
            perfcheck.check("todo", todo, (1,), expected=1)
            perfcheck.check("err", lambda a: 1 / 0, (1,), expected=1)
            perfcheck.check("mut", mutate, ([0],), predicate=lambda r: True)
            perfcheck.check_raises("raises", lambda: int("x"), (), ValueError)
        with redirect_stdout(io.StringIO()):
            counts = perfcheck.summary()
        self.assertEqual(counts, {"OK": 2, "NG": 2, "未実装": 1, "エラー": 1})

    def test_validators(self):
        self.assertTrue(perfcheck.is_sorted_permutation([3, 1, 2], [1, 2, 3]))
        self.assertFalse(perfcheck.is_sorted_permutation([3, 1, 2], [1, 2, 2]))
        self.assertFalse(perfcheck.is_sorted_permutation([3, 1, 2], [2, 1, 3]))
        self.assertTrue(perfcheck.stable_order_kept([(1, 0), (0, 1), (1, 2)]))
        self.assertFalse(perfcheck.stable_order_kept([(1, 2), (1, 0)]))
        adj = [[1, 2], [0, 3], [0, 3], [1, 2, 4], [3], []]
        self.assertEqual(perfcheck.reachable_distances(adj, 0), [0, 1, 1, 2, 3, -1])
        self.assertTrue(perfcheck.is_valid_traversal(adj, 0, [0, 2, 3, 1, 4]))
        self.assertFalse(perfcheck.is_valid_traversal(adj, 0, [0, 4, 3, 1, 2]))
        self.assertFalse(perfcheck.is_valid_traversal(adj, 0, [0, 1, 3, 2]))
        self.assertTrue(perfcheck.close([[1.0, 2.0]], [[1.0, 2.0 + 1e-13]]))
        self.assertFalse(perfcheck.close([1.0], [1.1]))
        self.assertFalse(perfcheck.close([1.0], [1.0, 2.0]))

    def test_progress(self):
        ns = {}
        with redirect_stdout(io.StringIO()):
            self.assertFalse(perfcheck.progress(ns, {"A"}))
        self.assertFalse(perfcheck.implemented(ns, "bfs"))

        def bfs(adj, start):
            raise NotImplementedError
        self.assertFalse(perfcheck.implemented({"bfs": bfs}, "bfs"))
        self.assertTrue(perfcheck.implemented({"bfs": lambda a, s: 1 / 0}, "bfs"))


class TestViz(unittest.TestCase):
    def test_text_fallback(self):
        with mock.patch.object(perfviz, "AVAILABLE", False), redirect_stdout(io.StringIO()) as out:
            self.assertIsNone(perfviz.lines({"a": [(1, 2)]}, "x", "y", "t"))
            self.assertIsNone(perfviz.bars(["a"], [1], "y", "t"))
            self.assertIsNone(perfviz.roofline(perfmodels.VIRTUAL_MACHINES, [], "t"))
            self.assertIsNone(perfviz.scatter([{"label": "a", "x": 1, "y": 2}], "x", "y", "t"))
        self.assertIn("matplotlib がない", out.getvalue())


if __name__ == "__main__":
    unittest.main()
