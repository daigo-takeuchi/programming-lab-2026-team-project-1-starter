# F5：自由テーマによるアルゴリズム研究 ― 統合 Starter v1.0

## このチームの研究テーマ：生成 AI を用いた自然言語指示に基づくロボット動作計画と安全な実行制御

**Natural Language-driven Robot Planning and Safe Execution with Generative AI**

> **F5 の正式なトピック名は「自由テーマによるアルゴリズム研究」です。**F5 は自由課題で、研究テーマはチームが決めます。
> この Starter は、F5 を選んだチームが希望した「生成 AI を使って、自然言語の指示でロボットを動かす」研究のための教材です。
> 研究の方向は、自然言語の解釈・動作計画だけでなく、**運動制御（PID・LQR・ANN・SNN）と神経回路の計算資源効率**にも選べます。
> 自由課題でも、**複数のアルゴリズムを自分で実装し、理論計算量と実測の計算性能を比べ、研究質問・実験・考察を行う**ことは、
> ほかの Team Project 1 のトピックと同じ基準で評価します。

GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。教科書のサンプルコードを別にダウンロードする必要はありません。
外部の生成 AI の API・有料サービス・GPU・MuJoCo・ロボットの実機がなくても、**共通必須コアと各研究ルートの必須の実験はすべて実行できます。**

---

## 1. 研究テーマと制御の階層

```text
自然言語の命令
  → [1] 命令の解釈（ルールベース、Route A：編集距離・TF-IDF・LLM）
  → [2] タスク・動作系列（BFS・Dijkstra 法、Route B：Template・A*・順序の最適化）
  → [3] 安全性・実行可能性の検証（学生の検証 ＋ Backend の強制チェック）
  → [4] 軌道・目標状態（教員提供）
  → [5] 運動制御入力の計算（Route E・F：PID・LQR・ANN・SNN。共通の Controller インターフェース）
  → [6] 制御対象の物理（1 自由度の関節の数理モデル、選択：MuJoCo）
  → [7] 観測（センサーノイズ）とフィードバック
```

- **生成 AI の出力は、信頼済みの制御命令として扱いません。**生成 AI が作るのは高レベルの目標（タスク・目標角度）だけで、必ず構造化・検証し、
  許可された動作プリミティブに変換してから実行します。トルク・電流・PWM などの制御信号を生成 AI に作らせて送ることはしません。
- 生成 AI が作った任意の Python コードを `exec`・`eval`・`subprocess` などで実行する仕組みは、この教材にはありません。
- **同じ高レベルの指示に、PID・LQR・ANN・SNN のどれでも使えます**（`robotcontrol.Controller`：reset・step・resources、飽和は共通）。

## 2. 動作レパートリー（Stage 1）

卓上の Pick-and-Place（物体：red_block・blue_block・green_block、配置先：left_bin・right_bin・center_bin）。

| 動作 | 引数 | 前提条件 | 実行後 | コスト |
| --- | --- | --- | --- | --- |
| HOME | なし | 把持中なら持ち上げている | 基準姿勢 home へ | 5 |
| MOVE | 登録済みの位置 | 区間がある・通れる・作業範囲の中・把持中は持ち上げていて低い区間を使わない | その位置へ | 区間のコスト |
| GRASP | 物体 | 何も持っていない・物体の上にいる | 把持して下ろしている状態 | 1 |
| LIFT | 物体 | その物体を把持して下ろしている | 持ち上げている | 1 |
| PLACE | 場所 | 持ち上げている・場所の上にいる・空きがある | 下ろしている（**把持は解除しない**） | 1 |
| RELEASE | なし | 把持して下ろしている | 物体を置いて離す | 1 |

**非常停止は動作プリミティブではなく、生成 AI・Notebook に依存しないハードウェアの安全機構**です。

## 3. Notebook の構成と研究ルート

メインの Notebook は **1 つ**（`F5_generative_ai_robotics_starter.ipynb`）で、**学生実装課題はすべてこの中**にあります。

| Stage | 内容 | 対象 |
| --- | --- | --- |
| 0 | 研究の目的・制御の階層・環境・安全・**研究ルートの選択**（設定のセルの `SELECTED_ROUTES`） | 全員 |
| 1 | 共通必須コア：命令データ・正規化・ルールベース・評価・動作プリミティブ・BFS／Dijkstra・安全検証・Mock Robot・統合 | **全員必須（7 関数）** |
| 2 | 研究ルート別の実装 | 選んだルート |
| 3 | 比較評価（理論計算量・実測の時間・メモリ・演算数・タスク性能・制御性能・リアルタイム性・Pareto 分析） | 選んだルート |
| 4 | MuJoCo・実機への展開（上位制御と下位制御の区別） | 選択 |
| 5 | 独自研究・Research Questions・まとめ | 全員 |

| ルート | 必須の関数（コア 7 に追加） | 発展（選択） | 1 チームの必須の合計 |
| --- | --- | --- | --- |
| 共通必須コア | normalize_command・rule_based_interpret・evaluate_predictions・reconstruct_plan・bfs_plan・dijkstra_plan・validate_action_sequence | — | 7 |
| A：Language Intelligence | levenshtein_distance・build_tfidf_index・cosine_similarity・retrieve_command | compare_llm_outputs | 11 |
| B：Planning Intelligence | template_plan・astar_plan・nearest_neighbor_task_order・exhaustive_task_order | dp_task_order・two_opt_task_order | 11 |
| E：Motor Control Intelligence | plant_step・pid_step・lqr_step・evaluate_controller ＋ 共通 4 | pareto_front | 15 |
| F：Neuromorphic Computing | 共通 4 ＋ rnn_step・event_driven_synapse・estimate_operation_count | pareto_front | 14 |

- **共通 4（Route E・F）**：ann_forward・lif_step・decode_spikes・snn_step。E と F の両方を選ぶチームは 1 回だけ実装します（合計 18）。
- 全員が取り組むのはコアと、**少なくとも 1 つのルート**です。全ルートの実装は求めません。選んだルートでは、**複数のアルゴリズムの自己実装・
  理論計算量・実測の計算資源・比較実験**が必須です。F5 は自由課題なので、教員と相談して別の方向にしてもかまいません。
- 選んでいないルートの課題は [未実装] のままでかまいません（Run All は止まりません。選んだルートの誤りは [NG]・[エラー] として表示され、
  スキップで隠されません）。

## 4. 必須の実験と Research Questions

| ルート | 実験 | RQ |
| --- | --- | --- |
| コア | C1 ルールベースの解釈の評価、C2 BFS と Dijkstra 法、C3 規模、C4 安全性・拒否、C5 End-to-End | RQ1・RQ4・RQ5・RQ6 |
| A | A1 3 手法の比較、A2 汎化と閾値、A3 計算量（索引の構築と検索を分ける） | RQ2・RQ3・（発展）RQ7 LLM |
| B | B1 Template・BFS・Dijkstra・A*、B2 規模、B3 複数タスクの順序 | RQ4・RQ8 |
| E | E1 一定の目標、E2 追従、E3 外乱、E4 慣性・摩擦・非線形、E5 ノイズ、E6 制御周期とリアルタイム性、E7 規模と計算資源 | RQ11・RQ12 |
| F | F1 密行列とイベント駆動、F2・F3 ANN・RNN・SNN と 3 種類の公平な比較、F4 SNN のパラメータ | RQ12・RQ13 |
| 発展 | Pareto 分析（性能と計算資源のトレードオフ） | RQ14 |
| Stage 4 | MuJoCo（数理モデルとの違い・物理的な Pick-and-Place）、実機 | RQ9・RQ10 |

**実際に使っていない LLM・MuJoCo・実機の RQ は「未検証」と報告してください。**Mock・数理モデルの成功は実機の成功ではありません。
模擬応答（Recorded）の結果は LLM の性能ではありません。**演算数・発火数は消費電力の実測ではありません。SNN が ANN や LQR より優れている、
という結論を前提にしません**（条件によって変わる差とトレードオフを明らかにすることが目標です）。

## 5. 運動制御（Route E・F）の要点

- 制御対象：1 自由度の回転関節 `J·dω/dt = u − b·ω − g_l·sin θ + d(t)`（u：トルク [N·m]、±1 N·m で共通に飽和）。物理の時間刻み 1 ms、制御周期 10 ms（E6 で変更）。
- LQR のゲインは教員が計算（離散時間、線形モデル、SciPy は使わない。`data/control/gains.json` に条件を記録）。学生は制御則 u = −K(x − x_ref) を実装します。
- ANN・SNN は LQR を教師とする**模倣学習**。隠れ層は乱数で固定し、**出力層だけ**をリッジ回帰で学習します（学習は教員提供、学習データと評価データは別）。
- SNN：LIF ニューロン、内部時間刻み 1 ms × K 回（制御周期とは別）、発火率の線形読み出し（符号付き）。
- 計測：制御器の step だけの時間（中央値・p95・最大）、CPU 時間、tracemalloc のメモリ（Python が確保した分だけ）、パラメータの数、演算数、スパイク数、
  締め切り超過率。**通常の Python・Windows・WSL での計測は、ハードリアルタイム性の保証ではありません。**

## 6. フォルダの構成

```text
f5-open-research-project/
├── F5_generative_ai_robotics_starter.ipynb   メインの Notebook（学生実装課題 30 関数はすべてこの中）
├── README.md・TASKS.md・AI_LEARNING_GUIDE.md
├── robotdata.py・robotenv.py・robotsafety.py・robotbackend.py・robotllm.py   言語・計画・安全・Backend・LLM
├── robotcontrol.py・robotneuro.py                                       運動制御の基盤・神経回路の準備と学習
├── robotbench.py・robotcheck.py・robotviz.py                             計測・動作確認・可視化（matplotlib は選択）
├── robotmujoco.py                                                       MuJoCo（選択）
├── data/             命令データ・シーン・語彙辞書・LLM の模擬応答・制御のゲインと模倣学習のデータ（data/README.md）
├── tests/            学生用の unittest
└── requirements.txt
```

教員提供の `.py` は編集しなくてかまいません。**学生が実装するアルゴリズムは Notebook の中**です。

## 7. Mock・数理モデル・MuJoCo・実機の違い

| | Mock・数理モデル（必須） | MuJoCo（選択） | 実機 |
| --- | --- | --- | --- |
| 中身 | 離散的な状態遷移（Stage 1）と 1 自由度の関節の数式（Route E・F） | 物理シミュレーション。**教育用の簡易なモデル**（直交ロボット・1 自由度の振り子。アームではない、実機の Digital Twin ではない） | 例：AgileX PiPER などを検討（機種・SDK・制御モード・安全設備は教員の確認事項） |
| 必要なもの | 標準ライブラリ | `mujoco`（各自の環境に入れる。教員と相談） | 教員の許可・監督、機種の Adapter |
| この Starter | すべての必須の実験 | `robotmujoco`（MJCF は Python の中で作る） | `RealRobotBackend` は**既定で無効**。機種固有の制御コマンドはない。内部のサーボ制御器を置き換えるコードは作らない |

## 8. 生成 AI の接続

- **RecordedResponseBackend**：オフラインの模擬応答（`fixture_simulated`、実際の LLM の出力ではない）。
- **LocalLLMBackend・APIBackend**：自分で用意した `generate_fn(prompt)` を渡します（モジュールの中に通信のコードはありません）。
  `allow_live=True` と環境変数 `F5_ENABLE_LIVE_LLM=1` の**両方**がないと呼びません。Run All では呼びません。
- **API キーを Notebook・ソースコード・Git・ログに書かないでください。**料金が発生する API は**教員の許可**を得てから使います。

## 9. 安全上の注意

- この教材の「安全性の検証」はソフトウェアの検証です。**ソフトウェアの検証だけでは、実機の安全は保証できません。**
- 実機の制御は Notebook の Run All では始まりません。実機は既定で無効で、教員の明示的な許可と監督の下でのみ扱います。
- 実機の導入前のチェックリストは `robotsafety.REAL_ROBOT_CHECKLIST` と Notebook 第4.2章。具体的な数値は教員が決めます。

## 10. チームでの共同作業（単一の Notebook）

- **同じ Notebook を複数人で同時に編集しない**でください（Git でマージの競合が起きやすい）。編集する人・時間をチームで決めます。
- **担当する関数・章を決めて**、README の「開発状況」などに書いておきます。
- 作業を始める前に `git pull` で**最新の状態を取得**します。
- **Notebook の出力を消してから**コミットします（VS Code：「すべての出力をクリア」）。実験の結果は表・図を `results/`（Git 管理外）に保存するか、報告書に書きます。
- 各自の実験用に補助の Notebook・Python ファイルを作ってもかまいませんが、**学生実装課題の正本はメインの Notebook** です。

## 11. 環境の構築と実行

1. **Python 3.10 以上**（標準ライブラリだけで必須の課題が動きます）。Notebook を開くには Jupyter（VS Code の Jupyter 拡張など）。
2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`f5-open-research-project`、ZIP の場合は `f5-generative-ai-robotics-starter`）を開く。
3. `F5_generative_ai_robotics_starter.ipynb` を開き、設定のセルの `SELECTED_ROUTES` をチームのルートにして、上から実行します（Run All しても外部には接続しません）。
4. unittest（Notebook を保存してから、このフォルダで）：`python -m unittest discover -s tests`（未実装の課題のテストはスキップされます）。
5. 選択：`pip install -r requirements.txt`（ipykernel・matplotlib）、`pip install mujoco`（教員と相談）、NumPy（Route F の比較）。
   新しい仮想環境を作る場合は、`.venv/` を Git に入れないでください。

## 12. 既知の制約

- 命令のデータは教員側で作った合成データです。**語彙辞書と評価データを同じ作成者が作ったので、ルールベースの評価は楽観的になりがちです。**
- 物体の位置・属性は既知と仮定します（カメラ・物体検出は扱わない）。障害物は離散的なモデルの中だけのものです。
- 制御対象は 1 自由度の数理モデルです（2 自由度・多自由度は発展）。PID は手で調整したゲイン、LQR は計算したゲインで、**調整の条件が違います**。
- ANN・SNN は出力層だけを学習します（Surrogate gradient・強化学習・三因子学習は発展の研究）。SNN の結果は、時定数・内部時間刻み・内部ステップの数に強く依存します。
- Windows では、Notebook の確認の時間の上限（10 秒）は働きません（無限ループのときは手でカーネルを止める）。

生成 AI の使い方は `AI_LEARNING_GUIDE.md`、作業の手順は `TASKS.md` を見てください。
