# TASKS：F5 Starter の進め方

各段階の「到達基準」は、その段階の目標です（発表に参加するための条件ではありません）。後の段階の関数・実験は前の段階の関数を使うことがあるので、基本的には順番に進めましょう。Notebook の動作確認（[OK]）と unittest（`python -m unittest discover -s tests`）の
両方で確かめてください。**全員が段階 0〜2、選んだルートの段階 3〜4、全員が段階 6** に取り組みます。

## 段階 0：準備（Stage 0）

- [ ] 研究ルートをチームで選び、設定のセルの `SELECTED_ROUTES` を書きかえる（教員に報告する）
- [ ] 役割分担（担当する関数・章）と、Notebook の編集の順番・Git の運用を決める（README の「チームでの共同作業」）
- **到達基準**：Stage 0 のセルが動き、制御の階層（言語 → タスク → 検証 → 目標 → 制御入力 → 物理 → 観測）を説明できる

## 段階 1：共通必須コア・言語（第1.1〜1.3章、全員）

- [ ] normalize_command・rule_based_interpret・evaluate_predictions
- [ ] 実験 C1（ルールベースの評価、誤認識の例）
- **到達基準**：第1.2〜1.3章の動作確認がすべて [OK]、`tests/test_nlp.py` のコアの部分が成功

## 段階 2：共通必須コア・計画と安全（第1.4〜1.8章、全員）

- [ ] reconstruct_plan・bfs_plan・dijkstra_plan・validate_action_sequence
- [ ] 実験 C2〜C5（BFS と Dijkstra 法・規模・安全性・統合）
- **到達基準**：BFS（動作数の最小）と Dijkstra 法（コストの最小）の違い、二層の安全の構造と限界を説明できる。`tests/test_planning.py`・`tests/test_safety.py` が成功

## 段階 3：選んだルートの実装（Stage 2）

| ルート | 実装 | テスト |
| --- | --- | --- |
| A | levenshtein_distance・build_tfidf_index・cosine_similarity・retrieve_command（発展：compare_llm_outputs） | test_nlp |
| B | template_plan・astar_plan・nearest_neighbor_task_order・exhaustive_task_order（発展：dp・2-opt） | test_planning・test_optional |
| E | plant_step・pid_step・lqr_step・evaluate_controller ＋ 共通 4 | test_control・test_neural |
| F | 共通 4 ＋ rnn_step・event_driven_synapse・estimate_operation_count | test_neural |

- **到達基準**：選んだルートの章の動作確認がすべて [OK]、対応するテストが成功

## 段階 4：選んだルートの比較評価（Stage 3）

- [ ] 第3.0章の理論計算量の表を、自分の実装に合わせて説明する
- [ ] 選んだルートの実験（3A・3B・3E・3F）を実行し、表を記録する
- [ ] 計測の条件（データ・seed・制御周期・規模・計測の範囲）をそろえ、記録する
- [ ] （発展）pareto_front と Pareto 分析
- **到達基準**：理論計算量と実測、性能と計算資源のトレードオフを、条件の違いとともに説明できる

## 段階 5：発展（Stage 4、選択）

- [ ] LLM（Route A）：教員の許可、モデル・プロンプト・設定・日付の記録、API キーを書かない、Recorded と Live を区別する
- [ ] MuJoCo：教員と相談して環境を用意し、数理モデルとの違いを比べる
- [ ] 実機：教員の許可と監督の下でのみ（この Starter では実機を動かさない）

## 段階 6：独自研究とまとめ（Stage 5、全員）

- [ ] 独自の Research Question と仮説を、**実験の前に**書く
- [ ] RQ の表を埋める（使っていない LLM・MuJoCo・実機は「未検証」）
- [ ] 生成 AI の利用の記録（AI_LEARNING_GUIDE.md）と、自分で実装した部分の区別を書く
- **到達基準**：他のチームが再現できる手順（データ・seed・環境・計測の方法）が書かれている

## 発表について

発表時点で達成したところまでの成果をまとめて発表してください。すべての課題が完成している必要はありません。
実装できた部分、得られた実験結果、試行錯誤した点、今後の課題などを整理して伝えましょう。

構成の例（すべての項目に完成した成果がそろっている必要はありません）：

1. 研究・開発テーマの背景と目的
2. チームが取り組んだ課題
3. 使用したアルゴリズム・データ構造・技術
4. 実装できた機能
5. 実験結果・動作確認・テスト結果
6. 試行錯誤した点と学んだこと
7. 現在の到達点と未完成の部分
8. 今後の改善・発展の方向性

- 実験まで到達していない場合は、実装の状況、実験の計画、技術的な課題を説明しましょう。
- 実験の結果が期待と違った場合も、その理由を考察してみましょう。
- 未完成の部分は、完成したように見せず、現在の到達点・残っている問題・今後の方針として説明してください。
- 実施していない実験を実施したものとして扱ったり、存在しない結果を作ったりしないでください。
- 発表の形式・時間・提出の方法は、教員の指示に従ってください。
