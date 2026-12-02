# C-2 開発状況

| 項目 | 状況 |
| --- | --- |
| ブランチ | `feature/c2-integrated-starter`（main `1e4b62a` から） |
| Phase 0 監査 | 完了（`docs/textbook_dependency_audit.md`） |
| Phase 1 基盤とデータ | 完了（`netdata.py`・`netviz.py`・`netcheck.py`・`netbench.py`、Tiny 9・Small 4、`tests/test_tools.py`） |
| Phase 2 Notebook | 完了（140 セル、学生実装 19 関数、動作確認 12 か所） |
| Phase 3 検証 | 完了（参照実装、誤りの例 16 種類、`docs/educational_validation_report.md`） |
| Phase 4 配布物・文書 | 完了（README・TASKS・ZIP・親 README の C2 部分） |
| 統合前の調整（2026-11-30） | Level 2 の必須を 4 関数に縮小（必須 14・選択 5）、独自開発を必須、旧教材とローカルの教科書コードを削除、必須だけの検証・matplotlib なしの検証を追加 |
| push・PR・main へのマージ | v1.0 として PR で統合（教員承認済み） |

## 残っていること（教員の判断・確認が必要）

1. Windows ネイティブでの Notebook、Python 3.13・3.14、VS Code での操作、Google Colab（未検証。Windows ネイティブ 3.12.4 で unittest は確認済み）。
2. TASKS.md・README の【教員記入】（全トピック共通の方針で後日確定）。
3. 公開履歴（`7e2966d`・`67f0246`）にある旧教材の完成コード（既知の問題。履歴は書き換えない）。
4. 学生による試行（作業時間・難易度）。公開ネットワークデータの追加（今回は使っていない）。

## 再開するとき

`CLAUDE.md` → このファイル → `docs/algorithm_design.md`。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：45 ファイル、106,515 バイト、SHA-256 `b95ac3a0555205355814ea0b1d72fe6e49535e5d635ef2605105327ab14c119c`。v1.0 の ZIP（SHA-256 `aa5cd373f9777c68911948d3ea3ae5e124eccf65f7b748d5f5d44b78d6afde48`）の記録は上のとおり保持。
