# CLAUDE.md：F-3 出会いとマッチングのアルゴリズム 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/teacher_guide.md`・`docs/model_assumptions.md`・`docs/data_audit.md`・`docs/legacy_f3_f4_mapping.md` を読むこと。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピック（特に F1・F4）に触れない**。親 README は F3 の部分だけ。ディレクトリ名は変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（21 関数、必須 12・選択 9）は **Notebook の中**。セルは「# 【学生実装課題：Level N】F3-…」で始め、関数の定義だけ。必須の実験は選択の関数に依存しないこと。選択の実験の関数名は `optional_` で始める。
- **公開するコードに推薦・マッチング・家計・配分・シミュレーションの完成コードを書かない**。参照実装・誤りの例は `solutions/`（Git 管理外）。教員提供のモジュールは学生の関数を引数で受け取る。
- データ：公開統計（e-Stat・統計局）と O*NET 31.0（CC BY 4.0）だけを同梱。**利用条件を確認できないデータは同梱しない**（`data/optional/README.md`）。実測と仮定を区別する（`docs/model_assumptions.md`）。
- 倫理：人の価値をランキングしない、性別で役割を固定しない、結婚などを成功の条件にしない、個人情報を集めない。
- 片側の人数は既定で 300 まで（`matchbench.check_size`）。実測していない数値を書かない。教科書のコードを import しない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認の手順は `docs/teacher_guide.md`。
