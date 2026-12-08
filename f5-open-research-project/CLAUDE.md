# CLAUDE.md：F5 生成 AI ロボティクス 統合 Starter（教員の開発用。学生には配布しない）

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/teacher_guide.md`・
`docs/legacy_mapping.md`・`docs/final_report.md` を読むこと。学生向けの生成 AI の方針は `AI_LEARNING_GUIDE.md`（配布物に入る）。
このファイルは配布物に入らない（チームのリポジトリへの導入スクリプトも CLAUDE.md を配布しないファイルとして扱う）。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は F5 の部分だけ（難易度の変更は教員の承認後）。
- **F5 の正式なトピック名「自由テーマによるアルゴリズム研究」とディレクトリ名 `f5-open-research-project` は変えない。**
  チームの研究タイトル（生成 AI を用いた自然言語指示に基づくロボット動作計画と安全な実行制御）は Notebook・README の中だけ。
- **教材の正本は `scripts/build_notebook.py` と `scripts/nb_stage0_1.py`・`nb_stage2.py`・`nb_stage3_5.py`**（ipynb を直接編集しない。
  出力を含めずにコミットする。セルの id は決定的）。
- **単一のメイン Notebook＋Stage 0〜5**（2026-12-01 教員決定）。学生実装課題 30 関数はすべてメイン Notebook の中（管理スクリプトの
  main_notebook・expected_student_functions=30 で検証できるように。選択 Notebook・.py に TODO を分散させない）。
  Level 1：共通必須コア 7、Level 2：ルート別の必須（A 4・B 4・E 4＋共通 4・F 3＋共通 4）、Level 3：発展 4。
  セルは「# 【学生実装課題：Level N】F5-…」で始め、関数の定義だけ。
- ルート：A（言語）・B（計画、旧 C を含む）・E（運動制御）・F（ニューロモルフィック）。E・F 共通の 4 関数（ann_forward・lif_step・decode_spikes・
  snn_step）は第2N章で 1 回だけ定義する。未選択のルートの実験は route() で [スキップ]、選んだルートの誤りは隠さない。
- **公開するコード（モジュール・テスト・Notebook・scripts/）に、学生課題の完成コードを書かない**。テストの期待値は手計算か
  `scripts/make_test_cases.py`（状態の列挙＋Bellman–Ford 型の緩和、編集のグラフの探索：別の方法）。
  参照実装・誤りの例は `solutions/`（Git 管理外）。`scripts/make_datasets.py` の重複確認のキーは normalize_command と別の仕様にしている。
- 教員提供の強制チェック（robotsafety・Backend）を、学生の validate_action_sequence の完成解答として使える形にしない（理由コードの体系を変えている）。
- 配布するモジュールに、任意のコードの実行（exec・eval・compile）・subprocess・外部への通信（urllib・http・socket・requests）を入れない
  （`build_student_package.py` が構文木で確かめる。例外は tests/notebook_tasks.py の exec）。LLM の通信のコードは学生が用意する generate_fn。
- **Run All で外部の LLM・モデルのダウンロード・有料サービス・実機・外部コマンドを使わない**（フラグの既定は False、二重の有効化）。
- 実機：機種固有の制御コマンドを推測で書かない。`RealRobotBackend` は既定で無効。今回は実機を動かさない。
- データの由来のラベルを偽らない（assistant_authored は AI コーディング支援が書いた文。LLM-generated・human-authored・student-input と表示しない）。
- 運動制御：制御対象は 1 自由度の関節（robotcontrol）。LQR のゲインは教員が計算（SciPy なし、`scripts/make_control_data.py`）。ANN・SNN は出力層だけを
  リッジ回帰で学習（robotneuro）。**SNN が優れるという結論を前提にしない**。演算数・発火数をエネルギーとして報告しない。
- 既存の SNN 研究・ロボット制御プロジェクト（`~/snn_agent`）を変更・接続・起動・**複製**しない（教育用の制御器・モデルは独立に作った）。MuJoCo の検証には、その `.venv` の Python を
  読み取り専用で借用した（`-I -B`、作業フォルダは scratchpad、前後で git status が同じことを確認）。モデルファイルは複製しない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- MuJoCo の検証：`~/snn_agent/.venv/bin/python -I -B scripts/check_mujoco.py`（MuJoCo 3.13.0）。
- 確認の手順は `docs/teacher_guide.md`。監査の記録は `~/Programming_Lab_2026/teacher_audit/f5/`（/tmp に置かない）。
- C ドライブの空き容量を確かめながら作業する（2 GB 未満で停止、`df /mnt/c`）。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- F5 は `visual_style.py` を同梱しない（visual_style は Colab でのフォント導入に subprocess を使い、`build_student_package.py` の FORBIDDEN_MODULES に当たるため）。文字の大きさ・DPI・図の大きさは visual_style と同じ値を `robotviz._RC` に持つ。日本語フォントは「あれば使う」（自動導入はしない）。ないときは図の中を英数字だけにし、元の日本語の題・軸・凡例は図の上に文字で表示する（`robotviz._t`）。
- Notebook の中の `robotbench.table` は HTML の表（Notebook の外は文字の表。値・列は同じ）。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトに学生課題の完成コードを書かない（正規化・計画・検証・制御・評価の値は手で求めた値か模式の曲線）。SNN が優れるという結論を図表に書かない。
