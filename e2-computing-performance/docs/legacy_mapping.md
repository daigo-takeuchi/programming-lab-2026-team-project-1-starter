# 旧版（v0）から統合 Starter v1.0 への対応

旧版の README は `docs/legacy/README_legacy.md`、Notebook の説明は `docs/legacy/notebooks_README_legacy.md` に残しています（配布物には入りません）。
旧版のモジュール・Notebook・テストは v1.0 で削除しました（Git の履歴に残っています）。

| 旧版 | v1.0 | 備考 |
| --- | --- | --- |
| `cpu_basics.py`（elementwise・total・matmul・conditional_square・operation_counts） | 学生実装課題 `sequential_reduce`・`tree_reduce`・`matmul_naive`・`estimate_workload`（Stage 2）、実験 C5・C6 | 演算の回数をデータ量・Intensity に拡張 |
| `numpy_benchmark.py`（NumPy 版・誤差の比較） | `perfbackend.py`（NumPy・PyTorch CPU・GPU・CuPy）、実験 C5〜C7 | GPU は実際に計算できたかで判定 |
| `benchmark_utils.py`（measure・表・CSV） | `perfbench.py`（中央値・IQR・p95・CPU 時間・cold start・同期・Recorder） | |
| `algorithm_benchmark.py`（binary_search・ソートの比較・計算量の表） | 学生実装課題 Stage 1（探索 2・ソート 6）、実験 C2・C4・C8、`perfmodels.COMPLEXITY` | 比較・移動の回数を仕様として定義 |
| `notebooks/01_python_vs_numpy.ipynb` | 第1.1章・実験 C5・C6 | |
| `notebooks/02_cpu_vs_gpu.ipynb` | 第0.5章・第2.6章・実験 C7・C10 | |
| `notebooks/03_cpu_gpu_tpu.ipynb` | Route F（TPU は理論・調査） | TPU の実測はしない |
| `notebooks/04_algorithms_and_complexity.ipynb` | Stage 1・第0.6章 | 領域計算量を同じ重さで追加 |
| `notebooks/05_research_experiments.ipynb` | Stage 4・Stage 5 | |
| `tests/test_*.py`（旧版） | `tests/`（Notebook の課題のセルを読み込む unittest） | |
| `textbook/`（第三者の教科書のサンプルコード。Git 管理外） | 使わない | 配布物にも入らない。ダウンロードも不要 |
| — | スタック・キュー・グラフ・BFS・DFS（Stage 1）、Route A〜E、Work–Span・Roofline・転送 | 新規 |
