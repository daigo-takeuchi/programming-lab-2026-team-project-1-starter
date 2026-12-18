# C5 Big Dataset（教員用：設計・再生成・検証・配布計画）

2026-12-18 作成。**学生配布物（ZIP）には含めない**（`scripts/build_student_package.py` は許可リスト方式で、`DATA_GLOBS = []` のため新しい CSV は ZIP に入らない）。正式版 v1.2 の ZIP・Notebook・`ecdata.py`・テスト・`data/README.md` は変更していない（v1.2 に対する独立したデータの追加）。

## 1. データセットの全体と配布の方針（2026-12-18 教員承認）

| 名前 | ファイル | 件数 | 作り方 | 価格の単位 | チームへの配布 |
| --- | --- | --- | --- | --- | --- |
| A：Tiny | `data/sample_products.csv` | 20 | 手作業（v1.0〜、変更なし） | 円 | 既存 |
| B：Standard（オンデマンド） | なし | 任意 | `ecdata.generate_products(n, seed)` | 円 | 既存（必須実験 1〜5、変更なし） |
| B-CSV | `data/products_{100,1000,10000,100000}.csv` | 100〜100,000 | B を seed 2026 で書き出し（`scripts/export_standard_datasets.py`） | 円 | **標準** |
| C：Realistic Synthetic | `data/realistic_products_{100,…,100000}.csv` | 100〜100,000 | `scripts/generate_realistic_products.py`（`c5-realistic-v1`、seed 2026） | 円 | **最初から配布（利用は任意）** |
| D：Real-world Derived | `data/real_world/online_retail_ii_products.csv` ほか | 4,707 | UCI Online Retail II を加工（`scripts/prepare_online_retail_ii.py`） | **GBP ペンス** | Master だけ（希望者に別途） |

学生用の説明は `data/README_datasets.md`（Master とチームで同じファイル。D・教員用スクリプトへの参照なし）。D の説明は `data/real_world/README.md`。各ファイルの件数・バイト数・SHA-256 は `docs/datasets_manifest.json`。

## 2. 再生成と検証（教員用）

`PY=../c1-web-attack-detection/.venv/bin/python`（CLAUDE.md の指定。B・C・検証は標準ライブラリと ecdata.py だけで動く）。

| 目的 | コマンド |
| --- | --- |
| B-CSV を書き出す／一致を確かめる | `$PY -B scripts/export_standard_datasets.py [--check]` |
| C を作る／一致を確かめる／100 万件（任意） | `$PY -B scripts/generate_realistic_products.py [--check] [--sizes 1000000 --output-dir <dir>]` |
| D を作る／一致を確かめる | `$PY -B scripts/prepare_online_retail_ii.py --source <online+retail+ii.zip> [--check]` |
| すべての品質・互換性の検査（150 項目） | `$PY -B scripts/validate_datasets.py [--write-manifest]` |

- スクリプトは内容の違う既存のファイルを上書きしない（上書きは `--force`）。`sample_products.csv` には書き出さない。
- B-CSV と C は、Python 3.9・3.10・3.12（Linux）で作り直してバイト単位で一致することを確認した（3.13 は未確認）。`random` の `choice`・`sample` などはバージョンをまたいだ再現が保証されていないので、**配布するのは CSV（正本）**とし、生成関数は作り直しの手段とする。

## 3. Dataset C の設計（合成分布。実際の市場から推定した値ではない）

- **部分集合性**：乱数の列（`random.Random("c5-realistic-v1:<seed>")`）を 1 本だけ使い、商品を先頭から順に作る。乱数の使い方は n によらないので、n 件のデータは、より大きい件数のデータの先頭 n 行と完全に一致する。
- **商品ID**：1,000,000〜9,999,999 から重複なしに抽選（棄却法）。並びはばらばらで、使われていない ID が多い（`ecdata.make_queries` の存在しない ID が作れる）。
- **カテゴリ**：既存の 6 種類（`ecdata.CATEGORIES`）。重み Stationery 0.26・Kitchen 0.21・Electronics 0.19・Books 0.15・Outdoor 0.11・Furniture 0.08。
- **商品名**：架空ブランド（カテゴリごとに 8、Zipf s=1.0）＋シリーズ（40%、10 種）＋特徴・材質（50%）＋品名（カテゴリごとに 12〜18、Zipf s=0.8）＋色・サイズ・容量など（60%）＋型番（35%、「頭文字-3 桁」）。品名ごとの上書き（例：容量はストレージだけ）で不自然な組み合わせを避ける。
- **価格（円）**：品名の基準価格 × ブランド係数（0.8〜1.6）× シリーズ係数（0.7〜1.8）× 対数正規 exp(N(0, 0.35²))。この**中間値**を 100〜300,000 円に制限してから価格帯に寄せる（1,000 円未満：30% が「100 円単位に切り上げて −2 円」（198 円型）、30% が「−20 円」（180 円型）、40% が 10 円単位。1 万円未満：70% が −20 円（1,480 円型）、30% が 100 円単位。それ以上：70% が「1,000 円単位に切り上げて −200 円」（19,800 円型）、30% が 1,000 円単位）。
  - **最終の価格の範囲は 98〜300,000 円**（`PRICE_MIN = 100` は中間値の下限）。中間値が 100 円に制限された商品は 198 円型で 98 円、180 円型で 80 円になり、80 円は `max(98, …)` で 98 円にそろえる。100,000 件のうち 98 円は 1,263 件（1.26%）、98 円未満は 0 件、最大は 109,800 円。
  - 既存のコードとの互換性：`ecdata.product_problems` は価格を「0 以上の整数」と定めているので、98 円は問題ない（`validate_datasets.py` で全件を確認）。
- **在庫（合成）**：在庫切れ 8%・少量（1〜5）15%・大量（500〜5,000）3%・残りは対数正規（中央値 40、σ 0.9）× 価格による係数（(3000/価格)^0.25 を 0.5〜2.0 に制限）を 6〜2,000 に制限。

## 4. 品質検証の基準の変更の記録（`validate_datasets.py`、Dataset C のキーワード）

- **当初の基準**（2026-12-18、データを見る前に決めた値）：100,000 件で「最頻のキーワードが 10,000 件を超える」かつ「最少のキーワードが 3,000 件未満」。
- **不合格の理由**：最頻のキーワード（架空ブランド `penvora`）は 9,604 件だった。設計上の期待値は「Stationery の重み 0.26 × 8 ブランドの Zipf の先頭の割合 1/H₈ ≈ 0.368 ≈ 9.6%」（約 9,570 件）で、当初の閾値は期待値のすぐ上に置いていた（設計から計算せずに決めた絶対数の誤り）。
- **改訂後の基準**：件数に比例させ、「最頻のキーワードが商品の 5% 以上（設計上の期待値の約半分）」かつ「出現が商品の 0.1% 以下のキーワードが 1 つ以上ある」。
- **測定値と確認**：seed 2026 で最頻 9,604 件（9.6%）、0.1% 以下の語 13,829 種類。seed 1〜10 と 2026 の 11 通り × N = 10,000・100,000 のすべてで成立（最頻 8.9〜10.4%、0.1% 以下の語 2,970 種類以上）。当初の基準は 11 通りすべてで不成立（期待値の近くに閾値があったため）。
- **基準が判別できることの確認**：一様な設計の B-CSV（100,000 件・10,000 件）に改訂後の基準を当てると、0.1% 以下の語がないので**不合格**になる。改訂後の基準は「頻出と低頻度の両方がある（頭と裾のある）分布」だけを合格にする。

## 5. 配布計画（T008・T009：data-only update）

**方針**：チームのリポジトリには、次の 9 ファイルだけを追加する。既存のファイル・学生の branch・履歴は変えない。force push・`reset --hard` は使わない。Master 全体を merge しない。12-08 の v1.2 移行と同じく「教員用 branch（各チームの最新の `main` から）→ data-only PR → Create a merge commit」。

| パス | バイト数 | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| `data/products_100.csv` | 3,569 | `1e902dc37a6de212e5e0295f1e9d2584aad1884eb9a21c727959b79308c7f7d1` | `34ceaa6d` |
| `data/products_1000.csv` | 36,500 | `f9bb5bc26b4b4c27f3964813a078c9fda60cb519125c9cf428ed9cefb73d84d0` | `c0f99f2c` |
| `data/products_10000.csv` | 374,316 | `572b34a54295c878da8edb8be5e09759b95dec098d36a4dd9a9c3af7012beea5` | `b402f2fb` |
| `data/products_100000.csv` | 3,849,624 | `044160777b2214e4a63f40b5e6a3c55d5e3ae569bd7bc42bb092c51127627365` | `5d3b4038` |
| `data/realistic_products_100.csv` | 5,586 | `7e16004fcc4a87edbc612d916e0ecd54eb6bd349b9941284a8b2080485a84e37` | `a63b6bb6` |
| `data/realistic_products_1000.csv` | 56,247 | `0fc592da1f4fd8f7f0f57a89ea5db0c68f6973657169d79ab6acdbdd11c1b1cd` | `ec326684` |
| `data/realistic_products_10000.csv` | 565,675 | `a67323fc5791f2f0c10f7980319490baf1373ab31c90ccdb5126a90ec50e4376` | `adc3cf93` |
| `data/realistic_products_100000.csv` | 5,652,632 | `24688c1000857e8a31e6a2022108435c17638c1d449cd887aa7746e67b79156f` | `2ec7e08e` |
| `data/README_datasets.md` | 7,128 | `1da97539db85f5e5fa4c804dd7ccac80b870098f02fbb355b82a017117787b44` | `dea4f91a` |
| **合計** | **10,551,277** | | |

追加しないもの：Dataset D、`scripts/` の生成・検証スクリプト、`docs/`、新しい Notebook・Python モジュール・依存パッケージ。

### 5.1 配布の直前に確かめること（各チーム）

1. `gh api repos/<owner>/<repo>/commits/main` の HEAD を記録する（2026-12-18 時点：T008 `0a61cf7`、T009 `1999e9d`）。変わっていれば、新しい commit の変更ファイル名を確かめて計画を見直す。
2. 追加する 9 パスが、すべての branch に存在しない（`gh api repos/<owner>/<repo>/git/trees/<branch>?recursive=1`）。
3. 配布するファイルの SHA-256 が上の表と一致する（Master の merge 後の `main` から取り出したもの）。
4. 一時フォルダに clone → `git switch -c teacher/c5-big-datasets origin/main` → 9 ファイルをコピー → 9 パスだけを明示して `git add` → `git diff --cached --name-status` が **9 行すべて `A`** → `git diff --cached --check` → commit（`data: add C5 big dataset CSV files (data-only)`）→ branch を push → PR（base `main`）→ 差分が 9 ファイルの追加だけであることを PR で確かめる → Create a merge commit。

### 5.2 配布の後に確かめること

1. 両チームの `main` の 9 パスの Git blob ハッシュが上の表と一致する（T008 と T009 で同じ）。
2. `gh api repos/<owner>/<repo>/compare/<配布前の HEAD>...main` が `ahead`・`behind_by = 0`（学生の履歴が残っている）で、変更ファイルが 9 パスだけ（status がすべて `added`）。
3. 学生の feature branch（T009 `feature/ui-ux` など）の HEAD が配布前と同じ（教員は変えていない）。
4. 学生から：`ecdata.load_products("data/products_100000.csv")` が 100,000 件を返すこと。

### 5.3 学生の取得手順の検証（2026-12-18）

| 環境 | 結果 |
| --- | --- |
| Linux（WSL2）・Git 2.43 | main（未 commit の変更あり）で `git pull --ff-only` が成功し、変更が残る。feature branch で事前確認 → `git checkout origin/main -- …` → `git commit -m … -- …` が成功し、作業中の変更は commit されずに残る。後で feature を main に merge しても衝突しない。自分で置いた同名の未追跡ファイルがあると pull は止まる |
| Windows PowerShell 5.1・Git for Windows 2.39.2（`core.autocrlf=true`） | 上と同じ手順（ワイルドカードを `"…"` で囲んだ pathspec・`--` を含む）がすべて成功。事前確認のコマンドは、ファイルがないと何も表示せず、あると 9 行表示した |
| Windows Python 3.12.4 | CRLF に変換された CSV を既存の `ecdata.load_products` で読み込め、`generate_products(n, seed=2026)`・元の CSV と完全に一致 |

学生への通知文は、Phase 9 の最終報告（教員用）にある。

## 6. 未確認のこと

Google Colab での実行、Python 3.13・3.14、学生による試行。
