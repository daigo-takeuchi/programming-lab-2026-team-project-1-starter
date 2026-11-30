# D2：配送ルートの最適化

**Delivery Route Optimization ― 宅配・フードデリバリー・ドローン・自律配送ロボットの最適化アルゴリズム**

宅配便のドライバーは、1 日に 100 か所以上を回ります。配送の順番を少し変えるだけで、移動の時間・燃料・CO₂・働く人の負担が変わります。
この課題では、配送の順番を決める**Routing Engine**（距離行列・全探索・最近傍法・2-opt・Dijkstra 法・時間指定・積載容量）を自分で実装し、
Synthetic data と**実データ**（米国の Amazon の実配送ルート、**日本橋周辺の実道路**、ドローンの実測飛行）で、正しさ・計算時間・解の品質を比べます。
さらに、フードデリバリー・ドローン・レストランの配膳ロボット・複数車両への応用から 1 つ以上を選び、チームの独自研究を行います。

- **教科書のサンプルコードは不要**です。GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。必須の課題・実験は**インターネット接続なし**で実行できます。
- **学生が実装する関数は、すべて Notebook `D2_delivery_route_optimization_starter.ipynb` の中**にあります。`.py` ファイル（教員提供）は編集しません。
- 課題の一覧・達成条件・成果物は [TASKS.md](TASKS.md)。

## 最初にやること（3 ステップ）

1. 「5. Python 環境の準備」に従って `.venv` を作り、`requirements.txt` を入れる。
2. VS Code で `D2_delivery_route_optimization_starter.ipynb` を開き、Kernel に `.venv` を選ぶ。
3. 上から順に実行する（何も実装していなくても最後まで実行でき、動作確認は `[未実装]`、実験は `[スキップ]` と表示されます）。

## 1. 社会的背景

- 日本では、宅配便の取扱個数の増加と、トラックドライバーの不足・労働時間の規制（いわゆる「物流の 2024 年問題」）が課題になっています。都市部では一方通行・狭い道路・配送の集中もあります。
- 海外でも、ラストマイル配送（拠点から客まで）は物流の費用の大きな部分を占め、Amazon などが研究データを公開しています。
- フードデリバリー、ドローン、自動配送ロボット、飲食店の配膳ロボットなど、新しい配送の形も広がっています。

この教材のデータとモデルは教育用です。**実際の車両・ドローン・ロボットの案内・安全制御・飛行計画には使いません。**

## 2. Routing Engine と応用サービス

```text
Routing Engine（共通・必須）
  距離・コスト行列 → ルートの評価 → 全探索・最近傍法 → 2-opt → 道路上の最短経路（Dijkstra）→ 時間指定・容量
    ├── Parcel Delivery（Amazon の実配送ルート）            必須の実験 5
    ├── Japan Urban Delivery（Tokyo Delivery Challenge）   必須の実験 3b
    ├── Food Delivery（集荷 → 配達、途中の注文）           選択ルート A
    ├── Drone Delivery（実測飛行のエネルギー）               選択ルート B
    ├── Restaurant Robot Delivery（配膳ロボット）            チャレンジ（必須の関数で実行）＋ 選択ルート C
    └── Fleet Delivery（複数の車両・ロボット）              選択ルート C
```

**最短経路問題**（2 地点の間の経路）と**巡回セールスマン問題**（複数地点を回る順番）は別の問題です。道路の上では、最短経路でコスト行列を作り、その行列で順番を決めます。

## 3. Research Questions

| RQ | 問い | 扱い |
| --- | --- | --- |
| RQ1 | 配送地点の数が増えると、計算時間はどう変わるか | 必須（実験 1） |
| RQ2 | 最近傍法の解は、2-opt でどのくらい改善できるか | 必須（実験 1・2） |
| RQ3 | 直線距離と道路・通路の距離では、配送順はどう変わるか | 必須（実験 3a・3b） |
| RQ4 | 時間指定・積載容量を考えると、ルートはどう変わるか | 必須（実験 4） |
| RQ5 | 途中で注文が入ったとき、どの再計画の戦略が有効か | 選択 |
| RQ6 | 複数の車両・ロボットへの分担で、効率はどう変わるか | 選択 |
| RQ7 | 総移動距離・配送時間・待ち時間・エネルギーの間のトレードオフ | 選択 |
| RQ8 | Synthetic data と実データで、アルゴリズムの優劣は一致するか | 必須（実験 5）＋ 選択 |
| RQ9 | 実際の配送員の配送順と、アルゴリズムの出力はどう違うか | 必須（実験 5） |
| RQ10 | 移動コストの変動・注文の急増・故障に対して、どの戦略が頑健か | 選択 |
| RQ11 | 日本の都市部の道路構造・一方通行は、配送の最適化にどう影響するか | 必須（実験 3b）＋ 選択 |
| RQ12 | 時間帯別の交通状況を考えた戦略は、固定のコストより有効か | 選択（交通の係数は仮定） |

## 4. 課題（必須と選択）

| 区分 | 関数 | 扱い |
| --- | --- | --- |
| Level 1 | `euclidean_distance`・`build_cost_matrix`・`route_cost`・`nearest_neighbor`・`brute_force_tsp` | **必須 5** |
| Level 2 | `two_opt`・`dijkstra`・`reconstruct_path`・`evaluate_schedule`・`split_by_capacity` | **必須 5** |
| 実験 1〜5（3a・3b を含む） | 計算量・分布・直線距離と道路距離・配送の制約・Amazon の実配送 | **必須** |
| ルート A：Food & Dynamic | `insert_new_order`・`pickup_delivery_route` | 選択 |
| ルート B：Drone & Energy | `fit_energy_model`・`plan_drone_trips` | 選択 |
| ルート C：Robot & Fleet | `astar_path`・`assign_orders_to_vehicles` | 選択 |
| 共通 | `pareto_front` | 選択 |
| 独自研究 | 少なくとも 1 つの応用研究または独自の研究（候補 A〜T） | **必須** |

選択のルートは互いに独立しています（1 つのルートが未実装でも、ほかのルートの実験は実行できます）。

## 5. Python 環境の準備（Windows・VS Code）

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code の「Python: Select Interpreter」） |
| **Jupyter Kernel** | Notebook のセルを実行する Python（Notebook の右上「カーネルの選択（Select Kernel）」。Interpreter とは別に選ぶ） |
| **ipykernel** | その Python を Kernel として使うためのパッケージ |

1. **VS Code の拡張機能**：Microsoft の **Python** と **Jupyter** が入っているか確認する。
2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`d2-delivery-route-optimization`、ZIP の場合は `d2-delivery-route-optimization-starter`）を開く。
3. **仮想環境とパッケージ**（PowerShell、このフォルダの中で）：

   ```powershell
   py -0p                                                  # インストールされている Python の一覧
   py -3.13 -m venv .venv                                  # 3.13 がなければ一覧にあるバージョン（例：py -3.12）
   .\.venv\Scripts\python.exe --version
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   - Python 3.10 以上で動くように作っています。授業の標準は 3.13 です（この教材の動作は Python 3.12 で確認しました。3.13・3.14 は未確認です）。
   - 必須の課題は標準ライブラリだけで動きます。`requirements.txt` は Notebook のカーネル（ipykernel）と図（matplotlib）だけです。
   - `.\.venv\Scripts\Activate.ps1` が「実行ポリシー」で拒否されても大丈夫です。**仮想環境の中の `python.exe` を直接指定**すれば、ポリシーを変えずに導入できます。
4. **Kernel の選択**：Notebook の右上「カーネルの選択」→「Python Environments」→ `.venv`。「Python: Select Interpreter」でも `.venv` を選ぶ。
5. **確認**：第0章の環境確認のセルで、`Python executable` に `.venv` が含まれることを確かめる。
6. **テスト**：Notebook を**保存**してから `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`（未実装の課題のテストはスキップ）。

| 表示 | 意味 |
| --- | --- |
| `[OK]` / `[NG]` | 期待どおり／結果が仕様と違う、または変えてはいけない入力（ルート・行列・グラフ）が変わった |
| `[未実装]` / `[スキップ]` | 関数がまだ TODO のまま／使う関数が未実装なので実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の中の誤り）。種類・メッセージ・場所を表示する |

## 6. Notebook の構成と実行の順番

| 章 | 内容 | 必須・選択 |
| --- | --- | --- |
| 0 | 配送ルート最適化とは（問題の定義：最短経路・TSP・ATSP・VRP・CVRP・VRPTW・集荷配達・動的・MAPF）、RQ | 読む |
| 1 | データの種類（Tiny・Synthetic・Benchmark・Real-world・Hybrid）、単位、緯度経度 | 読む |
| 2 | 距離行列・ルートの評価（L1-1〜3） | 必須 |
| 3 | 全探索・最近傍法（L1-4・5） | 必須 |
| 4 | 2-opt（L2-1） | 必須 |
| 5 | 最短経路（L2-2・3）・実験 3a | 必須 |
| 6 | 時間指定・サービス時間・容量（L2-4・5）・実験 4 | 必須 |
| 7 | 実験 1（計算量と品質）・実験 2（分布） | 必須 |
| 8 | Amazon の実配送データ・実験 5、TSPLIB の読み込み | 必須 ＋ 選択 |
| 9 | 日本橋周辺の実道路・Tokyo Delivery Challenge（実験 3b） | 必須 ＋ 選択 |
| 10 | フードデリバリー・動的な注文（ルート A） | 選択 |
| 11 | Restaurant Delivery Challenge・ドローン（ルート B）・ロボットと複数車両（ルート C） | 選択 |
| 12 | 多目的（共通）・独自研究・サービス開発 | 独自研究は必須 |
| 13 | まとめ・発表の準備・最後の確認 | 必須 |

## 7. ファイル構成

```text
d2-delivery-route-optimization/
├── D2_delivery_route_optimization_starter.ipynb  ← 学生が編集する（【学生実装課題】セルと記入欄）
├── README.md / TASKS.md / requirements.txt
├── routedata.py   【教員提供】Tiny・Synthetic・Amazon・ドローン・TSPLIB 形式のデータの読み込みと生成
├── roadgraph.py   【教員提供】日本橋周辺の実道路のグラフ、架空の街、グリッドのグラフ、Haversine 距離
├── routebench.py  【教員提供】ルート・経路の正しさの確認、時間の測定（中央値）、差・改善率、表
├── routecheck.py  【教員提供】動作確認（[OK]・[NG]・[未実装]・[エラー]）
├── routeviz.py    【教員提供】図（matplotlib がなければ文字で表示）
├── deliveryenv.py 【教員提供】Tokyo Delivery Challenge・動的配送・フードデリバリー・レストラン・ドローン・複数車両
├── data/          Tiny・実データの抜粋・ライセンス・出典（README・data_dictionary・dataset_sources・licenses）
└── tests/         unittest（Notebook の学生実装課題を読み込んでテストする）
```

教員提供のモジュールには、学生が実装する距離・ルート評価・探索・最短経路・スケジュールの処理は書いていません（学生の関数を引数で受け取って使います）。

## 8. データ（国内・海外）と出典

| 種類 | データ | 国・地域 | ライセンス |
| --- | --- | --- | --- |
| Real-world（実配送の記録） | Amazon Last Mile Routing Research Challenge の 3 ルート（105〜154 地点、2018 年） | 米国 | CC BY-NC 4.0（非営利） |
| Real-world（実環境の地図） | 東京都中央区 日本橋周辺の車道（交差点 332・一方通行の辺 328） | 日本 | ODbL（© OpenStreetMap contributors） |
| Real-world（実測） | ドローン（DJI Matrice 100）の飛行 30 便の要約 | 米国 | CC BY 4.0 |
| Hybrid | Tokyo Delivery Challenge（実道路 ＋ **架空の**拠点・配送地点・注文） | 日本 | 上の OSM と同じ |
| Synthetic・Tiny | 架空の地点・注文・街・レストラン | — | 教材の作成者 |

- **日本国内の実配送の記録は含まれていません**（公開されていて再配布できるものが見つからなかった。`data/optional/README.md`）。架空の注文を実際の配送記録と呼ばないでください。
- 帰属表示とライセンスは [data/licenses/README.md](data/licenses/README.md)、出典・加工・SHA-256 は [data/dataset_sources.md](data/dataset_sources.md)。**データを使った図・結果を公開するときは帰属表示を書きます。**
- Amazon のデータは**非営利**の利用に限られます。商用のサービスに転用する場合は、別に利用条件を確認してください。
- TSPLIB などの標準ベンチマークは、再配布の条件を確認できなかったため同梱していません（各自で取得すれば `routedata.read_tsplib` で読めます）。
- 交通の時間帯の係数・ロボットの速度などは**教育用の仮定**です（実測の交通データではない）。

## 9. 性能評価の注意

- **正しさを先に確かめてから**時間を比べます（すべての配送先をちょうど 1 回・拠点から出て戻る・存在する辺だけ・容量）。無効な解の速さは評価しません。
- 同じ問題（同じ seed）をすべての方法に使い、時間は複数回の**中央値**を使います。地点の生成・行列の作成・描画は測定に含めません（行列の作成時間は別に記録）。
- 全探索は N ≤ 8（`routebench.guard_brute_force`）。2-opt の初期解・停止条件・評価の方法（ルート全体の再評価）を記録します。
- 実際の配送員の順番は数学的な最適解ではありません。データ上のコストが小さいことを、実世界で優れていることと断定しません。

## 10. チーム開発の進め方

- 各自が自分の PC にリポジトリを `git clone` し、`.venv` は各自で作る（`.venv` はコミットしない）。**全員が何らかの実装・実験に参加します。**
- 同じ Notebook を複数人で**同時に編集すると Git で衝突しやすく**なります。最初は編集の担当と統合担当者を決め、branch ごとに作業し、`git commit` → `git push` → Pull Request で確認してから統合します。
- 独自研究の段階では、機能ごとに別の `.py` ファイルや別の Notebook に分けてかまいません（`importlib.reload` で読み込み直す）。
- コミットの前に「出力をすべてクリア」し、統合後は「再起動」→「すべて実行」で確かめます。

## 11. 発表の構成の例

① 社会的背景（国内・海外の物流）② RQ と仮説 ③ 方法（アルゴリズム・データの種類・実験条件）④ 結果（表・図）⑤ 考察（言えること・言えないこと）⑥ 限界と今後 ⑦ データの出典・帰属表示

## 12. トラブルシューティング

| 症状 | 対処 |
| --- | --- |
| Kernel の一覧に `.venv` がない | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` の後、VS Code を再読み込み |
| `ModuleNotFoundError: No module named 'routedata'` | 第0章の環境確認のセルを実行したか確認する。このフォルダ（またはモノレポの親フォルダ）を開く |
| `NameError: name 'route_cost' is not defined` | Kernel の再起動後に学生実装課題のセルを実行していない。「すべて実行」 |
| セルが終わらない | 2-opt の停止条件（改善がなければ終わる）、Dijkstra で確定済みのノードを飛ばしているかを確かめる。■ で中断して直す |
| 全探索で「上限を超えます」 | N ≤ 8 で実行する（N! が急に大きくなる） |
| テストの結果が Notebook と違う | Notebook を保存（Ctrl+S）してからテストを実行する |
| 図が表示されない・日本語が □ になる | matplotlib がない（文字で表示されるので課題は進められる）・日本語フォントがない（英語で表示） |
| `Activate.ps1` が実行ポリシーで拒否される | 有効化しなくてよい。`.\.venv\Scripts\python.exe` を直接使う |

## 13. 動作確認した環境

| 環境 | 状況 |
| --- | --- |
| Linux（WSL2）、Python 3.12.3 | テストと Notebook の実行（nbclient）を確認済み（教員の開発環境） |
| Windows ネイティブ、Python 3.12.4 | unittest（未実装・必須だけ実装・すべて実装の 3 状態）を確認済み。Notebook は未確認（その Python に ipykernel がないため） |
| Windows ネイティブ、Python 3.13・3.14、VS Code での操作、Google Colab、学生による試行 | **未確認** |

## 14. 成果物・提出・生成 AI

成果物と提出前のチェックリストは [TASKS.md](TASKS.md)。提出期限・形式・評価基準・生成 AI の利用ルールは【教員記入】。

## 15. 参考（任意）

- E. W. Dijkstra, "A Note on Two Problems in Connexion with Graphs," *Numerische Mathematik*, 1, 1959.
- G. B. Dantzig and J. H. Ramser, "The Truck Dispatching Problem," *Management Science*, 6(1), 1959.
- G. A. Croes, "A Method for Solving Traveling-Salesman Problems," *Operations Research*, 6(6), 1958（2-opt）.
- データの出典は [data/dataset_sources.md](data/dataset_sources.md)。授業の教科書は任意の参考文献で、そのサンプルコードは不要です。
