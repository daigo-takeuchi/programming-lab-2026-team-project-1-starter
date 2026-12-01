# D3：東京圏での大地震発生時の交通規制・道路閉鎖を考慮した経路探索

**首都直下地震を想定した交通ネットワーク・避難経路・動的再計画**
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
この課題では、東京都区部の**実在の主要道路**（OpenStreetMap）と、警視庁が公表している**大震災発生時の交通規制**をもとに作った規則を使い、
BFS・Dijkstra 法による経路探索、道路の閉塞・交通規制の反映、リスクを考えた経路、情報が届くたびの再計画を自分で実装して比べます。

- **教科書のサンプルコードは不要**です。GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。必須の課題・実験は**インターネット接続なし**で実行できます。
- **学生が実装する関数は、すべて Notebook `D3_earthquake_route_planning_starter.ipynb` の中**にあります。`.py` ファイル（教員提供）は編集しません。
- 課題の順番とチェックポイントは [TASKS.md](TASKS.md)。生成 AI（Claude Code など）を使うときの方針は [CLAUDE.md](CLAUDE.md)。

## 2. 学習目標

1. グラフ（ノード・辺・有向・重み）で交通網を表し、**到達可能性（BFS）**と**最短経路（Dijkstra 法）**の違いを説明できる。
2. 道路の**物理的な閉塞**と、**法的な交通規制**（方向・移動手段・車両の区分による）を区別してグラフに反映できる。
3. **リスク調整つきのコスト**を定義し、時間とリスクのトレードオフを説明できる。
4. 情報が届く時刻を区別して**再計画**し、固定の経路と比べた利点と限界を説明できる。
5. 実在のデータ・公式の規制・仮定・Synthetic data を区別して、結果の意味と限界を説明できる。

## 3. 最初にやること（3 ステップ）

1. 「5. Python 環境の準備」に従って `.venv` を作り、`requirements.txt` を入れる。
2. VS Code で `D3_earthquake_route_planning_starter.ipynb` を開き、Kernel に `.venv` を選ぶ。
3. 上から順に実行する（何も実装していなくても最後まで実行でき、動作確認は `[未実装]`、実験は `[スキップ]` と表示されます）。

## 4. 課題（必須と選択）

| 区分 | 関数・内容 | 章 |
| --- | --- | --- |
| 必須（Level 1） | `bfs_reachable`・`dijkstra`・`reconstruct_path`・`calculate_path_cost` | 第3・4章 |
| 必須（Level 2） | `apply_road_closures`・`apply_traffic_restrictions`・`calculate_risk_adjusted_cost`・`find_best_destination`・`replan_route`・`evaluate_routing_strategy` | 第5〜8章 |
| 必須の実験 | 1 Tiny の検証、2 実道路の平常時、3 道路閉塞、4 Tokyo Earthquake Challenge、5 リスクと時間、6 動的再計画 | 第4〜9章 |
| 選択ルート A | `a_star`・`find_alternative_routes`・`simulate_partial_observation`（探索の効率・情報の遅れ） | 第14章 |
| 選択ルート B | `multimodal_shortest_path`（鉄道の運休と帰宅困難者） | 第10章 |
| 選択ルート C | `assign_evacuation_destinations`（避難施設の選択） | 第11章 |
| 選択ルート D | `evaluate_restoration_priority`（道路・橋の復旧。第13章の物資輸送も） | 第12・13章 |
| 共通 | `pareto_front` | 第14章 |
| **独自研究（必須）** | 少なくとも 1 つの応用研究（候補 A〜K） | 第14章 |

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
| `[エラー]` | 予期しない例外（実装の中の誤り） |

## 6. ファイル構成

```text
d3-earthquake-route-planning/
├── D3_earthquake_route_planning_starter.ipynb  ← 学生が編集する（【学生実装課題】セルと記入欄）
├── README.md / TASKS.md / CLAUDE.md / requirements.txt
├── disasterdata.py   【教員提供】データの読み込み（道路・鉄道・施設・Tiny）と Synthetic な街
├── disastergraph.py  【教員提供】グラフの共通の表し方・経路の確認・Haversine 距離
├── disasterrules.py  【教員提供】交通規制のルール表を道路の辺に対応づける
├── disasterenv.py    【教員提供】災害のイベント（閉塞のシナリオ）と移動のシミュレーション
├── disasterbench.py  【教員提供】測定・集計・表
├── disastercheck.py  【教員提供】動作確認（[OK]・[NG]・[未実装]・[エラー]）
├── disasterviz.py    【教員提供】地図・グラフ（matplotlib がなければ文字で表示）
├── data/             道路・鉄道・規制・Tiny のデータ、出典・ライセンス（data/README.md）
└── tests/            unittest（Notebook の学生実装課題を読み込んでテストする）
```

教員提供のモジュールには、学生が実装する探索・閉塞・規制・再計画の処理は書いていません（学生の関数を引数で受け取って使います）。

## 7. 使用データとライセンス

| 区分 | データ | ライセンス・出典 |
| --- | --- | --- |
| Real network | 東京都区部の主要道路（8,079 ノード）・両国周辺の詳細な道路（3,900 ノード）・公園 35 か所 | ODbL（© OpenStreetMap contributors） |
| Real network | 東京都区部の鉄道（62 路線・793 駅、2023 年 12 月 31 日時点） | 国土数値情報（鉄道データ）N02（国土交通省）を加工、CC BY 4.0 |
| Official regulatory | 大震災発生時の交通規制（第一次・第二次）の構造化ルール表 | 警視庁ホームページの内容をもとに**教材の作成者が作成** |
| Hybrid | 実在の道路網 ＋ 教育用の閉塞・リスク・需要・目的地 | — |
| Synthetic | Tiny・Small のグラフ、閉塞、ハザード（リスク）、施設の容量・需要 | 教材の作成者 |
| Historical | **含まれていない**（過去の災害の観測データで、機械判読できて再配布できるものが見つからなかった） | — |

- 帰属表示は [data/licenses/README.md](data/licenses/README.md)、出典・加工・SHA-256 は [data/dataset_sources.md](data/dataset_sources.md)。**データを使った図・結果を公開するときは帰属表示を書きます。**
- 緊急輸送道路（国土数値情報 N10）は「非商用（複製物の再配布を除く）」のため同梱していません。公式の避難場所のデータ・地域危険度・過去の通行実績も同梱していません（[data/optional/README.md](data/optional/README.md)）。
- 実在の道路網に架空の閉塞を加えたデータを、過去の災害の記録と呼ばないでください。

## 8. 実験の手順と注意

- **正しさを先に確かめる**：閉塞・規制した辺を使った経路の数は 0 のはずです（実験のコードが確かめます）。
- **到達できなかった試行を除かない**：平均の時間は、到達率と一緒に示します。
- 比較するときは、閉塞の数・出発地と目的地の組・seed をそろえます。時間は同じデータ・同じ PC で測ります。
- 推定時間は速度の仮定から計算した値で、実測ではありません。リスクスコアは確率ではありません。
- 公式の規制の対応づけは近似です（区間が公式ページに書かれていない部分は仮定。`mapping_confidence`）。**公式の規制図と完全に一致する実用の規制ネットワークではありません。**

## 9. 独自研究と提出物

- 必須の関数と提供された実験だけでは、チーム課題は完了しません。第14章の候補から**少なくとも 1 つの応用研究**を選び、仮説・比較・反復・可視化・考察・限界を書きます。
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
| セルが終わらない | BFS・Dijkstra 法で訪問済み・確定済みを更新しているか確かめる。■ で中断して直す |
| 実験が遅い | 実道路の実験は 1 回の探索に数十ミリ秒、実験全体で数十秒かかる。図の描画も時間がかかる |
| テストの結果が Notebook と違う | Notebook を保存（Ctrl+S）してからテストを実行する |
| 図の日本語が □ になる | 日本語フォントがない（英語で表示）。matplotlib がなければ文字で表示される |

## 12. 動作確認した環境・既知の制約

| 環境 | 状況 |
| --- | --- |
| Linux（WSL2）、Python 3.12.3 | テストと Notebook の実行（nbclient）を確認済み（教員の開発環境） |
| Windows ネイティブ、Python 3.13・3.14、VS Code での操作、学生による試行 | **未確認** |

既知の制約：高速道路・首都高速道路は道路網に含まれません。交差点の右左折の禁止・道路の幅・時間帯の規制は表していません。所要時間は時刻表・実測ではありません。

## 13. 参考（任意）

- E. W. Dijkstra, "A Note on Two Problems in Connexion with Graphs," *Numerische Mathematik*, 1, 1959.
- P. E. Hart, N. J. Nilsson, B. Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths," *IEEE Transactions on Systems Science and Cybernetics*, 4(2), 1968（A*）.
- 警視庁「大震災発生時の交通規制」：https://www.keishicho.metro.tokyo.lg.jp/kurashi/saigai/shinsai_kisei/kisei/index.html
- 授業の教科書は任意の参考文献で、そのサンプルコードは不要です。
