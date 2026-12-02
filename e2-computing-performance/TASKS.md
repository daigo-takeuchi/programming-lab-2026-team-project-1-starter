# TASKS：E2 Starter の進め方

課題は「1 つのセル＝1 つの実装単位」です。各課題のすぐ下の【動作確認】で [OK] を確かめ、**unittest も成功させます**。
必須：Stage 1（13）＋ Stage 2（5）＋ 選んだルート（A 4・B 4・C 5・D 4）＝ **22〜23 課題**、実験 C1〜C10（GPU の部分は GPU がある場合）、Stage 5。

## 段階 0：準備（Stage 0、全員）
- [ ] Colab（`COLAB_GUIDE.md`）または自分の PC で、設定のセル・環境の確認のセルを実行する（GPU が使えるかの状態を記録する）。
- [ ] チームで研究ルートを選び、設定のセルの `SELECTED_ROUTES` を書きかえる（A〜D から少なくとも 1 つ）。
- [ ] 第0.5章（CPU と GPU の仕組み）・第0.6章（時間計算量と領域計算量）を読む。

## 段階 1：基本データ構造と基本アルゴリズム（Stage 1、全員必須）
- [ ] ArrayStack・RingQueue（第1.2・1.3章）：作り直しの回数・写した要素の数まで仕様どおりに。
- [ ] linear_search・binary_search（第1.4章）：比較回数の数え方、重複の最初の位置（lower_bound）。
- [ ] build_graph・bfs・dfs（第1.5・1.6章）：**キューに入れるときに訪問済み**（BFS）、隣を降順に積む（DFS）。
- [ ] 6 つのソート（第1.7章）：比較・交換・ずらし・書き込みの数え方、安定性。
- [ ] 実験 C1〜C4 を実行し、考察を書く。

## 段階 2：数値計算と並列計算（Stage 2、全員必須）
- [ ] sequential_reduce・tree_reduce・matmul_naive・estimate_workload・roofline_point。
- [ ] 実験 C5・C6・C7・C9・C10（GPU がなければ C7 の GPU と C10 は理由を表示してスキップ。**値を作らない**）。

## 段階 3：選んだルート（Stage 3）
- [ ] 選んだルートの課題（A 4・B 4・C 5・D 4）と、そのルートの実験（RA・RB・RC・RD）。
- [ ] （任意）Route E の課題・実験、Route F の調査。

## 段階 4：統合評価（Stage 4、全員）
- [ ] 実験 C8（Scaling・時間と空間・Pareto）、第4.2章の統合の表（**時間と領域を同じくらいくわしく**）。
- [ ] 第4.5章：`perfcheck.progress` と `perfcheck.run_tests(globals())`。結果の保存（Colab ではダウンロード）。

## 段階 5：独自研究とまとめ（Stage 5、全員必須）
- [ ] 研究の問い・仮説（理論による予想）・実験計画・結果・考察・再現性・AI の利用の記録。

## 提出前の確認
1. Notebook を保存し、出力を消してからコミットする。
2. このフォルダで、選んだルートを指定して unittest を実行する（必須の課題の未実装は**失敗**になる）：
   - Linux・macOS・Colab の端末：`E2_FINAL_ROUTES=A python -m unittest discover -s tests`（2 つなら `A,C`）
   - Windows（PowerShell）：`$env:E2_FINAL_ROUTES="A"; python -m unittest discover -s tests`
3. 失敗が 0 であること。選んでいないルート・Route E のスキップは想定どおり。

**合格の条件**：必須の課題がすべて実装され、Notebook の動作確認と unittest が成功し、実験の結果と考察（実測値・理論値・仮想の値の区別、
時間と領域の両方の分析）があること。**GPU が CPU より速いこと・GPU を使えたことは条件ではありません**（GPU がない場合は第0.4章の代わりの計画）。
