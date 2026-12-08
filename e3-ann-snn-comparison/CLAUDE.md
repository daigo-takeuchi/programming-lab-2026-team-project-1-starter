# E3 開発メモ（開発者用・配布しない）

- Notebook は `scripts/build_notebook.py` で生成する。直接編集しない。生成後は出力・実行番号のない状態でコミットする。
- 学生実装課題のセルは `# 【学生実装課題` で始め、本体は `raise NotImplementedError("学生実装課題")`（docstring は可）。トップレベルの関数のみ。
- 教員提供のモジュール（`snn*.py`）・テスト・Notebook のヒントに、課題の完成したコードを書かない。
- 参照実装・誤りの例・検証の記録はリポジトリの外の教員用の場所に置く。このフォルダに `solutions/` を作らない。
- 約束：0 始まり、比較は `>`（同時発火は 0）、最初のビットが最上位、量子化は 1 つ目の anchor が最上位の桁、
  Route B は `W[src][dst]`、Route D の `W_res` は行が受け手、Hopfield は局所場 0 なら今の値のまま。
- 配布物は `scripts/build_student_package.py`（許可リスト方式・固定の日時・漏れの検査）で作る。

## Visual Learning Edition（v1.2 候補、Phase 2.2）

- 図表は `figure_manifest.json` と `figure_sources/make_figures.py` が正本（`FIGURE_SOURCES.md`）。Notebook は `tools/visual_learning/vlbuild.py` で「生成 → 図表の埋め込み → 検証」を一度に行う。`scripts/build_notebook.py` を直接 `--force` で実行しない（図表があると止まる）。
- E3 は `visual_style.py` を同梱しない（visual_style は Colab でのフォント導入に subprocess を使い、`build_student_package.py` の FORBIDDEN_MODULES に当たるため）。文字の大きさ・DPI・図の大きさは visual_style と同じ値を `snnviz._RC` に持つ。日本語フォントは「あれば使う」（自動導入はしない）。ないときは図の中を英数字だけにし、元の日本語の題・軸・凡例は図の上に文字で表示する（`snnviz._t`）。
- Notebook の中の `snnviz.table` は HTML の表（`USE_TEXT` のとき・Notebook の外は文字の表）。
- 可視化の改訂で計算・学生実装・データ・テストを変えない。確認は `tools/visual_learning/vlprotect.py`（設定 `figure_sources/vl_protect.json`。変更したセル・ファイルは理由を書いて申告する）。
- 図の生成スクリプトに学生課題の完成コードを書かない（LIF は連続時間の模式の曲線、比較・LUT は手で求めた値）。
