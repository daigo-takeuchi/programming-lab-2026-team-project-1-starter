# データの出典・利用条件・加工方法

（教員が 2026-11-30 に確認・作成。加工したデータは、元の作成機関が作成したものではありません）

## 1. 公開統計（Type A、同梱）

| ファイル | 統計（作成機関） | 統計表・識別子 | 調査年 | 取得元・取得日 | 加工 | SHA-256（加工後のファイル） |
| --- | --- | --- | --- | --- | --- | --- |
| `public_statistics/wage_by_age_2025.csv` | 賃金構造基本統計調査（厚生労働省） | 一般労働者 産業大分類「学歴、年齢階級別きまって支給する現金給与額、所定内給与額及び年間賞与その他特別給与額」（産業計、男女計・学歴計） | 令和7年（2025） | e-Stat https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040420843&fileKind=4 （2026-11-27 取得、元の Excel の SHA-256 83b68610…c97d5ab3bc） | 学歴計の 12 年齢階級を抜き出し、千円 → 万円 | `8fb320f8af8e6e7f8dca5630f7fb5ac9e1080188b9109cf5242675b606d98ec9` |
| `public_statistics/household_expenses_2025.csv` | 家計調査（家計収支編）（総務省統計局） | 二人以上の世帯 詳細結果表「世帯主の年齢階級別」 | 2025 年 | e-Stat https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040409533&fileKind=0 （2026-11-27 取得、元の Excel の SHA-256 83e9dd4c…3cf2cecb868） | 世帯主 ～34・35～39・40～44 歳の 11 費目を抜き出し、円 → 万円 | `b1e58a92062fd4a9040dc81d6abfb914f8958bf2f66b37929cbdc720132fb2c5` |
| `public_statistics/time_use_2021.csv` | 社会生活基本調査（総務省統計局） | 「令和3年社会生活基本調査 生活時間及び生活行動に関する結果 結果の概要」（令和4年8月31日公表）表1−1 男女、行動の種類別生活時間 — 週全体 の「総数・2021年」の列 | 令和3年（2021） | https://www.stat.go.jp/data/shakai/2021/pdf/gaiyoua.pdf （2026-11-30 取得、PDF の SHA-256 c32d2d31…cf458a） | 総数（10 歳以上）の 2021 年の列を転記し、「時間.分」を分に換算（1 次・2 次・3 次活動の合計 = 1,440 分を確認） | `a26936af29346f4011f7e0f30d4d75e615b0ba212dee55e86b1dce4ed1d743c4` |

- 賃金構造・家計調査の 2 表は、F-1 の教材（f1-career-income-optimization）が e-Stat から取得・記録した加工データ（`f1a/salary_by_age_small.csv`・`f1b/household_expenses_small.csv`）から、F-3 に必要な部分だけを抜き出しました。F-1 の生データの SHA-256 は、F-1 の取得記録と一致することを確認しています。F-3 は F-1 のファイルを import しません。
- **利用条件**：e-Stat の利用規約（https://www.e-stat.go.jp/terms-of-use 、政府標準利用規約 第2.0版に準拠、CC BY 4.0 と互換）。統計局ホームページ（https://www.stat.go.jp/info/riyou.html ）は公共データ利用規約 第1.0版（PDL1.0、CC BY 4.0 と互換）と表示している（**ページの文字化けのため、条文の逐語の確認はできていない**）。出典を書けば複製・加工・再配布ができる、と理解して同梱した。
- 出典の書き方の例：「出典：総務省統計局『令和3年社会生活基本調査結果』（https://www.stat.go.jp/data/shakai/2021/ 、2026年11月30日に利用）を加工して作成」

## 2. O*NET（Type A、同梱）

| ファイル | 元のデータ | 版 | 取得元・取得日 | 加工 | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| `career/onet_it_skills_31_0.csv` | O*NET 31.0 Database `transferable_skills.csv`（45,500 行、元の SHA-256 f17d0419…44ac60f7） | 31.0 | https://www.onetcenter.org/dl_files/database/db_31_0_csv/transferable_skills.csv （2026-11-30 取得） | 次の 12 職業だけを抜き出し、列名を変更（O*NET-SOC Code → soc_code など）、N・標準誤差・信頼区間・Domain Source の列を削除、並べ替え：11-3021.00, 15-1211.00, 15-1212.00, 15-1221.00, 15-1232.00, 15-1242.00, 15-1244.00, 15-1252.00, 15-1253.00, 15-1254.00, 15-1255.00, 15-2051.00 | `18aab14a36c454cbcaa0d01f020b3b21ff4857269b3a3716305fd5b997e75fc4` |

- **利用条件**：O*NET 31.0 Database Content License（Creative Commons Attribution 4.0 International、https://www.onetcenter.org/license_db.html ）。出典の表示、ライセンスへのリンク、変更点の明示が条件。
- 出典の表示：This page includes information from the O*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the CC BY 4.0 license. O*NET is a trademark of USDOL/ETA.
- 注意：O*NET は米国の職業分類で、日本の職業分類（厚生労働省 job tag など）と同じではありません。Level・Importance は職業の担い手への調査などに基づく評価で、個人の能力の測定値ではありません。

## 3. Synthetic data（Type C・D）

| データ | 作り方 | SHA-256 |
| --- | --- | --- |
| `tiny/participants_tiny.json` | 旧 F3 の Tiny の 10 人（教員が作成した架空のデータ）に、Life Quest 用の `life`（教育用の仮定）を追加 | `5ac82c598c8a71ad58ca63cc0b932020db193e2ddd20fdf013d08af5f0358c2e` |
| `matchdata.generate_population` など | 固定 seed の乱数で生成（ファイルとしては同梱しない） | — |

## 4. 調べたが同梱していないデータ

[optional/README.md](optional/README.md) を参照（Speed Dating・SNAP・Zachary の空手クラブ・SocioPatterns・MovieLens）。そのほか、ESCO（ダウンロード用のページに再利用の条件の記載を確認できなかった。v1.2.1）、厚生労働省 job tag（利用規約のページの内容を取得できなかった）、国立社会保障・人口問題研究所の出生動向基本調査（今回は表を取得していない）も同梱していません。
