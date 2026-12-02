# C-4 開発状況

| 項目 | 状況 |
| --- | --- |
| ブランチ | `feature/c4-integrated-starter`（main `14b30d5` から） |
| Phase 0 監査 | 完了（`docs/textbook_dependency_audit.md`）。教科書への依存はなかった |
| Phase 1 基本設計 | 完了（`bcdata.py`・`bcviz.py`・`bccheck.py`・`bcbench.py`、データ仕様、テスト） |
| Phase 2 Notebook | 完了（第0〜9章、17 関数：必須 12・選択 5） |
| Phase 3 データ・検証 | 完了（Tiny 18 ファイル、参照実装、誤りの例 18 種類、必須だけの検証） |
| Phase 4 文書・配布物 | 完了（README・TASKS・教員用文書・ZIP・親 README の C4 部分） |
| 統合前の調整（2026-11-30） | 実装難易度 ★★★☆☆、必須 12・選択 5 を確定、Merkle Tree の計算量の理論比較と考察を必須として明記、PoW の表に成功数・総試行回数を追加、Benchmark 2 の測定対象を明記 |
| push・PR・main へのマージ | v1.0 として PR で統合（教員承認済み） |

## 教員の判断が必要なこと

1. （決定済み）実装難易度 ★★★☆☆、必須 12 関数（merkle_root・rehash_from を含む）を維持。
2. TASKS.md・README の【教員記入】（全トピック共通の方針で後日）。
3. 公開履歴（`7e2966d`）の完成コードは既知の問題（履歴は書き換えない、旧コードを公開ツリーに戻さない）。
4. 未検証：Windows ネイティブでの Notebook、Python 3.13・3.14、VS Code での操作、Colab、学生による試行。

## 再開するとき

`CLAUDE.md` → このファイル → `docs/algorithm_design.md`。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：38 ファイル、79,282 バイト、SHA-256 `3a9b6a3616adeec71f1799479883cb6b087e038c142360d63bb8fb654a5d0a0f`。v1.0 の ZIP（SHA-256 `1c5f6781e12d40829c16ff98795ba9585f50d92833b0b038e007bfa89049caa2`）の記録は上のとおり保持。
