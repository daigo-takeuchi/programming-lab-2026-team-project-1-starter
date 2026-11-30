# F-3 教科書依存の調査と解消（2026-11-30）

## 改訂前（7e2966d）の依存

| ファイル | 依存 |
| --- | --- |
| `matching_algorithms.py` | `from textbook.fixed_queue import FixedQueue`、`from textbook.ssearch_while import seq_search`（Gale–Shapley のキュー、Greedy の線形探索） |
| `preferences.py` | `from textbook.insertion_sort import insertion_sort`（希望順位の並べ替え） |
| `textbook/` | `__init__.py` だけを追跡。教科書の 3 ファイルは .gitignore で除外し、各自が配置 |
| `README.md`・`starter.py`・`experiments.py`・テスト・Notebook 6 冊 | 上のモジュールを経由して教科書のコードに依存。README に配置の手順 |

sys.path の操作・教員のホームディレクトリ・他のトピックへの依存はなかった（F4 とは `data/sample_f3_pairs.json` で連携する説明だけ）。

## 解消

- 旧 `.py`（evaluation・experiments・matching_algorithms・matching_charts・participants・preferences・relationship_stability・starter）、Notebook 6 冊、テスト 6 本、`requirements-notebook.txt`、`data/relationship_parameters.json`、`textbook/__init__.py` を削除した。
  - 参加者の読み込み・検証は `matchdata.py`、評価（Blocking pair・成立率）は `matchbench.py`、図は `matchviz.py` に移した（教員提供）。
  - 適合性・希望順位・Greedy・Gale–Shapley は Notebook の学生実装課題に変えた（完成コードは公開ツリーに置かない）。
  - 関係継続の確率モデル（relationship_stability）は、Life Quest の生活機能のシミュレーションに置き換えた（`docs/legacy_f3_f4_mapping.md`）。
  - Tiny の 10 人（`data/sample_participants.json`）は `data/tiny/participants_tiny.json` に移し、Life Quest 用の属性を追加した。
- ローカルに配置されていた教科書の 3 ファイル（fixed_queue・ssearch_while・insertion_sort、Git 管理外）は、教員環境の原本（`NewMeikaiPythonAlgorithm2ndSource`）と SHA-256 が一致することを確かめてから削除した。
- 新しい教材は Python 標準ライブラリ（collections.deque など）と、任意の matplotlib・ipykernel だけで動く。

## 公開済みの履歴について

改訂前の公開コミット 7e2966d には、F3 の Random・Greedy・Gale–Shapley・Blocking pair の検出・関係継続のシミュレーションの**完成コード**が含まれる（`matching_algorithms.py` など。教科書のコード自体は含まれない）。
履歴は書き換えない方針。チーム専用リポジトリには配布 ZIP を展開して導入するので、Starter リポジトリの履歴は引き継がれない。F4 の完成コードも同じ履歴にある（F4 は今回変更していない）。
