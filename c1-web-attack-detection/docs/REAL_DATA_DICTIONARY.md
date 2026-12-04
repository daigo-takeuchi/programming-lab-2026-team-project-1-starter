# リアルデータ発展演習（v1.2 候補）：データ辞書

出典・前処理は `docs/REAL_DATA_SOURCES.md`。欠損値はどのファイルにもない（NASA の `response_bytes` の空欄だけが「原典で `-`」を表す）。

## 1. `data/c1a/network_flows_small.csv`・`network_flows_extended.csv`・`network_flows_window.csv`（CTU-13 Scenario 11）

`_small`・`_extended` は Evaluation Dataset（送信元単位の抽出、匿名 ID `host-#####`）、`_window` は Traffic Dataset（15:52:00〜15:55:00 の全フロー、匿名 ID `node-#####`。`host-` とは対応しない）。列は同じ。

1 行 = Argus の双方向フロー 1 件。時刻の昇順。

| 列 | 型 | 単位・値域 | 意味 | 原典の列 |
| --- | --- | --- | --- | --- |
| `record_id` | int | 1〜 | ファイル内の連番 | なし（付与） |
| `timestamp` | str | ISO 8601（マイクロ秒、タイムゾーンなし） | フローの開始時刻。原典にタイムゾーンの記載なし | `StartTime` |
| `src_ip` | str | `host-00001`〜 | 送信元（匿名 ID）。列名は Tiny Dataset に合わせた。値は IP ではない | `SrcAddr` |
| `dst_ip` | str | 同上 | 宛先（匿名 ID） | `DstAddr` |
| `src_port` | int | 0〜65535、または -1 | 送信元ポート。TCP・UDP 以外（ICMP 等）と空欄は -1（ポートなし） | `Sport` |
| `dst_port` | int | 同上 | 宛先ポート | `Dport` |
| `protocol` | str | `TCP`・`UDP`・`ICMP`・`IGMP`・`ARP` など | プロトコル（原典の小文字を大文字に） | `Proto` |
| `packet_count` | int | 1〜 | パケット数（双方向の合計） | `TotPkts` |
| `byte_count` | int | バイト | バイト数（**双方向の合計**） | `TotBytes` |
| `src_bytes` | int | バイト、≤ byte_count | 送信元から送ったバイト数 | `SrcBytes` |
| `duration` | str（小数） | 秒（小数 6 桁） | フローの長さ | `Dur` |
| `label` | str | `benign`・`botnet`・`unknown` | 答え（評価専用）。`ctu_label` の分類 | `Label` から分類 |
| `ctu_label` | str | 例 `From-Botnet-V52-1-ICMP` | 原典のラベル（`flow=` を除いたもの）。**答えを含むので検出の入力にしない** | `Label` |
| `capture_id` | str | `CTU-13-S11` | 記録の識別子 | なし（付与） |
| `source_line` | int | | 原典ファイルの行番号（ヘッダーが 1 行目） | なし（付与） |

注意：`Dir`・`State`・`sTos`・`dTos` は使わない。HTTP の情報（URL・メソッド・ステータス）は**含まれない**（フローの記録のため）。

## 2. `data/c1e/data_transfer_small.csv`

`network_flows_small.csv` と同じ 3,301 フロー（同じ `record_id`・`source_line`）。

| 列 | 意味 |
| --- | --- |
| `record_id`・`timestamp`・`label`・`ctu_label`・`capture_id`・`source_line` | 上と同じ |
| `src_host`・`dst_host` | 上の `src_ip`・`dst_ip`（列名は C-1E の Tiny Dataset に合わせた） |
| `byte_count` | **送信元が送ったバイト数**（原典の `SrcBytes`。上の `src_bytes`） |

`botnet` は情報流出の正解ではない（DDoS・C&C などの通信）。情報流出のラベルはこのデータにない。

## 3. `data/c1c/web_access_log_small.csv`・`web_access_log_extended.csv`（NASA-HTTP）

1 行 = HTTP リクエスト 1 件。時刻の昇順（同じ秒の中は原典の行の順）。**接続元の列はない**（r2 で削除。提供者の利用条件に合わせるため）。

| 列 | 型 | 単位・値域 | 意味 | 原典 |
| --- | --- | --- | --- | --- |
| `request_id` | int | 1〜 | ファイル内の連番 | なし（付与） |
| `source_line` | int | | 原典（7 月分の展開後）の行番号 | なし（付与） |
| `timestamp` | str | ISO 8601、`-04:00` | リクエストの時刻（1 秒単位、米国東部夏時間） | `[DD/Mon/YYYY:HH:MM:SS -0400]` |
| `method` | str | `GET`・`HEAD`・`POST` | HTTP メソッド | リクエスト行の 1 語目 |
| `url` | str | `/` で始まる | URL のパス部分（`?` 以降を削除。個人のディレクトリ名 `/~名前` は `/~user` に置換、r3） | リクエスト行の 2 語目 |
| `query_removed` | str | `yes`・`no` | `?` 以降を削除したか（派生） | なし（付与） |
| `status` | int | 200・304・302・404 など | HTTP ステータスコード | 応答コード |
| `response_bytes` | int または空欄 | バイト | 応答の大きさ。空欄 = 原典が `-` | バイト数 |
| `label` | str | `unknown` のみ | 攻撃の答えはない | なし |

## 4. ラベルの定義と評価の単位（発展演習 Notebook 4.1）

送信元（`src_ip`）ごとの答え：`botnet` のフローが 1 件でもあれば `botnet`、すべて `benign` なら `benign`、それ以外は `unknown`（評価から除く）。
Small：送信元 435（botnet 3、benign 5、unknown 427）。Extended：3,547（botnet 3、benign 5、unknown 3,539）。

## 5. 匿名化

salt 付き HMAC-SHA256 の値の順に番号を付ける（同じ値は同じ ID。番号の大小は時刻・ラベル・アドレスの範囲と無関係）。
salt と対応表は教員の非公開領域（リポジトリの外。配布しない、Git 管理外）。
CTU-13 の大学内アドレスのまとまり（147.32.x.x）などの情報は失われる。NASA は接続元そのものを配布しない。
再識別：原本は公開されており、時刻・バイト数から原本の行を特定することは可能（`source_line` も記録している）。
匿名化の目的は、配布物に IP・ホスト名を直接載せないことで、原本が公開済みの情報の秘匿ではない。
