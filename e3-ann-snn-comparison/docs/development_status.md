# E3 統合 Starter v1.0：開発状況（公開用の要約）

**状態：正式承認（2026-12-02、教員）。**難易度：概念 ★★★★☆・実装 ★★★☆☆・総合 ★★★★☆（親 README の難易度表と注記 ※15）。
承認した配布 ZIP：`e3-ann-snn-comparison-starter.zip`、26 ファイル、129,512 バイト、SHA-256 `3d7d73f562af5fbfb8690e519284c1c9327a957162b0be60b841e04a94461154`（承認したコミット `f33de4efb94852be5e84549ae2a89693e6117c68`）。
必須：共通 Core 9 関数＋研究ルート A〜D から 1 つ（4〜5 関数）＝1 チーム 13〜14 関数。発展（Izhikevich・STDP・遅延・Recurrent LUT）は選択。
Notebook の動作確認に加えて unittest の成功を必須とします（未選択のルート・未実装の課題の skip は想定どおり）。
詳しい監査の記録（参照実装・誤りの例の結果・教員の環境の情報）は、Git 管理外の教員専用の場所にあります。

## 構成

- メインの Notebook `E3_spiking_neural_network_starter.ipynb`（Stage 0〜5＋Appendix）。学生実装課題 32
  （Level 1：Core 9、Level 2：Route A 5・B 4・C 5・D 5、Level 3：発展 4）、関数の定義 32（すべてトップレベル）。
- 教員提供のモジュール 6（snnenv・snndata・snnmodels・snncheck・snnviz・snnbench）。必須は NumPy だけ（matplotlib・PyTorch は任意）。
- データ：すべて合成（`snndata.py`、seed 固定）。論文の図表・著者のコード・研究室の神経活動データは使わない。
- LUT は学習なしの情報表現・計算方式として扱う（表の値は与えた固定値）。高度な SNN の学習則は発展に限る。
- 生成：`scripts/build_notebook.py`（`nb_stage0_1.py`・`nb_stage2.py`・`nb_stage3_5.py`）。Notebook を直接編集せず、生成スクリプトを直して再生成する。
- 配布物：`scripts/build_student_package.py` → `dist/e3-ann-snn-comparison-starter.zip`（許可リスト方式、固定の日時で決定的に作る）。

## 検証（概要）

| 項目 | 結果 |
| --- | --- |
| unittest | 159（ZIP の 155＋配布物の検証 4）。参照実装で失敗 0、未実装ではすべてスキップ |
| Notebook の動作確認 | Notebook 全体 121 項目（最終セルの時点の集計 112）。集計の表示が実際の結果と一致することの回帰テストを含む |
| Run All | 未実装・Core のみ・Core＋各ルート・全ルート・matplotlib なし・オフラインで、エラー 0 |
| Windows（ネイティブ Python） | unittest 成功（参照実装・未実装） |
| 変異テスト | 学生の誤り 106 件すべてを検出、等価 7 件は生存（等価判定済み）、教員提供コードへの誤り 15 件すべてを検出 |
| Google Colab（CPU） | 合格（教員が実行。unittest 159・Run All・数値 24 項目がローカルと一致） |
| Google Colab（GPU、Tesla T4） | 合格（GPU 上の計算が CPU・純 Python の結果と一致。GPU の速さは条件にしない） |

未検証：macOS、T4 以外の GPU、日本語のフォントを入れた状態での図の表示（任意の手順）。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：26 ファイル、133,130 バイト、SHA-256 `ae2b2a3df4368b3ea8ef500969c1e7bbf32624d8bf511e336079358cfd217569`。v1.0 の ZIP（SHA-256 `3d7d73f562af5fbfb8690e519284c1c9327a957162b0be60b841e04a94461154`）の記録は上のとおり保持。
