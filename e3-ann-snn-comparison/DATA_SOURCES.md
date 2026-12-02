# データの出所（E3）

この Starter の実験で使うデータは、**すべて `snndata.py` が固定の seed で作る合成データ**です。
外部からダウンロードするデータ、実際の神経活動の記録、個人に関する情報は使いません。

| データ | 関数 | 内容 | 出所 |
| --- | --- | --- | --- |
| 入力電流 | `constant_current`・`pulse_current`・`history_pair` | 一定・パルス・履歴だけが違う 2 つの入力 | 合成（決まった値） |
| スパイク列 | `random_events`・`same_count_patterns` | ランダムな発火、発火回数が同じで順序が違う 3 つのパターン | 合成（seed 固定） |
| 潜時ベクトル | `permutation_latencies`・`jitter`・`latency_dataset` | 並べかえの潜時、時間ノイズ、分類用のデータ | 合成（seed 固定） |
| LUT | `make_lut`・`make_luts`・`figure6_like_example` | anchor pair と表の値（一様乱数） | 合成。`figure6_like_example` は原典 Fig. 6 と同じ「形」の独自の例で、**原典の値ではない** |
| 3×3 の画像 | `image_3x3_patterns` | 水平線・垂直線・斜線など | 独自（原典 Fig. 16 に対応する考え方の例） |
| 結合 | `random_network`・`tiny_network` | ランダムな重み行列 W[src][dst]、手計算用の 4 ニューロン | 合成 |
| Hopfield の図形 | `hopfield_patterns` | 5×5 の独自の図形（T・L・X・O・十・I） | 独自 |
| 時系列 | `delay_task_series` | [−1, 1] の一様乱数、または周期 12 の正弦波＋ノイズ | 合成 |
| Reservoir | `reservoir_parameters` | 結合・入力の重み・バイアス（spectral radius を指定） | 合成 |

- 大きさには上限があります（`MAX_NEURONS`・`MAX_STEPS`・`MAX_LUT_ROWS`）。上限を超えると ValueError になります。
- 原典（Spiking Manifesto）の図・表・本文・著者のコードは、このフォルダに含めていません。
- ライセンス：合成データと独自の図形は、この Starter の一部として授業で自由に使えます。
