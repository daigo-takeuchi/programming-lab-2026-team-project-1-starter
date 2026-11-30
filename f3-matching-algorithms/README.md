# F3：出会いとマッチングのアルゴリズム ― AI・推薦システム・ソーシャルネットワーク

**Matching Algorithms: AI, Recommender Systems and Social Networks**

マッチングアプリ、就職・転職サービス、SNS で使われる**推薦と相互選択のアルゴリズム**を自分で実装し、適合性・成立率・安定性・計算量を比べます。
さらに、公開統計で校正したシミュレーション（Life Quest）で、マッチングの**後**のキャリア・生活資源・協力・ストレスイベントへの適応を調べ、
発展ルートでは求人の推薦（Career Match）や SNS のネットワーク（Social Connect）にも広げるチーム課題です。

- **教科書のサンプルコードは不要**です。GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。インターネット接続・API キー・アカウント登録もいりません。
- **学生が実装する関数は、すべて Notebook `F3_matching_recommender_starter.ipynb` の中**にあります。`.py` ファイル（教員提供）は編集しません。
- 登場する人物・求人・ネットワークは、公開統計で一部を校正した**架空のデータ**です。実在の人物を評価・診断するものではありません。
- 課題の一覧・達成条件・成果物は [TASKS.md](TASKS.md)。

## 最初にやること（3 ステップ）

1. 「5. Python 環境の準備」に従って `.venv` を作り、`requirements.txt` を入れる。
2. VS Code で `F3_matching_recommender_starter.ipynb` を開き、Kernel に `.venv` を選ぶ。
3. 上から順に実行する（何も実装していなくても最後まで実行でき、動作確認は `[未実装]`、実験は `[スキップ]` と表示されます）。

## 1. Match Engine と 3 つのサービス

```text
Match Engine（共通：特徴量・類似度・Top-K 推薦・希望順位・Greedy・Gale–Shapley・評価）
  ├── Life Match（恋愛・パートナーの一対一マッチング） ── Life Quest（成立後の生活のシミュレーション）
  ├── Career Match（求職者と求人の多対一マッチング）   ── Career Quest（技能の形成とキャリア）
  └── Social Connect（SNS の多対多のつながり）         ── Network Quest（推薦によるネットワークの成長）
```

推薦（候補を選ぶ）・マッチングの成立（相互の合意）・関係の形成・長期的な結果は、**別の段階**として扱います。マッチングの成立数だけをサービスの成功の指標にしません。

## 2. Research Questions

| RQ | 問い |
| --- | --- |
| RQ1 推薦 | 特徴量・類似度・重み・推薦方式で、推薦の順位はどう変わるか |
| RQ2 マッチング | Random・Greedy・Stable matching は、成立率・希望順位・安定性・計算量にどんな違いを生むか |
| RQ3 推薦と相互選択 | 一方的に高く評価されることと、双方が希望することは、どう違うか |
| RQ4 応用領域 | 恋愛・人材採用・SNS では、どんな制約・アルゴリズム・評価指標が必要か |
| RQ5 キャリア | 技能形成・所得・雇用の安定・時間の柔軟性は、将来の選択肢にどう影響するか |
| RQ6 協力と共同生活 | 仕事・家事・休息などの配分の戦略は、2 人の生活条件にどう影響するか |
| RQ7 レジリエンス | 貯蓄・技能・協力・社会的支援は、ストレスイベントの損失と回復にどう影響するか |
| RQ8 ネットワーク | 推薦の方式で、ネットワークの密度・多様性・孤立・コミュニティ間の接続はどう変わるか |
| RQ9 長期的な価値 | 成立数を最大にする方式と、長期的な条件を重視する方式では、何が違うか |
| RQ10 多目的 | 利用者・企業・運営者の目的が一致しないとき、どんなトレードオフが生じるか |

特定のアルゴリズムや人生の戦略が「必ず優れている」という結論は、教材では決めていません。

### 改訂前の F3・F4 との対応

| 改訂前 | 改訂後 |
| --- | --- |
| F3 の RQ1〜RQ3（Random・Greedy・Gale–Shapley の成立率、希望条件の厳しさ、初期適合度） | RQ1・RQ2・RQ3（第2・3章、実験 1・2）。適合性の定義（興味の Jaccard、生活・価値観の一致度、年齢）と Tiny の 10 人を引き継いだ |
| F3 の RQ4〜RQ6（関係継続の確率モデル、成立率と長期の成立率、数学的な安定性と関係の継続） | RQ9（実験 2b）と、数学的な安定性と現実の関係の区別（第3章）。関係の解消の確率モデル（一定のハザード）は、生活機能のシミュレーション（Life Quest）に置き換えた |
| F4（パートナーシップの安定性と意思決定：家事分担・経済的負担・コミュニケーション・意思決定の戦略・外部ストレス） | RQ6・RQ7（第5〜7章、実験 5・6）。家事分担の公平性、外部ストレス、固定と適応の戦略を Life Quest に統合した。繰り返しゲームは発展（第10章）。**F4 の教材自体は残っている** |
| （なし） | 推薦（Top-K）、Career Match（O*NET の技能データ・採用枠）、Social Connect（グラフ推薦・ネットワークの評価）、独自研究（必須） |

## 3. 学修目標

1. 類似度（Jaccard・cosine・一致度）と重み付きの適合性を定義どおりに実装し、Top-K 推薦の順位が何で変わるかを説明できる。
2. 希望順位の Hard constraint と Soft preference を区別し、Greedy と Gale–Shapley を実装して、成立率・希望順位・Blocking pair・計算量を比べられる。
3. 一対一・多対一・多対多のマッチングで、必要な制約と評価指標の違いを説明できる。
4. お金（円/月）と時間（h/週）を区別したモデルで、家計・作業の配分・ストレスイベントを実装できる。
5. レジリエンス（低下・回復・累積の損失・未回復）を定量化し、同じ条件の複数の試行で戦略を比べられる。
6. 実測（公開統計）とモデルの仮定を区別し、結論がどの仮定に依存するかを説明できる。
7. 独自の問いと仮説を立て、実装・実験・考察できる。

## 4. 課題（必須と選択）

| 区分 | 関数 | 扱い |
| --- | --- | --- |
| Level 1 共通の推薦・マッチング | `similarity_score`・`compatibility_score`・`recommend_top_k`・`build_preference_lists`・`greedy_matching`・`stable_matching` | **必須 6** |
| Level 2 Life Quest の基本 | `update_household_budget`・`allocate_household_tasks`・`apply_life_event`・`calculate_resilience` | **必須 4** |
| Level 3 統合 | `simulate_household`・`compare_strategies` | **必須 2** |
| 実験 1〜6（と 2b） | 推薦・マッチング・3 つのサービス・キャリア・協力・レジリエンス・短期と長期 | **必須** |
| ルート A：Life | `predict_mutual_choice`・`adaptive_cooperation` | 選択 |
| ルート B：Career | `calculate_skill_gap`・`recommend_jobs`・`capacity_stable_matching` | 選択 |
| ルート C：Social | `common_neighbor_score`・`recommend_connections`・`evaluate_network` | 選択 |
| 共通 | `pareto_front` | 選択 |
| 独自研究 | 少なくとも 1 つの発展ルート（または統合）を選び、仮説・実装・実験・考察（候補 A〜V、または独自のテーマ） | **必須** |

選択のルートはそれぞれ独立しています（1 つのルートが未実装でも、ほかのルートの実験は実行できます）。全部を実装する必要はありません。

**異常な入力の扱い**：不正な値・知らない方式は `ValueError`、存在しない人（グラフ）は `KeyError`。家計の不足・処理できない作業・未回復は**消さずに記録**します（貯蓄を 0 で切り捨てて赤字を消さない、回復しなかったのに回復の時間を 0 にしない）。

## 5. Python 環境の準備（Windows・VS Code）

| 言葉 | 役割 |
| --- | --- |
| **Python Interpreter** | `.py` ファイルやターミナルのコマンドを実行する Python（VS Code の「Python: Select Interpreter」） |
| **Jupyter Kernel** | Notebook のセルを実行する Python（Notebook の右上「カーネルの選択（Select Kernel）」。Interpreter とは別に選ぶ） |
| **ipykernel** | その Python を Kernel として使うためのパッケージ |

1. **VS Code の拡張機能**：Microsoft の **Python** と **Jupyter** が入っているか確認する。
2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`f3-matching-algorithms`、ZIP の場合は `f3-matching-recommender-starter`）を開く。
3. **仮想環境とパッケージ**（PowerShell、このフォルダの中で）：

   ```powershell
   py -0p                                                  # インストールされている Python の一覧
   py -3.13 -m venv .venv                                  # 3.13 がなければ一覧にあるバージョン（例：py -3.12）
   .\.venv\Scripts\python.exe --version
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   - Python 3.10 以上で動くように作っています。授業の標準は 3.13 です（この教材の動作は Python 3.12 で確認しました。3.13・3.14 は未確認です）。
   - `.\.venv\Scripts\Activate.ps1` が「実行ポリシー」で拒否されても大丈夫です。**仮想環境の中の `python.exe` を直接指定**すれば、ポリシーを変えずに導入できます。
4. **Kernel の選択**：Notebook の右上「カーネルの選択」→「Python Environments」→ `.venv`。「Python: Select Interpreter」でも `.venv` を選ぶ。
5. **確認**：第0章の環境確認のセルで、`Python executable` に `.venv` が含まれることを確かめる。
6. **テスト**：Notebook を**保存**してから `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`（選択課題のテストは、未実装ならスキップ）。

| 表示 | 意味 |
| --- | --- |
| `[OK]` / `[NG]` | 期待どおり／結果が仕様と違う、または変えてはいけないデータが変わった |
| `[未実装]` / `[スキップ]` | 関数がまだ TODO のまま／使う関数が未実装なので実験を実行しなかった |
| `[エラー]` | 予期しない例外（実装の中の誤り）。種類・メッセージ・場所を表示する |

## 6. ファイル構成

```text
f3-matching-algorithms/
├── F3_matching_recommender_starter.ipynb  ← 学生が編集する（【学生実装課題】セルと記入欄）
├── README.md / TASKS.md / requirements.txt
├── matchdata.py   【教員提供】参加者データ・公開統計の読み込み、Synthetic な参加者・選択のデータの生成
├── matchbench.py  【教員提供】マッチングの評価（成立率・希望順位・Blocking pair）、Random のベースライン、時間の測定、分位点
├── matchcheck.py  【教員提供】動作確認（[OK]・[NG]・[未実装]・[エラー]）
├── matchviz.py    【教員提供】グラフ（matplotlib がなければ文字で表示）
├── lifeenv.py     【教員提供】Life Quest の環境（公開統計で校正した値、戦略、イベント、キャリアのモデル）
├── careerenv.py   【教員提供】Career Match の教材データ（O*NET の技能プロフィール、架空の求人・求職者）
├── socialenv.py   【教員提供】Social Connect の教材データ（架空のグラフ、ネットワークの成長のシミュレーション）
├── data/          公開統計（加工済み）・O*NET の抜粋・Tiny データと説明（README・data_dictionary・dataset_sources）
└── tests/         unittest（Notebook の学生実装課題を読み込んでテストする）
```

教員提供のモジュールには、学生が実装する推薦・マッチング・家計・配分・シミュレーションの処理は書いていません。

## 7. データと出典

[data/README.md](data/README.md)・[data/dataset_sources.md](data/dataset_sources.md) を参照。公開統計（賃金構造基本統計調査・家計調査・社会生活基本調査、e-Stat・統計局の利用規約）と O*NET 31.0（CC BY 4.0）を加工して同梱しています。
Speed Dating・SNAP などの研究データは、利用条件・再配布の条件を確認できなかったため同梱していません（[data/optional/README.md](data/optional/README.md)）。
**公開統計から分かるのは集団の平均・分布の一部だけ**です。変数の間の相関や因果関係（技能を学ぶと何円上がるか、など）は教育用の仮定です。

## 8. 性能評価の注意

- 全ペアの適合性の計算（片側 N 人なら N² 回）と、ソート、マッチング本体を**分けて**測る。Gale–Shapley の提案回数の上限（N²）と、実際の Python の実行時間を区別する。
- **正しさを確かめてから**測る（一対一か、受け入れ可能か、Blocking pair）。片側の人数は既定で 300 まで（`matchbench.check_size`）。
- 戦略の比較は、**同じ初期条件・同じ外生的なイベントの列**（先に作る：Common Random Numbers）を使い、状態は戦略ごとにコピーする。平均だけでなく中央値・悪条件（p90）・割合を見る。
- 短い処理は時計を読む時間の影響を受けやすい。データの生成・コピー・描画は測定に含めない。

## 9. 倫理

- 適合性のスコアは設定された希望条件との適合度で、人の価値・能力の評価ではありません。所得・外見・学歴などで人をランキングしません。
- 相互の自由な意思を尊重し、マッチングしないという選択を認めます。結婚・同居・子育てを全員に共通する成功の条件にせず、離別を一律に失敗と定義しません。
- 性別によって職業・家事・育児の役割を固定しません。採用では職務と関係のない属性を使いません。
- 学生本人・同級生の個人情報、SNS の非公開の情報を集めません。実在の人物を評価するサービスを作りません。シミュレーションの結果を実在の人物の診断に使いません。
- 推薦の偏り・人気の集中・フィルターバブルも研究の対象です。利用者の過度な利用をサービスの成功の指標にしません。

## 10. サービス開発への発展（任意）

Notebook 第11章のテンプレート（社会課題・利用者・差別化・アルゴリズム・データ・同意とプライバシー・評価指標・MVP・収益モデル・運用コスト・リスク）で整理できます。
Web アプリ（Streamlit・Flask・FastAPI・SQLite など）は任意で、必須の課題は Notebook の中で完結します。人材紹介や個人情報を扱う事業には法令の確認が必要です（この教材は法令に適合したサービスであるとは主張しません）。

## 11. チーム開発の進め方

- 各自が自分の PC にリポジトリを `git clone` し、`.venv` は各自で作る（`.venv` はコミットしない）。**全員が何らかの実装・実験に参加します。**
- 同じ Notebook を複数人で**同時に編集すると Git で衝突しやすく**なります。最初は編集の担当と統合担当者を決め、branch ごとに作業し、Pull Request で確認してから統合します。
- 独自研究の段階では、機能ごとに別の `.py` ファイルや別の Notebook に分けてかまいません（`importlib.reload` で読み込み直す）。
- コミットの前に「出力をすべてクリア」し、統合後は「再起動」→「すべて実行」で確かめます。

## 12. トラブルシューティング

| 症状 | 対処 |
| --- | --- |
| Kernel の一覧に `.venv` がない | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` の後、VS Code を再読み込み |
| `ModuleNotFoundError: No module named 'matchdata'` | 第0章の環境確認のセルを実行したか確認する。このフォルダ（またはモノレポの親フォルダ）を開く |
| `NameError: name 'stable_matching' is not defined` | Kernel の再起動後に学生実装課題のセルを実行していない。「すべて実行」 |
| セルが終わらない | Gale–Shapley で同じ相手に何度も提案していないか（次に提案する位置を進める）。■ で中断して直す |
| 実験で「時間を比べる前に直してください」 | 一対一・受け入れ可能性の問題がある。第3章の動作確認と unittest を見る |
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

- D. Gale and L. S. Shapley, "College Admissions and the Stability of Marriage," *The American Mathematical Monthly*, 69(1), 1962.
- 公開統計・O*NET の出典は [data/dataset_sources.md](data/dataset_sources.md)。授業の教科書は任意の参考文献で、そのサンプルコードは不要です。
