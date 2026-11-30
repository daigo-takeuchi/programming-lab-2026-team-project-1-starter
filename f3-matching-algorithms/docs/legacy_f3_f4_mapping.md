# 旧 F3・F4 と新 F3 の対応（維持・統合・移行・発展・廃止）

## 旧 F3（出会いとマッチングのアルゴリズム、starter.py 版）

| 旧 | 新 F3 | 区分 |
| --- | --- | --- |
| 参加者（興味・生活スタイル・価値観・希望条件・acceptable_candidates）、Tiny の 10 人 | 同じデータモデル・同じ 10 人（`data/tiny/participants_tiny.json`、life を追加） | 維持 |
| 希望スコア（Jaccard・1 − 差の平均・年齢の適合、本人の重み）、min_score、同点は ID 順 | `similarity_score`・`compatibility_score`・`build_preference_lists`（学生実装） | 維持（学生実装へ） |
| Random・Greedy・Gale–Shapley、Blocking pair、提案側の交換 | Random は教員提供のベースライン、Greedy・Gale–Shapley は学生実装、Blocking pair の検出は `matchbench` | 維持 |
| RQ1〜RQ3（成立率・希望条件の厳しさ・初期適合度） | RQ1〜RQ3、実験 1・2 | 維持 |
| RQ4〜RQ6・関係継続の確率モデル（一定のハザード、alpha・baseline_hazard など）、Experiment C〜F | RQ9・実験 2b（短期と長期）。関係の「解消確率」のモデルは廃止し、生活機能のシミュレーション（Life Quest）に置き換えた | 統合・廃止 |
| 数学的な安定性と関係継続の安定性の区別 | 第3章で強調 | 維持 |
| Advanced A〜F（満足度の時間変化・ストレスイベント・確率モデル・再マッチング・多目的・F4 との連携） | ストレスイベント（第6・7章、必須）、多目的（`pareto_front`、選択）、再マッチング・確率モデルは独自研究の候補 | 移行・発展 |
| Notebook 6 冊（Colab 向け） | 統合 Notebook 1 冊 | 置き換え |

## 旧 F4（パートナーシップの安定性と意思決定、F4 の教材は**変更していない**）

| 旧 F4 | 新 F3 | 区分 |
| --- | --- | --- |
| RQ1 家事分担の公平性（50:50・労働時間に応じる・所得に応じる・一方に集中） | RQ6、`allocate_household_tasks`（equal・time_aware・fairness）、実験 5 | 統合 |
| RQ2 経済的負担の分担 | 世帯の家計（`update_household_budget`）。2 人の負担の分け方の比較は独自研究の候補 D | 一部を統合 |
| RQ3 コミュニケーション | 協力と意思（`adaptive_cooperation`、選択） | 発展 |
| RQ4 意思決定の戦略（Fixed・Greedy・Fairness-aware・Adaptive） | 戦略（`lifeenv.STRATEGIES`・`ALLOCATION_STRATEGIES`）と `compare_strategies` | 統合 |
| RQ5 外部ストレス（所得の減少・労働時間の増加・家事負担の増加・生活費の増加） | イベント（`apply_life_event`）、実験 6 | 統合 |
| RQ6 短期の満足度と長期の継続 | RQ9・RQ10、生活機能とレジリエンス | 統合 |
| 満足度・関係継続の確率モデル | 廃止（満足度を合成するのではなく、家計・作業・自由時間・消費の個別の指標と生活機能を出力） | 廃止 |
| Advanced A 繰り返しゲーム・B 強化学習・C 動的ストレス | 協力の戦略（選択）、AI Agent・強化学習は独自研究の候補 T、動的ストレスは必須のイベント | 発展 |

## F1 との違い

F1 は 1 人・1 世帯の長期の家計設計（生涯所得・住宅・世代間移転）を詳しく扱う。新 F3 は、**複数の主体の相互選択・協力・共同適応**（マッチング、分担、危機への対応の比較）を中心にし、家計は月単位の簡略なモデルにとどめる。公開統計の一部（賃金・家計）は F1 が取得したものを抜き出して使っている（F1 は変更していない）。
