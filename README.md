# Programming Lab 2026 — Team Project 1 Starter Repositories

## 1. プロジェクト全体の概要

Programming Lab 2026 の Team Project 1 で使う starter code（研究の出発点となるコード一式）を、1 つのリポジトリにまとめたものです。
各トピックは独立したサブディレクトリになっていて、それぞれに `README.md`・Python コード・`tests/`（unittest）があります。一部のトピックには Google Colab 用の Notebook（`notebooks/`）とサンプルデータ（`data/`）もあります。

## 2. 授業の目的

- 探索・ソート・スタック・キュー・再帰などの基本的なアルゴリズムとデータ構造を、身近な問題や社会の課題に応用する。
- 2 種類以上のアルゴリズムを同じ条件で実装・比較し、計算量と実測結果にもとづいて評価する。
- GitHub を使ったチーム開発と、研究成果の発表を経験する。

## 3. Starter Repository の使い方

1. 担当するトピックのディレクトリと `README.md` を確認する。
2. 教科書サンプルコードが必要なトピックでは、各自でダウンロードして `textbook/` に配置する（9〜11 章）。
3. `starter.py` と unittest が動くことを確認する。
4. `README.md` の研究課題・TODO に沿って研究を進める。

## 4. トピック一覧

### Team A：基本アルゴリズム

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| A1 | 線形探索と二分探索の性能比較 | `a1-search-algorithms/` | 線形探索・二分探索・探索回数・ソートを含めた探索戦略と損益分岐点（統合 Notebook [`A1_search_algorithms_starter.ipynb`](a1-search-algorithms/A1_search_algorithms_starter.ipynb)） | [README](a1-search-algorithms/README.md) |
| A2 | 基本的なソートアルゴリズムの性能比較 | `a2-sorting-algorithms/` | バブル・選択・挿入・マージ・クイックソート、操作回数・安定性・補助メモリ（統合 Notebook [`A2_sorting_algorithms_starter.ipynb`](a2-sorting-algorithms/A2_sorting_algorithms_starter.ipynb)） | [README](a2-sorting-algorithms/README.md) |
| A3 | スタックの実装方式と処理性能の比較 | `a3-stack-implementations/` | 固定長スタック（リスト）・deque 版スタック | [README](a3-stack-implementations/README.md) |
| A4 | キューの実装方式と処理性能の比較 | `a4-queue-implementations/` | 固定長キュー（リングバッファ）・deque 版キュー | [README](a4-queue-implementations/README.md) |

**A1 について：** A1「線形探索と二分探索の性能比較」は、1 つの Notebook（[`a1-search-algorithms/A1_search_algorithms_starter.ipynb`](a1-search-algorithms/A1_search_algorithms_starter.ipynb)）で進める自己完結型の教材です。教科書のサンプルコードは不要です。
学生は Notebook の中で、探索回数つきの線形探索・二分探索、二分探索の最悪の探索回数、多数の探索の集計、ソートを含めた探索戦略の総時間と損益分岐点（必須 6 関数）を実装し、
理論値と実測値の比較・データ条件による違い・探索戦略の比較を行います。lower/upper bound・範囲検索・補間探索・ジャンプ探索は選択課題、チーム独自開発は必須です。

**A2 について：** A2「基本的なソートアルゴリズムの性能比較」は、1 つの Notebook（[`a2-sorting-algorithms/A2_sorting_algorithms_starter.ipynb`](a2-sorting-algorithms/A2_sorting_algorithms_starter.ipynb)）で進める自己完結型の教材です。教科書のサンプルコードは不要です。
学生は Notebook の中で、バブル・選択・挿入ソート（Level 1、必須 3 関数）と、merge・マージソート・partition（Lomuto）・クイックソート（Level 2、必須 4 関数）を**自分で実装**し、
データ数 N と実行時間、入力データの特性（ランダム・整列済み・逆順・ほぼ整列済み・重複が多い・すべて同じ値）、比較回数・書き込み回数と理論計算量、安定性と補助メモリ、Python 標準のソートとの比較の 5 つの実験を行います。
比較回数・書き込み回数は教員提供のモジュールが自動で数えます。ヒープ・シェル・計数・3-way クイックソートは選択課題、チーム独自の研究（候補 A〜J）は必須です。
A1 が探索、C5 が商品データの管理を扱うのに対し、A2 はソートアルゴリズムそのもの（動作原理・計算量・入力の特性・安定性・メモリ）を詳しく比べます。
始め方は [A2 の README](a2-sorting-algorithms/README.md)、課題は [TASKS.md](a2-sorting-algorithms/TASKS.md) を読んでください。

### Team B：パズル・問題解決

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| B1 | ルービックキューブの解法アルゴリズムと計算量の比較 | `b1-rubiks-cube-solving/` | 状態空間探索（BFS・深さ制限付き DFS・双方向 BFS）、キュー・スタック・ハッシュ（統合 Notebook [`B1_rubiks_cube_starter.ipynb`](b1-rubiks-cube-solving/B1_rubiks_cube_starter.ipynb)） | [README](b1-rubiks-cube-solving/README.md) |
| B2 | ジグソーパズルの解法と計算量 | `b2-jigsaw-puzzle-solving/` | 全探索・バックトラッキング・Greedy 法 | [README](b2-jigsaw-puzzle-solving/README.md) |

**B1 について：** B1「ルービックキューブの解法アルゴリズムと計算量の比較」は、1 つの Notebook（[`b1-rubiks-cube-solving/B1_rubiks_cube_starter.ipynb`](b1-rubiks-cube-solving/B1_rubiks_cube_starter.ipynb)）を中心に進める自己完結型の教材です。
3×3×3 キューブのモデル（状態・回転操作・スクランブル・表示）は教員が提供し、学生は `search.py` に完成判定・状態キー・次の状態の生成・経路の復元・**BFS**（Level 1、必須）と、**深さ制限付き DFS**・深さごとの状態数（Level 2、必須）、双方向 BFS（Level 2、選択）を実装します。

学習の流れは、① Level 0（提供コードで状態と回転を理解）→ ② Level 1（BFS まで）→ ③ Level 2（DFS・性能の比較・状態数と計算量の分析）→ ④ Level 3（A*・IDA*・ヒューリスティックなどから選択）とチーム独自開発 → ⑤ 発表 です。
**教科書サンプルコードは不要です**（標準ライブラリだけで動きます）。始め方は [B1 の README](b1-rubiks-cube-solving/README.md)、課題は [TASKS.md](b1-rubiks-cube-solving/TASKS.md) を読んでください。

### Team C：情報・セキュリティ・システム

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| C1 | サイバー攻撃の検出 ― ネットワーク・Web・API・システムを対象としたセキュリティ監視システムの開発 | `c1-web-attack-detection/` | 探索・集計（リスト・辞書・集合）、文字列処理、閾値による検出 | [README](c1-web-attack-detection/README.md) |
| C2 | サイバー攻撃・障害に強いネットワーク構造の設計 | `c2-network-resilience/` | BFS・DFS・連結成分、障害シミュレーション（統合 Notebook [`C2_network_resilience_starter.ipynb`](c2-network-resilience/C2_network_resilience_starter.ipynb)） | [README](c2-network-resilience/README.md) |
| C3 | RSA 暗号の仕組みと計算量 | `c3-rsa-cryptography/` | ユークリッドの互除法・拡張ユークリッド法・べき乗剰余 | [README](c3-rsa-cryptography/README.md) |
| C4 | ブロックチェーンの仕組みと計算量 | `c4-blockchain-algorithms/` | SHA-256・ハッシュチェーン・改ざん検出・Proof of Work・Merkle Tree（統合 Notebook [`C4_blockchain_starter.ipynb`](c4-blockchain-algorithms/C4_blockchain_starter.ipynb)） | [README](c4-blockchain-algorithms/README.md) |
| C5 | EC サイトの商品検索・在庫管理 | `c5-ecommerce-search-inventory/` | 線形探索・二分探索・dict（ハッシュ表）の索引・条件検索・価格順の並べ替え・在庫更新と索引の維持（統合 Notebook [`C5_ec_search_inventory_starter.ipynb`](c5-ecommerce-search-inventory/C5_ec_search_inventory_starter.ipynb)） | [README](c5-ecommerce-search-inventory/README.md) |

**C1 について：** C1 は、5 つのサブトピックを 1 つの Notebook（[`c1-web-attack-detection/C1_cybersecurity_starter.ipynb`](c1-web-attack-detection/C1_cybersecurity_starter.ipynb)）にまとめた教材です。**チームは担当する 1 テーマだけ**に取り組みます。

- C-1A：ネットワーク探索・異常通信の検出
- C-1B：不正認証・アカウント悪用の検出
- C-1C：Web・APIへの不正アクセスの検出
- C-1D：不正操作・システム改変の検出
- C-1E：情報流出・異常データ転送の検出

学習の流れは、① 基本プログラムの完成（Level 1、必須）→ ② アルゴリズム・検出方法の改良（Level 2、推奨）→ ③ チーム独自の機能開発（必須）→ ④ 評価・成果発表 です。
始め方は [C1 の README](c1-web-attack-detection/README.md)、課題と評価は [TASKS.md](c1-web-attack-detection/TASKS.md) を読んでください。Level 1・2 は Python の標準ライブラリだけで動き、教科書サンプルコードは不要です。

**C2 について：** C2「サイバー攻撃・障害に強いネットワーク構造の設計」（Network Resilience）は、1 つの Notebook（[`c2-network-resilience/C2_network_resilience_starter.ipynb`](c2-network-resilience/C2_network_resilience_starter.ipynb)）で進める自己完結型の教材です。
ネットワークをグラフとして表し、ノード・エッジの障害で接続性がどう低下するか、どの構造が障害に強いか、どう回復させるとよいかを、合成ネットワークでシミュレーションします（C1 の攻撃検出とは別の課題です）。
学生は Notebook の中で、隣接リスト・次数・**BFS・DFS**・連結成分・最大連結成分・ノード/エッジの除去（Level 1、必須）と、ランダム障害と次数の大きいノードの障害（標的型の抽象モデル）の順番・耐障害性の指標・障害の曲線（Level 2、必須 4 関数）を実装し、ネットワーク構造の比較と Benchmark を行います。エッジ障害・グラフの要約などは選択課題です。

学習の流れは、① Level 0（小さなネットワークで理解）→ ② Level 1（探索と連結成分）→ ③ Level 2（障害シミュレーションと構造の比較）→ ④ チーム独自開発（必須）と Level 3（回復・冗長経路・重要ノードなどから選択）→ ⑤ 発表 です。
**教科書サンプルコードは不要です**（必要なパッケージは ipykernel と matplotlib だけ）。始め方は [C2 の README](c2-network-resilience/README.md)、課題は [TASKS.md](c2-network-resilience/TASKS.md) を読んでください。

**C4 について：** C4「ブロックチェーンの仕組みと計算量」は、1 つの Notebook（[`c4-blockchain-algorithms/C4_blockchain_starter.ipynb`](c4-blockchain-algorithms/C4_blockchain_starter.ipynb)）で進める自己完結型の教材です。
ブロックチェーンを暗号資産としてではなく、データの整合性を確かめるデータ構造として扱い、すべてローカルの合成データでシミュレーションします。
学生は Notebook の中で、ブロックのハッシュ計算・チェーンの構築と検証・改ざん箇所の検出（Level 1、必須）と、**Proof of Work**（条件・上限付きのマイニング・検証）と Merkle Root（Level 2、必須）を実装し、
改ざん検出の実験、PoW の難易度と計算コスト（理論値 16ᵈ との比較）、Merkle Tree の計算量（Root の構築 O(N) と包含証明の検証 O(log N)）の比較、検証時間の Benchmark を行います。Merkle Proof などは選択課題、チーム独自開発は必須です。
**教科書サンプルコードは不要です**（必要なパッケージは ipykernel と matplotlib だけ）。始め方は [C4 の README](c4-blockchain-algorithms/README.md)、課題は [TASKS.md](c4-blockchain-algorithms/TASKS.md) を読んでください。

**C5 について：** C5「EC サイトの商品検索・在庫管理」は、1 つの Notebook（[`c5-ecommerce-search-inventory/C5_ec_search_inventory_starter.ipynb`](c5-ecommerce-search-inventory/C5_ec_search_inventory_starter.ipynb)）で進める自己完結型の教材です。
架空の商品データ（合成データ）を list・ソート済み list・dict の 3 つの方式で管理し、「検索と在庫更新が繰り返される EC サイトでは、どのデータ構造とアルゴリズムの組み合わせが、正確性と処理効率の両面から適切か」を調べます（Web 画面・決済は作りません）。
学生は Notebook の中で、商品IDの線形探索・ソート済みの索引と二分探索・dict の索引・カテゴリ検索・入荷・販売（Level 1、必須 7 関数）と、価格帯検索・価格順の並べ替え・低在庫の抽出・ソート済みの索引への挿入と削除・リストからの削除・商品情報の更新（Level 2、必須 7 関数）を実装し、
商品数と検索時間、検索の成功率、索引の構築コストと検索回数による総コスト、更新（在庫・登録・削除）のコスト、検索と更新が混ざった業務（Read-heavy・Balanced・Update-heavy）の 5 つの実験を行います。商品名の部分一致・カテゴリ別の索引・複数条件の検索・カートの一括購入は選択課題、チーム独自の研究は必須です。
A1 が探索アルゴリズムそのものを調べるのに対し、C5 は探索を商品データの管理に使い、更新と索引の維持のコストを含めて比べます。
**教科書サンプルコードは不要です**（必要なパッケージは ipykernel と matplotlib だけ）。始め方は [C5 の README](c5-ecommerce-search-inventory/README.md)、課題は [TASKS.md](c5-ecommerce-search-inventory/TASKS.md) を読んでください。

### Team D：社会インフラ・最適化

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| D1 | 携帯電話基地局・アンテナの最適配置 | `d1-cell-tower-placement/` | 全探索・Greedy 法 | [README](d1-cell-tower-placement/README.md) |
| D2 | 配送ルートの最適化 | `d2-delivery-route-optimization/` | 全探索・最近傍法・2-opt・Dijkstra 法、時間指定・容量（統合 Notebook [`D2_delivery_route_optimization_starter.ipynb`](d2-delivery-route-optimization/D2_delivery_route_optimization_starter.ipynb)） | [README](d2-delivery-route-optimization/README.md) |
| D3 | 東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索 | `d3-earthquake-route-planning/` | BFS・Dijkstra 法・A*・Bellman–Ford 法の比較、交通規制とリスクを考えた経路・動的な再計画（統合 Notebook [`D3_earthquake_route_planning_starter.ipynb`](d3-earthquake-route-planning/D3_earthquake_route_planning_starter.ipynb)） | [README](d3-earthquake-route-planning/README.md) |

**D2 について：** D2「配送ルートの最適化」（Delivery Route Optimization）は、1 つの Notebook（[`d2-delivery-route-optimization/D2_delivery_route_optimization_starter.ipynb`](d2-delivery-route-optimization/D2_delivery_route_optimization_starter.ipynb)）で進める自己完結型の教材です。教科書のサンプルコードは不要で、必須の課題・実験はインターネットに接続せずに実行できます。
距離行列・全探索・最近傍法・2-opt・Dijkstra 法・時間指定・積載容量を実装し（必須 10 関数）、Synthetic data と実データ（米国の Amazon の実配送ルート〔CC BY-NC 4.0〕、東京都中央区 日本橋周辺の実道路〔OpenStreetMap、ODbL〕に架空の注文を置く Tokyo Delivery Challenge）で、正しさ・計算時間・解の品質を比べます。
発展ルートでは、フードデリバリーと動的な注文、ドローン（実測飛行のエネルギー）、レストランの配膳ロボット・複数車両を選べます。チーム独自の研究は必須です。日本国内の実配送の記録は、公開されていて再配布できるものが見つからなかったため含まれていません。
始め方は [D2 の README](d2-delivery-route-optimization/README.md)、課題は [TASKS.md](d2-delivery-route-optimization/TASKS.md) を読んでください。

**D3 について：** D3「東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索」は、1 つの Notebook（[`d3-earthquake-route-planning/D3_earthquake_route_planning_starter.ipynb`](d3-earthquake-route-planning/D3_earthquake_route_planning_starter.ipynb)）で進める自己完結型の教材です（副題：首都直下地震を想定した交通ネットワーク・避難経路・動的再計画）。教科書のサンプルコードは不要で、必須の課題・実験はインターネットに接続せずに実行できます。
東京都区部の実在の主要道路（OpenStreetMap、ODbL）と鉄道（国土数値情報 N02、CC BY 4.0）、警視庁が公表している大震災発生時の交通規制を教材の作成者が構造化した規則を使い、BFS・Dijkstra 法・道路閉塞・移動手段ごとの交通規制・リスク調整・再計画を実装して比べます（必須 10 関数）。閉塞・リスクは教育用の Synthetic なシナリオで、過去の災害の観測データは含まれていません。
**教育・研究用のシミュレーションであり、実際の災害時の避難ナビゲーションや安全の判断には使えません。** 始め方は [D3 の README](d3-earthquake-route-planning/README.md)、課題は [TASKS.md](d3-earthquake-route-planning/TASKS.md) を読んでください。

### Team E：AI・計算・ロボティクス

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| E1 | 自律移動ロボットの経路探索アルゴリズム | `e1-robot-path-planning/` | Occupancy Grid・Configuration Space・線分の衝突判定・BFS・Dijkstra 法・A*、研究ルート別に RRT・RRT*／動的な再計画／ユニサイクルと経路の追従（統合 Notebook [`E1_robot_path_planning_starter.ipynb`](e1-robot-path-planning/E1_robot_path_planning_starter.ipynb)） | [README](e1-robot-path-planning/README.md) |
| E2 | CPU・GPU・TPU による計算性能とアルゴリズムの関係 | `e2-computing-performance/` | スタック・キュー・線形探索・二分探索・BFS・DFS・基本ソート 6 種・Reduction・行列積・時間計算量と領域計算量・CPU/GPU の実測、研究ルート別に行列積とブロック化／疎行列とグラフ／Scan と動的計画法／メモリアクセス（統合 Notebook [`E2_cpu_gpu_computational_complexity_starter.ipynb`](e2-computing-performance/E2_cpu_gpu_computational_complexity_starter.ipynb)） | [README](e2-computing-performance/README.md) |
| E3 | 神経回路モデリング — ANN・SNN 比較と Spiking Manifesto の実装 | `e3-ann-snn-comparison/` | ANN の層・LIF ニューロン・スパイクのイベント表現・Spiking Manifesto 型の anchor pair の比較と Look-Up Table、研究ルート別に複数の LUT と量子化／疎なスパイク伝達／Hopfield ネットワーク／Reservoir computing（統合 Notebook [`E3_spiking_neural_network_starter.ipynb`](e3-ann-snn-comparison/E3_spiking_neural_network_starter.ipynb)） | [README](e3-ann-snn-comparison/README.md) |

### Team F：自由研究

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| F1 | キャリア・ライフイベント・世代間資源継承の意思決定と最適化（4 テーマから 1 つを選ぶ：F-1A キャリア選択・教育投資と生涯所得／F-1B 家族形成・子育て・介護と資源配分／F-1C 住宅取得・居住選択と長期家計設計／F-1D 世代間資源継承と次世代の生活設計） | `f1-career-income-optimization/` | 年次シミュレーション・累積和、線形探索・二分探索、全探索、ソート（統合 Notebook [`F1_life_planning_starter.ipynb`](f1-career-income-optimization/F1_life_planning_starter.ipynb)） | [README](f1-career-income-optimization/README.md) |
| F2 | 資産形成と早期リタイア（FIRE）のシミュレーション | `f2-financial-independence/` | シミュレーション・線形探索・ソート | [README](f2-financial-independence/README.md) |
| F3 | 出会いとマッチングのアルゴリズム ― AI・推薦システム・ソーシャルネットワーク | `f3-matching-algorithms/` | 類似度・Top-K 推薦・Greedy 法・Gale–Shapley 法・モンテカルロ法、グラフ（統合 Notebook [`F3_matching_recommender_starter.ipynb`](f3-matching-algorithms/F3_matching_recommender_starter.ipynb)） | [README](f3-matching-algorithms/README.md) |
| F4 | パートナーシップの安定性と意思決定 | `f4-partnership-simulation/` | Greedy 法・シミュレーション・モンテカルロ法 | [README](f4-partnership-simulation/README.md) |
| F5 | 自由テーマによるアルゴリズム研究 | `f5-open-research-project/` | チームが選ぶ。統合 Starter v1.0 はチームの研究テーマ「生成 AI を用いた自然言語指示に基づくロボット動作計画と安全な実行制御」用：ルールベース・編集距離・TF-IDF、テンプレート・BFS・Dijkstra 法、動作系列の検証（統合 Notebook [`F5_generative_ai_robotics_starter.ipynb`](f5-open-research-project/F5_generative_ai_robotics_starter.ipynb)） | [README](f5-open-research-project/README.md) |

**F1 について：** F1「キャリア・ライフイベント・世代間資源継承の意思決定と最適化」（Decision-Making and Optimization of Career Paths, Life Events, and Intergenerational Resource Transfer）は、4 つのテーマを 1 つの Notebook（[`f1-career-income-optimization/F1_life_planning_starter.ipynb`](f1-career-income-optimization/F1_life_planning_starter.ipynb)）にまとめた教材です。全 4 テーマが同じ Notebook を使い、**チームは 4 テーマのうち 1 テーマだけ**に取り組みます。

- F-1A：キャリア・生涯所得
- F-1B：家族・所得・時間配分
- F-1C：住宅選択
- F-1D：世代間資源移転

学習の流れは、① Level 1（基本実装、必須）→ ② Level 2（探索・ソートによる改良、推奨）→ ③ チーム独自の機能開発（必須）→ ④ 動作確認・性能評価・考察・発表 です。
データは教材用の人工データと、公開統計（e-Stat）を加工したデータを使います（公開統計がなくても Level 1・2 は実行できます）。
始め方は [F1 の README](f1-career-income-optimization/README.md)、課題と評価は [TASKS.md](f1-career-income-optimization/TASKS.md) を読んでください。


**F3 について：** F3「出会いとマッチングのアルゴリズム ― AI・推薦システム・ソーシャルネットワーク」（Matching Algorithms: AI, Recommender Systems and Social Networks）は、1 つの Notebook（[`f3-matching-algorithms/F3_matching_recommender_starter.ipynb`](f3-matching-algorithms/F3_matching_recommender_starter.ipynb)）で進める自己完結型の教材です。教科書のサンプルコードは不要です。
恋愛・結婚マッチング、就職・転職サービス、SNS などで使われる推薦・相互選択のアルゴリズム（類似度・Top-K 推薦・希望順位・Greedy・Gale–Shapley）を実装し、適合性・成立率・安定性・計算量を比べます（必須 12 関数）。
さらに、公開統計（賃金構造基本統計調査・家計調査・社会生活基本調査）で校正したシミュレーション Life Quest で、マッチング後のキャリア・家計・時間配分・協力・ストレスイベントへのレジリエンスを、同じ条件の複数の試行で比べます。
発展ルートでは、O*NET の技能データによる求人推薦と採用枠つきのマッチング（Career Match）、SNS のつながりの推薦とネットワークの評価（Social Connect）、相互選択の予測・多目的最適化を選べます。チーム独自の研究は必須です。
F4「パートナーシップの安定性と意思決定」の家事分担・外部ストレス・意思決定の戦略の一部を、Life Quest として発展的に統合しています。F4 は独立した研究トピックとして存続し、協力行動・信頼の形成・ゲーム理論・共同の意思決定・適応的な戦略を、F3 より詳しく研究するトピックと位置づけています。F1 が 1 人・1 世帯の長期の家計設計を扱うのに対し、F3 は複数の主体の相互選択・協力・共同適応を中心にします。
始め方は [F3 の README](f3-matching-algorithms/README.md)、課題は [TASKS.md](f3-matching-algorithms/TASKS.md) を読んでください。

## 4.1 トピック別の難易度・作業負荷の目安

各トピックの starter code と研究課題（Core Research）をもとに、難易度と作業負荷の目安を ★1〜5 で示します。テーマ選びの参考にしてください。

- **概念難易度**：研究内容を理解するのに必要な数学・アルゴリズム・モデルの知識の難しさ
- **実装難易度**：配布された starter code から Core Research を完成させるまでに、自分たちで書くコードの難しさ
- **総合負荷**：調査・実装・実験・分析・発表準備まで含めた、Core Research 全体の作業量

| Topic | 研究テーマ | 概念難易度 | 実装難易度 | 総合負荷 |
|---|---|---|---|---|
| A1 | 線形探索と二分探索の性能比較 ※7 | ★★☆☆☆ | ★★☆☆☆ | ★★★☆☆ |
| A2 | 基本的なソートアルゴリズムの性能比較 ※9 | ★★☆☆☆ | ★★★☆☆ | ★★★☆☆ |
| A3 | スタックの実装方式と処理性能の比較 | ★☆☆☆☆ | ★★☆☆☆ | ★★☆☆☆ |
| A4 | キューの実装方式と処理性能の比較 | ★★☆☆☆ | ★★☆☆☆ | ★★☆☆☆ |
| B1 | ルービックキューブの解法アルゴリズムと計算量の比較 ※4 | ★★★★☆ | ★★★☆☆ | ★★★☆☆ |
| B2 | ジグソーパズルの解法と計算量 | ★★★☆☆ | ★★★☆☆ | ★★★☆☆ |
| C1 | サイバー攻撃の検出（担当する 1 テーマ）※3 | ★★☆☆☆ | ★★☆☆☆ | ★★★☆☆ |
| C2 | サイバー攻撃・障害に強いネットワーク構造の設計 ※5 | ★★★☆☆ | ★★★☆☆ | ★★★☆☆ |
| C3 | RSA 暗号の仕組みと計算量 | ★★★★☆ | ★★☆☆☆ | ★★★☆☆ |
| C4 | ブロックチェーンの仕組みと計算量 ※6 | ★★★☆☆ | ★★★☆☆ | ★★★☆☆ |
| C5 | EC サイトの商品検索・在庫管理 ※8 | ★★☆☆☆ | ★★★☆☆ | ★★★☆☆ |
| D1 | 携帯電話基地局・アンテナの最適配置 | ★★★☆☆ | ★★☆☆☆ | ★★★☆☆ |
| D2 | 配送ルートの最適化 ※11 | ★★★☆☆ | ★★★☆☆ | ★★★☆☆ |
| D3 | 東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索 ※12 | ★★★★☆ | ★★★☆☆ | ★★★★☆ |
| E1 | 自律移動ロボットの経路探索アルゴリズム ※13 | ★★★★☆ | ★★★☆☆ | ★★★★☆ |
| E2 | CPU・GPU・TPU による計算性能とアルゴリズムの関係 ※14 | ★★★★☆ | ★★★★☆ | ★★★★☆ |
| E3 | 神経回路モデリング — ANN・SNN 比較と Spiking Manifesto の実装 ※15 | ★★★★☆ | ★★★☆☆ | ★★★★☆ |
| F1 | キャリア・ライフイベント・世代間資源継承の意思決定と最適化（担当する 1 テーマ） | ★★☆☆☆ | ★★☆☆☆ | ★★★☆☆ |
| F2 | 資産形成と早期リタイア（FIRE）のシミュレーション | ★★☆☆☆ | ★☆☆☆☆ | ★★★☆☆ |
| F3 | 出会いとマッチングのアルゴリズム ― AI・推薦システム・ソーシャルネットワーク ※10 | ★★★☆☆ | ★★★☆☆ | ★★★★☆ |
| F4 | パートナーシップの安定性と意思決定 | ★★★★☆ | ★★☆☆☆ | ★★★★★ |
| F5 | 自由テーマによるアルゴリズム研究 ※1 | ★★★★☆ | ★★★☆☆ | ★★★★☆ |
| G1 | 国家・世界経済の成長と資源配分の最適化 ※2 | ★★★★☆ | ★★☆☆☆ | ★★★★★ |
| G2 | 国際紛争の抑止と協調戦略のシミュレーション ※2 | ★★★★★ | ★★☆☆☆ | ★★★★★ |

※1 F5 は自由テーマです。表の値は、統合 Starter v1.0（チームの研究テーマ「生成 AI を用いた自然言語指示に基づくロボット動作計画と安全な実行制御」）の場合で、共通必須コアの 7 関数（命令の正規化・ルールベースの解釈・解釈の評価・BFS・Dijkstra 法・経路の復元・動作系列の検証）・実験 C1〜C5 と、選んだ研究ルート（A 言語・B 計画・E 運動制御・F ニューロモルフィック）の必須の関数と比較実験（1 ルートで合計 11〜15 関数、参照実装 約 260〜320 行）・チーム独自の研究（必須）を基準にしています。自然言語の解釈から運動制御までの階層・二層の安全検証・（E・F）制御器と神経回路の計算資源の理解が必要なため、概念難易度を ★★☆☆☆〜 から ★★★★☆ に上げています（実装難易度 ★★★☆☆・総合負荷 ★★★★☆ はそのまま）。Route E と F の両方（18 関数）は選択の発展構成で、ライブの LLM・MuJoCo・実機の導入の負荷は含めません。ほかのテーマを選ぶ場合の難易度は、テーマによって変わります（2026-12-01 教員承認）。
※2 G1・G2 は補遺トピックです（14 章）。
※3 C1 は Core Research の代わりに、Level 1（必須）とチーム独自の機能開発（必須）を基準にしています。5 テーマのどれを選んでも、作業量はほぼ同じになるように作っています。
※4 B1 は Core Research の代わりに、Level 1（BFS までの 5 関数）と Level 2 の必須課題（深さ制限付き DFS・深さごとの状態数・性能の比較）を基準にしています。
※5 C2 は Core Research の代わりに、Level 1（10 関数）・Level 2 の必須 4 関数・チーム独自開発（必須）を基準にしています。
※6 C4 は Core Research の代わりに、必須の 12 関数（ハッシュチェーン 8・Proof of Work 3・Merkle Root 1）・改ざん検出実験・PoW と Merkle Tree の計算量の比較・チーム独自開発（必須）を基準にしています。
※7 A1 は、基本的な探索アルゴリズムの概念・実装難易度は比較的低いが、前処理（ソート）を含む性能比較、損益分岐点の分析、独自の研究仮説による開発を必須とするため、総合負荷を中程度としています。
※8 C5 は Core Research の代わりに、必須の 14 関数（Level 1 の 7・Level 2 の 7）・実験 1〜5・チーム独自の研究（必須）を基準にしています。探索の概念は基本的ですが、改訂で商品の登録・削除とソート済みの索引の維持、失敗したときにデータを変えない在庫更新を必須にしたため、実装難易度を ★★☆☆☆ から ★★★☆☆ に上げています（2026-11-30 教員承認）。
※9 A2 は Core Research の代わりに、必須の 7 関数（Level 1 の 3・Level 2 の 4）・実験 1〜5・チーム独自の研究（必須）を基準にしています。改訂でマージソート・クイックソート（再帰と分割統治）の実装、操作回数・安定性・補助メモリの実験、独自研究を必須にしたため、実装難易度と総合負荷を ★★☆☆☆ から ★★★☆☆ に上げています（2026-11-30 教員承認）。
※10 F3 は Core Research の代わりに、必須の 12 関数（推薦・マッチング 6、Life Quest 4、統合 2）・実験 1〜6（と 2b）・チーム独自の研究（必須、Life・Career・Social の発展ルートから選ぶ）を基準にしています。改訂で数理モデル（関係継続の確率モデル）を中心とする構成から、推薦・マッチングの実装と生活のシミュレーションを中心とする構成に変えたため、概念難易度を ★★★★☆ から ★★★☆☆ に下げ、実装難易度を ★★☆☆☆ から ★★★☆☆ に上げています。総合負荷は、実験と独自研究の範囲が広いため ★★★★☆ のままとしています（2026-12-01 教員承認）。
※11 D2 は Core Research の代わりに、必須の 10 関数（距離・ルート評価・最近傍法・全探索・2-opt・Dijkstra 法・経路の復元・時刻表・容量）・実験 1〜5（Synthetic・日本橋の実道路・Amazon の実配送）・チーム独自の研究（必須、フードデリバリー・ドローン・配膳ロボット・複数車両などから選ぶ）を基準にしています。改訂で Dijkstra 法・時間指定・容量を必須にし、独自研究を必須にした一方、性能比較の実験のコードは教材が用意するようにしたため、総合負荷を ★★★★☆ から ★★★☆☆ にしています（概念・実装は ★★★☆☆ のまま。2026-12-01 教員承認）。
※12 D3 は Core Research の代わりに、必須の 12 関数（BFS・Dijkstra 法・経路の復元とコスト・A*・Bellman–Ford 法・道路閉塞・交通規制・リスク調整・目的地の選択・再計画・戦略の評価）・実験 1〜8（4 手法の比較、東京都区部の実道路と警視庁の交通規制をもとにした規則の Tokyo Earthquake Challenge、東京湾岸詳細道路ネットワークの Tokyo Waterfront Earthquake Challenge を含む）・チーム独自の研究（必須）を基準にしています。2026-12-01 の改訂（学生の希望による Bellman–Ford 法の追加と A* の必須化。Bellman–Ford 法は 50 ノード以下の人工のグラフだけで使う）で、必須の関数が 10 から 12 に、必須の参照実装が約 120 行から約 190 行に、必須の実験が 6 から 8 に増えました。4 手法の比較・徒歩のネットワーク（Strict・Proxy）の解釈・災害時の再計画の理解が必要なため、概念難易度を ★★★☆☆ から ★★★★☆、総合負荷を ★★★☆☆ から ★★★★☆ にしています（実装難易度は ★★★☆☆ のまま。選択の RQ11 は必須の負荷に含めない。2026-12-01 教員承認）。
※13 E1 は Core Research の代わりに、統合 Starter v1.0 の共通必須コア 8 関数（近傍・障害物の膨張（Configuration Space）・線分の衝突判定・経路の復元・BFS・Dijkstra 法・A*・経路の評価）・実験 C1〜C5 と、選んだ研究ルート（A：RRT・RRT*、B：動的な再計画、C：ユニサイクルと経路の追従）の必須の関数と比較実験（1 ルートで合計 12〜14 関数、参照実装 約 230〜310 行）・チーム独自の研究（必須）を基準にしています。座標系・ロボットの大きさ・連続空間の衝突判定・ヒューリスティックの許容性・サンプリングに基づく計画・観測と再計画・運動学の制約の理解が必要なため、概念難易度を ★★★☆☆ から ★★★★☆、実装難易度を ★★☆☆☆ から ★★★☆☆、総合負荷を ★★★☆☆ から ★★★★☆ に上げています。全ルートの実装は求めません。Route D（2 リンクのアーム）と平滑化・Pareto 分析は選択の発展で、実機・外部のシミュレータは扱いません（2026-12-02 教員承認）。
※14 E2 は Core Research の代わりに、統合 Starter v1.0 の共通必須 18 課題（スタック・キュー・線形探索・二分探索・グラフの表現・BFS・DFS・基本ソート 6 種〔Bubble・Selection・Insertion・Merge・Quick・Heap〕・Reduction 2 種・行列積・演算量の見積もり・Roofline）・実験 C1〜C10 と、選んだ研究ルート（A：行列積のブロック化と畳み込み、B：疎行列とグラフ、C：Scan と動的計画法、D：メモリアクセスとデータ配置）の必須の 4〜5 課題（1 チームで合計 22〜23 課題、参照実装 約 390〜410 行）・チーム独自の研究（必須）を基準にしています。時間計算量と領域計算量に加えて、CPU と GPU の計算の特性（並列性・メモリ帯域・転送）と実測の性能の比較（同じセッションの中での比較、初回と 2 回目以降・同期・転送の区別）の理解が必要なため、概念・実装・総合をいずれも ★★★★☆ にしています。性能評価は Google Colab を標準とし、GPU が使えない場合も必須の課題は CPU で進められます（GPU の実験は理由を表示してスキップ）。GPU が CPU より速いことは評価の条件にしません。Route E（量子計算・SNN）は発展の任意、GCP は学科の許可制による任意の発展です（2026-12-02 教員承認）。
※15 E3 は Core Research の代わりに、統合 Starter v1.0 の共通必須 9 関数（ANN の全結合層・LIF ニューロンの 1 ステップ・密な表とイベント列の相互変換・発火の順序・anchor pair の比較・ビット列から番号・LUT の行の選択・潜時の変換）・実験 C1〜C5 と、選んだ研究ルート（A：Spiking Manifesto 型の複数の LUT と量子化、B：疎なスパイク伝達とイベント駆動の計算量、C：Hopfield ネットワークと連想記憶、D：Reservoir computing と時系列の読み出し）の必須の 4〜5 関数（1 チームで合計 13〜14 関数）・チーム独自の研究（必須）を基準にしています。ANN と SNN の違い（状態を持たない層の変換と、膜電位・スパイクによる時間方向の状態更新）、イベント表現・計算量・メモリの見積もり、Spiking Manifesto の LUT による計算（学習なしの情報表現・計算方式として扱う）の理解が必要なため、概念難易度と総合負荷を ★★★★★ から ★★★★☆ にし（必修を Core＋1 ルートに限定したため）、実装難易度は ★★★☆☆ としています。全ルートの実装は求めません。高度な SNN の学習則（Izhikevich モデル・STDP・遅延・Recurrent LUT）は発展の選択課題です。Google Colab の CPU を標準とし、GPU は任意の発展実験で、GPU の速さや消費エネルギーの実測は学習の前提にしません（2026-12-02 教員承認）。

### この表の読み方

- **★の数が多いテーマほど評価が高くなる、というわけではありません。** 評価の中心は、問いの明確さ、公平な比較実験、結果の正しい解釈、限界の考察です。★の少ないテーマでも、丁寧な実験と分析ができれば優れた研究になります。
- **概念難易度と実装難易度は別のものです。** たとえば C3・D3 は理論の理解が必要ですが、書くコードは少なめです。B2・D2 は理論は中程度ですが、アルゴリズムを自分で実装する必要があります。F1・F2 はコードをほとんど書かずに済みますが、仮定の解釈と考察に時間がかかります。
- **★は Core Research を基準にしています。** Advanced Research は任意です。Core Research を確実に終えることを優先してください。
- チームメンバーの得意分野（数学・プログラミング・分析・発表）と、使える時間に合わせてテーマを選んでください。

## 5. Python プログラムの実行方法

Python 3 を使います。各トピックのディレクトリに移動してから実行します。

```bash
git clone <このリポジトリの URL>
cd programming-lab-2026-team-project-1-starter/a3-stack-implementations   # 担当トピックに移動

python3 starter.py
```

トピックによっては `benchmark.py`・`experiments.py` などもあります。A1・A2・B1・C2・C4・C5・D2・D3・E1・E2・E3・F3・F5 は統合 Notebook（`*.ipynb`）を中心に進めます（A1・A2・C2・C4・C5・D2・D3・E1・E2・E3・F3・F5 には `starter.py` がありません）。詳しくは各トピックの `README.md` を参照してください。

## 6. Google Colab Notebook の利用方法

`notebooks/` があるトピック（F1・F2・F4・G1・G2）では、Notebook を Google Colab またはローカルの Jupyter / VSCode で開けます。
Notebook の最初の「準備」セルで、トピックの `.py` を import できるように設定します。手順は各トピックの `README.md` と Notebook の説明を参照してください。
Colab で実行するときも、教科書サンプルコードを `textbook/` に配置する必要があります。

## 7. unittest の実行方法

```bash
cd <トピックのディレクトリ>
python3 -m unittest discover -s tests -v
```

## 8. Core Research と Advanced Research

多くのトピックの `README.md` では、研究課題を次の 2 段階に分けています。

- **Core Research**：全チームが取り組む基本の研究課題。starter code を動かし、アルゴリズムを比較・評価する。
- **Advanced Research**：余力のあるチームが取り組む発展課題。

それぞれの内容はトピックごとに異なります。各トピックの `README.md` を参照してください。

## 9. 教科書サンプルコードの利用方法

本プロジェクトでは、柴田望洋『新・明解 Pythonで学ぶアルゴリズムとデータ構造（第2版）』（SB クリエイティブ）のサンプルコードを学習・研究に活用します。

ただし、教科書サンプルコードのうち、再配布許諾が確認できないものは、本 GitHub リポジトリには含めていません。

学生は、教科書に案内されている公式 Web サイトから、各自でサンプルコードをダウンロードしてください。

ダウンロード後は、各トピックの README に従い、教員のローカル VSCode 環境と同じ相対ディレクトリ構成になるように必要なファイルを配置してください。

必要なファイル名と配置先については、各トピックの README を参照してください。

ダウンロードしたコードの利用にあたっては、公式サイトの利用条件を守ってください。

## 10. 教科書コードのダウンロード方法

1. 指定教科書（第2版）を手元に用意する。
2. 教科書に案内されている公式サイトにアクセスする。SB クリエイティブの書籍ページは <https://www.sbcr.jp/product/4815637217/> です（ISBN 978-4-8156-3721-7）。ダウンロードの具体的な場所は、書籍ページまたは教科書に記載された案内に従ってください。
3. サンプルソースコードを各自ダウンロードし、展開する。展開したフォルダには `chap01/`〜`chap09/` があります。

## 11. 教科書コードの配置方法

教科書のコードは、各トピックの `textbook/` の**直下**に、**ファイル名を変えずに**置きます。原本の `chapXX/` の階層は作りません。

```text
<トピックのディレクトリ>/textbook/<ファイル名>.py
```

例：原本の `chap04/fixed_stack.py` → `a3-stack-implementations/textbook/fixed_stack.py`

各トピックのコードは `from textbook.fixed_stack import FixedStack` のように import します。この配置にすれば、コードを変更せずに実行できます。
トピックごとに必要なファイルの一覧・コピーのコマンド例・確認方法は、各トピックの `README.md` の「教科書サンプルコードの準備（GitHub から clone した場合）」にあります。

教科書のコードを使わないトピック（A1・A2・B1・B2・C2・C4・C5・D1・D2・D3・E1・E2・F3・F5）では、配置しなくても `starter.py` または統合 Notebook と unittest を実行できます。

## 12. 著作権上の注意

- 教科書のサンプルコードは著作物です。このリポジトリには含めていません。
- `.gitignore` によって、`textbook/` に配置した教科書のコード（`*.py`）は Git の追跡対象から除外されます（`textbook/__init__.py` と `textbook/README.md` は追跡します）。
- `git add -f` などで教科書のコードを commit・push しないでください。チームのリポジトリでも同じです。
- 教科書のコードを改良する場合は、`textbook/` のファイルを書き換えずに、別のファイルとして自分のコードを書いてください。

## 13. GitHub を用いたチーム開発

- 各チームは、教員がチームごとに用意する専用の GitHub private repository を使います（URL は準備ができた後に教員から案内します）。この Starter リポジトリは教材の配布元で、通常のチーム開発では直接 clone する必要はありません。
- 最初は `main` ブランチに直接 push するシンプルな方法でもかまいません。慣れてきたら、Branch・Issue・Pull Request・Review も活用してみましょう（複数人が並行して作業するときにおすすめです）。どちらの方法を使うかはチームで決めてかまいません。
- commit message には、何を変更したかを具体的に書く。
- commit の前に `python3 -m unittest discover -s tests -v` などで動作を確かめることをおすすめします。まだ合格していないテストがあってもかまいません（結果はそのまま記録します）。
- 他のメンバーの成果を無断で消さない、force push や履歴の書き換えをしない。
- `git status` で、教科書のコード・`.venv/`・`__pycache__/`・秘密情報などが含まれていないことを確認する。

詳しくは各トピックの `README.md` を参照してください。

## 14. 補遺トピックの位置づけ

G1 および G2 は、通常の課題一覧には含まれない補遺・発展研究用トピックです。

| Topic | テーマ名 | ディレクトリ | 主なアルゴリズム | README |
| --- | --- | --- | --- | --- |
| G1 | 国家・世界経済の成長と資源配分の最適化 | `g1-economic-growth-optimization/` | 経済成長シミュレーション・全探索・Greedy 法 | [README](g1-economic-growth-optimization/README.md) |
| G2 | 国際紛争の抑止と協調戦略のシミュレーション | `g2-conflict-cooperation-simulation/` | ゲーム理論・状態遷移・モンテカルロ法・BFS/DFS・全探索・Greedy 法 | [README](g2-conflict-cooperation-simulation/README.md) |

G1・G2 のデータはすべて教育用の架空の値で、現実の経済・国際関係を予測するものではありません。

## 15. Starter 教材の版

| 版 | 内容 | 承認 |
| --- | --- | --- |
| v1.0 | 15 テーマの Integrated Starter（課題・コード・テスト・データ） | 各テーマの PR #1〜#15（2026-11〜12） |
| v1.1 | **教育的表現の改訂（Pedagogical Wording Revision）**。学生向けの README.md・TASKS.md・AI_LEARNING_GUIDE.md と Notebook の説明文だけを改訂（共通の節「このチーム課題への取り組み方」、発表の案内、柔軟な Git/GitHub の進め方、配点の案と未承認の評価の約束の削除）。**技術的な仕様の追加ではありません**：コードセル・Python のファイル・テスト・データ・課題の数と必修・発展・選択の区分は v1.0 と同じです | 2026-12-03 教員承認 |
| v1.2（F1 のみ） | **F1 リアルデータ発展演習**。公開データ（e-Stat・国土交通省）と不動産取引価格（Real-Small 2,000 件・Real-Extended 29,356 件）、別冊 Notebook `F1_real_data_extension.ipynb`（Level 3・任意）を追加。基本 Notebook・学生実装課題・動作確認の期待値は v1.1 と同じです。他の 14 テーマは v1.1 のまま | 2026-12-03 教員承認 |
| v1.2（C1 のみ） | **C1 リアルデータ発展演習**。公開データ CTU-13 Scenario 11（C-1A・C-1E）と NASA-HTTP 1995 年 7 月（C-1C。接続元は配布せず、一般的な通信の傾向の分析に限る）、別冊 Notebook `C1_real_data_extension.ipynb`（Level 3・任意）を追加。基本 Notebook のコードセル・学生実装課題・動作確認の期待値は v1.1 と同じです。C-1B・C-1D はリアルデータなし（人工データのみ）。既存チームにはアドオンで追加配布します。他の 14 テーマは変更なし | 2026-12-04 教員承認 |

各テーマの版ごとの配布 ZIP の SHA-256 は、教員の管理情報（starter_packages.json）に記録しています。
