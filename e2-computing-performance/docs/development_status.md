# E2 統合 Starter v1.0：開発状況（公開用の要約）

**状態：正式承認の候補（教員のレビューの前）。正式承認・管理への登録・チームへの導入はまだ行っていません。**
難易度：提案（暫定）概念 ★★★★☆・実装 ★★★★☆・総合 ★★★★☆（教員の承認の前。親 README の難易度表は変更していない）。
Notebook の動作確認に加えて unittest の成功を必須とします（未選択のルート・未実装の課題の skip は想定どおり）。
詳しい監査の記録（参照実装・誤りの例の結果・教員の環境の情報）は、Git 管理外の教員専用の場所にあります。

## 構成

- メインの Notebook `E2_cpu_gpu_computational_complexity_starter.ipynb`（Stage 0〜5＋Appendix）。学生実装課題 37 単位
  （Level 1：Stage 1 の 13・Stage 2 の 5、Level 2：A 4・B 4・C 5・D 4、Level 3：E 2）、関数の定義 43（トップレベル 35）。
- 教員提供のモジュール 8（perfenv・perfdata・perfbench・perfmemory・perfbackend・perfmodels・perfcheck・perfviz）。必須は NumPy だけ
  （matplotlib・PyTorch は任意）。
- データ：すべて合成（`perfdata.py`、seed 固定）。外部のデータセット・教科書のコードは使わない。

## 検証（概要）

| 項目 | 結果（GPU のない Linux／WSL の環境） |
| --- | --- |
| unittest | 112 テストメソッド。未実装の状態：成功（未実装・未選択は skip）、参照実装を入れた状態：成功、`E2_FINAL_ROUTES` で未実装を失敗として数える |
| Run All | 12 の状態（未実装・Stage 1 だけ・共通の必須・ルート A〜D・全部・matplotlib なし・親フォルダから・PyTorch CPU あり）で例外なし |
| 誤りの例（mutation） | 学生の誤りの例 167（同値 5 を除く 162 をすべて unittest で検出）、教員提供モジュールの誤り 13（すべて検出） |
| 配布物 | 許可リストの 29 ファイル。2 回作って SHA-256 が同じ。ネットワークを遮断した状態・Windows の Python でも unittest が成功 |
| 未検証 | Google Colab（CPU・GPU）、GPU での実測、macOS |

GPU がない場合は、GPU の実験は理由を表示してスキップします（値を作らない）。
