# editions/ — 配布 ZIP の版ごとの入力（教員用。学生には配布しない）

`scripts/build_student_package.py --edition <版>` が使う、版ごとの入力と期待値の記録（Phase 1.6b で追加）。

- `EDITIONS.json`：版ごとの入力ファイル（ZIP 内の名前 → 読む場所・SHA-256・バイト数・Git の由来）と、期待する ZIP の SHA-256・エントリ。
  - `source: tree` は現在のリポジトリのファイル、`source: frozen` は `frozen/` に保存した旧版の内容。
  - `latest_development`（開発中の最新版。版を省略したときに作る）・`latest_verified`（検証済みの最新版）・`latest_official`（正式リリース済みの最新版）を区別する。
- `frozen/`：旧版で内容が違うファイルだけを保存（ファイル名に SHA-256 の先頭 8 文字）。Git の blob と同じ内容であることを `tests/test_editions.py` で確かめる。

規則
- 期待する SHA-256 は変更しない。入力の SHA-256 が記録と違えば、ビルダーは何も作らずに終了コード 4 で止まる。
- `--release --edition <版>` は ZIP の SHA-256 が期待値と違えば、何も書かずに終了コード 3 で止まる。ZIP を作れたことは正式リリースの承認ではない。
- 共通の入力（`source: tree`）を変更するときは、先に旧内容を `frozen/` に移して記録を更新する。
- 正式 ZIP の置き場所（`dist/v1.1/`・`dist/v1.2/`・`dist/v1.2-addon/` など）には書き込まない。
