# E2：CPU・GPU・TPU による計算性能とアルゴリズムの関係 ― 統合 Starter v1.0

## 研究テーマ（提案）：CPU・GPU における計算性能と計算量の比較研究

**Comparing Performance and Computational Complexity on CPU/GPU — Algorithm–Data Structure–Hardware Co-design**

> **E2 の正式なトピック名は「CPU・GPU・TPU による計算性能とアルゴリズムの関係」です。**上の研究テーマは、この Starter が提案するもので、
> チームで変えてかまいません（Stage 5 の独自研究）。

この研究の中心の問いは「GPU は CPU より速いか」ではありません。**データ構造・アルゴリズム・計算の性質（依存関係・並列性・メモリアクセス）が、
CPU・GPU などの計算機の仕組みとどう合うか、そして時間とメモリ（時間資源と空間資源）の使い方にどんな違いが生まれるか**を、
自分で実装し、理論で予想し、測って説明します。**GPU が CPU より速いことは、どの課題・実験の合格の条件でもありません。**

**標準の実験環境は Google Colab** です（`COLAB_GUIDE.md`）。自分の PC（CPU だけ）でも、課題・CPU の実験・理論のモデルはすべて実行できます。
**自分の PC に GPU・CUDA・PyTorch は必要ありません。**教科書のサンプルコードを別にダウンロードする必要もありません。
Run All はインターネットに接続せず、データのダウンロード・ライブラリのインストール・Google Drive のマウント・外部への認証をしません。

---

## このチーム課題への取り組み方

今回のチーム課題では、これまで学んできたPython、データ構造、アルゴリズム、AIなどの知識を活用し、チームで一つの研究・開発テーマに取り組みます。

テーマによっては、これまでの授業よりも難しい内容や、初めて学ぶ技術が含まれています。最初からすべてを理解したり、すべての機能を完成させたりする必要はありません。

まずは基本となる課題から、できるところまで取り組んでみましょう。チームのメンバーと相談しながら、興味のある内容や実装できそうな部分を選び、少しずつ理解と実装を進めてください。

教材では、必修（基本）、発展、オプションなどの区分を設けています。必修（基本）課題は、各テーマの中心的な学習目標です。まずはこの範囲を中心に取り組むことをおすすめします。発展・オプション課題については、チームの進捗や興味に応じて挑戦してみてください。

プレゼンテーションでは、すべての課題を完成させる必要はありません。発表時点で達成したところまでの成果をまとめてください。

実装できた機能や実験結果だけでなく、うまくいかなかったこと、その原因について考えたこと、AIを使って工夫したこと、今後取り組みたいことも、大切な学習成果です。

AIを活用する際には、生成されたコードを理解し、テストや実験を通じて動作を確認しながら進めてみましょう。

チームで協力し、試行錯誤しながら、自分たちなりの成果を積み重ねていくことを目指してください。

### 教材の表記について

- 教材の中で「必須」「全員必須」と書かれた課題が、上の必修（基本）にあたります。「選択」「発展」と書かれた課題が、発展・オプションにあたります。このテーマの範囲は `TASKS.md` と Notebook の最初の章にまとめてあります。
- 「全員必須」「全員」は、ルートや担当にかかわらず、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべての課題を個別に実装しなければならない、という意味ではありません。各メンバーが担当したコードを理解し、説明できるようになることを目指しましょう。時間に余裕があれば、他のメンバーが担当した基本課題も自分で実装してみると、理解が深まります。
- 「到達基準」「達成条件」は、各段階の目標です。発表に参加するための条件ではありません。ただし、後の章の関数や実験が前の章の関数を使う場合があるので、取り組む順番は教材の順番がおすすめです。
- Notebook の【動作確認】の `[NG]`・未実装の表示や、unittest の失敗（FAIL・ERROR）・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録し、発表では実装できた部分と今後の課題を整理して説明しましょう。
- テストの期待値を書き換えたり、失敗したテストを削除したりして、見かけ上の成功を作ることはしないでください。実施していない実験を実施したように書いたり、存在しない結果を作ったりしないでください。
- 関数の仕様（引数・戻り値・入力の条件）、データの扱い、安全・セキュリティ・ライセンスについての「必ず」「必須」は、技術上・安全上の要件です。これらは今までどおり守ってください。

### チーム専用リポジトリと Git/GitHub の進め方

このチーム課題では、教員がチームごとに用意する専用のGitHub private repositoryを使用します。GitHubへの招待を受けた後、自分のチームのリポジトリをcloneして開発を始めてください。共通Starter repositoryは教材の配布元であり、通常のチーム開発では直接cloneする必要はありません。（チーム専用リポジトリの URL は、準備ができた後に教員から案内します。）

今回のチーム課題では、Git/GitHubを利用してチームで開発を進めます。最初はmainブランチを使ったシンプルな開発方法でも構いません。Git/GitHubの操作に慣れてきたら、Branch、Issue、Pull Request、Reviewなども活用してみましょう。

チームの人数や作業内容に応じて、自分たちに合った開発方法を選んでください。AIを活用して実装を進め、テストやデバッグを通じて動作を確認し、チーム内で成果を共有することを目指しましょう。

課題やテストがすべて完成していなくても、発表時点で達成できた成果や、取り組む中で発見した問題、今後の改善案などをまとめることができます。

共同開発を安全に進めるための注意：

- 作業を始める前に `git pull` でチームの最新の状態を取り込み、同じファイル（特に Notebook）を編集するときは事前に相談しましょう。
- 大きな変更は小さなコミットに分け、コミットのメッセージに変更内容を簡単に書きましょう。
- 他のメンバーの成果を無断で削除・上書きしないでください。競合（Conflict）が起きたときは、内容を確かめずに一方の変更を消さないでください。
- push が拒否されたときに force push を使わないでください（履歴の書き換えもしません）。
- API キー・トークン・パスワード・個人情報をコミットしないでください。他のチームのリポジトリや教材を無断で公開しないでください。

## 1. この研究で扱うこと（4 つの階層）

| 階層 | 見るもの | 主な章 |
| --- | --- | --- |
| Algorithm and Data Structure | 時間計算量・**領域計算量**・演算の回数・データ構造・依存関係 | Stage 1・2 |
| Computational Characteristics | 逐次依存・データ並列・分岐・アクセスの規則性・局所性・Arithmetic Intensity・Work・Span | 第2.2〜2.5章・Route A〜D |
| Computer Architecture | CPU（SIMD・マルチコア・キャッシュ）・GPU（SIMT・Warp・Coalescing・転送）・TPU など | 第0.5章・Route F |
| Measured Performance and Resources | wall／CPU／GPU の時間・Speedup・RAM・VRAM・ピーク・帯域・FLOP/s・Scaling | 実験 C1〜C10 |

**時間計算量と領域計算量を同じ重さで扱います**（補助領域・再帰のスタック・一時バッファ・Host と Device のメモリを区別する）。

## 2. Notebook の構成と研究ルート

メインの Notebook は **`E2_cpu_gpu_computational_complexity_starter.ipynb` の 1 つ**です。学生実装課題はすべてこの中にあります。

| Stage | 内容 | 対象 |
| --- | --- | --- |
| 0 | 研究目的・**Google Colab**・実行環境の記録・CPU と GPU の仕組み・計算量の基礎・ルートの選択（`SELECTED_ROUTES`） | 全員 |
| 1 | **基本データ構造と基本アルゴリズム（13 課題）**：ArrayStack・RingQueue・linear_search・binary_search・build_graph・bfs・dfs・bubble／selection／insertion／merge／quick／heap_sort | **全員必須** |
| 2 | **数値計算と並列計算（5 課題）**：sequential_reduce・tree_reduce・matmul_naive・estimate_workload・roofline_point。CPU/GPU の比較・Work–Span・Amdahl・Roofline・転送 | **全員必須** |
| 3 | 研究ルート（下の表） | 選んだルート |
| 4 | 統合評価（Scaling・時間と空間・Pareto）・unittest・結果の保存 | 全員 |
| 5 | 独自研究（仮説・実験計画・比較・考察・再現性） | **全員必須** |
| Appendix | GCP：学科の許可制による発展的な実験環境（任意。必修ではない） | 読む（許可を得た場合は使える） |

| ルート | テーマ | 追加の必須課題 | 必須の合計 |
| --- | --- | --- | --- |
| **A** | Dense Numerical Computing（Blocking・畳み込み・im2col） | matmul_blocked・conv2d_direct・im2col・conv2d_im2col | 22 |
| **B** | Sparse and Irregular Computing（CSR・SpMV・frontier の BFS） | dense_to_csr・csr_matvec・edges_to_csr・bfs_frontier | 22 |
| **C** | Sequential Dependency and Parallel Algorithms（Scan・動的計画法） | prefix_sum_sequential・scan_hillis_steele・scan_blelloch・lcs_full_table・lcs_rolling | 23 |
| **D** | Memory Hierarchy and Data Layout（行と列・gather・AoS/SoA・転置） | axis_sums・gather・aos_to_soa・tiled_transpose | 22 |
| E（発展） | AI and Scientific Computing（量子状態の古典シミュレーション・SNN） | apply_single_qubit_gate・lif_event_step（選択） | — |
| F（発展） | Heterogeneous Computing（TPU・NPU・FPGA・ニューロモルフィック） | なし（理論・調査） | — |

**A〜D から少なくとも 1 つ**を選びます（1 チームで 1 つが基本）。E・F を主要な研究にする場合は、A〜D に相当する計算量・データ構造・性能評価を
含む計画を作り、教員の承認を受けてください。課題の数え方：1 つのセル＝1 つの実装単位（スタック・キューは 1 つのクラスの 4 つのメソッド）。

## 3. 必須の実験と Research Questions

| 実験 | 内容 | RQ |
| --- | --- | --- |
| C1 | スタック・キュー（操作の時間・キューの実装の比較・容量の作り直し） | RQ1・RQ12 |
| C2 | 線形探索と二分探索（N・探す位置・クエリの数・前処理のコストの損益分岐・比較マスクのメモリ） | RQ2・RQ3 |
| C3 | BFS・DFS とグラフの形（キュー・スタックの最大・frontier の幅・表現のメモリ） | RQ4・RQ6 |
| C4 | 6 つのソート（比較・移動の回数・入力の順序・ピークのメモリ） | RQ5 |
| C5 | 配列演算と Reduction（Pure Python・NumPy、足す順序と誤差、一時バッファ） | RQ7 |
| C6 | 行列積（Pure Python・BLAS、べき乗の当てはめ、float64・float32） | RQ8 |
| C7 | CPU と GPU のバックエンドの比較（AXPY・総和・行列積・Batch 探索・ソート・密な行列の BFS） | RQ9・RQ10 |
| C8 | Scaling・時間と空間・Pareto（Stage 4） | RQ13〜RQ15 |
| C9 | Work–Span・Amdahl・Roofline（理論と実測） | RQ11 |
| C10 | Host–Device の転送と end-to-end の時間（GPU がある場合） | RQ10 |

**値の種類を区別して書きます**：実測値（このセッションで測った）・理論値（式）・仮想の値（説明用の仮想の計算機）・公開の値（製品の仕様。出典を書く）。
**GPU を測っていないのに「測った」と書かないでください**（GPU がない場合は理由を表示してスキップします）。

## 4. フォルダの構成

```
e2-computing-performance/
├── E2_cpu_gpu_computational_complexity_starter.ipynb   メインの Notebook（学生実装課題はすべてここ）
├── README.md / TASKS.md / COLAB_GUIDE.md / AI_LEARNING_GUIDE.md / requirements.txt
├── perfenv.py      実行環境の記録・ZIP の安全な展開
├── perfdata.py     合成データ（seed 固定）
├── perfbench.py    時間の計測・統計・結果の保存
├── perfmemory.py   メモリの見積もり・安全上限・計測
├── perfbackend.py  NumPy・PyTorch CPU・GPU・CuPy（GPU は実際に計算できたかで判定）
├── perfmodels.py   Amdahl・Work–Span・べき乗の当てはめ・Pareto・仮想の計算機
├── perfcheck.py    Notebook の動作確認・独立した検証・unittest の実行
├── perfviz.py      図（matplotlib は任意。なければ表）
├── data/           データの説明（データは perfdata.py が作る）
└── tests/          unittest（Notebook の課題のセルを読み込んでテストする）
```
教員提供のモジュールは編集しなくてかまいません（研究のために変えた場合は、変えた内容を報告に書く）。

## 5. 環境の構築と実行

| Level | 環境 | 主な用途 | 対象 |
| --- | --- | --- | --- |
| 1 | 自分の PC | 実装・デバッグ・Git の管理・基本アルゴリズム・unittest | 全員 |
| 2 | Google Colab | **標準の計算性能評価**（CPU/GPU の比較・時間計算量・領域計算量・実測） | 全員（必修の評価） |
| 3 | GCP | 計算資源の構成を変えた発展的な実験（Notebook の Appendix） | 学科の許可を得た学生だけ（任意） |

GCP は必修ではありません。個人の有料契約・クレジットカードの登録は求めません。使う場合は、担当教員の許可の範囲内で、Appendix の手順と注意（Budget alert は課金を自動で止めない・quota は課金の総額の上限ではない・終わったら資源を停止・削除する）に従います。

- **Google Colab（標準）**：`COLAB_GUIDE.md` の手順（ZIP を /content にアップロード → 設定のセルが安全に展開 → ランタイムで CPU か GPU を選ぶ）。
- **自分の PC（CPU）**：Python 3.10 以上と NumPy（`pip install -r requirements.txt`。matplotlib は任意）。VS Code・Jupyter で Notebook を開いて上から実行。
  GPU・CUDA・PyTorch のインストールは不要です（PyTorch がなければ torch のバックエンドは「backend_unavailable」と表示されます）。
- **テスト**：Notebook を保存してから、このフォルダで `python -m unittest discover -s tests`。Colab では Notebook の第4.5章の
  `perfcheck.run_tests(globals())`（今のカーネルの関数でテストする）。**提出前**は `E2_FINAL_ROUTES=A`（選んだルート）を付けると、
  必須の課題の未実装を「失敗」として数えます（TASKS.md）。
- Run All は `QUICK = True` で数分以内（GPU のない PC で約 10〜20 秒の例あり）。研究用の大きな入力は `RUN_LARGE = True` にして、
  メモリの見積もり（`perfmemory.check_budget`）を確かめてから実行します。安全上限は、ローカル 128 MiB・Colab 512 MiB（利用可能な RAM の 10 % 以下）。

## 6. チームでの共同作業（単一の Notebook）

- 同じ Notebook を複数人で同時に編集しない（担当する課題・章を決める）。作業の前に `git pull`。
- コミットの前に **Notebook の出力を消す**。Colab で編集した Notebook は「ダウンロード → リポジトリのファイルを置きかえ → 差分を確かめてコミット」。
- 結果（`results/<run_id>/` の CSV・JSON）は Git 管理外です。報告に必要な表を README・報告にまとめます。

## 7. 既知の制約

- **Google Colab での実行は、Starter の作成者の環境では確かめられていません**（教員の確認の前）。Colab の画面・GPU の種類・ライブラリの版は変わります。
- GPU の測定の部分（C7・C10・Route A・B・C の GPU）は、作成の時点で GPU のない環境でだけ動作を確かめています（GPU がない場合のスキップの動作は確認済み）。
- 時間の測定は環境（共有の計算機・温度・バックグラウンドの処理）で変わります。同じ条件で複数回測って中央値を使います。
- `tracemalloc` は Python のメモリ管理を通った確保だけを数えます（BLAS・GPU のメモリは含まない）。RSS・GPU のメモリはそれぞれ別の範囲です。
- この教材の演算の回数（比較・交換など）は、各課題の説明の数え方に合わせた**教材の定義**です。ライブラリの実装の回数とは一致しません。
- TPU の実測はしません（Route F の理論・調査）。

## 8. 旧版（v0）からの変更

旧版の README・Notebook の説明は `docs/legacy/` にあります（配布物には入りません）。対応は `docs/legacy_mapping.md`。
旧版の `textbook/`（教科書のサンプルコード）は使いません。
