"""Notebook の Stage 2（選択研究ルート A〜D：課題・動作確認・実験）。build_notebook.py から呼ぶ（教員用、配布しない）。
**完成解答を書かない**（TODO は日本語の手順だけ）"""

from nb_stage0_1 import experiment, think


def build(b):
    md, code, task, hints, stage = b.md, b.code, b.task, b.hints, b.stage
    TEACHER, CHECK = b.TEACHER, b.CHECK

    stage("Stage 2：選択研究ルート A〜D", """
チームで選んだ**1 つのルート**の課題（4〜5 個）と実験を行います。各ルートの課題・実験のセルは `route("X")` で囲まれていて、
`SELECTED_ROUTES` にないルートは [スキップ] になります。共通 Core（Stage 1）の関数を使うので、先に Stage 1 を終えてください。
""")

    # ==================================================================
    # Route A
    # ==================================================================
    md("""
# Route A：Manifesto 型スパイク計算 — 時間符号・anchor pair・LUT
### Manifesto-style Spiking Computation — Temporal Coding, Anchor Pairs and Look-up Tables

**研究目的**：スパイクのタイミングを使うと、発火回数では区別できない情報を、比較と LUT でどう表し・どう区別できるか。その表現能力・記憶量・ノイズへの強さを調べる。

| 課題 | 内容 | データ構造・アルゴリズム |
| --- | --- | --- |
| `multi_lut_transform` | 複数の LUT の選んだ行の和（原典 式 (2)(3)） | 表のリスト・ベクトルの加算 |
| `quantize_latency` | 潜時を M 個の時間の bin に量子化（原典 Fig. 15・VIII-C） | 量子化・境界の扱い |
| `quantized_lut_index` | anchor ニューロンの bin 番号から M 進数の番号 | M 進数・位取り |
| `estimate_lut_storage` | LUT の行数・値の数・バイト数（作らずに計算） | 指数関数的な増加・領域計算量 |
| `index_change_rate` | 時間ノイズで選ぶ行・出力が変わる割合 | 頑健性の評価 |

### 原典との対応（Route A）

| 原典 | この教材 | 単純化・違い |
| --- | --- | --- |
| 式 (2)(3)：$y = \\sum_{i=1}^{n_t} S_i^x$、表ごとに別の anchor pair | `multi_lut_transform` | 表の値は固定の乱数（学習しない）。表の数 2〜4・比較 2〜4 から始める |
| VIII-B：容量 $m^n$、Fig. 15 | 実験 C4・A1 | 小さな n だけ列挙し、大きな n は計算だけ |
| VIII-C：量子化した bin 番号を m 進数で連結：$j = \\sum_r m^{r-1}(\\mathrm{bin}(x_{a_r}) - 1)$ | `quantize_latency`・`quantized_lut_index` | **bin 番号は 0〜M−1、1 つ目の anchor を最上位の桁**（2 進の約束と同じにした）。原典は bin 番号 1〜m、1 つ目の anchor が最下位の桁。どちらでも表の行の並び方が違うだけ |
| VIII-C：同じ順序でも間隔が違えば生物では別の polychronous パターン、ジッターで順序が反転すると別のパターンとして検出される | 実験 A3 | **順序の符号は生物の polychronous パターンそのものではない** |
| VI：LSH（近い入力は同じ番号になりやすい） | 実験 A3 | 概念の紹介のみ |

**組合せの数の区別**（C4 も参照）：
- 理想的な発火順序の数 **N!**（各ニューロンが 1 回、同時発火なし、すべての順序を区別できる場合）
- 量子化した潜時の割り当ての数 **M^N**（各ニューロンが M 個の bin のどれか 1 つで発火）
- 1 つの表の行の数 **2^C**（C 個の 2 値比較）。ただし**すべての行に到達できるとは限らない**（例：$x_0 > x_1$、$x_1 > x_2$、$x_2 > x_0$ は同時に成り立たない）
- 実際に使える表現の数は、ノイズ・時間分解能・入力の分布・表の作り方で決まる。**理論上のパターン数＝覚えられる数・分類できるクラスの数ではない。**
- ANN の「ほぼ直交するベクトルの数」と SNN の「発火順序の数」は、**区別の条件が違う**指標です。N! が大きいことだけで、SNN 一般の表現能力が ANN 一般より高いとは言えません。
""")
    task(2, "E3-A-1 multi_lut_transform", "複数の表・各表に固有の anchor pair・ベクトルの加算", '''
def multi_lut_transform(x, luts):
    """複数の LUT による変換：y = Σ_i latency_transform(x, luts[i]["anchors"], luts[i]["table"])（要素ごとの和）

    luts : 辞書 {"anchors": [(a, b), …], "table": 2^C 行のリスト} のリスト。表ごとに anchor pair が違ってよい
    luts が空、または表の出力の長さ（列の数 D）がそろっていなければ ValueError。引数は書きかえない。
    """
    # TODO 1：表が 1 つ以上あり、すべての表の列の数が同じことを確かめる
    # TODO 2：各表で（その表の anchor pair を使って）行を選ぶ
    # TODO 3：選んだ行を要素ごとに足して返す（平均ではなく和）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "1 つの表の計算は Stage 1B の `latency_transform` でできます。それを表の数だけくり返して足します。",
        "和を入れる新しいリストを 0 で作ってから、各表の行を要素ごとに足します。選んだ行のリストに直接足すと、表が壊れることがあります。",
        "x=[0, 1, 2]、表 1：anchor [(0,1)]、表 2：anchor [(2,1)] で、表 2 では 2 > 1 なので 1 行目が選ばれます。2 つの表に同じ anchor を使ってしまう誤りに注意。",
    )
    md(CHECK)
    code('''
if route("A"):
    LUT1 = {"anchors": [(0, 1)], "table": [[1.0, 0.0], [0.0, 1.0]]}
    LUT2 = {"anchors": [(2, 1)], "table": [[0.5, 0.5], [2.0, 3.0]]}
    check("multi_lut_transform：2 つの表（表ごとに別の anchor）", multi_lut_transform, ([0.0, 1.0, 2.0], [LUT1, LUT2]), [3.0, 3.0])
    check("multi_lut_transform：表 1 つなら latency_transform と同じ", multi_lut_transform, ([0.0, 1.0, 2.0], [LUT2]), [2.0, 3.0])
    check_raises("multi_lut_transform：表がない", multi_lut_transform, ([0.0, 1.0], []))
    check_raises("multi_lut_transform：列の数がそろっていない", multi_lut_transform,
                 ([0.0, 1.0, 2.0], [LUT1, {"anchors": [(2, 1)], "table": [[0.0], [1.0]]}]))
''')
    task(2, "E3-A-2 quantize_latency", "量子化・区間の境界・時間の窓", '''
def quantize_latency(t, m, t_min, t_max):
    """潜時 t を、区間 [t_min, t_max] を M 等分した bin の番号（0〜m−1）にする

    bin k は [t_min + k·w, t_min + (k+1)·w)（左端を含み右端を含まない。w = (t_max − t_min) / m）。ただし t == t_max は最後の bin（m−1）。
    m が 1 以上の整数でない、t_min >= t_max、t が NaN、t が区間の外（時間の窓の外）なら ValueError。
    """
    # TODO 1：引数を確かめる（m・区間・NaN・窓の外）
    # TODO 2：t が区間の左端からどれだけ離れているかを、bin の幅で割って整数にする
    # TODO 3：右端ちょうどの場合を最後の bin にする
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "例：区間 [0, 8] を 4 等分すると bin の幅は 2。t=0〜1.99… は bin 0、t=2 は bin 1（境界は上の bin）、t=8 は bin 3。",
        "`(t − t_min) / w` の小数点以下を切り捨てると bin の番号になります（`math.floor`）。負の潜時でも、区間の左端からの距離で考えれば同じです。",
        "区間 [−4, 4] を 4 等分：t=−4 → 0、t=−0.5 → 1、t=0 → 2。窓の外（t=8.1 など）を黙って端の bin に入れないこと。",
    )
    md(CHECK)
    code('''
if route("A"):
    for t, want in ((0.0, 0), (1.99, 0), (2.0, 1), (7.9, 3), (8.0, 3)):
        check(f"quantize_latency：[0, 8] を 4 等分、t={t}", quantize_latency, (t, 4, 0.0, 8.0), want)
    for t, want in ((-4.0, 0), (-0.5, 1), (0.0, 2)):
        check(f"quantize_latency：負の潜時を含む [−4, 4]、t={t}", quantize_latency, (t, 4, -4.0, 4.0), want)
    check_raises("quantize_latency：窓の外", quantize_latency, (8.1, 4, 0.0, 8.0))
    check_raises("quantize_latency：m が 0", quantize_latency, (1.0, 0, 0.0, 8.0))
''')
    task(2, "E3-A-3 quantized_lut_index", "M 進数・桁の重み・桁の順序", '''
def quantized_lut_index(x, anchor_neurons, m, t_min, t_max):
    """anchor ニューロンの潜時を quantize_latency で bin 番号にし、**1 つ目の anchor を最上位の桁**とする M 進数の番号にする

    例：bin 番号が [0, 3, 1]、M=4 なら 0·16 + 3·4 + 1 = 13。anchor_neurons が空なら 0。
    ニューロンの番号が範囲外（負の数を含む）なら ValueError（ほかのエラーは quantize_latency のとおり）。引数は書きかえない。
    """
    # TODO 1：番号の範囲を確かめる
    # TODO 2：anchor の順に bin 番号を求め、M 進数として位取りで組み立てる（bits_to_index と同じ考え方）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "2 進数の `bits_to_index` と同じ考え方です。違いは「2 倍」が「M 倍」になり、各桁が 0〜M−1 になることだけ。",
        "M=2 にすると、2 値の比較の番号と同じ形になります。桁の順序（どの anchor が最上位か）を逆にすると、違う番号になります。",
        "x=[0.5, 7, 3]、anchor [0, 1, 2]、M=4、区間 [0, 8] → bin [0, 3, 1] → 13。anchor を [2, 1, 0] にすると 28。",
    )
    md(CHECK)
    code('''
if route("A"):
    check("quantized_lut_index：M=4 の例（13）", quantized_lut_index, ([0.5, 7.0, 3.0], [0, 1, 2], 4, 0.0, 8.0), 13)
    check("quantized_lut_index：anchor の順序を逆にする（28）", quantized_lut_index, ([0.5, 7.0, 3.0], [2, 1, 0], 4, 0.0, 8.0), 28)
    check("quantized_lut_index：M=2（2 進数と同じ形）", quantized_lut_index, ([0.5, 7.0, 3.0], [0, 1, 2], 2, 0.0, 8.0), 2)
    check("quantized_lut_index：anchor なし", quantized_lut_index, ([0.5], [], 4, 0.0, 8.0), 0)
    check_raises("quantized_lut_index：範囲外の番号", quantized_lut_index, ([0.5, 7.0], [2], 4, 0.0, 8.0))
''')
    task(2, "E3-A-4 estimate_lut_storage", "指数関数的な増加・領域計算量（表を作らずに見積もる）", '''
def estimate_lut_storage(n_tables, n_comparisons, out_dim, base=2, bytes_per_value=8):
    """L 個の表（各 base**C 行 × D 列）の大きさを、表を作らずに計算する。戻り値は辞書：

    {"rows_per_table": base**C, "values": L·base**C·D, "bytes": values·bytes_per_value, "anchor_entries": L·C}
    （base=2 は 2 値の比較、base=M は M 個の bin の量子化）。
    n_tables・n_comparisons・out_dim が 0 以上の整数でない、base が 2 未満、bytes_per_value が 1 未満なら ValueError。
    """
    # TODO 1：引数を確かめる
    # TODO 2：式のとおりに計算して辞書で返す（大きな C でも、表を作らないので一瞬で終わる）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "1 つの表の行の数は 2^C（比較が C 個）。値の数は「表の数 × 行の数 × 列の数」です。",
        "行の数を C（比較の数）と書きまちがえると、指数関数的な増加が見えなくなります。",
        "L=3、C=3、D=10 なら行 8、値 240、8 バイトずつで 1920 バイト、anchor 9 組。C=40 でも計算できる（表を作らない）ことを確かめましょう。",
    )
    md(CHECK)
    code('''
if route("A"):
    check("estimate_lut_storage：Fig. 6 の形（L=3、C=3、D=10）", estimate_lut_storage, (3, 3, 10),
          {"rows_per_table": 8, "values": 240, "bytes": 1920, "anchor_entries": 9})
    check("estimate_lut_storage：M=4 の量子化、4 バイトの値", estimate_lut_storage, (2, 2, 5, 4, 4),
          {"rows_per_table": 16, "values": 160, "bytes": 640, "anchor_entries": 4})
    check("estimate_lut_storage：C=40（作らずに計算）", estimate_lut_storage, (1, 40, 1),
          predicate=lambda r: r["rows_per_table"] == 2 ** 40 and r["bytes"] == 8 * 2 ** 40)
    check_raises("estimate_lut_storage：負の表の数", estimate_lut_storage, (-1, 3, 10))
''')
    task(2, "E3-A-5 index_change_rate", "頑健性の評価・割合の集計", '''
def index_change_rate(x, noisy_inputs, luts):
    """元の潜時ベクトル x と、ノイズを加えた入力のリスト noisy_inputs を比べる。戻り値は辞書：

    {"index_changed": 1 つ以上の表で選ぶ行が変わった入力の割合,
     "output_changed": multi_lut_transform の出力（どれか 1 つの要素）が変わった入力の割合,
     "per_table": [表 i で選ぶ行が変わった入力の割合, …]}
    行の番号は compare_anchor_pairs と bits_to_index で求める。noisy_inputs が空なら ValueError。引数は書きかえない。
    """
    # TODO 1：元の入力で、各表の行の番号と出力を求める
    # TODO 2：ノイズを加えた各入力で同じものを求め、変わったかを数える
    # TODO 3：入力の数で割って割合にする
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "比べるものは 3 種類：表ごとの行の番号、どれかの表の番号が変わったか、最終的な出力ベクトルが変わったか。",
        "まず元の x について「表ごとの番号のリスト」と「出力」を 1 回だけ計算しておき、ノイズのある入力ごとに比べます。",
        "番号が変わっても、たまたま同じ値の行なら出力は変わりません。だから index_changed と output_changed は同じとは限りません。",
    )
    md(CHECK)
    code('''
if route("A"):
    NOISY = [[0.0, 1.0, 2.0], [1.5, 1.0, 2.0], [0.0, 2.5, 2.0], [0.1, 1.1, 2.1]]
    check("index_change_rate：4 つの入力のうち 2 つで行が変わる", index_change_rate, ([0.0, 1.0, 2.0], NOISY, [LUT1, LUT2]),
          predicate=lambda r: snncheck.close([r["index_changed"], r["output_changed"]], [0.5, 0.5])
          and snncheck.close(r["per_table"], [0.25, 0.25]))
    check_raises("index_change_rate：ノイズのある入力がない", index_change_rate, ([0.0, 1.0, 2.0], [], [LUT1]))
''')
    q = experiment(b, "A1", "anchor pair の数と区別できるパターンの数",
                   "比較の数 C を増やすと、6 ニューロンのすべての順序（720 通り）から、何種類の番号が出るか。使われない行・同じ番号に集まる順序を調べる",
                   "C を 1 増やすと、出る番号の種類は 2 倍になる？ 6! = 720 を超えられる？",
                   "比較の数 C（1〜8）、anchor pair の選び方（seed）",
                   "6 ニューロン、すべての順列（同時発火なし）",
                   ["行の数 2^C と、実際に出た番号の数の差は何によって生まれたか",
                    "同じ番号に集まる順序の数（平均）は、C とともにどう変わったか。これは「区別できない入力」を意味する",
                    "C を大きくすると記憶量はどう増えるか（estimate_lut_storage）"])
    code('''
if route("A"):
    perms = [list(p) for p in itertools.permutations(range(6))]
    rows = []
    for C in range(1, 9):
        lut = snndata.make_lut(6, C, 1, seed=C)
        try:
            idx = [bits_to_index(compare_anchor_pairs(x, lut["anchors"])) for x in perms]
            st = estimate_lut_storage(1, C, 6)
        except NotImplementedError:
            print("[スキップ] 必要な関数が未実装です"); rows = []; break
        used = len(set(idx))
        rows.append([C, lut["anchors"], 2 ** C, used, f"{1 - used / 2 ** C:.0%}", round(len(perms) / used, 1), st["bytes"]])
    if rows:
        snnviz.table(rows, ["C", "anchor pair", "行の数 2^C", "出た番号の数", "使われない行", "1 つの番号に集まる順序（平均）", "1 表のバイト（D=6）"])
''')
    think(b, q)
    q = experiment(b, "A2", "複数の LUT によるベクトルの変換",
                   "表の数 L を増やすと、異なる入力（クラスの原型）に対する出力ベクトルがどれだけ離れるか、区別できる組み合わせ 2^(L·C) がどう増えるかを見る",
                   "L を増やすと、異なる入力の出力どうしの距離は大きくなる？ 同じ入力に近い入力（小さなノイズ）は？",
                   "表の数 L（1〜4）",
                   "8 ニューロン、C=3、D=8、4 つのクラスの原型（latency_dataset）、原型 0 に sigma 0.6 の時間ノイズ（20 個）、表の値は固定の乱数",
                   ["L を増やしたとき、異なる原型の出力どうしの距離と、同じ原型＋小さなノイズの出力の距離はどう変わったか",
                    "出力ベクトルを「次の潜時ベクトル」と考えると、この変換をくり返すと何が起きると思うか（Appendix の Recurrent LUT）"])
    code('''
if route("A"):
    data = snndata.latency_dataset(n_neurons=8, n_classes=4, n_per_class=5, sigma=0.1, seed=1)
    protos = data["prototypes"]
    near = snndata.jitter(protos[0], 0.6, 20, seed=9)
    rows = []
    for L in (1, 2, 3, 4):
        luts = snndata.make_luts(8, L, 3, 8, seed=20)
        try:
            outs = [multi_lut_transform(p, luts) for p in protos]
            outs_near = [multi_lut_transform(x, luts) for x in near]
        except NotImplementedError:
            print("[スキップ] multi_lut_transform などが未実装です"); rows = []; break
        dist = lambda u, v: math.sqrt(sum((a - b) ** 2 for a, b in zip(u, v)))
        between = [dist(outs[i], outs[j]) for i in range(4) for j in range(i + 1, 4)]
        within = [dist(outs[0], o) for o in outs_near]
        rows.append([L, 2 ** (3 * L), round(sum(between) / len(between), 3), round(sum(within) / len(within), 3)])
    if rows:
        snnviz.table(rows, ["表の数 L", "区別できる組み合わせ 2^(L·C)", "異なる原型の出力の距離（平均）", "原型 0 ＋ノイズ（sigma 0.6）の出力の距離（平均）"])
''')
    think(b, q)
    q = experiment(b, "A3", "時間ノイズと番号の安定性：順序の符号と量子化の符号",
                   "潜時に時間ノイズを加えたとき、選ぶ行・出力がどれだけ変わるかを、2 値比較（順序）と量子化（bin）の符号で比べる",
                   "ノイズが大きくなるほど変化は増える？ 順序の符号と量子化の符号はどちらが変わりやすい？ bin の数 M を増やすと？",
                   "ノイズの標準偏差 sigma（0〜1.0）、bin の数 M（2・4・8）",
                   "8 ニューロン、潜時は 0〜7 の並べかえ（間隔 1）、L=3・C=3 の表、各条件 100 個のノイズ（seed 固定）、量子化の窓 [−3, 10]",
                   ["順序を保つ小さなノイズでは、順序の符号の番号は変わらない。どのくらいの sigma から変わり始めたか。それは潜時の間隔とどう関係するか",
                    "量子化の符号は、なぜ小さなノイズでも番号が変わることがあるか（bin の境界の近くの潜時）",
                    "M を増やすと、区別できるパターンの数・ノイズへの強さ・表の大きさはどう変わるか（トレードオフ）",
                    "この「順序の符号」と、生物の polychronous パターンの違いを原典 VIII-C にそって説明する"])
    code('''
if route("A"):
    x0 = snndata.permutation_latencies(8, seed=4)
    luts = snndata.make_luts(8, 3, 3, 4, seed=30)
    anchor_neurons = [0, 3, 5]
    rows = []
    for sigma in (0.0, 0.1, 0.25, 0.5, 1.0):
        noisy = [[min(max(v, -3.0), 10.0) for v in x] for x in snndata.jitter(x0, sigma, 100 if not QUICK else 60, seed=5)]
        try:
            r = index_change_rate(x0, noisy, luts)
            base = {M: quantized_lut_index(x0, anchor_neurons, M, -3.0, 10.0) for M in (2, 4, 8)}
            q_rate = {M: sum(quantized_lut_index(x, anchor_neurons, M, -3.0, 10.0) != base[M] for x in noisy) / len(noisy) for M in (2, 4, 8)}
        except NotImplementedError:
            print("[スキップ] Route A の関数が未実装です"); rows = []; break
        rows.append([sigma, f"{r['index_changed']:.0%}", f"{r['output_changed']:.0%}"] + [f"{q_rate[M]:.0%}" for M in (2, 4, 8)])
    if rows:
        snnviz.table(rows, ["sigma", "順序：行が変わった", "順序：出力が変わった", "量子化 M=2", "量子化 M=4", "量子化 M=8"])
''')
    think(b, q)
    q = experiment(b, "A4", "同一タスクでの比較と、計算カーネルの比較",
                   "比較 II：同じデータ・同じラベル・同じ評価で、発火回数だけの基準・潜時ベクトルの通常の分類器・anchor pair と LUT の分類を比べる。"
                   "比較 I：同じ大きさの ANN 1 層と LUT 変換の演算の回数・記憶量・実行時間を比べる（同じ関数を計算しているわけではない）",
                   "発火回数だけの基準の正解率は？ LUT の分類は未知のパターンに答えられる？ 実行時間は演算の回数の比どおり？",
                   "LUT の表の数 L・比較の数 C、ノイズ sigma",
                   "8 ニューロン・4 クラス・各 30 個、前半を学習・後半を評価（**LUT は学習データだけで作る**）、seed 固定",
                   ["発火回数だけの基準が当てずっぽうと同じになったのはなぜか。これは「ANN 一般の能力が低い」という意味か（違う理由を説明する）",
                    "通常の分類器（重心）は潜時の情報を全部使える。LUT の分類と比べて、正解率・答えられた割合・記憶量はどうだったか",
                    "比較 I で、演算の回数の比と実行時間の比は一致したか。一致しない理由として考えられることは（Python の処理・メモリの読み方）"])
    code('''
if route("A"):
    data = snndata.latency_dataset(n_neurons=8, n_classes=4, n_per_class=30, sigma=0.4, seed=7)
    tr, te = snnmodels.train_test_split_indices(len(data["y"]), 0.5)
    Xtr, ytr = [data["x"][i] for i in tr], [data["y"][i] for i in tr]
    Xte, yte = [data["x"][i] for i in te], [data["y"][i] for i in te]
    rows = [["発火回数だけ（全員 1 回）＝最も多いクラス", f"{snnmodels.accuracy([snnmodels.majority_label(ytr)] * len(yte), yte)['accuracy']:.0%}", "100%", "クラス 1 つ"]]
    cent = snnmodels.nearest_centroid_fit(Xtr, ytr)
    rows.append(["潜時ベクトルの重心（通常の分類器）", f"{snnmodels.accuracy(snnmodels.nearest_centroid_predict(cent, Xte), yte)['accuracy']:.0%}", "100%", f"{4 * 8} 個の値"])
    for L, C in ((1, 3), (4, 3), (8, 4)):
        anchors = [snndata.make_lut(8, C, 1, seed=40 + i)["anchors"] for i in range(L)]
        try:
            model = snnmodels.LabelLUT(anchors, compare_anchor_pairs, bits_to_index).fit(Xtr, ytr)
            acc = snnmodels.accuracy(model.predict(Xte), yte)
        except NotImplementedError:
            print("[スキップ] compare_anchor_pairs・bits_to_index が未実装です"); break
        used = model.used_rows()
        rows.append([f"anchor pair と LUT（L={L}, C={C}）", f"{acc['accuracy']:.0%}", f"{acc['coverage']:.0%}", f"使った行 {sum(u for u, _ in used)} / {sum(t for _, t in used)}"])
    snnviz.table(rows, ["方式", "評価データの正解率", "答えた割合", "記憶（目安）"])
''')
    code('''
if route("A"):
    n = d = 64
    x = [random.Random(0).random() for _ in range(n)]
    W = [[random.Random(i * n + j).uniform(-1, 1) for j in range(n)] for i in range(d)]
    bias = [0.0] * d
    luts = snndata.make_luts(n, 8, 8, d, seed=50)
    try:
        t_ann = snnbench.time_call(ann_forward, x, W, bias, repeat=5)
        t_lut = snnbench.time_call(multi_lut_transform, x, luts, repeat=5)
    except NotImplementedError:
        print("[スキップ] ann_forward・multi_lut_transform が未実装です")
    else:
        a, l = snnmodels.ann_layer_counts(n, d), snnmodels.lut_transform_counts(8, 8, d)
        snnviz.table([["ANN 1 層（N=D=64）", a["乗算"], a["加算"], 0, a["1 回で読む値"], a["パラメータ"], f"{t_ann['median'] * 1e3:.3f}"],
                      ["LUT（L=8, C=8, D=64）", l["乗算"], l["加算"], l["比較"], l["1 回で読む値"], l["保存する値"], f"{t_lut['median'] * 1e3:.3f}"]],
                     ["方式", "乗算", "加算", "比較", "1 回で読む値", "保存する値", "実行時間 ms（中央値、Python）"])
        print("※ 2 つは同じ関数を計算していない（計算のカーネルの比較）。実行時間は Python の実装と環境の値で、消費エネルギーではない")
''')
    think(b, q)

    # ==================================================================
    # Route B
    # ==================================================================
    md("""
# Route B：疎な表現とイベント駆動の計算 — Sparse Representation / Event-driven Computing

**研究目的**：神経活動の**疎さ**（ほとんどのニューロンが発火しない）を、データ構造とアルゴリズムに反映すると、どんな条件で計算量・記憶量が減るかを調べる。

**この教材の約束**：重み行列は **W[src][dst]**（**行が送り手 source、列が受け手 target**）。時刻 t の発火は、1 ステップ後（t+1）の入力になる（遅延 1）。

| 変数 | 意味 |
| --- | --- |
| N | ニューロンの数 |
| E | 結合（0 でない重み）の数 |
| T | タイムステップの数 |
| K | 全タイムステップのスパイクイベントの数 |
| d_out(i) | ニューロン i の出力の結合の数（出次数） |

| 方式 | シナプスの処理の量 | 説明 |
| --- | --- | --- |
| 密な行列を毎ステップ全部走査 | **O(T·N²)** | 発火していない送り手の行も読む |
| 疎な結合（隣接リスト）を毎ステップ全部走査 | **O(T·E)** | 0 の重みは読まないが、発火していない送り手の結合も読む |
| 発火した送り手の結合だけを処理 | **Σ（各イベントの送り手の d_out）** | 疎な発火と疎な結合の両方を使う |

**シナプスの処理の量だけが、シミュレーション全体の計算量ではありません。** 全ニューロンの膜電位の更新（毎ステップ N 回 → O(T·N)）、閾値の判定、
発火したニューロンを見つける処理、イベントの列やキュー、データ構造を作る処理、メモリの読み書き、Python の処理の重さも含まれます。
- **clock-driven**：毎ステップ全ニューロンを更新する（この教材の `snnmodels.run_network`）。
- **sparse synaptic processing**：伝達だけを発火したニューロンに限る（`propagate_sparse_events`）。
- **fully event-driven**：状態の更新もイベントが来たときだけ行う（時刻の優先度付きキューなどが必要。Appendix の発展）。
この Route の方式は 2 番目です。**完全なイベント駆動のシミュレータとは呼びません。**
""")
    task(2, "E3-B-1 matrix_to_adjacency_list", "隣接行列から隣接リストへ・重み付き有向グラフ", '''
def matrix_to_adjacency_list(W):
    """重み行列 W[src][dst]（N 行 N 列）を隣接リストにする：adj[src] = [(dst, 重み), …]（dst の小さい順、重みが 0 の組は含めない）

    W が正方行列（どの行の長さも行の数と同じ）でなければ ValueError。負の重みも結合として含める。引数は書きかえない。
    """
    # TODO 1：正方行列であることを確かめる
    # TODO 2：各送り手 src について、0 でない重みの (dst, 重み) を dst の順に集める
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "行が送り手、列が受け手です。`W[0][3] = −0.3` は「0 から 3 へ、重み −0.3」。隣接リストの 0 番目に `(3, −0.3)` が入ります。",
        "出力は N 個のリストのリスト。出力の結合がないニューロンは空のリスト `[]` です。",
        "負の重みを「0 以下」として捨てないように。`snndata.tiny_network()` で手計算と比べましょう。",
    )
    md(CHECK)
    code('''
if route("B"):
    W4 = snndata.tiny_network()
    ADJ4 = [[(1, 0.5), (3, -0.3)], [(2, 1.0)], [(0, 0.2)], []]
    check("matrix_to_adjacency_list：4 ニューロン（負の重みを含む）", matrix_to_adjacency_list, (W4,), ADJ4)
    check_raises("matrix_to_adjacency_list：正方行列でない", matrix_to_adjacency_list, ([[0.0, 1.0]],))
''')
    task(2, "E3-B-2 propagate_dense", "行列とベクトルの積・全要素の走査・操作の数え上げ", '''
def propagate_dense(W, spikes):
    """密な方式の伝達：受け手 dst への入力 = Σ_src W[src][dst] · spikes[src]。**W のすべての要素を 1 回ずつ読む**

    spikes : 長さ N の 0/1 のリスト（前の時刻に発火したら 1）
    戻り値 (入力のリスト（長さ N）, 読んだ W の要素の数（= N·N）)。len(spikes) が N と違えば ValueError。引数は書きかえない。
    """
    # TODO 1：長さを確かめる
    # TODO 2：すべての (src, dst) について W[src][dst] · spikes[src] を受け手 dst に足し、読んだ数を数える
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "行列とベクトルの積ですが、**向きに注意**：受け手 dst への入力は、列 dst を上から下へ（すべての送り手 src について）足したものです。",
        "発火していない送り手（spikes[src] = 0）の要素も読む、というのが「密な方式」です。読んだ数は N×N になります。",
        "tiny_network で spikes=[1, 0, 1, 0] なら、0 から 1 へ +0.5、0 から 3 へ −0.3、2 から 0 へ +0.2 → [0.2, 0.5, 0.0, −0.3]。",
    )
    md(CHECK)
    code('''
if route("B"):
    check("propagate_dense：tiny_network、0 と 2 が発火", propagate_dense, (W4, [1, 0, 1, 0]),
          predicate=lambda r: snncheck.close(r[0], [0.2, 0.5, 0.0, -0.3]) and r[1] == 16)
    check("propagate_dense：発火なし", propagate_dense, (W4, [0, 0, 0, 0]), predicate=lambda r: snncheck.close(r[0], [0.0] * 4) and r[1] == 16)
    check_raises("propagate_dense：長さが違う", propagate_dense, (W4, [1, 0]))
''')
    task(2, "E3-B-3 propagate_sparse_events", "隣接リストの走査・疎なイベントの累積", '''
def propagate_sparse_events(adj, spiking_ids, n_neurons):
    """疎な方式の伝達：発火したニューロン src の出力の結合 (dst, w) だけを処理して、受け手 dst に w を足す

    spiking_ids : 前の時刻に発火したニューロンの番号のリスト（同じ番号は 1 回まで）
    戻り値 (入力のリスト（長さ n_neurons）, 処理したシナプスイベントの数（= 発火した各ニューロンの出次数の和）)。
    番号が範囲外、または同じ番号が 2 回以上あれば ValueError。引数は書きかえない。
    """
    # TODO 1：番号の範囲と重複を確かめる
    # TODO 2：0 で埋めた入力のリストを作り、発火したニューロンの結合だけを足していく（処理した数を数える）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "密な方式と**同じ入力**になるはずです（同じ発火・同じ結合なら）。違うのは「読む量」だけです。",
        "外側のループは発火したニューロン、内側はそのニューロンの隣接リスト。処理した数は、内側のループが回った回数です。",
        "同じニューロンが 1 つの時刻に 2 回発火することは、この 0/1 のモデルでは起きません。2 回あると同じ結合を二重に足してしまうので、エラーにします。",
    )
    md(CHECK)
    code('''
if route("B"):
    check("propagate_sparse_events：密な方式と同じ入力・処理は 3", propagate_sparse_events, (ADJ4, [0, 2], 4),
          predicate=lambda r: snncheck.close(r[0], [0.2, 0.5, 0.0, -0.3]) and r[1] == 3)
    check("propagate_sparse_events：発火なし", propagate_sparse_events, (ADJ4, [], 4), predicate=lambda r: snncheck.close(r[0], [0.0] * 4) and r[1] == 0)
    check_raises("propagate_sparse_events：同じ番号が 2 回", propagate_sparse_events, (ADJ4, [0, 0], 4))
    check_raises("propagate_sparse_events：範囲外の番号", propagate_sparse_events, (ADJ4, [4], 4))
''')
    task(2, "E3-B-4 count_synaptic_operations", "計算量の 3 つの数え方（O(TN²)・O(TE)・Σ d_out）", '''
def count_synaptic_operations(adj, events, n_steps):
    """同じ結合・同じ発火で、3 つの方式のシナプスの処理の量を数える。戻り値は辞書：

    {"dense": n_steps·N·N, "all_edges": n_steps·E, "event_driven": Σ_(t, i) ∈ events len(adj[i]), "n_events": len(events)}
    N = len(adj)、E = 全ニューロンの出次数の和。イベントの t が 0〜n_steps−1、i が 0〜N−1 の範囲外なら ValueError。
    """
    # TODO 1：N と E を求める
    # TODO 2：イベントの範囲を確かめながら、各イベントの送り手の出次数を足す
    # TODO 3：辞書にまとめる
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "3 つの式はこの Route の説明の表のとおりです。dense と all_edges は、イベントに関係なく決まります。",
        "event_driven は、イベント (t, i) ごとに「i の出力の結合の数」を足します。同じニューロンが何回も発火すれば、そのたびに足します。",
        "tiny_network の隣接リスト、イベント [(0,0), (0,2), (1,1), (3,3)]、T=4 なら dense 64、all_edges 16、event_driven 2+1+1+0=4。",
    )
    md(CHECK)
    code('''
if route("B"):
    check("count_synaptic_operations：手計算の例", count_synaptic_operations, (ADJ4, [(0, 0), (0, 2), (1, 1), (3, 3)], 4),
          {"dense": 64, "all_edges": 16, "event_driven": 4, "n_events": 4})
    check_raises("count_synaptic_operations：範囲外の時刻", count_synaptic_operations, (ADJ4, [(4, 0)], 4))
''')
    q = experiment(b, "B1", "結合の密度とシナプスの処理の量",
                   "結合の密度を変えたとき、3 つの方式の処理の量がどう変わるかを見る",
                   "密度が 1% のとき、各方式の処理の量の比は？ 密度が 50% では？",
                   "結合の密度（1%〜50%）",
                   "100 ニューロン、100 ステップ、発火率 5% のランダムなイベント（seed 固定）",
                   ["dense の処理の量が密度で変わらないのはなぜか", "all_edges と event_driven の比は、何で決まるか（式で説明する）"])
    code('''
if route("B"):
    N, T = 100, 100
    ev = snndata.random_events(N, T, 0.05, seed=3)
    rows = []
    for density in (0.01, 0.05, 0.1, 0.3, 0.5):
        try:
            adj = matrix_to_adjacency_list(snndata.random_network(N, density, seed=4))
            c = count_synaptic_operations(adj, ev, T)
        except NotImplementedError:
            print("[スキップ] Route B の関数が未実装です"); rows = []; break
        rows.append([density, sum(len(a) for a in adj), c["dense"], c["all_edges"], c["event_driven"]])
    if rows:
        snnviz.table(rows, ["密度", "結合の数 E", "dense（T·N²）", "all_edges（T·E）", "event_driven（Σ d_out）"])
        snnviz.plot_series({k: ([r[0] for r in rows], [r[i] for r in rows]) for i, k in ((2, "dense"), (3, "all_edges"), (4, "event_driven"))},
                           "結合の密度", "シナプスの処理の量", title="B1", logy=True)
''')
    think(b, q)
    q = experiment(b, "B2", "発火率と処理するイベントの数",
                   "発火率を変えたとき、event_driven の処理の量がどう変わるかを見る",
                   "発火率が 10 倍になると、event_driven も 10 倍？",
                   "発火率（0.1%〜30%）",
                   "100 ニューロン、100 ステップ、結合の密度 10%（seed 固定）",
                   ["event_driven の処理の量は、発火率にほぼ比例したか。理由を式で説明する",
                    "シナプスの処理以外に、発火率に関係なくかかる処理（ニューロンの状態の更新）はどれくらいか（T·N）"])
    code('''
if route("B"):
    try:
        adj = matrix_to_adjacency_list(snndata.random_network(100, 0.1, seed=4))
    except NotImplementedError:
        adj = None
        print("[スキップ] matrix_to_adjacency_list が未実装です")
    rows = []
    for rate in (0.001, 0.01, 0.05, 0.1, 0.3) if adj else ():
        ev = snndata.random_events(100, 100, rate, seed=5)
        try:
            c = count_synaptic_operations(adj, ev, 100)
        except NotImplementedError:
            print("[スキップ] count_synaptic_operations が未実装です"); rows = []; break
        rows.append([rate, c["n_events"], c["event_driven"], c["all_edges"], 100 * 100])
    if rows:
        snnviz.table(rows, ["発火率", "イベントの数 K", "event_driven", "all_edges", "ニューロンの状態の更新（T·N）"])
''')
    think(b, q)
    q = experiment(b, "B3", "密な行列と隣接リストの記憶量",
                   "要素の数で比べた記憶量（N² と 2E）と、Python のオブジェクトとして測った記憶量を比べる",
                   "密度が何 % より小さいと、隣接リストのほうが小さくなる？",
                   "結合の密度（1%〜80%）",
                   "200 ニューロン（seed 固定）",
                   ["要素の数の比較と、バイト数の比較で、隣接リストが有利になる密度は同じだったか。違うならなぜか（タプル 1 個の大きさ）",
                    "NumPy の配列（8 バイトの数 × N²）の大きさとも比べる。何を測っていて、何を測っていないか"])
    code('''
if route("B"):
    import numpy as np
    rows = []
    for density in (0.01, 0.05, 0.2, 0.5, 0.8):
        W = snndata.random_network(200, density, seed=6)
        adj = run_if_implemented(matrix_to_adjacency_list, W)
        if adj is None:
            rows = []; break
        E = sum(len(a) for a in adj)
        rows.append([density, 200 * 200, 2 * E, snnbench.deep_sizeof(W), snnbench.deep_sizeof(adj), snnbench.numpy_nbytes(np.array(W))])
    if rows:
        snnviz.table(rows, ["密度", "密：要素 N²", "隣接リスト：要素 2E", "密：バイト（list）", "隣接リスト：バイト（list/tuple）", "NumPy 配列のデータ部分"])
''')
    think(b, q)
    q = experiment(b, "B4", "実行時間と処理の量の関係（同じ結果を確かめてから比べる）",
                   "密な方式・疎な方式・NumPy の行列演算の、**出力が同じこと**を確かめてから、実行時間と処理の量を比べる",
                   "処理の量が 1/10 なら、実行時間も 1/10？ NumPy は？",
                   "発火率（1%・10%・50%）",
                   "300 ニューロン、結合の密度 10%、各 5 回の測定の中央値（Python・この環境の値）",
                   ["処理の量の比と実行時間の比はどれくらい一致したか",
                    "NumPy の行列演算は全要素を計算するのに速いことがある。理由として考えられることは（C で書かれた処理・メモリの連続した読み方）",
                    "この結果から「疎な方式・SNN は必ず速い」と言えるか。言えないなら、どんな条件なら有利になり得るか"])
    code('''
if route("B"):
    import numpy as np
    N = 300
    W = snndata.random_network(N, 0.1, seed=7)
    Wn = np.array(W)
    rows = []
    try:
        adj = matrix_to_adjacency_list(W)
        for rate in (0.01, 0.1, 0.5):
            rng = random.Random(8)
            spikes = [1 if rng.random() < rate else 0 for _ in range(N)]
            ids = [i for i, s in enumerate(spikes) if s]
            d_in, d_ops = propagate_dense(W, spikes)
            s_in, s_ops = propagate_sparse_events(adj, ids, N)
            n_in = (np.array(spikes, dtype=float) @ Wn).tolist()
            same = snncheck.close(d_in, s_in, 1e-9, 1e-9) and snncheck.close(d_in, n_in, 1e-9, 1e-9)
            td = snnbench.time_call(propagate_dense, W, spikes)["median"]
            ts = snnbench.time_call(propagate_sparse_events, adj, ids, N)["median"]
            tn = snnbench.time_call(lambda: np.array(spikes, dtype=float) @ Wn)["median"]
            rows.append([rate, "同じ" if same else "違う！", d_ops, s_ops, f"{td * 1e3:.3f}", f"{ts * 1e3:.3f}", f"{tn * 1e3:.3f}"])
    except NotImplementedError:
        print("[スキップ] Route B の関数が未実装です"); rows = []
    if rows:
        snnviz.table(rows, ["発火率", "出力", "密：読んだ要素", "疎：処理したイベント", "密 ms", "疎 ms", "NumPy ms"])
''')
    md(TEACHER + "　回路全体の時間発展（clock-driven）を、密な伝達と疎な伝達の両方で動かし、**発火のイベント列が同じこと**と処理の量を比べます（あなたの `lif_step` と Route B の関数を使います）。")
    code('''
if route("B"):
    N, T = 60, 80
    W = snndata.random_network(N, 0.1, seed=9, weight_range=(-0.4, 0.8))
    rng = random.Random(10)
    external = [[2.4 if rng.random() < 0.05 else 0.0 for _ in range(N)] for _ in range(T)]
    P_NET = dict(snnmodels.DEFAULT_LIF, tau=2.0)      # 外からの 1 回の入力（2.4）だけで閾値を超える強さ・時定数。回路の中の伝達は主に膜電位を変える
    try:
        adj = matrix_to_adjacency_list(W)
        dense = snnmodels.run_network(W, external, lif_step, lambda W_, s: propagate_dense(W_, s), P_NET)
        sparse = snnmodels.run_network(adj, external, lif_step, lambda A_, s: propagate_sparse_events(A_, [i for i, v in enumerate(s) if v], N), P_NET)
    except NotImplementedError:
        print("[スキップ] lif_step または Route B の関数が未実装です")
    else:
        print("イベント列が同じ:", dense["events"] == sparse["events"], "／ イベントの数:", len(dense["events"]))
        print("シナプスの処理の量：密", dense["synaptic_ops"], "／ 疎", sparse["synaptic_ops"], "／ ニューロンの状態の更新", dense["neuron_updates"])
        snnviz.raster(sparse["events"], N, T, title="B：回路の発火（clock-driven、疎な伝達）")
''')
    md("""
**読み方の注意**：この条件では、外部入力 1 回（2.4）で膜電位が (dt/tau)·2.4 = 1.2 増えて閾値 1 を超えるので、**発火のほとんどは外部入力の時刻に起こります**。
回路の中の伝達（再帰結合）は、主に膜電位を上げ下げするだけで、伝達だけで発火することはまれです。そのため「密と疎でイベント列が同じ」ことは、
伝達の計算の正しさの**弱い確認**にしかなりません（伝達の正しさは、上の動作確認と unittest で別に確かめています）。違いがよく見えるのは処理の量（シナプスの処理の回数）です。
""")
    md(TEACHER + "　**対照実験 B5：再帰結合あり（今の W）となし（W = 0）**。外部入力・初期状態・乱数の種・パラメータは同じです。"
       "外部入力のあとに入力のない 20 ステップを加え、入力が終わった後の活動も見ます。")
    code('''
if route("B"):
    N, T, TAIL = 60, 80, 20
    W = snndata.random_network(N, 0.1, seed=9, weight_range=(-0.4, 0.8))
    W_zero = [[0.0] * N for _ in range(N)]                                  # 再帰結合なし
    rng = random.Random(10)
    external = [[2.4 if rng.random() < 0.05 else 0.0 for _ in range(N)] for _ in range(T)]
    external += [[0.0] * N for _ in range(TAIL)]                            # 入力のない 20 ステップ
    P_NET = dict(snnmodels.DEFAULT_LIF, tau=2.0)
    try:
        out = {}
        for name, M in (("再帰結合あり（W）", W), ("再帰結合なし（W = 0）", W_zero)):
            adj = matrix_to_adjacency_list(M)
            out[name] = snnmodels.run_network(adj, external, lif_step,
                                              lambda A_, s: propagate_sparse_events(A_, [i for i, v in enumerate(s) if v], N), P_NET, record_v=True)
    except NotImplementedError:
        print("[スキップ] lif_step または Route B の関数が未実装です")
    else:
        rows, series = [], {}
        for name, r in out.items():
            vh = r["v_history"]
            during = sum(1 for t, _ in r["events"] if t < T)
            rows.append([name, len(r["events"]), during, len(r["events"]) - during, r["synaptic_ops"],
                         round(sum(sum(row) for row in vh[:T]) / (T * N), 4), round(min(min(row) for row in vh), 3)])
            series[name] = [sum(row) / N for row in vh]
        snnviz.table(rows, ["条件", "発火の数", "入力中", "入力の後", "シナプスの処理", "膜電位の平均（入力中）", "膜電位の最小"])
        (n1, r1), (n0, r0) = out.items()
        e1, e0 = set(r1["events"]), set(r0["events"])
        print("W のときだけの発火:", sorted(e1 - e0), "／ W = 0 のときだけの発火:", sorted(e0 - e1))
        dv = [sum(abs(a - b) for a, b in zip(x, y)) / N for x, y in zip(r1["v_history"], r0["v_history"])]
        print(f"膜電位の差 |v(W) − v(W=0)| の平均：入力中 {sum(dv[:T]) / T:.4f}、入力の後（最初の 3 ステップ） {sum(dv[T:T + 3]) / 3:.4f}")
        snnviz.plot_series(series, "時刻", "全ニューロンの膜電位の平均", title="B5：再帰結合あり・なし（時刻 80 で外部入力が終わる）")
''')
    md("""
**B5 の読み方**：2 つの条件の発火の違い（「W のときだけ」「W = 0 のときだけ」の発火）は、再帰結合の**正味の効果**を示します。
ただし、発火は外部入力とシナプス入力の**合計**が閾値を超えるかどうかで決まる（非線形）ので、1 つ 1 つの発火の原因を「外部入力」か「再帰」に一意に分けられるとは限りません。
また、ある時刻の違いが後の時刻に伝わるので、違いの数を「再帰が生んだ発火の数」とそのまま読むことはできません。発火の数がほとんど同じでも、**膜電位（内部状態）は条件によって違います**。
この結果は、この回路・この入力の強さの場合の結果で、再帰結合が一般に活動を強めない、という意味ではありません（パラメータを変えて確かめることができます）。
""")
    think(b, q)

    # ==================================================================
    # Route C
    # ==================================================================
    md("""
# Route C：Hopfield ネットワークと連想記憶 — Hopfield Network / Associative Memory

**研究目的**：再帰的な神経回路が、初期状態から特定の状態へ移っていく性質を、ノイズのある入力から記憶を思い出す（連想記憶）情報処理に使えることを学ぶ。

**モデル**（古典的な 2 値の Hopfield ネットワーク、Hopfield 1982）
- 状態：N 個の **+1 / −1** のベクトル s。
- 重み：**対称**（$W_{ij} = W_{ji}$）、**自己結合なし**（$W_{ii} = 0$）。覚えさせるパターン $p^{(1)}, …, p^{(P)}$ から Hebb 型の規則で作る：
  $W_{ij} = \\frac{1}{N} \\sum_{\\mu} p^{(\\mu)}_i p^{(\\mu)}_j$（$i \\ne j$）。これは外積 $p p^T$ の和です。
- 更新（**非同期**：1 つずつ、決めた順序で、更新した値をすぐ次に使う）：局所場 $h_i = \\sum_j W_{ij} s_j$、
  $h_i > 0$ なら $s_i = +1$、$h_i < 0$ なら $s_i = -1$、**$h_i = 0$ なら今の値のまま**（sign(0) の約束）。
- 停止：1 回の掃引（全員を 1 回ずつ更新）で 1 つも反転しなければ止める（それ以上変わらない＝固定点）。
- エネルギー関数：$E(s) = -\\frac{1}{2} s^T W s$。対称・自己結合なし・非同期の更新なら、更新のたびに E は**増えない**（単調非増加）。
  **同期更新**（全員を同時に更新）では、2 つの状態を行き来する振動が起こり得ます（実験 C-4）。

**注意**
- ここでの「エネルギー」は**数学の関数**で、計算機の消費エネルギーとは関係ありません。
- ノイズのある入力から**いつも正しく思い出せるわけではありません**。似たパターンの混同、覚えていない状態（偽のアトラクター、spurious state）への収束、覚えすぎによる失敗が起こります。失敗例の分析も研究の成果です。
- Hopfield ネットワークは **SNN ではなく、Manifesto の実装でもありません**。内部状態・再帰結合・アトラクターを学ぶための題材です。
""")
    task(2, "E3-C-1 build_hopfield_weights", "外積・対称行列・対角成分", '''
def build_hopfield_weights(patterns):
    """+1/−1 のパターンのリストから重み W（N 行 N 列）を作る：W[i][j] = (1/N) Σ_μ p[i]·p[j]（i ≠ j）、W[i][i] = 0

    patterns が空、長さがそろっていない、+1/−1 以外の値があれば ValueError。引数は書きかえない。
    """
    # TODO 1：パターンを確かめる
    # TODO 2：N 行 N 列の 0 の表を作り、各パターンの外積（の 1/N）を足す
    # TODO 3：対角成分を 0 にする（自己結合なし）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "1 つのパターン p の外積は「i 行 j 列が p[i]·p[j]」の表。パターンの数だけ足して、N で割ります。",
        "対角成分（i == j）は p[i]·p[i] = 1 なので、そのままだと自己結合が残ります。0 にします。",
        "パターン [1, −1, 1] と [1, 1, −1]（N=3）なら、W[1][2] = (1/3)(−1·1 + 1·(−1)) = −2/3、ほかは 0。W が対称になっているか確かめましょう。",
    )
    md(CHECK)
    code('''
if route("C"):
    check("build_hopfield_weights：2 つのパターン（N=3）", build_hopfield_weights, ([[1, -1, 1], [1, 1, -1]],),
          predicate=lambda W: snncheck.close(W, [[0, 0, 0], [0, 0, -2 / 3], [0, -2 / 3, 0]]))
    P1 = [1, -1, 1, 1]
    check("build_hopfield_weights：対称・対角 0（N=4）", build_hopfield_weights, ([P1],),
          predicate=lambda W: all(W[i][i] == 0 for i in range(4)) and all(snncheck.close(W[i][j], W[j][i]) for i in range(4) for j in range(4))
          and snncheck.close(W[0][1], -0.25))
    check_raises("build_hopfield_weights：+1/−1 以外", build_hopfield_weights, ([[1, 0, -1]],))
''')
    task(2, "E3-C-2 hopfield_update", "非同期更新・内積（局所場）・sign(0) の約束", '''
def hopfield_update(state, W, order):
    """非同期の掃引を 1 回：order の順に i を選び、h = Σ_j W[i][j]·s[j] で s[i] を更新する（更新した値はすぐ次の i で使う）

    h > 0 なら +1、h < 0 なら −1、h == 0 なら今の値のまま。
    戻り値 (新しい状態（新しいリスト）, 反転した数)。order の番号が範囲外なら ValueError。引数（state）は書きかえない。
    """
    # TODO 1：状態のコピーを作る
    # TODO 2：order の順に、コピーの今の値を使って局所場を計算し、約束どおりに更新する（反転を数える）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "「非同期」は、i を 1 つ更新したら、その新しい値を次の i の計算に使うことです。全員の局所場を先に計算してからまとめて更新する（同期）のとは違います。",
        "局所場 h は「行 i と状態の内積」です。自己結合は 0 なので、自分自身の値は影響しません。",
        "W=[[0, 1], [1, 0]]、s=[1, −1]、順序 [0, 1] なら、非同期は [−1, −1]（反転 1）、同期なら [−1, 1]（反転 2）。h=0 のとき値を変えないことも確かめましょう。",
    )
    md(CHECK)
    code('''
if route("C"):
    W2 = [[0.0, 1.0], [1.0, 0.0]]
    check("hopfield_update：非同期（更新した値をすぐ使う）", hopfield_update, ([1, -1], W2, [0, 1]), ([-1, -1], 1))
    check("hopfield_update：順序を変えると結果が変わる", hopfield_update, ([1, -1], W2, [1, 0]), ([1, 1], 1))
    check("hopfield_update：局所場 0 なら変えない", hopfield_update, ([1, -1], [[0.0, 0.0], [0.0, 0.0]], [0, 1]), ([1, -1], 0))
    check_raises("hopfield_update：範囲外の番号", hopfield_update, ([1, -1], W2, [2]))
''')
    task(2, "E3-C-3 hopfield_energy", "二次形式・数学のエネルギー関数", '''
def hopfield_energy(state, W):
    """E(s) = −(1/2) Σ_i Σ_j W[i][j]·s[i]·s[j]（数学の関数。消費エネルギーではない）。引数は書きかえない"""
    # TODO：二重のループで和を計算し、−1/2 をかける
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "式のとおりに、i と j の二重ループで W[i][j]·s[i]·s[j] を足します。最後に −1/2 をかけます（符号に注意）。",
        "W=[[0, 1], [1, 0]] なら、s=[1, −1] で E=1、s=[1, 1] で E=−1。覚えたパターンのほうがエネルギーが低くなります。",
        "非同期の更新のたびに E が増えないことを、実験 C-4 で確かめます。",
    )
    md(CHECK)
    code('''
if route("C"):
    check("hopfield_energy：s=[1, −1]", hopfield_energy, ([1, -1], W2), predicate=lambda e: snncheck.close(e, 1.0))
    check("hopfield_energy：s=[1, 1]", hopfield_energy, ([1, 1], W2), predicate=lambda e: snncheck.close(e, -1.0))
''')
    task(2, "E3-C-4 recall_pattern", "反復処理・停止条件・最大回数", '''
def recall_pattern(state, W, order, max_sweeps=20):
    """hopfield_update の掃引を、反転が 0 になるまで（最大 max_sweeps 回）くり返す。戻り値は辞書：

    {"state": 最後の状態, "sweeps": 行った掃引の回数（反転 0 の最後の掃引も数える）, "converged": 反転 0 の掃引があったか}
    max_sweeps が 1 未満なら ValueError。引数は書きかえない。
    """
    # TODO 1：max_sweeps を確かめる
    # TODO 2：掃引をくり返し、反転が 0 なら止める
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "止まる条件は 2 つ：反転が 0 になった（収束）か、回数の上限に達した（収束しなかった）。",
        "覚えたパターンそのものから始めると、1 回目の掃引で反転 0 → sweeps=1、converged=True。",
        "上限で止まったときは converged=False です。無限ループにならないように上限を必ず守ります。",
    )
    md(CHECK)
    code('''
if route("C"):
    W1 = [[0.0 if i == j else P1[i] * P1[j] / 4 for j in range(4)] for i in range(4)]
    check("recall_pattern：覚えたパターンからはすぐ止まる", recall_pattern, (P1, W1, [0, 1, 2, 3]), {"state": P1, "sweeps": 1, "converged": True})
    check("recall_pattern：1 つ違う状態から思い出す", recall_pattern, ([1, 1, 1, 1], W1, [0, 1, 2, 3]), {"state": P1, "sweeps": 2, "converged": True})
    check("recall_pattern：上限 1 回では収束を確認できない", recall_pattern, ([1, 1, 1, 1], W1, [0, 1, 2, 3], 1), {"state": P1, "sweeps": 1, "converged": False})
''')
    task(2, "E3-C-5 hamming_distance", "ハミング距離・類似度", '''
def hamming_distance(a, b):
    """同じ長さの 2 つのパターンで、値が違う位置の数。長さが違えば ValueError"""
    # TODO：長さを確かめ、違う位置を数える
    raise NotImplementedError("学生実装課題")
''')
    hints("位置ごとに比べて、違えば 1 を足します。", "[1, −1, 1] と [1, 1, −1] は 2。", "0 なら完全に一致（思い出せた）。N なら全部が反転したパターン（これも Hopfield では安定なことがある）。")
    md(CHECK)
    code('''
if route("C"):
    check("hamming_distance：2 か所違う", hamming_distance, ([1, -1, 1], [1, 1, -1]), 2)
    check_raises("hamming_distance：長さが違う", hamming_distance, ([1, -1], [1]))
''')
    q = experiment(b, "C-1", "ノイズのあるパターンからの記憶の回復",
                   "4 つの図形（T・L・X・O、5×5）を覚えさせ、10% の画素を反転した入力から思い出す過程を、画像・エネルギー・反転の数で見る",
                   "何回の掃引で止まる？ エネルギーは毎回下がる？",
                   "入力のノイズ（seed）", "N=25、非同期の順序は seed 固定の並べかえ、最大 20 掃引",
                   ["思い出す過程で、エネルギーと反転の数はどう変わったか", "正しく思い出せなかった場合、どんな状態に落ち着いたか"])
    code('''
if route("C"):
    PATS = snndata.hopfield_patterns(("T", "L", "X", "O"))
    try:
        WH = build_hopfield_weights(list(PATS.values()))
        noisy = snndata.flip_noise(PATS["T"], 0.1, seed=1)
        tr = snnmodels.recall_trace(noisy, WH, snndata.random_order(25, seed=2), hopfield_update, hopfield_energy)
        dists = [hamming_distance(s, PATS["T"]) for s in tr["states"]]
    except NotImplementedError:
        print("[スキップ] Route C の関数が未実装です")
    else:
        snnviz.show_images({f"掃引 {k}（距離 {d}）": s for k, (s, d) in enumerate(zip(tr["states"], dists))}, (5, 5), title="C-1：思い出す過程（T）")
        print("エネルギー:", [round(e, 3) for e in tr["energies"]], "／ 反転の数:", tr["flips"])
''')
    think(b, q)
    q = experiment(b, "C-2", "ノイズの割合と回復率",
                   "ノイズの割合を変え、正しく思い出せた（ハミング距離 0）割合を調べる", "何 % のノイズまで思い出せる？",
                   "ノイズの割合（0%〜50%）", "4 つの図形、各条件 20 回（seed 固定）",
                   ["回復率が急に下がるのは何 % あたりか", "50% のノイズ（ほぼランダム）では、どんな状態に落ち着いたか"])
    code('''
if route("C"):
    try:
        WH = build_hopfield_weights(list(PATS.values()))
        rows = []
        trials = 10 if QUICK else 30
        for rate in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
            ok = 0
            for k in range(trials):
                name = list(PATS)[k % 4]
                r = recall_pattern(snndata.flip_noise(PATS[name], rate, seed=100 + k), WH, snndata.random_order(25, seed=k))
                ok += hamming_distance(r["state"], PATS[name]) == 0
            rows.append([rate, f"{ok / trials:.0%}"])
    except NotImplementedError:
        print("[スキップ] Route C の関数が未実装です")
    else:
        snnviz.table(rows, ["ノイズの割合", "完全に思い出せた割合"])
''')
    think(b, q)
    q = experiment(b, "C-3", "覚えるパターンの数と回復の性能",
                   "覚えるパターンの数を増やし、似たパターン（T と 十・I）を含めると、回復がどう変わるかを見る", "何個まで覚えられる？",
                   "覚えるパターン（1〜6 個）", "ノイズ 10%、各パターン 5 回",
                   ["パターンを増やしたとき、どのパターンから失敗したか。重なりの大きい図形との関係は",
                    "覚えていない状態（偽のアトラクター）に落ち着いた例はあったか"])
    code('''
if route("C"):
    names_all = ["T", "L", "X", "O", "十", "I"]
    rows = []
    try:
        for k in range(1, 7):
            pats = snndata.hopfield_patterns(tuple(names_all[:k]))
            WH = build_hopfield_weights(list(pats.values()))
            ok = total = stuck_other = 0
            for name, p in pats.items():
                for s in range(5):
                    r = recall_pattern(snndata.flip_noise(p, 0.1, seed=s), WH, snndata.random_order(25, seed=s))
                    total += 1
                    ok += hamming_distance(r["state"], p) == 0
                    stuck_other += min(hamming_distance(r["state"], q) for q in pats.values()) > 0
            rows.append([k, ",".join(pats), f"{ok / total:.0%}", f"{stuck_other / total:.0%}"])
    except NotImplementedError:
        print("[スキップ] Route C の関数が未実装です")
    else:
        snnviz.table(rows, ["パターンの数", "覚えた図形", "完全に思い出せた", "どの図形でもない状態に落ち着いた"])
''')
    think(b, q)
    q = experiment(b, "C-4", "エネルギーの変化と、同期更新の振動",
                   "非同期の更新でエネルギーが増えないことを確かめ、同期更新（教員提供の比較用）では振動が起こる例を見る",
                   "非同期でエネルギーが増えることはある？ 同期では？", "更新の方式（非同期／同期）",
                   "2 ニューロンの例と、5×5 の図形",
                   ["非同期の更新でエネルギーが増えない理由を、対称・自己結合なしの条件と結びつけて説明する（式の導出は不要）",
                    "同期更新で振動したのはなぜか"])
    code('''
if route("C"):
    def sync_update(state, W):
        """比較用（教員提供）：全員の局所場を先に計算して、同時に更新する（h=0 なら今の値のまま）"""
        import numpy as np
        h = np.array(W) @ np.array(state, dtype=float)
        return [int(np.sign(hv)) if hv != 0 else s for hv, s in zip(h, state)]
    s = [1, -1]
    print("同期更新の状態の列:", [s := sync_update(s, W2) for _ in range(4)])
    try:
        tr = snnmodels.recall_trace(snndata.flip_noise(PATS["X"], 0.3, seed=4), build_hopfield_weights(list(PATS.values())),
                                    snndata.random_order(25, seed=4), hopfield_update, hopfield_energy)
    except NotImplementedError:
        print("[スキップ] Route C の関数が未実装です")
    else:
        e = tr["energies"]
        print("非同期のエネルギー:", [round(v, 3) for v in e], "／ 増えた回数:", sum(1 for a, b2 in zip(e, e[1:]) if b2 > a + 1e-12))
        snnviz.plot_series({"エネルギー E(s)": e}, "掃引", "E（数学の関数）", title="C-4")
''')
    think(b, q)

    # ==================================================================
    # Route D
    # ==================================================================
    md("""
# Route D：Reservoir computing と時間的な記憶 — Reservoir Computing / Temporal Memory

**研究目的**：神経回路の内部状態のダイナミクスを使うと、入力の**過去の情報**を保持し、読み出せることを学ぶ。

**モデル**（スパイクのない小さな Echo State Network。spiking reservoir は Appendix の発展）

$$ x(t) = (1-\\alpha)\\,x(t-1) + \\alpha \\tanh\\left(W_{res}\\,x(t-1) + w_{in}\\,u(t) + b\\right), \\qquad x(-1) = 0 $$
$$ y(t) = w_{out} \\cdot x(t) + c $$

- **時刻の約束**：x(t) は、入力 u(t) を読んだ**後**の状態。$W_{res} x$ は行列とベクトルの積で、**行 i が受け手 i**（Route B の W[src][dst] とは行と列の意味が逆なので注意）。
- $W_{res}$・$w_{in}$・b は**固定**（乱数で作り、学習しない）。**学習するのは readout（$w_{out}$・c）だけ**。readout の fit（リッジ回帰）は教員提供 `snnmodels.fit_ridge`。
- α（leak rate、0 < α ≤ 1）：小さいほど状態がゆっくり変わる。
- spectral radius（$W_{res}$ の固有値の絶対値の最大）：状態に過去がどれくらい残るかの**直感的な目安**。1 より小さくするのが一般的ですが、
  **これだけで Echo State Property（入力が同じなら初期状態の影響が消えていく性質）が保証されるわけではありません**。固有値の計算は教員提供（必修ではない）。

**遅延記憶課題（delayed recall）**：時刻 t の状態 x(t) から、k ステップ前の入力 u(t−k) を当てる。
- 目標値 target(t) = u(t − k)。**t < k には目標値がない**（None）。
- **washout**：最初の数ステップは初期状態（0）の影響が残るので、学習にも評価にも使わない。
- **学習区間と評価区間**：有効な時刻（t ≥ max(washout, k)）の先頭 n_train 個で readout を fit し、**残りで評価**する。評価のデータで fit しない（未来の情報・評価データの漏れを防ぐ）。
- 状態は時刻 0 から最後まで**1 本の列として続けて**計算し（区間の境目でリセットしない）、区間は時刻の番号で分けます。
- 正規化はしない（入力は −1〜1 の一様乱数）。比較の対照には、毎ステップ状態をリセットする条件（`reset_each_step=True`）も使います。
""")
    task(2, "E3-D-1 reservoir_step", "行列とベクトルの積・非線形変換・leak", '''
def reservoir_step(x, u, W_res, w_in, alpha, bias):
    """1 ステップの更新：x_new[i] = (1 − alpha)·x[i] + alpha·tanh( Σ_j W_res[i][j]·x[j] + w_in[i]·u + bias[i] )

    x : 前の状態（長さ N）、u : 今の入力（数）、W_res : N 行 N 列（行 i が受け手 i）、w_in・bias : 長さ N
    alpha が 0 < alpha <= 1 でない、または長さ・形が合わなければ ValueError。新しいリストを返す。引数は書きかえない。
    """
    # TODO 1：alpha と形を確かめる
    # TODO 2：各 i について、行列とベクトルの積・入力・バイアスを足して tanh を通す（math.tanh）
    # TODO 3：前の状態と混ぜる（leak）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "式の中の x はすべて「前の状態」です。新しい状態は別のリストに作ります（途中で x を書きかえると、次の i の計算が変わってしまいます）。",
        "行 i の重みと前の状態の内積 Σ_j W_res[i][j]·x[j] を求めます。行と列を逆にしないこと。",
        "W_res がすべて 0、alpha=1、x=0 なら x_new[i] = tanh(w_in[i]·u + bias[i])。alpha=0.5 なら前の状態と半分ずつ混ざります。",
    )
    md(CHECK)
    code('''
if route("D"):
    check("reservoir_step：再帰なし・alpha=1", reservoir_step, ([0.0, 0.0], 1.0, [[0.0, 0.0], [0.0, 0.0]], [1.0, -1.0], 1.0, [0.0, 0.0]),
          predicate=lambda r: snncheck.close(r, [math.tanh(1.0), math.tanh(-1.0)]))
    check("reservoir_step：再帰の向き（行 i が受け手）・alpha=0.5", reservoir_step, ([1.0, 2.0], 0.0, [[0.0, 0.5], [0.0, 0.0]], [0.0, 0.0], 0.5, [0.0, 0.0]),
          predicate=lambda r: snncheck.close(r, [0.5 + 0.5 * math.tanh(1.0), 1.0]))
    check("reservoir_step：バイアス", reservoir_step, ([0.0], 0.0, [[0.0]], [0.0], 1.0, [0.3]), predicate=lambda r: snncheck.close(r, [math.tanh(0.3)]))
    check_raises("reservoir_step：alpha=0", reservoir_step, ([0.0], 1.0, [[0.0]], [1.0], 0.0, [0.0]))
''')
    task(2, "E3-D-2 collect_reservoir_states", "反復的な状態更新・時系列の記録", '''
def collect_reservoir_states(inputs, W_res, w_in, alpha, bias, reset_each_step=False):
    """入力の列 u(0)…u(T−1) を順に与え、各時刻の状態 x(0)…x(T−1) のリスト（T 個、それぞれ新しいリスト）を返す

    x(−1) は 0 のベクトル。x(t) = reservoir_step(x(t−1), u(t), …)。
    reset_each_step=True なら、毎ステップ、前の状態を 0 に戻してから更新する（記憶のない対照条件）。引数は書きかえない。
    """
    # TODO 1：0 のベクトルから始める
    # TODO 2：各時刻の入力で状態を更新し、記録する（reset_each_step の場合を分ける）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "前の時刻の状態を変数に持ち、毎時刻 reservoir_step で次の状態を作って記録します。",
        "記録するのは「入力 u(t) を読んだ後の状態」です。入力より 1 つずれた状態を記録しないように。",
        "W_res=[[0.5]]、w_in=[1]、alpha=1、入力 [1, 0, 0] なら x(0)=tanh(1)、x(1)=tanh(0.5·x(0))、…。リセットありなら x(1)=0。",
    )
    md(CHECK)
    code('''
if route("D"):
    x0_ = math.tanh(1.0); x1_ = math.tanh(0.5 * x0_)
    check("collect_reservoir_states：1 ニューロン", collect_reservoir_states, ([1.0, 0.0, 0.0], [[0.5]], [1.0], 1.0, [0.0]),
          predicate=lambda r: snncheck.close(r, [[x0_], [x1_], [math.tanh(0.5 * x1_)]]))
    check("collect_reservoir_states：毎ステップのリセット", collect_reservoir_states, ([1.0, 0.0, 0.0], [[0.5]], [1.0], 1.0, [0.0], True),
          predicate=lambda r: snncheck.close(r, [[x0_], [0.0], [0.0]]))
''')
    task(2, "E3-D-3 build_delay_targets", "添字の対応・境界条件", '''
def build_delay_targets(inputs, delay):
    """遅延記憶課題の目標値：target[t] = inputs[t − delay]（t >= delay）、t < delay は None。長さは inputs と同じ

    delay が 0 以上の整数でなければ ValueError。引数は書きかえない。
    """
    # TODO：時刻ごとに、delay だけ前の入力（なければ None）を並べる
    raise NotImplementedError("学生実装課題")
''')
    hints("時刻 t の目標は「delay ステップ前の入力」です。", "[10, 20, 30, 40]、delay=2 → [None, None, 10, 20]。", "delay=0 なら入力そのもの。添字が 1 つずれる誤りに注意。")
    md(CHECK)
    code('''
if route("D"):
    check("build_delay_targets：delay=2", build_delay_targets, ([10, 20, 30, 40], 2), [None, None, 10, 20])
    check("build_delay_targets：delay=0", build_delay_targets, ([10, 20], 0), [10, 20])
    check_raises("build_delay_targets：負の delay", build_delay_targets, ([10, 20], -1))
''')
    task(2, "E3-D-4 split_train_test", "学習区間・評価区間・washout・漏れの防止", '''
def split_train_test(n_steps, washout, delay, n_train):
    """有効な時刻（start = max(washout, delay) から n_steps−1 まで）を、先頭の n_train 個（学習）と残り（評価）に分ける

    戻り値 (学習の時刻のリスト, 評価の時刻のリスト)。2 つは重ならず、どちらも時刻の小さい順。
    n_train が 1 未満、または評価の時刻が 1 つも残らないなら ValueError。
    """
    # TODO 1：有効な時刻の範囲を求める
    # TODO 2：先頭の n_train 個と残りに分ける（評価が残ることを確かめる）
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "washout の間（初期状態の影響）と、delay より前（目標値がない）の両方を除きます。だから start は 2 つの大きいほう。",
        "時刻の順に、前を学習・後ろを評価にします（未来のデータで学習しない）。",
        "n_steps=10、washout=2、delay=3、n_train=4 → 学習 [3, 4, 5, 6]、評価 [7, 8, 9]。",
    )
    md(CHECK)
    code('''
if route("D"):
    check("split_train_test：delay が washout より大きい", split_train_test, (10, 2, 3, 4), ([3, 4, 5, 6], [7, 8, 9]))
    check("split_train_test：washout が大きい", split_train_test, (10, 5, 1, 2), ([5, 6], [7, 8, 9]))
    check_raises("split_train_test：評価が残らない", split_train_test, (10, 2, 3, 7))
''')
    task(2, "E3-D-5 predict_readout", "線形の読み出し・内積", '''
def predict_readout(states, w_out, c):
    """各時刻の予測 y(t) = Σ_i w_out[i]·states[t][i] + c のリスト。状態の長さと w_out の長さが違えば ValueError"""
    # TODO：各時刻の状態と w_out の内積に c を足す
    raise NotImplementedError("学生実装課題")
''')
    hints("各時刻ごとに内積を計算します。", "states=[[1, 2], [0, 1]]、w_out=[0.5, −1]、c=0.25 → [−1.25, −0.75]。", "readout は「状態の線形和」なので、非線形の記憶は状態の中にしかありません。")
    md(CHECK)
    code('''
if route("D"):
    check("predict_readout：2 時刻", predict_readout, ([[1.0, 2.0], [0.0, 1.0]], [0.5, -1.0], 0.25), predicate=lambda r: snncheck.close(r, [-1.25, -0.75]))
    check_raises("predict_readout：長さが違う", predict_readout, ([[1.0, 2.0]], [0.5], 0.0))
''')
    q = experiment(b, "D-1", "再帰結合の有無と、過去の入力の予測",
                   "遅延 k=3 の課題で、現在の入力だけ・明示的な履歴（delay line）・再帰のない回路・状態を毎回リセットする回路・reservoir を比べる",
                   "再帰のない回路は過去を当てられる？ delay line と reservoir はどちらがよい？",
                   "モデル（特徴量の作り方）",
                   "入力 [−1, 1] の一様乱数 600 ステップ、washout 50、学習 300 ステップ、評価は残り、N=50、alpha=1、seed 固定",
                   ["再帰のない回路・毎回リセットする回路で評価の R² が低いのはなぜか",
                    "delay line は過去の入力をそのまま保存する。記憶のコスト（保存する値の数）と性能を reservoir と比べる",
                    "reservoir が delay line より悪くても、それは失敗か。この実験で何が分かったか"])
    code('''
if route("D"):
    U = snndata.delay_task_series(600, seed=1)
    K, WASH, NTR = 3, 50, 300
    P = snndata.reservoir_parameters(50, spectral_radius=0.9, seed=2)
    P0 = snndata.reservoir_parameters(50, spectral_radius=0.0, seed=2)
    rows = []
    try:
        feats = {
            "現在の入力だけ [u(t)]（記憶 1 値）": [[u] for u in U],
            "delay line [u(t)…u(t−10)]（記憶 11 値）": snnmodels.delay_line_features(U, 10),
            "再帰なし（N=50、spectral radius 0）": collect_reservoir_states(U, P0["W_res"], P0["w_in"], 1.0, P0["bias"]),
            "reservoir・毎ステップリセット": collect_reservoir_states(U, P["W_res"], P["w_in"], 1.0, P["bias"], True),
            "reservoir（N=50、spectral radius 0.9）": collect_reservoir_states(U, P["W_res"], P["w_in"], 1.0, P["bias"]),
        }
        for name, F in feats.items():
            r = snnmodels.run_delay_task(F, U, K, WASH, NTR, build_delay_targets, split_train_test, predict_readout)
            rows.append([name, f"{r['r2_train']:.3f}", f"{r['r2_test']:.3f}", r["n_train"], r["n_test"]])
    except NotImplementedError:
        print("[スキップ] Route D の関数が未実装です"); rows = []
    if rows:
        snnviz.table(rows, ["特徴量", "学習の R²", "評価の R²", "学習の時刻の数", "評価の時刻の数"])
''')
    think(b, q)
    q = experiment(b, "D-2", "遅延 k と記憶の性能（memory curve）",
                   "遅延 k を 0〜15 に変えて、評価の R² がどう下がるかを、reservoir と delay line で比べる", "何ステップ前まで当てられる？",
                   "遅延 k（0〜15）", "D-1 と同じ入力・reservoir・区間（k ごとに有効な時刻が変わる）",
                   ["reservoir の R² が下がり始める k はいくつか。状態の時定数（alpha・spectral radius）と関係づける",
                    "delay line（k_max=10）が k=11 以上で急に悪くなるのはなぜか"])
    code('''
if route("D"):
    try:
        Fres = collect_reservoir_states(U, P["W_res"], P["w_in"], 1.0, P["bias"])
        Fdl = snnmodels.delay_line_features(U, 10)
        ks = list(range(0, 16, 1 if not QUICK else 3))
        curve = {"reservoir": [], "delay line（k_max=10）": []}
        for k in ks:
            curve["reservoir"].append(snnmodels.run_delay_task(Fres, U, k, WASH, NTR, build_delay_targets, split_train_test, predict_readout)["r2_test"])
            curve["delay line（k_max=10）"].append(snnmodels.run_delay_task(Fdl, U, k, WASH, NTR, build_delay_targets, split_train_test, predict_readout)["r2_test"])
    except NotImplementedError:
        print("[スキップ] Route D の関数が未実装です")
    else:
        snnviz.plot_series({n: (ks, v) for n, v in curve.items()}, "遅延 k", "評価の R²", title="D-2：memory curve")
''')
    think(b, q)
    q = experiment(b, "D-3", "reservoir の大きさ・再帰の強さと性能",
                   "ニューロンの数 N と spectral radius を変え、遅延 k=5 の評価の R² と、状態の記憶量（N 個の値）を比べる",
                   "N を大きくすると性能は上がる？ spectral radius を 1 より大きくすると？",
                   "N（20・50・100）、spectral radius（0.3・0.9・1.2）", "k=5、alpha=1、D-1 と同じ入力と区間",
                   ["性能と、状態の記憶量（N）・readout の重みの数（N+1）の関係", "spectral radius が大きすぎる・小さすぎると何が起きたか"])
    code('''
if route("D"):
    rows = []
    try:
        for n in (20, 50, 100) if not QUICK else (20, 50):
            for sr in (0.3, 0.9, 1.2):
                p = snndata.reservoir_parameters(n, spectral_radius=sr, seed=3)
                F = collect_reservoir_states(U, p["W_res"], p["w_in"], 1.0, p["bias"])
                r = snnmodels.run_delay_task(F, U, 5, WASH, NTR, build_delay_targets, split_train_test, predict_readout)
                rows.append([n, sr, f"{r['r2_test']:.3f}", n, n + 1])
    except NotImplementedError:
        print("[スキップ] Route D の関数が未実装です"); rows = []
    if rows:
        snnviz.table(rows, ["N", "spectral radius", "評価の R²（k=5）", "状態の値の数", "readout の重みの数"])
''')
    think(b, q)
    q = experiment(b, "D-4", "内部状態の可視化：1 回のパルスの後に何が残るか",
                   "時刻 5 に 1 回だけ入力（パルス）を与え、その後の状態（いくつかのニューロン）と状態の大きさ（ノルム）がどう減っていくかを見る",
                   "再帰が強いほど、パルスの影響は長く残る？", "spectral radius（0.5・0.95）",
                   "N=30、alpha=1、40 ステップ、パルスの大きさ 1",
                   ["パルスの影響が残る時間と spectral radius の関係", "これは「回路の中に過去の情報が残る」ことの直接の観察である。readout の性能（D-1・D-2）と結びつけて説明する"])
    code('''
if route("D"):
    pulse = snndata.pulse_current(40, 5, 1, 1.0)
    series = {}
    try:
        for sr in (0.5, 0.95):
            p = snndata.reservoir_parameters(30, spectral_radius=sr, seed=4, bias_scale=0.0)
            S = collect_reservoir_states(pulse, p["W_res"], p["w_in"], 1.0, p["bias"])
            series[f"spectral radius {sr}：状態のノルム"] = [math.sqrt(sum(v * v for v in s)) for s in S]
            for i in (0, 1):
                series[f"sr {sr}：ニューロン {i}"] = [s[i] for s in S]
    except NotImplementedError:
        print("[スキップ] Route D の関数が未実装です")
    else:
        snnviz.plot_series(series, "時刻", "状態", title="D-4：パルスの後の内部状態")
''')
    think(b, q)
