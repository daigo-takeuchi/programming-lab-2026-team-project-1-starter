"""Notebook の Stage 2（数値計算と並列計算の基礎：配列演算・Reduction・行列積・CPU/GPU・Work–Span・Amdahl・Arithmetic Intensity・Roofline）。
build_notebook.py から呼ぶ（教員用、配布しない）。**完成解答を書かない**"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE

    stage("Stage 2　数値計算と並列計算の基礎（全員必須）", """
全員が実装する 5 つの課題（Reduction 2・行列積・演算量とデータ量の見積もり・Roofline）と、CPU/GPU の比較の実験です。
GPU がなくても、課題・CPU の実験・理論のモデルはすべて実行できます（GPU の測定は理由を表示してスキップ）。

**値の種類を区別します**：**実測値**（このセッションで測った）・**理論値**（式で計算した、例：FLOP の数）・**仮想の値**（説明用の仮想の計算機。
`perfmodels.VIRTUAL_MACHINES`）・**公開の値**（製品の仕様。出典を書く）。図では実測は実線、理論・仮想は点線です。
""")

    # ---------------- 2.1 配列演算 ----------------
    chapter("第2.1章　要素ごとの配列演算（Elementwise）とデータ並列", "全員（読む）", "第1.1章",
            "AXPY、データ並列、メモリ帯域で決まる計算", "C5", "時間・バイト数・帯域", "第2.2章")
    md("""
**AXPY**：`y = a·x + y`（各要素で掛け算 1・足し算 1 ＝ **2 FLOP**、読む 2 つ・書く 1 つ）。各要素の計算は**互いに独立**（**データ並列**）なので、
SIMD・マルチコア・GPU のどれでも並列にできます。ただし **1 要素あたりの演算が少なく、読み書きが多い**ので、多くの場合
**メモリの帯域**（1 秒に読み書きできるバイト数）で速さが決まります（**memory-bound**、第2.5章）。

- Pure Python の for ループ・NumPy・PyTorch（CPU／GPU）で同じ AXPY を比べます（実験 C5・C7）。
- NumPy の `a * x + y` は途中の配列 `a * x` を作ります（**一時バッファ**：ピークのメモリが増える）。`np.multiply(x, a, out=tmp)` などで減らせます。
""")

    # ---------------- 2.2 Reduction ----------------
    chapter("第2.2章　Reduction（総和）：逐次と木構造", "Level 1（必須）", "なし",
            "逐次の依存の鎖、木構造の Reduction、Work と Span、浮動小数点の足し算の順序", "C5・C9", "additions・levels", "第2.3章")
    md("""
```
逐次：((((x0 + x1) + x2) + x3) + x4)          → 足し算 4 回、各足し算は前の結果を待つ（依存の鎖の長さ 4）
木  ：段1  (x0+x1)  (x2+x3)   x4             → 段ごとの足し算は互いに独立
      段2      (s01+s23)      x4
      段3           (s0123 + x4)              → 足し算 4 回（同じ）、段の数 3 = ⌈log2 5⌉
```
- **Work**（総演算量）はどちらも N − 1。**Span**（最も長い依存の鎖）は逐次 N − 1、木 ⌈log2 N⌉。並列に計算できるのは木のほう（GPU の Reduction の基本）。
- **浮動小数点の足し算は結合法則が厳密には成り立たない**ので、足す順序が違うと結果がわずかに違うことがあります（実験 C5 で確かめる）。
  比べるときは完全一致ではなく相対誤差で比べます。GPU の総和も順序が CPU と違います。
""")
    task(1, "E2-2.1 sequential_reduce", "逐次の Reduction・依存の鎖", '''
def sequential_reduce(xs):
    """xs の総和を**先頭から順に**足して求め、(total, additions) を返す。

    total = xs[0] から始めて、xs[1], xs[2], … を 1 つずつ足す（足し算 1 回ずつ数える）。要素が n 個なら additions = n − 1。
    空なら (0.0, 0)。xs を変更しない（list でも NumPy の 1 次元配列でもよい）。sum() は使わない。
    """
    raise NotImplementedError("学生実装課題")
''')
    task(1, "E2-2.2 tree_reduce", "木構造の Reduction・段の数（Span）", '''
def tree_reduce(xs):
    """xs の総和を**隣どうしの組で足す段**をくり返して求め、(total, additions, levels) を返す。

    1 段：今の列の (0 番目 + 1 番目), (2 番目 + 3 番目), … を新しい列にする（足し算 1 回ずつ数える）。
          要素の数が奇数なら、最後の要素はそのまま新しい列の最後に入れる（足し算なし）。
    列の長さが 1 になるまで段をくり返し、段の数を levels に数える。
    空なら (0.0, 0, 0)。1 要素なら (その値, 0, 0)。xs を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''')
    hints('''
`level = list(xs)` から始めて、`while len(level) > 1:` の中で新しいリスト `nxt` を作る。`range(0, len(level) - 1, 2)` で組の先頭を回る。
''')
    md(CHECK)
    code('''
check("sequential_reduce：[1, 2, 3, 4]", sequential_reduce, ([1.0, 2.0, 3.0, 4.0],), expected=(10.0, 3))
check("sequential_reduce：空", sequential_reduce, ([],), expected=(0.0, 0))
check("tree_reduce：5 要素（足し算 4 回・3 段）", tree_reduce, ([1, 2, 3, 4, 5],), expected=(15, 4, 3))
check("tree_reduce：8 要素（7 回・3 段）", tree_reduce, (list(range(8)),), expected=(28, 7, 3))
check("tree_reduce：1 要素・空", lambda: (tree_reduce([7.5]), tree_reduce([])), (), expected=((7.5, 0, 0), (0.0, 0, 0)))
check("tree_reduce：段の数は ⌈log2 N⌉（N = 1〜40）", lambda: all(tree_reduce([1] * n)[2] == perfmemory.log2_ceil(n) for n in range(1, 41)), (),
      expected=True)
''')

    # ---------------- 2.3 行列積 ----------------
    chapter("第2.3章　行列積（Matmul）：O(N³) の演算と O(N²) のデータ", "Level 1（必須）", "なし",
            "3 重ループ、2MKN FLOP、データの再利用、BLAS・GPU", "C6", "時間・FLOP/s・誤差", "第2.4章")
    md("""
C（M×N）= A（M×K）× B（K×N）：`C[i][j] = Σ_p A[i][p]·B[p][j]`。**演算は 2·M·K·N FLOP**（掛け算と足し算）、データは (M·K + K·N + M·N) 個。
正方行列（N×N）なら **演算 O(N³)・データ O(N²)** で、**1 つの値を何度も使う**（データの再利用）ので、Arithmetic Intensity が N に比例して大きくなり、
**compute-bound**（演算器の性能で決まる）になりやすい計算です。BLAS（NumPy の `@`）・GPU（cuBLAS）は、ブロック化・SIMD・多数のスレッドで、
ピーク性能に近い速さを出します（Route A で Blocking を実装）。**Pure Python の 3 重ループと BLAS の差は、アルゴリズムの Big-O の差ではありません**（どちらも O(N³)）。
""")
    task(1, "E2-2.3 matmul_naive", "3 重ループの行列積", '''
def matmul_naive(A, B):
    """list の list の行列 A（m×k）と B（k×n）の積 C（m×n、float の list の list）を 3 重ループで求めて返す。

    C[i][j] = Σ_{p=0}^{k−1} A[i][p] · B[p][j]（0.0 から足していく）。ループの順序は i → j → p。
    A の列の数と B の行の数が違えば ValueError。A・B を変更しない。NumPy・@ は使わない。
    """
    raise NotImplementedError("学生実装課題")
''')
    md(CHECK)
    code('''
check("matmul_naive：2×2", matmul_naive, ([[1, 2], [3, 4]], [[5, 6], [7, 8]]), expected=[[19.0, 22.0], [43.0, 50.0]])
check("matmul_naive：1×3 と 3×1", matmul_naive, ([[1, 2, 3]], [[1], [2], [3]]), expected=[[14.0]])
check_raises("matmul_naive：形が合わない", matmul_naive, ([[1, 2]], [[1, 2]]), ValueError)


def _vs_numpy(m, k, n):
    A, B = perfdata.dense_matrix(m, k, 1), perfdata.dense_matrix(k, n, 2)
    return perfcheck.close(matmul_naive(A, B), (np.array(A) @ np.array(B)).tolist(), rtol=1e-9, atol=1e-12)


check("matmul_naive：7×5 と 5×3 は NumPy と（誤差の範囲で）一致", _vs_numpy, (7, 5, 3), expected=True)
''')

    # ---------------- 2.4 Work–Span・Amdahl ----------------
    chapter("第2.4章　Work–Span モデルと Amdahl の法則", "全員（読む）", "第2.2章",
            "T1・T∞・並列度、Brent の上界、Amdahl・Gustafson、Speedup と効率", "C9", "speedup・efficiency", "第2.5章")
    md("""
| 記号 | 意味 | 例（N 要素の木の Reduction） |
| --- | --- | --- |
| **Work T1** | 総演算量（1 つのプロセッサで実行した時間） | N − 1 |
| **Span T∞** | 最も長い依存の鎖（プロセッサが無限にあるときの時間） | ⌈log2 N⌉ |
| **Parallelism** T1/T∞ | 平均で同時に実行できる仕事の量 | ≈ N / log2 N |
| T_P | P 個のプロセッサの時間 | **T_P ≥ max(T1/P, T∞)**、貪欲なスケジュールなら T_P ≤ T1/P + T∞（Brent） |

**Amdahl の法則**：プログラムの割合 f が並列化でき、残り 1 − f が逐次なら、P 個で **S(P) = 1 / ((1 − f) + f/P)**、P → ∞ でも **S ≤ 1/(1 − f)**。
（f = 0.95 でも最大 20 倍。）**Gustafson の法則**：P を増やすときに問題の大きさも増やすなら、逐次の部分の割合が小さくなり、もっと高速化できる。

- **Speedup** = T_基準 / T_新しい、**並列化効率** = Speedup / P。**何を基準にしたか**（Pure Python・NumPy の 1 スレッド・CPU の BLAS）を必ず書く。
- 実際の計算機では、**同期・通信・メモリの待ち・起動の固定コスト・負荷の不均衡**のため、理想の T_P より遅くなります（Work–Span のモデルはこれらを含まない）。
- GPU は数千のスレッドがあっても、**Span が長い計算**（逐次依存）・**Work が小さい計算**（起動の固定コストが勝つ）では速くなりません。
""")

    # ---------------- 2.5 Roofline ----------------
    chapter("第2.5章　Arithmetic Intensity と Roofline モデル", "Level 1（必須）", "第2.1〜2.3章",
            "演算量とデータ量の見積もり、Intensity、ridge point、memory-bound と compute-bound", "C9", "flops・bytes・intensity・attainable", "第2.6章")
    md("""
**Arithmetic Intensity**（演算強度）= **演算量 [FLOP] ÷ メモリとのデータの移動量 [byte]**。
**Roofline**：到達できる性能 = **min(ピーク性能, 帯域 × Intensity)**。2 つが等しくなる **ridge point** = ピーク性能 ÷ 帯域。

```
性能 [FLOP/s]                ┌──────────── ピーク性能（compute-bound）
(log)                     ／ │
                      ／     │
                  ／ 帯域 × I（memory-bound）
              ／             │
                         ridge point            Intensity [FLOP/byte]（log）
```
- この教材の見積もり（`estimate_workload`）は「**入力を 1 回ずつ読み、出力を 1 回書く**」と仮定した**最小のデータ量**です。実際の移動量は、
  キャッシュに入りきらない場合・一時バッファがある場合に**もっと多く**なります（だから実測の性能は Roofline の線より下に来る）。
- 実在の CPU・GPU のピーク性能・帯域は**製品の公開の値（出典を書く）**か**自分で測った値**を使います。測っていなければ unknown。
  この Notebook の図は、説明用の**仮想の計算機**（`perfmodels.VIRTUAL_MACHINES`、実在の製品ではない）を点線で描きます。
""")
    task(1, "E2-2.4 estimate_workload", "演算量とデータ量の見積もり", '''
def estimate_workload(kind, sizes, dtype_bytes=8):
    """計算の種類 kind と大きさ sizes（タプル）から、演算量と最小のデータ量を辞書で返す。

    kind="axpy"  , sizes=(n,)      : flops = 2n、input_bytes = 2n·dtype_bytes（x と y）、output_bytes = n·dtype_bytes
    kind="reduce", sizes=(n,)      : flops = n − 1、input_bytes = n·dtype_bytes、output_bytes = dtype_bytes（1 個の値）
    kind="matmul", sizes=(m, k, n) : flops = 2mkn、input_bytes = (mk + kn)·dtype_bytes、output_bytes = mn·dtype_bytes
    返り値：{"flops", "input_bytes", "output_bytes", "min_bytes"（= input_bytes + output_bytes）, "intensity"（= flops / min_bytes）}
    未知の kind、1 未満のサイズ、0 以下の dtype_bytes は ValueError。
    """
    raise NotImplementedError("学生実装課題")
''')
    task(1, "E2-2.5 roofline_point", "Roofline：到達できる性能と律速", '''
def roofline_point(flops, bytes_moved, peak_flops, bandwidth):
    """Roofline モデルの値を辞書で返す。

    {"intensity": flops / bytes_moved,
     "ridge": peak_flops / bandwidth,
     "attainable": min(peak_flops, bandwidth × intensity),
     "bound": intensity が ridge **以上**なら "compute"、未満なら "memory"}
    flops が負、bytes_moved・peak_flops・bandwidth が 0 以下なら ValueError。
    """
    raise NotImplementedError("学生実装課題")
''')
    md(CHECK)
    code('''
check("estimate_workload：axpy（n=1000、float64）", estimate_workload, ("axpy", (1000,)),
      expected={"flops": 2000, "input_bytes": 16000, "output_bytes": 8000, "min_bytes": 24000, "intensity": 2000 / 24000})
check("estimate_workload：matmul（2×3×4、float32）", estimate_workload, ("matmul", (2, 3, 4), 4),
      expected={"flops": 48, "input_bytes": 72, "output_bytes": 32, "min_bytes": 104, "intensity": 48 / 104})
check("estimate_workload：reduce（n=1000）", estimate_workload, ("reduce", (1000,)),
      expected={"flops": 999, "input_bytes": 8000, "output_bytes": 8, "min_bytes": 8008, "intensity": 999 / 8008})
check_raises("estimate_workload：未知の種類は ValueError", estimate_workload, ("fft", (8,)), ValueError)
check_raises("estimate_workload：0 のサイズは ValueError", estimate_workload, ("axpy", (0,)), ValueError)
check("estimate_workload：正方の matmul の intensity は N に比例して増える",
      lambda: [round(estimate_workload("matmul", (n, n, n))["intensity"] * 12 / n, 6) for n in (8, 64, 512)], (), expected=[1.0, 1.0, 1.0])
check("roofline_point：memory-bound", roofline_point, (1e9, 1e9, 1e12, 1e11),
      expected={"intensity": 1.0, "ridge": 10.0, "attainable": 1e11, "bound": "memory"})
check("roofline_point：compute-bound", roofline_point, (2e10, 1e9, 1e12, 1e11),
      expected={"intensity": 20.0, "ridge": 10.0, "attainable": 1e12, "bound": "compute"})
check("roofline_point：ちょうど ridge point は compute", roofline_point, (1e10, 1e9, 1e12, 1e11), predicate=lambda r: r["bound"] == "compute")
check_raises("roofline_point：bytes_moved が 0 は ValueError", roofline_point, (1.0, 0, 1.0, 1.0), ValueError)
''')

    # ---------------- 2.6 CPU/GPU ----------------
    chapter("第2.6章　CPU と GPU の比較の方法（公平な比較）", "全員（読む）", "第0.3・0.5章",
            "同期、warmup、転送を含む・含まない、dtype、損益分岐点", "C7・C10", "時間・speedup", "実験 C5")
    md("""
1. **同期**：GPU の処理は**非同期**です（命令を出した時点で戻る）。測る前後で `torch.cuda.synchronize()` などで完了を待ちます（`perfbench.measure(…, sync=…)`）。
   同期しないで測ると、GPU の時間を短く見積もってしまいます。GPU の中だけの時間は CUDA Event（`perfbench.gpu_time`）で測れます。
2. **warmup**：最初の呼び出しは GPU のコンテキストの作成・ライブラリの読み込み・カーネルの選択を含みます（cold start として別に記録）。
3. **2 つの時間**：**device-resident**（データが最初から GPU にあり、結果も GPU に残す：計算だけ）と **end-to-end**（CPU のデータを GPU に送り、
   計算して、結果を CPU に戻す：**転送を含む**）。どちらを測ったかを必ず書きます（実験 C10）。
4. **同じ dtype**：GPU は float32 が速いことが多いので、**CPU も float32 にそろえて**比べます（float64 との違いは別の比較）。TF32 は無効にしています。
5. **同じ結果か**：GPU の結果を CPU に戻して、CPU の結果と（誤差の範囲で）一致するか確かめます。**一致しない結果の速さは比べません**。
6. **損益分岐点**：小さな入力では、起動・転送の固定コストのため GPU のほうが遅いことがよくあります。**どの大きさから GPU が速くなるか**を調べます。
7. **CPU の BLAS も複数のスレッドを使う**ことがあります（環境の記録のスレッドの設定）。「CPU 1 コア 対 GPU」ではないことに注意します。
""")

    # ---------------- 実験 ----------------
    stage("Stage 2 の実験（C5・C6・C7・C9・C10）", """
GPU を使う実験（C7・C10）は、使える GPU がなければ**理由を表示してスキップ**します（CPU の部分は実行します）。
大きな配列を作る前に、**必要なメモリを見積もって**安全上限（`MEM_LIMIT`）と比べます。GPU では、GPU のメモリの空きとも比べます。
""")
    md(TEACHER + "　Stage 2 の実験の補助（バックエンドごとの計測。GPU は同期して測り、結果を CPU の結果と比べる）。")
    code('''
import numpy as np


def bench_backend(be, fn, *arrays, repeats=None):
    """be のバックエンドで fn(*device_arrays) を測る（データは先に転送しておく＝device-resident）。{"time_s", "cold_s", "result"}"""
    dev = [perfbackend.to_device(be, a) for a in arrays]
    perfbackend.sync(be)
    m = perfbench.measure(lambda: fn(be, *dev), repeats=repeats or REPEATS, warmup=2, sync=lambda: perfbackend.sync(be))
    return {"time_s": m["wall"]["median"], "cold_s": m["cold_start"], "iqr_s": m["wall"]["iqr"], "result": m["result"]}


def gpu_budget_ok(nbytes, label):
    """GPU のメモリの空きの半分と MEM_LIMIT の小さいほうを上限にする（足りなければ [スキップ] を表示して False）"""
    if GPU_BACKEND is None:
        return False
    free = BACKENDS[GPU_BACKEND].get("memory_free") or 0
    limit = min(MEM_LIMIT, free // 2) if free else MEM_LIMIT
    if nbytes > limit:
        print(f"[スキップ] {label}：必要 {perfmemory.human(nbytes)} が GPU の上限 {perfmemory.human(limit)} を超える")
        return False
    return True


CPU_BACKENDS = [b for b in USABLE if not perfbackend.is_gpu(b)]
print("CPU のバックエンド:", CPU_BACKENDS, "／ GPU:", GPU_BACKEND or "なし")
''')

    chapter("実験 C5　配列演算と Reduction（Pure Python・NumPy、RQ7）", "全員", "第2.1・2.2章",
            "AXPY と総和の実装の比較、Reduction の順序と誤差、一時バッファ", "C5", "時間・実効帯域・相対誤差・ピーク", "実験 C6")
    md(EXPERIMENT + """　N を変えて、AXPY と総和を Pure Python（for ループ）・sequential_reduce・tree_reduce・NumPy で比べます。
**実効帯域** = 最小のデータ量 ÷ 時間（`estimate_workload` の min_bytes）。float32 の総和で、足す順序による誤差の違い（逐次・木・NumPy・math.fsum）も確かめます。""")
    code('''
def exp_c5():
    rows = []
    for n in ([10_000, 100_000] if QUICK else [10_000, 100_000, 1_000_000]):
        perfmemory.check_budget(3 * n * 8, f"AXPY n={n:,}", MEM_LIMIT)
        x = perfdata.dense_np(n, 1)
        y = perfdata.dense_np(n, 2)
        xl, yl = x.tolist(), y.tolist()
        w = estimate_workload("axpy", (n,))
        t_py = perfbench.measure(lambda: [2.0 * a + b for a, b in zip(xl, yl)], repeats=REPEATS)["wall"]["median"]
        t_np = perfbench.measure(lambda: 2.0 * x + y, repeats=REPEATS)["wall"]["median"]
        for impl, t in (("python", t_py), ("numpy", t_np)):
            rows.append(RECORDER.add("C5_axpy", {"op": "axpy", "n": n, "impl": impl, "time_s": t, "GB_per_s": w["min_bytes"] / t / 1e9,
                                                 "GFLOP_per_s": w["flops"] / t / 1e9}))
        wr = estimate_workload("reduce", (n,))
        for impl, fn in (("sequential_reduce", lambda: sequential_reduce(xl)), ("tree_reduce", lambda: tree_reduce(xl)),
                         ("python sum", lambda: sum(xl)), ("numpy", lambda: x.sum())):
            t = perfbench.measure(fn, repeats=REPEATS)["wall"]["median"]
            rows.append(RECORDER.add("C5_reduce", {"op": "reduce", "n": n, "impl": impl, "time_s": t, "GB_per_s": wr["min_bytes"] / t / 1e9,
                                                   "GFLOP_per_s": wr["flops"] / t / 1e9}))
    print(perfbench.table(rows))
    # 足す順序と誤差（float32）
    n = 100_000
    x32 = (perfdata.dense_np(n, 5) + 3.0).astype(np.float32)
    exact = math.fsum(float(v) for v in x32)
    vals = list(x32)                                   # np.float32 のまま（足し算も float32 になる）
    errs = []
    for impl, v in (("sequential_reduce (float32)", sequential_reduce(vals)[0]), ("tree_reduce (float32)", tree_reduce(vals)[0]),
                    ("numpy sum (float32)", x32.sum()), ("numpy sum (float64)", x32.astype(np.float64).sum())):
        errs.append(RECORDER.add("C5_rounding", {"impl": impl, "value": float(v), "rel_error": abs(float(v) - exact) / abs(exact)}))
    print()
    print(perfbench.table(errs))
    # 一時バッファ（a*x + y はピークで配列 1 つ分多く使う）
    n = 200_000
    x, y = perfdata.dense_np(n, 1), perfdata.dense_np(n, 2)
    _, p1 = perfmemory.traced_peak(lambda: 2.0 * x + y)
    out = np.empty_like(x)
    _, p2 = perfmemory.traced_peak(lambda: np.add(np.multiply(x, 2.0, out=out), y, out=out))
    print(f"\\nAXPY（n={n:,}・float64、1 配列 {perfmemory.human(n * 8)}）のピーク：式 2.0*x + y → {perfmemory.human(p1)}、"
          f"out= を使う → {perfmemory.human(p2)}（tracemalloc：NumPy の配列の確保を数える）")
    perfviz.lines({impl: [(r["n"], r["time_s"]) for r in rows if r["impl"] == impl] for impl in sorted({r["impl"] for r in rows})},
                  "N", "time [s]", "C5: axpy / reduce implementations", logx=True, logy=True)
    return rows, errs


C5 = run_experiment("C5", exp_c5)
''')
    md(THINK + "　NumPy の AXPY の実効帯域（GB/s）は N によって変わりましたか（小さい N では何が支配的か、大きい N ではキャッシュに入るか）。"
       "float32 で逐次の総和と木の総和の誤差が違うのはなぜですか（足し合わせる値の大きさの違い）。")

    chapter("実験 C6　行列積（Pure Python・NumPy の BLAS、RQ8）", "全員", "第2.3章",
            "O(N³) の確認、実装の差、FLOP/s、dtype", "C6", "時間・GFLOP/s・べき乗の当てはめ", "実験 C7")
    md(EXPERIMENT + """　N×N の行列積を matmul_naive（Pure Python）と NumPy（BLAS）で測り、時間の増え方（べき乗の当てはめ）と GFLOP/s を比べます。
**べき乗の当てはめは測った範囲の近似で、Big-O の証明ではありません**。NumPy は float64 と float32 の両方を測ります。""")
    code('''
def exp_c6():
    rows = []
    py_sizes = [16, 32, 48] if QUICK else [32, 64, 96, 128]
    for n in py_sizes:
        A, B = perfdata.dense_matrix(n, n, 1), perfdata.dense_matrix(n, n, 2)
        t = perfbench.measure(lambda: matmul_naive(A, B), repeats=REPEATS)["wall"]["median"]
        rows.append(RECORDER.add("C6_matmul", {"impl": "matmul_naive", "dtype": "python float", "n": n, "time_s": t, "GFLOP_per_s": 2 * n ** 3 / t / 1e9}))
    for dtype in (np.float64, np.float32):
        for n in ([64, 128, 256, 512] if QUICK else [128, 256, 512, 1024, 2048]):
            perfmemory.check_budget(3 * n * n * np.dtype(dtype).itemsize, f"matmul n={n}", MEM_LIMIT)
            A, B = perfdata.dense_np((n, n), 1, dtype), perfdata.dense_np((n, n), 2, dtype)
            t = perfbench.measure(lambda: A @ B, repeats=REPEATS)["wall"]["median"]
            rows.append(RECORDER.add("C6_matmul", {"impl": "numpy", "dtype": np.dtype(dtype).name, "n": n, "time_s": t,
                                                   "GFLOP_per_s": 2 * n ** 3 / t / 1e9}))
    print(perfbench.table(rows))
    print()
    for impl, dt in (("matmul_naive", "python float"), ("numpy", "float64"), ("numpy", "float32")):
        sel = [r for r in rows if r["impl"] == impl and r["dtype"] == dt]
        fit = perfmodels.fit_power_law([r["n"] for r in sel], [r["time_s"] for r in sel])
        if fit:
            print(f"  {impl:<13} {dt:<13} T ≈ a·N^p：p = {fit[1]:.2f}（R² = {fit[2]:.3f}、測った N = {[r['n'] for r in sel]}）")
    perfviz.lines({f"{impl} {dt}": [(r["n"], r["time_s"]) for r in rows if r["impl"] == impl and r["dtype"] == dt]
                   for impl, dt in (("matmul_naive", "python float"), ("numpy", "float64"), ("numpy", "float32"))},
                  "N", "time [s]", "C6: matrix multiplication", logx=True, logy=True)
    return rows


C6 = run_experiment("C6", exp_c6)
''')
    md(THINK + "　Pure Python の p は 3 に近いですか。NumPy の小さい N で p が 3 より小さくなるのはなぜですか（固定のコスト・キャッシュ・スレッド）。"
       "同じ O(N³) なのに GFLOP/s が何桁も違う理由を、第0.5章の表（バックエンドの階層）で説明してください。")

    chapter("実験 C7　CPU と GPU のバックエンドの比較（Search-4・Graph-6・Sort-6、RQ9・RQ10）", "全員（GPU がなければ CPU の部分だけ）", "第2.6章",
            "同じ計算を NumPy・PyTorch CPU・GPU で比べる、損益分岐点", "C7", "時間（device-resident）・speedup・一致", "実験 C9")
    md(EXPERIMENT + """　AXPY・総和・行列積・Batch 二分探索（searchsorted）・ライブラリのソート・密な行列による BFS（段ごとの行列とベクトルの積）を、
使えるバックエンド（numpy・torch-cpu・torch-cuda・cupy）で、**同じ float32 の入力**で比べます。時間は **device-resident**（データは先に転送済み、
同期して測る）。転送を含む時間は実験 C10。**GPU の結果は CPU の結果と比べて一致を確かめます**。
**仮説の例**：AXPY は小さい N では GPU が遅く、ある N から速くなる。行列積は小さめの N から GPU が速い。BFS（密な行列）は V² の演算をするので、
隣接リストの BFS（第1.5章、O(V+E)）とは総演算量が違う。""")
    code('''
OPS = {
    "axpy": (lambda be, x, y: perfbackend.axpy(be, 2.0, x, y), lambda n: (perfdata.dense_np(n, 1, np.float32), perfdata.dense_np(n, 2, np.float32)),
             lambda n: 3 * n * 4),
    "reduce": (lambda be, x: perfbackend.reduce_sum(be, x), lambda n: (perfdata.dense_np(n, 1, np.float32),), lambda n: n * 4),
    "matmul": (lambda be, A, B: perfbackend.matmul(be, A, B), lambda n: (perfdata.dense_np((n, n), 1, np.float32), perfdata.dense_np((n, n), 2, np.float32)),
               lambda n: 3 * n * n * 4),
    "searchsorted": (lambda be, s, q: perfbackend.searchsorted_left(be, s, q),
                     lambda n: (np.sort(perfdata.dense_np(n, 1, np.float32)), perfdata.dense_np(n, 2, np.float32)), lambda n: 3 * n * 8),
    "sort": (lambda be, x: perfbackend.sort_copy(be, x), lambda n: (perfdata.dense_np(n, 1, np.float32),), lambda n: 3 * n * 4),
}
SIZES_C7 = {"axpy": [10_000, 1_000_000], "reduce": [10_000, 1_000_000], "matmul": [64, 512],
            "searchsorted": [10_000, 1_000_000], "sort": [10_000, 1_000_000]}
if not QUICK:
    SIZES_C7 = {"axpy": [10_000, 100_000, 1_000_000, 10_000_000], "reduce": [10_000, 100_000, 1_000_000, 10_000_000],
                "matmul": [64, 256, 1024, 2048], "searchsorted": [10_000, 100_000, 1_000_000, 4_000_000], "sort": [10_000, 100_000, 1_000_000, 4_000_000]}


def _same_result(a, b):
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    return a.shape == b.shape and bool(np.allclose(a, b, rtol=1e-3, atol=1e-3 * max(1.0, float(np.abs(b).max(initial=0.0)))))


def exp_c7():
    rows = []
    backends = CPU_BACKENDS + ([GPU_BACKEND] if GPU_BACKEND else [])
    for op, (fn, make, need) in OPS.items():
        for n in SIZES_C7[op]:
            perfmemory.check_budget(need(n), f"{op} n={n:,}", MEM_LIMIT)
            arrays = make(n)
            ref = None
            for be in backends:
                if perfbackend.is_gpu(be) and not gpu_budget_ok(need(n), f"{op} n={n:,}"):
                    continue
                r = bench_backend(be, fn, *arrays)
                out = perfbackend.to_numpy(be, r["result"])
                ref = out if ref is None else ref
                rows.append(RECORDER.add("C7_backends", {"op": op, "n": n, "backend": be, "time_s": r["time_s"], "cold_s": r["cold_s"],
                                                         "iqr_s": r["iqr_s"], "same_as_numpy": _same_result(out, ref), "timing": "device-resident"}))
    for r in rows:
        base = next(x["time_s"] for x in rows if x["op"] == r["op"] and x["n"] == r["n"] and x["backend"] == "numpy")
        r["speedup_vs_numpy"] = perfmodels.speedup(base, r["time_s"])
    print(perfbench.table(rows, ["op", "n", "backend", "time_s", "cold_s", "speedup_vs_numpy", "same_as_numpy"]))
    # Graph-6：密な行列による BFS（V² の演算／段）と、隣接リストの BFS（第1.5章）
    graph = []
    nv = 512 if QUICK else 2048
    _, edges = perfdata.grid_graph(int(nv ** 0.5), int(nv ** 0.5))
    nv = int(nv ** 0.5) ** 2
    adj, matrix = build_graph(nv, edges)
    M = np.asarray(matrix, dtype=np.float32)
    t_list = perfbench.measure(lambda: bfs(adj, 0), repeats=REPEATS)["wall"]["median"]
    graph.append({"method": "bfs (adjacency list, python)", "backend": "python", "time_s": t_list, "work": f"O(V+E) = {nv + 2 * len(edges)}"})
    ref = np.asarray(bfs(adj, 0)["dist"])
    for be in backends:
        if perfbackend.is_gpu(be) and not gpu_budget_ok(M.nbytes * 2, "dense BFS"):
            continue
        r = bench_backend(be, lambda b, m: perfbackend.bfs_levels_dense(b, m, 0), M)
        same = bool((perfbackend.to_numpy(be, r["result"]) == ref).all())
        levels = int(ref.max()) + 1
        graph.append({"method": "bfs_levels_dense (V^2 per level)", "backend": be, "time_s": r["time_s"], "work": f"{levels} levels × V^2 = {levels * nv * nv:,}",
                      "same_dist": same})
    for g in graph:
        RECORDER.add("C7_graph", g)
    print()
    print(perfbench.table(graph))
    if GPU_BACKEND is None:
        print("\\n[スキップ] GPU のバックエンドの測定：使える GPU がありません（", BACKENDS["torch-cuda"]["status"], "）。CPU の結果だけを記録しました。")
    for op in OPS:
        perfviz.lines({be: [(r["n"], r["time_s"]) for r in rows if r["op"] == op and r["backend"] == be] for be in backends},
                      "N", "time [s] (device-resident)", f"C7: {op}", logx=True, logy=True)
    return rows, graph


C7 = run_experiment("C7", exp_c7)
''')
    md(THINK + "　GPU が CPU より遅かった計算・大きさはどれですか。その理由を、起動・同期の固定コスト、Work の大きさ、Arithmetic Intensity で説明してください。"
       "（GPU がない場合は、第2.5章の仮想の計算機のモデルで予想を書いてください。**予想であって実測ではない**と明記する。）"
       "密な行列による BFS は、隣接リストの BFS より総演算量がどれだけ多いですか。それでも GPU が速いことがあるとしたら、なぜですか。")

    chapter("実験 C9　Work–Span・Amdahl・Roofline（理論と実測、RQ11）", "全員", "第2.4・2.5章",
            "Reduction の Work と Span、Amdahl の上限、実測の点を Roofline に置く", "C9", "parallelism・S(P)・intensity", "実験 C10")
    md(EXPERIMENT + """　(1) tree_reduce の additions（Work）と levels（Span）から並列度を求め、理想の T_P（Brent の範囲）を表にします。
(2) Amdahl の法則で、並列化できる割合 f ごとの S(P) の上限を描きます。(3) 実験 C5・C6・C7 の実測の点（AXPY・行列積）を、
`estimate_workload` の Intensity と測った FLOP/s で、**仮想の計算機**の Roofline の図に置きます（実在の製品の屋根ではありません）。""")
    code('''
def exp_c9():
    rows = []
    for n in (8, 1_000, 1_000_000):
        work = n - 1
        span = perfmemory.log2_ceil(n)
        if n <= 1_000:
            _, add, lev = tree_reduce([1.0] * n)
            assert (add, lev) == (work, span), "tree_reduce の回数がモデルと違う"
        for p in (1, 4, 64, 4096):
            rows.append(RECORDER.add("C9_workspan", {"n": n, "P": p, "work": work, "span": span, "parallelism": round(perfmodels.parallelism(work, span), 1),
                                                     "lower_bound_TP": perfmodels.work_span_bound(work, span, p),
                                                     "brent_upper_TP": work / p + span}, kind="model"))
    print(perfbench.table(rows))
    ps = [1, 2, 4, 8, 16, 64, 256, 1024]
    perfviz.lines({f"f={f}": [(p, perfmodels.amdahl_speedup(f, p)) for p in ps] for f in (0.5, 0.9, 0.95, 0.99)},
                  "processors P", "speedup S(P)", "C9: Amdahl's law (model)", logx=True, logy=True,
                  kinds={f"f={f}": "model" for f in (0.5, 0.9, 0.95, 0.99)})
    points = []
    for name, src in (("C5", C5), ("C6", C6), ("C7", C7)):
        if not src:
            print(f"[スキップ] Roofline の {name} の点：{name} が実行されていません")
    if C5:
        for r in C5[0]:
            if r["op"] == "axpy" and r["impl"] == "numpy":
                w = estimate_workload("axpy", (r["n"],))
                points.append({"label": f"axpy n={r['n']:,}", "intensity": w["intensity"], "flops_per_s": w["flops"] / r["time_s"], "kind": "measured"})
    if C6:
        for r in C6:
            if r["impl"] == "numpy" and r["dtype"] == "float64":
                w = estimate_workload("matmul", (r["n"],) * 3)
                points.append({"label": f"matmul n={r['n']}", "intensity": w["intensity"], "flops_per_s": w["flops"] / r["time_s"], "kind": "measured"})
    if C7 and GPU_BACKEND:
        for r in C7[0]:
            if r["backend"] == GPU_BACKEND and r["op"] in ("axpy", "matmul"):
                sizes = (r["n"],) if r["op"] == "axpy" else (r["n"],) * 3
                w = estimate_workload(r["op"], sizes, 4)
                points.append({"label": f"GPU {r['op']} n={r['n']:,}", "intensity": w["intensity"], "flops_per_s": w["flops"] / r["time_s"], "kind": "measured"})
    for m_name, m in perfmodels.VIRTUAL_MACHINES.items():
        for p in points:
            rp = roofline_point(p["intensity"] * 1e6, 1e6, m["peak_flops"], m["bandwidth"])
            RECORDER.add("C9_roofline", {"machine": m_name, "point": p["label"], "intensity": round(p["intensity"], 4),
                                         "measured_flops_per_s": p["flops_per_s"], "virtual_attainable": rp["attainable"], "virtual_bound": rp["bound"]},
                         kind="model")
    print()
    print(perfbench.table(points, ["label", "intensity", "flops_per_s", "kind"]))
    perfviz.roofline(perfmodels.VIRTUAL_MACHINES, points, "C9: measured points on VIRTUAL rooflines (not real products)")
    return rows, points


C9 = run_experiment("C9", exp_c9)
''')
    md(THINK + "　N = 1,000,000 の Reduction の並列度はいくつですか。P = 4096 でも T_P が span より小さくならないのはなぜですか。"
       "AXPY と行列積の点は、Roofline の図のどちらの側（memory・compute）にありますか。実測の点が屋根より下にあるのはなぜですか。")

    chapter("実験 C10　Host–Device の転送と end-to-end の時間（RQ10）", "GPU がある場合", "第2.6章",
            "転送の時間、device-resident と end-to-end、CUDA Event、GPU のメモリ", "C10", "転送の時間・計算の時間・割合・ピーク", "Stage 3")
    md(EXPERIMENT + """　(1) N を変えて、CPU→GPU の転送・GPU の計算・GPU→CPU の転送の時間を別々に測り、end-to-end の時間の中の転送の割合を求めます。
(2) 行列積を CUDA Event（GPU の中の時間）と、同期した wall time の両方で測ります。(3) GPU のメモリのピーク（PyTorch の場合）。
**GPU がなければ、全部を理由とともにスキップします（値は作りません）**。""")
    code('''
def exp_c10():
    if GPU_BACKEND is None:
        print("[スキップ] C10：使える GPU がありません。転送の時間は測っていません（値を推測で埋めない）。")
        return None
    be = GPU_BACKEND
    torch_mod = perfbackend._import_torch() if be == "torch-cuda" else None
    rows = []
    for n in ([100_000, 1_000_000, 4_000_000] if QUICK else [100_000, 1_000_000, 10_000_000, 30_000_000]):
        need = 3 * n * 4
        if not gpu_budget_ok(need, f"転送 n={n:,}"):
            continue
        perfmemory.check_budget(need, f"転送 n={n:,}（CPU 側）", MEM_LIMIT)
        x = perfdata.dense_np(n, 1, np.float32)
        y = perfdata.dense_np(n, 2, np.float32)
        sync = lambda: perfbackend.sync(be)
        t_h2d = perfbench.measure(lambda: (perfbackend.to_device(be, x), perfbackend.to_device(be, y)), repeats=REPEATS, sync=sync)["wall"]["median"]
        dx, dy = perfbackend.to_device(be, x), perfbackend.to_device(be, y)
        sync()
        t_cmp = perfbench.measure(lambda: perfbackend.axpy(be, 2.0, dx, dy), repeats=REPEATS, sync=sync)["wall"]["median"]
        dz = perfbackend.axpy(be, 2.0, dx, dy)
        sync()
        t_d2h = perfbench.measure(lambda: perfbackend.to_numpy(be, dz), repeats=REPEATS, sync=sync)["wall"]["median"]
        t_e2e = perfbench.measure(lambda: perfbackend.to_numpy(be, perfbackend.axpy(be, 2.0, perfbackend.to_device(be, x), perfbackend.to_device(be, y))),
                                  repeats=REPEATS, sync=sync)["wall"]["median"]
        t_cpu = perfbench.measure(lambda: 2.0 * x + y, repeats=REPEATS)["wall"]["median"]
        rows.append(RECORDER.add("C10_transfer", {"n": n, "bytes_h2d": 2 * n * 4, "h2d_s": t_h2d, "compute_s": t_cmp, "d2h_s": t_d2h, "end_to_end_s": t_e2e,
                                                  "transfer_fraction": round((t_h2d + t_d2h) / t_e2e, 3) if t_e2e else None,
                                                  "h2d_GB_per_s": 2 * n * 4 / t_h2d / 1e9, "numpy_cpu_s": t_cpu}))
        del dx, dy, dz
    print(perfbench.table(rows))
    if torch_mod is not None:
        n = 1024
        if gpu_budget_ok(3 * n * n * 4, "matmul の CUDA Event"):
            perfmemory.reset_gpu_peak(torch_mod)
            A = torch_mod.randn(n, n, device="cuda", generator=torch_mod.Generator(device="cuda").manual_seed(SEED))
            B = torch_mod.randn(n, n, device="cuda", generator=torch_mod.Generator(device="cuda").manual_seed(SEED + 1))
            ev = perfbench.gpu_time(lambda: A @ B, repeats=REPEATS, torch_module=torch_mod)
            wall = perfbench.measure(lambda: A @ B, repeats=REPEATS, sync=lambda: perfbackend.sync(be))["wall"]
            mem = perfmemory.gpu_memory_stats(torch_mod)
            RECORDER.add("C10_events", {"n": n, "cuda_event_median_s": ev["median"] if ev else None, "wall_sync_median_s": wall["median"],
                                        "GFLOP_per_s_event": 2 * n ** 3 / ev["median"] / 1e9 if ev else None})
            RECORDER.add("C10_gpu_memory", dict(mem or {}, n=n), kind="memory")
            print(f"\\nmatmul {n}×{n}（float32）：CUDA Event {perfbench.fmt_seconds(ev['median'] if ev else None)}・同期した wall {perfbench.fmt_seconds(wall['median'])}")
            print("GPU のメモリ:", {k: perfmemory.human(v) if isinstance(v, int) else v for k, v in (mem or {}).items()})
            del A, B
    perfviz.lines({"end-to-end (GPU)": [(r["n"], r["end_to_end_s"]) for r in rows], "compute only (GPU)": [(r["n"], r["compute_s"]) for r in rows],
                   "numpy (CPU)": [(r["n"], r["numpy_cpu_s"]) for r in rows]}, "N", "time [s]", "C10: transfer vs compute (axpy)", logx=True, logy=True)
    return rows


C10 = run_experiment("C10", exp_c10)
''')
    md(THINK + "　AXPY では end-to-end の時間のうち、転送の割合はどれくらいですか。転送を含めると、GPU は CPU（NumPy）より速いですか。"
       "「データを GPU に置いたまま多くの計算をする」ことがなぜ大切かを、この結果で説明してください。"
       "（この実験の転送は通常の（pageable）メモリからの転送です。pinned memory を使うと転送の速さが変わることがあります。発展として調べてもよい。）")
    md(WRITE + """

**Stage 2 のまとめ（チームで記入）**　実測値・理論値・仮想の値を区別して書く。GPU を測っていない場合はそう書く。
- C5：
- C6：
- C7：
- C9：
- C10：
""")
