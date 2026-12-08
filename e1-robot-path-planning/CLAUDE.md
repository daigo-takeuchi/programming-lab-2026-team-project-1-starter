# CLAUDE.md：E1 経路計画 統合 Starter（教員の開発用。学生には配布しない）

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/legacy_mapping.md` を読むこと。
学生向けの生成 AI の方針は `AI_LEARNING_GUIDE.md`（配布物に入る）。このファイルは配布物に入らない。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は E1 の部分だけ（難易度の変更は教員の承認後）。
- **E1 の正式なトピック名「自律移動ロボットの経路探索アルゴリズム」とディレクトリ名 `e1-robot-path-planning` は変えない。**
  研究テーマ（経路計画と障害物回避アルゴリズムの比較研究）は Notebook・README の中だけ。
- **公開リポジトリに、教員の環境の情報（ホームディレクトリのパス・教員専用のフォルダの場所・研究用の環境）を書かない。**
  教員専用の場所は環境変数（`E1_SOLUTIONS_DIR`・`E1_AUDIT_DIR`）で渡す。
- **教材の正本は `scripts/build_notebook.py` と `scripts/nb_stage0_1.py`・`nb_stage2.py`・`nb_stage3_5.py`**（ipynb を直接編集しない。
  出力を含めずにコミットする。セルの id は決定的）。地図は `scripts/make_maps.py`（`--check` で再現を確かめる）。
- **単一のメイン Notebook＋Stage 0〜5**。学生実装課題 28 関数はすべてメイン Notebook の中（管理スクリプトの main_notebook・
  expected_student_functions で検証できるように）。Level 1：共通必須コア 8、Level 2：ルート別（A 6・B 4・C 5）、Level 3：発展（D 3・共通 2）。
  セルは「# 【学生実装課題：Level N】E1-…」で始め、関数の定義だけ。
- **公開するコード（モジュール・テスト・Notebook・scripts/）に、学生課題の完成コードを書かない**。テストの期待値は手計算、
  `tests/common.py` の独立した確認（すべての辺の緩和をくり返す最短コスト・細かい間隔の距離の検査・決められた値を返す乱数）。
  参照実装・誤りの例は Git 管理外の教員専用の場所に置く。教員提供のモジュールに、学生課題と同じ処理（経路の復元など）を同じ書き方で入れない
  （`build_student_package.py` が 3 行の一致を調べる）。
- 配布するモジュールに、任意のコードの実行（exec・eval・compile）・subprocess・外部への通信を入れない（例外は tests/notebook_tasks.py の exec）。
- **Run All で外部への接続・データのダウンロード・外部のシミュレータ（ROS 2・Nav2・Gazebo・MuJoCo）・実機を使わない。**
  実機の接続・動作の経路を作らない（Stage 4 は読むだけ）。
- データはすべて人工（synthetic）。公開ベンチマーク（Moving AI など）はライセンスを確かめて教員が判断するまで同梱しない。
- 一時ファイルは一意の作業フォルダに置き、削除しない（`run_reference_check.py` は作業フォルダを残し、場所と大きさを表示する）。

## 開発環境

- Python：c1 の `.venv`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。matplotlib のない確認は /usr/bin/python3。
- 確認：`scripts/run_reference_check.py --states --notebook`・`--mutations --notebook`、`scripts/build_student_package.py`（2 回作って SHA-256 が同じこと）。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- E1 は図の文字が英語のため、`visual_style.py` を同梱しない（visual_style は Colab でのフォント導入に subprocess を使い、`build_student_package.py` の FORBIDDEN_MODULES に当たるため）。文字の大きさ・DPI は visual_style と同じ値を `pathviz._RC` に持つ。日本語フォントの導入はしない。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトに経路計画・衝突判定・追従の完成コードを書かない（手順の図は手で求めた値を書く）。
