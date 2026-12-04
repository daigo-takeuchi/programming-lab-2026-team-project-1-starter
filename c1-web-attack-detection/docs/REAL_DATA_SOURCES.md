# リアルデータ発展演習（v1.2 候補）：データの出典・取得・前処理

最終更新：2026-12-04（候補 r2。教員承認前の候補で、正式リリースではない）

学生向けの説明は `addon/REAL_DATA_ADDON.md`（配布物では `REAL_DATA_ADDON.md`）と `C1_real_data_extension.ipynb` の 2 章。
各ファイルの件数・SHA-256 は `data/real_data_manifest.json`。列の定義は `docs/REAL_DATA_DICTIONARY.md`。

## 1. 採用したデータ

| 項目 | CTU-13 Scenario 11 | NASA-HTTP（1995 年 7 月） |
| --- | --- | --- |
| 対応テーマ | C-1A（通信回数・ポート）、C-1E（送信量） | C-1C（Web のアクセスログ） |
| 提供元 | Stratosphere Laboratory、Czech Technical University in Prague | Internet Traffic Archive（収集：Jim Dumoulin / KSC、提供：M. Arlitt・C. Williamson / Univ. of Saskatchewan） |
| 公式ページ | https://www.stratosphereips.org/datasets-ctu13 | https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html |
| 原本 URL | https://mcfp.felk.cvut.cz/publicDatasets/CTU-Malware-Capture-Botnet-52/detailed-bidirectional-flow-labels/capture20110818-2.binetflow | https://ita.ee.lbl.gov/traces/NASA_access_log_Jul95.gz |
| 原本 | 14,596,615 B、SHA-256 `cee542d4…0736428c`、CSV（ASCII）、圧縮なし | 20,676,672 B、SHA-256 `199109ed…a9d27488`、テキスト（Latin-1 として読む）、gzip |
| 取得日 | 2026-12-04（登録不要。`scripts/download_real_data.py`） | 2026-12-04（同左） |
| 観測方法 | 大学の主ルーターで記録した実通信（Background）＋研究者が管理環境で感染させた端末（RBot）の通信。Argus の双方向フロー | 実際に運用されていた Web サーバーのアクセスログ（Common Log Format） |
| 分類（監査の区分） | C：実環境の通信に人工的な攻撃を加えたデータ | A：実環境で観測されたデータ |
| ラベル | Botnet（感染端末の IP からのフロー）／Normal（確認済みの正常端末のフィルター）／Background（未確認） | なし |
| ライセンス | CC BY（"The CTU-13 dataset is published with the license Creative Commons CC-BY"、Stratosphere の datasets-overview） | "The traces may be freely redistributed."／"Please do not however attempt any analysis beyond general traffic patterns." |
| 引用 | S. Garcia, M. Grill, J. Stiborek, A. Zunino. An empirical comparison of botnet detection methods. Computers and Security 45 (2014) 100-123 | M. Arlitt, C. Williamson. Web Server Workload Characterization: The Search for Invariants. ACM SIGMETRICS 1996 |
| 個人情報 | 実 IP（大学の利用者端末を含む）。CTU は全パケットの PCAP をプライバシーのため非公開にしている → IP を匿名 ID に変換 | 接続元のホスト名・IP がそのまま残る（"fully preserve"）。リクエスト行の一部にメールアドレスの混入あり → **接続元は配布しない**（r2）、URL はパスのみ |
| 利用条件の確認 | 2026-12-04、Stratosphere の datasets-overview | 2026-12-04、NASA-HTTP のページ（Restrictions・Privacy）と ITA のトップページ（"Archive users agree to not perform traffic analysis aimed at circumventing the degree of privacy present in a trace."）。控えは教員の非公開領域 `raw/pages/` |

## 2. 前処理（`scripts/preprocess_c1_real.py`）

再生成：`python3 scripts/preprocess_c1_real.py --raw-dir <原本> --salt-file <salt> --private-dir <教員用出力>`。
確認：同じ引数で `--check`（既存 CSV と完全一致すれば 0）。乱数は使わない。

### CTU-13

1. 全 107,251 フローを読み、数値・時刻・ラベルが読めること、SrcBytes ≤ TotBytes を確認（除外 0 件、完全重複 0 件）。
2. ラベルを `botnet`（"Botnet" を含む）／`benign`（"Normal"）／`unknown`（"Background"）に分類。元の文字列は `ctu_label` に残す。
3. 行数の削減は**送信元ホスト単位**：時間窓内で `benign`・`botnet` のフローの送信元になったホストは全フローを残す。
   Background だけのホストは `sha256("c1-real-2026:" + IP)` から決まる値が割合未満のものを残す（Small 3.5%、Extended 12%。Small ⊂ Extended）。
   → 残したホストの回数・時系列は正確。宛先側の集計（宛先ごとの送信元の数など）は過小になる。
4. ポート：TCP・UDP の 10 進数だけを整数に。ICMP・ARP など（原典の欄は ICMP の type/code の 16 進数など）と空欄は `-1`（元の 13,092 フロー）。
5. 時刻：`2011/08/18 15:39:35.087798` → `2011-08-18T15:39:35.087798`。タイムゾーンは原典に記載がないため付けない。
6. IP は salt 付き HMAC-SHA256 の順位で `host-00001`〜（Extended に出る全アドレス 8,428 件）。salt・対応表は教員の非公開領域。
7. **Traffic Dataset（r2 で追加）**：`network_flows_window.csv` は 15:52:00〜15:55:00 の**全フロー 24,560 件**（間引きなし。unknown 15,075・benign 1,342・botnet 8,143）。
   匿名 ID は窓の中のアドレスだけで順位を付けた `node-00001`〜（Evaluation Dataset の `host-` とは対応しない。2 つを混ぜないため）。
   この窓は攻撃（ICMP）の開始 15:52:55・15:53:14 と最大 15:54 を含む。3 分間だけで、記録全体を代表するとは限らない。

| | 元のデータ | Real-Small | Real-Extended |
| --- | ---: | ---: | ---: |
| 時間 | 15:39:35〜15:55:46 | 15:47:00〜15:54:15（未満） | 全時間 |
| フロー | 107,251 | 3,301（窓内 42,849 から） | 32,670 |
| 送信元 | 29,157 | 435（窓内 12,291 から） | 3,547 |
| `unknown` | 96,369（89.9%） | 604（18.3%） | 21,788（66.7%） |
| `benign` | 2,718 | 1,861 | 2,718 |
| `botnet` | 8,164 | 836 | 8,164 |

**クラス比率を変えている**（unknown を大きく減らしている）ことを、学生向けの説明と報告書に明記した。
Small・Extended は**Evaluation Dataset**（答えが分かる 8 台の比較・評価用）、`network_flows_window.csv` は**Traffic Dataset**（時間順序・通信量の分布・相手との関係を保つ連続時間窓）と位置づける。

### NASA-HTTP

1. 1995-07-13 06:00:00〜10:00:00（-04:00）の行を正規表現で読む（この範囲で読めない行・除外 0 件）。
2. URL はリクエスト行の 2 つ目の語だけ。`?` 以降を削除し `query_removed=yes`（Extended 1,154 行、Small 157 行）。
   リクエスト行の 3 つ目より後ろ（`HTTP/1.0From: <メールアドレス>` のように混入している行がある）は使わない。
3. 接続元（ホスト名または IP）は**出力しない**（r2。r1 では `client-00001`〜に変換していた）。提供者の求め "Please do not however attempt any analysis beyond general traffic patterns." に合わせ、利用者単位の分析をできないようにした。件数（1,820）だけを前処理の報告に記録。
4. `-` のバイト数は空欄。ラベルはすべて `unknown`。
4b. URL のパスの個人のディレクトリ名（`/~名前`）は `/~user` に置き換え（r3。Extended 4 行、Small 0 行。行は残す）。
5. Real-Small：09:30:00〜09:50:00 の全 4,808 件。Real-Extended：06:00:00〜10:00:00 の全 36,221 件（間引きなし）。

## 3. 検証（`scripts/validate_real_data.py`）

列・型・連番・ラベル値・ポート範囲・時刻（昇順・タイムゾーン）・匿名 ID の形・IPv4／メールアドレス／ドメイン名の残存
（URL 中の `nasa.gov` は NASA の公開サーバー名なので許可）・URL のクエリ・重複・Small ⊂ Extended・C-1A と C-1E の対応・manifest との一致。
`tests/test_real_data.py` で、壊したデータ（ラベルの変更、unknown→benign の付け替え、実 IP、クエリ・メールアドレス、Infinity・NaN、
ポートの範囲外・16 進数、時刻の逆順・形式違い・タイムゾーン違い、重複、行の削除、列の削除、Small と Extended の不一致）を拒否することを確認している。

## 4. 採用しなかった候補（詳細は教員用の監査報告書）

| 候補 | 理由 |
| --- | --- |
| CIC-IDS2017 | 取得に登録フォーム（氏名・メール等）が必要（Claude は送信しない）。公式ページに再配布の可否の記載なし。ラベル・特徴量の問題の指摘あり（Engelen, Rimmer, Joosen, IEEE SPW 2021。本作業では論文本文を再確認していない） |
| CSE-CIC-IDS2018・CIC-DDoS2019 | 登録フォーム・大容量。CIC-DDoS2019 は再配布可と明記されているが、教員の手動取得が必要 |
| UNSW-NB15 | "Free use ... for academic research purposes"。教育利用・加工データの再配布の条件が不明確 |
| HTTP CSIC 2010 | 公式サイトに接続できない（2026-11-26・12-04）。利用条件未確認。攻撃ペイロードを含む |
| CTU-13 の他の Scenario | Scenario 5（Botnet-46、17.8MB）は取得・評価したが、ボットの宛先ポートは 10 種類だけで、C-1A のポートスキャン検出の検証に使えないため不採用。Scenario 6（Botnet-47、76.8MB、r2 で取得・評価）はボットの通信が提供者のラベルで SPAM（TCP 25、1,579 宛先）でポートスキャンではないため不採用。ほかは 179〜640MB |
| CERT Insider Threat Test Dataset | figshare の表示は CC BY 4.0 だが、同梱の利用許諾（ExactData）が再配布・二次的著作物の作成を禁止。合成データで、送信量の列がない。不採用 |
| UGR'16・MAWI・LANL | 数 GB〜TB 規模。C-1 の初学者向けの規模に合わない（今回は取得しない） |
