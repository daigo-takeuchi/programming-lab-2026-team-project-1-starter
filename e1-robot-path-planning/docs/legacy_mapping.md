# 旧版（v0）から統合 Starter v1.0 への対応

旧版の README は `docs/legacy/README_legacy.md`、地図の原本は `docs/legacy/maps/` に残しています（配布物には入りません）。

| 旧版 | v1.0 | 備考 |
| --- | --- | --- |
| `grid_map.py`（GridMap・文字の地図・(行, 列)・上右下左の 4 方向） | `pathenv.py`（Occupancy Grid・FREE/OCCUPIED/UNKNOWN・解像度・ワールド座標・4/8 近傍） | 教員提供。座標系と UNKNOWN を追加 |
| `search.py` の DFS（教科書の FixedStack） | `pathbench.dfs_path`（教員提供の比較の基準） | 教科書のコードを使わない |
| `search.py` の BFS（教科書の FixedQueue） | 学生実装課題 `bfs_path`（第1.4章、collections.deque） | 展開・生成・待ち行列の最大を記録 |
| `search.py` の A*（manhattan） | 学生実装課題 `astar_path`（第1.6章、4 種類のヒューリスティック） | Dijkstra 法（`dijkstra_path`）を追加 |
| 経路の復元（各探索の中） | 学生実装課題 `reconstruct_path` | |
| `benchmark.py`（TODO の一覧） | 実験 C1〜C5（第3章）・`pathbench.measure` | 中央値・p95・CPU 時間・tracemalloc |
| `visualization.py` | `pathviz.py`（matplotlib は任意、なければ文字の地図） | |
| `data/simple_map.txt`・`maze_map.txt`・`blocked_map.txt` | `data/maps/legacy_simple.json`・`legacy_maze.json`・`legacy_blocked.json` | 最短の手数 9・50・到達不能は同じ（tests/test_teacher_modules.py で確認） |
| Advanced A（障害物の密度） | 実験 C4（`make_random_map`） | |
| Advanced B（ヒューリスティック） | 実験 C2 | |
| Advanced C（8 方向・√2・オクタイル・角のすり抜け） | 第1.1章・第1.6章（共通必須コア） | 必須に格上げ |
| Advanced D（動的な障害物・再計画・D* Lite の紹介） | Route B（再計画・Oracle との比較） | D* Lite は独自研究の例 |
| Advanced E（実ロボット・膨張・Occupancy Grid・Nav2） | 第1.2章（C 空間）・Stage 4（読むだけ） | 実機は扱わない |
| — | Route A（RRT・RRT*）・Route C（ユニサイクル・Pure Pursuit）・Route D（アーム） | 新規 |
| `textbook/`（教科書のスタック・キュー） | 使わない | 教科書のサンプルコードのダウンロードは不要 |
