# A-1 開発状況

| 項目 | 状態 |
| --- | --- |
| 版 | v1.0（ブランチ `feature/a1-integrated-starter`） |
| Notebook | `A1_search_algorithms_starter.ipynb`（`scripts/build_notebook.py` で生成） |
| 学生実装課題 | 11 関数（必須 6・選択 5） |
| 授業用 Notebook | 公開ツリー・配布 ZIP に含めない（教員判断）。A-1 用の調整版はリポジトリの外の教員用保存領域へ移した |
| 難易度 | 概念 ★2・実装 ★2・総合負荷 ★3（親 README の ※7。教員判断） |

検証の結果は、最終報告と `scripts/run_reference_check.py` の出力を参照。

## 検証（2026-11-30、WSL2・Python 3.12.3。Windows ネイティブ Python 3.12.4 は unittest のみ）

| 検証 | 結果 |
| --- | --- |
| unittest（46 テストメソッド） | 未実装：成功（スキップ 1,168 件。subTest ごとに数える）／必須 6 だけ：成功（選択の 5 テストがスキップ）／参照実装：スキップなしで成功 |
| Notebook（Run All） | 未実装：[未実装] 44・[スキップ] 5・例外 0／必須だけ：[OK] 29・選択の [未実装] 15／参照実装：[OK] 44（約 5〜14 秒） |
| 親フォルダから・matplotlib なし | どちらも [OK] 44・例外 0（matplotlib なしでは図の代わりに文字で表示） |
| 誤りの例 23 種 | unittest・Notebook の両方で全件検出（無限ループは時間切れで検出） |
| 配布 ZIP | 23 ファイル、SHA-256 `e126c4ef236edfd6f1ccf0feedcece1556058911a8210df9d95c7db439a2a469`。リポジトリの外に展開し、未実装・必須だけ・全部の 3 状態で確認（Windows ネイティブ Python 3.12.4 の unittest も 3 状態で成功） |

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：23 ファイル、53,264 バイト、SHA-256 `6774f27108f33f61e3db61e96cdd9961032f8e16387d19125dab99f46d54da88`。v1.0 の ZIP（SHA-256 `e126c4ef236edfd6f1ccf0feedcece1556058911a8210df9d95c7db439a2a469`）の記録は上のとおり保持。
