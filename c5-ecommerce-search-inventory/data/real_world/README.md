# 実データから作った商品カタログ（Dataset D・任意の発展用）

`online_retail_ii_products.csv` は、イギリスのオンライン小売業者の**実際の取引履歴**（UCI Online Retail II）から作った商品カタログです。実データの前処理や「データの品質」を考える発展課題に使えます。**必須の課題・実験では使いません。**

## 注意（標準のデータとの違い）

| 列 | このファイルでの意味 |
| --- | --- |
| `id` | 元の商品コード（StockCode）に対応づけた整数（対応表：`online_retail_ii_id_map.csv`） |
| `name` | 元データの商品説明（英語・大文字が中心。表記のゆれ・記号を含む） |
| `category` | **すべて `Uncategorized`**（元データにカテゴリがないため） |
| `price` | **英ポンドのペンス（1/100 ポンド）単位の整数**。**円ではありません**（例：`125` は 1.25 ポンド） |
| `stock` | **合成した在庫数**（元データに在庫はありません。実際の在庫ではない） |

- `ecdata.load_products("data/real_world/online_retail_ii_products.csv")` で読み込めます（4,707 件）。
- 価格を「円」として表示・比較しないでください。円の価格の Tiny・標準のデータと、価格を直接比べないでください。
- カテゴリが 1 種類なので、カテゴリ検索の実験には向きません。

## 出典とライセンス

- データ：Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- 配布元：https://archive.ics.uci.edu/dataset/502/online+retail+ii
- ライセンス：Creative Commons Attribution 4.0 International（CC BY 4.0） https://creativecommons.org/licenses/by/4.0/legalcode
- 元のファイル：`online+retail+ii.zip`（2026-12-18 取得、45,622,418 バイト、SHA-256 `572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb`）

**このファイルは元データを加工したものです**（元の作成者は、この加工に関与・保証していません）。

## 加工の内容

1. 取引の行（1,067,371 行、2009-12〜2011-12）を、商品コード（大文字にそろえる）ごとにまとめた。
2. 商品ではないコード（送料 `POST`・手数料・調整・ギフト券・テストなど 61 種類、6,093 行）を除いた。
3. 代表の商品名・価格には「正常な販売」の行（1,036,877 行）だけを使った。取消（請求書番号が C で始まる、18,285 行）・数量が 0 以下（3,426 行）・単価が 0 以下（2,690 行）の行は使わない。
4. 商品名：正常な販売の行の商品説明の最頻値（同数なら文字列の昇順で最初のもの）。
5. 価格：正常な販売の行の単価（ペンスに四捨五入）の中央値（`median_low`。数量では重みづけしない）。
6. 正常な販売が 1 件もない商品コード（363 種類）は入れない。結果は 4,707 件。
7. 行の順番は、元データでその商品が最初に売れた順（ID の順ではない）。
8. 顧客ID・国・請求書番号・日時・数量は**含めていない**。在庫（`stock`）は商品コードと seed 2026 から作った合成値。

作り直すとき（教員用）：`python3 scripts/prepare_online_retail_ii.py --source <online+retail+ii.zip>`。取得情報・除外の件数・出力の SHA-256 は `online_retail_ii_processing.json` にあります。
