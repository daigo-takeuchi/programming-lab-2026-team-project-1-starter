# A-2 開発状況

| 項目 | 状態 |
| --- | --- |
| 版 | v1.0（ブランチ `feature/a2-integrated-starter`。2026-11-30 教員承認） |
| Notebook | `A2_sorting_algorithms_starter.ipynb`（`scripts/build_notebook.py` で生成。Markdown 56・コード 29） |
| 学生実装課題 | 11 関数（必須 7＝Level 1 の bubble_sort・selection_sort・insertion_sort ＋ Level 2 の merge・merge_sort・partition・quick_sort、選択 4＝heap_sort・shell_sort・counting_sort・quick_sort_3way）。すべて Notebook の中 |
| 実験 | 実験 1〜5 とクイックソートの最悪の場合の観察（必須。教員提供のコードが学生の関数を使う）、独自研究（必須、候補 A〜J） |
| 旧教材 | starter.py・tests/test_sorting.py・textbook/ を削除（`docs/textbook_dependency_audit.md`） |
| 難易度 | 概念 ★2・実装 ★3・総合負荷 ★3（改訂前は ★2・★2・★2。親 README の ※9。2026-11-30 教員承認） |
| 参照実装・誤りの例 | `solutions/`（Git 管理外）：参照実装 11 関数（教科書とは独立に作成）、誤りの例 28 種 |

## 設計上の判断（2026-11-30 教員承認：Integrated Notebook 方式、必須 7・選択 4、Lomuto・末尾 pivot、早期終了なしのバブルソート、操作回数の自動計測、実験 1〜5、独自研究の必須化と候補 A〜J、親 README の例の A3 への変更）

- 改訂前の 3 つ（バブル・選択・挿入）の仕様を引き継いだ：in-place・戻り値 None、バブルは早期終了なし（比較は常に N(N−1)/2）、挿入は「ずらす」。
- 比較回数・書き込み回数は学生に数えさせず、`sortbench.count_operations`（要素を数える箱に入れる・リストへの代入を数える）で自動で数える（実装の負担を増やさず、定義を統一するため）。
- partition は Lomuto・末尾 pivot（仕様を一意にして操作回数をテストできるようにするため）。最悪の場合（整列済み・逆順・同じ値）の RecursionError は、安全な大きさで観察する。
- merge と counting_sort は out-of-place、ほかは in-place。merge_sort は a に書き戻すが補助リスト O(N) を使う。

## 検証（2026-11-30、WSL2・Python 3.12.3（C-1 の .venv を借用）。Windows ネイティブ Python 3.12.4 は unittest のみ）

| 検証 | 結果 |
| --- | --- |
| unittest（学生用 42 テストメソッド） | 未実装：成功（スキップ 828 件。subTest ごとに数える）／必須 7 だけ：成功（スキップは test_optional だけ）／参照実装：スキップなしで成功。Windows ネイティブ 3.12.4 でも 3 状態とも成功 |
| Notebook（Run All） | 未実装：[未実装] 116・[スキップ] 6・例外 0（約 2 秒）／必須だけ：[OK] 73・選択の [未実装] 43・例外 0／参照実装：[OK] 116・図 9・例外 0（約 14〜19 秒） |
| 親フォルダから・matplotlib なし | どちらも [OK] 116・例外 0（matplotlib なしでは図の代わりに文字で表示） |
| 誤りの例 28 種 | unittest・Notebook の両方で全件検出 |
| 配布 ZIP | 24 ファイル、60,715 バイト（展開後 174,852 バイト）、SHA-256 `32e84bd53bc2fe19bae22138b2bb72c031733aaf68db240f35382aa8223540ca`（2 回作って同じ値）。リポジトリの外に展開して unittest・Notebook（未実装）を確認 |
| 導入基盤との互換性 | 一時フォルダの模擬リポジトリ（T019 と同じ名前の初期状態）で、`install_team_starters.py` の dry-run・apply・check が成功（本物の T019 は変更していない） |

## starter_packages.json への登録候補（未承認。merge_commit・pull_request は PR マージ後に確定）

```json
{
  "A2": {
    "version": "1.0",
    "source_directory": "a2-sorting-algorithms",
    "zip_path": "a2-sorting-algorithms/dist/a2-sorting-algorithms-starter.zip",
    "sha256": "32e84bd53bc2fe19bae22138b2bb72c031733aaf68db240f35382aa8223540ca",
    "merge_commit": "＜未確定：PR マージ後＞",
    "pull_request": "＜未確定＞",
    "expected_file_count": 24,
    "expected_zip_bytes": 60715,
    "zip_root": "a2-sorting-algorithms-starter",
    "main_notebook": "A2_sorting_algorithms_starter.ipynb",
    "expected_student_functions": 11,
    "has_tests": true,
    "subtheme_undecided": false,
    "approved": false,
    "readme_replacements": [
      {
        "old": "GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。",
        "new": "このチーム専用リポジトリのファイルと Python だけで進められます。"
      },
      {
        "old": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`a2-sorting-algorithms`、ZIP の場合は `a2-sorting-algorithms-starter`）を開く。",
        "new": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このリポジトリのフォルダ（clone したフォルダ）を開く。"
      },
      {
        "old": "```text\na2-sorting-algorithms/\n",
        "new": "```text\n（このリポジトリ）/\n"
      },
      {
        "old": "このフォルダ（またはモノレポの親フォルダ）を開く",
        "new": "このリポジトリのフォルダを VS Code で開く"
      }
    ],
    "max_uncompressed_bytes": 5000000
  }
}
```

## 未確認

Windows ネイティブでの Notebook の実行、Python 3.13・3.14、VS Code での操作、GitHub からの clone、学生による試行。

## 次の工程（教員の確認後）

push → PR → main へのマージ → マージ後の ZIP の SHA-256 の再確認 → `starter_packages.json` への登録（承認） → T019 への導入。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：24 ファイル、64,184 バイト、SHA-256 `d417c83bf36f4ebe1ec8dda36c097a2b895a4ba4db104c47b6e2bf72baae4784`。v1.0 の ZIP（SHA-256 `32e84bd53bc2fe19bae22138b2bb72c031733aaf68db240f35382aa8223540ca`）の記録は上のとおり保持。
