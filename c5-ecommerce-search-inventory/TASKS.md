# C-5 TASKS：課題の一覧・達成条件・成果物

進め方の中心は Notebook `C5_ec_search_inventory_starter.ipynb` です。この TASKS.md は、課題全体の一覧と進み具合の確認に使います。
学生が実装する関数は、すべて Notebook の【学生実装課題】セルにあります（`.py` ファイルは教員提供で、編集しません）。

## 1. 日程・提出・評価（教員が記入）

| 項目 | 内容 |
| --- | --- |
| 提出期限 | 【教員記入】 |
| 発表日・発表時間 | 【教員記入】 |
| 最終提出方法 | 【教員記入】 |
| 配点・評価基準 | 【教員記入】 |
| 生成 AI の利用ルール | 【教員記入】 |

## 2. 必須課題（14 関数）

| ID | 関数 | 内容 | Level | Notebook | 確認するテスト |
| --- | --- | --- | --- | --- | --- |
| C5-L1-1 | `linear_search_product(products, product_id)` | 線形探索で商品IDから商品を探す（なければ `None`） | 1 | 第3章 | `tests/test_search.py` |
| C5-L1-2 | `build_sorted_index(products)` | 商品IDの昇順の索引 `(sorted_ids, sorted_products)` を作る（重複は `ValueError`） | 1 | 第3章 | `tests/test_search.py` |
| C5-L1-3 | `binary_search_product(sorted_ids, sorted_products, product_id)` | 二分探索で商品を探す（while 文で自分で実装） | 1 | 第3章 | `tests/test_search.py` |
| C5-L1-4 | `build_product_index(products)` | `{商品ID: 商品}` の dict の索引を作る（重複は `ValueError`） | 1 | 第4章 | `tests/test_search.py` |
| C5-L1-5 | `filter_by_category(products, category)` | カテゴリが一致する商品（元の順番） | 1 | 第5章 | `tests/test_filters.py` |
| C5-L1-6 | `restock_product(product, quantity)` | 入荷：在庫を増やし、新しい在庫数を返す | 1 | 第6章 | `tests/test_inventory.py` |
| C5-L1-7 | `sell_product(product, quantity)` | 販売：足りれば減らして `True`、足りなければ何も変えずに `False` | 1 | 第6章 | `tests/test_inventory.py` |
| C5-L2-1 | `filter_by_price(products, low, high)` | 価格帯（両端を含む）の商品を (価格, ID) の順で | 2 | 第5章 | `tests/test_filters.py` |
| C5-L2-2 | `sort_by_price(products, descending=False)` | 価格順の並べ替え（同じ価格は ID の小さい順） | 2 | 第5章 | `tests/test_filters.py` |
| C5-L2-3 | `find_low_stock_products(products, threshold)` | 在庫が threshold 以下の商品を (在庫, ID) の順で | 2 | 第6章 | `tests/test_inventory.py` |
| C5-L2-4 | `insert_sorted(sorted_ids, sorted_products, product)` | ソート済みの索引に、順番と対応を保って挿入する | 2 | 第7章 | `tests/test_maintenance.py` |
| C5-L2-5 | `remove_sorted(sorted_ids, sorted_products, product_id)` | ソート済みの索引から取り除く（なければ `KeyError`） | 2 | 第7章 | `tests/test_maintenance.py` |
| C5-L2-6 | `remove_from_list(products, product_id)` | 商品のリストから取り除く（なければ `KeyError`） | 2 | 第7章 | `tests/test_maintenance.py` |
| C5-L2-7 | `update_product(product, changes)` | 商品情報の更新（不正なら何も変えずに `ValueError`。ID は変えられない） | 2 | 第7章 | `tests/test_inventory.py` |

教員提供の「索引の組み合わせ」（`make_store`・`register_product`・`delete_product` など、Notebook 7.3 節）と、
検索・更新が混ざった業務で 3 方式の結果が一致するか（`tests/test_workload.py`）も、必須の関数が正しければ成功します。

**異常な入力の扱い（共通）**：不正な数量・価格・在庫・重複した ID は `ValueError`、存在しない商品IDは `KeyError`（索引の組み合わせ・削除）、
見つからない検索は `None`、在庫不足の販売は `False`。**失敗した処理はデータを変えない**。

### 必須の実験（第8章）

| 実験 | 内容 |
| --- | --- |
| 実験 1 | 商品数 N（100〜100,000）と 1 回の検索時間（list・ソート済み list・dict） |
| 実験 2 | 検索の成功率（0〜100%）の影響 |
| 実験 3 | 索引の構築時間・メモリと、検索回数 Q による総コスト T_build + Q × t_search |
| 実験 4 | 更新のコスト（在庫の更新・登録・削除）と N の関係 |
| 実験 5 | 検索と更新が混ざった業務（Read-heavy・Balanced・Update-heavy）の総処理時間と、総コストのモデルによる予測との比較 |

各実験の【考察課題】（必須と書かれたもの）に答えます。**時間を比べる前に、3 方式の結果が一致することを確かめます**（実験のコードが自動で確かめます）。

## 3. 選択課題（Level 3。1 つ以上を推奨。すべてを実装する必要はない）

| ID | 関数 | 内容 | Notebook | テスト |
| --- | --- | --- | --- | --- |
| C5-L3-1 | `search_by_name(products, keyword)` | 商品名の部分一致検索（大文字・小文字を区別しない） | 5.4 | `tests/test_advanced.py` |
| C5-L3-2 | `build_category_index(products)` | カテゴリ別の索引 | 5.4 | `tests/test_advanced.py` |
| C5-L3-3 | `search_products(products, category, low, high, keyword, in_stock_only)` | 複数条件（AND）の検索 | 5.4 | `tests/test_advanced.py` |
| C5-L3-4 | `sell_cart(by_id, items)` | カートの一括購入（全部か、何もしないか） | 6.6 | `tests/test_advanced.py` |

選択課題のテストは、未実装ならスキップされます（スキップのままでも必須課題の評価には影響しません）。

## 4. チーム独自の研究課題（必須）

Notebook 第9章の候補（A〜I）から選ぶか、教員の承認を得て独自のテーマを設定します。**テーマはチームで決めます。**
研究上の問い・背景・仮説・比較対象・独立変数・従属変数・統制条件・実装・実験結果・考察・限界・改善案を、第9章の【記入欄】に書きます。
既存のコードを実行するだけでは、独自研究とはみなしません（何かを実装・変更して、比べる）。

## 5. 役割分担（例）

| 担当 | 3 人の例 | 4 人の場合 |
| --- | --- | --- |
| A | 商品検索（第3・4章）と実験 1〜3 | 同じ |
| B | 条件検索・並べ替え（第5章）と Level 3 | 同じ |
| C | 在庫管理・索引の維持（第6・7章）と実験 4・5 | 在庫管理と索引の維持 |
| D | — | 実験 4・5 と独自研究の実験設計 |

**全員が何らかの形で実装・実験・検証に関わるようにしましょう。**

### 共同開発のルール

- 各自が自分の PC にリポジトリを `git clone` し、`.venv` は各自で作る（`.venv` はコミットしない）。
- **同じ Notebook を複数人で同時に編集しない**（Git で衝突しやすい）。担当セルを決め、統合担当者を決める。
- 独立した発展機能は、別の `.py` ファイルや別の Notebook に分けてよい。
- 小さな変更は main に直接 push してもかまいません。複数人が並行して作業するときや大きな変更では、branch（例：`feature/category-index`、`experiment/workload-mix`）で作業し、Pull Request で共有・確認してから統合する方法がおすすめです。
- コミットする前に Notebook の実行結果を消す。統合した後は「再起動」→「すべて実行」で確かめる。
- 実験の結果と考察は、チーム全員で共有する。

## 6. 想定作業時間（設計上の見積もり。学生による実測ではありません）

| 部分 | 目安 |
| --- | --- |
| 第0〜4章（環境・データ・検索・索引） | 3〜5 時間 |
| 第5〜7章（条件検索・在庫管理・索引の維持） | 4〜6 時間 |
| 第8章（実験 1〜5・考察） | 3〜5 時間 |
| 第9〜11章（独自研究・まとめ・発表準備） | チームの計画による |

## 7. 最終成果物

1. **Notebook**：必須 14 関数の実装、実験 1〜5 の結果（表・グラフ・実験条件）、考察、独自研究、総合考察
2. **コード**：独自研究で追加・変更したコード（テストが成功すること）
3. **報告**（README への追記、または別の報告ファイル。形式は教員の指示に従う）：RQ1〜RQ4 に対するチームの答え、独自研究の問い・方法・結果・考察、参考にした文献・Web ページの出典
4. **Git の記録**：branch・Pull Request・コミットの履歴

## 8. 提出前チェックリスト

- [ ] 必須の 14 関数を実装し、Notebook の最後の確認セルで [未実装]・[NG]・[エラー] が出ない
- [ ] `python -m unittest discover -s tests -v` が成功する（選択課題のテストは、未実装ならスキップでよい）
- [ ] 「再起動」→「すべて実行」で、最後まで例外なく実行できる
- [ ] 実験 1〜5 の結果と実験条件（PC・OS・Python のバージョン・N・Q・seed・測定回数）を記録した
- [ ] グラフの軸・単位・凡例が分かる。予測（計算）と実測を区別している
- [ ] 必須の考察課題・独自研究・総合考察を書いた
- [ ] 役割分担と、各メンバーが関わった実装・実験・検証を、Git の履歴で説明できる
- [ ] Notebook の実行結果を消してからコミットした。`.venv`・大きな実験結果・個人情報をコミットしていない

## 9. 発表で説明すること

発表時点で達成したところまでの成果をまとめて発表してください。すべての課題が完成している必要はありません。
実装できた部分、得られた実験結果、試行錯誤した点、今後の課題などを整理して伝えましょう。

構成の例（すべての項目に完成した成果がそろっている必要はありません）：

1. 研究・開発テーマの背景と目的
2. チームが取り組んだ課題
3. 使用したアルゴリズム・データ構造・技術
4. 実装できた機能
5. 実験結果・動作確認・テスト結果
6. 試行錯誤した点と学んだこと
7. 現在の到達点と未完成の部分
8. 今後の改善・発展の方向性

- 実験まで到達していない場合は、実装の状況、実験の計画、技術的な課題を説明しましょう。
- 実験の結果が期待と違った場合も、その理由を考察してみましょう。
- 未完成の部分は、完成したように見せず、現在の到達点・残っている問題・今後の方針として説明してください。
- 実施していない実験を実施したものとして扱ったり、存在しない結果を作ったりしないでください。
- 発表の形式・時間・提出の方法は、教員の指示に従ってください。

1. 3 つの方式（list・ソート済み list・dict）による商品検索と、理論・実測の比較（RQ1）
2. 条件検索と価格順の並べ替え、ID の完全一致検索との違い（RQ2）
3. 在庫更新・登録・削除で、在庫と索引の整合性をどう保ったか（RQ3）
4. 検索と更新の比率による方式の優劣と、総コストのモデル（RQ4）
5. 独自研究の問い・仮説・結果・考察
