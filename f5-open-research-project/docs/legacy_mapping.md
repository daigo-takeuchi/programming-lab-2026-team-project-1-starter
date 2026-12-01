# 旧 F5 と新 F5（統合 Starter v1.0）の対応

旧 F5（公開コミット 7e2966d：`starter.py`・`algorithms/`・`experiments/`・`notebooks/` 01〜04・`textbook/`）を調べ、次のように対応させた。
旧 README は `docs/legacy/README_legacy.md` に保存している。

| 旧 F5 | 新 F5 | 区分 |
| --- | --- | --- |
| 自由テーマ（研究テーマはチームが決める）、8 つの必須要件（RQ・2 種類以上の実装・比較・理論計算量・実測・正しさの検証・表とグラフ・考察） | 正式なトピック名・自由課題の位置づけは維持。必須要件は RQ1〜6・実験 1〜7・12 関数の実装として具体化（README 冒頭に明記） | 継承・具体化 |
| 初期デモ：線形探索と二分探索（`algorithms/algorithm_a.py`・`algorithm_b.py` の**完成コード**） | 削除。チームの研究テーマ（生成 AI ロボティクス）の教材に置き換え | 置き換え |
| `experiments/benchmark.py`（measure・中央値・warmup）・`compare_algorithms.py`（同じ入力・前処理を分ける） | `robotbench.measure`（中央値）、索引の構築と検索・計画・通信の時間を分ける方針 | 考え方を継承 |
| `notebooks/01〜04`（研究計画・実装・比較・発表） | 単一の `F5_generative_ai_robotics_starter.ipynb`（第0〜18章、第18章が研究のまとめ） | 統合 |
| `textbook/`（教科書のコードを各自が配置） | **廃止**（教科書のコードを使わない。標準ライブラリだけで動く） | 教科書依存の除去 |
| `tests/test_algorithms.py` ほか（デモの完成コードのテスト） | `tests/`（学生課題・安全・制御・神経回路・データ・Backend、153 テスト） | 置き換え |
| （なし） | 自然言語の解釈 3 手法・動作計画 3 手法・安全の 2 層・Mock／MuJoCo／実機・LLM の接続・Research Question 10 | 新規 |

## 教科書依存と旧履歴

- 旧 F5 は教科書のコードを import していなかった（`textbook/README.md` だけ）。Git 管理外の教科書のファイルも、作業開始時に存在しなかった。
- 旧履歴（7e2966d）には、デモの線形探索・二分探索の**完成コード**が公開されている。新しい F5 の学生課題ではないので影響はない。
  履歴は書き換えていない。
