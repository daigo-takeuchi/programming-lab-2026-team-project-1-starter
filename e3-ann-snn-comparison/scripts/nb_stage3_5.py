"""Notebook の Stage 3（研究課題）・Stage 4（比較と考察）・Stage 5（独自研究）・Appendix（発展）。
build_notebook.py から呼ぶ（教員用、配布しない）。**完成解答を書かない**（TODO は日本語の手順だけ）"""


def build(b):
    md, code, task, hints, stage = b.md, b.code, b.task, b.hints, b.stage
    TEACHER, CHECK, THINK, WRITE = b.TEACHER, b.CHECK, b.THINK, b.WRITE

    # ==================================================================
    # Stage 3
    # ==================================================================
    stage("Stage 3：研究課題（Research Questions）", """
E3 全体の研究課題の候補です。**全部に答える必要はありません。** 共通 Core に対応する RQ（RQ1〜RQ3・RQ5・RQ6・RQ9・RQ10 の一部）と、
選んだルートに対応する RQ を中心に取り組みます。

| RQ | 問い | 主な場所 |
| --- | --- | --- |
| RQ1 | ANN と SNN では、情報の表し方と計算の仕方がどう違うか | 0.1 節、C1、Stage 4 |
| RQ2 | 発火回数が同じでも、スパイクのタイミングで違う情報を表せるか | C2、C3、Route A |
| RQ3 | 密な表現と疎なイベント列では、必要な記憶量がどう違うか | C2、Route B（B3） |
| RQ4 | 結合の表し方と発火率によって、計算量はどう変わるか | Route B（B1・B2・B4） |
| RQ5 | スパイクのパターンをキーにした LUT による情報処理の利点と制約は何か | C3、C4、Route A（A1〜A4） |
| RQ6 | 再帰結合を持つ回路は、過去の情報をどのように保持するか | C5、Route C、Route D（D-1・D-4） |
| RQ7 | 内部状態を読み出すことで、現在の入力だけでは解けない課題を解けるか | Route D（D-1・D-2） |
| RQ8 | 内部状態のダイナミクスは、回路の構造やパラメータでどう変わるか | C5、Route C（C-3・C-4）、Route D（D-3） |
| RQ9 | ANN と SNN の性能を比べるには、どんな指標が必要か | C4、Route A（A4）、Stage 4 |
| RQ10 | どんな条件なら、SNN が計算資源や消費エネルギーの面で有利になり得るか（**この Notebook では消費エネルギーは測らない**） | Route B、Stage 4 |

| ルート | 中心の RQ |
| --- | --- |
| A | RQ2・RQ5・RQ9 |
| B | RQ3・RQ4・RQ10 |
| C | RQ6・RQ8 |
| D | RQ6・RQ7・RQ8 |

**2 種類の「変換」を区別する**：
- **層方向の変換（状態を持たない）**：典型的なフィードフォワード ANN（DNN を含む）は、入力 u を層ごとに $h^{l+1} = f(W^{l} h^{l} + b^{l})$ と変換し、最後の層を出力にします。
  l は**層の番号で、時間ではありません**。同じ入力にはいつも同じ出力を返し、前の入力の記憶（内部状態）を持ちません（1.1 節の 2 層の例）。
- **時間方向の状態更新（状態を持つ）**：内部状態 x(t) を時刻ごとに更新するモデルは、次の形で書けます。
$$ x(t+1) = F(x(t), u(t)), \\qquad y(t) = G(x(t)) $$

| モデル | 状態（データ構造） | 更新（アルゴリズム） | この教材 |
| --- | --- | --- | --- |
| フィードフォワード ANN・DNN | **なし**（層ごとの活性値はその入力のためだけの途中結果） | 層ごとの行列積と活性化。深い層ほど組み合わせた特徴（階層的な特徴表現） | 1.1 節（`ann_forward`、2 層の例） |
| 再帰型 ANN（RNN など） | 隠れ状態のベクトル（連続値） | 前の隠れ状態と入力から次の状態（この教材では実装しない） | 説明のみ |
| Hopfield ネットワーク | ±1 の集団状態 | 非同期の符号の更新。エネルギー（**数学の関数**）が下がり、アトラクターに落ち着く | Route C |
| LIF 型 SNN | 膜電位とスパイクのイベント | 漏れのある積分・閾値・リセット・シナプスの伝達 | Stage 1A、C5、Route B |
| Reservoir computing（ESN・LSM） | 入力の履歴に依存する内部状態 | 固定した再帰回路の更新。**学習するのは読み出しだけ** | Route D |
| Manifesto 型の LUT の変換 | 潜時ベクトル | 比較 → 番号 → 表の行の和（表の値は与えたもので、この教材では学習しない） | Stage 1B、Route A、A.4（くり返すと状態遷移） |

- これらは**排他的な分類ではありません**。DNN にも再帰型（RNN）があり、SNN にもフィードフォワード型と再帰型があります。Hopfield ネットワークと Reservoir computing は、SNN でなくても（スパイクのない回路でも）作れます。
- Manifesto の Fig. 5 の l は「層」または「同じ層の次の周期」です。周期として読む場合は時間方向の状態更新（A.4 の Recurrent LUT）になります。
""")
    md(WRITE + "\n\n**チームの研究課題**：選んだルート（　）／取り組む RQ（　）／その理由（　）")

    # ==================================================================
    # Stage 4
    # ==================================================================
    stage("Stage 4：比較と考察", """
選んだルートにかかわらず、次のことを**自分たちの実験の結果にもとづいて**説明できるようにします。
「SNN は脳に似ているから優れている」という考察は避けましょう。SNN（や LUT）の結果が比較の相手を下回っても、理由を正しく分析できていれば評価します。
""")
    md("""
## 4.1 時間計算量（典型的な形）

| 処理 | 入力の大きさ | 時間計算量 | 注意 |
| --- | --- | --- | --- |
| ANN 1 層 `ann_forward` | 入力 N、出力 D | O(N·D) | 乗算と加算がそれぞれ N·D 回 |
| LIF 1 ステップ `lif_step` | — | O(1) | N ニューロン・T ステップなら O(T·N) |
| 密な表 → イベント列 `dense_to_events` | T、N | O(T·N) | 0 のマスもすべて調べる |
| イベント列 → 密な表 `events_to_dense` | K、T、N | O(T·N + K) | 表を 0 で作る分が T·N |
| 順序の署名 `temporal_signature` | K、N | O(K + N log N) | 並べかえの分 |
| 単一の LUT `latency_transform` | C、D | O(C + D) | 比較 C 回 ＋ D 個の値の**行のコピー**（参照は O(1) でも、読み出す値は D 個） |
| 複数の LUT `multi_lut_transform` | L、C、D | O(L·(C + D)) | **LUT の計算全体を O(1) とは言えない** |
| 辞書で署名を検索 | キーの長さ | 平均 O(キーの長さ) | キーを作る・ハッシュ値を計算する・辞書を作る分も必要 |
| 伝達（Route B） | T、N、E、K | O(T·N²)／O(T·E)／Σ d_out | シミュレーション全体には状態の更新 O(T·N) なども加わる |
| Hopfield（Route C） | N、P | 重みの作成 O(P·N²)、1 掃引 O(N²)、エネルギー O(N²) | 掃引の回数は入力しだい |
| Reservoir（Route D） | T、N | 状態の列 O(T·N²)、readout の fit O(T·N² + N³) | 予測は O(T·N) |

**実測した時間と理論の計算量は別のものです。** 小さな実験の結果から、漸近的な計算量を「証明」したとは言えません。

## 4.2 領域計算量（記憶する量）

| 記憶するもの | 量 | 例 |
| --- | --- | --- |
| 入力・出力 | O(N)・O(D) | 潜時ベクトル、出力ベクトル |
| 重み（ANN） | O(N·D) | 全結合層の W と b |
| LUT | O(L·2^C·D) ＋ anchor O(L·C) | C を 1 増やすと表は 2 倍（**指数関数的に増える**） |
| 膜電位・内部状態（今の値だけ） | O(N) | LIF の v、ESN の x |
| 状態の履歴（全ステップ） | O(T·N) | 図を描くために全部残すと増える |
| 結合（密な行列／隣接リスト） | O(N²)／O(E) | Route B |
| スパイク（密な表／イベント列） | O(T·N)／O(K) | C2 |
| 作業用の配列 | 処理による | 署名の辞書、イベントのキュー |

- **理論の要素の数**と、**Python のオブジェクトの実際のメモリ**は違います。`sys.getsizeof`（Python のオブジェクト 1 個の大きさ）、
  NumPy の `nbytes`（配列のデータ部分）、`tracemalloc`（Python が確保したメモリの最大）は、それぞれ別のものを測ります（`snnbench`）。
- GPU のメモリ（VRAM）やライブラリの内部のメモリは、この Notebook では測っていません。

## 4.3 時間と記憶のトレードオフ（Manifesto の Fig. 2 の論点）

原典は、ANN を「処理が多く・記憶の帯域が大きい」、SNN（LUT）を「保存する記憶は大きいが、1 回の計算で使うのはごく一部で、処理が少ない」と位置づけます。
C4・A1・A4 の表で、**乗算・加算・比較・参照の回数、1 回で読む値の数、保存する値の数、実行時間**を並べて、この主張がどこまで自分たちの実験で確かめられたか、
確かめられなかったかを書きましょう。**LUT の方式がいつも速い・いつも省メモリになるという結果を期待して条件を調整しないでください。**
- 固定の大きさの表（原典の方式：2^C 行をすべて確保）と、登録したキーだけを持つ辞書（疎な LUT：教育上の拡張、C2・A4）は別のデータ構造です。
""")
    md("""
## 4.4 省エネルギー性について言えること・言えないこと

次の 7 つを区別します。この Notebook で**測ったのは 1〜5 だけ**です。

| # | 指標 | この Notebook |
| --- | --- | --- |
| 1 | 理論的な演算の回数 | 数えた（C4・A4・B1） |
| 2 | スパイクイベントの数 | 数えた（C2・B2） |
| 3 | シナプスイベントの処理の数 | 数えた（Route B） |
| 4 | メモリの読み書きの推定量 | 理論式で見積もった（「1 回で読む値」） |
| 5 | 実行時間 | Python で測った（実装と環境に依存） |
| 6 | 実測の消費電力 | **測っていない** |
| 7 | 実測の消費エネルギー | **測っていない** |

- **演算の回数が減っても、消費エネルギーが同じだけ減るとは限りません。** メモリの読み書きやデータの転送のコストが大きいことが多く、比較・加算・乗算・表の参照のコストはハードウェアで違います。
- **SNN を GPU で動かしても、自動的に省エネルギーにはなりません。** スパイクの処理を密なテンソルの計算として実装すると、疎さがハードウェア上の効率につながらないことがあります。
- 一般の CPU・GPU と、専用のニューロモルフィック・ハードウェア（Intel Loihi、IBM TrueNorth、SpiNNaker など）は別のものです。この課題では実機を使いません。
- **原典の主張の区別**：「AI モデルを LUT 型に変換すると千倍の改善が見込める」は**著者の提案・見通し**（Abstract の promise）です。容量 N!・m^N は**理論**、
  文字予測の実験（著者のノートパソコン、特定の条件）は**原典の実験**です。**この Notebook の学生の実験で、千倍規模の改善や省エネルギーを実証したとは言えません。**
""")
    md(TEACHER + "　**任意：仮想コストモデル**（必修ではない）。コスト = Σ 係数 × 回数。係数は**仮定した値（任意単位）**で、ジュールではありません。係数を変えると、どちらが「安い」かが入れかわることを確かめます。")
    code('''
ann = snnmodels.ann_layer_counts(256, 256)
lut = snnmodels.lut_transform_counts(16, 10, 256)
scenarios = {
    "演算だけ重い（乗算 4・加算 1・比較 1・読む値 0）": {"乗算": 4, "加算": 1, "比較": 1, "比較（ReLU）": 1, "1 回で読む値": 0},
    "メモリの読み出しが重い（読む値 20）": {"乗算": 4, "加算": 1, "比較": 1, "比較（ReLU）": 1, "1 回で読む値": 20},
    "保存も含める（保存する値 0.01）": {"乗算": 4, "加算": 1, "比較": 1, "比較（ReLU）": 1, "1 回で読む値": 20, "保存する値": 0.01, "パラメータ": 0.01},
}
rows = [[name, f"{snnmodels.cost_model(ann, c):,.0f}", f"{snnmodels.cost_model(lut, c):,.0f}"] for name, c in scenarios.items()]
snnviz.table(rows, ["係数の仮定（任意単位）", "ANN 1 層（256→256）", "LUT（L=16, C=10, D=256）"])
print("※ 仮想コスト（任意単位）。実測の消費エネルギーではない。ANN の MAC と LUT の加算、スパイクの数とシナプスの加算の回数を混同しないこと")
''')
    md("""
## 4.5 ANN と SNN（LUT）の公平な比較のためのチェックリスト

比較するときは、次を書き出してから結論を出します（A4・B4・D-1 など）。

- 同じ課題か／同じ入力の情報を使っているか／入力の時間の窓は同じか／出力の定義・評価の方法は同じか
- パラメータの数・内部状態の数・学習する重みの数・使ったデータの量
- 推論の処理の量・学習の処理の量・データの変換（エンコード・デコード）の時間

**時間の情報を与えていない基準（発火回数だけ）が、時間符号の課題で失敗しても、それは ANN 一般の能力不足ではありません**（潜時ベクトルを入力にした通常の分類器は区別できる）。
「違う情報を入力したモデルどうしの比較」と「同じ情報を違う表現で処理するモデルどうしの比較」を区別しましょう。巨大な DNN や Transformer は学習させません。
""")
    md(THINK + """

1. ANN と SNN（LIF・Manifesto 型）で、扱う情報の表現はどう違ったか（データ構造の言葉で）
2. スパイクのタイミング（潜時・順序）にはどんな意味があったか。発火回数との違いは
3. 神経回路の内部状態とは何か。どの実験で、それが結果に影響したか
4. 密な表現と疎な表現、行列演算とイベント処理の違いを、計算量と実測の両方で説明する
5. 機能（正解率・回復率・R²）と、時間・記憶のトレードオフ
6. 省エネルギー性について、自分たちの実験から**言えること**と**言えないこと**
""")
    md(WRITE + "\n\n（上の 1〜6 について、自分たちの実験の数値を引用して書く）")
    md(TEACHER + "　**進み具合と unittest**。必須の課題（共通 Core と選んだルート）の実装の状況と、tests/ の unittest を**今のカーネルの関数**で実行します。"
       "コマンドでは `python -m unittest discover -s tests`（保存した Notebook の関数）。提出前は `E3_FINAL_ROUTES=A python -m unittest discover -s tests` で、選んだルートの未実装を失敗として数えます。")
    code('''
snncheck.progress(globals(), SELECTED_ROUTES)
RESULT = snncheck.run_tests(globals())
summary()
''')

    # ==================================================================
    # Stage 5
    # ==================================================================
    stage("Stage 5：独自研究（Independent Research）— 全員必須", """
選んだルートに関係する**小さな追加の実験**を、自分たちで計画して行います。大学院の研究のような新しさは求めませんが、
**Notebook のセルをそのまま実行しただけでは独自研究になりません**（何かを自分で決めて変える）。

| 項目 | 書くこと |
| --- | --- |
| 研究の仮説 | 「〇〇を大きくすると、△△は□□になる。なぜなら…」 |
| 変える変数 | 1〜2 個 |
| 比較の相手 | 何と比べるか（基準のモデル・条件） |
| 評価の指標 | 正解率・R²・回復率・演算の回数・記憶量・実行時間 など |
| 実験の条件 | 固定するもの・seed・くり返しの回数 |
| 結果 | 表・図 |
| 結果の解釈 | 仮説は支持されたか。されなかったなら、なぜか。次に何を確かめるか |

**テーマの例**：LIF の時定数と記憶／スパイクのタイミングのノイズへの強さ／発火順序と表現の数／LUT の量子化の幅と識別の性能／
発火率と疎なイベントの処理の量／結合の密度と記憶量／Hopfield の覚えるパターンの数と回復の性能／reservoir の大きさと過去の入力の読み出し／
再帰結合の強さと内部状態／CPU・GPU での小さな神経回路のシミュレーション（任意）
""")
    md(WRITE + "\n\n**仮説**：\n\n**変える変数**：\n\n**比較の相手**：\n\n**評価の指標**：\n\n**実験の条件**：")
    code('''
# 独自研究の実験（このセルを自由に書きかえる。結果を results/ に保存する場合は snnenv.results_dir() を使う）
''')
    md(WRITE + "\n\n**結果**：\n\n**結果の解釈**：\n\n**各メンバーの貢献**：")

    # ==================================================================
    # Appendix
    # ==================================================================
    stage("Appendix：発展課題（選択・必修ではない）", """
基本の課題を終えた人向けの発展です。**チームの興味・関心や進捗に応じて取り組んでみてください。発表時点で達成した成果をまとめることができます。** 発展の課題が未実装でも、Run All と基本の課題は完了できます（[スキップ] になるだけ）。
""")
    md("""
## A.1 Izhikevich のニューロンモデル（2003）

E. M. Izhikevich, "Simple Model of Spiking Neurons," *IEEE Transactions on Neural Networks*, 14(6), 1569–1572, 2003（DOI 10.1109/TNN.2003.820440）。
膜電位 v と**回復変数 u** の 2 つの変数で、LIF より多様な発火のパターン（regular spiking・fast spiking・bursting など）を表せます（単位：v は mV、時間は ms）。

$$ v' = 0.04v^2 + 5v + 140 - u + I, \\qquad u' = a(bv - u), \\qquad v \\ge 30 \\text{ なら } v \\leftarrow c,\\ u \\leftarrow u + d $$

**この教材の数値積分（原典のプログラムにそろえる）**：1 ステップ = 1 ms。v は 0.5 ms ずつ 2 回（オイラー法）更新し、その後の v を使って u を 1 回更新する。
**原典のプログラムは発火の判定とリセットを次のステップの最初に行いますが、この教材は同じステップの最後に行います**（発火の時刻の記録が 1 ms ずれ得る）。
分岐理論・位相平面の解析は扱いません。
""")
    task(3, "E3-X-1 izhikevich_step", "2 変数の状態更新・数値積分", '''
def izhikevich_step(v, u, current, a, b, c, d):
    """Izhikevich モデルの 1 ステップ（1 ms）。戻り値 (v_next, u_next, spiked)

    v を 0.5 ms ずつ 2 回更新（v += 0.5·(0.04v² + 5v + 140 − u + I)）し、その v で u += a·(b·v − u)。
    更新後の v >= 30 なら (c, u + d, True)、そうでなければ (v, u, False)。
    """
    # TODO：原典のプログラムと同じ順序で更新し、閾値 30 mV で発火とリセットを判定する
    raise NotImplementedError("学生実装課題")
''')
    hints("v の更新は同じ式を 2 回（0.5 倍で）。u の更新は新しい v を使います。", "v=−65、u=−13、I=10、(a, b, c, d) = (0.02, 0.2, −65, 8) なら v ≈ −58.105、u ≈ −12.97。", "発火したら v を c に、u に d を足します。")
    md(CHECK)
    code('''
check("izhikevich_step：発火しない 1 ステップ", izhikevich_step, (-65.0, -13.0, 10.0, 0.02, 0.2, -65.0, 8.0),
      predicate=lambda r: snncheck.close(r[0], -58.105, 1e-9, 1e-9) and snncheck.close(r[1], -12.97242, 1e-9, 1e-9) and r[2] is False)
check("izhikevich_step：発火してリセット", izhikevich_step, (29.0, 0.0, 0.0, 0.02, 0.2, -65.0, 8.0),
      predicate=lambda r: r[0] == -65.0 and r[1] > 8.0 and r[2] is True)
''')
    code('''
rows = []
for name, (a, b_, c, d) in snnmodels.IZHIKEVICH_TYPES.items():
    tr = run_if_implemented(snnmodels.simulate_izhikevich, [10.0] * 200, izhikevich_step, a, b_, c, d)
    if tr is None:
        break
    rows.append([name, len(tr["spike_times"]), tr["spike_times"][:8]])
    snnviz.plot_series({name: tr["v"]}, "時刻 ms", "v mV", title=f"Izhikevich：{name}")
if rows:
    snnviz.table(rows, ["型", "200 ms の発火回数", "最初の発火の時刻"])
''')
    md("""
## A.2 STDP（Spike-Timing-Dependent Plasticity）

前シナプス（送り手）と後シナプス（受け手）の**スパイクの時刻の差**で、結合の重みを変える規則です。この教材では単純な pair-based STDP を使います。
- **符号の約束**：Δt = t_post − t_pre。Δt > 0（送り手が先）なら強める：$+A_+ e^{-\\Delta t/\\tau_+}$。Δt < 0（受け手が先）なら弱める：$-A_- e^{\\Delta t/\\tau_-}$。Δt = 0 は 0。
- 重みは範囲 [0, w_max] に収める（教員提供の実験で）。
- STDP ですべての神経回路の学習を説明できるわけではありません。BPTT・surrogate gradient・深い SNN の最適化は扱いません。
""")
    task(3, "E3-X-2 stdp_weight_change", "時間差の符号・指数関数", '''
def stdp_weight_change(delta_t, a_plus=0.01, a_minus=0.012, tau_plus=20.0, tau_minus=20.0):
    """pair-based STDP の重みの変化量。delta_t = t_post − t_pre

    delta_t > 0 なら a_plus·exp(−delta_t / tau_plus)、delta_t < 0 なら −a_minus·exp(delta_t / tau_minus)、0 なら 0.0。
    """
    # TODO：delta_t の符号で場合を分ける
    raise NotImplementedError("学生実装課題")
''')
    hints("符号の約束（post − pre）を逆にしないこと。", "Δt=10 なら 0.01·e^(−0.5) ≈ 0.00607、Δt=−10 なら −0.012·e^(−0.5) ≈ −0.00728。", "Δt が大きくなるほど、変化は 0 に近づきます。")
    md(CHECK)
    code('''
check("stdp_weight_change：送り手が先（強める）", stdp_weight_change, (10.0,), predicate=lambda r: snncheck.close(r, 0.01 * math.exp(-0.5)))
check("stdp_weight_change：受け手が先（弱める）", stdp_weight_change, (-10.0,), predicate=lambda r: snncheck.close(r, -0.012 * math.exp(-0.5)))
check("stdp_weight_change：同時は 0", stdp_weight_change, (0.0,), 0.0)
''')
    code('''
dts = list(range(-60, 61, 5))
w = [run_if_implemented(stdp_weight_change, float(dt)) for dt in dts]
if None not in w:
    snnviz.plot_series({"Δw": (dts, w)}, "Δt = t_post − t_pre（ms）", "重みの変化", title="pair-based STDP の窓")
''')
    md("""
## A.3 伝達の遅延と一致検出（Route A の発展）

異なる時刻に発火した入力が、**異なる伝達の遅延**を通って、同じニューロンに**近い時刻**で届く（一致する）ことがあります。
これは Manifesto（と Izhikevich 2006 の polychronization）に関係する**時間的な計算の概念のデモ**です。厳密な polychronous group の生成・学習は扱いません。
""")
    task(3, "E3-X-3 compute_arrival_times", "時刻と遅延の加算・並べかえ", '''
def compute_arrival_times(events, delays):
    """イベント (t, src) が、遅延 delays[src] で受け手に届く時刻のリスト [(到着時刻, src), …]（到着時刻、src の小さい順）

    delays：{src: 遅延（0 以上の整数）}。delays にない src のイベント（受け手に結合がない）は含めない。負の遅延は ValueError。
    """
    # TODO：結合のあるイベントだけ、t + 遅延 を計算し、並べかえて返す
    raise NotImplementedError("学生実装課題")
''')
    hints("到着時刻は「発火の時刻 ＋ 遅延」。", "[(0, 0), (2, 1), (5, 0)]、遅延 {0: 3, 1: 1} → [(3, 0), (3, 1), (8, 0)]。0 と 1 が時刻 3 に同時に届きます（一致）。", "結合のない送り手のイベントは無視します。")
    md(CHECK)
    code('''
check("compute_arrival_times：遅延で一致する", compute_arrival_times, ([(0, 0), (2, 1), (5, 0), (1, 2)], {0: 3, 1: 1}), [(3, 0), (3, 1), (8, 0)])
check_raises("compute_arrival_times：負の遅延", compute_arrival_times, ([(0, 0)], {0: -1}))
''')
    code('''
# 一致の検出（教員提供のデモ）：同じ受け手に、幅 window の時間の中で threshold 個以上が届いたら「一致」
def coincidences(arrivals, window=1, threshold=2):
    times = sorted(t for t, _ in arrivals)
    return sorted({times[i] for i in range(len(times)) if sum(1 for u in times if times[i] <= u < times[i] + window) >= threshold})

delays = {0: 4, 1: 2, 2: 0}                 # 0 → 1 → 2 の順に 2 ms おきに発火すると、全部が同時に届く
for label, ev in (("0→1→2（2 ms おき）", [(0, 0), (2, 1), (4, 2)]), ("2→1→0（逆の順序）", [(0, 2), (2, 1), (4, 0)])):
    arr = run_if_implemented(compute_arrival_times, ev, delays)
    if arr is None:
        break
    print(f"{label}：到着 {arr} → 一致の時刻 {coincidences(arr, window=1, threshold=3)}")
''')
    md("""
## A.4 Recurrent LUT network（Manifesto 型の変換をくり返す：E3 独自の発展実験）

潜時ベクトルの変換 $x(t+1) = F_{LUT}(x(t)) + u(t)$ を反復します（$F_{LUT}$ は Route A の `multi_lut_transform`、u(t) は入力のベクトル）。
状態の遷移・初期状態への依存・入力の履歴の影響・固定点・周期的な状態を観察します。
**任意の LUT の再帰回路が reservoir としてうまく働くとは限りません。** 安定性・記憶・入力への応答は実験で確かめます。原典の完全な再現ではありません。
""")
    task(3, "E3-X-4 recurrent_lut_run", "反復・状態の列・固定点と周期", '''
def recurrent_lut_run(x0, inputs, luts):
    """x(t+1) = multi_lut_transform(x(t), luts) + inputs[t]（要素ごとの和）をくり返し、[x0, x1, …, xT] を返す

    表の出力の長さが len(x0) と違う、または入力のベクトルの長さが違えば ValueError。引数は書きかえない。
    """
    # TODO：状態を 1 つずつ更新して記録する
    raise NotImplementedError("学生実装課題")
''')
    hints("状態のリストは x0 から始めて、入力の数 T だけ増えます（長さ T+1）。", "x0=[0, 1]、表 anchor [(0,1)]・行 [[1,0],[0,1]]、入力 [[0,0],[0.5,0]] → [[0,1],[1,0],[0.5,1]]。", "同じ状態に戻ったら周期、変わらなければ固定点です。")
    md(CHECK)
    code('''
LUTR = {"anchors": [(0, 1)], "table": [[1.0, 0.0], [0.0, 1.0]]}
check("recurrent_lut_run：2 ステップ", recurrent_lut_run, ([0.0, 1.0], [[0.0, 0.0], [0.5, 0.0]], [LUTR]),
      predicate=lambda r: snncheck.close(r, [[0.0, 1.0], [1.0, 0.0], [0.5, 1.0]]))
check_raises("recurrent_lut_run：入力の長さが違う", recurrent_lut_run, ([0.0, 1.0], [[0.0]], [LUTR]))
''')
    code('''
luts_r = snndata.make_luts(6, 3, 3, 6, seed=60, value_range=(-0.5, 0.5))
zero = [[0.0] * 6 for _ in range(60)]
for label, x0 in (("初期状態 A", snndata.permutation_latencies(6, seed=1)), ("初期状態 B", snndata.permutation_latencies(6, seed=2))):
    traj = run_if_implemented(recurrent_lut_run, x0, zero, luts_r)
    if traj is None:
        break
    keys = [tuple(round(v, 6) for v in s) for s in traj]
    seen, period = {}, None
    for t, k in enumerate(keys):
        if k in seen:
            period = t - seen[k]
            break
        seen[k] = t
    print(f"{label}：60 ステップで異なる状態 {len(set(keys))} 個、" + (f"同じ状態に戻るまでの周期 {period}（{'固定点' if period == 1 else '周期的な状態'}）" if period else "60 ステップの中では同じ状態に戻らなかった"))
''')
    md("""
## A.5 Spiking reservoir（Liquid State Machine の考え方）

Route D の reservoir を、LIF ニューロンの再帰の回路にします（教員提供の `snnmodels.spiking_reservoir_features`、あなたの `lif_step` を使います）。
readout の入力（特徴量）には、**直近 window ステップの発火回数**（記憶：window × N の 0/1 の履歴）と**膜電位**（N 個）を使います。
ESN と同じ入力・同じ評価で比べますが、**2 つのモデルが同じ計算をしているわけではありません。** 複雑な SNN の学習や STDP の最適化は必修ではありません。
""")
    code('''
if "D" in SELECTED_ROUTES:
    U2 = snndata.delay_task_series(400, seed=11)
    try:
        F = snnmodels.spiking_reservoir_features(U2, lif_step, n_res=40, window=4, seed=12)
        r = snnmodels.run_delay_task(F, U2, 2, 30, 200, build_delay_targets, split_train_test, predict_readout)
        print(f"spiking reservoir（40 LIF、特徴量 {len(F[0])} 個）：遅延 2 の評価の R² = {r['r2_test']:.3f}")
    except NotImplementedError:
        print("[スキップ] lif_step または Route D の関数が未実装です")
else:
    print("[スキップ] Route D を選んだときに実行します（Route D の関数を使うため）")
''')
    md("""
## A.6 イベントのキュー（Route B の発展）

遅延のある伝達を「将来の時刻のイベント」として予約する方法には、時刻ごとのバケツ（リストの辞書・`collections.deque`）や、
優先度付きキュー（`heapq`、時刻の小さい順に取り出す）があります。
- 同じ時刻のイベントの処理順を決めておく（例：(時刻, 送り手の番号) の順）。
- **遅延 0 の伝達を許すと、同じ時刻のイベントが無限に増える**ことがあるので、遅延は 1 以上にするか、終了時刻・最大イベント数を決める。
- 実装は必修ではありません（自由に試してよい）。
""")
    md("""
## A.7 CPU と GPU（任意の発展実験）

**GPU は必修ではありません。GPU がない・割り当てられないことは、課題の失敗ではありません。**
下のセルは、PyTorch があれば「行列積（ANN）」と「LUT の比較・行の読み出し（gather）・加算」を CPU と GPU で比べます（なければ SKIP、GPU がなければ GPU の行は NOT_RUN）。
- 行列積は GPU で非常に最適化されています。LUT の参照はメモリの帯域や読み方の影響を受けます。**LUT が GPU で必ず速いとは限りません。** 小さな問題では CPU のほうが適していることもあります。
- 小さく、時間の順に依存する SNN のシミュレーション（1 ステップずつ）は、GPU の利益が小さいことがあります。
- 時間は warmup の後に同期（`torch.cuda.synchronize()`）してから測る、デバイス上の計算だけの時間です（転送を含まない）。**CPU で計算した値を GPU の結果として報告しません。**
""")
    code('''
RUN_GPU_EXPERIMENT = False      # True にすると実行する（PyTorch が必要。Colab の GPU ランタイムで試す）
if RUN_GPU_EXPERIMENT:
    res = snnbench.gpu_lut_vs_matmul(batch=256 if QUICK else 2048)
    print(res["status"], res.get("reason", ""), res.get("note", ""))
    if res["rows"]:
        snnviz.table([[r["device"], r["方式"], r["median_s"] if r["median_s"] is None else f"{r['median_s'] * 1e3:.3f}", r["shape"]] for r in res["rows"]],
                     ["device", "方式", "中央値 ms", "出力の形"])
else:
    print("[スキップ] RUN_GPU_EXPERIMENT = False（任意の発展実験）。GPU の状態:", snnenv.gpu_status()["status"])
''')
    md("""
## A.8 GCP（Google Cloud）について（任意・必修ではない）

学科では、許可を得た学生が GCP を使える制度があり、学科の AI エージェントが資源の利用の状況を監視して教員に報告します。
- **この課題では GCP を使う必要はありません**（必修の課題はローカルと Colab の CPU で完了できます）。
- GPU の利用の許可・quota・申請の方法・課金の上限は、学科の案内で確認してください（この Notebook では決めません）。
- **Budget alert（予算のアラート）は、それだけでは課金を自動で止めません。** 許可された資源だけを使い、実験が終わったら学科のルールにそって停止・削除します。
- 学科の監視は、自分の資源を自分で管理することの代わりにはなりません。共有の資源を無断で操作しないでください。
""")
    md("""
## A.9 さらに学ぶために

- REFERENCES.md の文献（Spiking Manifesto、Izhikevich 2003・2006、Hopfield 1982、Rumelhart・Hinton・Williams 1986、Jaeger の Echo State Network、Maass らの Liquid State Machine）。
- 原典の PDF は arXiv（2512.11843）で読めます。**この Notebook の課題は、原典をダウンロードしなくても完了できます。** 原典の図・本文・著者のコードはこの教材に複製していません。
""")
