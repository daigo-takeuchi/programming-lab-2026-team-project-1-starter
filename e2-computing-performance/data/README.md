# data/

E2 の Starter は**外部のデータセットを使いません**。課題・実験のデータは、すべて `perfdata.py` の関数で、乱数の seed を固定して作る
合成データ（synthetic）です（同じ seed なら同じデータ）。インターネットからのダウンロードもしません。

| 種類 | 関数 | 用途 |
| --- | --- | --- |
| 整数の配列（random・sorted・reverse・nearly sorted・many duplicates） | `random_ints`・`sort_inputs` など | ソート（C4） |
| ソート済みの配列とクエリ | `search_case` | 探索（C2） |
| グラフ（path・star・tree・grid・random） | `graph_shapes`・`random_graph` | BFS・DFS（C3）・Route B |
| 密な行列・疎な行列（random・banded・skewed） | `dense_matrix`・`dense_np`・`sparse_dense` | 行列積（C6）・Route A・B |
| アクセスの順序・画像・粒子・レコード | `access_indices`・`small_image`・`particles`・`records_aos` | Route A・D・E |

実験の結果は `results/<run_id>/` に保存されます（Git 管理外。必要な表は報告にまとめる）。データの由来は `LICENSE_AND_SOURCES.md`。
