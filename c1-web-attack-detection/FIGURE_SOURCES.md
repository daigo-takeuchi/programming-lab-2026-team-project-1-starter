# C1 の図表の出典と作り方（v1.3 Visual Learning Edition、Phase 1 試作）

**教員用のファイルです。** 学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）には、まだ含めていません。

- 図の生成：`figure_sources/make_figures.py`（starter リポジトリの直下で `PYTHONDONTWRITEBYTECODE=1 c1-web-attack-detection/.venv/bin/python c1-web-attack-detection/figure_sources/make_figures.py`）
- 試作の Notebook の作成：`python tools/visual_learning/vlembed.py --topic-dir c1-web-attack-detection --notebook main`（`ext` も同様）
- 検証：`python tools/visual_learning/vlverify.py --topic-dir c1-web-attack-detection --notebook main --data-baseline <基準>`

| ID | 題 | 種類 | 使ったデータ | 出典・ライセンス | 画像 |
| --- | --- | --- | --- | --- | --- |
| C1-Fig01 | セキュリティ監視プログラムの全体像 | 概念図・模式図 | なし（架空の値・概念図） | ― | `figures/C1-Fig01.png`（40,404 B、1300×640） |
| C1-Tab01 | 5 つのテーマの入力・処理・出力・評価 | 表 | （表） | ― | `figure_sources/tables/C1-Tab01.md` |
| C1-Fig02 | 記録から候補へ：送信元ごとに数えて閾値と比べる（架空の例） | 架空データを用いた説明図 | なし（架空の値・概念図） | ― | `figures/C1-Fig02.png`（31,255 B、1350×640） |
| C1-Fig03 | 評価の 4 つの組み合わせと Precision・Recall（架空の数） | 理論的な関係を示す図 | なし（架空の値・概念図） | ― | `figures/C1-Fig03.png`（36,964 B、1300×640） |
| C1-RFig01 | リアルデータの流れ：元のデータ → 教員の加工 → 配布した CSV → 使う節 | 概念図・模式図 | `data/c1a/network_flows_small.csv`、`data/c1a/network_flows_extended.csv`、`data/c1a/network_flows_window.csv`、`data/c1e/data_transfer_small.csv`、`data/c1c/web_access_log_small.csv`、`data/c1c/web_access_log_extended.csv` | CTU-13 Dataset（Stratosphere Laboratory, CTU）、CC BY。教員が加工／NASA-HTTP（Internet Traffic Archive）、教員が加工 | `figures/C1-RFig01.png`（44,193 B、1350×700） |
| C1-RFig02 | CTU-13 の 3 つの CSV の label の構成（行の数） | 既存の実データから生成した図 | `data/c1a/network_flows_small.csv`、`data/c1a/network_flows_extended.csv`、`data/c1a/network_flows_window.csv` | CTU-13 Dataset（Stratosphere Laboratory, CTU）、CC BY。教員が加工 | `figures/C1-RFig02.png`（33,728 B、1300×620） |
| C1-RTab01 | データごとに確かめられること・確かめられないこと | 表 | （表） | ― | `figure_sources/tables/C1-RTab01.md` |

架空の値の図は、教材の Mini・Tiny のデータや学生実装課題の答えを使っていません。実データの図は、配布済みのデータをそのまま集計・描画したもので、新しいデータは取得していません。
