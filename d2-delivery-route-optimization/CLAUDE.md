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
