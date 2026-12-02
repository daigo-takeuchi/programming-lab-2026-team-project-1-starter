"""Notebook の Stage 0（研究目的・Colab・アーキテクチャ・計算量の基礎）と Stage 1（基本データ構造と基本アルゴリズム）。
build_notebook.py から呼ぶ（教員用、配布しない）。**完成解答を書かない**（TODO は日本語の手順だけ）"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE, STUB = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE, b.STUB

    # ==================================================================
    # Stage 0
    # ==================================================================
    md("""
# E2：CPU・GPU における計算性能と計算量の比較研究
### Comparing Performance and Computational Complexity on CPU/GPU — Algorithm–Data Structure–Hardware Co-design

**Programming Lab 2026 Team Project 1 ／ E2「CPU・GPU・TPU による計算性能とアルゴリズムの関係」**

> E2 の正式なトピック名は「CPU・GPU・TPU による計算性能とアルゴリズムの関係」です。上のタイトルは、この Starter が提案する研究テーマです。

この研究の中心の問いは「**GPU は CPU より速いか**」ではありません。
**データ構造・アルゴリズム・計算の性質（依存関係・並列性・メモリアクセス）が、CPU・GPU などの計算機の仕組みとどう合うか、
そして時間とメモリ（時間資源と空間資源）の使い方にどんな違いが生まれるか**を、理論と実測の両方から調べます。

## 目次

| Stage | 内容 | 対象 |
| --- | --- | --- |
| **Stage 0** | 研究目的・Google Colab・実行環境・CPU と GPU の仕組み・時間計算量と領域計算量の基礎 | 全員（読む・実行する） |
| **Stage 1** | 基本データ構造と基本アルゴリズム：配列・スタック・キュー・線形探索・二分探索・グラフ・BFS・DFS・6 種類のソート | **全員必須（13 課題）** |
| **Stage 2** | 数値計算と並列計算の基礎：配列演算・Reduction・行列積・CPU/GPU の比較・Work–Span・Amdahl の法則・Arithmetic Intensity・Roofline | **全員必須（5 課題）** |
| **Stage 3** | 選択研究ルート：A 密な数値計算・B 疎で不規則な計算・C 逐次依存と並列アルゴリズム・D メモリ階層とデータ配置（E・F は発展） | **選んだルートが必須（4〜5 課題）** |
| **Stage 4** | 統合評価：時間計算量・領域計算量・実測・メモリ・ハードウェアとの適合・Pareto 評価・unittest | 全員 |
| **Stage 5** | 独自研究：仮説・実験計画・比較・結果・考察・再現性 | **全員必須** |
| **Appendix** | GCP（Google Cloud）：学科の許可制による発展的な実験環境（任意。必修ではない） | 読む（許可を得た場合は使える） |

VS Code・Colab では、見出しの左の矢印で章ごとに折りたためます（Colab は左の「目次」）。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
    md("""
## 学習ロードマップ

```
Stage 0 ─ 環境の確認（Colab／ローカル、CPU／GPU）・ルートの選択（SELECTED_ROUTES）・計算量の基礎
   │
Stage 1 ─ 基本データ構造と基本アルゴリズム（全員、13 課題）
   │      ArrayStack → RingQueue → linear_search → binary_search → build_graph → bfs → dfs
   │      bubble_sort → selection_sort → insertion_sort → merge_sort → quick_sort → heap_sort
   │      実験 C1（スタック・キュー）・C2（探索）・C3（グラフ）・C4（ソート）
   │
Stage 2 ─ 数値計算と並列計算（全員、5 課題）
   │      sequential_reduce → tree_reduce → matmul_naive → estimate_workload → roofline_point
   │      実験 C5（配列演算・Reduction）・C6（行列積）・C7（CPU/GPU）・C9（Work–Span・Roofline）・C10（転送）
   │
Stage 3 ─ 選んだルート（A：4・B：4・C：5・D：4 課題、E：発展 2 課題、F：理論）
   │
Stage 4 ─ 統合評価（C8：Scaling・時間と領域・Pareto）・unittest
   │
Stage 5 ─ 独自研究・まとめ
```

## 研究ルート選択表（Stage 3）

| ルート | テーマ | 中心の問い | 課題 | 必須の合計（Stage 1・2 の 18 ＋） |
| --- | --- | --- | --- | --- |
| **A：Dense Numerical Computing** | 規則的なデータ並列・密な数値計算 | Blocking・im2col は演算量・補助領域・局所性・CPU/GPU の性能をどう変えるか | 4 | **22** |
| **B：Sparse and Irregular Computing** | 疎性・間接参照・負荷の不均衡 | 疎行列（CSR）は密行列より、いつ・なぜ速い（遅い）か | 4 | **22** |
| **C：Sequential Dependency and Parallel Algorithms** | 逐次依存と並列化の限界 | 依存関係（Span）は並列化による高速化をどう制限するか | 5 | **23** |
| **D：Memory Hierarchy and Data Layout** | データ配置とメモリアクセス | 同じ演算量でも、アクセスの順序・データの配置で性能はどれだけ変わるか | 4 | **22** |
| E：AI and Scientific Computing（発展） | ANN・SNN・N 体・量子状態の古典シミュレーション | 計算の構造と計算資源 | 2（選択） | — |
| F：Heterogeneous Computing（発展） | TPU・NPU・FPGA・ニューロモルフィック | どの計算をどの装置に割り当てるか | 理論 | — |

- **A〜D から少なくとも 1 つ**を主要な研究ルートとして選びます（1 チームで 1 つが基本。2 つ選ぶ場合は教員と相談）。
- E・F を主要な研究にしたい場合は、A〜D に相当する計算量・データ構造・性能評価を含む研究計画を作り、**教員の承認**を受けてください。
- **初期設定では全ルートを表示します。全ルートの実装は求めません。**選んでいないルートの動作確認・実験・テストはスキップされます。

### 実装の単位の数え方
課題は「1 つのセル＝1 つの実装単位」です。スタック・キューは 1 つのクラスで、その中の 4 つのメソッド（push・pop・peek・is_empty など）を実装します。
土台のクラス（`StackBase`・`QueueBase`）・データの生成・計測・図・ライブラリとの比較は教員提供です。
""")

    chapter("第0.1章　研究目的：同じ Big-O でも速さが違うのはなぜか", "全員（読む）", "なし",
            "4 つの階層（アルゴリズム・計算の性質・アーキテクチャ・実測）の関係", "なし", "—", "第0.2章")
    md("""
| 階層 | 見るもの | 例 |
| --- | --- | --- |
| **Layer 1：Algorithm and Data Structure** | 時間計算量・領域計算量・演算回数・データ構造・データ配置・依存関係 | 二分探索は O(log N)、マージソートは補助配列 O(N) |
| **Layer 2：Computational Characteristics** | 逐次依存・データ並列・タスク並列・分岐・アクセスの規則性・局所性・Arithmetic Intensity・Work・Span | 二分探索の 1 クエリは逐次依存、クエリどうしは独立 |
| **Layer 3：Computer Architecture** | CPU・SIMD・マルチコア・GPU・SIMT・メモリ階層・Host–Device 転送・TPU など | GPU は同じ命令を多数のスレッドで実行するのが得意 |
| **Layer 4：Measured Performance and Resources** | Latency・Throughput・Speedup・並列化効率・wall／CPU／GPU の時間・RAM・VRAM・Peak・帯域・FLOPS・転送量・Scaling | 小さな入力では GPU の起動・転送の固定コストが勝つ |

**同じ Big-O のアルゴリズムでも**、データ構造・並列性・メモリアクセス・ハードウェアによって実測の性能は大きく変わります。
逆に、**GPU で速くなっても総演算量の Big-O は変わりません**（O(N²) のアルゴリズムは GPU でも O(N²) の演算をします）。
この研究の考え方を **Algorithm–Data Structure–Hardware Co-design**（アルゴリズム・データ構造・ハードウェアを合わせて設計する）と呼びます。

**研究の目標**は「どれが一番速いか」を決めることではなく、**条件（入力の大きさ・データ構造・依存関係・メモリ・装置）による性能の違いを、
自分で実装し、理論で予想し、測って説明すること**です。**GPU が CPU より速いことは、どの実験の合格の条件でもありません。**
""")

    chapter("第0.2章　Google Colab：標準の実験環境", "全員", "なし",
            "Colab で Starter を使う手順、CPU／GPU ランタイム、制約", "なし", "—", "第0.3章")
    md("""
### なぜ Colab を標準にするのか
- 自分の PC に GPU がなくても、ブラウザから Python の Notebook と（割り当てられれば）GPU を使える。
- NumPy・PyTorch などの数値計算の環境が最初から入っていることが多い（**版はセッションごとに変わることがある**ので、記録する）。
- チームで同じ手順を共有しやすい。

### 必ず知っておく制約
- **GPU の割り当ては保証されません**。GPU の種類・CPU の性能・RAM・GPU のメモリもセッションによって違うことがあります。
- 利用時間・利用量の制限があり、**ランタイムが切断されると /content の一時ファイルは消えます**（結果はこまめにダウンロード・保存）。
- 同じ Notebook でもライブラリの版が変わることがあります。
- **Colab を使っても、全員がまったく同じハードウェアで実験できるわけではありません。**だから実行環境を必ず記録します（第0.3章）。
- **CPU と GPU の比較は、同じセッションの中で測った値どうしで行います。**別のセッション（別の GPU・CPU が割り当てられた可能性がある）の値を同じ表で比べるときは、それぞれの環境の記録を並べて示します。
- 有料の契約は必要ありません。GPU が使えないときの進め方は第0.4章と `COLAB_GUIDE.md`。

### Colab での始め方（くわしくは `COLAB_GUIDE.md`。画面のメニューの名前は変わることがあります）
1. Google Colab（https://colab.research.google.com/ ）を開く。
2. この Notebook（`E2_cpu_gpu_computational_complexity_starter.ipynb`）をアップロードして開く。
3. Starter 一式を使えるようにする：**配布された ZIP（`e2-computing-performance-starter.zip`）を左の「ファイル」から /content にアップロード**する
   （次の設定のセルが**安全に**展開します）。または、チームのリポジトリのファイルを /content に置く（方法 B は COLAB_GUIDE.md）。
4. 「ランタイム」→「ランタイムのタイプを変更」で CPU か GPU（例：T4 GPU）を選ぶ（GPU は割り当てられないこともある）。
5. 下の設定のセル・環境の確認のセルを実行して、CPU と GPU が使えるか確かめる。
6. 課題を実装し、【動作確認】と unittest（第4.5章の `perfcheck.run_tests(globals())`）を実行する。
7. 実験を実行し、**結果（results/ の CSV・JSON）と環境の情報をダウンロード**して、チームのリポジトリに反映する（ファイル → ダウンロード → .ipynb も）。

**この Notebook は、インターネットからコード・データを自動で取得しません。Google Drive の自動マウント・外部サービスへの自動の認証もしません。
教員の GitHub の認証情報・API キーは配布しません。自分のトークン・パスワードを Notebook に書かないでください**（出力や Git の履歴に残ります）。
""")
    md(TEACHER + "　**設定**（`SELECTED_ROUTES` をチームで選んだルートに書きかえます）と、Starter のフォルダの確認・教員提供のモジュールの読み込み。")
    code('''
# ---- 研究ルートの選択（チームで選んだルートだけを残す。最初は全部を表示）----
SELECTED_ROUTES = {"A", "B", "C", "D", "E"}
# ---- 実験の規模 ----
QUICK = True          # True：小さな規模（Run All は数分以内）。False：試行の回数を増やす
RUN_LARGE = False     # True：研究用の大きな入力（明示して実行。メモリの見積もりを確かめてから）
SAVE_RESULTS = True   # 実験の結果（集計値だけ）を results/<run_id>/ に保存する

import os, sys, zipfile
from pathlib import Path, PurePosixPath

STARTER_FILES = ("perfenv.py", "perfdata.py", "perfbench.py", "perfmemory.py", "perfbackend.py", "perfmodels.py", "perfcheck.py", "perfviz.py")
IN_COLAB = "google.colab" in sys.modules


def _is_root(p):
    return all((Path(p) / f).is_file() for f in STARTER_FILES)


def _candidates():
    here = Path.cwd()
    cands = [here, here / "e2-computing-performance", here / "e2-computing-performance-starter", here.parent]
    if IN_COLAB:
        cands += [Path("/content/e2-computing-performance-starter"), Path("/content/e2-computing-performance")]
    return cands


def _safe_unzip(zip_path, dest):
    """ZIP を dest に展開する（絶対パス・「..」・リンク・既存のファイルの上書きを拒否）。perfenv.safe_extract_zip と同じ規則"""
    dest = Path(dest).resolve()
    with zipfile.ZipFile(zip_path) as zf:
        plan = []
        for info in zf.infolist():
            parts = PurePosixPath(info.filename.replace("\\\\", "/")).parts
            if info.filename.startswith(("/", "\\\\")) or ".." in parts or (parts and ":" in parts[0]):
                raise RuntimeError(f"危険なエントリがあるので展開しません: {info.filename!r}")
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise RuntimeError(f"シンボリックリンクがあるので展開しません: {info.filename!r}")
            target = (dest / Path(*parts)).resolve()
            if dest not in target.parents:
                raise RuntimeError(f"展開先の外を指すので展開しません: {info.filename!r}")
            if not info.is_dir():
                if target.exists():
                    raise RuntimeError(f"既にあるファイルは上書きしません: {target}")
                plan.append((info, target))
        for info, target in plan:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(info))
    return len(plan)


ROOT = next((c.resolve() for c in _candidates() if _is_root(c)), None)
if ROOT is None and IN_COLAB:
    zips = sorted(Path("/content").glob("e2-computing-performance-starter*.zip"))
    if zips:
        print("ZIP を展開します:", zips[0].name, "→", _safe_unzip(zips[0], "/content"), "ファイル")
        ROOT = next((c.resolve() for c in _candidates() if _is_root(c)), None)
if ROOT is None:
    raise FileNotFoundError("Starter のフォルダ（perfenv.py などがあるフォルダ）が見つかりません。"
                            "Colab では配布された ZIP を /content にアップロードしてから、このセルをもう一度実行してください（COLAB_GUIDE.md）。")
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
missing = [f for f in ("tests/notebook_tasks.py", "tests/test_stage1.py") if not (ROOT / f).is_file()]
if missing:
    raise FileNotFoundError(f"Starter のファイルが足りません: {missing}")

import math, random, statistics, time, platform
import perfenv, perfdata, perfbench, perfmemory, perfbackend, perfmodels, perfcheck, perfviz
from perfcheck import check, check_raises, check_state, run_if_implemented, summary


def route(r):
    """選んだルートなら True。選んでいなければ [スキップ] と表示して False（未選択のルートの確認・実験は実行しない）"""
    if r in SELECTED_ROUTES:
        return True
    print(f"[スキップ] Route {r} は選択されていません（設定のセルの SELECTED_ROUTES）。")
    return False


print("Starter のフォルダ:", ROOT.name, "／ 環境:", "Google Colab" if IN_COLAB else "ローカル", "／ Python", platform.python_version())
print("選んだルート:", sorted(SELECTED_ROUTES), "／ QUICK:", QUICK, "／ RUN_LARGE:", RUN_LARGE, "／ matplotlib:", "あり" if perfviz.AVAILABLE else "なし（表で表示）")
''')
    md(TEACHER + "　**実行環境の確認と記録**。GPU は「実際にメモリを確保して小さな計算をし、同期して結果を戻せたか」で判定します（import できただけでは判断しない）。")
    code('''
BACKENDS = perfbackend.available_backends()
USABLE = perfbackend.usable(BACKENDS)
GPU_BACKEND = next((b for b in perfbackend.GPU_BACKENDS if b in USABLE), None)
SEED = 2026
RUN_ID = perfenv.new_run_id("e2")
ENV = perfenv.environment_info(BACKENDS, dtype="float64 / float32（実験ごとに記録）", seed=SEED,
                               config={"quick": QUICK, "run_large": RUN_LARGE, "routes": sorted(SELECTED_ROUTES)})
ENV["run_id"] = RUN_ID
perfenv.print_environment({k: v for k, v in ENV.items() if k not in ("backends", "config")})
print()
for name, info in BACKENDS.items():
    print(f"  {name:<11} {info['status']:<20} {info.get('device') or ''}  {info.get('detail', '')[:90]}")
if GPU_BACKEND is None:
    print("\\n[スキップ] GPU の実測：使える GPU がありません。CPU の実験・計算量の分析・理論のモデルは実行できます（第0.4章）。")
else:
    print(f"\\nGPU の実測に使うバックエンド: {GPU_BACKEND}（{BACKENDS[GPU_BACKEND]['device']}）")
RECORDER = perfbench.Recorder(RUN_ID, "results")
MEM_LIMIT = perfmemory.default_limit(IN_COLAB)
print("Run All のメモリの安全上限（追加で確保する配列）:", perfmemory.human(MEM_LIMIT))
''')

    chapter("第0.3章　実行環境の記録とベンチマークの基本", "全員（読む）", "なし",
            "何を記録するか、wall と CPU の時間、warmup、統計", "なし", "—", "第0.4章")
    md("""
### 記録する情報（上のセルの `ENV`。取れない値は unknown）
実行日時・Run ID・OS・Python・Colab かローカルか・CPU のモデル・アーキテクチャ・物理／論理コア・RAM（合計・利用可能）・NumPy の版と BLAS・
CPU のスレッドの設定・GPU の有無・モデル・バックエンド・GPU のメモリ（合計・空き）・CUDA runtime・PyTorch／CuPy の版・dtype・seed・実験の設定。
**氏名・Google アカウント・認証情報・IP アドレスは記録しません。**推定した値と測った値を区別します（例：理論ピーク性能は多くの場合 unknown）。

### ベンチマークの基本（`perfbench.measure`）
- **wall-clock time**（経過時間）と **CPU time**（プロセスの CPU の使用時間。複数のスレッドで計算すると wall より大きくなる）を区別する。
- 最初の実行（**cold start**：初期化・キャッシュ・JIT・GPU のコンテキスト）は別に記録し、**warmup** の後に複数回測って**中央値**を代表値にする。
- 1 回が短すぎる処理は、1 回の測定で何回かまとめて実行して 1 回あたりに直す（タイマーの分解能・呼び出しの手間の影響を減らす）。
- 統計：中央値・平均・標準偏差・IQR・p95・最小・最大・試行の数。**少ない試行の p95 は不安定**。外れ値を勝手に除かない。
- 時間の測定と、詳しいメモリの測定（tracemalloc は処理を遅くする）は**別の実行**にする。
- Colab は共有の計算環境なので、ほかの利用者・温度・バックグラウンドの処理の影響を完全には制御できません。**同じ条件で複数回**測ってください。
""")
    chapter("第0.4章　GPU が割り当てられない場合", "全員（読む）", "なし", "GPU なしでできること・代わりの研究計画", "なし", "—", "第0.5章")
    md("""
GPU が使えなくても、**基本データ構造・アルゴリズムの実装、unittest、Pure Python と NumPy の比較、CPU の並列化の分析、時間計算量・領域計算量、
Work–Span、Roofline のモデル、選んだルートの CPU の実験、独自研究**はすべてできます。GPU の実験は理由を表示してスキップします。

ただし **GPU の実測は E2 の標準の研究計画に含まれます**。使える Colab の GPU のセッションで実測を試してください。続けて GPU を確保できない場合は、
**教員が認めた代わりの計画**を使えます：(1) 同じチームの別の人が取った GPU の実測データの共有、(2) 教員が測ったデータ、
(3) 出典と測定条件が明らかな公開データ、(4) 理論的な GPU の性能モデル。
**理論値・仮想の値・公開の測定値・自分たちの実測値をはっきり区別して書き、GPU を測っていないのに「測った」と書かないでください。**
GPU が使えるかどうかは成績の条件ではありません。
""")

    chapter("第0.5章　CPU と GPU の仕組み", "全員（読む）", "なし",
            "CPU・GPU の構造、SIMD と SIMT、メモリ階層、転送", "なし", "—", "第0.6章")
    md("""
### CPU
```
 ┌──────────── CPU ────────────┐
 │ Core 0 ┌Control┐┌ALU/SIMD┐    │   Register（最速・最小）
 │        └───────┘└────────┘    │   L1 cache（コアごと、数十 KB）
 │        L1 / L2                 │   L2 cache（コアごと、数百 KB〜数 MB）
 │ Core 1 …   Core n …            │   L3 cache（共有、数 MB〜数十 MB）
 │ ───────── L3（共有）────────── │
 └──────────────┬────────────────┘
          Main Memory（DRAM、数 GB〜）
```
- **Control Unit**（命令の解読・実行の制御）と **ALU**（演算）、**Register**、**Cache**（L1/L2/L3）、**Main Memory**。
- **CPU も並列に計算します**：1 命令で複数のデータを計算する **SIMD**（例：AVX）、複数の命令を同時に進める **命令レベル並列性（ILP）**・
  **分岐予測**、複数の **コア**（マルチコア）と **スレッド**。プロセスはメモリを分けた実行の単位、スレッドはメモリを共有する実行の単位です。
- 分岐が多く、依存関係が複雑で、アクセスが不規則な処理を、少ないコアで速く進めるのが得意です。

### GPU（一般的な原理。製品ごとの細部は違います）
```
 Host（CPU と Main Memory）  ──PCIe などの転送──▶  Device（GPU）
                                                   ┌ SM（Streaming Multiprocessor など）× 数十〜百以上 ┐
                                                   │  多数の演算器・Register・Shared Memory（オンチップ）│
                                                   │  Warp（NVIDIA：32 スレッド）／Wavefront（AMD）      │
                                                   └──────────── Device Memory（VRAM）──────────────────┘
```
- **SIMT**（Single Instruction, Multiple Threads）：同じ命令を、Warp（または Wavefront）のたくさんのスレッドが別々のデータに実行する。
  スレッドは Thread Block（Workgroup）にまとめられ、ブロックの中では Shared Memory を共有して同期できる。
- **Memory Coalescing**：隣どうしのスレッドが連続した番地を読むと、まとめて速く読める。**ばらばらの番地は遅い**。
- **Branch Divergence**：同じ Warp の中でスレッドの分岐が分かれると、両方の道を順番に実行するので遅くなる。
- **Kernel Launch**（GPU の関数の起動）と **同期**には固定の時間がかかる。**Host–Device の転送**（CPU のメモリ ↔ GPU のメモリ）も時間がかかる。
- **CPU のコアの数と GPU の演算器の数を単純に比べない**：1 つ 1 つの能力・役割が違います。GPU の構造は製品によって違います。

### 計算のバックエンドの階層（比べるときに何が違うかを意識する）
| Level | 例 | 速さの主な理由 |
| --- | --- | --- |
| 1 | Pure Python（for ループ） | インタプリタが 1 要素ずつオブジェクトを処理（遅い） |
| 2 | NumPy（CPU） | コンパイルされたネイティブのコード、SIMD、行列積は BLAS（**複数のスレッドを使うこともある**） |
| 3 | 並列の CPU | BLAS・PyTorch のスレッド、`concurrent.futures`（Python のスレッドは **GIL** のため Python のコードを同時に実行できない） |
| 4 | GPU（PyTorch CUDA・CuPy） | 多数のスレッドの GPU のカーネル。転送・起動の固定コストがある |
| 5 | そのほかのアクセラレータ | TPU・NPU・FPGA など（Route F） |

**Pure Python と最適化された GPU のライブラリだけを比べて、「CPU と GPU のハードウェアの差」と言ってはいけません**（言語・ライブラリ・
アルゴリズム・ハードウェアの差が混ざっています）。同じ PyTorch の CPU と CUDA を比べると、フレームワークの違いの影響を減らせます
（それでも CPU と GPU で内部のアルゴリズムが違うことがあります）。
""")

    chapter("第0.6章　時間計算量と領域計算量", "全員（読む）", "なし",
            "Big-O、最良・平均・最悪、償却、入力サイズの定義、領域の内訳", "なし", "—", "Stage 1")
    md("""
### 時間計算量
- 代表的なオーダー：O(1)・O(log N)・O(N)・O(N log N)・O(N²)・O(N³)・（指数時間 O(2^N)：量子状態の古典シミュレーションなど）。
- **最良・平均・最悪**を区別する（例：線形探索は先頭にあれば 1 回、なければ N 回）。**償却計算量**：たまに重い操作（配列の作り直し）があっても、
  多くの操作の平均で O(1) になること（ArrayStack の push）。
- **Big-O と実行時間は別のもの**：Big-O は入力が大きくなったときの増え方。定数倍・キャッシュ・並列化・ライブラリで実際の時間は変わる。
- **総演算量（Work）と並列に実行した時間を区別する**（第2.4章）。GPU で速くなっても、総演算量の Big-O は変わらない。
- **入力サイズの定義を書く**：配列 N、Batch 探索 N と Q、グラフ V と E、行列積 M・K・N、疎行列 shape と nnz、畳み込み H・W・K。

### 領域計算量（メモリ）
| 区別すること | 例 |
| --- | --- |
| 入力・出力・**補助領域**（アルゴリズムが追加で使う） | マージソートの補助配列 O(N)、ヒープソートは O(1) |
| 再帰のスタック | クイックソートの再帰の深さ |
| Peak Memory（同時に使う最大） | 一時的な配列を含めた最大 |
| 一時バッファ・ライブラリの作業領域 | NumPy の式 `a*x + y` は途中の配列 `a*x` を作る |
| Host Memory（RAM）と Device Memory（VRAM）・転送用のバッファ | **RAM と VRAM を単純に足して比べない** |

- **In-place**（入力の場所で書きかえる）と **Out-of-place**（新しい出力を作る）、**総メモリ量**と**補助領域の計算量**、
  **メモリの使用量**（どれだけ持つか）と**メモリのアクセス量**（どれだけ読み書きするか）を区別します。
- Python の list は「オブジェクトへの参照」の配列で、数値はそれぞれ別のオブジェクトです。NumPy の配列は同じ型の数値を連続したメモリに並べます（第1.1章）。
""")
    md(TEACHER + "　**学生実装課題の準備**（課題のセルが使う土台のクラス。テストもこのセルを読み込みます。**編集しないでください**）。")
    code('''
# 【学生実装課題の準備】（このセルは編集しない）
import math


class StackBase:
    """ArrayStack の土台（教員提供）。固定長の配列 self._data（None で埋めた list）と、入っている要素の数 self._size を持つ。

    self._data[0] が一番下、self._data[self._size - 1] が一番上（top）。self._size 以上の場所は None。
    記録用の数：resizes（配列を作り直した回数）・copied（作り直しで写した要素の数の合計）・max_size（要素の数の最大）
    """

    def __init__(self, capacity=4):
        if capacity < 1:
            raise ValueError("capacity は 1 以上")
        self._data = [None] * capacity
        self._size = 0
        self.resizes = 0
        self.copied = 0
        self.max_size = 0

    def __len__(self):
        return self._size

    @property
    def capacity(self):
        return len(self._data)

    def __repr__(self):
        return f"{type(self).__name__}(size={self._size}, capacity={len(self._data)})"


class QueueBase:
    """RingQueue の土台（教員提供）。固定長の配列 self._data をリング（輪）として使う。

    self._head : 先頭（次に取り出す要素）の位置。要素は self._head から順に self._size 個（最後の要素の次は位置 0 に戻る）。
    growable   : True なら満杯のとき配列を 2 倍にする。False なら満杯のときの追加は OverflowError。
    記録用の数：resizes・copied・max_size（StackBase と同じ意味）
    """

    def __init__(self, capacity=4, growable=True):
        if capacity < 1:
            raise ValueError("capacity は 1 以上")
        self._data = [None] * capacity
        self._head = 0
        self._size = 0
        self.growable = growable
        self.resizes = 0
        self.copied = 0
        self.max_size = 0

    def __len__(self):
        return self._size

    @property
    def capacity(self):
        return len(self._data)

    def __repr__(self):
        return f"{type(self).__name__}(size={self._size}, capacity={len(self._data)}, head={self._head})"
''')

    # ==================================================================
    # Stage 1
    # ==================================================================
    stage("Stage 1　基本データ構造と基本アルゴリズム（全員必須）", """
全員が実装する 13 の課題です（スタック・キュー・探索 2・グラフの表現・BFS・DFS・ソート 6）。各課題のすぐ下の【動作確認】で [OK] になることを
確かめながら進めてください。**Notebook の動作確認に加えて、unittest の成功も必要です。**Notebook を保存してから、このフォルダで
`python -m unittest discover -s tests` を実行する（Colab では第4.5章の `perfcheck.run_tests(globals())`）と、実装した課題のテストが実行されます。
**Notebook の動作確認がすべて [OK] でも、正しさが完全に保証されるわけではありません。**選んでいないルート・未実装の課題・GPU がない場合の
スキップ（skipped）は想定どおりです。ただし**最終の提出で必須の課題が未実装のままスキップされている場合は合格になりません**（TASKS.md）。

**操作の回数（比較・交換・push など）も仕様の一部です。**研究の指標（比較回数・キューの最大の大きさなど）がずれると、
実験の結論がずれるので、unittest で確かめます。数え方は各課題の説明のとおりにしてください。
""")

    # ---------------- 1.1 配列 ----------------
    chapter("第1.1章　配列とメモリの表現（Python の list・NumPy の配列・GPU の Tensor）", "全員（読む・実行する）", "なし",
            "連続したメモリ・dtype・shape・stride・view と copy、同じ N 個の数のメモリの違い", "—", "バイト数", "第1.2章")
    md("""
| | Python の list | NumPy の ndarray | GPU の Tensor（PyTorch CUDA） |
| --- | --- | --- | --- |
| 中身 | **オブジェクトへの参照（ポインタ）**の動的配列。数値は別々のオブジェクト | 同じ **dtype** の値を**連続したメモリ**に並べる | GPU のメモリ（VRAM）に並べる |
| 1 要素 | 参照 8 バイト＋float のオブジェクト 24 バイト | float64 は 8 バイト、float32 は 4 バイト | dtype による |
| 形 | 1 次元（入れ子で 2 次元） | **shape**（各次元の長さ）と **stride**（次の要素までのバイト数） | shape・stride |
| 要素へのアクセス | 参照をたどる | 先頭の番地 + 添字 × stride | GPU のカーネルの中から |

- **動的配列**（list・ArrayStack）は、容量が足りなくなると大きな配列を作り直して写す（第1.2章）。**固定長の配列**はそのまま。
- NumPy の切り出し `a[::2]`・転置 `a.T` は多くの場合 **view**（同じメモリを別の stride で見る。コピーしない）。`a.copy()` は **copy**。
  view を書きかえると元の配列も変わります。連続していない（non-contiguous）配列は、ライブラリの中でコピーされることがあります（Route D）。
- `ndarray.nbytes` はデータ本体のバイト数だけ（配列のヘッダは含まない）。`sys.getsizeof(list)` は**参照の配列の分だけで、中の数値は含まない**。
""")
    md(TEACHER + "　同じ N 個の数を list と NumPy の配列で持つときのメモリ（計測の範囲の違いに注意）。")
    code('''
import numpy as np
rows = [perfmemory.list_vs_array_bytes(n) for n in (10, 1_000, 100_000)]
print(perfbench.table(rows, ["n", "list_getsizeof", "list_deep", "ndarray_nbytes", "ndarray_getsizeof", "per_element_list", "per_element_ndarray"]))
a = np.arange(12, dtype=np.float64).reshape(3, 4)
print("\\nshape", a.shape, "strides", a.strides, "／ 転置 a.T の strides", a.T.strides, "（view：同じメモリ）", np.shares_memory(a, a.T))
print("a[:, 1]（列）は連続か:", a[:, 1].flags["C_CONTIGUOUS"], "／ a[1, :]（行）は連続か:", a[1, :].flags["C_CONTIGUOUS"])
''')
    md(THINK + "　list の 1 要素あたりのバイト数が ndarray より大きいのはなぜですか。`list_getsizeof` と `list_deep` の違いは何を数えているかの違いですか。")

    # ---------------- 1.2 スタック ----------------
    chapter("第1.2章　スタック（ArrayStack：LIFO・動的配列・償却計算量）", "Level 1（必須）", "なし",
            "push・pop の計算量、配列の作り直しと償却 O(1)、DFS・再帰との関係", "C1", "resizes・copied・max_size", "第1.3章")
    md("""
**スタック**は、最後に入れたものを最初に取り出す（**LIFO**：Last In, First Out）データ構造です。
`ArrayStack` は**固定長の配列**（`self._data`）の上に作ります。**容量が足りなくなったら 2 倍の大きさの配列を作り、要素を写します**。

```
push(1), push(2)          push(3)：満杯 → 容量 2 → 4 に作り直し（1, 2 を写す：copied += 2, resizes += 1）
 _data = [1, 2]    →     _data = [1, 2, 3, None]   _size = 3   top は _data[2]
```
- 作り直しは O(n) だが、容量を 2 倍にするので、n 回の push で写す要素の合計は 1 + 2 + 4 + … < 2n。**1 回あたり償却 O(1)**。
- **DFS（第1.6章）**はスタックで「後で調べる頂点」を管理します。再帰呼び出しも、コンピュータの中ではスタック（呼び出しスタック）で実現されています。
- 1 つのスタックを多数のスレッドが同時に push・pop すると、top の位置の更新が**競合**します（同期が必要で、並列化しにくい）。
""")
    task(1, "E2-1.1 ArrayStack", "LIFO・動的配列・償却計算量", '''
class ArrayStack(StackBase):
    """固定長の配列（self._data）を使うスタック。土台の StackBase（準備のセル）が _data・_size・resizes・copied・max_size を用意している。
    Python の list の append・pop・insert は使わずに、self._data[添字] への代入と self._size で実装すること。"""

    def push(self, x):
        """x を一番上に積む。

        - 満杯（self._size == len(self._data)）なら、先に**長さ 2 倍**の新しい配列（None で埋める）を作り、
          今の要素 self._data[0]〜self._data[self._size − 1] を同じ位置に写して、self._data をそれに置きかえる。
          このとき self.resizes を 1、self.copied を写した要素の数だけ増やす。
        - self._data[self._size] に x を置き、self._size を 1 増やす。self.max_size を更新する。
        """
        raise NotImplementedError("学生実装課題")

    def pop(self):
        """一番上の要素を取り出して返す。空なら IndexError。
        取り出した場所は None に戻す（参照を残さない）。配列は小さくしない。"""
        raise NotImplementedError("学生実装課題")

    def peek(self):
        """一番上の要素を返す（取り出さない）。空なら IndexError。"""
        raise NotImplementedError("学生実装課題")

    def is_empty(self):
        """要素がなければ True。"""
        raise NotImplementedError("学生実装課題")
''')
    hints('''
`push` の満杯の判定は `self._size == len(self._data)`。新しい配列は `[None] * (2 * len(self._data))`。
写すのは `for i in range(self._size): new[i] = self._data[i]` のような for 文で（list のメソッドに任せない）。
''', '''
`pop`：`self._size` を 1 減らしてから、その位置の値を取り出して None を入れる。空の判定を最初に。
''')
    md(CHECK)
    code('''
def _stack_demo():
    s = ArrayStack(2)
    for x in (1, 2, 3):
        s.push(x)
    info = (len(s), s.capacity, s.resizes, s.copied, s.peek())
    popped = [s.pop() for _ in range(3)]
    return info, popped, s.is_empty(), s.max_size, s._data


check("ArrayStack：push 3 回（容量 2 → 4）と pop 3 回", _stack_demo, (),
      expected=((3, 4, 1, 2, 3), [3, 2, 1], True, 3, [None, None, None, None]))
check_raises("ArrayStack：空の pop は IndexError", lambda: ArrayStack(1).pop(), (), IndexError)
check_raises("ArrayStack：空の peek は IndexError", lambda: ArrayStack(1).peek(), (), IndexError)


def _stack_many(n):
    s = ArrayStack(1)
    for i in range(n):
        s.push(i)
    return s.resizes, s.copied, s.capacity, [s.pop() for _ in range(3)]


check("ArrayStack：容量 1 から 100 回 push（作り直し 7 回、写した要素 1+2+…+64 = 127）", _stack_many, (100,),
      expected=(7, 127, 128, [99, 98, 97]))
''')

    # ---------------- 1.3 キュー ----------------
    chapter("第1.3章　キュー（RingQueue：FIFO・リングバッファ）", "Level 1（必須）", "第1.2章（考え方）",
            "enqueue・dequeue の計算量、wrap-around、固定容量と動的拡張、BFS の frontier", "C1", "resizes・copied・max_size・_head", "第1.4章")
    md("""
**キュー**は、最初に入れたものを最初に取り出す（**FIFO**：First In, First Out）データ構造です。

| 実装 | dequeue（先頭の取り出し） | 説明 |
| --- | --- | --- |
| Python の list と `pop(0)` | **O(n)** | 残りの要素をすべて前に詰める（データの移動） |
| `collections.deque` | O(1) | 両端の操作が O(1) の、ブロックをつないだ構造（ライブラリ） |
| **リングバッファ**（この課題） | O(1) | 固定長の配列を輪として使い、先頭の位置 `_head` だけを動かす |

```
容量 3、growable=False：enqueue(1),(2),(3) → [1, 2, 3] head=0 size=3（満杯）
dequeue() → 1         → [None, 2, 3] head=1 size=2
enqueue(4) → 最後の次は位置 0 に戻る（wrap-around）→ [4, 2, 3] head=1 size=3
次に追加する位置 = (head + size) % 容量 ／ 先頭を取り出したら head = (head + 1) % 容量
```
- **固定容量**（growable=False）：満杯で追加すると OverflowError。**動的拡張**（growable=True）：2 倍の配列に、**先頭から順に**位置 0 から写し直す（head = 0）。
- BFS（第1.5章）は、次に調べる頂点の集まり（**frontier**）をキューで管理します。
- 1 つのキューを多数の GPU のスレッドが同時に操作すると、head・末尾の位置の更新で**競合**が起きます（同期・アトミック操作が必要）。
  GPU の BFS が「段ごとの frontier の配列」を使う（Route B）のはこのためです。
""")
    task(1, "E2-1.2 RingQueue", "FIFO・リングバッファ・wrap-around", '''
class RingQueue(QueueBase):
    """リングバッファのキュー。土台の QueueBase（準備のセル）が _data・_head・_size・growable・resizes・copied・max_size を用意している。
    list の append・pop・insert・collections.deque は使わずに、添字の計算（% 容量）で実装すること。"""

    def enqueue(self, x):
        """x を末尾に追加する。

        - 満杯（self._size == len(self._data)）のとき：growable が False なら OverflowError（何も変えない）。
          True なら、長さ 2 倍の新しい配列を作り、**先頭の要素から順に**新しい配列の位置 0, 1, 2, … に写す。
          self._head を 0 にし、self.resizes を 1、self.copied を写した要素の数だけ増やす。
        - 末尾の次の位置 (self._head + self._size) % 容量 に x を置き、self._size を 1 増やす。self.max_size を更新する。
        """
        raise NotImplementedError("学生実装課題")

    def dequeue(self):
        """先頭の要素を取り出して返す。空なら IndexError。取り出した場所は None にし、self._head を 1 進める（容量で割った余り）。"""
        raise NotImplementedError("学生実装課題")

    def peek(self):
        """先頭の要素を返す（取り出さない）。空なら IndexError。"""
        raise NotImplementedError("学生実装課題")

    def is_empty(self):
        """要素がなければ True。"""
        raise NotImplementedError("学生実装課題")
''')
    hints('''
位置の計算はすべて「% len(self._data)」。i 番目（先頭から）の要素は `self._data[(self._head + i) % 容量]`。
''', '''
拡張のとき、新しい配列の位置 i に「先頭から i 番目の要素」を写す。写した後は `self._head = 0`。
''')
    md(CHECK)
    code('''
def _queue_fixed():
    q = RingQueue(3, growable=False)
    for x in (1, 2, 3):
        q.enqueue(x)
    first = q.dequeue()
    q.enqueue(4)                       # 位置 0 に戻る（wrap-around）
    layout = (list(q._data), q._head, len(q))
    rest = [q.dequeue() for _ in range(3)]
    return first, layout, rest, q.is_empty()


check("RingQueue：固定容量 3 の wrap-around", _queue_fixed, (),
      expected=(1, ([4, 2, 3], 1, 3), [2, 3, 4], True))


def _queue_full():
    q = RingQueue(2, growable=False)
    q.enqueue("a")
    q.enqueue("b")
    q.enqueue("c")


check_raises("RingQueue：固定容量で満杯の追加は OverflowError", _queue_full, (), OverflowError)
check_raises("RingQueue：空の dequeue は IndexError", lambda: RingQueue(2).dequeue(), (), IndexError)


def _queue_grow():
    q = RingQueue(2)
    q.enqueue("a")
    q.enqueue("b")
    q.dequeue()
    q.enqueue("c")                     # [c, b] head=1
    q.enqueue("d")                     # 満杯 → 4 に拡張：[b, c, None, None] head=0 → d を位置 2
    return list(q._data), q._head, q.resizes, q.copied, q.peek(), [q.dequeue() for _ in range(3)], q.max_size


check("RingQueue：wrap-around の後の拡張（先頭から順に写す）", _queue_grow, (),
      expected=(["b", "c", "d", None], 0, 1, 2, "b", ["b", "c", "d"], 3))
''')

    # ---------------- 1.4 探索 ----------------
    chapter("第1.4章　線形探索と二分探索", "Level 1（必須）", "なし",
            "比較回数、最良・平均・最悪、ソート済みの前提、lower_bound、逐次依存と Batch", "C2", "index・comparisons", "第1.5章")
    md("""
**線形探索**は先頭から順に比べ、最初に一致した位置を返します（**早期終了**）。最良 1 回・最悪 N 回、平均は一致する位置による（O(N)）。
**二分探索**は**ソート済み**の配列で、探す範囲を半分ずつにします。この教材は **lower_bound 方式**（key 以上の最初の位置を求めてから、
その位置の値が key か確かめる）で、**重複があっても最初の位置**を返します（「どれか 1 つの位置」を返す方式と区別する）。

```
a = [1, 3, 3, 3, 5, 8]、key = 3（lo = 0, hi = 6 の半開区間 [lo, hi)）
mid=3: a[3]=3 < 3? いいえ → hi=3   mid=1: a[1]=3 < 3? いいえ → hi=1   mid=0: a[0]=1 < 3? はい → lo=1
lo == hi == 1 → a[1] == 3 → 位置 1（比較：ループの中の a[mid] < key が 3 回 ＋ 最後の a[lo] == key が 1 回 = 4 回）
```
- 1 つのクエリの中では、**次に見る位置が前の比較の結果に依存**します（逐次依存。Span = O(log N)）。
- **多数のクエリ（Batch）どうしは独立**なので、クエリごとに並列に処理できます（GPU の `searchsorted`）。
- GPU で「配列全体を一度に比べて最初の一致を選ぶ」方法は、**早期終了をしない**ので、総演算量は常に N です（線形探索の逐次版とは処理が違う）。
""")
    task(1, "E2-1.3 linear_search", "線形探索・早期終了・比較回数", '''
def linear_search(a, key):
    """a の先頭から順に key と比べ、**最初に一致した位置**と比較回数を (index, comparisons) で返す。

    - 比較回数：a[i] == key を評価した回数（一致した回も数える）。
    - 見つからなければ (-1, len(a))。空の配列なら (-1, 0)。a を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''')
    md(CHECK)
    code('''
check("linear_search：重複の最初の位置", linear_search, ([5, 3, 7, 3], 3), expected=(1, 2))
check("linear_search：先頭", linear_search, ([5, 3, 7, 3], 5), expected=(0, 1))
check("linear_search：存在しない値", linear_search, ([5, 3, 7, 3], 9), expected=(-1, 4))
check("linear_search：空の配列", linear_search, ([], 1), expected=(-1, 0))
''')
    task(1, "E2-1.4 binary_search", "二分探索・lower_bound・逐次依存", '''
def binary_search(a, key):
    """ソート済み（昇順）の a から key を探し、**最初に一致する位置**と比較回数を (index, comparisons) で返す（lower_bound 方式）。

    手順（半開区間 [lo, hi)）：lo = 0, hi = len(a)。lo < hi の間、mid = (lo + hi) // 2 として a[mid] < key を比べ（比較 1 回）、
    True なら lo = mid + 1、False なら hi = mid。ループの後、lo < len(a) なら a[lo] == key を比べ（比較 1 回）、等しければ (lo, 比較回数)。
    それ以外は (-1, 比較回数)。空の配列なら (-1, 0)。a を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''')
    hints('''
ループの中の比較は「a[mid] < key」の 1 種類だけ。== でループを早く終えないこと（重複の最初の位置が求まらなくなる）。
''')
    md(CHECK)
    code('''
A = [1, 3, 3, 3, 5, 8]
check("binary_search：重複の最初の位置（比較 4 回）", binary_search, (A, 3), expected=(1, 4))
check("binary_search：存在しない値（間）", binary_search, (A, 4), expected=(-1, 4))
check("binary_search：すべてより大きい値", binary_search, (A, 9), expected=(-1, 2))
check("binary_search：すべてより小さい値", binary_search, (A, 0), expected=(-1, 4))
check("binary_search：空の配列", binary_search, ([], 1), expected=(-1, 0))
check("binary_search：末尾", binary_search, (A, 8), predicate=lambda r: r[0] == 5)
''')

    # ---------------- 1.5 グラフ ----------------
    chapter("第1.5章　グラフの表現と BFS", "Level 1（必須）", "第1.3章（RingQueue）",
            "隣接リストと隣接行列、O(V+E)、visited を記録するタイミング、frontier", "C3", "order・dist・max_queue・enqueues", "第1.6章")
    md("""
| 表現 | メモリ | 隣の頂点を列挙 | 辺 (u, v) があるか |
| --- | --- | --- | --- |
| **隣接リスト**（頂点ごとの隣のリスト） | O(V + E)（無向グラフは 1 本の辺を両方向に持つので 2E 個） | 次数に比例 | 次数に比例 |
| **隣接行列**（V × V の 0/1） | **O(V²)**（疎なグラフでは無駄が多い） | O(V) | O(1) |
| 辺のリスト | O(E) | O(E) | O(E) |
| CSR（Route B） | O(V + E)（連続した配列 2 つ） | 次数に比例、連続アクセス | 次数に比例 |

**BFS（幅優先探索）**：始点から近い順に訪問します。**キュー**で frontier を管理し、**キューに入れるときに訪問済み（dist を決める）にします**。
取り出すときに訪問済みにすると、同じ頂点を何度もキューに入れてしまいます（重複の enqueue）。
各頂点は 1 回だけキューに入り、各辺は（無向なら 2 回）調べるので、隣接リストなら **O(V + E)**、隣接行列なら O(V²) です。
重みのないグラフでは、BFS の dist が最短の辺の数になります。**同じ段（距離）の frontier の頂点は互いに独立に処理できる**ので、
段ごとに並列化できます（GPU の BFS の考え方。段の数だけ同期が必要）。
""")
    task(1, "E2-1.5 build_graph", "隣接リストと隣接行列", '''
def build_graph(n, edges, directed=False):
    """頂点 0〜n−1 と辺のリスト edges（(u, v) の組）から (隣接リスト, 隣接行列) を返す。

    - 隣接リスト adj：adj[u] は u の隣の頂点の**昇順のリスト（重複なし）**。directed=False（無向）なら (u, v) で u→v と v→u の両方を入れる。
      自己ループ (u, u) は adj[u] に u を 1 回だけ入れる。同じ辺が何度あっても 1 回。
    - 隣接行列 matrix：n × n の list の list。辺 u→v があれば matrix[u][v] = 1、なければ 0。
    - 頂点の番号が 0〜n−1 の外なら ValueError。edges を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''')
    md(CHECK)
    code('''
check("build_graph：無向・重複の辺・自己ループ", build_graph, (4, [(0, 1), (1, 2), (0, 1), (3, 3)]),
      expected=([[1], [0, 2], [1], [3]], [[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]))
check("build_graph：有向", build_graph, (3, [(0, 1), (2, 1)], True), expected=([[1], [], [1]], [[0, 1, 0], [0, 0, 0], [0, 1, 0]]))
check_raises("build_graph：範囲外の頂点は ValueError", build_graph, (3, [(0, 5)]), ValueError)
''')
    task(1, "E2-1.6 bfs", "BFS・キュー・frontier", '''
def bfs(adj, start):
    """隣接リスト adj のグラフを start から幅優先探索して、辞書を返す。

    {"order": 訪問した順（キューから取り出した順）の頂点のリスト,
     "dist": 各頂点の距離（辺の数）のリスト（到達できない頂点は -1）,
     "max_queue": キューに入っている要素の数の最大（各 enqueue の直後の len(キュー) の最大）,
     "enqueues": enqueue した回数（start を含む）}

    - キューは第1.3章の RingQueue(4)（容量 4・拡張あり）を使う。
    - start を dist 0 にして enqueue する。取り出した頂点 v の隣を adj[v] の順に調べ、dist が -1 の頂点だけ、
      **enqueue する時点で** dist を決めて enqueue する。
    - start が 0〜len(adj)−1 の外なら ValueError。adj を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''')
    hints('''
`dist = [-1] * len(adj)` が visited の役目もする（-1 なら未訪問）。
''', '''
max_queue は、enqueue の直後に `len(q)` と比べて更新する（start の enqueue の直後は 1）。
''')
    md(CHECK)
    code('''
G6 = [[1, 2], [0, 3], [0, 3], [1, 2, 4], [3], []]      # 0-1, 0-2, 1-3, 2-3, 3-4、頂点 5 は孤立
check("bfs：順序・距離・キューの最大・enqueue の回数（手計算）", bfs, (G6, 0),
      expected={"order": [0, 1, 2, 3, 4], "dist": [0, 1, 1, 2, 3, -1], "max_queue": 2, "enqueues": 5})
check("bfs：距離は独立した方法（辺の緩和のくり返し）と一致", bfs, (G6, 3),
      predicate=lambda r: r["dist"] == perfcheck.reachable_distances(G6, 3))
check("bfs：星形（中心から）はキューが一度に大きくなる", bfs, ([[1, 2, 3, 4], [0], [0], [0], [0]], 0),
      predicate=lambda r: r["max_queue"] == 4 and r["enqueues"] == 5)
check_raises("bfs：範囲外の start は ValueError", bfs, (G6, 6), ValueError)
''')

    # ---------------- 1.6 DFS ----------------
    chapter("第1.6章　DFS（反復型、スタックを使う）", "Level 1（必須）", "第1.2章（ArrayStack）",
            "LIFO による深さ優先、探索の順序の仕様、スタックの最大、再帰との関係", "C3", "order・max_stack・pushes", "第1.7章")
    md("""
**DFS（深さ優先探索）**は、行けるところまで深く進んでから戻ります。**反復型**はスタックを使います。この教材の仕様：

1. start を push する。2. pop した頂点 v が訪問済みなら飛ばす。3. 未訪問なら訪問して、**隣を降順に**（`reversed(adj[v])`）、
   未訪問のものだけ push する（すると**番号の小さい隣から**先に取り出される）。

この仕様の訪問の順は、**再帰型の DFS**（番号の小さい隣から再帰する）の訪問の順と同じになります。正しい DFS の順序は一般に複数ありますが、
テストを決定的にするため、この順序に決めています。**DFS は一般に最短経路を返しません。**
この方法では同じ頂点が複数回スタックに入ることがある（取り出したときに訪問済みなら飛ばす）ので、スタックの大きさは最大 O(E) になりえます。
再帰型では呼び出しの深さが最大 O(V) で、深いグラフ（一直線のグラフなど）では Python の再帰の上限（RecursionError）に当たることがあります。
DFS は「次に進む頂点が前の結果に依存する」ので**逐次依存が強く、GPU で並列化しにくい**アルゴリズムです（無理に GPU で実装しない）。
""")
    task(1, "E2-1.7 dfs", "反復型 DFS・LIFO・スタックの最大", '''
def dfs(adj, start):
    """隣接リスト adj のグラフを start から深さ優先探索して、辞書を返す。

    {"order": 訪問した順の頂点のリスト,
     "max_stack": スタックの要素の数の最大（各 push の直後の len(スタック) の最大）,
     "pushes": push した回数（start を含む）}

    手順：第1.2章の ArrayStack(4) に start を push。空でない間 pop し、訪問済みなら飛ばす。未訪問なら訪問して order に加え、
    reversed(adj[v]) の順に、**その時点で未訪問の**頂点だけ push する。
    start が範囲外なら ValueError。adj を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''')
    md(CHECK)
    code('''
check("dfs：訪問の順・スタックの最大・push の回数（手計算）", dfs, (G6, 0),
      expected={"order": [0, 1, 3, 2, 4], "max_stack": 3, "pushes": 6})
check("dfs：到達できる頂点を 1 回ずつ、前に訪問した頂点の隣から", dfs, (G6, 4),
      predicate=lambda r: perfcheck.is_valid_traversal(G6, 4, r["order"]))
PATH2000 = [[1]] + [[i - 1, i + 1] for i in range(1, 1999)] + [[1998]]
check("dfs：一直線のグラフ（深さ 2000）でも再帰の上限に当たらない", dfs, (PATH2000, 0),
      predicate=lambda r: r["order"] == list(range(2000)) and r["max_stack"] == 1)
check_raises("dfs：範囲外の start は ValueError", dfs, (G6, -1), ValueError)
''')

    # ---------------- 1.7 ソート ----------------
    chapter("第1.7章　基本ソートアルゴリズム（6 種類）", "Level 1（必須）", "なし",
            "原理・比較回数・交換・データの移動・安定性・その場・再帰の深さ・並列化", "C4", "comparisons・swaps・shifts・writes・max_depth", "実験 C1〜C4")
    md("""
6 つのソートは、**どれも a をその場で昇順に並べかえ**（in-place。マージソートは補助配列を使う）、**操作の回数の辞書を返します**。
Python の `sorted`・`list.sort`・NumPy・PyTorch の sort は、課題の中では使いません（実験 C4・C7 の比較の相手として使います）。

| | 最良 | 平均 | 最悪 | 補助領域 | 安定 | その場 | 依存関係・並列化 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bubble（早期終了あり） | O(N) | O(N²) | O(N²) | O(1) | 安定 | はい | パスが前のパスに依存 |
| Selection | O(N²) | O(N²) | O(N²) | O(1) | 不安定 | はい | 最小値の探索は Reduction、外側は逐次 |
| Insertion | O(N) | O(N²) | O(N²) | O(1) | 安定 | はい | 挿入は直前の結果に依存 |
| Merge | O(N log N) | O(N log N) | O(N log N) | O(N)＋再帰 | 安定 | いいえ | 2 つの部分は独立。逐次マージの Span O(N) |
| Quick（中央のピボット・小さい側を再帰） | O(N log N) | O(N log N) | O(N²) | O(log N) | 不安定 | はい | 分割後は独立。偏ると負荷の不均衡 |
| Heap | O(N log N) | O(N log N) | O(N log N) | O(1) | 不安定 | はい | 取り出しは逐次、アクセスが飛び飛び |

- **安定（stable）**：同じキーのものの元の順序が保たれる。**比較回数**と**データの移動**（交換・ずらし・書き込み）は別に数えます。
- GPU に向くソートとして、**Bitonic Sort**（比較の網が入力によらず決まっている）・**Radix Sort**（比較をしない、桁ごとの数え上げ）・
  **並列マージソート**があります（学生の実装は必須ではない）。**GPU のライブラリの sort が、ここで実装したどのアルゴリズムと同じかは分かりません**（unknown）。
- 奇偶転置ソート（Odd-even Transposition Sort）は Bubble Sort を並列にしたような方法ですが、**別のアルゴリズム**です。
""")
    task(1, "E2-1.8 bubble_sort", "隣どうしの比較と交換・早期終了", '''
def bubble_sort(a):
    """a をその場で昇順に並べかえ、{"comparisons", "swaps", "passes"} を返す。

    i = 0, 1, …, n−2 のパスごとに、j = 0〜n−2−i で a[j] > a[j+1] を比べ（比較 1 回）、大きければ交換する（交換 1 回）。
    パスの数を passes に数える。**そのパスで 1 回も交換しなければ終わる**（早期終了）。要素が 0・1 個なら全部 0。
    """
    raise NotImplementedError("学生実装課題")
''')
    task(1, "E2-1.9 selection_sort", "最小値の探索（Reduction）と交換", '''
def selection_sort(a):
    """a をその場で昇順に並べかえ、{"comparisons", "swaps"} を返す。

    i = 0〜n−2 ごとに、a[i:] の最小値の位置 m を求める（m = i から始め、j = i+1〜n−1 で a[j] < a[m] を比べる。比較 1 回ずつ。
    等しいときは更新しない）。m != i のときだけ a[i] と a[m] を交換する（交換 1 回）。
    """
    raise NotImplementedError("学生実装課題")
''')
    task(1, "E2-1.10 insertion_sort", "整列済みの部分への挿入・データの移動", '''
def insertion_sort(a):
    """a をその場で昇順に並べかえ、{"comparisons", "shifts"} を返す。

    i = 1〜n−1 ごとに tmp = a[i]、j = i として、j > 0 の間 a[j−1] > tmp を比べる（比較 1 回）。大きければ a[j] = a[j−1]（ずらし 1 回）、
    j を 1 減らす。大きくなければ止める。最後に a[j] = tmp。（j が 0 になって止まった場合、その回の比較はない。）
    """
    raise NotImplementedError("学生実装課題")
''')
    task(1, "E2-1.11 merge_sort", "分割統治・マージ・補助配列", '''
def merge_sort(a):
    """a を昇順に並べかえ（結果は a に入れる）、{"comparisons", "writes", "max_depth", "aux_cells"} を返す。

    - 補助配列 aux（長さ n）を**最初に 1 回だけ**作る。aux_cells = len(aux)。
    - 再帰の関数 sort(lo, hi, depth)（半開区間 [lo, hi)）：max_depth を depth で更新し、hi − lo ≤ 1 なら戻る。
      mid = (lo + hi) // 2 で sort(lo, mid, depth+1)・sort(mid, hi, depth+1) の後、a[lo:hi] を aux の同じ位置に写して、
      左 aux[lo:mid] と右 aux[mid:hi] を a[lo:hi] にマージする。
    - マージ：両方に要素が残っているときだけ aux[i] <= aux[j] を比べる（比較 1 回。**等しいときは左を先に＝安定**）。
      a に 1 つ書くたびに writes を 1 増やす（片方が尽きた後の書き込みも数える）。aux への写しは数えない。
    - 最初の呼び出しは sort(0, n, 1)。
    """
    raise NotImplementedError("学生実装課題")
''')
    hints('''
再帰の関数は merge_sort の中に定義してよい（中の関数から外の変数を書きかえるときは、辞書に入れるか nonlocal を使う）。
''')
    task(1, "E2-1.12 quick_sort", "ピボット・分割・再帰の深さ", '''
def quick_sort(a):
    """a をその場で昇順に並べかえ、{"comparisons", "swaps", "max_depth"} を返す。

    関数 sort(lo, hi, depth)（閉区間 [lo, hi]）：lo < hi の間、次をくり返す。
      1. max_depth を depth で更新。mid = (lo + hi) // 2。mid != hi なら a[mid] と a[hi] を交換（交換 1 回）。pivot = a[hi]。
      2. Lomuto の分割：i = lo。j = lo〜hi−1 で a[j] < pivot を比べ（比較 1 回）、True なら、i != j のとき a[i] と a[j] を交換（交換 1 回）し、i を 1 増やす。
         最後に i != hi なら a[i] と a[hi] を交換（交換 1 回）。ピボットは位置 i に来る。
      3. **小さい側を再帰**し、大きい側はループで続ける：i − lo < hi − i なら sort(lo, i−1, depth+1) の後 lo = i+1、
         そうでなければ sort(i+1, hi, depth+1) の後 hi = i−1。
    最初の呼び出しは sort(0, n−1, 1)。（小さい側だけ再帰するので、再帰の深さは O(log N) に収まる。）
    """
    raise NotImplementedError("学生実装課題")
''')
    task(1, "E2-1.13 heap_sort", "二分ヒープ・ヒープ構築・sift-down", '''
def heap_sort(a):
    """a をその場で昇順に並べかえ、{"comparisons", "swaps", "build_comparisons"} を返す。

    配列を二分木として使う（位置 i の子は 2i+1 と 2i+2）。**最大ヒープ**（親 ≥ 子）。
    sift_down(root, end)（end は範囲の終わり、含まない）：
      child = 2·root + 1 が end 以上なら終わり。child + 1 < end なら a[child+1] > a[child] を比べ（比較 1 回）、True なら child を右の子に。
      a[root] < a[child] を比べ（比較 1 回）、True なら交換（交換 1 回）して root = child で続ける。False なら終わり。
    1. ヒープ構築（下から）：start = n//2 − 1 から 0 まで sift_down(start, n)。この時点の比較回数を build_comparisons に記録。
    2. 取り出し：end = n−1 から 1 まで、a[0] と a[end] を交換（交換 1 回）して sift_down(0, end)。
    """
    raise NotImplementedError("学生実装課題")
''')
    md(CHECK + "　6 つのソート：[3, 1, 2] の手計算の回数・いろいろな入力・安定性・空の配列。")
    code('''
SORTS = {"bubble": lambda: bubble_sort, "selection": lambda: selection_sort, "insertion": lambda: insertion_sort,
         "merge": lambda: merge_sort, "quick": lambda: quick_sort, "heap": lambda: heap_sort}
HAND = {   # [3, 1, 2] を並べかえるときの回数（手計算。説明の手順どおりに数えたもの）
    "bubble": {"comparisons": 3, "swaps": 2, "passes": 2},
    "selection": {"comparisons": 3, "swaps": 2},
    "insertion": {"comparisons": 3, "shifts": 2},
    "merge": {"comparisons": 3, "writes": 5, "max_depth": 3, "aux_cells": 3},
    "quick": {"comparisons": 3, "swaps": 4, "max_depth": 1},
    "heap": {"comparisons": 3, "swaps": 2, "build_comparisons": 2},
}


def _sorted_and_stats(fn, data):
    a = list(data)
    stats = fn(a)
    return a, stats


for name, get in SORTS.items():
    try:
        fn = get()
    except NameError:
        print(f"[エラー] {name}_sort のセルが実行されていません")
        continue
    check(f"{name}_sort：[3, 1, 2] の結果と回数（手計算）", _sorted_and_stats, (fn, [3, 1, 2]), expected=([1, 2, 3], HAND[name]))
    for kind, data in perfdata.sort_inputs(40, seed=1).items():
        check(f"{name}_sort：{kind}（40 要素）", _sorted_and_stats, (fn, data),
              predicate=lambda r, d=data: perfcheck.is_sorted_permutation(d, r[0]))
    check(f"{name}_sort：空・1 要素", lambda f: (_sorted_and_stats(f, [])[0], _sorted_and_stats(f, [7])[0]), (fn,), expected=([], [7]))
for name in ("bubble", "insertion", "merge"):
    recs = perfdata.keyed_records(60, seed=3, keys=4)
    check(f"{name}_sort：安定（同じキーの元の順序が保たれる）", _sorted_and_stats, (SORTS[name](), recs),
          predicate=lambda r: all(r[0][i].key <= r[0][i + 1].key for i in range(len(r[0]) - 1))
          and perfcheck.stable_order_kept([(x.key, x.tag) for x in r[0]]))
''')
    md(THINK + "　selection_sort・quick_sort・heap_sort が安定でないことを、小さな例（同じキーが 2 つ）で確かめてください。どの操作が順序を入れかえますか。")

    # ---------------- 実験 C1〜C4 ----------------
    stage("Stage 1 の実験（C1〜C4）", """
実験は**小さな規模で数十秒以内**に終わるようにしています（`QUICK = True`）。研究で入力を大きくするときは `RUN_LARGE = True` にして、
**メモリの見積もりと安全上限**（`perfmemory.check_budget`）を確かめてから実行します。未実装の課題を使う実験は「[スキップ]」と表示されます。
CPU/GPU の比較（Batch 探索・ライブラリのソート）は、同じ測定をくり返さないように**実験 C7**（Stage 2）でまとめて行います。
""")
    md(TEACHER + "　実験の補助（未実装の課題があれば [スキップ]。ほかの例外は隠さない）。")
    code('''
def run_experiment(name, fn):
    """fn() を実行する。未実装の課題があれば [スキップ] と表示して None を返す（ほかの例外はそのまま表示される）"""
    try:
        result = fn()
    except NotImplementedError:
        print(f"[スキップ] {name}：必要な課題がまだ未実装です。")
        return None
    except perfmemory.MemoryBudgetExceeded as error:
        print(f"[スキップ] {name}：{error}")
        return None
    print(f"[実験完了] {name}")
    return result


REPEATS = 3 if QUICK else 9
print("試行の回数:", REPEATS, "／ seed:", SEED)
''')
    chapter("実験 C1　スタック・キューとデータ構造（S1〜S3、RQ1・RQ12）", "全員", "第1.2・1.3章",
            "操作の回数と時間、キューの実装の比較、メモリ", "C1", "時間・resizes・copied・バイト数", "実験 C2")
    md(EXPERIMENT + """　**S1**：N 回の push/pop・enqueue/dequeue の時間（1 操作あたり）。**S2**：キューの実装（list の pop(0)・deque・RingQueue）の比較。
**S3**：保持する要素の数とメモリ（容量・作り直し）。**仮説の例**：list の pop(0) は N が大きいほど 1 操作が遅くなる（データの移動 O(N)）。""")
    code('''
import collections


def exp_c1():
    rows, mem = [], []
    for n in ([1_000, 4_000] if QUICK else [1_000, 4_000, 16_000, 64_000]):
        def stack_ops(n=n):
            s = ArrayStack(4)
            for i in range(n):
                s.push(i)
            for _ in range(n):
                s.pop()
            return s

        def list_queue(n=n):
            q = []
            for i in range(n):
                q.append(i)
            for _ in range(n):
                q.pop(0)

        def deque_queue(n=n):
            q = collections.deque()
            for i in range(n):
                q.append(i)
            for _ in range(n):
                q.popleft()

        def ring_queue(n=n):
            q = RingQueue(4)
            for i in range(n):
                q.enqueue(i)
            for _ in range(n):
                q.dequeue()
            return q
        for label, fn in (("ArrayStack", stack_ops), ("list.pop(0)", list_queue), ("deque", deque_queue), ("RingQueue", ring_queue)):
            m = perfbench.measure(fn, repeats=REPEATS)
            row = {"n": n, "structure": label, "per_op_s": m["wall"]["median"] / (2 * n), "total_s": m["wall"]["median"]}
            rows.append(RECORDER.add("C1_ops", row))
        s, q = stack_ops(), ring_queue()
        mem.append(RECORDER.add("C1_memory", {"n": n, "stack_capacity": s.capacity, "stack_resizes": s.resizes, "stack_copied": s.copied,
                                              "queue_capacity": q.capacity, "queue_resizes": q.resizes, "queue_copied": q.copied,
                                              "copied_per_push": s.copied / n}, kind="memory"))
    print(perfbench.table(rows, ["n", "structure", "per_op_s", "total_s"]))
    print()
    print(perfbench.table(mem))
    perfviz.lines({lab: [(r["n"], r["per_op_s"]) for r in rows if r["structure"] == lab] for lab in ("ArrayStack", "list.pop(0)", "deque", "RingQueue")},
                  "N", "time per operation [s]", "C1: stack/queue operations", logx=True, logy=True)
    return rows


C1 = run_experiment("C1", exp_c1)
''')
    md(THINK + "　copied_per_push（作り直しで写した要素の数 ÷ push の回数）は N を増やすとどうなりますか。償却計算量の説明と合いますか。"
       "Pure Python の RingQueue と C で書かれた deque の差は、計算量の差ですか、定数倍の差ですか。")

    chapter("実験 C2　線形探索・二分探索（Search-1〜3・5・6、RQ2・RQ3）", "全員", "第1.4章",
            "Scaling・探索の位置・Batch・前処理のコスト・補助領域", "C2", "comparisons・時間・損益分岐", "実験 C3")
    md(EXPERIMENT + """　**Search-1**：N を変えた比較回数と時間。**Search-2**：探す位置（先頭・中央・末尾・存在しない）。
**Search-3**：クエリの数 Q を変えた単一探索のくり返しと Batch（NumPy `searchsorted`）。**Search-5**：未ソートの配列で線形探索を Q 回 と
「ソート（前処理）＋二分探索を Q 回」の比較（前処理を含む場合・含まない場合、何回のクエリで元が取れるか）。
**Search-6**：比較マスク（N×Q）の補助領域の見積もり。**CPU/GPU の Batch 探索（Search-4）は実験 C7**。""")
    code('''
def exp_c2():
    import numpy as np
    rows = []
    for n in ([1_000, 10_000, 100_000] if QUICK else [1_000, 10_000, 100_000, 1_000_000]):
        a, _ = perfdata.search_case(n, 1, seed=SEED)
        for pos_name, key in (("head", a[0]), ("middle", a[n // 2]), ("tail", a[-1]), ("absent", a[-1] + 1)):
            _, lc = linear_search(a, key)
            _, bc = binary_search(a, key)
            tl = perfbench.measure(lambda: linear_search(a, key), repeats=REPEATS)["wall"]["median"]
            tb = perfbench.measure(lambda: binary_search(a, key), repeats=REPEATS)["wall"]["median"]
            rows.append(RECORDER.add("C2_position", {"n": n, "position": pos_name, "linear_cmp": lc, "binary_cmp": bc,
                                                     "linear_s": tl, "binary_s": tb, "log2_n": round(math.log2(n), 1)}))
    print(perfbench.table(rows))
    # Search-3・5：Q 個のクエリ（未ソートの配列で線形探索 Q 回 ／ ソートしてから二分探索 Q 回 ／ NumPy の searchsorted）
    n = 5_000
    base, _ = perfdata.search_case(n, 1, seed=SEED)
    unsorted = list(base)
    random.Random(SEED).shuffle(unsorted)
    batch = []
    for q in (1, 10, 100, 1_000):
        _, queries = perfdata.search_case(n, q, seed=SEED + q, hit_rate=0.5)
        t_lin = perfbench.measure(lambda: [linear_search(unsorted, k) for k in queries], repeats=REPEATS)["wall"]["median"]
        t_sort = perfbench.measure(lambda: sorted(unsorted), repeats=REPEATS)["wall"]["median"]
        srt = sorted(unsorted)
        t_bin = perfbench.measure(lambda: [binary_search(srt, k) for k in queries], repeats=REPEATS)["wall"]["median"]
        arr, qarr = np.asarray(srt), np.asarray(queries)
        t_np = perfbench.measure(lambda: np.searchsorted(arr, qarr), repeats=REPEATS)["wall"]["median"]
        batch.append(RECORDER.add("C2_batch", {"q": q, "linear_q_s": t_lin, "sort_once_s": t_sort, "binary_q_s": t_bin,
                                               "sort_plus_binary_s": t_sort + t_bin, "numpy_batch_s": t_np}))
    print()
    print(perfbench.table(batch))
    # Search-6：N×Q の比較マスク（全部を一度に比べる方式）の補助領域
    for n_, q_ in ((10_000, 1_000), (1_000_000, 10_000)):
        need = n_ * q_ * 1
        try:
            perfmemory.check_budget(need, f"N={n_:,}・Q={q_:,} の比較マスク", MEM_LIMIT)
            print(f"N={n_:,}・Q={q_:,} の Boolean マスク：{perfmemory.human(need)}（上限以内）")
        except perfmemory.MemoryBudgetExceeded as error:
            print(f"[見積もり] {error}（作らない）")
    perfviz.lines({"linear (Q queries, unsorted)": [(r["q"], r["linear_q_s"]) for r in batch],
                   "sort + binary": [(r["q"], r["sort_plus_binary_s"]) for r in batch],
                   "binary only (sorted)": [(r["q"], r["binary_q_s"]) for r in batch]},
                  "queries Q", "time [s]", "C2: preprocessing cost and number of queries", logx=True, logy=True)
    return rows, batch


C2 = run_experiment("C2", exp_c2)
''')
    md(THINK + "　二分探索の比較回数は log2 N とどう対応しますか。何回のクエリで「ソートしてから二分探索」が「線形探索のくり返し」より速くなりましたか（損益分岐点）。"
       "その位置を決めているのは何ですか。")

    chapter("実験 C3　BFS・DFS とグラフの形（Graph-1〜5・S4、RQ4・RQ6）", "全員", "第1.5・1.6章",
            "グラフの大きさ・表現・形、キュー・スタックの最大、frontier の幅", "C3", "時間・max_queue・max_stack・frontier の幅・バイト数", "実験 C4")
    md(EXPERIMENT + """　**Graph-1**：V・E を変えた時間と訪問数。**Graph-2**：隣接リストと隣接行列（BFS の中で行列の行を全部見る場合）のメモリと時間。
**Graph-3・Graph-4・S4**：path・star・tree・grid・random の形で、キュー・スタックの最大、frontier の幅（段ごとの頂点の数）、表現のメモリ。
**Graph-5**：BFS の段の数（同期の回数）と frontier の平均の幅（並列にできる仕事の量）、DFS の逐次依存。**Graph-6（CPU/GPU）は実験 C7**。""")
    code('''
def frontier_widths(dist):
    widths = {}
    for d in dist:
        if d >= 0:
            widths[d] = widths.get(d, 0) + 1
    return [widths[k] for k in sorted(widths)]


def exp_c3():
    rows = []
    n = 400 if QUICK else 4_000
    for shape, (nv, edges) in perfdata.graph_shapes(n, seed=SEED).items():
        adj, matrix = build_graph(nv, edges)
        rb, rd = bfs(adj, 0), dfs(adj, 0)
        widths = frontier_widths(rb["dist"])
        t_b = perfbench.measure(lambda: bfs(adj, 0), repeats=REPEATS)["wall"]["median"]
        t_d = perfbench.measure(lambda: dfs(adj, 0), repeats=REPEATS)["wall"]["median"]
        list_entries = sum(len(x) for x in adj)
        rows.append(RECORDER.add("C3_shapes", {"shape": shape, "V": nv, "E": len(edges), "visited": len(rb["order"]),
                                               "bfs_s": t_b, "dfs_s": t_d, "max_queue": rb["max_queue"], "max_stack": rd["max_stack"],
                                               "levels": len(widths), "max_width": max(widths), "mean_width": round(sum(widths) / len(widths), 1),
                                               "adj_list_entries": list_entries, "matrix_cells": nv * nv}))
    print(perfbench.table(rows))
    # Graph-1：大きさを変える（random グラフ、E = 3V）
    scale = []
    for nv in ([200, 400, 800, 1_600] if QUICK else [500, 1_000, 2_000, 4_000, 8_000]):
        _, edges = perfdata.random_graph(nv, 3 * nv, seed=SEED)
        adj, _ = build_graph(nv, edges)
        t = perfbench.measure(lambda: bfs(adj, 0), repeats=REPEATS)["wall"]["median"]
        scale.append(RECORDER.add("C3_scaling", {"V": nv, "E": len(edges), "bfs_s": t, "per_vertex_plus_edge_s": t / (nv + 2 * len(edges))}))
    print()
    print(perfbench.table(scale))
    perfviz.bars([r["shape"] for r in rows], [r["max_width"] for r in rows], "max frontier width", "C3: BFS frontier width by graph shape")
    return rows, scale


C3 = run_experiment("C3", exp_c3)
''')
    md(THINK + "　star と path では、BFS のキューの最大と DFS のスタックの最大はどう違いますか。BFS の段の数（同期の回数）と frontier の平均の幅から、"
       "GPU で BFS を並列にしたときに有利・不利なグラフの形を予想してください（GPU のコアの数だけでは決まらない理由も）。")

    chapter("実験 C4　基本ソート（Sort-1〜5・7、RQ5）", "全員", "第1.7章",
            "アルゴリズム・入力の大きさ・入力の順序・補助領域・安定性・依存関係", "C4", "比較回数・データの移動・時間・ピーク", "Stage 2")
    md(EXPERIMENT + """　**Sort-1・2**：6 つのソートの時間と操作の回数（N を変える。O(N²) と O(N log N)）。**Sort-3**：入力の順序（random・sorted・reverse・
nearly sorted・many duplicates）。**Sort-4**：補助領域（tracemalloc のピーク。**時間とは別の実行**）。**Sort-5**：安定性は動作確認で確かめた。
**Sort-7**：依存関係の比較（表と考察）。**ライブラリのソート（Python・NumPy・PyTorch CPU/GPU）との比較（Sort-6）は実験 C7**。
ソートは入力を書きかえるので、**測るたびに新しいコピー**を作ります（`setup`）。""")
    code('''
def exp_c4():
    rows, mem = [], []
    sizes = [100, 200, 400] if QUICK else [250, 500, 1_000, 2_000]
    for n in sizes:
        inputs = perfdata.sort_inputs(n, seed=SEED)
        for kind in (["random", "sorted", "reverse", "many_duplicates"] if n == sizes[-1] else ["random"]):
            data = inputs[kind]
            for name, get in SORTS.items():
                fn = get()
                stats = fn(list(data))
                m = perfbench.measure(fn, repeats=REPEATS, setup=lambda d=data: list(d))
                moves = stats.get("swaps", 0) + stats.get("shifts", 0) + stats.get("writes", 0)
                rows.append(RECORDER.add("C4_sorts", {"n": n, "input": kind, "sort": name, "comparisons": stats["comparisons"],
                                                      "moves": moves, "time_s": m["wall"]["median"], "max_depth": stats.get("max_depth")}))
    print(perfbench.table([r for r in rows if r["input"] == "random"], ["n", "sort", "comparisons", "moves", "time_s", "max_depth"]))
    print()
    print(perfbench.table([r for r in rows if r["n"] == sizes[-1]], ["input", "sort", "comparisons", "moves", "time_s", "max_depth"]))
    n = sizes[-1]
    data = perfdata.random_ints(n, SEED)
    for name, get in SORTS.items():
        _, peak = perfmemory.traced_peak(get(), list(data))
        mem.append(RECORDER.add("C4_memory", {"n": n, "sort": name, "traced_peak_bytes": peak, "input_list_bytes": perfmemory.deep_sizeof(data)},
                                kind="memory"))
    print()
    print(perfbench.table(mem))
    perfviz.lines({name: [(r["n"], r["comparisons"]) for r in rows if r["sort"] == name and r["input"] == "random"] for name in SORTS},
                  "N", "comparisons", "C4: comparisons vs N (random input)", logx=True, logy=True)
    return rows, mem


C4 = run_experiment("C4", exp_c4)
print("\\n理論の表（perfmodels.COMPLEXITY）：")
for name, (best, avg, worst, aux, stable, inplace, par) in perfmodels.COMPLEXITY.items():
    print(f"  {name:<15} 最良 {best:<16} 平均 {avg:<11} 最悪 {worst:<7} 補助 {aux:<26} {stable:<4} {par}")
''')
    md(THINK + "　N を 2 倍にしたとき、bubble・selection・insertion の比較回数と、merge・quick・heap の比較回数はそれぞれ何倍になりましたか。"
       "sorted の入力で insertion_sort が速いのはなぜですか。many_duplicates で quick_sort の比較回数が増えるのは、この教材の分割（`<` で比べる Lomuto）の"
       "どの性質によりますか。tracemalloc のピークは merge_sort の aux_cells とどう対応しますか（何を測っていないか）。")
    md(WRITE + """

**Stage 1 のまとめ（チームで記入）**
- C1：
- C2：
- C3：
- C4：
""")
