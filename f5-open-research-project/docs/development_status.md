# F5 統合 Starter v1.0：開発記録（教員用・承認候補）

最終更新：2026-12-01。**2026-12-01 教員が正式承認**（ZIP SHA-256 e49676da34dc7e77580cada0b777ec5e9bc2cdeae948c1a32806a81320bc6158、難易度 ★4/★3/★4）。
教員レビュー用の最終報告は `docs/final_report.md`。

## 1. 経緯

| 日時 | 内容 |
| --- | --- |
| 2026-12-01 | 初回の指示：生成 AI による自然言語指示 → ロボット動作計画・安全な実行（単一 Notebook、必須 12・選択 6） |
| 2026-12-01 | 教員の追加指示で方針を変更：SNN・非スパイキング神経回路・古典／現代制御の比較を追加。初回の Mutation testing（35/66 件）は中止 |
| 2026-12-01 | 教員の決定：**単一 Notebook＋Stage 分割**（管理スクリプトの main_notebook で全課題を検証するため）。共通必須コア 7・ルート A/B/E/F |
| 2026-12-01 | 教員レビュー：構成・難易度（★4/★3/★4）・既知の制約を受け入れ。E＋F は選択的な発展の構成。assistant_authored の実物のレビュー用ページを作成 |
| 2026-12-01 | **正式承認**（assistant_authored の最終監査：問題なし）。承認のコミット → PR → merge → starter_packages.json に登録 → T018 に導入（final_report.md の「正式承認」の節） |

## 2. 学生の当初の希望と研究テーマの再定義

- 当初の希望：自然言語でロボットに指示し、生成 AI が制御コード・制御信号を生成してロボットを動かす。
- 再定義：生成 AI は高レベルの目標（構造化タスク）だけを作り、検証してから許可された動作プリミティブに変換する。制御信号（トルク等）は
  生成 AI に作らせず、PID・LQR・ANN・SNN の運動制御器が計算する。任意のコード生成は実行しない（研究案として残す）。
- 研究の方向：言語（A）・計画（B）・運動制御（E）・ニューロモルフィック（F）から選ぶ。F5 の正式トピック名は変えない。

## 3. 承認候補の構成（要約）

| 項目 | 内容 |
| --- | --- |
| メイン Notebook | `F5_generative_ai_robotics_starter.ipynb`：230 セル（コード 77）、Stage 0〜5、学生実装課題 30（Level 1：7、Level 2：19、Level 3：4）、動作確認 17 か所 |
| 教員提供モジュール | robotdata・robotenv・robotsafety・robotbackend・robotllm・robotbench・robotcheck・robotviz・robotmujoco・robotcontrol・robotneuro（11、計 2,564 行） |
| データ | 命令（候補 52・Benchmark 138・Small 31・Robustness 33・E2E 22）、シーン 6、語彙辞書、LLM の模擬応答、制御のゲイン、模倣学習（学習 600・評価 360） |
| 学生用テスト | 153 テスト（tests/ の 8 ファイル） |
| 参照実装 | solutions/（Git 管理外）。30 関数・560 行（最長 validate_action_sequence 61 行） |

詳細・検証の結果・JSON 候補は `docs/final_report.md`。

## v1.1（教育的表現の改訂、2026-12-03 教員承認）

- 学生向けの説明文だけを改訂（README.md・TASKS.md・AI_LEARNING_GUIDE.md・Notebook の Markdown）。コードセル・Python のファイル・テスト・データ・課題の構成は v1.0 と同一。
- 配布 ZIP（v1.1）：44 ファイル、200,104 バイト、SHA-256 `26f31fa2285e6fff559955eb92ae84ad6036b5148a318bdcc531db640bc06f31`。v1.0 の ZIP（SHA-256 `e49676da34dc7e77580cada0b777ec5e9bc2cdeae948c1a32806a81320bc6158`）の記録は上のとおり保持。
