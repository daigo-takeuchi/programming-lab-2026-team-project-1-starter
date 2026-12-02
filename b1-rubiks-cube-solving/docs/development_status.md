# B-1 開発状況

| 項目 | 状況 |
| --- | --- |
| ブランチ | `feature/b1-self-contained-starter`（main `a0cabb8` から） |
| Phase 0 監査 | 完了（`docs/textbook_dependency_audit.md`） |
| Phase 1 キューブ基盤 | 完了（`cube.py`・`visualization.py`、`tests/test_cube.py` 31 件） |
| Phase 2 Notebook・学生課題 | 完了（`B1_rubiks_cube_starter.ipynb` 108 セル、`search.py` 8 関数、`advanced_search.py`） |
| Phase 3 性能評価・検証 | 完了（`benchmark.py`、参照実装・誤りの例 15 種類、`docs/educational_validation_report.md`） |
| Phase 4 配布物・文書 | 完了（README・TASKS・ZIP・親 README の B1 部分） |
| push・PR・main へのマージ | v1.0 として PR で統合（教員承認済み、2026-11-30） |

## 残っていること（教員の判断・確認が必要）

1. Windows ネイティブ・Python 3.13 での動作確認（未検証。Windows ネイティブ 3.12.4 で unittest と starter.py は確認済み、Notebook は未確認）。Python 3.14・Google Colab も未検証。
2. TASKS.md・README の【教員記入】（期限・発表・配点・評価基準・提出形式・生成 AI）。
3. 公開履歴（`7e2966d`）にある 2×2×2 版 BFS の完成実装は既知の問題として記録。履歴は書き換えない（教員判断）。評価はコードの理解・説明・テスト・性能評価・独自開発を重視する。
4. 親 README の難易度表（4.1 章）の B1 の実装難易度は、教員の判断で ★★★☆☆ に変更した（※4 で基準を明記）。
5. ローカルの `textbook/fixed_queue.py`（Git 管理外の教科書コード）は、教員の指示で 2026-11-30 に削除した（`textbook/` フォルダも削除）。
6. 学生による試行（作業時間・難易度）は未実施。

## 再開するとき

`CLAUDE.md` → このファイル → `docs/algorithm_design.md` の順に読む。
変更後の確認：`scripts/build_notebook.py` → `python3 -m unittest discover -s tests` → `scripts/run_reference_check.py --notebook`（約 2 分）→ `scripts/build_student_package.py --force`。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：19 ファイル、80,266 バイト、SHA-256 `c7d10d63352793563297a08a38d5b326a44b593add23b8a5a7066060076d5ee4`。v1.0 の ZIP（SHA-256 `9809247bed2fa9750fce38f3ff2c96e73628023fc4db567ff1557df4bfecb8a4`）の記録は上のとおり保持。
