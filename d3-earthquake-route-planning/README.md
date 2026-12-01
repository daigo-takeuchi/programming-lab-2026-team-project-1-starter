# D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索

**実道路ネットワークにおける災害時経路探索と動的再計画 ― BFS・Dijkstra・A*・Bellman–Fordの比較**
（Tokyo Earthquake Challenge: Disaster-aware Route Planning and Dynamic Replanning）

> **安全上の注意（必ず読んでください）**
> - この教材は**教育・研究用のシミュレーション**です。実際の地震災害時の避難ナビゲーションや、安全の判断には使えません。
> - 実際の災害時には、**行政・警察・消防・交通事業者などの公式情報と、現場の指示に従ってください。**
> - **最短の経路が安全な経路とは限りません。** 道路データの上で通れても、実際に通れるとは限りません。
> - 大震災の発生後は新たに自動車を使用しないことが求められています（警視庁）。この教材は**一般車両の使用や一斉帰宅を勧めるものではありません。**
> - 交通規制を避けて禁止区域に入るための経路は探しません。
> - 避難施設の開設状況・受け入れ・収容人数は保証しません。帰宅困難者の課題では、**無理に帰宅せず、安全な場所で待つ**ことも選択肢として扱います。
> - この教材のリスクのモデルは、実際のリスク評価に必要な情報をすべて備えたものではありません。

## 1. 課題の目的

地震で道路がふさがり、交通規制が始まり、鉄道が止まったとき、**平常時に最適だった経路**はどう変わるでしょうか。
この課題では、**BFS・Dijkstra 法・A*・Bellman–Ford 法**の 4 つの経路探索の手法を自分で実装して比べ、
東京都区部の**実在の主要道路**と**東京湾岸詳細道路ネットワーク**（OpenStreetMap）、警視庁が公表している**大震災発生時の交通規制**をもとに作った規則に適用して、
道路の閉塞・交通規制・リスク・情報が届くたびの再計画を調べます。

| 段階 | 内容 | 使う手法 |
| --- | --- | --- |
| Stage 1（第1〜6章） | 4 手法の基本的な性質：最小ホップ数と最小コスト、負の重みと負閉路、反復緩和と早期終了、規模と計算量 | BFS・Dijkstra・A*・**Bellman–Ford（50 ノード以下の人工のグラフだけ）** |
| Stage 2（第7章） | 国内の実道路ネットワークへの適用 | BFS・Dijkstra・A* |
| Stage 3（第8〜13章） | 道路閉塞・交通規制・リスク・動的再計画・部分的な復旧（Tokyo Earthquake Challenge・Tokyo Waterfront Earthquake Challenge） | BFS・Dijkstra・A* |

- **教科書のサンプルコードは不要**です。GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。必須の課題・実験は**インターネット接続なし**で実行できます。
- **学生が実装する関数は、すべて Notebook `D3_earthquake_route_planning_starter.ipynb` の中**にあります。`.py` ファイル（教員提供）は編集しません。
- 課題の順番とチェックポイントは [TASKS.md](TASKS.md)。生成 AI（ChatGPT・Claude・GitHub Copilot など）を使うときの方針は [AI_LEARNING_GUIDE.md](AI_LEARNING_GUIDE.md)。
- **計算の負荷に注意**：Bellman–Ford 法は最悪 O(V·E) で、東京都区部の主要道路（約 8,000 ノード・11,000 辺）では最悪で約 8,900 万回の緩和の試行になります。
  この教材では、Bellman–Ford 法を**実道路・災害時・再計画の実験には使いません**（教員提供の比較の関数が 50 ノード・500 辺を超えるグラフを拒否します）。

## 2. 学習目標

1. グラフ（ノード・辺・有向・重み）で交通網を表し、無重みと重みつき、**最小ホップ数と最小移動コスト**の違いを説明できる。
2. **BFS・Dijkstra 法・A*・Bellman–Ford 法**の設計の考え方（FIFO のキュー、貪欲法、ヒューリスティック、**動的計画法**と Bellman の最適性原理・辺の緩和）と、適用できる条件（負の重み・負閉路）・計算量の違いを説明できる。
3. 同じ最短経路問題に対する計算の性能の違いを、実験で評価できる（実行時間と理論の計算量を混同しない）。
4. 道路の**物理的な閉塞**と、**法的な交通規制**（方向・移動手段・車両の区分による）を区別してグラフに反映できる。
5. **リスク調整つきのコスト**を定義し、時間とリスクのトレードオフを説明できる。
6. 情報が届く時刻を区別して**再計画**し、固定の経路と比べた利点と限界を説明できる（**動的計画法と、状況の変化に応じた「動的な再計画」は別のもの**）。
7. 実在のデータ・公式の規制・仮定・Synthetic data を区別して、結果の意味と限界、手法の選び方を説明できる。

## 3. 最初にやること（3 ステップ）

1. 「5. Python 環境の準備」に従って `.venv` を作り、`requirements.txt` を入れる。
2. VS Code で `D3_earthquake_route_planning_starter.ipynb` を開き、Kernel に `.venv` を選ぶ。
3. 上から順に実行する（何も実装していなくても最後まで実行でき、動作確認は `[未実装]`、実験は `[スキップ]` と表示されます）。

## 4. 課題（必須と選択）

| 区分 | 関数・内容 | 章 |
| --- | --- | --- |
| 必須（Level 1、Stage 1） | `bfs`・`dijkstra`・`reconstruct_path`・`calculate_path_cost`・`a_star`・`bellman_ford` | 第2〜5章 |
| 必須（Level 2、Stage 3） | `apply_road_closures`・`apply_traffic_restrictions`・`calculate_risk_adjusted_cost`・`find_best_destination`・`replan_route`・`evaluate_routing_strategy` | 第8・9・11・12章 |
| 必須の実験 | 1 4 手法の基本比較、2 規模と計算性能、3 実道路の平常時、4 道路閉塞、5 Tokyo Earthquake Challenge、6 リスクと時間、7 動的再計画、8 Tokyo Waterfront Earthquake Challenge | 第6〜13章 |
| 選択ルート A | `find_alternative_routes`・`simulate_partial_observation`（代替経路・情報の遅れ）＋ Bellman–Ford 法の収束・A* のヒューリスティックの実験 | 第17章 |
| 選択ルート B | `multimodal_shortest_path`（鉄道の運休と帰宅困難者。東京湾岸での徒歩と鉄道の比較も） | 第14章 |
| 選択ルート C | `assign_evacuation_destinations`（避難先の選択） | 第15章 |
| 選択ルート D・E | `evaluate_restoration_priority`（道路・橋の復旧）、緊急物資の輸送（必須の関数で実行） | 第16章 |
| 共通 | `pareto_front` | 第17章 |
| **独自研究（必須）** | 少なくとも 1 つの応用研究（候補 A〜M。4 手法の探索の効率・A* のヒューリスティック・Bellman–Ford 法の収束・橋の閉塞・情報の遅れ・復旧・歩道の表し方 など） | 第18章 |

選択のルートは互いに独立しています。全部を実装する必要はありません。

## 5. Python 環境の準備（Windows・VS Code）

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code の「Python: Select Interpreter」） |
| **Jupyter Kernel** | Notebook のセルを実行する Python（Notebook の右上「カーネルの選択」。Interpreter とは別に選ぶ） |
| **ipykernel** | その Python を Kernel として使うためのパッケージ |

1. **VS Code の拡張機能**：Microsoft の **Python** と **Jupyter** が入っているか確認する。
2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`d3-earthquake-route-planning`、ZIP の場合は `d3-earthquake-route-planning-starter`）を開く。
3. **仮想環境とパッケージ**（PowerShell、このフォルダの中で）：

   ```powershell
   py -0p                                                  # インストールされている Python の一覧
   py -3.13 -m venv .venv                                  # 3.13 がなければ一覧にあるバージョン（例：py -3.12）
   .\.venv\Scripts\python.exe --version
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   - Python 3.10 以上で動くように作っています。授業の標準は 3.13 です（この教材の動作は Python 3.12 で確認しました。3.13・3.14 は未確認です）。
   - 必須の課題は**標準ライブラリだけ**で動きます（NetworkX・GIS のライブラリは不要）。`requirements.txt` は Notebook のカーネル（ipykernel）と図（matplotlib）だけで、最初のインストールのときだけインターネットが必要です。
   - `.\.venv\Scripts\Activate.ps1` が「実行ポリシー」で拒否されても大丈夫です。**仮想環境の中の `python.exe` を直接指定**すれば導入できます。
4. **Kernel の選択**：Notebook の右上「カーネルの選択」→「Python Environments」→ `.venv`。
5. **テスト**：Notebook を**保存**してから `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`（未実装の課題のテストはスキップ）。

| 表示 | 意味 |
| --- | --- |
| `[OK]` / `[NG]` | 期待どおり／仕様と違う、または変えてはいけない入力（グラフ・規則・イベント）が変わった |
| `[未実装]` / `[スキップ]` | 関数がまだ TODO のまま／使う関数が未実装なので実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の中の誤り）。確認の 1 回が 10 秒を超えたとき（無限ループの可能性）も |

## 6. ファイル構成

```text
d3-earthquake-route-planning/
├── D3_earthquake_route_planning_starter.ipynb  ← 学生が編集する（【学生実装課題】セルと記入欄）
├── README.md / TASKS.md / AI_LEARNING_GUIDE.md / requirements.txt
├── disasterdata.py   【教員提供】データの読み込み（道路・橋・地点・鉄道・公園・Tiny）と Synthetic な街・道路網
├── disastergraph.py  【教員提供】グラフの共通の表し方・経路の確認・Haversine 距離
├── disasterrules.py  【教員提供】交通規制のルール表を道路の辺に対応づける
├── disasterenv.py    【教員提供】災害のイベント（閉塞のシナリオ）と移動のシミュレーション
├── disasterbench.py  【教員提供】4 手法の比較の測定（学生の関数を呼んで計算量を数える）・集計・表
├── disastercheck.py  【教員提供】動作確認（[OK]・[NG]・[未実装]・[エラー]）
├── disasterviz.py    【教員提供】地図・グラフ（matplotlib がなければ文字で表示）
├── data/             道路・鉄道・規制・Tiny のデータ、出典・ライセンス（data/README.md）
└── tests/            unittest（Notebook の学生実装課題を読み込んでテストする。期待値は tests/cases/）
```

教員提供のモジュールには、学生が実装する探索・閉塞・規制・再計画の処理は書いていません（学生の関数を引数で受け取って使います）。

## 7. 使用データとライセンス

| 区分 | データ | ライセンス・出典 |
| --- | --- | --- |
| Real network | 東京都区部の主要道路（8,079 ノード）・**東京湾岸詳細道路ネットワーク**（江東区湾岸部・中央区南部、5,559 ノード）・東京湾岸の橋 290・公園 257（**教育用の仮想的な避難先の候補。公式の指定ではない**） | ODbL（© OpenStreetMap contributors） |
| Real network | 東京都区部の鉄道（62 路線・793 駅、2023 年 12 月 31 日時点） | 国土数値情報（鉄道データ）N02（国土交通省）を加工、CC BY 4.0 |
| Official regulatory | 大震災発生時の交通規制（第一次・第二次）の構造化ルール表 | 警視庁ホームページの内容をもとに**教材の作成者が作成** |
| Hybrid | 実在の道路網 ＋ 教育用の閉塞・リスク・需要・目的地 | — |
| Synthetic | Tiny・人工のグラフ（負の重みを含む）、閉塞、ハザード（リスク）、混雑、情報の遅れ、施設の容量・需要 | 教材の作成者 |
| Historical | **含まれていない**（過去の災害の観測データで、機械判読できて再配布できるものが見つからなかった） | — |

- 帰属表示は [data/licenses/README.md](data/licenses/README.md)、出典・加工・SHA-256 は [data/dataset_sources.md](data/dataset_sources.md)。**データを使った図・結果を公開するときは帰属表示を書きます。**
- 緊急輸送道路（国土数値情報 N10）は「非商用（複製物の再配布を除く）」のため同梱していません。公式の避難場所のデータ・地域危険度・過去の通行実績も同梱していません（[data/optional/README.md](data/optional/README.md)）。
- 実在の道路網に架空の閉塞を加えたデータを、過去の災害の記録と呼ばないでください。

## 8. 実験の手順と注意

- **正しさを先に確かめる**：閉塞・規制した辺を使った経路の数は 0 のはずです（実験のコードが確かめます）。
- **到達できなかった試行を除かない**：平均の時間は、到達率と一緒に示します。
- 比較するときは、閉塞の数・出発地と目的地の組・seed をそろえます。時間は同じデータ・同じ PC で測ります。
- 手法の比較では、**手法の違い**と、**車両の区分・規制・シナリオの違い**を混同しません（同じ規制済みのグラフを与える）。同じ最適コストの別の経路は、どれも正しい答えです。
- Bellman–Ford 法を実道路に使わない理由（計算の負荷）を説明できるようにします。A* がいつも最も速い、Bellman–Ford 法が速い、という結果は期待していません。
- 推定時間は速度の仮定から計算した値で、実測ではありません。リスクスコアは確率ではありません。
- 公式の規制の対応づけは近似です（区間が公式ページに書かれていない部分は仮定。`mapping_confidence`）。**公式の規制図と完全に一致する実用の規制ネットワークではありません。**

### 8.1 徒歩のモデル（2026-12-01 の改訂）

- **車道と歩道は別の地物**です。OpenStreetMap では幹線道路の歩道が別の線として描かれ、車道に foot=no（歩行者の通行禁止）が付くことが多いのですが、この教材の道路網は規模のため歩道の線を含めていません。
  そこで、**foot=no の車道を徒歩の辺として直接は使いません**。
- **東京湾岸**には 2 種類の徒歩のネットワークがあります（`disasterdata.load_waterfront_roads("walk", walk_model=...)`）。
  - **Strict Pedestrian Network**（`"strict"`）：foot=no の車道、歩行者の通行を確かめられない道路トンネル、access=no の道路を使いません。歩道の線がないので、**現実より遠回り・到達できないことがあります**。
  - **Proxy Sidewalk Network**（`"proxy"`、実験の既定）：Strict に**仮想歩道辺**（車道とは別の辺。`walk_kind="proxy_sidewalk"`）を加えます。OSM の歩道の線が区間に沿って並行し、layer・橋が一致し、
    両端の交差点の近くに歩道の線がある区間だけです。道路トンネル・歩道なしのタグがある区間には作りません。根拠と信頼度は `data/real/tokyo_waterfront_proxy_sidewalks.csv`。
  - 仮想歩道辺は並行する歩道を近似する**教育用のモデル**で、近くに歩道の線があることは全区間を通れることを保証しません。**実際の歩道の存在・連続性・通行の可否を現地で確かめたモデルではありません。**
  - 物理的な閉塞は道路の全幅（車道と歩道）に及ぶと仮定し、橋の閉塞では仮想歩道辺も閉塞します。車両だけの交通規制は徒歩に当てません。
- **東京都区部の主要道路の徒歩は Strict だけ**です。歩道・生活道路の線がないので、徒歩の経路は大きく遠回り・到達できないことがあります
  （平常時でも外側 → 都心の 12 組のうち 2 組しか到達できなかった。**実際の徒歩の到達率ではありません**）。そのため、実験 5（Tokyo Earthquake Challenge）は車両だけを比べ、徒歩の詳しい分析は東京湾岸で行います。
- どちらのモデルも仮想的な計算の実験です。**実際の災害時の避難経路の案内には使えません。**

## 9. 独自研究と提出物

- 必須の関数と提供された実験だけでは、チーム課題は完了しません。第18章の候補から**少なくとも 1 つの応用研究**を選び、仮説・比較・反復・可視化・考察・限界を書きます。
- 成果物と提出前のチェックリストは [TASKS.md](TASKS.md)。提出期限・形式・評価基準・生成 AI の利用ルールは【教員記入】。

## 10. チーム開発（Git）

- 各自が `git clone` し、`.venv` は各自で作る（コミットしない）。**全員が何らかの実装・実験に参加します。**
- 同じ Notebook を複数人で**同時に編集すると Git で衝突しやすく**なります。編集の担当と統合担当者を決め、branch → commit → push → Pull Request で統合します。
- コミットの前に「出力をすべてクリア」し、統合後は「再起動」→「すべて実行」で確かめます。

## 11. トラブルシューティング

| 症状 | 対処 |
| --- | --- |
| Kernel の一覧に `.venv` がない | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` の後、VS Code を再読み込み |
| `ModuleNotFoundError: No module named 'disasterdata'` | 第0章の環境確認のセルを実行する。このフォルダ（またはモノレポの親フォルダ）を開く |
| セルが終わらない | BFS・Dijkstra 法で訪問済み・確定済みを更新しているか確かめる。Bellman–Ford 法の走査が V − 1 回で終わるか確かめる。■ で中断して直す（確認のセルは 10 秒で [エラー]（時間切れ）になる。Windows では止まらないので中断する） |
| 実験が遅い | 実道路の実験は 1 回の探索に数ミリ〜数十ミリ秒、実験 5・8 は全体で数十秒かかる（参照実装で「すべて実行」が約 2 分）。図の描画も時間がかかる |
| テストの結果が Notebook と違う | Notebook を保存（Ctrl+S）してからテストを実行する |
| 図の日本語が □ になる | 日本語フォントがない（英語で表示）。matplotlib がなければ文字で表示される |

## 12. 動作確認した環境・既知の制約

| 環境 | 状況 |
| --- | --- |
| Linux（WSL2）、Python 3.12.3 | テストと Notebook の実行（nbclient）を確認済み（教員の開発環境） |
| Windows ネイティブ、Python 3.13・3.14、VS Code での操作、学生による試行 | **未確認** |

既知の制約：高速道路・首都高速道路は道路網に含まれません。道路網は歩道（footway）の線を含みません（「8.1 徒歩のモデル」）。取得した範囲の境界で道路を切っています。交差点の右左折の禁止・道路の幅・時間帯の規制は表していません。所要時間は時刻表・実測ではありません。橋の閉塞はすべて仮想のシナリオで、実際の耐震性・被災の確率を表すものではありません。

## 13. 参考（任意）

- E. W. Dijkstra, "A Note on Two Problems in Connexion with Graphs," *Numerische Mathematik*, 1, 1959.
- R. Bellman, "On a Routing Problem," *Quarterly of Applied Mathematics*, 16(1), 1958 ／ L. R. Ford Jr., *Network Flow Theory*, RAND, 1956（Bellman–Ford 法）.
- P. E. Hart, N. J. Nilsson, B. Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths," *IEEE Transactions on Systems Science and Cybernetics*, 4(2), 1968（A*）.
- 警視庁「大震災発生時の交通規制」：https://www.keishicho.metro.tokyo.lg.jp/kurashi/saigai/shinsai_kisei/kisei/index.html
- 授業の教科書は任意の参考文献で、そのサンプルコードは不要です。
