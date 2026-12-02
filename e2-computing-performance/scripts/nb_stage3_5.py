"""Notebook の Stage 3（研究ルート A〜F）・Stage 4（統合評価・unittest）・Stage 5（独自研究）・Appendix（GCP）。
build_notebook.py から呼ぶ（教員用、配布しない）。**完成解答を書かない**"""


def build(b):
    md, code, task, hints, chapter, stage = b.md, b.code, b.task, b.hints, b.chapter, b.stage
    TEACHER, CHECK, THINK, EXPERIMENT, WRITE = b.TEACHER, b.CHECK, b.THINK, b.EXPERIMENT, b.WRITE

    stage("Stage 3　選択研究ルート（A〜D から少なくとも 1 つ。E・F は発展）", """
**選んだルートの課題が必須**になります（A：4・B：4・C：5・D：4）。選んでいないルートの動作確認・実験は「[スキップ]」と表示されます
（設定のセルの `SELECTED_ROUTES`）。**読むだけなら、どのルートの説明も役に立ちます**（ほかのルートの考え方を、自分のルートの考察に使ってよい）。
各ルートは「理論 → 課題 → 動作確認 → 実験（3〜4）→ 考察」の順です。
""")

    # ======================================================== Route A
    chapter("Route A　Dense Numerical Computing（密な数値計算）", "Route A を選んだチームは必須（4 課題）", "第2.3章",
            "Blocking（タイル化）、畳み込み、im2col、補助領域と局所性、CPU/GPU", "RA-1〜RA-3", "時間・tiles・補助の要素数・GFLOP/s", "Route B")
    md("""
**中心の問い**：Blocking・im2col は、演算量・補助領域・メモリの局所性・CPU/GPU の性能をどう変えるか。

**Blocking（タイル化）**：行列を block × block の小さな**タイル**に分けて計算します。1 つのタイルの計算で使うデータがキャッシュ（GPU では Shared Memory）に
収まれば、同じ値を何度も**速いメモリから**読めます（**演算量は 2MKN のまま変わらない**。変わるのはデータの移動）。

**畳み込み（2 次元、'valid'）**：出力 `out[i][j] = Σ_u Σ_v image[i+u][j+v]·kernel[u][v]`（深層学習の「畳み込み」は、厳密には
相互相関＝カーネルを反転しない、この形）。出力は (H − kh + 1) × (W − kw + 1)。
**im2col**：各出力の位置のパッチ（kh × kw 個の値）を 1 行に並べた行列を作り、カーネルを並べたベクトルとの**行列積**にします。
演算量は同じですが、**補助の行列 (出力の数) × kh·kw 個の要素**を使います（各画素がおよそ kh·kw 回コピーされる）。
その代わり、高速な行列積（BLAS・GPU）を使えます（**時間と空間のトレードオフ**）。
""")
    task(2, "E2-A.1 matmul_blocked", "タイル化した行列積", '''
def matmul_blocked(A, B, block):
    """A（m×k）と B（k×n）の積を block × block のタイルに分けて計算し、(C, tiles) を返す（C は float の list の list）。

    C を 0.0 で初期化。ii（行）・kk（内側の次元）・jj（列）を 0 から block ずつ進める 3 重ループ（この順序）で、
    1 つの (ii, kk, jj) の組を 1 タイルと数える（tiles）。タイルの中で i（ii〜）・p（kk〜）・j（jj〜）について
    C[i][j] += A[i][p] · B[p][j]（範囲の終わりは行列の大きさで切る）。
    block < 1、A の列の数と B の行の数が違うときは ValueError。A・B を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="A")
    task(2, "E2-A.2 conv2d_direct", "畳み込み（直接法）", '''
def conv2d_direct(image, kernel):
    """2 次元の畳み込み（'valid'、カーネルを反転しない相互相関）を直接計算して、出力（float の list の list）を返す。

    出力の大きさ (H − kh + 1) × (W − kw + 1)。out[i][j] = Σ_{u} Σ_{v} image[i+u][j+v] · kernel[u][v]
    （0.0 から、u の外側・v の内側の順に足す）。カーネルが画像より大きい（kh > H または kw > W）なら ValueError。
    """
    raise NotImplementedError("学生実装課題")
''', route="A")
    task(2, "E2-A.3 im2col", "パッチを行に並べる（補助領域）", '''
def im2col(image, kh, kw):
    """各出力の位置 (i, j)（i が外側、j が内側の順）のパッチを 1 行にした行列（list の list）を返す。

    1 行 = [image[i+u][j+v] for u in range(kh) for v in range(kw)]（u が外側）。行の数 = (H − kh + 1)(W − kw + 1)、列の数 = kh·kw。
    kh・kw が 1 未満、または画像より大きいときは ValueError。image を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="A")
    task(2, "E2-A.4 conv2d_im2col", "im2col と内積による畳み込み", '''
def conv2d_im2col(image, kernel):
    """im2col（E2-A.3）を使って畳み込みを計算し、conv2d_direct と同じ形の出力を返す。

    カーネルを u が外側の順に 1 列に並べ（kh·kw 個）、im2col の各行との内積（0.0 から順に足す）を出力の値にする。
    im2col の行の順（出力の位置の順）に並んだ値を、出力の幅 (W − kw + 1) ごとに区切って 2 次元にする。
    """
    raise NotImplementedError("学生実装課題")
''', route="A")
    md(CHECK + "（Route A）")
    code('''
if route("A"):
    IMG = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    KER = [[1, 2], [3, 4]]
    check("matmul_blocked：2×2・block 1（タイル 8）", matmul_blocked, ([[1, 2], [3, 4]], [[5, 6], [7, 8]], 1),
          expected=([[19.0, 22.0], [43.0, 50.0]], 8))
    check("matmul_blocked：3×3・block 2（端のタイルは小さい。タイル 2×2×2 = 8）", matmul_blocked,
          ([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 2), expected=([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]], 8))
    check("matmul_blocked：7×5×6 は NumPy と一致（block 3）", lambda: perfcheck.close(
        matmul_blocked(perfdata.dense_matrix(7, 5, 1), perfdata.dense_matrix(5, 6, 2), 3)[0],
        (np.array(perfdata.dense_matrix(7, 5, 1)) @ np.array(perfdata.dense_matrix(5, 6, 2))).tolist()), (), expected=True)
    check_raises("matmul_blocked：block 0 は ValueError", matmul_blocked, ([[1.0]], [[1.0]], 0), ValueError)
    check("conv2d_direct：3×3 と 2×2", conv2d_direct, (IMG, KER), expected=[[37.0, 47.0], [67.0, 77.0]])
    check_raises("conv2d_direct：カーネルが大きい", conv2d_direct, ([[1.0]], KER), ValueError)
    check("im2col：3×3 の 2×2 パッチ", im2col, (IMG, 2, 2), expected=[[1, 2, 4, 5], [2, 3, 5, 6], [4, 5, 7, 8], [5, 6, 8, 9]])
    check_raises("im2col：0 の大きさは ValueError", im2col, (IMG, 0, 2), ValueError)
    check("conv2d_im2col：直接法と同じ", conv2d_im2col, (IMG, KER), expected=[[37.0, 47.0], [67.0, 77.0]])
    check("conv2d_im2col：6×5 の画像・3×2 のカーネルで直接法と一致", lambda: conv2d_im2col(perfdata.small_image(6, 5, 3), perfdata.dense_matrix(3, 2, 4))
          == conv2d_direct(perfdata.small_image(6, 5, 3), perfdata.dense_matrix(3, 2, 4)), (), expected=True)
''')
    md(EXPERIMENT + """（Route A）　**RA-1**：block の大きさを変えた matmul_blocked と matmul_naive の時間（Pure Python では局所性の効果は小さく、ループの手間が見える）。
**RA-2**：画像の大きさを変えた conv2d_direct と conv2d_im2col の時間と、im2col の補助の要素数（画像の要素数との比）。
**RA-3**：im2col の行列とカーネルの積を NumPy・PyTorch CPU・GPU で（device-resident）。**仮説の例**：im2col の補助領域は kh·kw 倍に増えるが、
行列積のライブラリを使えるので速くなる。""")
    code('''
def exp_route_a():
    rows = []
    n = 48 if QUICK else 96
    A, B = perfdata.dense_matrix(n, n, 1), perfdata.dense_matrix(n, n, 2)
    t0 = perfbench.measure(lambda: matmul_naive(A, B), repeats=REPEATS)["wall"]["median"]
    rows.append(RECORDER.add("RA1_blocking", {"n": n, "impl": "naive", "block": None, "tiles": None, "time_s": t0}))
    for blk in (4, 8, 16, n):
        tiles = matmul_blocked(A, B, blk)[1]
        t = perfbench.measure(lambda: matmul_blocked(A, B, blk), repeats=REPEATS)["wall"]["median"]
        rows.append(RECORDER.add("RA1_blocking", {"n": n, "impl": "blocked", "block": blk, "tiles": tiles, "time_s": t}))
    print(perfbench.table(rows))
    conv = []
    kern = perfdata.kernel(3)
    for h in ([16, 32, 64] if QUICK else [32, 64, 128, 256]):
        img = perfdata.small_image(h, h, SEED)
        cols = im2col(img, 3, 3)
        aux = len(cols) * len(cols[0])
        td = perfbench.measure(lambda: conv2d_direct(img, kern), repeats=REPEATS)["wall"]["median"]
        ti = perfbench.measure(lambda: conv2d_im2col(img, kern), repeats=REPEATS)["wall"]["median"]
        conv.append(RECORDER.add("RA2_conv", {"H=W": h, "direct_s": td, "im2col_s": ti, "image_cells": h * h, "im2col_cells": aux,
                                              "aux_ratio": round(aux / (h * h), 2)}))
    print()
    print(perfbench.table(conv))
    lib = []
    h, k = (256, 5) if QUICK else (1024, 7)
    out_cells = (h - k + 1) ** 2
    perfmemory.check_budget(out_cells * k * k * 4 * 2, f"im2col の行列（{h}×{h}、{k}×{k}）", MEM_LIMIT)
    img = perfdata.dense_np((h, h), 1, np.float32)
    win = np.lib.stride_tricks.sliding_window_view(img, (k, k))            # view（コピーなし）
    cols_np = np.ascontiguousarray(win.reshape(out_cells, k * k))          # ここで im2col の行列を作る（コピー）
    kvec = perfdata.dense_np((k * k, 1), 2, np.float32)
    backends = CPU_BACKENDS + ([GPU_BACKEND] if GPU_BACKEND else [])
    for be in backends:
        if perfbackend.is_gpu(be) and not gpu_budget_ok(cols_np.nbytes * 2, "im2col の行列積"):
            continue
        r = bench_backend(be, lambda b, C, K: perfbackend.matmul(b, C, K), cols_np, kvec)
        lib.append(RECORDER.add("RA3_im2col_backends", {"H=W": h, "k": k, "backend": be, "time_s": r["time_s"],
                                                        "im2col_bytes": cols_np.nbytes, "image_bytes": img.nbytes,
                                                        "GFLOP_per_s": 2 * out_cells * k * k / r["time_s"] / 1e9}))
    print()
    print(perfbench.table(lib))
    if GPU_BACKEND is None:
        print("[スキップ] RA-3 の GPU：使える GPU がありません。")
    perfviz.lines({"direct": [(r["H=W"], r["direct_s"]) for r in conv], "im2col": [(r["H=W"], r["im2col_s"]) for r in conv]},
                  "H = W", "time [s]", "Route A: convolution (pure Python)", logx=True, logy=True)
    return rows, conv, lib


RA = run_experiment("Route A", exp_route_a) if route("A") else None
''')
    md(THINK + "（Route A）　Pure Python では Blocking で速くなりましたか。速くならなかったなら、なぜですか（Python の list の要素は数値への参照で、"
       "キャッシュの効果よりループの手間が大きい）。C・GPU の行列積のライブラリが Blocking を使う理由を、データの再利用で説明してください。"
       "im2col の補助の要素数は画像の何倍でしたか。その倍率は何で決まりますか。")

    # ======================================================== Route B
    chapter("Route B　Sparse and Irregular Computing（疎で不規則な計算）", "Route B を選んだチームは必須（4 課題）", "第1.5章・第2.5章",
            "CSR、疎行列とベクトルの積、間接参照、負荷の不均衡、frontier による BFS", "RB-1〜RB-3", "nnz・バイト数・時間・frontier の大きさ", "Route C")
    md("""
**中心の問い**：疎行列（CSR）は密行列より、いつ・なぜ速い（遅い）か。不規則なアクセスと負荷の不均衡は、CPU・GPU の性能をどう変えるか。

**CSR（Compressed Sparse Row）**：0 でない値（nnz 個）だけを 3 つの配列で持ちます。
```
M = [[0, 2, 0],          data    = [2, 1, 3]       （0 でない値、行の順）
     [0, 0, 0],    →     indices = [1, 0, 2]       （その値の列の番号）
     [1, 0, 3]]          indptr  = [0, 1, 1, 3]    （行 i の値は data[indptr[i] : indptr[i+1]]。長さ 行の数 + 1）
```
- メモリ：密は m·n 個、CSR は 2·nnz + m + 1 個。**density（nnz の割合）が小さいほど得**。
- 行列とベクトルの積（SpMV）：演算 2·nnz。`x[indices[k]]` は**間接参照**（どこを読むかがデータで決まる）で、アクセスが不規則（キャッシュ・GPU の coalescing に不利）。
- 行ごとの nnz が偏る（skewed）と、行ごとに並列にしたとき**負荷が不均衡**になります（ある GPU のスレッドだけ長く働く）。
- **グラフも CSR で表せます**（隣接リストを連続した 2 つの配列にしたもの）。frontier（今の段の頂点のリスト）ごとに次の段を作る BFS は、
  段の中の頂点を並列に処理できます（GPU の BFS の基本。段の数だけ同期）。
""")
    task(2, "E2-B.1 dense_to_csr", "密行列から CSR へ", '''
def dense_to_csr(M):
    """密な行列 M（list の list）を CSR の (data, indices, indptr) に変換して返す。

    行の順・各行の中は列の順に、0 でない値（x != 0）を data に、その列の番号を indices に入れる。
    indptr は [0] から始め、各行の終わりで len(data) を追加する（長さ 行の数 + 1）。M を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="B")
    task(2, "E2-B.2 csr_matvec", "疎行列とベクトルの積（間接参照）", '''
def csr_matvec(data, indices, indptr, x):
    """CSR の行列とベクトル x の積 y（float の list、長さ 行の数 = len(indptr) − 1）を返す。

    y[i] = Σ_{k = indptr[i]}^{indptr[i+1] − 1} data[k] · x[indices[k]]（0.0 から順に足す）。
    len(data) != len(indices)、または indptr[-1] != len(data) なら ValueError。引数を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="B")
    task(2, "E2-B.3 edges_to_csr", "辺のリストからグラフの CSR へ", '''
def edges_to_csr(n, edges, directed=False):
    """頂点 0〜n−1 と辺のリストから、グラフの CSR (indptr, indices) を返す。

    頂点 u の隣は indices[indptr[u] : indptr[u+1]] で、**昇順・重複なし**。無向（directed=False）なら (u, v) で u→v と v→u の両方。
    自己ループは 1 回。頂点の番号が範囲外なら ValueError。（第1.5章の build_graph の隣接リストを連結したものと同じ。）
    """
    raise NotImplementedError("学生実装課題")
''', route="B")
    task(2, "E2-B.4 bfs_frontier", "frontier（段）ごとの BFS", '''
def bfs_frontier(indptr, indices, start):
    """CSR のグラフを、段（frontier）ごとに BFS して辞書を返す。キューは使わない。

    {"dist": 各頂点の距離（到達できなければ -1）,
     "frontier_sizes": 各段の frontier の頂点の数のリスト（最初は [1, …]）,
     "edges_examined": 調べた辺の数（frontier の各頂点の隣を 1 つ調べるごとに 1）}

    frontier = [start] から始め、空でない間：frontier の大きさを記録し、frontier の頂点 v を順に、その隣 w を CSR の順に調べ、
    dist[w] が -1 なら dist[w] = dist[v] + 1 にして次の frontier の末尾に加える。次の frontier に移る。
    start が範囲外なら ValueError。
    """
    raise NotImplementedError("学生実装課題")
''', route="B")
    md(CHECK + "（Route B）")
    code('''
if route("B"):
    MS = [[0, 2, 0], [0, 0, 0], [1, 0, 3]]
    check("dense_to_csr：空の行を含む", dense_to_csr, (MS,), expected=([2, 1, 3], [1, 0, 2], [0, 1, 1, 3]))
    check("dense_to_csr：全部 0", dense_to_csr, ([[0, 0], [0, 0]],), expected=([], [], [0, 0, 0]))
    check("csr_matvec：x = [1, 2, 3]", csr_matvec, ([2, 1, 3], [1, 0, 2], [0, 1, 1, 3], [1, 2, 3]), expected=[4.0, 0.0, 10.0])
    check_raises("csr_matvec：長さが合わない", csr_matvec, ([1.0], [0, 1], [0, 1], [1.0, 1.0]), ValueError)
    check("csr_matvec：疎な 20×15 の行列で NumPy の密な積と一致", lambda: perfcheck.close(
        csr_matvec(*dense_to_csr(perfdata.sparse_dense(20, 15, 0.2, 1)), list(range(15))),
        (np.array(perfdata.sparse_dense(20, 15, 0.2, 1)) @ np.arange(15)).tolist()), (), expected=True)
    check("edges_to_csr：無向・重複", edges_to_csr, (4, [(0, 1), (1, 2), (0, 1), (2, 3)]), expected=([0, 1, 3, 5, 6], [1, 0, 2, 1, 3, 2]))
    check("edges_to_csr：有向", edges_to_csr, (3, [(0, 1), (2, 1)], True), expected=([0, 1, 1, 2], [1, 1]))
    check_raises("edges_to_csr：範囲外", edges_to_csr, (2, [(0, 2)]), ValueError)
    G6_CSR = ([0, 2, 4, 6, 9, 10, 10], [1, 2, 0, 3, 0, 3, 1, 2, 4, 3])
    check("bfs_frontier：6 頂点のグラフ（段の大きさ・調べた辺）", bfs_frontier, (*G6_CSR, 0),
          expected={"dist": [0, 1, 1, 2, 3, -1], "frontier_sizes": [1, 2, 1, 1], "edges_examined": 10})
    check("bfs_frontier：距離は独立した方法と一致", bfs_frontier, (*G6_CSR, 4),
          predicate=lambda r: r["dist"] == perfcheck.reachable_distances(G6, 4))
    check_raises("bfs_frontier：範囲外の start", bfs_frontier, (*G6_CSR, 9), ValueError)
''')
    md(EXPERIMENT + """（Route B）　**RB-1**：density を変えた密行列と CSR のメモリ（要素の数・NumPy のバイト数）と、行列とベクトルの積の時間（Pure Python の密・CSR、NumPy の密）。
**RB-2**：同じ nnz で、配置（random・banded・skewed）を変えたときの行ごとの nnz の偏り（最大 ÷ 平均＝負荷の不均衡）と時間。
**RB-3**：グラフの形ごとの frontier の大きさの列（並列にできる仕事の量と段の数）。PyTorch があれば、疎行列（CSR）とベクトルの積を CPU・GPU でも測ります。""")
    code('''
def dense_matvec_py(M, x):
    return [sum(a * b for a, b in zip(row, x)) for row in M]


def exp_route_b():
    rows = []
    n = 200 if QUICK else 600
    x = [float(i % 7) for i in range(n)]
    for density in (0.005, 0.02, 0.1, 0.4):
        M = perfdata.sparse_dense(n, n, density, SEED)
        csr = dense_to_csr(M)
        Mnp = np.asarray(M)
        t_dense = perfbench.measure(lambda: dense_matvec_py(M, x), repeats=REPEATS)["wall"]["median"]
        t_csr = perfbench.measure(lambda: csr_matvec(*csr, x), repeats=REPEATS)["wall"]["median"]
        t_np = perfbench.measure(lambda: Mnp @ np.asarray(x), repeats=REPEATS)["wall"]["median"]
        nnz = len(csr[0])
        rows.append(RECORDER.add("RB1_density", {"n": n, "density": density, "nnz": nnz, "dense_cells": n * n, "csr_cells": 2 * nnz + n + 1,
                                                 "dense_np_bytes": Mnp.nbytes, "csr_np_bytes_est": nnz * (8 + 8) + (n + 1) * 8,
                                                 "dense_py_s": t_dense, "csr_py_s": t_csr, "dense_numpy_s": t_np}))
    print(perfbench.table(rows))
    pat = []
    for pattern in ("random", "banded", "skewed"):
        M = perfdata.sparse_dense(n, n, 0.05, SEED, pattern)
        data, idx, ptr = dense_to_csr(M)
        per_row = [ptr[i + 1] - ptr[i] for i in range(n)]
        t = perfbench.measure(lambda: csr_matvec(data, idx, ptr, x), repeats=REPEATS)["wall"]["median"]
        pat.append(RECORDER.add("RB2_pattern", {"pattern": pattern, "nnz": len(data), "max_row_nnz": max(per_row),
                                                "mean_row_nnz": round(sum(per_row) / n, 2), "imbalance": round(max(per_row) / max(sum(per_row) / n, 1e-9), 2),
                                                "csr_py_s": t, "time_per_nnz_s": t / max(len(data), 1)}))
    print()
    print(perfbench.table(pat))
    fr = []
    for shape, (nv, edges) in perfdata.graph_shapes(400 if QUICK else 4_000, seed=SEED).items():
        ptr, idx = edges_to_csr(nv, edges)
        r = bfs_frontier(ptr, idx, 0)
        s = r["frontier_sizes"]
        fr.append(RECORDER.add("RB3_frontier", {"shape": shape, "V": nv, "levels": len(s), "max_frontier": max(s), "mean_frontier": round(sum(s) / len(s), 1),
                                                "edges_examined": r["edges_examined"], "first_sizes": str(s[:6])}))
    print()
    print(perfbench.table(fr))
    sp = []
    if "torch-cpu" in USABLE:
        torch = perfbackend._import_torch()
        m = 2_000 if QUICK else 20_000
        M = perfdata.sparse_dense(m, m, 0.001, SEED) if m <= 2_000 else None
        if M is not None:
            data, idx, ptr = dense_to_csr(M)
            for be in ["torch-cpu"] + (["torch-cuda"] if GPU_BACKEND == "torch-cuda" else []):
                dev = "cuda" if be == "torch-cuda" else "cpu"
                try:
                    torch.sparse_csr_tensor(torch.tensor([0, 1]), torch.tensor([0]), torch.tensor([1.0]), size=(1, 1), device=dev) @ torch.ones(1, 1, device=dev)
                except Exception as error:    # noqa: BLE001  この版の PyTorch が CSR の積に対応していない場合
                    print(f"[スキップ] PyTorch の CSR の積（{be}）：{type(error).__name__}: {str(error)[:120]}")
                    continue
                S = torch.sparse_csr_tensor(torch.tensor(ptr), torch.tensor(idx), torch.tensor(data, dtype=torch.float32), size=(m, m), device=dev)
                D = S.to_dense()
                v = torch.ones(m, 1, device=dev)
                sync = lambda b=be: perfbackend.sync(b)
                t_s = perfbench.measure(lambda: S @ v, repeats=REPEATS, sync=sync)["wall"]["median"]
                t_d = perfbench.measure(lambda: D @ v, repeats=REPEATS, sync=sync)["wall"]["median"]
                sp.append(RECORDER.add("RB3_torch_sparse", {"backend": be, "m": m, "nnz": len(data), "sparse_s": t_s, "dense_s": t_d}))
        print()
        print(perfbench.table(sp))
    else:
        print("[スキップ] PyTorch の疎行列の比較：PyTorch がありません。")
    perfviz.lines({"dense (python)": [(r["density"], r["dense_py_s"]) for r in rows], "CSR (python)": [(r["density"], r["csr_py_s"]) for r in rows],
                   "dense (numpy)": [(r["density"], r["dense_numpy_s"]) for r in rows]}, "density", "time [s]", "Route B: SpMV vs dense", logx=True, logy=True)
    return rows, pat, fr, sp


RB = run_experiment("Route B", exp_route_b) if route("B") else None
''')
    md(THINK + "（Route B）　Pure Python の CSR は、どの density から密より遅くなりましたか。NumPy の密な積と比べるとどうですか（何が公平でないか）。"
       "skewed の配置の imbalance は、行ごとに GPU のスレッドを割り当てたとき、何を意味しますか。star と path の frontier の大きさの違いから、GPU の BFS に向くグラフを説明してください。")

    # ======================================================== Route C
    chapter("Route C　Sequential Dependency and Parallel Algorithms（逐次依存と並列アルゴリズム）", "Route C を選んだチームは必須（5 課題）", "第2.2・2.4章",
            "Prefix Sum（Scan）の逐次・Hillis–Steele・Blelloch、Work-efficient、動的計画法の依存と領域の削減", "RC-1〜RC-3",
            "additions（Work）・steps（Span）・時間・表の要素数", "Route D")
    md("""
**中心の問い**：依存関係（Span）は、並列化による高速化をどう制限するか。並列にするために Work（総演算量）を増やす価値はあるか。

**Prefix Sum（累積和、Scan）**：inclusive は `out[i] = x[0] + … + x[i]`、exclusive は `out[i] = x[0] + … + x[i−1]`（out[0] = 0）。
逐次の方法は `out[i] = out[i−1] + x[i]` で、**各要素が直前の結果に依存**（Work N − 1、Span N − 1）。

| 方法 | Work（足し算） | Span（段） | 説明 |
| --- | --- | --- | --- |
| 逐次 | N − 1 | N − 1 | 依存の鎖 |
| **Hillis–Steele**（inclusive） | Σ_d (N − d) ≈ **N log N** | ⌈log2 N⌉ | d = 1, 2, 4, … で `new[i] = cur[i−d] + cur[i]`。段の中は独立。**Work が増える** |
| **Blelloch**（exclusive） | ≈ **2(N − 1)**（2 の累乗に詰めた長さで） | 2·log2 N | up-sweep（Reduction の木）と down-sweep。**Work-efficient** |

**動的計画法（LCS：最長共通部分列）**：表 `T[i][j]` は `T[i−1][j−1]`・`T[i−1][j]`・`T[i][j−1]` に依存します。同じ**反対角線**（i + j が同じ）の要素は
互いに独立なので並列に計算できます（wavefront）。長さだけが必要なら、**直前の行だけを持てば領域を O(nm) から O(m) に減らせます**（ただし、部分列そのものを
復元するには全体の表が必要：**時間と空間のトレードオフ**）。
""")
    task(2, "E2-C.1 prefix_sum_sequential", "逐次の累積和", '''
def prefix_sum_sequential(xs):
    """inclusive の累積和を先頭から順に求め、(out, additions) を返す。

    out[0] = xs[0]、out[i] = out[i−1] + xs[i]（足し算 1 回ずつ）。空なら ([], 0)。xs を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="C")
    task(2, "E2-C.2 scan_hillis_steele", "Hillis–Steele の並列 Scan（Work が増える）", '''
def scan_hillis_steele(xs):
    """Hillis–Steele の方法で inclusive の累積和を求め、(out, additions, steps) を返す。

    cur = xs のコピー。d = 1 から、d < n の間：new = cur のコピーを作り、i = d〜n−1 で new[i] = cur[i−d] + cur[i]（足し算 1 回ずつ）。
    cur = new、d を 2 倍、steps を 1 増やす（1 段 = 並列に実行できる足し算のまとまり）。空・1 要素は足し算 0・段 0。xs を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="C")
    task(2, "E2-C.3 scan_blelloch", "Blelloch の Work-efficient な Scan", '''
def scan_blelloch(xs):
    """Blelloch の方法で exclusive の累積和を求め、(out, additions, steps) を返す（out の長さは len(xs)）。

    m = n 以上の最小の 2 の累乗。t = xs の後ろに 0 を足して長さ m にしたもの。
    up-sweep：d = 1, 2, 4, …（d < m の間）。i = 2d−1, 4d−1, …（m 未満、2d ずつ）で t[i] = t[i] + t[i−d]。段ごとに steps + 1。
    t[m−1] = 0 にする。
    down-sweep：d = m/2, m/4, …, 1。i = 2d−1, 4d−1, … で left = t[i−d]、t[i−d] = t[i]、t[i] = t[i] + left。段ごとに steps + 1。
    足し算（up-sweep と down-sweep の両方）を additions に数える。返すのは t の先頭 n 個。空なら ([], 0, 0)。xs を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="C")
    task(2, "E2-C.4 lcs_full_table", "LCS（表全体を持つ動的計画法）", '''
def lcs_full_table(a, b):
    """文字列 a（長さ n）・b（長さ m）の最長共通部分列の長さを、(n+1)×(m+1) の表全体で求め、(length, cells, table_cells) を返す。

    T[0][*] = T[*][0] = 0。i = 1〜n、j = 1〜m の順に、a[i−1] == b[j−1] なら T[i][j] = T[i−1][j−1] + 1、
    違えば max(T[i−1][j], T[i][j−1])。cells は計算した要素の数（n·m）、table_cells は表の要素の数 (n+1)(m+1)。
    """
    raise NotImplementedError("学生実装課題")
''', route="C")
    task(2, "E2-C.5 lcs_rolling", "LCS（2 行だけ持つ：領域の削減）", '''
def lcs_rolling(a, b):
    """lcs_full_table と同じ長さを、長さ m+1 の 2 つの行（前の行・今の行）だけで求め、(length, cells, table_cells) を返す。

    同じ漸化式・同じ順序で計算し、1 行が終わるごとに前の行と今の行を入れかえる。table_cells = 2(m+1)（持っている要素の数）。
    """
    raise NotImplementedError("学生実装課題")
''', route="C")
    md(CHECK + "（Route C）")
    code('''
if route("C"):
    XS = [3, 1, 4, 1, 5]
    check("prefix_sum_sequential", prefix_sum_sequential, (XS,), expected=([3, 4, 8, 9, 14], 4))
    check("prefix_sum_sequential：空", prefix_sum_sequential, ([],), expected=([], 0))
    check("scan_hillis_steele：足し算 4+3+1 = 8・3 段", scan_hillis_steele, (XS,), expected=([3, 4, 8, 9, 14], 8, 3))
    check("scan_hillis_steele：1 要素", scan_hillis_steele, ([7],), expected=([7], 0, 0))
    check("scan_blelloch：exclusive・長さ 8 に詰めて 7+7 = 14 回・6 段", scan_blelloch, (XS,), expected=([0, 3, 4, 8, 9], 14, 6))
    check("scan_blelloch：空", scan_blelloch, ([],), expected=([], 0, 0))
    check("scan：3 つの方法の結果が 1〜40 要素で一致", lambda: all(
        scan_hillis_steele(list(range(1, n + 1)))[0] == prefix_sum_sequential(list(range(1, n + 1)))[0]
        == [s + x for s, x in zip(scan_blelloch(list(range(1, n + 1)))[0], range(1, n + 1))] for n in range(1, 41)), (), expected=True)
    check("lcs_full_table：ABCBDAB と BDCABA（長さ 4）", lcs_full_table, ("ABCBDAB", "BDCABA"), expected=(4, 42, 56))
    check("lcs_rolling：同じ長さ・表は 2 行", lcs_rolling, ("ABCBDAB", "BDCABA"), expected=(4, 42, 14))
    check("lcs：空の文字列", lambda: (lcs_full_table("", "AB"), lcs_rolling("AB", "")), (), expected=((0, 0, 3), (0, 0, 2)))
''')
    md(EXPERIMENT + """（Route C）　**RC-1**：N を変えた 3 つの Scan の additions（Work）と steps（Span）、理想の並列時間 max(Work/P, Span)（P = 4・1024）。
**RC-2**：Pure Python の時間と NumPy の `cumsum`（逐次のネイティブのコード）、GPU の `cumsum`（ある場合）。**RC-3**：LCS の表全体と 2 行の時間・メモリ（tracemalloc）と、
反対角線の数（Span の目安 n + m − 1）。**仮説の例**：Hillis–Steele は段が少ないが Work が大きいので、P が小さいと逐次より遅い。""")
    code('''
def exp_route_c():
    rows = []
    for n in (16, 256, 4_096) if QUICK else (16, 256, 4_096, 65_536):
        xs = list(range(n))
        for name, fn in (("sequential", prefix_sum_sequential), ("hillis_steele", scan_hillis_steele), ("blelloch", scan_blelloch)):
            res = fn(xs)
            work = res[1]
            span = res[2] if len(res) == 3 else work
            t = perfbench.measure(lambda: fn(xs), repeats=REPEATS)["wall"]["median"]
            rows.append(RECORDER.add("RC1_scan", {"n": n, "method": name, "work_additions": work, "span_steps": span,
                                                  "ideal_T_P4": perfmodels.work_span_bound(work, span, 4),
                                                  "ideal_T_P1024": perfmodels.work_span_bound(work, span, 1024), "python_s": t}))
    print(perfbench.table(rows))
    lib = []
    for n in (100_000, 1_000_000):
        perfmemory.check_budget(2 * n * 4, f"cumsum n={n:,}", MEM_LIMIT)
        x = perfdata.dense_np(n, 1, np.float32)
        backends = CPU_BACKENDS + ([GPU_BACKEND] if GPU_BACKEND else [])
        for be in backends:
            fn = (lambda b, v: v.cumsum(0)) if be != "numpy" else (lambda b, v: np.cumsum(v))
            r = bench_backend(be, fn, x)
            lib.append(RECORDER.add("RC2_cumsum", {"n": n, "backend": be, "time_s": r["time_s"]}))
    print()
    print(perfbench.table(lib))
    dp = []
    for L in (100, 200, 400) if QUICK else (200, 400, 800, 1_600):
        r = random.Random(SEED + L)
        a = "".join(r.choice("ACGT") for _ in range(L))
        b2 = "".join(r.choice("ACGT") for _ in range(L))
        _, peak_full = perfmemory.traced_peak(lcs_full_table, a, b2)
        _, peak_roll = perfmemory.traced_peak(lcs_rolling, a, b2)
        tf = perfbench.measure(lambda: lcs_full_table(a, b2), repeats=REPEATS)["wall"]["median"]
        tr = perfbench.measure(lambda: lcs_rolling(a, b2), repeats=REPEATS)["wall"]["median"]
        dp.append(RECORDER.add("RC3_lcs", {"n=m": L, "full_s": tf, "rolling_s": tr, "full_peak_bytes": peak_full, "rolling_peak_bytes": peak_roll,
                                           "antidiagonals": 2 * L - 1, "cells": L * L}))
    print()
    print(perfbench.table(dp))
    perfviz.lines({m: [(r["n"], r["work_additions"]) for r in rows if r["method"] == m] for m in ("sequential", "hillis_steele", "blelloch")},
                  "N", "additions (work)", "Route C: work of scan algorithms", logx=True, logy=True)
    return rows, lib, dp


RC = run_experiment("Route C", exp_route_c) if route("C") else None
''')
    md(THINK + "（Route C）　P = 4 と P = 1024 で、理想の並列時間が一番小さい Scan はどれですか。それはなぜですか。LCS の 2 行の方法で減ったのは時間ですか、領域ですか。"
       "部分列そのもの（文字）を復元したいときは、どちらの方法が必要ですか。")

    # ======================================================== Route D
    chapter("Route D　Memory Hierarchy and Data Layout（メモリ階層とデータ配置）", "Route D を選んだチームは必須（4 課題）", "第0.5章・第1.1章",
            "Row-major・Column-major、stride、gather（間接参照）、AoS と SoA、タイル化した転置", "RD-1〜RD-4", "jumps・時間・帯域", "Route E")
    md("""
**中心の問い**：同じ演算量でも、**アクセスの順序**と**データの配置**で性能はどれだけ変わるか。

- **Row-major**（C・NumPy の標準）：2 次元の行列を 1 次元に `flat[i·cols + j]` と並べる。行の方向に読むと**連続**、列の方向に読むと **cols おき（stride）**。
- キャッシュは**連続した数十バイト（キャッシュライン）**をまとめて読みます。連続したアクセスはキャッシュ・ハードウェアの先読み・SIMD・GPU の coalescing に有利、
  飛び飛び・ランダムなアクセスは不利です。この課題の **jumps**（直前のアクセスの番地 + 1 でない回数）は、不連続なアクセスの単純な目安です（キャッシュの真のミスの数ではない）。
- **gather**（`out[t] = values[indices[t]]`）：添字の配列による間接参照（疎行列・グラフで多い）。
- **AoS**（Array of Structures：`[{x, y, z, mass}, …]`）と **SoA**（Structure of Arrays：`{x: […], y: […], …}`）。1 つの属性だけをたくさん使う計算は SoA が連続で有利。
- **転置**：読みか書きのどちらかが必ず飛び飛びになります。**タイル化**すると、タイルの中のデータがキャッシュに収まり、両方の局所性がよくなります（GPU では Shared Memory を使う）。
- Pure Python の list は値への参照の配列なので、**メモリ配置の効果は NumPy（連続した配列）でよく見えます**。実験では NumPy の測定も行います。
""")
    task(2, "E2-D.1 axis_sums", "行の和と列の和（アクセスの順序）", '''
def axis_sums(flat, rows, cols, axis):
    """row-major で 1 次元に並べた rows × cols の行列 flat について、(sums, jumps) を返す。

    axis=1：行の和（長さ rows）。i（外側）・j（内側）の順に flat[i·cols + j] を読む。
    axis=0：列の和（長さ cols）。j（外側）・i（内側）の順に flat[i·cols + j] を読む。
    和は 0.0 から足す。jumps：2 回目以降の読み込みで、番地が直前の番地 + 1 でなかった回数。
    rows・cols が 1 未満、len(flat) != rows·cols、axis が 0・1 以外なら ValueError。
    """
    raise NotImplementedError("学生実装課題")
''', route="D")
    task(2, "E2-D.2 gather", "添字による間接参照", '''
def gather(values, indices):
    """out[t] = values[indices[t]] の list と、jumps（t ≥ 1 で indices[t] != indices[t−1] + 1 の回数）を (out, jumps) で返す。

    添字が負、または len(values) 以上なら IndexError（Python の負の添字の意味は使わない）。引数を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="D")
    task(2, "E2-D.3 aos_to_soa", "AoS から SoA へ", '''
def aos_to_soa(records, fields):
    """辞書のリスト records（AoS）を、fields の各属性 → その値のリスト（records の順）の辞書（SoA）にして返す。

    結果の辞書のキーは fields の順。records が空なら、各属性は空のリスト。records を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="D")
    task(2, "E2-D.4 tiled_transpose", "タイル化した転置", '''
def tiled_transpose(flat, rows, cols, tile):
    """row-major の rows × cols の行列 flat の転置（cols × rows、row-major）を、tile × tile のタイルごとに作り、(out, tiles) を返す。

    out[j·rows + i] = flat[i·cols + j]。i0（行）・j0（列）を 0 から tile ずつ進め、各 (i0, j0) を 1 タイルと数える（tiles）。
    タイルの中は i（外側）・j（内側）の順（範囲の終わりは行列の大きさで切る）。
    tile < 1、rows・cols が 1 未満、len(flat) != rows·cols なら ValueError。flat を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="D")
    md(CHECK + "（Route D）")
    code('''
if route("D"):
    F6 = [1, 2, 3, 4, 5, 6]
    check("axis_sums：行の和（連続、jumps 0）", axis_sums, (F6, 2, 3, 1), expected=([6.0, 15.0], 0))
    check("axis_sums：列の和（stride、jumps 5）", axis_sums, (F6, 2, 3, 0), expected=([5.0, 7.0, 9.0], 5))
    check_raises("axis_sums：長さが合わない", axis_sums, (F6, 2, 2, 0), ValueError)
    check_raises("axis_sums：axis が 2", axis_sums, (F6, 2, 3, 2), ValueError)
    check("gather", gather, ([10, 20, 30, 40], [0, 1, 3, 2]), expected=([10, 20, 40, 30], 2))
    check_raises("gather：負の添字は IndexError", gather, ([10, 20], [0, -1]), IndexError)
    check("aos_to_soa", aos_to_soa, ([{"x": 1, "y": 2, "z": 0}, {"x": 3, "y": 4, "z": 0}], ["x", "y"]), expected={"x": [1, 3], "y": [2, 4]})
    check("aos_to_soa：空", aos_to_soa, ([], ["x"]), expected={"x": []})
    check("tiled_transpose：2×3・tile 2（タイル 2）", tiled_transpose, (F6, 2, 3, 2), expected=([1, 4, 2, 5, 3, 6], 2))
    check("tiled_transpose：7×5・tile 3 は NumPy の転置と一致", lambda: tiled_transpose(list(range(35)), 7, 5, 3)[0]
          == np.arange(35).reshape(7, 5).T.ravel().tolist(), (), expected=True)
    check_raises("tiled_transpose：tile 0", tiled_transpose, (F6, 2, 3, 0), ValueError)
''')
    md(EXPERIMENT + """（Route D）　**RD-1**：行の和と列の和（Pure Python の axis_sums と NumPy の C-order・F-order の配列の sum）。
**RD-2**：gather のアクセスの順序（sequential・strided・random）で、NumPy の fancy indexing の時間と実効帯域（配列の大きさを L2・L3 のキャッシュより大きく）。
**RD-3**：AoS と SoA で、属性 x の総和の時間（Pure Python・NumPy の構造化配列と別々の配列）。**RD-4**：転置（タイルの大きさを変える。NumPy の `.T.copy()` も）。""")
    code('''
def exp_route_d():
    rows = []
    r_, c_ = (300, 300) if QUICK else (1_000, 1_000)
    flat = [float(i % 13) for i in range(r_ * c_)]
    for axis in (1, 0):
        t = perfbench.measure(lambda: axis_sums(flat, r_, c_, axis), repeats=REPEATS)["wall"]["median"]
        rows.append(RECORDER.add("RD1_axis", {"impl": "python axis_sums", "axis": axis, "shape": f"{r_}x{c_}", "time_s": t,
                                              "jumps": axis_sums(flat, r_, c_, axis)[1]}))
    n = 2_000 if QUICK else 4_000
    perfmemory.check_budget(2 * n * n * 8, f"{n}×{n} の配列（C・F）", MEM_LIMIT)
    C = perfdata.dense_np((n, n), 1)
    Fo = np.asfortranarray(C)
    for name, arr in (("C-order", C), ("F-order", Fo)):
        for axis in (1, 0):
            t = perfbench.measure(lambda: arr.sum(axis=axis), repeats=REPEATS)["wall"]["median"]
            rows.append(RECORDER.add("RD1_axis", {"impl": f"numpy {name}", "axis": axis, "shape": f"{n}x{n}", "time_s": t, "jumps": None}))
    del Fo
    print(perfbench.table(rows))
    g = []
    m = 4_000_000 if QUICK else 16_000_000
    perfmemory.check_budget(m * (8 + 8 + 8), f"gather m={m:,}", MEM_LIMIT)
    vals = perfdata.dense_np(m, 3)
    for pattern in ("sequential", "strided", "random"):
        if pattern == "random":
            idx = np.random.default_rng(SEED).permutation(m)
        elif pattern == "strided":
            s = 64
            idx = np.concatenate([np.arange(i, m, s) for i in range(s)])
        else:
            idx = np.arange(m)
        t = perfbench.measure(lambda: vals[idx], repeats=REPEATS)["wall"]["median"]
        g.append(RECORDER.add("RD2_gather", {"pattern": pattern, "m": m, "time_s": t, "GB_per_s": m * 24 / t / 1e9,
                                             "jumps_first_1000": gather(range(m), idx[:1000].tolist())[1]}))
    del idx, vals
    print()
    print(perfbench.table(g))
    soa_rows = []
    k = 50_000 if QUICK else 500_000
    aos = perfdata.records_aos(k, SEED)
    soa = aos_to_soa(aos, ["x", "y", "z", "mass"])
    t_aos = perfbench.measure(lambda: sum(rec["x"] for rec in aos), repeats=REPEATS)["wall"]["median"]
    t_soa = perfbench.measure(lambda: sum(soa["x"]), repeats=REPEATS)["wall"]["median"]
    st = np.zeros(k, dtype=[("x", "f8"), ("y", "f8"), ("z", "f8"), ("mass", "f8")])
    for f in ("x", "y", "z", "mass"):
        st[f] = soa[f]
    xs = np.asarray(soa["x"])
    t_st = perfbench.measure(lambda: st["x"].sum(), repeats=REPEATS)["wall"]["median"]
    t_xs = perfbench.measure(lambda: xs.sum(), repeats=REPEATS)["wall"]["median"]
    for impl, t in (("AoS dict list (python)", t_aos), ("SoA lists (python)", t_soa), ("AoS structured array (numpy, stride 32B)", t_st),
                    ("SoA array (numpy, contiguous)", t_xs)):
        soa_rows.append(RECORDER.add("RD3_aos_soa", {"n": k, "impl": impl, "time_s": t}))
    print()
    print(perfbench.table(soa_rows))
    tr = []
    rr, cc = (256, 256) if QUICK else (1_024, 1_024)
    flat = list(range(rr * cc))
    for tile in (1, 8, 32, rr):
        t = perfbench.measure(lambda: tiled_transpose(flat, rr, cc, tile), repeats=REPEATS)["wall"]["median"]
        tr.append(RECORDER.add("RD4_transpose", {"impl": "python tiled", "tile": tile, "shape": f"{rr}x{cc}", "time_s": t}))
    A = perfdata.dense_np((n, n), 4)
    t = perfbench.measure(lambda: A.T.copy(), repeats=REPEATS)["wall"]["median"]
    tr.append(RECORDER.add("RD4_transpose", {"impl": "numpy .T.copy()", "tile": None, "shape": f"{n}x{n}", "time_s": t}))
    print()
    print(perfbench.table(tr))
    perfviz.bars([r["pattern"] for r in g], [r["GB_per_s"] for r in g], "effective GB/s", "Route D: gather access pattern (numpy)")
    return rows, g, soa_rows, tr


RD = run_experiment("Route D", exp_route_d) if route("D") else None
''')
    md(THINK + "（Route D）　NumPy の C-order の配列で axis=0 と axis=1 の速さは違いましたか（NumPy の sum が内部で工夫していることにも注意）。"
       "random の gather の実効帯域は sequential の何分の 1 でしたか。Pure Python の結果と NumPy の結果で、データ配置の効果の大きさが違うのはなぜですか。")

    # ======================================================== Route E
    chapter("Route E　AI and Scientific Computing（発展・選択）", "発展（任意）。主要なルートにするには教員の承認が必要", "Stage 2",
            "ANN・SNN（イベント駆動）・N 体問題・量子状態の古典シミュレーションの計算の構造", "RE-1・RE-2", "状態の大きさ・演算の数・時間", "Route F")
    md("""
Route E は**発展**です。チームが選んだテーマに合わせて、次の例から使えるものを使います（**全部を扱う必要はありません**。どれかを選んだと仮定しません）。

| 例 | 計算の構造 | 時間 | 領域 | CPU/GPU |
| --- | --- | --- | --- | --- |
| ANN（全結合層） | 行列積（Route A） | O(バッチ × 入力 × 出力) | 重み O(入力 × 出力) | GPU に向く（密・規則的） |
| **SNN（スパイキングニューラルネットワーク）** | 膜電位の更新＋**スパイクが出たニューロンの結合だけ**を足す（イベント駆動） | O(N + 発火の数 × 結合の数) | 重み（CSR） | 発火がまばら・不規則（Route B に近い） |
| N 体問題（直接法） | 全部の組の力 | O(N²) | O(N) | データ並列（GPU に向く） |
| **量子状態の古典シミュレーション** | 状態ベクトル（2^n 個の複素数）への行列の適用 | 1 ゲート O(2^n) | **O(2^n)** | 状態ベクトルが大きく、**n が少し増えるとメモリが足りなくなる** |

- **量子計算そのものの性能の主張はしません**。ここで調べるのは「量子回路を古典の計算機でシミュレーションするときの、時間とメモリの増え方」です。
- SNN の課題はこの教材のための単純なモデル（Leaky Integrate-and-Fire）で、研究用の SNN のライブラリ・実装は使いません。
""")
    task(3, "E2-E.1 apply_single_qubit_gate", "状態ベクトルへの 1 量子ビットのゲート", '''
def apply_single_qubit_gate(state, gate, target, n_qubits):
    """長さ 2^n_qubits の状態ベクトル state に、2×2 の行列 gate（((g00, g01), (g10, g11))）を量子ビット target に適用し、(new_state, mults) を返す。

    量子ビットの番号は添字の 2 進数の桁（target = 0 が最下位のビット）。target のビットが 0 の各添字 i について、j = i にそのビットを立てた添字として、
    new[i] = g00·state[i] + g01·state[j]、new[j] = g10·state[i] + g11·state[j]（掛け算 4 回ずつ数える）。
    len(state) != 2^n_qubits、target が 0〜n_qubits−1 の外なら ValueError。state を変更しない（新しい list を返す）。
    """
    raise NotImplementedError("学生実装課題")
''', route="E")
    task(3, "E2-E.2 lif_event_step", "LIF ニューロンのイベント駆動の 1 ステップ", '''
def lif_event_step(v, spikes, indptr, indices, weights, threshold, decay):
    """LIF（Leaky Integrate-and-Fire）のニューロンの膜電位を 1 ステップ進め、(new_v, fired, synaptic_ops) を返す。

    1. 減衰：new_v[i] = v[i] · decay（全ニューロン）。
    2. 前のステップで発火したニューロン s（spikes の順）ごとに、結合（CSR：k = indptr[s]〜indptr[s+1]−1）の先 indices[k] に weights[k] を足す
       （足すたびに synaptic_ops を 1 増やす。**発火したニューロンの結合だけを処理する＝イベント駆動**）。
    3. new_v[i] ≥ threshold のニューロンを発火とし（番号の昇順のリスト fired）、その膜電位を 0.0 に戻す。
    v を変更しない。
    """
    raise NotImplementedError("学生実装課題")
''', route="E")
    md(CHECK + "（Route E）")
    code('''
if route("E"):
    H = ((1 / math.sqrt(2), 1 / math.sqrt(2)), (1 / math.sqrt(2), -1 / math.sqrt(2)))
    S2 = 1 / math.sqrt(2)
    check("apply_single_qubit_gate：|00⟩ の量子ビット 0 に H", apply_single_qubit_gate, ([1, 0, 0, 0], H, 0, 2),
          predicate=lambda r: perfcheck.close(r[0], [S2, S2, 0, 0]) and r[1] == 8)
    check("apply_single_qubit_gate：量子ビット 1 に H", apply_single_qubit_gate, ([1, 0, 0, 0], H, 1, 2),
          predicate=lambda r: perfcheck.close(r[0], [S2, 0, S2, 0]))
    check("apply_single_qubit_gate：X を 2 回で元に戻る（3 量子ビット）", lambda: apply_single_qubit_gate(
        apply_single_qubit_gate([0, 1, 0, 0, 0, 0, 0, 0], ((0, 1), (1, 0)), 2, 3)[0], ((0, 1), (1, 0)), 2, 3)[0], (),
          expected=[0, 1, 0, 0, 0, 0, 0, 0])
    check_raises("apply_single_qubit_gate：長さが違う", apply_single_qubit_gate, ([1, 0, 0], H, 0, 2), ValueError)
    check("lif_event_step：減衰・結合・発火・リセット", lif_event_step, ([0.5, 0.2, 0.9], [0], [0, 2, 2, 2], [1, 2], [0.5, 0.8], 1.0, 0.5),
          predicate=lambda r: perfcheck.close(r[0], [0.25, 0.6, 0.0]) and r[1] == [2] and r[2] == 2)
    check("lif_event_step：発火なし", lif_event_step, ([0.4], [], [0, 0], [], [], 1.0, 0.5), expected=([0.2], [], 0))
''')
    md(EXPERIMENT + """（Route E）　**RE-1**：量子ビットの数 n を変えた状態ベクトルのメモリ（complex128 で 16·2^n バイト：**作る前に見積もる**）と、1 ゲートの時間（Pure Python・NumPy）。
**RE-2**：LIF のネットワークで、発火率を変えたときの synaptic_ops（イベント駆動）と、全結合を毎回計算する密な方法の演算の数・時間。""")
    code('''
def exp_route_e():
    rows = []
    for nq in (4, 8, 12, 16, 20, 24, 30, 40):
        need = 16 * 2 ** nq
        row = {"n_qubits": nq, "state_bytes": need, "state_human": perfmemory.human(need)}
        try:
            perfmemory.check_budget(need * 3, f"{nq} 量子ビットの状態ベクトル", MEM_LIMIT)
        except perfmemory.MemoryBudgetExceeded:
            row["note"] = "上限を超えるので作らない（見積もりだけ）"
            rows.append(RECORDER.add("RE1_qubits", row, kind="model"))
            continue
        H = ((1 / math.sqrt(2), 1 / math.sqrt(2)), (1 / math.sqrt(2), -1 / math.sqrt(2)))
        st = [0j] * 2 ** nq
        st[0] = 1 + 0j
        if nq <= 16:
            row["python_gate_s"] = perfbench.measure(lambda: apply_single_qubit_gate(st, H, nq - 1, nq), repeats=REPEATS)["wall"]["median"]
        psi = np.zeros(2 ** nq, dtype=np.complex128)
        psi[0] = 1
        G = np.asarray(H, dtype=np.complex128)

        def numpy_gate(psi=psi, nq=nq):
            t = psi.reshape(2, 2 ** (nq - 1))            # 最上位のビット（target = nq−1）を先頭の軸に
            return (G @ t).reshape(-1)
        row["numpy_gate_s"] = perfbench.measure(numpy_gate, repeats=REPEATS)["wall"]["median"]
        rows.append(RECORDER.add("RE1_qubits", row))
    print(perfbench.table(rows))
    snn = []
    n = 2_000 if QUICK else 20_000
    fan = 50
    r = random.Random(SEED)
    indptr = [i * fan for i in range(n + 1)]
    indices = [r.randrange(n) for _ in range(n * fan)]
    weights = [r.uniform(0.0, 0.1) for _ in range(n * fan)]
    v = [r.uniform(0, 0.5) for _ in range(n)]
    for rate in (0.001, 0.01, 0.1):
        spikes = sorted(r.sample(range(n), max(1, int(rate * n))))
        res = lif_event_step(v, spikes, indptr, indices, weights, 1.0, 0.9)
        t = perfbench.measure(lambda: lif_event_step(v, spikes, indptr, indices, weights, 1.0, 0.9), repeats=REPEATS)["wall"]["median"]
        snn.append(RECORDER.add("RE2_snn", {"neurons": n, "fan_out": fan, "spike_rate": rate, "spikes": len(spikes), "synaptic_ops": res[2],
                                            "dense_ops_all_pairs": n * n, "event_s": t}))
    print()
    print(perfbench.table(snn))
    return rows, snn


RE = run_experiment("Route E", exp_route_e) if route("E") else None
''')
    md(THINK + "（Route E）　量子ビットが 1 つ増えると、状態ベクトルのメモリと 1 ゲートの時間は何倍になりますか。この Notebook の安全上限では何量子ビットまで作れましたか。"
       "SNN のイベント駆動は、発火率が低いとき密な方法に比べて演算がどれだけ少ないですか。GPU にとって、イベント駆動の計算の不利な点は何ですか。")

    # ======================================================== Route F
    chapter("Route F　Heterogeneous Computing（発展・理論）", "発展（読む・調べる）。課題なし", "Stage 2",
            "TPU・NPU・FPGA・ニューロモルフィック、どの計算をどの装置に割り当てるか", "なし（調査）", "—", "Stage 4")
    md("""
| 装置 | 得意な計算 | 特徴 | この Starter での扱い |
| --- | --- | --- | --- |
| CPU | 分岐・不規則・逐次依存・小さな処理 | 少数の強力なコア、大きなキャッシュ | 実測 |
| GPU | 規則的なデータ並列（行列積・畳み込み・要素ごと） | 多数のスレッド（SIMT）、高い帯域、転送の固定コスト | 実測（使える場合） |
| **TPU** | 大きな行列積（深層学習） | Systolic Array（行列積の専用の回路）、低い精度（bfloat16 など） | **理論・公開の資料**（実測はしない。Colab の TPU は使い方が違う） |
| NPU | 推論（小さな電力） | スマートフォン・PC の AI 用の回路 | 理論 |
| FPGA | 決まった処理の専用の回路（パイプライン） | 回路を書きかえられる | 理論 |
| ニューロモルフィック | SNN（イベント駆動） | スパイクで通信、非同期 | 理論（Route E の SNN と関連） |

- **E2 の正式なトピック名は TPU を含みますが、この Starter では TPU の実測を求めません**（Colab の TPU のランタイムは割り当て・使い方・ライブラリが異なり、
  Run All の標準の環境にできないため）。Route F を選んだ場合は、**公開の資料（出典を書く）による理論の比較**と、Stage 2 の Roofline のモデルで分析します。
- 「どの計算を、どの装置に割り当てるか」を、計算の性質（Layer 2）と装置の特徴（Layer 3）の組み合わせとして、表にまとめてください。
""")

    # ======================================================== Stage 4
    stage("Stage 4　統合評価（時間・空間・実測・ハードウェアとの適合）", """
Stage 1〜3 の結果を、**時間計算量と領域計算量を同じ重さで**まとめます。理論（Big-O・演算の数・Work・Span・Intensity）・実測（時間・メモリ）・
ハードウェアとの適合（どの装置で速いか、その理由）を 1 つの表に並べ、Pareto の評価で「すべての指標で負けているもの」を見つけます。
最後に unittest を実行し、結果を保存します。
""")
    chapter("実験 C8　Scaling・時間と空間・Pareto（RQ13〜RQ15）", "全員", "Stage 1・2",
            "べき乗の当てはめ、時間と領域の表、Pareto front", "C8", "p・R²・ピーク・Pareto", "第4.2章")
    md(EXPERIMENT + """　(1) 実験 C4 の比較回数・時間から、ソートごとにべき乗の指数 p を当てはめ、理論の Big-O と比べます。(2) ソート・探索・グラフの表現について、
時間（実測）と領域（理論・測定）を 1 つの表にします。(3) ソートの (時間, ピークのメモリ) で **Pareto front**（ほかに両方で勝つものがない組）を求めます。
**Pareto front に入らないアルゴリズムは「悪い」わけではなく、この 2 つの指標と、この入力では選ぶ理由がない**という意味です（安定性など、ほかの指標もある）。""")
    code('''
def exp_c8():
    rows = []
    if C4:
        sorts_rows, mem_rows = C4
        for name in SORTS:
            sel = [r for r in sorts_rows if r["sort"] == name and r["input"] == "random"]
            fc = perfmodels.fit_power_law([r["n"] for r in sel], [r["comparisons"] for r in sel])
            ft = perfmodels.fit_power_law([r["n"] for r in sel], [r["time_s"] for r in sel])
            peak = next((m["traced_peak_bytes"] for m in mem_rows if m["sort"] == name), None)
            last = sel[-1] if sel else {}
            theory = perfmodels.COMPLEXITY[f"{name}_sort"]
            rows.append(RECORDER.add("C8_scaling", {"algorithm": f"{name}_sort", "theory_avg": theory[1], "theory_aux": theory[3],
                                                    "p_comparisons": round(fc[1], 2) if fc else None, "p_time": round(ft[1], 2) if ft else None,
                                                    "R2_time": round(ft[2], 3) if ft else None, "time_at_max_n_s": last.get("time_s"),
                                                    "traced_peak_bytes": peak, "stable": theory[4]}))
        print(perfbench.table(rows))
        front = perfmodels.pareto_front(rows, ["time_at_max_n_s", "traced_peak_bytes"])
        print("\\nPareto front（時間・ピークのメモリ。両方とも小さいほどよい）:", [r["algorithm"] for r in front])
        perfviz.scatter(rows, "time_at_max_n_s", "traced_peak_bytes", "C8: time vs peak memory (sorts)", front=front, label_key="algorithm")
    else:
        print("[スキップ] C8 のソートの部分：実験 C4 が実行されていません。")
    space = []
    if C3:
        for r in C3[0]:
            space.append({"structure": f"graph {r['shape']}", "time_metric": f"bfs {perfbench.fmt_seconds(r['bfs_s'])}",
                          "space_list": r["adj_list_entries"], "space_matrix": r["matrix_cells"],
                          "ratio_matrix_to_list": round(r["matrix_cells"] / max(r["adj_list_entries"], 1), 1)})
        print()
        print(perfbench.table(space))
    return rows, space


C8 = run_experiment("C8", exp_c8)
''')
    md(THINK + "　当てはめた p は理論（O(N²)・O(N log N)）と合いましたか。合わない場合、測った N の範囲・定数の項・キャッシュのどれが原因と考えられますか。"
       "Pareto front に入ったソートはどれですか。安定性も必要な場合、選ぶソートは変わりますか。")
    chapter("第4.2章　統合の表（チームで記入）", "全員", "Stage 1〜3", "理論・実測・ハードウェアの適合を 1 つの表に", "—", "—", "第4.5章")
    md(WRITE + """

| 計算（課題・実験） | 入力サイズの定義 | 時間計算量（Work） | Span | 領域計算量（補助） | 実測の時間（環境） | 実測のメモリ | Intensity | CPU と GPU のどちらに向くか・理由 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 例：binary_search（Batch） | N・Q | O(Q log N) | O(log N) | O(1)（＋出力 O(Q)） | | | 低い | |
| | | | | | | | | |
| | | | | | | | | |

- 実測値・理論値・仮想の値・公開の値のどれかを、各欄に書く（例：「実測：Colab T4」「理論」「仮想」）。
- **時間だけでなく、領域（メモリ）の比較も同じくらいくわしく**書く。
""")
    chapter("第4.5章　unittest と進み具合の確認", "全員", "なし", "今のカーネルの関数でテストする", "—", "—", "結果の保存")
    md("""
**Notebook の動作確認に加えて、unittest の成功が必要です。**
- このセルは **今のカーネルの関数・クラス**でテストします（Colab のように、保存しても手元の .ipynb が更新されない環境でも使える）。
- 自分の PC では、Notebook を保存してから、Starter のフォルダで `python -m unittest discover -s tests` も実行できます（**保存された Notebook** のコードでテスト）。
- 未実装の課題・選んでいないルートのテストはスキップされます。**最終の提出では**、環境変数 `E2_FINAL_ROUTES`（例：`A`）を設定すると、
  必須の課題（Stage 1・2 と選んだルート）が未実装のときに**失敗**になります（TASKS.md）。
""")
    code('''
perfcheck.progress(globals(), SELECTED_ROUTES)
print()
TEST_RESULT = perfcheck.run_tests(globals())
print()
summary()
''')
    md(TEACHER + "　**結果の保存**：results/<run_id>/ に benchmark_results.csv・memory_results.csv・environment.json・experiment_config.json を書きます"
       "（集計値だけ。大きな生のデータ・個人の情報は保存しません）。**Colab では、このフォルダをダウンロードして**、チームのリポジトリに反映してください。")
    code('''
if SAVE_RESULTS:
    written = RECORDER.save(ENV, {"quick": QUICK, "run_large": RUN_LARGE, "routes": sorted(SELECTED_ROUTES), "seed": SEED, "repeats": REPEATS,
                                  "data": perfdata.describe()})
    print("保存しました:", RECORDER.folder.as_posix(), "→", ", ".join(p.name for p in written))
else:
    print("[スキップ] SAVE_RESULTS = False なので保存しません。")
''')

    # ======================================================== Stage 5
    stage("Stage 5　独自研究（全員必須）", """
Stage 1〜4 の結果から、チームで**自分たちの問い**を立て、仮説・実験の計画・比較・結果・考察を行います。Starter の課題をそのまま大きくするだけでなく、
**条件（入力の大きさ・データ構造・依存関係・メモリ・装置）による性能の違いを説明する**研究にしてください。
""")
    md(WRITE + """

### 1. 研究の問い（Research Question）
- 問い：
- この問いが Layer 1〜4（アルゴリズム・計算の性質・アーキテクチャ・実測）のどれとどれの関係を調べるか：

### 2. 仮説と、その理由（理論による予想：Big-O・Work・Span・Intensity・メモリの見積もり）
-

### 3. 実験の計画
| 項目 | 内容 |
| --- | --- |
| 比べるもの（独立変数） | |
| 測るもの（従属変数：時間・メモリ・演算の数など） | |
| そろえる条件（dtype・seed・入力・環境） | |
| 入力の大きさと、メモリの見積もり | |
| 試行の回数・統計（中央値・IQR） | |
| 環境（Colab の CPU・GPU の種類、ローカル） | |
| GPU が使えない場合の代わりの計画 | |

### 4. 結果（表・図。実測値・理論値・仮想の値・公開の値を区別する）
-

### 5. 考察（仮説は支持されたか。そうでなければ、なぜか。限界・測定の誤差・公平でない点）
-

### 6. 再現性（ほかの人が同じ実験をするための情報：run_id・環境・コードの場所・seed・手順）
-

### 7. AI の利用の記録（AI_LEARNING_GUIDE.md の規則にしたがう）
-
""")
    md(TEACHER + "　独自研究の実験のひな形（自由に書きかえてよい。大きな入力は `perfmemory.check_budget` で見積もってから）。")
    code('''
def my_experiment():
    rows = []
    # 例：for n in (1_000, 10_000):
    #         perfmemory.check_budget(n * 8 * 3, f"my n={n}", MEM_LIMIT)
    #         t = perfbench.measure(lambda: ..., repeats=REPEATS)["wall"]["median"]
    #         rows.append(RECORDER.add("S5_my", {"n": n, "time_s": t}))
    print("（独自研究の実験をここに書く）")
    return rows


S5 = run_experiment("Stage 5（ひな形）", my_experiment)
''')

    # ======================================================== Appendix
    stage("Appendix　GCP（Google Cloud）：学科の許可制による発展的な実験環境（任意）", """
**GCP は必修ではありません。この授業の必修の性能評価は Google Colab で行います。**GCP は、学科の許可制で利用を認められた学生が、
担当教員の許可の範囲内で、計算資源の構成を変えた発展的な性能評価をするための環境です。個人の有料契約・クレジットカードの登録は求めません。
""")
    md("""
### 3 つの実行環境の位置づけ
| Level | 環境 | 主な用途 | 対象 |
| --- | --- | --- | --- |
| 1 | 自分の PC | 実装・デバッグ・Git の管理・基本アルゴリズム・unittest | 全員 |
| 2 | Google Colab | **標準の計算性能評価**（CPU/GPU の比較・時間計算量・領域計算量・実測） | 全員（必修の評価はここ） |
| 3 | GCP | 計算資源の構成を変えた発展的な実験 | 学科の許可を得た学生だけ（任意） |

### Colab と GCP の違い
| | Google Colab（この授業の標準） | GCP（Compute Engine など） |
| --- | --- | --- |
| 料金 | 無料の範囲で使える（制限あり） | **使った分だけ課金**（GPU は高い）。止め忘れると課金が続く |
| GPU | 割り当ては保証されない・種類も変わる | 種類・数を選べる（地域の在庫・割り当て（quota）による） |
| 環境 | セッションごとに消える | VM・ディスクが残る（残っている間は課金されることがある） |
| 再現性 | 版・ハードウェアが変わりうる | 同じ構成を作り直せる（イメージ） |

### GCP を使う場合の手順（学科の許可を得た場合だけ）
1. 学科の担当教員に、利用できるかどうかと申請の方法を確認する。
2. 許可されたアカウントとプロジェクトだけを使う。
3. 使える CPU・GPU・RAM・ストレージ・quota を確認する。
4. 許可された範囲の中で計算環境（VM の構成）を選ぶ。
5. チームのコードを Git から取得する（データは合成データ。大きなデータセットを置かない）。
6. 小さな入力で動作を確かめてから、計画した大きさで計算実験をする。
7. 実験の条件・結果・利用時間を記録する（`perfenv.environment_info()`、`nvidia-smi` の出力、VM の構成）。
8. 学科の運用ルールに従い、終わったら資源（VM など）を停止または削除する。
9. 課金の対象になる不要な資源が残っていないことを確認する。

**共有の資源や他の人の資源を、無断で停止・削除しないでください。**鍵・認証情報・プロジェクト名・インスタンス名・外部 IP アドレスを Notebook・Git・報告に書かないでください。

### 料金と資源の管理についての注意
- **Budget alert（予算のアラート）は、予算に対する費用を知らせる通知の機能です。アラートだけでは課金は自動で止まりません。**
- **Quota（割り当て）は、特定の資源（例：GPU の数・vCPU の数）の利用量の上限で、課金の総額の上限ではありません。**
- 自動で止めるには、別の設定や仕組みが必要です（この教材では扱いません。学科の運用ルールに従ってください）。
- 利用時間の管理、VM の停止、不要な資源の確認は、**利用する学生自身が行います**。
- インスタンスグループで作った VM は、VM だけを停止・削除しても、グループの設定によって作り直されることがあります。
- VM を停止しても、ディスク・スナップショット・静的 IP アドレスなどは残り、料金がかかることがあります。
- 学科には GCP の利用状況を確認する仕組み（AI エージェントによる監視と教員への報告）がありますが、**自分の資源の管理の代わりにはなりません**。
- 使える GPU・quota・費用の上限・申請の方法は、担当教員に確認してください（この教材には書いていません）。

### GCP による発展的な研究の例（任意）
- vCPU の数と並列処理の性能（Amdahl の法則の予想と比べる）
- RAM の容量と、処理できるデータの大きさ（領域計算量の実測）
- GPU のアーキテクチャ・VRAM の容量と性能
- メモリ帯域とメモリアクセスの規則性（Route D）
- CPU と GPU の間のデータ転送（実験 C10）
- 計算性能と経済的なコストの関係（例：1 回の実験あたりの費用）。実際の料金が分からない場合は、**仮想の料金**で概算してよい（値の種類に「仮想」と書く）。

**時間計算量と領域計算量が、引き続き E2 の中心の評価軸です。**経済的なコストは、GCP を使う場合の発展的な評価軸です。

**注意**：料金・GPU の種類・画面の名前・無料枠は変わります。**このテキストの情報は将来も正しいとは限りません**。必ずその時点の公式の資料を確認してください。
""")
    md("""
---
## おわりに
この Notebook の課題・実験は、**「どの計算機・どのアルゴリズムが一番速いか」を決めるためのものではありません**。
データ構造・アルゴリズム・計算の性質・ハードウェアの組み合わせによって、**時間とメモリの使い方がどう変わるか**を、
自分で実装し、理論で予想し、測って説明する力をつけるためのものです。結果（results/）と Notebook・まとめを、チームのリポジトリに反映してください。
""")
