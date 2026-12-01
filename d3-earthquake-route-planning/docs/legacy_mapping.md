# 旧 D3 と新 D3 の対応

旧 D3（公開コミット 7e2966d の `starter.py` 版）を調べ、次のように対応させた。

| 旧 D3 | 新 D3 | 区分 |
| --- | --- | --- |
| RQ1 道路閉鎖と経路（到達・距離・代替経路） | RQ1（実験 2・3・4） | 継承・拡張（実道路） |
| RQ2 一般車両と緊急車両（閉鎖・緊急車両のみ・コスト増加） | RQ2（第6章・実験 4）：公式の規制を移動手段ごとに。災害応急対策車両・徒歩を追加 | 継承・拡張 |
| RQ3 探索アルゴリズムの比較（BFS・Dijkstra 法・A*） | BFS と Dijkstra 法は必須（到達可能性と最短経路の区別）。A* は選択ルート A（許容性・取り出すノードの数） | 再構成 |
| RQ4 閉鎖の規模と探索効率 | 実験 3（到達率・経路の変化・計算時間） | 継承 |
| 架空の道路網（`sample_tokyo_network.json`、無向） | Tiny（有向・並列辺）・Small（架空の街）・**東京都区部の実道路** | 置き換え |
| `road_network.py`・`disaster.py`（読み込み・シナリオの適用、元のネットワークを変えないコピー） | `disasterdata`・`disastergraph`・`disasterenv`（教員提供）、`apply_road_closures`（学生） | 再構成 |
| `routing.py`（BFS・Dijkstra 法・A* の**完成コード**、BFS は教科書の FixedQueue を import） | 学生実装（`collections.deque` と `heapq`） | 教科書依存の除去・学生実装へ |
| 物理的な閉鎖は緊急車両も通れない、という注意 | 継承（第5章・テスト・誤りの例 closure_emergency_pass） | 継承 |
| 展開ノード数の定義 | A* の「取り出したノードの数」 | 継承 |
| Advanced A 災害規模と到達可能性 | 実験 3（必須） | 必須へ |
| Advanced B 緊急車両優先 | 第6章・実験 4（必須、公式の規制） | 必須へ・拡張 |
| Advanced C 時間とともに変わる道路網・再探索 | 第8章・実験 6（必須、情報の遅れ） | 必須へ・拡張 |
| Advanced D 実際の東京圏道路データ | 実道路を標準のデータに（OSM） | 必須へ |
| Advanced E 距離・時間・安全性の多目的 | 第7章・実験 5（必須）、パレートフロント（選択） | 必須へ |
| （なし） | 公式の交通規制、鉄道の運休、避難施設、復旧、物資輸送、独自研究の必須化、安全上の注意 | 新規 |

## 教科書依存

旧 `routing.py` が `from textbook.fixed_queue import FixedQueue` を import していた。教員の環境の `textbook/fixed_queue.py`（Git 管理外）は、原本（`NewMeikaiPythonAlgorithm2ndSource/chap04/fixed_queue.py`）と SHA-256 が一致することを確かめてから削除した。新しい教材は教科書のコードを使わない。

## 公開済みの履歴

旧 D3 の公開コミット 7e2966d には、BFS・Dijkstra 法・A* の**完成コード**（`routing.py`）が含まれる。履歴は書き換えない。
