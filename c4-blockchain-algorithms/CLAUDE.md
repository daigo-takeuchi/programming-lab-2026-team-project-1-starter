# CLAUDE.md：C-4 Blockchain 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に次を読むこと。

1. `CLAUDE.md`（このファイル）
2. `docs/development_status.md`
3. `docs/algorithm_design.md`（データ仕様・PoW・関数一覧・設計上の判断）
4. `docs/textbook_dependency_audit.md`（既存教材の監査・RQ の対応）

## 目的

プログラミング演習Ⅰのチーム課題 C-4「ブロックチェーンの仕組みと計算量」の自己完結型・統合 Notebook Starter。
ハッシュ関数・ハッシュチェーン・改ざん検出・PoW・Merkle Tree を、教科書コードなし・ローカルのシミュレーションで学ぶ。暗号資産・実ネットワークは扱わない。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は C4 の部分だけ。ディレクトリ名・課題名は変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（17 関数、必須 12）は **Notebook の中**。セルは「# 【学生実装課題：Level N】C4-…」で始め、関数の定義だけ。必須は選択に依存しないこと。
- **公開するコード（教員提供モジュール・scripts・tests・Notebook）に、ブロックのハッシュ計算・検証・マイニング・Merkle Root の組み立てを書かない。**
  データの生成は参照実装（`solutions/`、Git 管理外）を読み込む。期待値は「壊し方から決めた値」か、手で書いた入力から hashlib で直接計算した値。
- 参照実装・誤りの例は `solutions/`（Git 管理外）。動作確認は `bccheck.check`。
- PoW は Run All で difficulty 0〜3 だけ。4 は明示的に選んだときだけ。5 以上は理論値。上限なしのマイニングを書かない。
- ハッシュを暗号化と書かない。「衝突が存在しない」「改ざんが不可能」「ハッシュが一致すれば事実」などと書かない。実測していない数値を書かない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認（c4-blockchain-algorithms で）：`<python> scripts/build_notebook.py` → `<python> -m unittest discover -s tests`
  → `<python> scripts/run_reference_check.py --notebook` → `python3 scripts/build_student_package.py --force`。
- データを作り直すとき：`python3 scripts/generate_datasets.py`（参照実装が必要）→ `data/data_dictionary.md` の表を確認。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- グラフの日本語フォントの正本は `visual_style.py`（D3 と同じファイル。トピックごとに書き換えない）。自動導入は Google Colab のランタイムの中だけ、ほかの環境では何もインストールしない。見つからないときは英語のラベルにする。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトにハッシュチェーン・PoW・Merkle Treeの完成コードを書かない（手順の図は手で求めた値を書く）。
