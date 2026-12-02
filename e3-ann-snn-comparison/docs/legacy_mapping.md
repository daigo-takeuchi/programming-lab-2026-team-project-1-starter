# 旧版（v0）との対応（教員用・配布しない）

| 旧版のファイル | 統合 Starter v1.0 での扱い |
| --- | --- |
| `README.md`（旧） | `docs/legacy/README_legacy.md` に移動（参照用）。新しい `README.md` を作成 |
| `notebooks/README.md` | `docs/legacy/notebooks_README_legacy.md` に移動 |
| `notebooks/*.ipynb`（複数） | 単一の `E3_spiking_neural_network_starter.ipynb` に統合（Git の履歴に残る） |
| `ann.py` | Stage 1A `ann_forward`（学生実装）、比較の数え方は `snnmodels.ann_layer_counts` |
| `lif_snn.py` | Stage 1A `lif_step`（学生実装）、時間発展は `snnmodels.simulate_lif`・`run_network` |
| `spike_encoding.py` | 潜時の作成は `snndata`（`permutation_latencies`・`jitter`）・`snnmodels.lif_latencies` |
| `spike_lut.py` | Stage 1B（`compare_anchor_pairs`〜`latency_transform`）と Route A に再設計 |
| `benchmark.py`・`tensor_backends.py` | `snnbench`（実行時間・メモリ・GPU の任意実験） |
| `experiments.py`・`starter.py` | Notebook の実験セル・`snncheck` に統合 |
| `tests/test_*.py`（旧） | 新しい `tests/`（課題ごと・教員提供コード・Colab・配布物） |
| `data/sample_patterns.json` | `snndata` の合成データに置きかえ |
| `textbook/` | 変更していない（配布物には含めない） |

旧版のファイルは Git の履歴から参照できる（削除はコミットとして記録し、過去の履歴は変更していない）。
