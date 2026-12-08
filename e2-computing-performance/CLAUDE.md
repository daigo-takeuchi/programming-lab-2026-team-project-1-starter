# CLAUDE.md：E2 計算性能 統合 Starter（教員の開発用。学生には配布しない）

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/legacy_mapping.md` を読むこと。
学生向けの生成 AI の方針は `AI_LEARNING_GUIDE.md`（配布物に入る）。このファイルは配布物に入らない。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README の難易度の変更は教員の承認後。
- **E2 の正式なトピック名「CPU・GPU・TPU による計算性能とアルゴリズムの関係」とディレクトリ名 `e2-computing-performance` は変えない。**
  研究テーマ（CPU・GPU における計算性能と計算量の比較研究）は Notebook・README の中だけ。
- **公開リポジトリに、教員の環境の情報（ホームディレクトリのパス・教員専用のフォルダの場所・研究用の環境）を書かない。**
  教員専用の場所は環境変数（`E2_SOLUTIONS_DIR`）で渡す。
- **教材の正本は `scripts/build_notebook.py` と `scripts/nb_stage0_1.py`・`nb_stage2.py`・`nb_stage3_5.py`**（ipynb を直接編集しない。
  出力を含めずにコミットする。セルの id は決定的 e2-NNN）。
- **単一のメイン Notebook＋Stage 0〜5＋Appendix**。学生実装課題 37 単位（Level 1：Stage 1・2 の 18、Level 2：A 4・B 4・C 5・D 4、
  Level 3：E 2）。関数の定義 43（うちトップレベル 35。ArrayStack・RingQueue のメソッド 8 を含む）。セルは「# 【学生実装課題：Level N】E2-…」で始め、
  定義だけ。土台のクラス（StackBase・QueueBase）は「# 【学生実装課題の準備】」のセル。
- **公開するコード（モジュール・テスト・Notebook・scripts/）に、学生課題の完成コードを書かない**。テストの期待値は手計算・標準の機能
  （list・deque・bisect・sorted・NumPy）による独立した確認・仕様の手順で数えた回数。参照実装・誤りの例は Git 管理外の教員専用の場所に置く。
- 配布するモジュールに、任意のコードの実行（exec・eval・compile）・subprocess・外部への通信を入れない（例外は tests/notebook_tasks.py の exec と、設定のセルの ZIP の展開の関数を読み込む tests/test_colab.py の exec）。
- **Run All で外部への接続・データのダウンロード・インストール・Google Drive のマウント・認証をしない。**GPU は実際に計算できたかで判定し、
  GPU の値を作らない（使えなければ理由を表示してスキップ）。大きな配列は `perfmemory.check_budget` で見積もってから作る。
- データはすべて合成（`perfdata.py`、seed 固定）。旧版の `textbook/`（第三者の著作物。Git 管理外）は使わない・配布しない・削除しない。
- 一時ファイルは一意の作業フォルダ（mktemp -d）に置き、削除しない。

## 開発環境

- Python：c1 の `.venv`（3.12.3、nbformat・nbclient・ipykernel・matplotlib、torch なし）を借用。新しい venv を作らない。
  torch（CPU）の経路と matplotlib のない確認は /usr/bin/python3。**CUDA・PyTorch・CuPy を新しく入れない。**
- 確認：参照実装の差し込み・状態の検証・誤りの例（mutation）は教員専用の場所のツール（Git 管理外。場所は公開しない）。
  `scripts/build_student_package.py`（2 回作って SHA-256 が同じこと）、`tests/test_student_package.py`（教員用。ZIP には入らない）。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- E2 は図の文字が英語のため、`visual_style.py` を同梱しない（visual_style は Colab でのフォント導入に subprocess を使い、`build_student_package.py` の FORBIDDEN_MODULES に当たるため）。文字の大きさ・DPI・図の大きさ（8 × 5）は visual_style と同じ値を `perfviz._RC` に持つ。日本語フォントの導入はしない。
- 可視化の改訂で計算・学生実装・データ・テスト・測定の方法を変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトに学生課題の完成コード・実測値を書かない（理論・模式図は手で求めた値、仮想の値と明記する）。
