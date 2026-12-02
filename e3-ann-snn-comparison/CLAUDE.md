# E3 開発メモ（開発者用・配布しない）

- Notebook は `scripts/build_notebook.py` で生成する。直接編集しない。生成後は出力・実行番号のない状態でコミットする。
- 学生実装課題のセルは `# 【学生実装課題` で始め、本体は `raise NotImplementedError("学生実装課題")`（docstring は可）。トップレベルの関数のみ。
- 教員提供のモジュール（`snn*.py`）・テスト・Notebook のヒントに、課題の完成したコードを書かない。
- 参照実装・誤りの例・検証の記録はリポジトリの外の教員用の場所に置く。このフォルダに `solutions/` を作らない。
- 約束：0 始まり、比較は `>`（同時発火は 0）、最初のビットが最上位、量子化は 1 つ目の anchor が最上位の桁、
  Route B は `W[src][dst]`、Route D の `W_res` は行が受け手、Hopfield は局所場 0 なら今の値のまま。
- 配布物は `scripts/build_student_package.py`（許可リスト方式・固定の日時・漏れの検査）で作る。
