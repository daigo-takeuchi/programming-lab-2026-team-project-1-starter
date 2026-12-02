# E1：自律移動ロボットの経路探索アルゴリズム ― 統合 Starter v1.0

## 研究テーマ（提案）：自律移動ロボットの経路計画と障害物回避アルゴリズムの比較研究

**Comparative Study of Path Planning and Obstacle Avoidance Algorithms for Autonomous Robots**

> **E1 の正式なトピック名は「自律移動ロボットの経路探索アルゴリズム」です。**上の研究テーマは、この Starter が提案するもので、
> チームで変えてかまいません（Stage 5 の独自研究）。

GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。**教科書のサンプルコードを別にダウンロードする必要はありません。**
必須の課題・実験は Python の標準ライブラリだけで動きます（matplotlib は任意）。インターネット・外部のシミュレータ・ロボットの実機は使いません。

---

## 1. この研究で扱うこと

迷路の最短路（グラフの探索）から一歩進んで、**ロボットの経路計画**に特有の問題を、自分で実装・比較します。

| 観点 | 内容 | 主な章 |
| --- | --- | --- |
| 地図 | **Occupancy Grid**（FREE・OCCUPIED・UNKNOWN）、解像度 [m/セル]、ワールド座標 (x, y) [m] とセル (行, 列) の区別 | 第0.2章 |
| 移動 | 4 近傍・8 近傍（斜め √2）、**角のすり抜けの禁止** | 第1.1章 |
| ロボットの大きさ | **Configuration Space**：障害物を半径の分だけ膨らませる、**狭い通路** | 第1.2章・実験 C3 |
| 衝突判定 | 連続空間の**線分と障害物**の判定（すり抜けない）、独立した検証との比較 | 第1.3章・実験 C5 |
| 格子の探索 | BFS・Dijkstra 法・A*（ヒューリスティックの許容性） | 第1.4〜1.6章・実験 C1・C2・C4 |
| 経路の品質 | 長さ・曲がる量・障害物との余裕、平滑化 | 第1.7章・第2E章 |
| サンプリング | **RRT・RRT***（Route A） | 第2A章 |
| 動的な環境 | 観測・地図の更新・**再計画**、未来を知る Oracle との比較（Route B） | 第2B章 |
| 運動学の制約 | **ユニサイクルモデル**、速度・角速度の制限、**経路の追従**（Route C） | 第2C章 |
| 関節空間 | 2 リンクのアームの C 空間（Route D・発展） | 第2D章 |

## 2. Notebook の構成と研究ルート

メインの Notebook は **`E1_robot_path_planning_starter.ipynb` の 1 つ**です。学生実装課題（28 関数）はすべてこの中にあります。

| Stage | 内容 | 対象 |
| --- | --- | --- |
| 0 | 研究の目的・座標系・環境・**研究ルートの選択**（設定のセルの `SELECTED_ROUTES`） | 全員 |
| 1 | **共通必須コア 8 関数**：get_valid_neighbors・inflate_obstacles・is_collision_free・reconstruct_path・bfs_path・dijkstra_path・astar_path・calculate_path_metrics | 全員 |
| 2 | ルート別の実装（下の表） | 選んだルート |
| 3 | 比較実験：共通 C1〜C5 ＋ ルート別、理論計算量と実測、Pareto 分析 | 全員＋選んだルート |
| 4 | 実際のロボットへの展開の考え方（ROS 2・Nav2 との対応。**実行しない**） | 読む |
| 5 | 独自研究・Research Questions・まとめ | 全員 |

| ルート | テーマ | 追加の必須関数 | 必須の合計 |
| --- | --- | --- | --- |
| **A** | サンプリングに基づく計画 | nearest_node・steer・rrt_plan・choose_parent・rewire・rrt_star_plan | 14 |
| **B** | 動的な環境での再計画 | update_observed_map・should_replan・replan_route・evaluate_dynamic_planner | 12 |
| **C** | 運動学の制約と経路の追従 | unicycle_step・select_lookahead_point・heading_controller・pure_pursuit・evaluate_path_tracking | 13 |
| D（発展） | 2 リンクのアームの関節空間 | forward_kinematics・arm_configuration_free・joint_space_plan | — |
| 共通の発展 | 平滑化・Pareto | shortcut_path・pareto_front | — |

1 チームで 1 つのルート（A・B・C のどれか）を選ぶのが基本です。D と共通の発展は選択です。

## 3. 必須の実験と Research Questions

| 実験 | 内容 | RQ |
| --- | --- | --- |
| C1 | BFS・DFS（比較の基準）・Dijkstra 法・A* の比較（small・legacy の地図、4 近傍・8 近傍） | RQ1・RQ2 |
| C2 | 近傍 × ヒューリスティック（realistic の地図、複数の開始・目標） | RQ2・RQ4 |
| C3 | 通路の幅 × ロボットの半径（狭い通路） | RQ3 |
| C4 | 地図の大きさと計算資源（実経過時間・CPU 時間・tracemalloc・展開の数） | RQ5 |
| C5 | 経路の品質と安全（C 空間の有無・平滑化、2 つの衝突判定） | RQ6 |
| A1〜A3 | RRT・RRT*・A*、くり返しの回数とコスト、狭い通路の成功率 | RQ7・RQ8 |
| B1〜B3 | 再計画の方式 × シナリオ、Oracle との差、センサーの範囲、再計画の時間 | RQ9 |
| C 系 | 追従の方法 × 先読みの距離 × 観測ノイズ | RQ10 |
| D・Pareto | 関節空間の障害物、複数の指標のトレードオフ | RQ11 |

RQ1〜RQ11 の文は Notebook の第5.1章にあります。公平な比較のルール（同じ入力・複数の seed・中央値と p95・失敗も数える・
時間とメモリを別々に測る）は第3.0章です。**RRT の結果を「最適」と書かない。シミュレーションの結果を「実機でも安全」と書かない。**

## 4. フォルダの構成

```text
e1-robot-path-planning/
├── E1_robot_path_planning_starter.ipynb   メインの Notebook（学生実装課題 28 関数はすべてこの中）
├── README.md・TASKS.md・AI_LEARNING_GUIDE.md・requirements.txt
├── pathenv.py        Occupancy Grid・座標の変換・ヒューリスティック・RRT* の半径
├── pathgeometry.py   点と長方形の距離・独立した経路の検証（verify_path）・角度の正規化
├── pathdata.py       地図・動的シナリオの読み込み、乱数の地図・通路の地図の生成
├── pathsim.py        動的な環境のシミュレータ・Oracle（上限）・経路の追従のシミュレータ
├── pathbench.py      計測（wall・CPU・tracemalloc）・DFS（比較の基準）・衝突判定の回数・表と CSV
├── pathcheck.py      Notebook の動作確認（[OK]・[NG]・[未実装]・[エラー]）
├── pathviz.py        図（matplotlib は任意。なければ文字の地図）
├── data/             人工の地図 18・動的シナリオ 5・manifest.json（data/README.md）
└── tests/            学生用の unittest
```

教員提供の `.py` は編集しなくてかまいません。**学生が実装するアルゴリズムは Notebook の中**です。

## 5. 環境の構築と実行

1. **Python 3.10 以上**。Notebook を開くには Jupyter（VS Code の Jupyter 拡張など）。
2. VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`e1-robot-path-planning`、ZIP の場合は `e1-robot-path-planning-starter`）を開く。
3. `E1_robot_path_planning_starter.ipynb` を開き、設定のセルの `SELECTED_ROUTES` をチームのルートにして、上から実行します。
   Run All は `QUICK = True` で数分以内に終わります（外部には接続しません）。
4. unittest（**Notebook を保存してから**、このフォルダで）：`python -m unittest discover -s tests`（未実装の課題のテストはスキップされます）。
5. 任意：`pip install -r requirements.txt`（ipykernel・matplotlib）。新しい仮想環境を作る場合は、`.venv/` を Git に入れないでください。

## 6. チームでの共同作業（単一の Notebook）

- **同じ Notebook を複数人で同時に編集しない**でください（Git でマージの競合が起きやすい）。編集する人・時間をチームで決めます。
- **担当する関数・章を決めて**おきます。作業を始める前に `git pull` で**最新の状態を取得**します。
- **Notebook の出力を消してから**コミットします（VS Code：「すべての出力をクリア」）。実験の結果は `results/`（Git 管理外）に保存するか、報告書に書きます。
- 各自の実験用に補助の Notebook・Python ファイルを作ってもかまいませんが、**学生実装課題の正本はメインの Notebook** です。

## 7. 安全とシミュレーションの限界

- この Starter は**シミュレーションだけ**です。ROS 2・Nav2・Gazebo・MuJoCo などのインストール、外部のシミュレータの起動、**ロボットの実機の接続・動作は行いません**。
- 実機で試す場合（将来の発展）は、**教員の確認・許可・監督の下でのみ**行います。シミュレーションで安全でも、センサーの誤差・遅れ・滑り・地図の古さがあるので、
  **実機の安全は保証されません**（Stage 4）。

## 8. 既知の制約

- 地図はすべて**人工的に作ったもの**です（実測の環境データ・公開ベンチマークは含みません。data/LICENSE_AND_SOURCES.md）。
- 障害物の膨張はセルの中心で判定するので近似です（幅 0.3 m と 0.4 m の通路が同じ結果になる、など。実験 C3 の考察）。
- `pathgeometry.verify_path` は線分の上を間隔をあけて調べる検証で、間隔より細い障害物を見逃す可能性があります（正確な判定は課題の is_collision_free）。
- 動的な環境はセルの単位・1 ステップ 1 マスの簡単なモデルです。ロボットの向き・速度・加速度は Route C だけで扱います（Route B と C は統合していません）。
- 計算時間は PC・ほかのプログラムによって変わります。展開の数・衝突判定の回数などの PC に左右されない指標と合わせて報告してください。
- Windows では、Notebook の確認の時間の上限（10 秒）は働きません（無限ループのときは手でカーネルを止める）。

## 9. 旧版（v0）からの変更

旧版（`search.py`・`grid_map.py` などの .py の課題と、教科書のスタック・キューのコード）は、統合 Starter v1.0 で**メインの Notebook に統合**しました。
旧版の地図（simple・maze・blocked）は `legacy_simple`・`legacy_maze`・`legacy_blocked` として引き継いでいます（最短の手数 9・50・到達不能は同じ）。
旧版の DFS は比較の基準として `pathbench.dfs_path`（教員提供）に、BFS・A* は学生実装課題（第1.4章・第1.6章）になりました。

生成 AI の使い方は `AI_LEARNING_GUIDE.md`、作業の手順は `TASKS.md` を見てください。
