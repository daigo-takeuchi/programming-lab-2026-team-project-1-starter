# A-2 教科書依存の調査と解消（2026-11-30）

## 改訂前（7e2966d）の依存

| ファイル | 依存 |
| --- | --- |
| `starter.py` | `from textbook.bubble_sort1 import bubble_sort`、`from textbook.selection_sort import selection_sort`、`from textbook.insertion_sort import insertion_sort` |
| `tests/test_sorting.py` | 同じ 3 関数を import（配置しないと ModuleNotFoundError） |
| `textbook/` | `__init__.py` だけを追跡。教科書の 3 ファイル（chap06 の bubble_sort1・selection_sort・insertion_sort）は .gitignore で除外し、各自が配置 |
| `README.md` | 教科書サンプルコードのダウンロードと配置の手順、出典、教科書の実装に即した計算量の説明 |

sys.path の操作、教員のホームディレクトリ、他のリポジトリ・他トピックへの依存はなかった。
**改訂前の公開履歴には、A2 のソートアルゴリズムの完成コードは含まれていない**（教科書の関数を import していただけで、教科書のコードは Git 管理外）。

## 解消

- `starter.py`・`tests/test_sorting.py`・`textbook/__init__.py` を削除した。
  - starter.py の内容（同じデータで 3 つを比べる、`data.copy()` の注意、TODO 1〜9 の実験）は、Notebook 第3章の動作確認と第5章の実験 1〜5 に移した。
  - 旧テストの観点（空・1 件・整列済み・逆順・重複・負の数・3 つの結果の一致）は `tests/test_basic_sorts.py` などに引き継いだ。
- ローカルに配置されていた教科書の 3 ファイル（Git 管理外）は、教員環境の原本（`NewMeikaiPythonAlgorithm2ndSource/chap06`）と SHA-256 が一致することを確かめてから削除した。
- 3 つのソートは**学生が実装する課題**に変えた（改訂前の説明と同じ仕様：バブルは早期終了なし、挿入は「ずらす」、in-place で戻り値 None）。
- マージ・クイック・ヒープ・シェル・計数ソートの仕様と参照実装は、教科書（chap06 にも同名のファイルがある）とは独立に設計した（partition は Lomuto・末尾 pivot、merge は新しいリストを返す、など）。教科書のコードはコピーしていない。
- 配布物の作成スクリプトは、教科書のファイル名・書名・著者名・出版社の URL を含むファイルを配布物に入れない（`FORBIDDEN_WORDS`）。
