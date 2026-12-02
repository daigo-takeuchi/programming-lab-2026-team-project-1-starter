# E3：神経回路モデリング — ANN・SNN 比較と Spiking Manifesto の実装 ― 統合 Starter v1.0

## 研究テーマ（提案）：スパイクのタイミングで計算する — ANN・SNN・Manifesto 型計算のデータ構造とアルゴリズムの比較

人工ニューラルネットワーク（ANN）と、スパイク（発火）で情報を表すスパイキング・ニューラルネットワーク（SNN）を、
**データ構造とアルゴリズム**の視点で比べます。中心の題材は、E. M. Izhikevich の
**Spiking Manifesto**（arXiv:2512.11843v2）が提案する「スパイクのタイミング（潜時）を比較し、その結果のビット列で表（LUT）の行を選ぶ」計算です。

| 研究者（代表的な考え方） | この課題での位置づけ | 主に扱う場所 |
| --- | --- | --- |
| Hinton（階層的な表現の学習） | ANN の層：行列とベクトルの積と ReLU | Stage 1A、比較 |
| Hopfield（再帰的なダイナミクス） | 対称な結合・非同期更新・エネルギー関数による連想記憶 | Route C |
| Izhikevich（スパイクとタイミング） | LIF・潜時・anchor pair・LUT、Izhikevich モデル | Stage 1、Route A、Appendix |

### 3 つを区別します
1. **通常の ANN**：実数のベクトルを、行列積と非線形関数で変換する。
2. **通常の SNN のシミュレーション**：膜電位を時間で積分し、閾値でスパイクを出す（LIF など）。
3. **Manifesto 型の計算**：潜時ベクトルの anchor pair を比べる → ビット列 → 整数の番号 → LUT の行 → ベクトルの和。

Manifesto 型の計算は **SNN 一般の定義ではありません**。また、Hopfield ネットワークは **SNN ではなく**、
Hopfield の「エネルギー」は**数学の関数**で、計算機の消費エネルギーではありません。
この Starter の実験では**消費電力・消費エネルギーを測りません**（演算・イベント・メモリの量を数え、実行時間を測るだけ）。

## 1. 研究ルート（チームで 1 つ選ぶ）

| ルート | テーマ | 学生実装課題 |
| --- | --- | --- |
| A | Manifesto 型スパイク計算（複数の LUT・量子化・記憶量・頑健性） | 5 |
| B | 疎な表現とイベント駆動の計算（O(T·N²)・O(T·E)・Σ d_out） | 4 |
| C | Hopfield ネットワークと連想記憶（非同期更新・sign(0) の約束） | 5 |
| D | Reservoir computing と時間的な記憶（washout・漏れのない評価・delay line との比較） | 5 |

- **全員必須（共通 Core）**：9 課題（Stage 1A：5、Stage 1B：4）。
- **チームの必須の合計**：Core 9 ＋ 選んだルート 4〜5 ＝ **13〜14 課題**。**すべてのルートを解く必要はありません。**
- **発展（Appendix、選択）**：4 課題（Izhikevich モデル・STDP・伝達の遅延・Recurrent LUT）。未実施でも減点しません。

## 2. Notebook の構成（`E3_spiking_neural_network_starter.ipynb`、1 つだけ）

| Stage | 内容 |
| --- | --- |
| Stage 0 | 研究の全体像・用語・環境の確認・ルートの選択・Demo 1〜5（課題の答えではない別のモデル） |
| Stage 1A | ニューロンとスパイクの基礎（ANN の層と 2 層の例・LIF・密な表とイベント列・発火の順序） |
| Stage 1B | Manifesto 型の計算（anchor pair の比較・ビット列 → 番号・LUT の行・潜時の変換）、原典との対応、実験 C1〜C5（C5-A・C5-B を含む） |
| Stage 2 | 選んだルート A〜D の課題と実験 |
| Stage 3 | 研究課題 RQ1〜RQ10 |
| Stage 4 | 比較と考察（時間・領域計算量、時間と記憶のトレードオフ、省エネルギー性について言えること・言えないこと、公平な比較） |
| Stage 5 | 独自研究（全員必須） |
| Appendix | 発展課題、Spiking reservoir、イベントのキュー、CPU と GPU（任意）、GCP（任意） |

学生実装課題のセルは `# 【学生実装課題` で始まり、本体は `raise NotImplementedError("学生実装課題")` になっています。
各課題の直後の **【動作確認】** のセルで、[OK]・[NG]・[未実装]・[エラー] が表示されます。

## 3. 研究課題（Research Questions）
RQ1〜RQ10 は Notebook の Stage 3 にあります（例：発火回数が同じでもタイミングで違う情報を表せるか／密な表現と疎なイベント列で記憶量はどう違うか／
LUT による情報処理の利点と制約は何か／再帰結合を持つ回路は過去の情報をどう保持するか）。

## 4. フォルダの構成

| ファイル | 内容 |
| --- | --- |
| `E3_spiking_neural_network_starter.ipynb` | 学生用 Notebook（出力なし） |
| `README.md`・`TASKS.md` | この説明・課題の一覧 |
| `AI_LEARNING_GUIDE.md` | 生成 AI を学習に使うときのルール |
| `COLAB_GUIDE.md` | Google Colab での使い方 |
| `DATA_SOURCES.md`・`REFERENCES.md` | データの出所（すべて合成データ）・参考文献 |
| `snndata.py` | 【教員提供】合成データ（固定の seed） |
| `snnmodels.py` | 【教員提供】シミュレーションの枠組み・比較用の基準・readout の fit |
| `snncheck.py` | 【教員提供】動作確認・進み具合・unittest の実行 |
| `snnviz.py` | 【教員提供】可視化（matplotlib がなければ表で表示） |
| `snnbench.py` | 【教員提供】実行時間・メモリの測定、GPU の任意実験 |
| `snnenv.py` | 【教員提供】環境の確認・ルート |
| `tests/` | unittest（課題ごとのテスト・教員提供コードのテスト） |
| `requirements.txt` | 必要なライブラリ |

教員提供のファイルは編集しなくてかまいません（課題の答えは含まれていません）。

## 5. 環境の構築と実行
- **Python 3.10 以上**。必須のライブラリは **NumPy** だけです（matplotlib は任意、PyTorch は GPU の任意実験だけ）。
- **ローカル**（VS Code・Jupyter）：
  ```
  python -m venv .venv
  .venv\Scripts\activate          # Windows（macOS・Linux は source .venv/bin/activate）
  pip install -r requirements.txt
  ```
  Notebook を開き、上から順に実行します。
- **Google Colab**：`COLAB_GUIDE.md` を見てください。**必修の課題は CPU のランタイムで完了できます。**
- **テスト**：
  ```
  python -m unittest discover -s tests                       # 保存した Notebook の関数をテスト（未実装はスキップ）
  E3_FINAL_ROUTES=A python -m unittest discover -s tests     # 提出前：Core と Route A の未実装を「失敗」として数える
  ```
  Windows の PowerShell では `$env:E3_FINAL_ROUTES="A"; python -m unittest discover -s tests`。
  Notebook の Stage 4 の最後のセル（`snncheck.run_tests(globals())`）は、**今のカーネルの関数**でテストします（Colab 向け）。

## 6. チームでの共同作業
- Notebook は 1 つです。課題を分担する場合も、**同じ Notebook のセルを担当ごとに編集**し、こまめに保存・コミットします。
- 出力付きの Notebook や `results/` の大きなファイルは、チームで決めたルールに従ってコミットします（`results/` は既定で Git 管理外）。

## 7. この Starter の約束（原典との違いを含む）
| 項目 | この Starter | 原典・一般的な書き方との違い |
| --- | --- | --- |
| 番号 | 0 始まり（ニューロン 0〜N−1、表の行 0〜2^C−1） | 原典の図は x1, x2, …（1 始まり） |
| 比較 | `x[a] > x[b]` なら 1（**同時発火は 0**） | — |
| ビットの順序 | **最初のビットが最上位**（[0,1,1] → 3） | 原典 Fig. 6 と同じ読み方 |
| 量子化の番号 | bin 番号 0〜M−1、**1 つ目の anchor が最上位の桁** | 原典 VIII-C は bin 1〜m、1 つ目の anchor が最下位の桁（表の行の並びが違うだけ） |
| LUT の出力 | 選んだ行の**和**（正規化しない） | — |
| 結合（Route B） | `W[src][dst]`（行が送り手） | Route D の `W_res` は行が受け手（行列とベクトルの積の約束） |
| Hopfield | 非同期更新、局所場 0 なら今の値のまま | — |
| Izhikevich | 発火の判定とリセットを同じステップの最後に行う | 原典のプログラムは次のステップの最初（発火の時刻が 1 ms ずれ得る） |

## 8. 既知の制約
- 原典の図・本文・著者のコードは複製していません（原典の値の再現ではなく、同じ「形」の独自の小さな例を使います）。
- 実験はすべて**合成データ**で、実際の神経活動のデータは使いません。
- 実行時間は Python の実装とその環境の値です。演算の回数が少なくても、実行時間・消費エネルギーが同じ割合で減るとは限りません。
- 原典の「千倍の改善」は著者の提案・見通しであり、この Starter の実験はそれを実証するものではありません。

## 9. 旧版からの変更
旧版（複数の Notebook・`ann.py`・`lif_snn.py`・`spike_lut.py` などの分割されたファイル）は、単一の Notebook と教員提供のモジュールに統合しました。
旧版の対応は教員用の文書（`docs/legacy_mapping.md`、配布物には含めない）にあります。
