# CLAUDE.md：C-1 Cybersecurity Programming Starter

このファイルは、Claude Code でこのディレクトリを開発するときのルールです。
**作業を始める前に、必ず次の 3 つを読むこと。**

1. `CLAUDE.md`（このファイル）
2. `docs/development_status.md`（現在の Phase と、次にやること）
3. `docs/implementation_plan.md`（Phase の分け方と計画）
4. `docs/migration_plan.md`（旧教材からの移行計画）
5. データを扱うときは `docs/dataset_feasibility_report.md` と `docs/student_distribution_plan.md`

詳しい仕様は `docs/project_specification.md` にある。

## プロジェクトの目的

プログラミング演習Ⅰ（AI・情報系専門学校、留学生を含む Python 初学者）のチーム開発課題 C-1 の教材。
サイバーセキュリティを題材に、for 文・if 文・リスト・辞書・集合・関数・CSV・計算量の基礎を学ぶ。
セキュリティ技術の習得ではなく、**実社会の問題を Python の小さな問題に変換する経験**が目的。

- 対象テーマ：C-1A ネットワーク探索・異常通信／C-1B 不正認証／C-1C Web・API 不正アクセス／C-1D 不正操作・システム改変／C-1E 情報流出。
  C-1F は C-2 と重複するため**含めない**。
- 学生の配布物：`scripts/build_student_package.py` が**許可リスト方式**で `dist/c1-cybersecurity-starter/` と ZIP を作る（README、TASKS、Notebook、requirements、data の README・データ辞書、人工データの CSV 7 個）。`README.md`・`TASKS.md`・`data/README.md`・`data/data_dictionary.md`・`requirements.txt` は**学生向けの文書**なので、教員用の情報（スクリプト、docs、旧教材、解答）を書かない。手引きは `docs/student_package_guide.md`。

## 既存プロジェクトの改訂方針

- このディレクトリは、旧 C1「Web サーバーへのサイバー攻撃の検出」を**改訂**したもの。新規ディレクトリを作らない。ディレクトリ名・リモート設定は変更しない。
- Git リポジトリのルートは親ディレクトリ（24 トピックのモノレポ `programming-lab-2026-team-project-1-starter`）。**他のトピックのディレクトリに触れない。**
- 旧教材（`starter.py`、`detection.py`、`log_parser.py`、`benchmark.py`、`tests/test_*.py`、`data/sample_access.log`）は、移行完了まで動く状態で残す。削除・移動は教員の承認を得てから。
- 旧 README は `docs/legacy/README_web_access_log.md` に移した。

## 教材の構成ルール

- 各テーマの章は同じ 10 節（N.1〜N.10）と 5 STEP。STEP 1〜3 = Level 1（必須）、STEP 4 = Level 2、STEP 5 = Level 3。
- Level 1 は 1 テーマ 3〜5 個の小さな TODO（1 関数 = 1 つの処理、数行〜15 行程度）。基本アルゴリズムも学生が実装する。
- 各 TODO に：関数名・引数・戻り値・入出力形式・具体例・期待される出力・3 段階のヒント・動作確認方法。
- **学生用 TODO の完成解答を Notebook やリポジトリに入れない。** 教員用の参照実装は `solutions/reference_solutions.py`（Git 管理外、全 33 関数）。検証は `scripts/run_reference_check.py`（配布用 Notebook のコピーに差し込んで実行。原本は書き換えない）。
- Level 2 の課題には「改良の種類」（効率化：結果は同じ／検出方法の改良：結果が変わってよい）を明記する。
- テーマ章は第3章の共通関数（3.7：`load_csv`・`show_records`・`check`、3.8：`measure_time`・`compare_speed`・`evaluate_detection`・`show_evaluation`・`plot_bars`・`plot_speed`・`jp`）だけに依存する。
- `check` は `[OK]`・`[NG]`（入力と違いを表示）・`[未実装]`・`[エラー]`（場所を表示）を区別する。Tiny Dataset の期待値は `build_notebook.py` に直接書いてある（データを作り直したら見直す）。
- Benchmark Dataset はファイルに保存せず、各章の教員提供セルでメモリ上に作る（シード固定）。
- 未実装の関数は `raise NotImplementedError("学生実装課題")`。動作確認は共通関数 `check()` を使い、`NotImplementedError` だけを捕捉する（他の例外は隠さない）。
- 各テーマの章は第0〜3章だけに依存する。他テーマの変数・関数・データファイルを使わない（`tests/test_notebook.py` で検査）。
- セルの表示：【教員提供コード】【学生実装課題：Level 1】【学生実装課題：Level 2】【発展課題：Level 3】【動作確認】【ヒント】【考察課題】。
- 主要アルゴリズムは標準ライブラリで実装させる（pandas の groupby などで済ませない）。matplotlib・pandas は可視化・確認用の任意依存。

## Notebook の編集方法

- Notebook は `scripts/build_notebook.py`（**教員用マスター**）から生成する。**ipynb を直接編集しない**（再生成で上書きされる）。
- 配布後の Notebook は**学生が直接編集する成果物**。学生の Notebook に生成スクリプトで上書きしない。スクリプトは、実行結果がある Notebook と、生成時の指紋（`metadata.c1_generator.source_fingerprint`）と内容が違う Notebook への上書きを拒否する（`--force` で強制）。`build_notebook.py` は学生に配布しない。
- セル ID は連番で固定している（再生成しても同じ内容になる。テストで確認）。
- 変更後は必ず：`.venv/bin/python scripts/build_notebook.py` → `.venv/bin/python -m unittest discover -s tests -t .`
- 出力（outputs）を含めずにコミットする（ビルドスクリプトは出力なしで書き出す）。

## 日本語表記

教材として読む部分（Markdown、コメント、docstring、TODO、ヒント、文書、グラフのラベル）は**自然で短い日本語**。
プログラムとして扱う部分（変数名、関数名、ファイル名、CSV カラム名、ライブラリ名、コマンド、データセットの正式名称、原データのラベル値）は英語。
専門用語は初出で日本語と英語を併記する（例：閾値（Threshold））。留学生向けに長い文・難しい語を避ける。
グラフのラベルは日本語フォントがあれば日本語、なければ `jp()` で英語に切り替える。
日本語フォントは全トピック共通の規約に従う（正本：D3 `visual_style.py`、Notebook 型は `tools/visual_learning/vl_notebook_cells.py` の `FONT_CELL`）。
- まず既存の日本語フォントを名前と既知の場所で探して使う（ファイルを直接登録するので再起動は不要）。
- 自動導入は **Google Colab のランタイムの中だけ**（`fonts-ipaexfont-gothic` を apt で 1 つ、`--no-install-recommends`、タイムアウト付き）。
- WSL・Windows・macOS・VS Code・ローカルの Jupyter では**何もインストールしない**。
- 見つからない・導入に失敗したときは `jp()` で英語（ローマ字）のラベルに切り替え、エラーにしない。フォント処理で計算や課題の進行を止めない。
- ランタイムの再起動を求めない。
- `FONT_CELL` をトピックごとに書き換えない（直すときは正本を直して Notebook を再生成し、Colab で再確認する）。

## データ方針（B：教育用簡略版）

- Mini（Notebook 内 5〜10 件、人工）→ Tiny（CSV 20〜50 件、人工）→ Small（公開データ由来 500〜5,000 件、Phase 2）→ Benchmark（生成、Phase 4）。
- Level 1 は Mini と Tiny だけで完了できること。Small がなくても Notebook が止まらないこと。
- 人工データ・公開データ（研究用／実運用）・加工データを明確に区別する。存在しない情報を捏造しない。未知ラベルを正常に置き換えない。
- 学生が計算すべき集計値や異常度を前処理で計算済みにしない。
- **再配布条件が確認できない公開データは、学生配布用ファイルに入れない。** 原データは `data/raw/`（Git 管理外）。
- Tiny Dataset は `scripts/generate_synthetic_data.py`（シード固定）で生成し、`scripts/validate_datasets.py` で検証する。
- 人工データのファイル名には `_tiny` か `_synthetic` を付け、公開データ由来の `_small` と区別する。
- 公開データの準備は 2 段階：**Phase 2A**（Loghub OpenSSH/Linux、既存の人工ログ。完了）と **Phase 2B**（CIC-IDS2017、教員の取得と利用条件の確認の後）。**Phase 2B は Phase 3 の開始条件ではない。**
- Loghub 由来の CSV（`c1b/*_small.csv`、`c1d/system_events_small.csv`）は、公開 GitHub での再配布が未確認のため **Git 管理外**。`download_datasets.py` → `preprocess_c1b.py`・`preprocess_c1d.py` で再生成する。ライセンス文（`LICENSE_LOGHUB.txt`）を同じフォルダに置く。
- 取得しないもの（今回の方針）：CIC-Bell-DNS-EXF-2021、CSIC HTTP 2010、LANL、PCAP。

## ストレージ・依存関係

- 次の作業は事前に教員の承認を得る：**100MB を超える新規データの取得**（Phase 2A 以降のルール）、PCAP の取得、大規模な依存パッケージの追加。
- **Windows 側 C: ドライブの空きは 1.8GB**（2026-11-27、Phase 5 終了時）。拡張機能の自動更新のほか、テストの一時ファイルで WSL の仮想ディスク（vhdx）が広がる可能性がある（vhdx は自動では縮まない）。テストの繰り返し実行は必要な回数にとどめる。新しい仮想環境・ライブラリは原則として追加しない。WSL の仮想ディスクも C: 上にあるため、Linux 側の空き表示（926GB）は実際には使えない。展開時の一時ファイルを含めた最大使用量を考える。
- CIC 系データのフォームの奥のディレクトリを直接たどるなど、アクセス制限を回避する操作はしない。
- 開発用の Python 環境はこのディレクトリの `.venv/`（Git 管理外、`requirements-dev.txt`）。グローバル環境や他プロジェクトの仮想環境を変更しない。
- CIC 系データのダウンロードには氏名・メールアドレス等の登録フォームがある。**Claude が教員の個人情報をフォームに送信しない。**教員が手動で行う。

## Git

- 作業ブランチ：`feature/c1-integrated-starter`。コミットは教員の指示があるときだけ（Phase 1：`df5a1dc`、Phase 1.5・2A：`6b2ff9d`、Phase 3・4：`e87c01b`。Phase 5 は未コミット）。
- 承認なしに行わない：push、マージ、`reset --hard`、`git clean`、履歴の書き換え、force push、ブランチ・タグの削除、リモート設定・リポジトリ名・公開範囲の変更、外部リポジトリの作成。
- 親リポジトリの `.gitignore` は `*.log` と `textbook/**/*.py` を除外している点に注意。

## 安全性と倫理

オフライン分析のみ。実ネットワークのスキャン、実サービスへの攻撃リクエスト、不正認証、マルウェア実行、ファイルの破壊・暗号化、設定変更、データの持ち出しを行う機能は作らない。
データ内の攻撃に似た文字列は安全なテキストとして扱い、実行・評価しない。検出結果は「調べる必要がある候補」と表現する。

## リアルデータ発展演習（v1.2、2026-12-04 教員承認・正式リリース。候補 r3 と同一）

- 別冊 `C1_real_data_extension.ipynb`（生成：`scripts/build_extension_notebook.py`。ipynb を直接編集しない）。基本課題の Notebook・README・TASKS・data の README とデータ辞書は**変更しない**（`tests/test_real_data.py` で main との差分なしを確認）。
  フル版（`--with-real-data`）だけは、基本 Notebook の CIC-IDS2017 に関する説明文（Markdown 6 セル）を `MAIN_NOTEBOOK_V12_TEXT` で置き換える（コードセルは不変）。v1.1・v1.2 の入力の Notebook は `editions/frozen/` に保存（Phase 1.6b）。
- データ：CTU-13 Scenario 11（C-1A・C-1E、CC BY。Evaluation Dataset `_small`・`_extended`（host-ID）と Traffic Dataset `_window`（node-ID、全フロー）を混ぜない）と NASA-HTTP 1995 年 7 月（C-1C、"freely redistributed"。**接続元は配布しない**。URL の個人のディレクトリ名 `/~名前` は `/~user` に置換。個別 URL への規則の適用は件数を数える中間処理に限る）。容量は C1 候補版に限り展開後 15,000,000 バイトまで（教員承認）。Git 管理（公開リポジトリで再配布可と確認済み）。
  原本・salt・匿名化の対応表は教員の非公開領域（リポジトリ外）。出典・前処理：`docs/REAL_DATA_SOURCES.md`、列：`docs/REAL_DATA_DICTIONARY.md`、件数と SHA-256：`data/real_data_manifest.json`。
- 再生成：`scripts/download_real_data.py --raw-dir X` → `scripts/preprocess_c1_real.py --raw-dir X --salt-file S --private-dir P`（`--check` で一致確認）→ `scripts/validate_real_data.py`（データを変えたら `--write-manifest`）。
- 配布：`scripts/build_student_package.py --edition <版>`（版は `editions/EDITIONS.json`。省略時は開発中の最新版を作り、選んだ版を表示する。正式リリース用は `--release --edition <版>` で、ZIP の SHA-256 が記録と違えば失敗する。ZIP を作れたことは正式リリースの承認ではない）。旧版の再現：`--edition 1.1`（v1.1）、`--edition 1.2`（v1.2）。期待する SHA-256 は変更しない。`editions/` の共通入力（`source: tree`）を変える前に、旧内容を `editions/frozen/` に移して記録を更新する（`tests/test_editions.py` が検出する）。
- v1.3 以降、ルートの Notebook は**図表入りの版が正本**（`scripts/build_notebook.py`・`build_extension_notebook.py` が `figure_manifest.json` の図表を `tools/visual_learning/vlembed.py` で挿入して書き出す。図表なしの版はリポジトリに置かない）。
- 既存の学生 repository 向けは `scripts/build_addon_package.py` → `scripts/install_addon.py`（既定 dry-run、`--apply` でもローカルコミットまで。push・PR はしない）。
- C-1B・C-1D の Loghub 由来データは、従来どおり Git 管理外・アドオンに含めない。
- 新しい課題 R1〜R3（`count_per_minute`・`max_in_sliding_window`・`first_alert_time`）は任意の Level 3。参照実装は教員の監査領域（リポジトリ外）にだけ置く。
