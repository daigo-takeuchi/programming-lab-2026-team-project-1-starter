# C-1 リアルデータ発展演習（追加教材）

この追加教材は、C-1 Starter（v1.1）に**新しいファイルを追加するだけ**です。
**既存のファイル（`C1_cybersecurity_starter.ipynb`、`README.md`、`TASKS.md`、`data/` の既存の CSV など）は変更しません。**

## 追加されるファイル

| ファイル | 内容 |
| --- | --- |
| `C1_real_data_extension.ipynb` | リアルデータ発展演習（Level 3・任意）の Notebook |
| `REAL_DATA_ADDON.md` | このファイル |
| `data/real_data_manifest.json` | 追加したデータの出典・件数・SHA-256 の記録 |
| `data/c1a/network_flows_small.csv` | CTU-13 Scenario 11：大学ネットワークの通信記録（フロー）3,301 件（約 7 分間） |
| `data/c1a/network_flows_extended.csv` | 同じ記録の全時間（約 16 分間）32,670 件（データの規模による性能の比較用） |
| `data/c1e/data_transfer_small.csv` | `network_flows_small.csv` と同じ通信を、送信量（送信元が送ったバイト数）の形にしたもの |
| `data/c1c/web_access_log_small.csv` | NASA-HTTP：1995 年 7 月 13 日 9:30〜9:50 の Web サーバーのアクセスログ 4,808 件 |
| `data/c1c/web_access_log_extended.csv` | 同じ日の 6:00〜10:00 のアクセスログ 36,221 件 |

## 使い方

1. `C1_real_data_extension.ipynb` を開き、上から順に実行します。
2. 自分たちが `C1_cybersecurity_starter.ipynb` に実装した関数の **`def` の部分だけ**が読み込まれます
   （基本課題の Notebook は実行も変更もされません）。未実装の関数を使う実験は飛ばされます。
3. 発展演習は**任意**です。基本課題（Level 1・2）の内容と評価は変わりません。自分たちのテーマの節だけに取り組んでかまいません。
4. インターネットに接続しなくても使えます（データはすべて `data/` の中にあります）。

基本課題の Notebook の第4章（4.9）と第8章（8.9）は、`network_flows_small.csv`・`data_transfer_small.csv` があれば読み込んで表示します（Notebook は変更されません）。
基本課題の Notebook の中の「CIC-IDS2017（準備中）」という説明は v1.1 のままです。**このリアルデータは CIC-IDS2017 ではなく CTU-13 です。**

## 出典と利用条件

| データ | 出典 | 利用条件 |
| --- | --- | --- |
| 通信記録（C-1A・C-1E） | Stratosphere Laboratory（チェコ工科大学）「CTU-13 Dataset」Scenario 11（https://www.stratosphereips.org/datasets-ctu13 ） | CC BY（出典の表示） |
| アクセスログ（C-1C） | Internet Traffic Archive「NASA-HTTP」（https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html ） | "The traces may be freely redistributed."。提供者の求め："Please do not however attempt any analysis beyond general traffic patterns." |

レポートや発表で使うときは、例えば次のように書きます。

> 出典：S. Garcia, M. Grill, J. Stiborek, A. Zunino, "An empirical comparison of botnet detection methods", Computers and Security 45 (2014) 100-123（Stratosphere Laboratory, CTU-13 Dataset, CC BY）を教員が加工（匿名化・抽出）して作成

> 出典：Internet Traffic Archive, NASA-HTTP（収集：Jim Dumoulin, Kennedy Space Center／提供：Martin Arlitt, Carey Williamson, University of Saskatchewan）を教員が加工（匿名化・抽出）して作成

## 主な注意（詳しくは Notebook の 2 章と 8〜9 章）

- **CTU-13 の `label`**：`botnet` は研究者が実験のために感染させたコンピュータの通信、`benign` は提供者が正常と確認したコンピュータの通信、
  `unknown` は**確認されていない**通信です（正常とは限りません）。`label`・`ctu_label` は答え合わせだけに使い、検出の入力に使いません。
- CTU-13 は件数を減らすため**送信元のコンピュータ単位**で選んでいます。`unknown` だけのコンピュータは一部だけなので、**元のデータより `unknown` の割合が小さい**です（元：約 90%、Small：約 18%）。
- CTU-13 の `botnet` は**ポートスキャンも情報流出もしていません**（おもに ICMP による DDoS）。ICMP など、ポート番号のない通信の `src_port`・`dst_port` は `-1` です（ポート番号ではありません）。
- CTU-13 の `byte_count` は双方向の合計、`src_bytes`（`data_transfer_small.csv` では `byte_count`）は送信元が送ったバイト数です。時刻にタイムゾーンはありません（元のデータに記載がないため）。
- **NASA-HTTP には攻撃の答えがありません**（`label` はすべて `unknown`）。この日の朝はスペースシャトルの打ち上げがあり、**ふつうの利用者のアクセスが急に増えています**。アクセスが多いことだけで攻撃と判断しないでください。
- NASA-HTTP の URL はパスの部分だけです（`?` から後ろは削除。削除した行は `query_removed` が `yes`）。時刻は米国東部夏時間（`-04:00`）です。
- IP アドレス・ホスト名は、`host-00123`・`client-00123` のような番号に置き換えています（番号の大小に意味はありません）。番号から元の利用者を調べようとしないでください。
- CTU-13 と NASA-HTTP は、記録した年・場所・方法がまったく違います。2 つを混ぜて「正常」と「攻撃」を見分ける規則を作らないでください（データの違いを見分けてしまいます）。
- すべて保存済みのデータの分析です。実際のネットワークや Web サイトに通信を送ってはいけません。
