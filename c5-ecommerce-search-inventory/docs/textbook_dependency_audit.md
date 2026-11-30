# C-5 教科書依存の調査と解消（2026-11-30）

## 改訂前（7e2966d）の依存

| ファイル | 依存 | 用途 |
| --- | --- | --- |
| `search.py` | `from textbook.bsearch import bin_search`、`from textbook.ssearch_while import seq_search` | 線形探索・二分探索 |
| `sorting.py` | `from textbook.insertion_sort import insertion_sort` | 価格順の挿入ソート |
| `textbook/` | `__init__.py` だけを追跡。教科書の 5 ファイル（bsearch・ssearch_while・bubble_sort1・insertion_sort・selection_sort）は .gitignore で除外し、各自が配置 | — |
| `README.md` | 教科書サンプルコードのダウンロードと配置の手順、出典の表 | — |
| `starter.py`・`benchmark.py`・`tests/` | 上の search.py・sorting.py を経由して教科書のコードに依存（配置しないと ModuleNotFoundError） | — |

sys.path の操作、教員のホームディレクトリ、programming-lab-algo・programming-lab-maze・他トピック・外部 Notebook・インターネットへの依存はなかった。

## 解消

- 旧 `starter.py`・`products.py`・`search.py`・`sorting.py`・`inventory.py`・`benchmark.py`・旧テスト 4 本・`textbook/__init__.py` を削除した。
  - `products.py` の読み込み・検証・生成は `ecdata.py` に移した（教員提供のまま）。
  - 検索・ソート・在庫の処理は、Notebook の学生実装課題（未実装）に置き換えた（完成コードは公開ツリーに置かない）。
  - `benchmark.py` の測定の入口は、Notebook 第8章の実験 1〜5 と `ecbench.py` に置き換えた。
- ローカルに配置されていた教科書の 5 ファイル（Git 管理外）は、教員環境の原本（`NewMeikaiPythonAlgorithm2ndSource/chap03`・`chap06`）と SHA-256 が一致することを確かめてから削除した（原本が残っているので失われる情報はない）。
- 新しい教材は Python 標準ライブラリ（csv・random・bisect・time・tracemalloc・copy・statistics）と、任意の matplotlib・ipykernel だけで動く。
- 配布物の作成スクリプトは、教科書のファイル名・書名・著者名・出版社の URL を含むファイルを配布物に入れない（`FORBIDDEN_WORDS`）。

## 公開済みの履歴について

改訂前の公開コミット 7e2966d には、教科書関数を使った線形探索・二分探索、dict の索引の構築、購入・入荷の完成コードが含まれる（教科書のコード自体は含まれない）。
履歴は書き換えない方針。チーム専用リポジトリには配布 ZIP を展開して導入するので、Starter リポジトリの履歴は引き継がれない。
