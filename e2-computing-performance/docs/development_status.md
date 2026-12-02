# E2 統合 Starter v1.0：開発状況（公開用の要約）

**状態：正式承認（2026-12-02、教員）。**難易度：概念 ★★★★☆・実装 ★★★★☆・総合 ★★★★☆（親 README の難易度表と注記 ※14）。
承認した配布 ZIP：`e2-computing-performance-starter.zip`、29 ファイル、138,468 バイト、SHA-256 `d6f074619418d20a1df35bbfa99bc413cf4590f2a25692ba81240e742518e92f`（承認したコミット `8fd8b9e01de2ad3b1d397c2101da4465fa3d6f85`）。
必須：共通 18 課題＋研究ルート A〜D から 1 つ（4〜5 課題）＝1 チーム 22〜23 課題。Route E（量子計算・SNN）は発展の任意。
Notebook の動作確認に加えて unittest の成功を必須とします（未選択のルート・未実装の課題の skip は想定どおり）。
詳しい監査の記録（参照実装・誤りの例の結果・教員の環境の情報）は、Git 管理外の教員専用の場所にあります。

## 構成

- メインの Notebook `E2_cpu_gpu_computational_complexity_starter.ipynb`（Stage 0〜5＋Appendix）。学生実装課題 37 単位
  （Level 1：Stage 1 の 13・Stage 2 の 5、Level 2：A 4・B 4・C 5・D 4、Level 3：E 2）、関数の定義 43（トップレベル 35）。
- 教員提供のモジュール 8（perfenv・perfdata・perfbench・perfmemory・perfbackend・perfmodels・perfcheck・perfviz）。必須は NumPy だけ
  （matplotlib・PyTorch は任意）。
- データ：すべて合成（`perfdata.py`、seed 固定）。外部のデータセット・教科書のコードは使わない。

## 検証（概要）

| 項目 | 結果 |
| --- | --- |
| unittest | 114 テストメソッド。未実装の状態：成功（未実装・未選択は skip）、参照実装を入れた状態：成功、`E2_FINAL_ROUTES` で未実装を失敗として数える |
| Run All | 12 の状態（未実装・Stage 1 だけ・共通の必須・ルート A〜D・全部・matplotlib なし・親フォルダから・PyTorch CPU あり）で例外なし |
| 誤りの例（mutation） | 学生の誤りの例 167（厳密に同値の 2 を除く非同値 165 をすべて unittest で検出。挿入ソートのずらし・行列積のループ順 i → j → p・空の Reduction の型も確認）、教員提供モジュールの誤り 13（すべて検出） |
| 配布物 | 許可リストの 29 ファイル。2 回作って SHA-256 が同じ。ネットワークを遮断した状態・Windows の Python でも unittest が成功 |
| Google Colab（CPU ランタイム） | 未実装の状態・参照実装の状態・CPU の計算の確認に合格（GPU の検証は未実施として記録） |
| Google Colab（GPU ランタイム、Tesla T4） | 上に加えて、5 種類の演算を GPU の上で実行し、CPU（float64 の値）と誤差の上限の範囲で一致（ソート・探索は完全一致）。同期・転送・GPU メモリの計測に合格。GPU が CPU より速いことは条件にしない |
| 未検証 | macOS、T4 以外の GPU |

GPU がない場合は、GPU の実験は理由を表示してスキップします（値を作らない）。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・AI_LEARNING_GUIDE.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：29 ファイル、142,027 バイト、SHA-256 `f7c53423f042a67c9e37bd388a7bcb72c2003be6bc8fe9dfd5e20d4675bb8961`。v1.0 の ZIP（SHA-256 `d6f074619418d20a1df35bbfa99bc413cf4590f2a25692ba81240e742518e92f`）の記録は上のとおり保持。
