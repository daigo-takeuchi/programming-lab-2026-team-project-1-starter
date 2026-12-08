# CLAUDE.md：D2 配送ルートの最適化 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/teacher_guide.md`・`docs/model_assumptions.md`・`docs/dataset_audit.md`・`docs/japan_dataset_audit.md`・`docs/legacy_mapping.md` を読むこと。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は D2 の部分だけ。ディレクトリ名は変えない。正式タイトルは「D2：配送ルートの最適化」のまま。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（17 関数、必須 10・選択 7）は **Notebook の中**。セルは「# 【学生実装課題：Level N】D2-…」で始め、関数の定義だけ。必須の実験は必須の関数だけを使う。選択の実験の関数名は `optional_` で始める。
- **公開するコードに距離行列・ルート評価・探索・最短経路・スケジュールの完成コードを書かない**。参照実装・誤りの例は `solutions/`（Git 管理外）。教員提供のモジュールは学生の関数を引数で受け取る。
- データ：同梱は Amazon（CC BY-NC 4.0）・OpenStreetMap（ODbL）・ドローン（CC BY 4.0）の小さな抜粋だけ。**利用条件を確認できないデータは同梱しない**（`data/optional/README.md`）。架空の注文を実配送の記録と呼ばない。緯度経度をメートルとして扱わない。
- 元データの取得・加工は `scripts/prepare_real_data.py`（取得済みの元ファイルを読む）。追加のダウンロードは小さく（C ドライブの空きが少ない）、Overpass は 1 回の小さな問い合わせだけ。
- 全探索は N ≤ 8。実測していない数値を書かない。教科書のコードを import しない。実機の制御・飛行計画に使える教材にしない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認の手順は `docs/teacher_guide.md`。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- グラフの日本語フォントの正本は `visual_style.py`（D3 と同じファイル。トピックごとに書き換えない）。自動導入は Google Colab のランタイムの中だけ、ほかの環境では何もインストールしない。見つからないときは英語のラベルにする。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトに距離・経路・巡回順序の完成コードを書かない（手順の図は手で求めた値を書く）。
