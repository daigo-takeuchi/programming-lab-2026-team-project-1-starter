# D3 の図表の出典と作り方（D3 v1.2 Visual Learning Edition。Phase 1 試作 → Phase 1.2 で可読性を改訂）

**教員用のファイルです。** このファイル・`figures/`・`figure_sources/` は学生の配布物（`scripts/build_student_package.py` の ALLOWLIST）に含めません。図表は学生用 Notebook の Markdown セルに Base64 の画像（Data URI）として埋め込まれています（v1.2）。

- 図の生成：`figure_sources/make_figures.py`（starter リポジトリの直下で `PYTHONDONTWRITEBYTECODE=1 c1-web-attack-detection/.venv/bin/python d3-earthquake-route-planning/figure_sources/make_figures.py`）
- 試作の Notebook の作成：`python tools/visual_learning/vlembed.py --topic-dir d3-earthquake-route-planning --notebook main`（`ext` も同様）
- 検証：`python tools/visual_learning/vlverify.py --topic-dir d3-earthquake-route-planning --notebook main --data-baseline <基準>`

| ID | 題 | 種類 | 使ったデータ | 出典・ライセンス | 画像 |
| --- | --- | --- | --- | --- | --- |
| D3-Fig01 | この課題で扱う地域：東京都区部の主要道路（実データ） | 既存の実データから生成した図 | `data/real/tokyo_major_roads_nodes.csv`、`data/real/tokyo_major_roads_edges.csv`、`data/real/tokyo_rail_stations.csv` | © OpenStreetMap contributors（ODbL 1.0）、駅：国土数値情報 N02 | `figures/D3-Fig01.png`（118,983 B、1000×1160） |
| D3-Fig04 | 辺の重み・向きと Python の辞書の対応（Tiny の basic、架空） | 架空データを用いた説明図 | `data/tiny/tiny_graphs.json` | ― | `figures/D3-Fig04.png`（24,571 B、1000×560） |
| D3-Fig03 | 地図からグラフへ：交差点はノード、道路は辺（東京湾岸の実データ） | 既存の実データから生成した図 | `data/real/tokyo_waterfront_roads_nodes.csv`、`data/real/tokyo_waterfront_roads_edges.csv`、`data/real/tokyo_waterfront_places.csv` | © OpenStreetMap contributors（ODbL 1.0） | `figures/D3-Fig03.png`（92,884 B、1000×600） |
| D3-Tab01 | 道路ネットワークのデータ構造（CSV の列 → graph の辞書 → 使う場面） | 表 | （表） | ― | `figure_sources/tables/D3-Tab01.md` |
| D3-Tab02 | 災害シナリオと評価指標の対応（Stage 3 の見通し） | 表 | （表） | ― | `figure_sources/tables/D3-Tab02.md` |
| D3-Fig05 | 平常時と道路閉塞時の経路の比較（東京湾岸、架空の閉塞） | シミュレーション結果 | `data/real/tokyo_waterfront_roads_nodes.csv`、`data/real/tokyo_waterfront_roads_edges.csv`、`data/real/tokyo_waterfront_places.csv` | © OpenStreetMap contributors（ODbL 1.0） | `figures/D3-Fig05.png`（95,496 B、1000×1140） |
| D3-Fig02 | 大震災発生時の交通規制（第一次）の構造：誰がどこを通れないか | 既存の実データから生成した図 | `data/real/tokyo_major_roads_nodes.csv`、`data/real/tokyo_major_roads_edges.csv`、`data/official/keishicho_earthquake_rules.json` | © OpenStreetMap contributors（ODbL 1.0）、規制：警視庁ホームページ（教材の作成者が構造化） | `figures/D3-Fig02.png`（134,181 B、1000×1290） |

架空の値の図は、教材の Mini・Tiny のデータや学生実装課題の答えを使っていません。実データの図は、配布済みのデータをそのまま集計・描画したもので、新しいデータは取得していません。
