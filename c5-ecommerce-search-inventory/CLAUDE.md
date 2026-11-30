# CLAUDE.md：C-5 ECサイトの商品検索・在庫管理 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/teacher_guide.md`・`docs/textbook_dependency_audit.md` を読むこと。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は C5 の部分だけ。ディレクトリ名・課題名は変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（18 関数、必須 14）は **Notebook の中**。セルは「# 【学生実装課題：Level N】C5-…」で始め、関数の定義だけ。必須は選択に依存しないこと。
- 「# 【教員提供：索引の組み合わせ】」セル（make_store など）は学生の関数を組み合わせる教員コード。tests/notebook_tasks.py もこのセルを読み込む。
- **公開するコードに検索・在庫更新・索引の維持の完成コードを書かない**。参照実装・誤りの例は `solutions/`（Git 管理外）。
- 異常な入力の扱いは教材全体で統一（見つからない検索は None、在庫不足の販売は False、不正な値・重複は ValueError、存在しない ID の削除・更新は KeyError、失敗した処理はデータを変えない）。
- 既定の N は 10 万まで。上限なしの重い実験を書かない。実測していない数値を書かない。
- 教科書のコードを import しない・配置手順を書かない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認の手順は `docs/teacher_guide.md`。
