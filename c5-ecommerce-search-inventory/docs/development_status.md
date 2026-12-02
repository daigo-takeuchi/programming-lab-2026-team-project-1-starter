# C-5 開発状況

| 項目 | 状態 |
| --- | --- |
| 版 | v1.0 候補（ブランチ `feature/c5-integrated-starter`。push・PR・マージは教員の確認後） |
| Notebook | `C5_ec_search_inventory_starter.ipynb`（`scripts/build_notebook.py` で生成。Markdown 81・コード 42） |
| 学生実装課題 | 18 関数（必須 14＝Level 1 の 7 ＋ Level 2 の 7、選択 4＝Level 3）。すべて Notebook の中 |
| 実験 | 実験 1〜5（必須。教員提供のコードが学生の関数を使う）、独自研究（必須） |
| 旧教材 | starter.py・products.py・search.py・sorting.py・inventory.py・benchmark.py・旧テスト・textbook/ を削除（`docs/textbook_dependency_audit.md`） |
| 難易度 | 概念 ★2・実装 ★3（★2 から変更）・総合負荷 ★3（親 README の ※8。2026-11-30 教員承認） |
| 参照実装・誤りの例 | `solutions/`（Git 管理外）：参照実装 18 関数、誤りの例 33 種 |

## 設計上の判断（2026-11-30 教員承認：実装難易度 ★3、ソートアルゴリズムの比較は独自研究の候補 I、商品IDは整数のまま）

- データモデルは旧教材の `{"id": 整数, "name", "category", "price": 整数, "stock": 整数}` を維持（依頼文の例 `"P000001"` の文字列 ID にはしない）。Tiny データ `data/sample_products.csv`（20 件）も維持。
- 旧 RQ2（価格順ソート）は `sort_by_price`（必須）として残した。ソートアルゴリズム自体の実装比較（旧 Advanced D、旧 Core 6 のバブル・選択ソート版）は A2 の中心課題なので、独自研究の候補 I に移した。
- 在庫の更新は「探す（方式ごと）」と「書き換える（学生の `sell_product`・`restock_product`、商品の辞書を受け取る）」に分けた。存在しない ID の KeyError は教員提供の組み合わせ（`sell_by_id` など）が出す。
- 登録・削除の 3 索引の組み合わせ（`make_store`・`register_product`・`delete_product`）は教員提供。学生はソート済み索引への挿入・削除とリストからの削除を実装する。

## 検証（2026-11-30、WSL2・Python 3.12.3（C-1 の .venv を借用）。Windows ネイティブ Python 3.12.4 は unittest のみ）

| 検証 | 結果 |
| --- | --- |
| unittest（学生用 70 テストメソッド） | 未実装：成功（スキップ 157 件。subTest ごとに数える）／必須 14 だけ：成功（スキップは test_advanced だけ）／参照実装：スキップなしで成功 |
| Notebook（Run All） | 未実装：[未実装] 95・[スキップ] 8・例外 0（約 2 秒）／必須だけ：[OK] 79・選択の [未実装] 16・例外 0／参照実装：[OK] 95・図 8（約 30 秒） |
| 親フォルダから・matplotlib なし | どちらも [OK] 95・例外 0（matplotlib なしでは図の代わりに文字で表示） |
| 誤りの例 33 種 | unittest・Notebook の両方で全件検出 |
| 配布 ZIP | 21 ファイル、70,400 バイト、SHA-256 `216e94a415f360db8b0456a335642168bda86a89f6ad1ca6f885b1e04a987dbc`（2 回作って同じ値）。リポジトリの外に展開して unittest・Notebook（未実装）を確認、Windows ネイティブ Python 3.12.4 の unittest も 3 状態で成功 |
| 導入基盤との互換性 | `team_project/install_team_starters.py` の verify_zip・audit_member・audit_content（Notebook 内の未実装 18 関数）・README 統合（T008・T009 の README、置き換え 4 件）に通る（読み取りだけで確認） |

## 未確認

Windows ネイティブでの Notebook の実行、Python 3.13・3.14、VS Code での操作、GitHub からの clone、学生による試行。

## 次の工程（教員の確認後）

push → PR → main へのマージ → マージ後の ZIP の SHA-256 の再確認 → `starter_packages.json` への登録（承認） → T008・T009 への導入。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：21 ファイル、73,739 バイト、SHA-256 `61c8205005f07c7cb3e373f059f9d8e517bff963a38c8a512ec126d366c89627`。v1.0 の ZIP（SHA-256 `216e94a415f360db8b0456a335642168bda86a89f6ad1ca6f885b1e04a987dbc`）の記録は上のとおり保持。
