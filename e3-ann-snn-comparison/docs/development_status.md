# E3 統合 Starter v1.0 開発状況（教員用・配布しない）

- 状態：**承認候補（未承認）**。push・PR・merge・正式登録・チームへの導入は行っていない。
- 構成：単一 Notebook（Stage 0〜5 ＋ Appendix）、学生実装課題 32（Core 9・Route A 5・B 4・C 5・D 5・発展 4）。
  チームの必須は 13〜14 課題。
- 生成：`scripts/build_notebook.py`（`nb_stage0_1.py`・`nb_stage2.py`・`nb_stage3_5.py`）。Notebook を直接編集せず、生成スクリプトを直して再生成する。
- 配布物：`scripts/build_student_package.py` → `dist/e3-ann-snn-comparison-starter.zip`（固定の日時で決定的に作る）。
- 参照実装・誤りの例・検証の記録は Git 管理外の教員用の場所にある（このリポジトリには含めない）。
- 教員の判断が必要な事項は、最終報告（教員用）にまとめた（ZIP 名・トピック名・難易度・ルート数・Colab の実機確認など）。

## 検証の要約（教員の環境、ローカル）
- unittest 158（参照実装で失敗 0、未実装ではすべてスキップ）。
- Run All：未実装・Core のみ・Core＋各ルート・全ルート・matplotlib なし・オフラインで、エラー 0。
- 変異テスト：誤り 106 件すべてを unittest で検出、等価 7 件は生存（等価判定済み）、教員提供コードへの誤り 15 件すべてを検出。
- **Google Colab の実機では未確認**（教員の確認が必要）。
