# CLAUDE.md：A-2 基本的なソートアルゴリズムの性能比較 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/teacher_guide.md`・`docs/textbook_dependency_audit.md` を読むこと。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は A2 の部分だけ。ディレクトリ名・課題名は変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（11 関数、必須 7）は **Notebook の中**。セルは「# 【学生実装課題：Level N】A2-…」で始め、関数の定義だけ。必須は選択に依存しないこと。
- **公開するコードにソートアルゴリズムの完成コードを書かない**（疑似コードも「日本語の手順」まで）。参照実装・誤りの例は `solutions/`（Git 管理外）。
- 教科書のコード（chap06 の各ファイル）を import・コピーしない・配置手順を書かない。参照実装も教科書とは独立に書く（partition は Lomuto・末尾 pivot）。
- 比較回数・書き込み回数の定義は `sortbench.count_operations`（要素の比較、ソート中のリスト a への代入）。変えるときはテスト・Notebook・README をそろえる。
- 既定の N は O(N²) で 3,000、その他 30,000 まで（`sortbench.check_size`）。再帰の上限を上げない。実測していない数値を書かない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認の手順は `docs/teacher_guide.md`。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- グラフの日本語フォントの正本は `visual_style.py`（D3 と同じファイル。トピックごとに書き換えない）。自動導入は Google Colab のランタイムの中だけ、ほかの環境では何もインストールしない。見つからないときは英語のラベルにする。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトにソートの完成コードを書かない（手順の図は手で求めた値を書く）。
