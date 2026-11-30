# D2 教科書依存の調査と解消（2026-12-01）

## 改訂前（7e2966d）

| 項目 | 状況 |
| --- | --- |
| 教科書のコードの import | **なし**（旧 README 10 章「このリポジトリで直接 import している教科書コードはありません」） |
| `textbook/` | 空の `__init__.py` だけを追跡。Git 管理外の教科書のファイルは**置かれていなかった**（確認済み） |
| README | 教科書の参考の考え方（第5章の再帰・バックトラッキング）と、教科書のコードを `textbook/` にコピーする手順（任意）を記載 |
| sys.path の操作・教員の絶対パス・他トピックへの依存 | なし |

## 解消

- `textbook/__init__.py` を削除し、README から教科書のコードを配置する手順を削除した（教科書は任意の参考文献とだけ書く）。
- 旧 `.py`（distance・locations・solvers・two_opt・benchmark・starter）と旧テスト（test_solvers を削除、test_distance・test_two_opt は新しい内容に置き換え）、`data/sample_deliveries.json`（Tiny に移動）を整理した。
- 新しい教材は Python の標準ライブラリ（`math`・`heapq`・`itertools`・`csv`・`json`）と、任意の matplotlib・ipykernel だけで動く。他のトピックのコードを import しない。
- 配布物の作成スクリプトは、教科書の書名・`textbook` の import・教員の環境のパスが混ざっていないことを確かめる（`FORBIDDEN_WORDS`）。
