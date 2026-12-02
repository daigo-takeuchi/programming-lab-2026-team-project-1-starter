# F-3 TASKS：課題の一覧・達成条件・成果物

進め方の中心は Notebook `F3_matching_recommender_starter.ipynb` です。学生が実装する関数は、すべて Notebook の【学生実装課題】セルにあります。

## 1. 日程・提出・評価（教員が記入）

| 項目 | 内容 |
| --- | --- |
| 提出期限 | 【教員記入】 |
| 提出方法 | 【教員記入】 |
| 発表日・発表時間 | 【教員記入】 |
| 評価配点・評価基準 | 【教員記入】 |
| 生成 AI の利用ルール | 【教員記入】 |
| その他の教員指示 | 【教員記入】 |

## 2. 必須課題（12 関数）

| ID | 関数 | 内容 | Notebook | テスト |
| --- | --- | --- | --- | --- |
| F3-L1-1 | `similarity_score(x, y, method)` | Jaccard・cosine・profile の類似度（空集合・ゼロベクトルは 0） | 第2章 | `test_similarity` |
| F3-L1-2 | `compatibility_score(p, q, weights)` | p から見た q の重み付きの適合性（非対称） | 第2章 | `test_similarity` |
| F3-L1-3 | `recommend_top_k(scores, k, exclude)` | 上位 k 件（同点は ID の昇順、除外） | 第2章 | `test_similarity` |
| F3-L1-4 | `build_preference_lists(group_a, group_b, weights)` | 受け入れ可能な候補だけの希望順位（Hard constraint） | 第3章 | `test_matching` |
| F3-L1-5 | `greedy_matching(prefs_a, prefs_b, order)` | 順番に処理し、一度成立した組は変えない | 第3章 | `test_matching` |
| F3-L1-6 | `stable_matching(prefs_a, prefs_b)` | Gale–Shapley（受け入れ保留方式）、提案の回数 | 第3章 | `test_matching` |
| F3-L2-1 | `update_household_budget(...)` | 1 か月の家計（不足額を消さない） | 第5章 | `test_budget` |
| F3-L2-2 | `allocate_household_tasks(...)` | 作業の時間の配分（equal・time_aware・fairness、未処理の記録） | 第5章 | `test_allocation` |
| F3-L2-3 | `apply_life_event(conditions, event, t)` | イベントの期間と影響 | 第5章 | `test_events` |
| F3-L2-4 | `calculate_resilience(series, baseline, start)` | 低下・回復・未回復（None）・累積の損失 | 第6章 | `test_resilience` |
| F3-L3-1 | `simulate_household(household, events, months, strategy)` | 6.2 節の手順のシミュレーション | 第6章 | `test_simulation` |
| F3-L3-2 | `compare_strategies(scenarios, strategies, months)` | 同じシナリオでの戦略の比較と集計 | 第7章 | `test_simulation` |

### 必須の実験

| 実験 | 内容 | RQ |
| --- | --- | --- |
| 実験 1 | 推薦のベンチマーク（重みと Top-K、片側の評価と相互の評価） | RQ1・RQ3 |
| 実験 2 | マッチングのベンチマーク（Random・Greedy・Gale–Shapley、N = 10〜300） | RQ2 |
| 実験 3 | 3 種類のサービス（一対一・多対一・多対多の入口） | RQ4 |
| 実験 4 | キャリアと生活資源の形成（4 つのキャリアの戦略、200 人 × 60 か月） | RQ5 |
| 実験 2b | 短期の相性と長期の条件（2 つの重みの安定マッチングと生活のシミュレーション） | RQ9 |
| 実験 5 | 協力と時間配分（4 つの分担の方針、150 シナリオ） | RQ6 |
| 実験 6 | Resilience Challenge（5 つの準備・対応の戦略、200 シナリオ、seed を変えた感度分析） | RQ7・RQ10 |

各実験の【考察課題】（必須）に答えます。**どの結果がモデルの仮定・定義から来ているか**を区別して書きます。

## 3. 選択課題（発展ルート。少なくとも 1 つのルートを独自研究に使う）

| ルート | 関数 | Notebook | テスト |
| --- | --- | --- | --- |
| A Life | `predict_mutual_choice`・`adaptive_cooperation` | 第10章 | `test_optional` |
| B Career | `calculate_skill_gap`・`recommend_jobs`・`capacity_stable_matching` | 第8章 | `test_career` |
| C Social | `common_neighbor_score`・`recommend_connections`・`evaluate_network` | 第9章 | `test_social` |
| 共通 | `pareto_front` | 第10章 | `test_optional` |

選択課題のテストは、未実装ならスキップされます。ルートはそれぞれ独立しています。

## 4. チーム独自研究（必須）

Notebook 第11章の候補（A〜V）から選ぶか、チームで新しいテーマを提案します。**テーマはチームで決めます。**
Research Question・社会的背景・仮説・比較対象・独立変数・従属変数・統制条件・データとモデルの仮定・実装・結果・考察・限界と改善案・サービスへの応用可能性を、第11章の【記入欄】に書きます。
仮説と違う結果になっても、適切に分析・考察できれば研究の成果として認められます。自分たちの恋愛経験・家庭環境・家計・健康などを書く必要はありません。

## 5. 役割分担とチーム開発（例）

| 担当 | 内容 |
| --- | --- |
| A | Match Engine（第2・3章）と実験 1・2 |
| B | Life Quest（第5・6章）と実験 4・2b |
| C | 戦略の比較（第7章）と実験 5・6 |
| D（4 人の場合） | 選択ルート（第8〜10章）と独自研究の実装 |

- **全員が何らかの形で実装・実験に関わるようにしましょう。** 各自が `git clone` し、`.venv` は各自で作る。
- **同じ Notebook を複数人で同時に編集しない**（Git で衝突しやすい）。最初は編集の担当と統合担当者を決める。独自研究の段階では、機能ごとに `.py` や別の Notebook に分けてよい。
- main への直接 push でも、branch と Pull Request を使う方法でもかまいません（並行して作業するときは branch と Pull Request がおすすめ）。コミットする前に Notebook の実行結果を消す。

## 6. 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜3章（データ・推薦・マッチング、必須 6 関数） | 5〜7 時間 |
| 第4〜7章（3 つのサービス・Life Quest・戦略の比較、必須 6 関数と実験） | 6〜9 時間 |
| 第8〜12章（選択ルート・独自研究・まとめ） | チームの計画による |

## 7. 最終成果物

1. **Notebook**：必須 12 関数、実験 1〜6（と 2b）の結果と考察、独自研究、まとめ
2. **コード**：独自研究で追加・変更したコード（テストが成功すること）
3. **報告**（形式は教員の指示に従う）：RQ への答え、実測と仮定の区別、モデルの限界、出典
4. **Git の記録**：branch・Pull Request・コミットの履歴

## 8. 提出前チェックリスト

- [ ] 必須の 12 関数を実装し、Notebook の最後の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 実験の条件（seed・人数・シナリオの数・月数）と結果を記録した。実測と仮定を区別した
- [ ] 独自研究とまとめを書いた。データの出典を書いた
- [ ] 役割分担と、各メンバーが関わった実装・実験を、Git の履歴で説明できる
- [ ] Notebook の実行結果を消してからコミットした。個人情報・大きなデータをコミットしていない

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
