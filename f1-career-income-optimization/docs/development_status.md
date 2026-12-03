# 開発状況

## 現在：v1.2（リアルデータ発展演習）教員承認済み・正式リリース作業中（2026-12-03）。最新の状態は末尾の「v1.2」の節

以下の表は v1.0 開発完了時（Phase 1〜5、2026-11-27）の記録。未実施・未検証：Windows ネイティブ・Google Colab の実機、教員・学生による試行。

| 項目 | 状態 |
| --- | --- |
| ブランチ | `feature/f1-integrated-starter`。Phase 1 `fff67e5`、Phase 2・3 `e5bffc6`（ローカルのみ、未 push）。Phase 4・5 は**未コミット** |
| Notebook | `F1_life_planning_starter.ipynb`：第0〜9章、Markdown 242・コード 124 セル。学生実装課題 28 + F-1B の練習 1。第8章に 4 テーマの性能評価 |
| Tiny Dataset | 6 ファイル（25・6・25・30・24・32 行）。検証：エラー 0 件、境界条件 19 件 |
| Small Dataset | e-Stat 由来 4 ファイル（84・156・39・8 行）。再配布条件を個別に確認し、Git 管理・配布に収録。F-1C の実データは未取得 |
| 参照実装 | `solutions/`（Git 管理外）：28 関数 + 練習 1、動作確認 128 件すべて [OK]。誤りの例 17 種類（`student_mistakes.py`） |
| テスト | 新教材 49 件（Notebook 22、データ 9、誤りの検出 3、配布物 15）＋ 旧教材 51 件 = 100 件すべて成功 |
| 学生配布物 | `dist/f1-life-planning-starter/`（17 ファイル、406,654 バイト）と ZIP（102,067 バイト、SHA-256 `7fe5dc0d…33c1`。README を既存モノレポの取得手順に直して再生成）。Git 管理外。再生成：`/usr/bin/python3 scripts/build_student_package.py --force` |
| 学生向け文書 | `README.md`（新）、`TASKS.md`（新）、`data/README.md`・`data_dictionary.md`・`dataset_sources.md`。旧 README は `docs/legacy/README_legacy.md` |
| 親 README | F1 の説明行 2 行だけを更新 |
| 旧教材・C-1・他トピック | 変更なし（旧テスト 51 件成功） |
| C: の空き | Phase 4・5 開始時 9.1GB → 終了時 9.0GB |

## 検証コマンド（教員の開発環境）

```bash
cd f1-career-income-optimization
PY=../c1-web-attack-detection/.venv/bin/python     # C-1 の既存環境を借用（新しい仮想環境は作らない）
/usr/bin/python3 scripts/generate_synthetic_data.py --check
/usr/bin/python3 scripts/validate_datasets.py --report
$PY scripts/build_notebook.py
$PY -m unittest tests.test_f1_notebook tests.test_f1_synthetic_data tests.test_f1_student_mistakes tests.test_f1_student_package
$PY scripts/run_reference_check.py                 # 128 件 [OK]（第8章の性能評価も実行、約 20 秒）
$PY -m unittest tests.test_career_model tests.test_income_analysis tests.test_optimization tests.test_presentation_charts   # 旧教材
/usr/bin/python3 scripts/build_student_package.py --force
```

`tests/` に `__init__.py` がない（旧教材の構成）ため、`unittest discover` は使えない。モジュール名を指定する。

## 未検証・未実施

- （v1.0 時点の「`scripts/preprocess_f1c.py` 未実行」は解消。2026-12-03 に実データ 35,818 行で実行・検証済み。下の「v1.2」の節）
- 学生・教員による試行（チェックリストは `docs/educational_validation_report.md` 4 章）、作業時間の実測
- Windows ネイティブの VS Code・Jupyter、Google Colab、Python 3.12 以外での実行（WSL の nbclient でのみ実行）
- LMS へのアップロード（教員が行う）。GitHub は既存のモノレポに統合する方針（F-1 専用リポジトリは作らない）

## 教員の残作業

`docs/final_validation_report.md` 7 章。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：17 ファイル、105,334 バイト、SHA-256 `2cc9b071711690c4cad223d5819d423ec9b3d43f59c6f2498c6f96eba20779b4`。v1.0 の ZIP（SHA-256 `7fe5dc0dfde8fff8605e4c99442b219ae1f7fa1b124d7144019b4caeb08033c1`）の記録は上のとおり保持。

## v1.2（リアルデータ発展演習、2026-12-03 教員承認）

- **実データの取得**：e-Stat・国土交通省の公開データ（API キー不要の公式 URL）と、不動産情報ライブラリの不動産取引価格情報 CSV（教員が Web 画面から手動で取得。1 都 3 県・2025 年第3〜4四半期、8 ファイル 35,818 行）。原データは Git 管理外（`teacher_private/f1_real_data/raw/`、SHA-256 は `data/real_data_manifest.json`）。
- **前処理の検証**：`preprocess_f1c.py` を実データで実行し、`--check` で再加工がバイト単位で一致。`validate_real_data.py --raw`：[OK] 364 件・[NG] 0 件。外れ値は削除せず `price_outlier` で印（200 円の取引などを含む）。範囲の表記（2,000㎡以上・10㎡未満・30 分以上）は数値にしない。列の意味は不動産情報ライブラリ「制度と用語」と照合済み（`data/data_dictionary.md`）。
- **リアルデータの件数**：F-1A 賃金 84 行、F-1B 家計支出 156 行・生活時間 112 行、F-1C 地価公示 1,661 地点・価格指数 1,302 行・家賃 2,160 行・不動産取引価格 Real-Small 2,000 件／Real-Extended 29,356 件、F-1D 資産 39 行・学習費 8 行。
- **別冊 Notebook**：`F1_real_data_extension.ipynb`（生成元 `scripts/build_extension_notebook.py`）。基本 Notebook の `def` と依存する関数だけを読み込み、それ以外のトップレベルのコードは実行しない。発展演習（Level 3・任意）で、基本課題の内容・評価は変えない。
- **アドオン配布**：v1.1 を使っているチームには、新しい 8 ファイルを追加するだけのアドオン ZIP（`scripts/build_addon_package.py`・`scripts/install_addon.py`）。既存ファイルは変更しない。新規のチームにはフル版 ZIP（v1.2）。
- **テスト**：F1 全体 158 件 × 3 回成功、参照実装 128 件 [OK]、別冊 Notebook の参照実装による実行でエラー 0・[NG] 0、管理テスト 98 件・学生アクセス管理テスト 78 件成功（`teacher_audit/f1/real_data_extension/`）。
- **残るデータ上の限界**：家賃（新規の募集家賃）・通勤時間・住宅ローン金利は再配布できる公開データがなくシナリオ値。F-1B の「必要な」育児時間、F-1A・F-1D のパネルデータはない。取引価格はアンケートに基づく一部の取引で、価格は有効数字 2 桁、取引の事情等が空欄でも特別な事情がないとは限らない。駅までの時間の算出方法は公表されていない。価格指数の最新月は改定される。

