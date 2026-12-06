# 開発状況

最終更新：2026-11-27（Phase 5 終了時）
現在の状態：**Phase 5 完了（学生配布物の生成・検証済み）→ 教員の確認待ち（未コミット）**。Phase 2B は保留。

## 1. 環境

| 項目 | 内容 |
| --- | --- |
| Git | ブランチ `feature/c1-integrated-starter`。Phase 1：`df5a1dc`、Phase 1.5・2A：`6b2ff9d`、Phase 3・4：`e87c01b`。**Phase 5 は未コミット**。push していない |
| Python | 3.12.3。既存の `.venv` を再利用（新しいライブラリ・仮想環境は追加していない） |
| ディスク | Windows C: の空き：作業開始時 2.3GB → 終了時 **1.8GB**。今回作ったファイルは配布物（`dist/`、約 0.5MB）を含めて 1MB 程度。減少の原因は、VS Code・Claude Code の拡張機能の自動更新（直近 24 時間に作られた大きなファイルを確認）と、テストの一時ファイルによる WSL の仮想ディスク（vhdx）の拡大が考えられる（vhdx は自動では縮まない）。特定はできていない |

## 2. Phase 5 で行ったこと

| 区分 | 内容 |
| --- | --- |
| 学生向け文書 | `README.md`（学生が最初に読む文書。教員用の情報を除いた）、`TASKS.md`（4 段階の進め方、チーム独自の機能を必須に、成果物 10 項目を Notebook にまとめる、100 点の評価案、【教員記入】）、`data/README.md`（学生向けに書き直し）、`data/data_dictionary.md`（新規）、`requirements.txt`（ipykernel と matplotlib） |
| Notebook の最小限の修正 | 0.7 にチーム課題の 4 段階、各章 N.10 にチーム独自の機能の例、公開ログは「授業で配布された場合のみ」、学生が見るメッセージから教員用スクリプト名を削除、第1章で配布用のフォルダ名も探す |
| 配布物の生成 | `scripts/build_student_package.py`（許可リスト、シンボリックリンクの拒否、Notebook の初期化、解答の混入チェック、決まった ZIP、上書きの拒否） |
| 検証 | `tests/test_student_package.py`（12 件）、`run_reference_check.py --notebook`（配布用 Notebook のコピーで検証） |
| 教員用文書 | `student_package_guide.md`（作り方、GitHub・LMS の手順、Loghub の限定配布、親 README の差し替え案）、`final_validation_report.md`、`teacher_guide.md`（試行の手順、初回授業の確認項目、環境のチェックリスト） |

## 3. 学生配布物

`dist/c1-cybersecurity-starter/`（13 ファイル、321,308 バイト）と `dist/c1-cybersecurity-starter.zip`（77,303 バイト）。詳細は `final_validation_report.md`。

## 4. テスト結果

教員環境 83 件すべて成功（既存 71＋新規 12）。システムの Python では 68 件成功、15 件スキップ。参照実装による検証 114 件すべて `[OK]`（教員用 Notebook と、配布用 Notebook のコピーの両方）。

## 5. 未検証

Windows ネイティブ、Google Colab、Python 3.11・3.13（3.9・3.10 は構文のみ確認）、matplotlib の日本語表示、学生・教員による試行。

## 6. 次にやること（教員）

`implementation_plan.md` の「教員の残作業」を参照。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：13 ファイル、80,635 バイト、SHA-256 `d464ff2e5f21dbdc4d8718f45d137a0855179389185444cc4639af36883efd23`。v1.0 の ZIP（SHA-256 `6c69cafaa84c5256558b7d4f917908b8148f7d0c35a25d25b9bbbc8af0758ed0`）の記録は上のとおり保持。

## v1.2 候補：リアルデータ発展演習（2026-12-04、教員の承認待ち）

- ブランチ `feature/c1-real-data-extension`（main `4161e1f` から）。push・PR・リリースはしていない。
- 追加：`C1_real_data_extension.ipynb`、CTU-13 Scenario 11 由来 3 ファイル（C-1A Small 3,301・Extended 32,670、C-1E Small 3,301）、NASA-HTTP 由来 2 ファイル（Small 4,808・Extended 36,221）、`data/real_data_manifest.json`、`addon/REAL_DATA_ADDON.md`、スクリプト 6 本、`tests/test_real_data.py`（32 件）。
- 候補 ZIP（dist/ は Git 管理外）：フル版 `dist/v1.2-candidate/c1-cybersecurity-starter.zip`（21 ファイル）、アドオン `dist/v1.2-addon-candidate/c1-real-data-addon.zip`（9 ファイル）。SHA-256 は教員用の監査報告書に記録。
- テスト：教員環境 115 件すべて成功（既存 83＋新規 32）。参照実装による基本 Notebook の検証 114 件 [OK]。
- 監査報告書は教員の監査領域（リポジトリ外）の `c1/real_data_extension/`。

### v1.2 候補 r2（2026-12-04、教員の追加指示による整備。承認待ち）

- NASA-HTTP：接続元の列を削除（提供者の求め "analysis beyond general traffic patterns" に合わせる）。打ち上げ日の表現を「観測された増加（ラベルなし）」に修正。
- CTU-13：Traffic Dataset `data/c1a/network_flows_window.csv`（15:52:00〜15:55:00 の全 24,560 フロー、匿名 ID `node-`）を追加。Small・Extended は Evaluation Dataset（変更なし、バイト単位で同じ）。
- 別冊 Notebook：テーマ別の対応表、2 種類のデータ、評価の定義（送信元単位・unknown の扱い・8 台）、閾値の設定用と評価用の区間分割、検出遅延の 2 つの起点（最初の botnet の通信／最初の攻撃の通信）、Traffic Dataset の節を追加。NASA の利用者単位の研究課題を削除。
- フル版のみ：基本 Notebook の「CIC-IDS2017（準備中）」の説明（Markdown 6 セル）を `build_student_package.py --with-real-data` が置き換える。コミット済みの基本 Notebook・既定のビルド（v1.1 の ZIP）は変更なし。コードセルは不変（テストで確認）。※ v1.2 当時の記述。Phase 1.6b から、v1.1 は `--edition 1.1`、v1.2 は `--edition 1.2` で再現し、既定は開発中の最新版。
- 容量：C1 候補版に限り、展開後 15,000,000 バイトを暫定上限として教員が承認（テストの上限を 10MB → 15MB に変更）。
- 候補 ZIP r2：`dist/v1.2-candidate-r2/`（22 ファイル）、`dist/v1.2-addon-candidate-r2/`（10 ファイル。うち ADDON_MANIFEST.json は導入されない）。r1 は `dist/v1.2-candidate-r1/`・`dist/v1.2-addon-candidate-r1/` に保持。
- テスト：教員環境 122 件すべて成功（既存 83＋新規 39）。参照実装による基本 Notebook の検証 114 件 [OK]。Windows の Python 3.12 で両 Notebook を実行（Jupyter なし）。Colab は未確認（手順書は監査領域）。

### v1.2 候補 r3（2026-12-04、正式リリース前の最終確認。承認待ち）

- NASA の URL の個人のディレクトリ名（`/~名前`、Extended 4 行）を `/~user` に置換（検証スクリプトで拒否）。
- 別冊 6.2：URL への規則の適用は全体の傾向を数えるための中間処理とし、出力を件数（規則別・時間帯別）と URL の種類の割合に変更（個別の URL の一覧を表示しない）。「当てはまる件数 ≠ 攻撃の件数」を明記。
- 候補 ZIP r3：`dist/v1.2-candidate-r3/`・`dist/v1.2-addon-candidate-r3/`（r1・r2 は保持）。
- Google Colab（Python 3.13.18）：教員が r3 のフル版 ZIP（SHA-256 一致）で両 Notebook を Run all し、件数・ラベル構成・時間帯別件数・最終セルの値が期待どおり、赤い Traceback 0 を確認（2026-12-04）。記録は監査領域。

### v1.2 正式リリース（2026-12-04、教員承認）

- 候補 r3 を正式版とする（教材の変更なし）。正式 ZIP は merge 後の main から作成し、r3 と同一であることを確認する（`dist/v1.2/`・`dist/v1.2-addon/`）。
- 既存の学生 repository へは全体の更新（`update_from`）ではなく、アドオン（追加 9 ファイル、既存ファイルを変更しない）で配布する。
