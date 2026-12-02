# E1 のデータ

すべて**人工的に作った地図**です（実際に測った環境のデータ・公開ベンチマークは含みません）。
大きさ・密度・開始と目標・SHA-256 は `manifest.json` にあります。読み込みは `pathdata.load_map(名前)`・`pathdata.load_scenario(名前)`。

| 種類（kind） | 地図 | 大きさ・解像度 | 用途 |
| --- | --- | --- | --- |
| tiny | tiny_open・tiny_wall・tiny_blocked・tiny_corner・tiny_corner_side・tiny_weighted・tiny_narrow | 2×2〜3×7 | 手計算で確かめる動作確認（到達不能・角のすり抜け・BFS と Dijkstra 法の違い・狭い通路） |
| small | room・corridor・warehouse・multi_obstacle | 12×40〜30×40、0.1 m | 実験 C1 |
| legacy | legacy_simple・legacy_maze・legacy_blocked | 6×10〜11×21、0.2 m | 旧版の地図（最短の手数 9・50・到達不能） |
| realistic | office・warehouse_large・hospital | 40×60〜50×70、0.1 m | 実験 C2・C5・Route A・C。開始と目標の組が 4 つずつ（障害物から 0.25 m 以上離れたセル） |
| arm | arm_cell | 30×40、0.1 m | Route D（2 リンクのアームの作業空間） |

地図の記号：`.` 自由（FREE）、`#` 障害物（OCCUPIED）、`?` 不明（UNKNOWN）、`S` 開始、`G` 目標。行 0 が地図の上、原点 (0, 0) は左下の角。

## 動的シナリオ（Route B、scenarios/）

| シナリオ | 内容 |
| --- | --- |
| dyn_appear | 時刻 6 に、まっすぐの経路の上に壁が出現する |
| dyn_closure | 上の通路が時刻 4 に閉鎖される（下の通路を回る） |
| dyn_moving | 2×2 の障害物が上下に往復する |
| dyn_hidden | 地図にない静的な壁 2 枚（初めの地図では自由に見える） |
| dyn_dead_end | 唯一の通り道が閉じる。到達不能（安全に止まるのが正しい振る舞い） |

`events` は (時刻, セル, 値) の変化、`hidden` は初めの観測した地図では FREE に見える障害物、`sensor_range` はセンサーの範囲 [セル]。

## 規模を変えた地図（スクリプトで生成）

`pathdata.make_random_map(h, w, density, seed)`（実験 C4・B3）と `pathdata.make_corridor_map(width)`（実験 C3・A3）は、
同じ引数なら同じ地図を作ります（seed 固定）。大きな地図は保存せず、必要なときに作ります（最大 250,000 セル）。
