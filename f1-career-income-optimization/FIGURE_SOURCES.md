# F1 の図表の出典と作り方（v1.3 Visual Learning Edition、Phase 1 試作）

**教員用のファイルです。** 学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）には、まだ含めていません。

- 図の生成：`figure_sources/make_figures.py`（starter リポジトリの直下で `PYTHONDONTWRITEBYTECODE=1 c1-web-attack-detection/.venv/bin/python f1-career-income-optimization/figure_sources/make_figures.py`）
- 試作の Notebook の作成：`python tools/visual_learning/vlembed.py --topic-dir f1-career-income-optimization --notebook main`（`ext` も同様）
- 検証：`python tools/visual_learning/vlverify.py --topic-dir f1-career-income-optimization --notebook main --data-baseline <基準>`

| ID | 題 | 種類 | 使ったデータ | 出典・ライセンス | 画像 |
| --- | --- | --- | --- | --- | --- |
| F1-Fig01 | 4 つのテーマと人生の時間軸 | 概念図・模式図 | なし（架空の値・概念図） | ― | `figures/F1-Fig01.png`（32,197 B、1300×600） |
| F1-Tab01 | 4 つのテーマの入力・計算・出力・比べる指標 | 表 | （表） | ― | `figure_sources/tables/F1-Tab01.md` |
| F1-Fig02 | 1 年ずつ状態を更新する（架空の例） | 架空データを用いた説明図 | なし（架空の値・概念図） | ― | `figures/F1-Fig02.png`（29,894 B、1300×620） |
| F1-Fig03 | 同じ候補でも、基準を変えると順位が変わる（架空の値） | 架空データを用いた説明図 | なし（架空の値・概念図） | ― | `figures/F1-Fig03.png`（29,996 B、1350×620） |
| F1-RFig01 | 公開統計からモデルの入力へ：実データと仮定の区別 | 概念図・模式図 | なし（架空の値・概念図） | ― | `figures/F1-RFig01.png`（52,547 B、1350×720） |
| F1-RFig02 | 不動産取引価格：床面積と取引価格（実データ、種類ごと） | 既存の実データから生成した図 | `data/f1c/housing_prices_small.csv` | 国土交通省 不動産情報ライブラリ（不動産取引価格情報）を加工して作成（公共データ利用規約 第1.0版） | `figures/F1-RFig02.png`（46,341 B、1300×620） |
| F1-RTab01 | データの出典・年・対象・単位と、実データか仮定か | 表 | （表） | ― | `figure_sources/tables/F1-RTab01.md` |

架空の値の図は、教材の Mini・Tiny のデータや学生実装課題の答えを使っていません。実データの図は、配布済みのデータをそのまま集計・描画したもので、新しいデータは取得していません。
