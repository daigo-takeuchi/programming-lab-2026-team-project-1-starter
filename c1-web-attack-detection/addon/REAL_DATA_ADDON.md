# C-1 リアルデータ発展演習（追加教材）

この追加教材は、C-1 Starter（v1.1）に**新しいファイルを追加するだけ**です。
**既存のファイル（`C1_cybersecurity_starter.ipynb`、`README.md`、`TASKS.md`、`data/` の既存の CSV など）は変更しません。**

## テーマごとの対応

| テーマ | 追加されるリアルデータ | できること | このデータでは**できない**こと |
| --- | --- | --- | --- |
| C-1A ネットワーク | CTU-13 Scenario 11 | 通信回数・閾値による検出と評価、時間窓、検出の遅れ、実行時間 | ポートスキャンの検出の評価（含まれていない） |
| C-1B 認証 | なし | — | — |
| C-1C Web | NASA-HTTP（1995 年） | アクセス件数の時間変化、URL の判定ルールの適用、実行時間 | 攻撃のラベルによる評価、利用者ごとの分析 |
| C-1D システム | なし | — | — |
| C-1E 情報流出 | CTU-13 Scenario 11（C-1A と同じ通信） | 送信量の集計・閾値、実行時間 | 情報流出の検出の評価（ラベルがない） |

## 追加されるファイル

| ファイル | 内容 |
| --- | --- |
| `C1_real_data_extension.ipynb` | リアルデータ発展演習（Level 3・任意）の Notebook |
| `REAL_DATA_ADDON.md` | このファイル |
| `data/real_data_manifest.json` | 追加したデータの出典・件数・SHA-256 の記録 |
| `data/c1a/network_flows_small.csv` | CTU-13：Evaluation Dataset（Small）3,301 件（約 7 分間。送信元のコンピュータ単位で抽出） |
| `data/c1a/network_flows_extended.csv` | CTU-13：Evaluation Dataset（Extended）32,670 件（約 16 分間。送信元単位で抽出） |
| `data/c1a/network_flows_window.csv` | CTU-13：Traffic Dataset 24,560 件（15:52:00〜15:55:00 の**すべての**フロー） |
| `data/c1e/data_transfer_small.csv` | `network_flows_small.csv` と同じ通信を、送信量（送信元が送ったバイト数）の形にしたもの |
| `data/c1c/web_access_log_small.csv` | NASA-HTTP：1995 年 7 月 13 日 9:30〜9:50 のすべてのリクエスト 4,808 件 |
| `data/c1c/web_access_log_extended.csv` | 同じ日の 6:00〜10:00 のすべてのリクエスト 36,221 件 |

（追加教材の ZIP には、このほかに確認用の `ADDON_MANIFEST.json` が入っています。これは導入時の確認だけに使い、repository には追加されません。）

## 使い方

1. `C1_real_data_extension.ipynb` を開き、上から順に実行します。
2. 自分たちが `C1_cybersecurity_starter.ipynb` に実装した関数の **`def` の部分だけ**が読み込まれます
   （基本課題の Notebook は実行も変更もされません）。未実装の関数を使う実験は飛ばされます。
3. 発展演習は**任意**です。基本課題（Level 1・2）の内容と評価は変わりません。自分たちのテーマの節だけに取り組んでかまいません。
4. インターネットに接続しなくても使えます（データはすべて `data/` の中にあります）。

基本課題の Notebook の第4章（4.9）と第8章（8.9）は、`network_flows_small.csv`・`data_transfer_small.csv` があれば読み込んで表示します（Notebook は変更されません）。
基本課題の Notebook の中の「CIC-IDS2017（準備中）」という説明は、追加教材では書き換えません。**このリアルデータは CIC-IDS2017 ではなく CTU-13 です。**

## 出典と利用条件

| データ | 出典 | 利用条件 |
| --- | --- | --- |
| 通信記録（C-1A・C-1E） | Stratosphere Laboratory（チェコ工科大学）「CTU-13 Dataset」Scenario 11（https://www.stratosphereips.org/datasets-ctu13 ） | CC BY（出典の表示） |
| アクセスログ（C-1C） | Internet Traffic Archive「NASA-HTTP」（https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html ） | "The traces may be freely redistributed."。提供者の求め："Please do not however attempt any analysis beyond general traffic patterns."（一般的な通信の傾向より詳しい分析はしないでください） |

レポートや発表で使うときは、例えば次のように書きます。

> 出典：S. Garcia, M. Grill, J. Stiborek, A. Zunino, "An empirical comparison of botnet detection methods", Computers and Security 45 (2014) 100-123（Stratosphere Laboratory, CTU-13 Dataset, CC BY）を教員が加工（匿名化・抽出）して作成

> 出典：Internet Traffic Archive, NASA-HTTP（収集：Jim Dumoulin, Kennedy Space Center／提供：Martin Arlitt, Carey Williamson, University of Saskatchewan）を教員が加工（接続元とクエリの削除・抽出）して作成

## 主な注意（詳しくは Notebook の 2 章と 8〜9 章）

- **CTU-13 の `label`**：`botnet` は研究者が実験のために感染させたコンピュータの通信、`benign` は提供者が正常と確認したコンピュータの通信、
  `unknown` は**確認されていない**通信です（正常とは限りません）。`label`・`ctu_label` は答え合わせだけに使い、検出の入力に使いません。
- **CTU-13 の 2 種類のデータ**：Evaluation Dataset（`_small`・`_extended`）は、答えが分かるコンピュータを比べるために**送信元単位で抽出**しています。
  `unknown` だけのコンピュータは一部だけなので、**元のデータ（89.9%）より `unknown` の割合が小さい**です（Small 18.3%、Extended 66.7%）。
  Traffic Dataset（`_window`）は 3 分間の**すべての**通信です（`unknown` 61.4%）。番号の付け方が違う（`host-`／`node-`）ので、2 つを混ぜないでください。
- **評価の単位**は送信元のコンピュータです。答えが分かるのは `benign` 5 台・`botnet` 3 台だけなので、結果を「一般的な攻撃の検出性能」と考えないでください。
- CTU-13 の `botnet` は**ポートスキャンも情報流出もしていません**（おもに ICMP による DDoS）。ICMP など、ポート番号のない通信の `src_port`・`dst_port` は `-1` です（ポート番号ではありません）。
- CTU-13 の `byte_count` は双方向の合計、`src_bytes`（`data_transfer_small.csv` では `byte_count`）は送信元が送ったバイト数です。時刻にタイムゾーンはありません（元のデータに記載がないため）。
- **NASA-HTTP には攻撃の答えがありません**（`label` はすべて `unknown`）。すべてが正常なアクセスだと確認されているわけでもありません。
  この日（1995 年 7 月 13 日）は 9:41:55（米国東部夏時間）にスペースシャトル STS-70 の打ち上げがあり、朝の**アクセス件数の増加が観測されています**。アクセスが多いことだけで攻撃と判断しないでください。
- NASA-HTTP の**接続元は配布していません**（提供者の求めに合わせ、利用者ごとの分析はしません）。URL はパスの部分だけです（`?` から後ろは削除。削除した行は `query_removed` が `yes`。個人のページの名前 `/~名前/` は `/~user/` に置き換え）。時刻は米国東部夏時間（`-04:00`）です。
- NASA-HTTP で URL に判定ルールを当てるのは、全体の傾向を数えるための途中の処理です。結果は件数（規則ごと・時間帯ごと）で見ます。**規則に当てはまった件数は、攻撃の件数ではありません。**
- CTU-13 の IP アドレスは、`host-00123`・`node-00123` のような番号に置き換えています（番号の大小に意味はありません）。番号から元のコンピュータを調べようとしないでください。
- CTU-13 と NASA-HTTP は、記録した年・場所・方法がまったく違います。2 つを混ぜて「正常」と「攻撃」を見分ける規則を作らないでください（データの違いを見分けてしまいます）。
- すべて保存済みのデータの分析です。実際のネットワークや Web サイトに通信を送ってはいけません。
