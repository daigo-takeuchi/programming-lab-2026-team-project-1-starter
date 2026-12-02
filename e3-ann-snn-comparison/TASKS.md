# E3 課題の一覧

チームの必須 ＝ **共通 Core（9）＋ 選んだルート（4〜5）＝ 13〜14 課題**。発展は選択です。
Level 1 ＝ 全員必須、Level 2 ＝ ルート別の必須、Level 3 ＝ 発展（選択）。

## 共通 Core（全員必須）

| ID | 関数 | 内容 | データ構造・アルゴリズム |
| --- | --- | --- | --- |
| E3-1A-1 | `ann_forward(x, W, b)` | 全結合層 1 層（ReLU） | 行列とベクトルの積 |
| E3-1A-2 | `lif_step(v, current, p)` | LIF ニューロンの 1 ステップ | 状態の更新・閾値・リセット |
| E3-1A-3 | `dense_to_events(S)` | 0/1 の表 → イベント列 | 密な表現 → 疎な表現 |
| E3-1A-4 | `events_to_dense(events, n_steps, n_neurons)` | イベント列 → 0/1 の表 | 疎な表現 → 密な表現 |
| E3-1A-5 | `temporal_signature(events, n_neurons)` | 最初の発火の順序（同時発火はまとめる） | 並べかえ・辞書のキー |
| E3-1B-1 | `compare_anchor_pairs(x, anchors)` | anchor pair の比較 → ビット列 | 比較 |
| E3-1B-2 | `bits_to_index(bits)` | ビット列 → 整数の番号（最初が最上位） | 2 進数・位取り |
| E3-1B-3 | `select_lut_row(table, index)` | LUT の行を選ぶ（コピーを返す） | 配列の添字・参照とコピー |
| E3-1B-4 | `latency_transform(x, anchors, table)` | 比較 → 番号 → 行（原典 式 (1)） | 合成 |

## ルート別（チームで 1 つ選ぶ）

| ルート | ID | 関数 |
| --- | --- | --- |
| A | E3-A-1〜5 | `multi_lut_transform`・`quantize_latency`・`quantized_lut_index`・`estimate_lut_storage`・`index_change_rate` |
| B | E3-B-1〜4 | `matrix_to_adjacency_list`・`propagate_dense`・`propagate_sparse_events`・`count_synaptic_operations` |
| C | E3-C-1〜5 | `build_hopfield_weights`・`hopfield_update`・`hopfield_energy`・`recall_pattern`・`hamming_distance` |
| D | E3-D-1〜5 | `reservoir_step`・`collect_reservoir_states`・`build_delay_targets`・`split_train_test`・`predict_readout` |

## 発展（選択、Appendix）

| ID | 関数 | 内容 |
| --- | --- | --- |
| E3-X-1 | `izhikevich_step` | Izhikevich モデル（2003）の 1 ステップ |
| E3-X-2 | `stdp_weight_change` | pair-based STDP の重みの変化 |
| E3-X-3 | `compute_arrival_times` | 伝達の遅延と到着の時刻（一致検出） |
| E3-X-4 | `recurrent_lut_run` | Manifesto 型の変換をくり返す（固定点・周期） |

## 実験・考察（必須）
- Stage 1B の実験 C1〜C5（全員。C5 の対照実験 C5-A・C5-B は教員提供のセルで、新しい課題はない）。
- 選んだルートの実験（3〜4 個）。各実験の「予想」「考えよう」に答える。
- Stage 4 の考察（1〜6）と、Stage 5 の独自研究（仮説・変数・比較・指標・条件・結果・解釈）。

## 提出前の確認
1. Notebook を上から順にすべて実行して、エラーがないこと（Run All）。
2. `E3_FINAL_ROUTES=<ルート> python -m unittest discover -s tests` で失敗 0（または Stage 4 の最後のセル）。
3. 独自研究と考察を、自分たちの実験の数値を引用して書いたこと。
