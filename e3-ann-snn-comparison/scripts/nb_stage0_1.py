"""Notebook の Stage 0（導入・環境・導入デモ）と Stage 1（共通 Core：1A ニューロンとスパイク、1B Manifesto 型の計算、実験 C1〜C5）。
build_notebook.py から呼ぶ（教員用、配布しない）。**完成解答を書かない**（TODO は日本語の手順だけ）"""


def experiment(b, eid, title, purpose, prediction, vary, fixed, questions):
    """実験の説明のセル（目的・予想・変えるもの・固定するもの・考察の質問）"""
    b.md(f"""
### 実験 {eid}：{title}

{b.EXPERIMENT}

| 項目 | 内容 |
| --- | --- |
| 目的 | {purpose} |
| 予想（実行する前に書く） | {prediction} |
| 変更するパラメータ | {vary} |
| 固定する条件 | {fixed} |
""")
    return questions


def think(b, questions):
    qs = "\n".join(f"{i + 1}. {q}" for i, q in enumerate(questions))
    b.md(f"{b.THINK}\n\n{qs}")
    b.md(f"{b.WRITE}\n\n（予想と結果の比較、気づいたこと、次に確かめたいこと）")


def build(b):
    md, code, task, hints, stage = b.md, b.code, b.task, b.hints, b.stage
    TEACHER, CHECK = b.TEACHER, b.CHECK

    # ==================================================================
    # Stage 0
    # ==================================================================
    md("""
# E3：スパイクで計算する神経回路 — ANN・SNN・Manifesto 型 LUT 計算の比較研究
### Spiking Computation, Neural Dynamics and Look-up Tables — a Data Structures & Algorithms Project

**Programming Lab 2026 Team Project 1 ／ E3「神経回路モデリング — ANN・SNN 比較と Spiking Manifesto の実装」**

この Notebook の中心の問いは「SNN は ANN より優れているか」**ではありません**。
**情報の表し方（データ構造）と計算の仕方（アルゴリズム）を変えると、同じ問題に対する計算量・記憶量・得意なハードウェアがどう変わるか**を、
小さなモデルを自分で実装し、動かし、内部の状態を見て、比べて確かめます。

> 神経回路は、入力から出力を計算するだけの装置ではなく、**内部の状態を時間とともに更新する情報処理のシステム**でもあります。

## 目次

| Stage | 内容 | 対象 |
| --- | --- | --- |
| **Stage 0** | 導入：3 つの計算方式・研究者の位置づけ・環境の確認・導入デモ 1〜5 | 全員（読む・実行する） |
| **Stage 1A** | ニューロンとスパイクの基礎：人工ニューロン・LIF・密な表現と疎なイベント列・発火順序 | **全員必須（5 課題）** |
| **Stage 1B** | Manifesto 型の計算：潜時ベクトル・anchor pair の比較・2 進数・整数インデックス・LUT | **全員必須（4 課題）** |
| **Stage 1 実験** | C1〜C5（ANN と LIF、スパイクの表現、anchor pair と LUT、表現能力と計算資源、内部状態と履歴） | 全員 |
| **Stage 2** | 選択研究ルート A〜D（1 つを選ぶ） | **選んだルートが必須（4〜5 課題）** |
| **Stage 3** | 研究課題（RQ1〜RQ10）とルートの対応 | 読む・選ぶ |
| **Stage 4** | 比較と考察：時間計算量・領域計算量・省エネルギー性について言えること／言えないこと・公平な比較 | 全員 |
| **Stage 5** | 独自研究（仮説・実験・結果・考察） | **全員必須** |
| **Appendix** | 発展：Izhikevich モデル・STDP・遅延と一致検出・Recurrent LUT・Spiking reservoir・CPU/GPU・GCP・仮想コストモデル | 選択 |

1 チームの必須の実装は **共通 Core 9 課題 ＋ 選んだルートの 4〜5 課題 ＝ 13〜14 課題** です。全ルートを実装する必要はありません。

**このチーム課題への取り組み方**

- 最初からすべてを理解したり、すべての課題を完成させたりする必要はありません。まずは必修（基本）の課題（「必須」「全員必須」の課題）を中心に、できるところから取り組みましょう。発展・選択の課題は、チームの進捗や興味に応じて挑戦してください。
- 「全員必須」「全員」は、どのチームも取り組む共通の範囲という意味です。メンバー一人ひとりがすべてを個別に実装するという意味ではありません。担当したコードを理解し、説明できるようになることを目指しましょう。
- 【動作確認】の `[NG]`・未実装の表示や、unittest の失敗・スキップは、今の進み具合と次に取り組むことを知るための情報です。判定の基準は変わりません。結果は表示どおりに記録しましょう。
- 発表では、発表時点で達成したところまでの成果をまとめてください。すべてが完成している必要はありません。うまくいかなかったこととその原因、AI の使い方の工夫、今後の課題も大切な成果です。
- AI を使うときは、生成されたコードを読み、テストや実験で動作を確かめながら進めましょう。テストの期待値の書き換えや失敗したテストの削除で、成功に見せることはしないでください。
- 関数の仕様、データの扱い、安全・セキュリティ・ライセンスについての「必ず」は、技術上・安全上の要件です。詳しくは `README.md` の「このチーム課題への取り組み方」を見てください。
""")
    md("""
## 0.1 この課題で比べる 3 つの計算方式

| | A. 従来の ANN | B. 従来の SNN のシミュレーション | C. Manifesto 型の潜時ベクトル計算 |
| --- | --- | --- | --- |
| 状態（データ構造） | 活性値のベクトル（連続値） | 各ニューロンの膜電位と、スパイク（いつ・どれが発火したか） | **スパイクの潜時（発火時刻）のベクトル** |
| 状態の更新（アルゴリズム） | 行列とベクトルの積 → 非線形関数 | 時間を少しずつ進め、膜電位を積分・閾値で発火・リセット・シナプスで伝達 | **anchor pair の大小比較 → 2 進数 → 整数インデックス → LUT の行を選ぶ → 選んだ行を足す** |
| 主な演算 | 乗算と加算（積和） | 加算・比較（時間ステップごと） | 比較・ビットの連結・表の参照・加算（**乗算なし**） |
| この Notebook | Stage 1A（ann_forward） | Stage 1A（lif_step）、Route B | Stage 1B、Route A |

- C は E. Izhikevich の *Spiking Manifesto*（arXiv:2512.11843v2, 2025）の**第 1 の柱**（個々のニューロンの膜電位から離れて、スパイクのパターンからパターンへの変換を LUT で直接計算する）を、教材用に小さくしたものです。
  **C は SNN 一般の定義ではありません。** B と C は計算の仕方が違います（B は膜電位の時間発展、C は潜時ベクトルの変換）。
- 3 つは**優劣や排他的な分類ではありません**。ANN も時間の情報や再帰結合を扱えます（RNN など）。SNN にもフィードフォワード型があります。
- この Notebook の Route C（Hopfield）・Route D（Reservoir）は、「内部状態を持つ神経回路」という別の観点です。**Hopfield ネットワークは SNN ではありません**（+1/−1 の状態の回路）。
  Reservoir computing はスパイクのない回路（Echo State Network）でもスパイクの回路（Liquid State Machine）でも作れます。

## 0.2 研究者と考え方の位置づけ（教材としての対比）

| 考え方 | 代表的な研究 | この教材で学ぶこと |
| --- | --- | --- |
| 階層的な表現学習（deep learning） | Rumelhart, Hinton & Williams (1986) 誤差逆伝播法 など | 人工ニューロン＝重み付き和と活性化関数、ベクトル・行列 |
| 再帰結合の集団ダイナミクスと連想記憶 | Hopfield (1982) | 状態ベクトル・対称な重み・状態遷移・アトラクター（Route C） |
| スパイクの時間と polychronization | Izhikevich (2003, 2006)、Spiking Manifesto (2025) | 潜時・発火順序・LUT（Stage 1B・Route A） |
| Reservoir computing | Jaeger (Echo State Network)、Maass ら (Liquid State Machine, 2002) | 固定した再帰回路の状態から過去を読み出す（Route D） |

この表は**教材の整理のための対比**です。研究者どうしが対立しているという意味ではなく、各研究者の主張そのものでもありません。
原典の主張と、この教材の単純化の違いは、各章の「原典との対応」に書きます（文献は REFERENCES.md）。

## 0.3 専門用語（日本語と英語）

| 用語 | 意味 |
| --- | --- |
| スパイク（spike、活動電位） | ニューロンが出す短い「全か無か」の電気的なパルス。出たか・出ないか（0/1） |
| 膜電位（membrane potential） | ニューロンの内部の電圧。入力で上がり、閾値（threshold）を超えると発火する |
| 潜時（latency） | 基準の時刻から、スパイクが出るまでの時間。Manifesto ではこれをベクトルにする |
| 発火率（firing rate） | 一定時間のスパイクの数。従来の ANN の活性値は発火率と解釈されることが多い |
| シナプス（synapse） | ニューロンどうしの結合。重み（weight）と伝達の遅延（delay）を持つ |
| ルックアップテーブル（look-up table, LUT） | 「番号 → 値」の表。計算せずに、番号で行を選んで値を取り出す |
| 疎（sparse） | ほとんどが 0（ほとんどのニューロンが発火していない）状態 |
| アトラクター（attractor） | 回路の状態が引き寄せられて落ち着く状態（Route C） |

## 0.4 「省エネルギー」について先に約束すること

この Notebook では、**消費電力・消費エネルギーは測りません**。測るのは、演算の回数・スパイクの数・表の参照の数・記憶量・Python での実行時間です。
演算の回数が減っても、消費エネルギーが同じ割合で減るとは限りません（メモリの読み書き・データの転送・ハードウェアの種類で変わる）。詳しくは Stage 4。
""")
    md("""
## 0.5 始め方（Google Colab・ローカル）

**ローカル（VS Code・Jupyter）**：このフォルダ（`E3_spiking_neural_network_starter.ipynb` があるフォルダ）で Notebook を開き、上から順に実行します。

**Google Colab**（COLAB_GUIDE.md に詳しい手順）：
1. Colab で Notebook をアップロードして開く。
2. 配布された ZIP（`e3-ann-snn-comparison-starter.zip`）を左の「ファイル」から `/content` にアップロードする。
3. 下の設定のセルを実行すると、ZIP を安全に展開して、教員提供のモジュールを読み込みます。
4. **必修の課題は CPU のランタイムで完了できます。** GPU は任意の発展実験（Appendix）だけで使います。

**この Notebook は、インターネットからコード・データを自動で取得しません。Google Drive の自動マウント・外部サービスへの自動の認証もしません。**
自分のトークン・パスワードを Notebook に書かないでください（出力や Git の履歴に残ります）。
""")
    md(TEACHER + "　**設定**（`SELECTED_ROUTES` をチームで選んだルートに書きかえます）と、Starter のフォルダの確認・教員提供のモジュールの読み込み。")
    code('''
# ---- 研究ルートの選択（チームで選んだルートだけを残す。最初は全部を表示）----
SELECTED_ROUTES = {"A", "B", "C", "D"}
# ---- 実験の規模 ----
QUICK = True          # True：小さな規模（Run All は短時間）。False：試行の回数を増やす
RUN_ADVANCED = False  # True：Advanced の大きさの実験も実行する（明示して実行。メモリの見積もりを確かめてから）

import os, sys, zipfile
from pathlib import Path, PurePosixPath

STARTER_FILES = ("snnenv.py", "snndata.py", "snnmodels.py", "snncheck.py", "snnviz.py", "snnbench.py")
IN_COLAB = "google.colab" in sys.modules


def _is_root(p):
    return all((Path(p) / f).is_file() for f in STARTER_FILES)


def _candidates():
    here = Path.cwd()
    cands = [here, here / "e3-ann-snn-comparison", here / "e3-ann-snn-comparison-starter", here.parent]
    if IN_COLAB:
        cands += [Path("/content/e3-ann-snn-comparison-starter"), Path("/content/e3-ann-snn-comparison")]
    return cands


def _safe_unzip(zip_path, dest):
    """ZIP を dest に展開する（絶対パス・「..」・リンク・既存のファイルの上書きを拒否）"""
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
    zips = sorted(Path("/content").glob("e3-ann-snn-comparison-starter*.zip"))
    if zips:
        print("ZIP を展開します:", zips[0].name, "→", _safe_unzip(zips[0], "/content"), "ファイル")
        ROOT = next((c.resolve() for c in _candidates() if _is_root(c)), None)
if ROOT is None:
    raise FileNotFoundError("Starter のフォルダ（snnenv.py などがあるフォルダ）が見つかりません。"
                            "Colab では配布された ZIP を /content にアップロードしてから、このセルをもう一度実行してください（COLAB_GUIDE.md）。")
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
missing = [f for f in ("tests/notebook_tasks.py", "tests/test_core.py") if not (ROOT / f).is_file()]
if missing:
    raise FileNotFoundError(f"Starter のファイルが足りません: {missing}")

import math, random, itertools, platform
import snnenv, snndata, snnmodels, snncheck, snnviz, snnbench
from snncheck import check, check_raises, check_state, run_if_implemented, summary

SELECTED_ROUTES = set(snnenv.normalize_routes(",".join(SELECTED_ROUTES)))


def route(r):
    """選んだルートなら True。選んでいなければ [スキップ] と表示して False（未選択のルートの確認・実験は実行しない）"""
    if r in SELECTED_ROUTES:
        return True
    print(f"[スキップ] Route {r} は選択されていません（設定のセルの SELECTED_ROUTES）。")
    return False


print("Starter のフォルダ:", ROOT.name, "／ 環境:", "Google Colab" if IN_COLAB else "ローカル", "／ Python", platform.python_version())
print("選んだルート:", sorted(SELECTED_ROUTES), "／ QUICK:", QUICK, "／ matplotlib:", "あり" if snnviz.HAS_MPL else "なし（表で表示）")
''')
    md(TEACHER + "　**実行環境の確認**。GPU は「実際に小さな計算ができたか」で判定します。GPU がなくても、必修の課題はすべて CPU で進められます。")
    code('''
ENV = snnenv.describe()
''')
    md("""
## 0.6 研究ルートの選択（Stage 2）

すべてのチームは共通 Core（Stage 1）を実装したうえで、**A〜D から 1 つ**を選びます（チームで相談し、教員と決めます。チーム名で自動的に決まることはありません）。

| ルート | 研究の問い | 学生実装 | 主なデータ構造 | 主なアルゴリズム |
| --- | --- | --- | --- | --- |
| **A** Manifesto 型スパイク計算 | 発火の時間の情報を、比較と LUT でどう表し・どう区別できるか | 5 | タプル・リスト・表（2 次元配列） | 比較・2 進数／M 進数・量子化・表の参照・ベクトルの加算 |
| **B** 疎な表現とイベント駆動 | 疎な発火と結合を、どんなデータ構造で処理すると計算が減るか | 4 | 隣接行列・隣接リスト・イベント列 | 行列とベクトルの積・隣接の走査・操作の数え上げ |
| **C** Hopfield と連想記憶 | 再帰的な回路が、ノイズのある入力から記憶をどう思い出すか | 5 | 状態ベクトル・対称行列 | 外積・内積・非同期更新・停止条件 |
| **D** Reservoir computing | 回路の内部状態に、過去の入力がどう残り、どう読み出せるか | 5 | 状態ベクトルの時系列 | 反復的な状態更新・時刻の対応・学習と評価の分離 |

選んでいないルートは、設定のセルの `SELECTED_ROUTES` から外すと、Run All で実行されません（残しても、未実装なら [スキップ] になるだけです）。
""")
    # ---------------- 導入デモ
    md("""
## 0.7 導入デモ 1〜5（課題を実装する前に、現象を見る）

デモは**教員提供の単純な別のモデル**と固定した小さなデータを使います（課題の答えではありません）。
""")
    md(TEACHER + "　**Demo 1：人工ニューロン**。2 つの入力の重み付き和が閾値以上なら 1 を出す素子です。重みを変えると、同じ入力でも出力が変わります。")
    code('''
inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]
for w in [(1.0, 1.0), (1.0, -1.0), (0.4, 0.4)]:
    outs = [snnmodels.demo_threshold_unit(x, w, theta=1.0) for x in inputs]
    print(f"重み {w}  閾値 1.0  入力 {inputs} → 出力 {outs}")
''')
    md(TEACHER + "　**Demo 2：スパイクを出すニューロン**（漏れのない積分発火モデル。Stage 1A の LIF とは別のモデル）。入力が強いほど、膜電位が早く閾値に届き、多く発火します。")
    code('''
for amp in (0.15, 0.3, 0.6):
    out = snnmodels.demo_integrate_and_fire([amp] * 20, threshold=1.0)
    times = [t for t, s in enumerate(out["spikes"]) if s]
    print(f"入力 {amp:.2f}：発火の時刻 {times}（{len(times)} 回）")
''')
    md(TEACHER + "　**Demo 3：発火回数は同じ、順序が違う**。3 つのパターンは、どのニューロンも 1 回ずつ発火します（発火回数では区別できません）。ラスター図から、発火の順序を読み取ってください。")
    code('''
PATTERNS = snndata.same_count_patterns()
for name, ev in PATTERNS.items():
    print(name, "発火回数:", snnmodels.spike_counts(ev, 4))
    snnviz.raster(ev, 4, 10, title=name)
''')
    md(TEACHER + "　**Demo 4：内部状態と履歴**。時刻 20 の入力は同じですが、それより前の入力が違います。時刻 20 の膜電位（内部状態）は同じでしょうか。")
    code('''
cur_a, cur_b = snndata.history_pair()
for name, cur in (("A：前半の入力なし", cur_a), ("B：前半に強い入力", cur_b)):
    out = snnmodels.demo_integrate_and_fire(cur, threshold=1.0)
    print(f"{name}：時刻 19 の膜電位 {out['v'][19]:.2f} → 時刻 20 の膜電位 {out['v'][20]:.2f}、時刻 20 の発火 {out['spikes'][20]}")
''')
    md(TEACHER + "　**Demo 5：疎なイベント処理**。20 ニューロン × 100 ステップで、各ニューロンが 5% の確率で発火します。全部のマスを調べる方式と、発火したイベントだけを処理する方式の、処理する数を比べます。")
    code('''
ev = snndata.random_events(20, 100, rate=0.05, seed=1)
print("全部のマス（時刻 × ニューロン）:", 20 * 100, "／ 発火したイベントの数:", len(ev), f"（{len(ev) / 2000:.1%}）")
print("※ 処理する数が少なくても、実行時間が同じ割合で短くなるとは限りません（Route B で調べます）。")
''')

    # ==================================================================
    # Stage 1A
    # ==================================================================
    stage("Stage 1A：ニューロンとスパイクの基礎（Neuron and Spike Fundamentals）", """
全員必須の 5 課題：`ann_forward` → `lif_step` → `dense_to_events` → `events_to_dense` → `temporal_signature`

課題のセルは、**関数の定義だけ**を書きかえます（`raise NotImplementedError("学生実装課題")` を消して実装します）。
実装したらセルを実行し、すぐ下の【動作確認】のセルを実行します。**引数（元のデータ）は書きかえないでください**（新しいリストを返します）。
""")
    md("""
## 1.1 人工ニューロン（artificial neuron）

人工ニューロン 1 個は、入力ベクトル x と重み w の**重み付き和**にバイアス b を足し、活性化関数 f を通します：

$$ z = \\sum_{j} w_j x_j + b, \\qquad y = f(z) $$

この課題では f に **ReLU**（`max(0, z)`）を使います。出力が m 個ある層では、重みは **m 行 × n 列の行列 W**（行 i が出力 i の重み）になり、
$y_i = \\mathrm{ReLU}(\\sum_j W_{ij} x_j + b_i)$ です。1 層の計算は乗算 m·n 回・加算 m·n 回で、**O(nm)** です。
- **ベクトル**：数の 1 列の並び（x、b、y）。**行列**：数の表（W）。NumPy なら `W @ x + b` と書けますが、ここでは for 文で書きます（比較用に後で NumPy も使います）。
- 逆伝播法による学習は、この課題では扱いません（重みは与えられたものを使います）。
""")
    task(1, "E3-1A-1 ann_forward", "ベクトル・行列・重み付き和", '''
def ann_forward(x, W, b):
    """全結合層 1 層の出力 y（長さ m のリスト）。y[i] = max(0, Σ_j W[i][j]·x[j] + b[i])

    x : 入力（長さ n のリスト）
    W : 重み（m 行のリスト。各行は長さ n）。行 i が出力 i の重み
    b : バイアス（長さ m のリスト）
    W の行の数と b の長さが違う、または W のある行の長さが n と違うときは ValueError。引数は書きかえない。
    """
    # TODO 1：形（行の数・各行の長さ）を確かめる
    # TODO 2：出力 i ごとに、バイアスから始めて W[i][j]·x[j] を足していく
    # TODO 3：ReLU（負なら 0）を通して、結果のリストに加える
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "入力と出力の長さを確かめましょう：x の長さ n、W は m 行、b は m 個。出力 y は m 個です。",
        "外側のループで出力 i、内側のループで入力 j を回します。`z = b[i]` から始めて `z += W[i][j] * x[j]`。",
        "小さな例で手計算と比べましょう：x=[1, 2]、W=[[1, 1], [1, −1]]、b=[0, 0] なら z=[3, −1]、y=[3, 0]。W の行の長さが違う場合も確かめます。",
    )
    md(CHECK)
    code('''
X0, W0, B0 = [0.2, 0.5, 0.8], [[0.5, -0.2, 0.1], [-0.3, 0.8, -0.6]], [0.1, 0.05]
check("ann_forward：手計算の例（0.18 と、負になるので 0）", ann_forward, (X0, W0, B0),
      predicate=lambda y: snncheck.close(y, [0.18, 0.0]))
check("ann_forward：出力 3 個・入力 1 個", ann_forward, ([2.0], [[1.0], [-1.0], [0.5]], [0.0, 0.0, -1.0]), [2.0, 0.0, 0.0])
check_raises("ann_forward：W の行の長さが入力と違う", ann_forward, ([1.0, 2.0], [[1.0]], [0.0]))
check_raises("ann_forward：b の長さが W の行の数と違う", ann_forward, ([1.0], [[1.0]], [0.0, 0.0]))
''')
    md(TEACHER + """　**多層（2 層）の ANN：`ann_forward` を 2 回つなぐ**（新しい課題ではありません。あなたの `ann_forward` をそのまま使います）

入力 x（3 個）→ 中間層 h = ReLU(W1·x + b1)（4 個）→ 出力 y = ReLU(W2·h + b2)（2 個）。W1 は 4 行 × 3 列、W2 は 2 行 × 4 列です。
- **層ごとの変換**：各層は「重み付き和 → 活性化関数」。前の層の出力が次の層の入力になります。深い ANN（DNN）は、これを何層も重ねて、
  下の層で単純な特徴、上の層でそれらを組み合わせた特徴を表す（**階層的な特徴表現**）と考えられています。
- **活性化関数（ReLU）の役割**：ReLU がなければ、2 層をつないでも 1 つの行列とベクトルの積と同じ（線形のまま）です。ReLU が負の値を 0 にすることで、層を重ねる意味が生まれます。
- **層の番号は時間ではありません。** この ANN は状態を持たず、同じ x にはいつも同じ y を返します（時間方向の状態更新は C5・Route C・D で扱います）。
- 重みは与えた値で、学習（誤差逆伝播法）はしません。
""")
    code('''
x = [0.2, 0.5, 0.8]                                                         # 入力：3 個
W1 = [[0.5, -0.2, 0.1], [-0.3, 0.8, -0.6], [0.4, 0.4, 0.4], [-0.5, -0.5, 0.2]]   # 4 行 × 3 列（中間層 4 個）
b1 = [0.1, 0.05, -0.3, 0.0]
W2 = [[1.0, -1.0, 0.5, 0.3], [-0.4, 0.6, 1.0, -0.2]]                        # 2 行 × 4 列（出力 2 個）
b2 = [0.0, 0.1]
h = run_if_implemented(ann_forward, x, W1, b1)
if h is not None:
    y = ann_forward(h, W2, b2)
    print(f"形：x {len(x)} → h {len(h)}（W1：{len(W1)} 行 × {len(W1[0])} 列） → y {len(y)}（W2：{len(W2)} 行 × {len(W2[0])} 列）")
    print("中間層 h =", [round(v, 4) for v in h], "／ ReLU で 0 になった中間ユニット:", [i for i, v in enumerate(h) if v == 0.0])
    print("出力 y =", [round(v, 4) for v in y])
    print("同じ x をもう一度入れた出力:", [round(v, 4) for v in ann_forward(ann_forward(x, W1, b1), W2, b2)], "（状態を持たないので同じ）")
''')
    md("""
## 1.2 LIF ニューロン（Leaky Integrate-and-Fire）

生物のニューロンをまねた最も基本的なスパイキングニューロンです。連続時間では $\\tau \\frac{dv}{dt} = -(v - v_{rest}) + R\\,I(t)$ ですが、
この課題では**時間を dt ずつ進める離散時間の更新**として計算します（微分方程式の知識は不要です）。

**仕様（1 ステップの更新）**

1. 膜電位を更新する：$v' = v + \\frac{dt}{\\tau}\\left(-(v - v_{rest}) + R \\cdot I\\right)$
   - $-(v - v_{rest})$ は**漏れ（leak）**：入力がないと $v_{rest}$ に戻っていく。$R \\cdot I$ は入力の**積分（integrate）**。
2. **更新した後の** $v'$ が閾値以上（$v' \\ge v_{th}$、**等しい場合も発火**）なら、スパイクを出し（**fire**）、$v' = v_{reset}$ にリセットする。
3. 戻り値は `(リセット後の膜電位, 発火したか)`。

| パラメータ（`p` の辞書） | 意味 | 既定値（`snnmodels.DEFAULT_LIF`） |
| --- | --- | --- |
| `dt` | 時間の刻み | 1.0 |
| `tau` | 膜の時定数（大きいほど漏れがゆっくり） | 10.0 |
| `v_rest`・`v_reset`・`v_th` | 静止電位・リセット値・閾値 | 0.0・0.0・1.0 |
| `R` | 入力の係数（入力電流は無次元の数として扱う） | 1.0 |

- 不応期（発火の直後に発火しない時間）は、この基本課題では扱いません（発展）。
- 時間発展のループ（`snnmodels.simulate_lif`）は教員提供です。あなたが書くのは**1 ステップ**だけです。記録される膜電位は**リセット後の値**です。
""")
    task(1, "E3-1A-2 lif_step", "状態変数・反復更新・閾値判定の順序", '''
def lif_step(v, current, p):
    """LIF ニューロンの 1 ステップ。戻り値 (v_next, spiked)

    v       : 今の膜電位
    current : このステップの入力電流 I
    p       : パラメータの辞書（"dt", "tau", "v_rest", "v_reset", "v_th", "R"）
    更新：v' = v + (dt / tau) * ( -(v - v_rest) + R * I )
    v' >= v_th なら (v_reset, True)、そうでなければ (v', False)。dt または tau が 0 以下なら ValueError。
    """
    # TODO 1：dt・tau が正であることを確かめる
    # TODO 2：漏れと入力の積分で、新しい膜電位を計算する（仕様の式のとおりに）
    # TODO 3：閾値と比べ、発火したらリセットした値と True を、そうでなければ新しい膜電位と False を返す
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "入力：今の膜電位 v（数）と入力 I（数）とパラメータ。出力：次の膜電位と、発火したか（True/False）の組です。",
        "順番が大切です：①膜電位を更新 → ②**更新後の値**を閾値と比べる → ③発火ならリセット。比べるのは更新前の v ではありません。",
        "dt=1、tau=2、v_rest=0、R=1 で v=0.5、I=1.5 なら v'=0.5+0.5×(−0.5+1.5)=1.0。閾値 1.0 と**等しい**ので発火します。I=0 なら v'=0.25（漏れ）。",
    )
    md(CHECK)
    code('''
P0 = dict(snnmodels.DEFAULT_LIF, dt=1.0, tau=2.0)
check("lif_step：入力で上がる（発火しない）", lif_step, (0.0, 1.0, P0), predicate=lambda r: snncheck.close(r[0], 0.5) and r[1] is False)
check("lif_step：漏れで下がる（入力 0）", lif_step, (0.8, 0.0, P0), predicate=lambda r: snncheck.close(r[0], 0.4) and r[1] is False)
check("lif_step：閾値と等しいと発火してリセット", lif_step, (0.5, 1.5, P0), (0.0, True))
check("lif_step：dt が半分なら変化も半分", lif_step, (0.0, 1.0, dict(P0, dt=0.5)), predicate=lambda r: snncheck.close(r[0], 0.25))
check("lif_step：静止電位が −0.5 なら、入力 0 で −0.5 のまま", lif_step, (-0.5, 0.0, dict(P0, v_rest=-0.5)),
      predicate=lambda r: snncheck.close(r[0], -0.5) and r[1] is False)
check_raises("lif_step：tau が 0", lif_step, (0.0, 1.0, dict(P0, tau=0.0)))
''')
    md(TEACHER + "　あなたの `lif_step` で、一定の入力電流を 60 ステップ与えたときの膜電位と発火を表示します（未実装なら [スキップ]）。")
    code('''
cur = snndata.constant_current(60, 1.5)
trace = run_if_implemented(snnmodels.simulate_lif, cur, lif_step, snnmodels.DEFAULT_LIF)
if trace:
    print("発火の時刻:", trace["spike_times"])
    snnviz.plot_lif(trace, cur, v_th=1.0, title="LIF：一定の入力 I = 1.5")
''')
    md("""
## 1.3 スパイク列の 2 つの表現

| 表現 | データ構造 | 例（3 ステップ × 2 ニューロン） | 記憶する数 |
| --- | --- | --- | --- |
| **密な表現**（dense）S[t][n] | T 行 × N 列の 0/1 の表（リストのリスト） | `[[0, 1], [0, 0], [1, 0]]` | T × N 個 |
| **疎なイベント列**（sparse events） | `(時刻 t, ニューロン番号 n)` のタプルのリスト | `[(0, 1), (2, 0)]` | 2 × K 個（K はイベントの数） |

**この教材の約束**
- 軸：**行が時刻 t、列がニューロン n**。`S[t][n]` は「時刻 t にニューロン n が発火したら 1」。shape は (T, N)。
- イベント列は**時刻の小さい順**、同じ時刻の中は**ニューロン番号の小さい順**に並べる（同じ時刻のイベントのあいだに時間の前後はない。並べ方は「同じデータを同じ形で書く」ための約束）。
- 0/1 の表は、1 つのマス（1 ステップ・1 ニューロン）に**最大 1 回**しか記録できません。同じ `(t, n)` が 2 回あるイベント列は 0/1 の表にできないので、エラー（ValueError）にします。
- イベント列だけからは、元の表の大きさ（T、N）が分かりません（最後のステップに発火がないこともある）。表に戻すときは T と N を別に渡します。
""")
    task(1, "E3-1A-3 dense_to_events", "2 次元配列・走査・タプルのリスト", '''
def dense_to_events(S):
    """0/1 の表 S[t][n]（T 行 × N 列）を、発火のイベント列 [(t, n), …] に変換する

    並び：t の小さい順、同じ t の中は n の小さい順。発火がなければ []。
    0 と 1 以外の値がある、または行の長さがそろっていないときは ValueError。引数は書きかえない。
    """
    # TODO 1：すべての行の長さが同じことを確かめる
    # TODO 2：時刻 t、ニューロン n の順に表を走査し、値を確かめる
    # TODO 3：値が 1 のマスを (t, n) のタプルとして、結果のリストに加える
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "入力は「行が時刻、列がニューロン」の表、出力は (t, n) のタプルのリストです。行と列の意味を逆にしないようにしましょう。",
        "外側のループを時刻 t（行）、内側をニューロン n（列）にすると、約束どおりの並び順で自然に作れます。",
        "`[[0, 1], [0, 0], [1, 0]]` → `[(0, 1), (2, 0)]`。値が 2 や −1 のときと、行の長さが違うときのエラーも試しましょう。",
    )
    md(CHECK)
    code('''
S0 = [[0, 1, 0], [0, 0, 0], [1, 0, 1]]
check("dense_to_events：小さな例", dense_to_events, (S0,), [(0, 1), (2, 0), (2, 2)])
check("dense_to_events：発火なし", dense_to_events, ([[0, 0], [0, 0]],), [])
check("dense_to_events：空の表", dense_to_events, ([],), [])
check_raises("dense_to_events：0/1 以外の値", dense_to_events, ([[0, 2]],))
check_raises("dense_to_events：行の長さがそろっていない", dense_to_events, ([[0, 1], [1]],))
''')
    task(1, "E3-1A-4 events_to_dense", "疎な表現から密な表現へ・範囲の確認・重複の検出", '''
def events_to_dense(events, n_steps, n_neurons):
    """イベント列 [(t, n), …] を 0/1 の表（n_steps 行 × n_neurons 列のリストのリスト）に戻す

    events の並び順は問わない。t が 0〜n_steps−1、n が 0〜n_neurons−1 の範囲外（負の数を含む）なら ValueError。
    同じ (t, n) が 2 回以上あれば ValueError（0/1 の表には 2 回目を記録できないため）。引数は書きかえない。
    """
    # TODO 1：0 で埋めた n_steps 行 × n_neurons 列の表を作る（各行は別のリストにする）
    # TODO 2：各イベントの範囲を確かめる
    # TODO 3：すでに 1 のマスなら重複としてエラー、そうでなければ 1 にする
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "出力の形は (n_steps, n_neurons)。イベント (t, n) は「表の t 行 n 列を 1 にする」という意味です。",
        "`[[0] * n_neurons] * n_steps` は**同じ行のリストを使い回す**ので、1 か所を変えると全部の行が変わってしまいます。行ごとに新しいリストを作りましょう。",
        "Python のリストは負の添字（−1 は最後）を受け付けてしまうので、範囲は自分で確かめます。`dense_to_events` との往復（round-trip）で元に戻るかも試しましょう。",
    )
    md(CHECK)
    code('''
check("events_to_dense：小さな例", events_to_dense, ([(0, 1), (2, 0), (2, 2)], 3, 3), [[0, 1, 0], [0, 0, 0], [1, 0, 1]])
check("events_to_dense：並び順が違っても同じ表", events_to_dense, ([(2, 2), (0, 1), (2, 0)], 3, 3), [[0, 1, 0], [0, 0, 0], [1, 0, 1]])
check("events_to_dense：最後のステップに発火がない（形は引数で決まる）", events_to_dense, ([(0, 0)], 3, 2), [[1, 0], [0, 0], [0, 0]])
check_raises("events_to_dense：範囲外のニューロン番号", events_to_dense, ([(0, 3)], 2, 3))
check_raises("events_to_dense：負の時刻", events_to_dense, ([(-1, 0)], 2, 3))
check_raises("events_to_dense：同じイベントが 2 回", events_to_dense, ([(1, 1), (1, 1)], 2, 2))
''')
    md("""
## 1.4 発火回数による表現と、発火順序による表現

- **発火回数（spike count、rate）表現**：ニューロンごとのスパイクの数のベクトル（教員提供：`snnmodels.spike_counts`）。
- **発火順序（temporal、order）表現**：どのニューロンが、どの順に**最初に**発火したか。

Demo 3 の 3 つのパターンは、発火回数がすべて `[1, 1, 1, 1]` で同じでした。順序の表現なら区別できるはずです。

**`temporal_signature` の約束**
- 各ニューロンの**最初の**発火の時刻だけを使う（2 回目以降は無視する）。発火しないニューロンは含めない。
- 最初の発火の時刻が早い順に並べる。**同じ時刻に発火したニューロンは 1 つのグループ**（タプル）にまとめ、グループの中は番号の小さい順に書く。
  - 例：パターン C `[(2, 1), (4, 0), (4, 2), (8, 3)]` → `((1,), (0, 2), (3,))`（1 が最初、0 と 2 が同時、最後に 3）。
  - 同時発火を `(1, 0, 2, 3)` のように番号順に並べると、**本当は存在しない時間の前後**を作ってしまいます。グループにするのはそれを防ぐためです。
- 戻り値は**タプルのタプル**（ハッシュできるので、辞書のキーに使えます → Stage 1B・実験 C2）。
- この署名は**順序だけ**を表し、発火の間隔（どれくらい離れているか）は表しません。生物の polychronous なパターン（時間の間隔も含むパターン）とは同じではありません（Stage 1B の「原典との対応」）。
""")
    task(1, "E3-1A-5 temporal_signature", "辞書・ソート・グループ化・タプル（ハッシュ可能なキー）", '''
def temporal_signature(events, n_neurons):
    """イベント列から「最初の発火の順序」の署名（タプルのタプル）を作る

    各ニューロンの最初の発火の時刻で、早い順にグループを並べる。同じ時刻のニューロンは 1 つのグループ（番号の小さい順のタプル）。
    発火しないニューロンは含めない。イベントがなければ ()。ニューロン番号が 0〜n_neurons−1 の範囲外なら ValueError。
    events の並び順は問わない。引数は書きかえない。
    """
    # TODO 1：ニューロンごとの最初の発火の時刻を、辞書（またはリスト）に記録する（範囲も確かめる）
    # TODO 2：同じ時刻のニューロンを集める
    # TODO 3：時刻の早い順に、グループ（番号の小さい順のタプル）を並べて、タプルにして返す
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "入力：イベント列（順不同）。出力：例えば `((1,), (0, 2), (3,))`。まず「ニューロン → 最初の発火の時刻」を作ると考えやすくなります。",
        "次に「時刻 → その時刻に最初の発火をしたニューロンの集まり」に組みかえ、時刻の小さい順に取り出します。`sorted` が使えます。",
        "同じニューロンが 2 回発火する例（2 回目は無視）、全員が同時に発火する例（グループ 1 つ）、イベントなし（空のタプル）を確かめましょう。",
    )
    md(CHECK)
    code('''
check("temporal_signature：パターン A（0→1→2→3）", temporal_signature, (PATTERNS["pattern_A"], 4), ((0,), (1,), (2,), (3,)))
check("temporal_signature：パターン C（0 と 2 が同時）", temporal_signature, (PATTERNS["pattern_C"], 4), ((1,), (0, 2), (3,)))
check("temporal_signature：2 回目の発火は無視・発火しないニューロンは含めない", temporal_signature,
      ([(5, 2), (1, 2), (3, 0)], 4), ((2,), (0,)))
check("temporal_signature：イベントなし", temporal_signature, ([], 3), ())
check_raises("temporal_signature：範囲外のニューロン番号", temporal_signature, ([(0, 4)], 4))
''')

    # ==================================================================
    # Stage 1B
    # ==================================================================
    stage("Stage 1B：Manifesto 型の計算（Manifesto-style Computing）", """
全員必須の 4 課題：`compare_anchor_pairs` → `bits_to_index` → `select_lut_row` → `latency_transform`

ここが E3 の中心です。Spiking Manifesto（arXiv:2512.11843v2）の第 II 章の計算を、小さな形で自分で実装します。
""")
    md("""
## 1.5 潜時ベクトル（latency vector）

Manifesto の基本モデルでは、**各ニューロンがある時間の区間にちょうど 1 回だけ発火する**と仮定し、スパイクのパターンを
**潜時のベクトル** $x = (x_0, x_1, \\dots, x_{N-1})$ で表します（$x_i$ はニューロン i が発火した時刻。原典では区間の中心を 0 とするので、負の値もあります）。

- パターンの中には時間の変数がありません。**1 つのパターン（ベクトル）から次のパターン（ベクトル）への変換**として計算を考えます（原典 Fig. 5）。
- 番号：原典は $x_1 \\dots x_n$（1 始まり）、この教材は Python に合わせて 0 始まりです。
- **同時発火**：$x_a = x_b$。**無発火・複数回の発火**は基本モデルの外です。この教材では、教員提供の `snnmodels.first_spike_latencies` が
  「無発火は大きな潜時、複数回なら最初のスパイク」と扱います（原典 VIII-E の扱い。**基本モデルの教育上の拡張**）。
- 時間の窓（区間）と分解能：潜時は区間の中の時刻です。時刻をどれだけ細かく区別できるか（分解能）は、Route A の量子化で扱います。

## 1.6 anchor pair の比較 → 2 進数 → 整数インデックス → LUT の行（原典 式 (1)・Fig. 6）

1 つの LUT（look-up table）は、あらかじめ決めた **C 組の anchor pair** $(a, b)$ を持ちます。計算は次の 4 段階です：

1. **比較（compare）**：各組 $(a, b)$ について、$x_a > x_b$ なら 1、そうでなければ 0（**等しいとき＝同時発火は 0**）。→ C 個のビット
2. **連結（concatenate）**：ビットを並べて 2 進数として読む。**1 つ目の比較を最上位ビット（MSB）**とする（原典 Fig. 6 の読み方：011₂ = 3）。
3. **整数インデックス**：j は 0〜$2^C - 1$ の整数（行番号は 0 から）。
4. **選択（select）**：LUT（$2^C$ 行 × D 列の表）の **j 行目**を取り出す。これが出力のベクトル（次の層の潜時、または次の状態）になる。

例（原典 Fig. 6 の 1 つ目の表を 0 始まりで書いたもの）：anchor pair `[(0, 1), (1, 2), (2, 4)]`、x = `[2.0, 1.0, 3.0, 5.0, 4.0, …]`
→ 2.0 > 1.0 は真（1）、1.0 > 3.0 は偽（0）、3.0 > 4.0 は偽（0）→ ビット `[1, 0, 0]` → 100₂ = **4** → 4 行目を選ぶ。

**注意**
- 比較は**大小の 2 値**なので、「同時に発火した」と「b のほうが早く発火した（$x_a < x_b$）」は**同じ 0** になり、区別できません。これは 2 値比較の約束による制約です
  （時間の許容幅を使う比較は発展）。
- NaN（数でない値）は大小を比べられないので、エラーにします。無限大（無発火の大きな潜時として使う）は普通の数として比べます。
- **整数インデックスで配列の行を直接参照する**こと（`table[j]`）と、**辞書のキーでハッシュ検索する**こと（`d[key]`、実験 C2）は別の仕組みです。
  前者は 0〜$2^C - 1$ のすべての行をあらかじめ確保し、後者は登録したキーだけを保存します（Stage 4・Route A で比べます）。
- 出力の値は**足される量**です（原典は「重み」と呼ばず synaptic value と呼びます。乗算はしません）。この教材では値を正規化しません。
""")
    task(1, "E3-1B-1 compare_anchor_pairs", "比較演算・ビット列・添字の範囲", '''
def compare_anchor_pairs(x, anchors):
    """各 anchor pair (a, b) について x[a] > x[b] なら 1、そうでなければ 0 のリスト（長さ C）

    x       : 潜時ベクトル（数のリスト）
    anchors : (a, b) のリスト。a・b はニューロンの番号（0〜len(x)−1）
    次の場合は ValueError：a・b が範囲外（負の数を含む）、a == b、x[a] または x[b] が NaN。
    anchors が空なら []。引数は書きかえない。
    """
    # TODO 1：各組について、番号の範囲と a ≠ b を確かめる
    # TODO 2：NaN でないことを確かめる（math.isnan が使える）
    # TODO 3：厳密な大小比較（等しいときは 0）の結果を、組の順番どおりにリストにする
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "入力：潜時のリストと、(a, b) の組のリスト。出力：0 と 1 のリスト（組と同じ順番、同じ数）。",
        "比べる向きに注意します：`x[a] > x[b]`（a のほうが**遅く**発火した）なら 1。`>=` ではありません（同時発火は 0）。",
        "Python のリストは `x[-1]` を受け付けてしまうので、負の番号は自分でエラーにします。`[(0, 1), (1, 2), (2, 4)]` と `[2, 1, 3, 5, 4]` で `[1, 0, 0]` になるか確かめましょう。",
    )
    md(CHECK)
    code('''
FIG6 = snndata.figure6_like_example()
X6 = FIG6["x"]
check("compare_anchor_pairs：Fig. 6 の形の例", compare_anchor_pairs, (X6, [(0, 1), (1, 2), (2, 4)]), [1, 0, 0])
check("compare_anchor_pairs：向きを逆にした組", compare_anchor_pairs, (X6, [(1, 0), (2, 1), (4, 2)]), [0, 1, 1])
check("compare_anchor_pairs：同時発火は 0（どちら向きでも）", compare_anchor_pairs, ([1.5, 1.5], [(0, 1), (1, 0)]), [0, 0])
check("compare_anchor_pairs：負の潜時", compare_anchor_pairs, ([-2.0, -0.5, 0.0], [(1, 0), (0, 2)]), [1, 0])
check("compare_anchor_pairs：組がない", compare_anchor_pairs, ([1.0, 2.0], []), [])
check_raises("compare_anchor_pairs：範囲外の番号", compare_anchor_pairs, ([1.0, 2.0], [(0, 2)]))
check_raises("compare_anchor_pairs：負の番号", compare_anchor_pairs, ([1.0, 2.0], [(-1, 0)]))
check_raises("compare_anchor_pairs：同じニューロンどうし", compare_anchor_pairs, ([1.0, 2.0], [(1, 1)]))
check_raises("compare_anchor_pairs：NaN", compare_anchor_pairs, ([float("nan"), 2.0], [(0, 1)]))
''')
    task(1, "E3-1B-2 bits_to_index", "2 進数・位取り・最上位ビット", '''
def bits_to_index(bits):
    """0/1 のリストを、1 つ目を最上位ビット（MSB）とする 2 進数として整数にする

    例：[0, 1, 1] → 3、[1, 0, 0] → 4、[] → 0。0 と 1 以外の値があれば ValueError。引数は書きかえない。
    """
    # TODO 1：各ビットが 0 か 1 であることを確かめる
    # TODO 2：先頭のビットから順に、位取り（2 倍してから足す、など）で整数を組み立てる
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "2 進数 011 は 0×4 + 1×2 + 1×1 = 3 です。1 つ目のビットがいちばん大きい位（2^(C−1)）です。",
        "左から読む方法：`index = index * 2 + bit` をくり返すと、最後に正しい整数になります。",
        "先頭の 0 も桁として数えます（[0, 0, 1] は 1、[1] も 1）。ビットの順番を逆に読むと [1, 0, 0] が 1 になってしまいます。",
    )
    md(CHECK)
    code('''
check("bits_to_index：[0, 1, 1] → 3", bits_to_index, ([0, 1, 1],), 3)
check("bits_to_index：[1, 0, 0] → 4（1 つ目が最上位）", bits_to_index, ([1, 0, 0],), 4)
check("bits_to_index：先頭の 0", bits_to_index, ([0, 0, 0, 1],), 1)
check("bits_to_index：全部 1（9 ビット → 511）", bits_to_index, ([1] * 9,), 511)
check("bits_to_index：空 → 0", bits_to_index, ([],), 0)
check_raises("bits_to_index：2 がある", bits_to_index, ([1, 2],))
''')
    task(1, "E3-1B-3 select_lut_row", "表（2 次元配列）・直接参照・コピー", '''
def select_lut_row(table, index):
    """LUT（行のリスト）の index 行目の**コピー**（新しいリスト）を返す

    index が整数でない、または 0〜len(table)−1 の範囲外（負の数を含む）なら ValueError。
    戻り値を書きかえても table が変わらないこと。引数は書きかえない。
    """
    # TODO 1：index の型と範囲を確かめる
    # TODO 2：その行の新しいリストを返す
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "表の行は `table[index]` で取り出せます（直接参照）。でも、そのまま返すと「同じリスト」を共有してしまいます。",
        "`list(...)` などで新しいリストにしてから返すと、後で足し算などに使っても表が壊れません（Route A で複数の行を足すときに重要）。",
        "負の index（−1）は Python では最後の行になってしまうので、自分でエラーにします。",
    )
    md(CHECK)
    code('''
T0 = [[0.0, 0.1], [1.0, 1.1], [2.0, 2.1], [3.0, 3.1]]
check("select_lut_row：2 行目", select_lut_row, (T0, 2), [2.0, 2.1])
check_state("select_lut_row：戻り値を変えても表は変わらない", select_lut_row, (T0, 1),
            lambda r, a: (r.append(99) or True) and a[0][1] == [1.0, 1.1])
check_raises("select_lut_row：範囲外", select_lut_row, (T0, 4))
check_raises("select_lut_row：負の番号", select_lut_row, (T0, -1))
''')
    task(1, "E3-1B-4 latency_transform", "関数の組み合わせ・単一 LUT による状態の変換", '''
def latency_transform(x, anchors, table):
    """単一の LUT による変換：y = table[ bits_to_index( compare_anchor_pairs(x, anchors) ) ]（新しいリスト）

    table の行の数が 2 ** len(anchors) でなければ ValueError。ほかのエラーは使う関数のとおり。引数は書きかえない。
    出力 y は「次の潜時ベクトル」（または次の状態）として解釈する（この教材では正規化しない）。
    """
    # TODO 1：表の行の数を確かめる
    # TODO 2：これまでに作った 3 つの関数を順につなぐ
    raise NotImplementedError("学生実装課題")
''')
    hints(
        "この関数は新しい計算をしません。比較 → インデックス → 行の選択、の順に、作った関数を呼ぶだけです。",
        "表の行の数は C 個の比較なら 2^C 行。行が足りない表を受け付けると、インデックスが範囲外になることがあります。",
        "Fig. 6 の形の例では、1 つ目の表で 4 行目が選ばれます。x の anchor に関係しない要素を変えても、出力が変わらないことを確かめましょう。",
    )
    md(CHECK)
    code('''
L0 = FIG6["luts"][0]
check("latency_transform：Fig. 6 の形の例（4 行目）", latency_transform, (X6, L0["anchors"], L0["table"]), L0["table"][4])
X6b = list(X6); X6b[9] = -100.0          # anchor に関係しないニューロン 9 だけを変える
check("latency_transform：anchor でないニューロンを変えても同じ行", latency_transform, (X6b, L0["anchors"], L0["table"]), L0["table"][4])
check_raises("latency_transform：行の数が 2^C でない", latency_transform, (X6, [(0, 1)], [[0.0], [1.0], [2.0]]))
''')
    md("""
### 原典との対応（Stage 1B）

| 原典（Spiking Manifesto v2） | この Notebook | 教育上の単純化・違い |
| --- | --- | --- |
| Fig. 5：潜時ベクトルから潜時ベクトルへの遷移 | 1.5 節、`latency_transform` | 1 層・1 回の変換だけ |
| 式 (1)：$j = H_i(x) = \\mathrm{concat}(u_{i1} > 0, …)$、Fig. 6 | `compare_anchor_pairs`・`bits_to_index` | 番号は 0 始まり。1 つ目を最上位ビット（Fig. 6 の読み方と同じ） |
| 式 (2)(3)：$y = \\sum_i S_i^x$（複数の表の行の和） | 単一の表は `latency_transform`、複数の表は Route A の `multi_lut_transform` | 表の値は教員が乱数で作った固定の値（原典は学習で決める） |
| III 章：surrogate gradient・誤差逆伝播による学習 | 扱わない（概念の紹介のみ） | 固定した LUT の forward の計算だけ |

**この教材の LUT は、原典の学習済みの AI モデルの再現ではありません。** 原典が述べる大規模なアーキテクチャ（Deep SNN・SNN Transformer など）も扱いません。
**LUT による計算**（与えられた表から行を選んで足す）と、**機械学習で表の値（入力から出力への写像）を獲得すること**は別のことです。この教材は前者だけを扱います（Route A の実験 A4 の `LabelLUT` は、学習データで各行に現れたラベルの票を数えるだけで、勾配による学習ではありません）。
""")
    md(TEACHER + "　**原典 Fig. 16 に対応する独自のデモ：3×3 の二値画像 → 9 ビット → LUT の番号**。画像を左上から右へ、行ごとに読んで 9 ビットにし、"
       "あなたの `bits_to_index` で 0〜511 の番号にします（未実装なら [スキップ]）。`MY_IMAGE` を書きかえて、番号の変化を見てください。")
    code('''
IMAGES = snndata.image_3x3_patterns(seed=3)
MY_IMAGE = [[0, 0, 0], [0, 0, 0], [1, 1, 1]]        # ← 書きかえてみる
IMAGES["MY_IMAGE"] = MY_IMAGE
snnviz.show_images({k: snndata.flatten_image(v) for k, v in IMAGES.items()}, (3, 3), title="3×3 の二値画像")
rows = []
for name, img in IMAGES.items():
    bits = snndata.flatten_image(img)
    idx = run_if_implemented(bits_to_index, bits)
    if idx is None:
        break
    rows.append([name, "".join(map(str, bits[:3])) + " " + "".join(map(str, bits[3:6])) + " " + "".join(map(str, bits[6:])), idx])
if rows:
    snnviz.table(rows, ["画像", "9 ビット", "LUT の番号（0〜511）"])
    print("3×3 なら全パターンは 2^9 =", 2 ** 9, "行。4×4 なら 2^16 =", 2 ** 16, "行、8×8 なら 2^64 ≈", f"{2 ** 64:.2e}", "行（表として保存できない）")
''')
    md("""
- 3×3 のパッチなら、**意味のない模様も含めたすべての 512 パターン**に 1 行ずつ割り当てられます（原典 VIII-D の主張）。画像が大きくなると、行の数は 2^(画素数) で急に増えます。
- CNN の畳み込み（重み付き和）と、LUT による直接参照は、**計算の中身も、汎化の仕方も同じではありません**。ここでは「入力のパターン → 番号 → 行」という仕組みだけを見ています。
""")

    # ==================================================================
    # Stage 1 の実験
    # ==================================================================
    stage("Stage 1 の実験 C1〜C5（全員）", """
各実験は、未実装の関数があると [スキップ] になります（実装した後にもう一度実行してください）。**実行する前に「予想」を書きましょう。**
""")
    q = experiment(b, "C1", "ANN と LIF：入力・重み・膜電位・発火",
                   "同じ入力の強さに対して、人工ニューロンの出力（連続値）と、LIF ニューロンの発火回数・最初の発火の時刻（潜時）を比べる",
                   "入力が強いほど ANN の出力は？ LIF の発火回数は？ 最初の発火は早くなる？ 遅くなる？",
                   "入力の強さ（0.5〜3.0）、LIF の時定数 tau（10 と 3）",
                   "dt=1、閾値 1、50 ステップ、重み 1・バイアス 0 の 1 入力の人工ニューロン",
                   ["人工ニューロンの出力と、LIF の発火回数は、入力の強さに対してどう変わったか（比例？ 段差？）",
                    "入力が弱いとき、LIF はなぜ発火しないことがあるか（漏れの役割）",
                    "「強い入力ほど早く発火する」という性質を使うと、入力の強さを**時刻**で表せる。発火回数で表す方法との違いは？"])
    code('''
strengths = [0.5, 0.9, 1.05, 1.2, 1.5, 2.0, 3.0]
rows = []
for tau in (10.0, 3.0):
    p = dict(snnmodels.DEFAULT_LIF, tau=tau)
    for s in strengths:
        y = run_if_implemented(ann_forward, [s], [[1.0]], [0.0])
        tr = run_if_implemented(snnmodels.simulate_lif, [s] * 50, lif_step, p)
        if y is None or tr is None:
            rows = []
            break
        rows.append([tau, s, y[0], len(tr["spike_times"]), tr["spike_times"][0] if tr["spike_times"] else "発火なし"])
    if not rows:
        break
if rows:
    snnviz.table(rows, ["tau", "入力の強さ", "ANN の出力", "LIF の発火回数（50 ステップ）", "最初の発火の時刻"])
    snnviz.plot_series({f"tau={tau} 発火回数": ([r[1] for r in rows if r[0] == tau], [r[3] for r in rows if r[0] == tau]) for tau in (10.0, 3.0)}
                       | {"ANN の出力": (strengths, [r[2] for r in rows if r[0] == 10.0])}, "入力の強さ", "出力・発火回数", title="C1")
''')
    think(b, q)
    q = experiment(b, "C2", "スパイクの情報表現：発火回数・発火順序・密な表現・イベント列",
                   "発火回数が同じパターンを、順序の署名で区別できるか。密な表現とイベント列の記憶量を比べる",
                   "3 つのパターンの発火回数のベクトルは同じ？ 署名は？ 発火率 5% のとき、イベント列は密な表現の何分の 1 の記憶量？",
                   "パターン（A・B・C）、発火率（1%〜50%）",
                   "4 ニューロン × 10 ステップ（パターン）、50 ニューロン × 200 ステップ（記憶量）、seed",
                   ["発火回数を辞書のキーにした「分類」は、なぜ 3 つのパターンを区別できなかったか",
                    "要素の数で比べた記憶量（T·N と 2K）と、Python のオブジェクトとして測ったバイト数の比は同じだったか。違うならなぜか",
                    "発火率がどのくらいより大きいと、イベント列のほうが記憶量が大きくなるか"])
    code('''
ok = True
rows, by_count, by_sig = [], {}, {}
for name, ev in PATTERNS.items():
    sig = run_if_implemented(temporal_signature, ev, 4)
    dense = run_if_implemented(events_to_dense, ev, 10, 4)
    back = run_if_implemented(dense_to_events, dense) if dense is not None else None
    if sig is None or back is None:
        ok = False
        break
    counts = tuple(snnmodels.spike_counts(ev, 4))
    by_count.setdefault(counts, []).append(name)
    by_sig.setdefault(sig, []).append(name)
    rows.append([name, counts, sig, "一致" if back == sorted(ev) else "不一致"])
if ok:
    snnviz.table(rows, ["パターン", "発火回数（rate）", "順序の署名", "dense ⇄ events の往復"])
    print("発火回数をキーにした辞書:", by_count)
    print("署名をキーにした辞書  :", by_sig)
''')
    code('''
N, T = 50, 200
rows = []
for rate in (0.01, 0.05, 0.1, 0.3, 0.5):
    ev = snndata.random_events(N, T, rate, seed=2)
    dense = run_if_implemented(events_to_dense, ev, T, N)
    if dense is None:
        rows = []
        break
    rows.append([rate, len(ev), T * N, 2 * len(ev), snnbench.deep_sizeof(dense), snnbench.deep_sizeof(ev)])
if rows:
    snnviz.table(rows, ["発火率", "イベントの数 K", "密：要素の数 T·N", "イベント列：要素の数 2K", "密：バイト（目安）", "イベント列：バイト（目安）"])
    print("※ バイト数は sys.getsizeof の合計の目安（Python のリスト・タプル・整数の大きさを含む。小さな整数は共有される）")
''')
    think(b, q)
    q = experiment(b, "C3", "anchor pair と LUT：潜時ベクトル → ビット → 番号 → 出力ベクトル",
                   "Fig. 6 の形の例で、3 つの表がそれぞれ選ぶ行を確かめ、入力の一部を変えたときに何が変わるかを見る",
                   "anchor に関係するニューロンの順序を入れかえると？ 関係しないニューロンを動かすと？ 順序を保つ小さなずれでは？",
                   "入力の変え方（anchor の 2 つの順序を逆にする／anchor でないニューロンを動かす／全体に小さなずれを加える）",
                   "Fig. 6 の形の例（10 ニューロン、3 つの表、各 3 比較、表の値は教材用の乱数）",
                   ["どの変え方で、どの表の番号が変わったか。それはなぜか",
                    "1 つの表で区別できるパターンは何通りか。3 つの表を合わせると？",
                    "順序を保つ小さなずれで出力が変わらないことは、長所か、短所か（Route A の頑健性）"])
    code('''
def show_c3(label, x):
    rows = []
    for i, lut in enumerate(FIG6["luts"]):
        bits = run_if_implemented(compare_anchor_pairs, x, lut["anchors"])
        if bits is None:
            return False
        idx = run_if_implemented(bits_to_index, bits)
        y = run_if_implemented(latency_transform, x, lut["anchors"], lut["table"])
        if idx is None or y is None:
            return False
        rows.append([i, lut["anchors"], bits, idx, [round(v, 2) for v in y[:4]] + ["…"]])
    print(label, "x =", x)
    snnviz.table(rows, ["表", "anchor pair", "ビット", "番号 j", "選んだ行（先頭 4 個）"])
    return True

x_swap = list(X6); x_swap[0], x_swap[1] = x_swap[1], x_swap[0]      # anchor (0, 1) の順序を逆にする
x_other = list(X6); x_other[9] = 0.5                                 # anchor でないニューロン 9 を動かす
x_shift = [v + 0.1 * ((i % 3) - 1) for i, v in enumerate(X6)]       # 順序を保つ小さなずれ（この例では大小関係が変わらない大きさ）
for label, x in (("元の入力", X6), ("anchor (0,1) を逆に", x_swap), ("ニューロン 9 だけ変更", x_other), ("小さなずれ", x_shift)):
    if not show_c3(label, x):
        break
''')
    think(b, q)
    q = experiment(b, "C4", "表現能力と計算資源：N!、M^N、2^C、到達できない行、演算の回数",
                   "理論上のパターンの数と、実際に作れる番号の数・LUT の大きさ・1 回の計算の演算の回数の関係を整理する",
                   "N=10 で N! は？ C=3 の表で、10 ニューロンのすべての順序から何種類の番号が出る？ 循環する比較 (0,1),(1,2),(2,0) では？",
                   "ニューロンの数 N、時間の bin の数 M、比較の数 C",
                   "小さな N（≤ 7）だけ順列を列挙する。大きな N は math.factorial などの計算だけ（巨大な列挙・表を作らない）",
                   ["N!（順序の数）、M^N（量子化した時刻の割り当ての数）、2^C（表の行の数）は、それぞれ何を数えているか。違いを説明する",
                    "循環する比較で出なかった番号はどれか。なぜ出ないのか（同時発火を許すと？）",
                    "表の行の数を増やすと、1 回の計算で読む値の数は増えるか。保存する値の数は？（時間と記憶のトレードオフ）",
                    "「N! が大きいから SNN の表現能力は ANN より高い」と言い切れないのはなぜか（Stage 4）"])
    code('''
rows = [[n, math.factorial(n), 16 ** n, 2 ** n] for n in (2, 4, 6, 8, 10, 20, 60)]
snnviz.table(rows, ["N", "N!（順序）", "M^N（M=16）", "2^C（C=N の場合）"])
print("60! ≈", f"{math.factorial(60):.2e}", "（原典 Fig. 1 の例。すべてを列挙・保存はしない）")
''')
    code('''
def distinct_indices(n, anchors, allow_ties=False):
    """n 個のニューロンのすべての順序（順列）を列挙し、出てくる番号の集合を返す（n ≤ 7 のみ）"""
    if n > 7:
        raise ValueError("列挙は n ≤ 7 まで（7! = 5040）")
    seen = set()
    values = range(n) if not allow_ties else range(2)
    seqs = itertools.permutations(range(n)) if not allow_ties else itertools.product(values, repeat=n)
    for perm in seqs:
        bits = compare_anchor_pairs(list(perm), anchors)
        seen.add(bits_to_index(bits))
    return seen

for label, n, anchors in (("3 組（5 ニューロン）", 5, [(0, 1), (2, 3), (1, 4)]),
                          ("鎖 (0,1),(1,2)", 4, [(0, 1), (1, 2)]),
                          ("循環 (0,1),(1,2),(2,0)", 3, [(0, 1), (1, 2), (2, 0)])):
    got = run_if_implemented(distinct_indices, n, anchors)
    if got is None:
        break
    ties = distinct_indices(n, anchors, allow_ties=True)
    print(f"{label}：行の数 {2 ** len(anchors)}、同時発火なしで出る番号 {sorted(got)}、"
          f"同時発火ありで出る番号 {sorted(ties)}、出ない番号 {sorted(set(range(2 ** len(anchors))) - got)}")
''')
    code('''
rows = []
for n, d, L, C in ((64, 64, 8, 8), (256, 256, 16, 10), (1024, 1024, 32, 12)):
    a, l = snnmodels.ann_layer_counts(n, d), snnmodels.lut_transform_counts(L, C, d)
    rows.append([f"N={n}, D={d}", a["乗算"], a["加算"], a["パラメータ"], f"L={L}, C={C}", l["比較"], l["加算"], l["1 回で読む値"], l["保存する値"]])
snnviz.table(rows, ["ANN 1 層", "乗算", "加算", "パラメータ（=読む値）", "LUT", "比較", "加算", "1 回で読む値", "保存する値"])
print("ANN の乗算・加算は O(N·D)、LUT は O(L·(C + D))。LUT の保存は O(L·2^C·D)。※ 理論式。実行時間・消費エネルギーではない")
''')
    think(b, q)
    q = experiment(b, "C5", "内部状態と履歴依存性",
                   "最後の入力が同じでも、それより前の入力（履歴）が違うと、LIF ニューロンの内部状態（膜電位）と出力（発火）が変わるかを見る",
                   "時刻 20 の入力は同じ。履歴 B（前半に強い入力）のほうが時刻 20 の膜電位は高い？ 低い？ tau を小さくすると違いは？",
                   "履歴（A：入力なし／B：前半に入力）、時定数 tau（20・5・1）",
                   "閾値 1、dt 1、R 1、v0 0、30 ステップ。時刻 20 の入力（probe）**16.0**、履歴 B の入力 0.9（時刻 5〜13）。"
                   "入力・膜電位は**単位のない量**（教材用の無次元の値）",
                   ["時刻 20 の膜電位の違いは、何によって生まれたか（漏れと積分の役割）",
                    "tau を小さくしたとき、**時刻 19 の膜電位（内部状態）の差**と、**時刻 20 の発火（出力）の差**はそれぞれどうなったか。"
                    "tau は「漏れ（記憶の減衰）」と「1 回の入力の効き方 (dt/tau)·R·I」の両方を変えることに注意して説明する",
                    "発火（出力）が同じでも、膜電位（内部状態）が違うことはあるか。表から例を探す",
                    "ANN の 1 層（ann_forward）は、同じ入力に対していつも同じ出力を返す。内部状態を持つモデルとの違いは？（Route C・D につながる）",
                    "実験 C5-A・C5-B の結果から、「内部状態に履歴が残る」「膜電位の違いとして見える」「発火の違いとして現れる」の 3 つを区別して説明する"])
    code('''
cur_a, cur_b = snndata.history_pair(probe_amplitude=16.0)   # 最後の入力を強くする（tau=20 で、履歴があるときだけ閾値を超える強さ）
rows = []
series = {}
for tau in (20.0, 5.0, 1.0):
    p = dict(snnmodels.DEFAULT_LIF, tau=tau)
    ta = run_if_implemented(snnmodels.simulate_lif, cur_a, lif_step, p)
    tb = run_if_implemented(snnmodels.simulate_lif, cur_b, lif_step, p)
    if ta is None or tb is None:
        rows = []
        break
    rows.append([tau, round(ta["v"][19], 3), round(tb["v"][19], 3), round(ta["v"][20], 3), round(tb["v"][20], 3), ta["spikes"][20], tb["spikes"][20]])
    series[f"tau={tau} 履歴 A"] = ta["v"]
    series[f"tau={tau} 履歴 B"] = tb["v"]
if rows:
    snnviz.table(rows, ["tau", "A：t=19 の v", "B：t=19 の v", "A：t=20 の v", "B：t=20 の v", "A：t=20 の発火", "B：t=20 の発火"])
    snnviz.plot_series(series, "時刻", "膜電位（リセット後）", title="C5：同じ最後の入力・違う履歴")
''')
    md("""
**結果の読み方（C5）**：次の 3 つを区別します。
1. **内部状態に履歴が残る**：履歴 B の入力は時刻 13 で終わりますが、漏れ（減衰）のために膜電位は少しずつしか 0 に戻りません。
2. **内部状態の違いが膜電位の違いとして見える**：時刻 19 の膜電位は A が 0、B が 0 より大きい値です（表の「t=19 の v」）。
3. **その違いが発火（出力）の違いとして現れる**かどうかは、**閾値との関係で決まります**。膜電位が違っても、両方とも閾値に届かない、または両方とも届くなら、発火は同じです。

- **probe の 16.0 は、現象を見せるために選んだ値です。** tau=20 の離散時間の更新（dt=1）では、B だけが発火するのは probe が**約 15.35 以上 20 未満**のときだけです
  （時刻 19 の B の膜電位 0.2446 と、更新式 v_new = v + (dt/tau)(−v + R·I)、閾値の判定 v_new ≥ 1 から計算した境界。A は probe ≥ 20 で発火）。
  「履歴のあるニューロンだけが発火する」ことは**一般的な性質ではありません**。一般に成り立つのは「最後の入力が同じでも、履歴によって内部状態が違い得る」ことです。
- **tau は 2 つのことを同時に変えます**：漏れの速さ（記憶の減衰）と、1 回の入力で増える量 (dt/tau)·R·I（probe 16.0 では tau=20 で 0.8、tau=5 で 3.2、tau=1 で 16）。
  tau=5 では時刻 19 の膜電位は A 0・B 約 0.20 で**内部状態の違いは残っています**が、probe だけで閾値を超えるので両方とも発火し、出力の違いは見えません。
  「時定数が短いと履歴の影響が完全に消える」とは言えません。記憶の減衰だけを見るには、下の C5-A のように tau と probe を固定して比べます。
""")
    md(TEACHER + "　**実験 C5-A：履歴の入力から probe までの待ち時間を変える**（tau=20・probe 16.0 は固定。履歴あり・なしで初期状態・パラメータ・probe は同じ）。内部状態の**減衰**を見ます。")
    code('''
rows = []
p20 = dict(snnmodels.DEFAULT_LIF, tau=20.0)
for probe_time in (15, 20, 22, 23, 30, 50):          # 履歴 B の最後の入力は時刻 13。待ち時間 = probe_time − 13
    cur_a, cur_b = snndata.history_pair(n_steps=probe_time + 5, probe_time=probe_time, probe_amplitude=16.0)
    ta = run_if_implemented(snnmodels.simulate_lif, cur_a, lif_step, p20)
    tb = run_if_implemented(snnmodels.simulate_lif, cur_b, lif_step, p20)
    if ta is None or tb is None:
        rows = []
        break
    t = probe_time
    rows.append([t - 13, round(ta["v"][t - 1], 4), round(tb["v"][t - 1], 4), round(tb["v"][t - 1] - ta["v"][t - 1], 4), ta["spikes"][t], tb["spikes"][t]])
if rows:
    snnviz.table(rows, ["待ち時間（ステップ）", "A：probe の直前の v", "B：probe の直前の v", "差（B − A）", "A：probe で発火", "B：probe で発火"])
    print("差（内部状態の違い）は待ち時間とともに小さくなるが、0 にはならない。発火の違いは、差が閾値までの距離を埋められる間だけ現れる")
''')
    md(TEACHER + "　**実験 C5-B：probe の強さを変える**（tau=20・probe の時刻 20 は固定）。内部状態と**発火の閾値の関係**を見ます。")
    code('''
rows = []
p20 = dict(snnmodels.DEFAULT_LIF, tau=20.0)
for amp in (8.0, 15.0, 16.0, 19.9, 20.0, 24.0):
    cur_a, cur_b = snndata.history_pair(probe_amplitude=amp)
    ta = run_if_implemented(snnmodels.simulate_lif, cur_a, lif_step, p20)
    tb = run_if_implemented(snnmodels.simulate_lif, cur_b, lif_step, p20)
    if ta is None or tb is None:
        rows = []
        break
    rows.append([amp, round(ta["v"][19], 4), round(tb["v"][19], 4), ta["spikes"][20], tb["spikes"][20]])
if rows:
    snnviz.table(rows, ["probe", "A：t=19 の v", "B：t=19 の v", "A：t=20 の発火", "B：t=20 の発火"])
    print("t=19 の膜電位（内部状態）は probe の強さによらず A と B で違う。発火の違いが出るのは、probe が一部の範囲（約 15.35〜20）にあるときだけ")
''')
    think(b, q)
