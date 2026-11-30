# A-2 のデータ

## `tiny/`（手で確かめられる小さなデータ）

この教材のために作った整数のリストです（JSON、`{"description": ..., "values": [...]}`）。読み込みは `sortdata.load_tiny(name)` です。

| name | 内容 |
| --- | --- |
| `mini_7` | `[8, 3, 5, 1, 9, 2, 7]`（改訂前の starter.py と同じ） |
| `duplicates_12` | 重複の多い 12 個 |
| `negatives_10` | 負の数・0・重複を含む 10 個 |
| `reversed_8` | 降順の 8 個 |
| `same_6` | すべて同じ値の 6 個 |

## 生成するデータ（`sortdata.make_values(n, kind, seed)`）

大きなデータはファイルとして置かず、実験のたびに作ります（同じ n・kind・seed なら毎回同じ。大きなファイルを Git に入れないため）。

| kind | 内容 | 値の集まり |
| --- | --- | --- |
| `random` | ランダムな順 | -5n〜5n から重複なしに n 個（`base_values`） |
| `sorted` | 昇順 | random と同じ |
| `reversed` | 降順 | random と同じ |
| `nearly_sorted` | 昇順の列に、ランダムな位置の隣どうしの交換を round(n × 5%) 回（最低 1 回） | random と同じ |
| `few_unique` | 値の種類が max(1, n // 10) 個 | 別（0〜種類数−1） |
| `all_equal` | すべて 7 | 別 |
| `runs` | 昇順の区間が 4 つ（発展） | random と同じ |

- **並び方の実験**（random・sorted・reversed・nearly_sorted）は同じ値の集まりなので、並び方の影響だけを比べられます。**重複の実験**（few_unique・all_equal）は別の値の集まりなので、分けて考えます。
- 乱れの程度は**転倒数**（`sortdata.inversions`）で表します。隣どうしの交換 1 回で転倒数は 1 だけ変わるので、nearly_sorted の転倒数は交換の回数以下です（交換の回数と転倒数は同じではありません）。

## 安定性のためのレコード

`sortdata.Record(key, tag)` は**キーだけで大小を比べる**レコードです。`score_records()`（点数と名前の 6 件）と `make_records(n, n_keys, seed)` で作ります。
同じキーの要素の `tag` の順番が、並べた後も元の順番のままなら安定です。

実験の結果を保存するときは `results/` フォルダに置いてください（Git で追跡しない設定です）。
