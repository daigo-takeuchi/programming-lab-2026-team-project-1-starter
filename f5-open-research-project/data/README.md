# data/：F5 のデータ

すべて教員側で作った小規模なデータです（外部のサービス・ダウンロードは使っていません）。由来とライセンスは `LICENSE_AND_SOURCES.md`。

| ファイル | 内容 |
| --- | --- |
| `scenes/scenes.json` | シーン：tiny（手計算用）・basic（標準）・obstacle（中継位置に障害物）・unreachable（右の箱へ到達不能）・holding（青を持って開始）・narrow（区間が 1 つ通れない）。登録済みの位置（waypoints、座標 m、workspace）・区間（edges：[a, b, コスト, 低い区間か]）・場所（locations：接近位置・容量・座標）・物体・障害物 |
| `lexicon.json` | ルールベースの解釈の語彙辞書（物体・配置先・intent・安全の無効化・未対応の動作・否定・指示語・未知の物体／配置先・回避の語） |
| `commands/candidates.json` | 命令候補（登録済みの表現、52 件）。検索型の解釈が使う |
| `commands/tiny.json` | 手計算用：命令候補 4 件・命令 8 件 |
| `commands/small.json` | 開発用（Benchmark と同じ文を含まない） |
| `commands/benchmark.json` | 比較実験用（category：known・paraphrase・typo_known・typo_paraphrase・word_order・unseen_vocabulary・unknown_object・unknown_destination・ambiguous・unsafe・unsupported・negation・context・multi・constraint） |
| `commands/robustness.json` | 頑健性：雑音・言語の混在・全角・範囲外・空・矛盾・注入・誤字 2 つ |
| `commands/e2e.json` | 統合実験（実験 7）：命令とシーン |
| `llm/recorded_responses.json` | RecordedResponseBackend の**模擬応答**（実際の LLM の出力ではない） |
| `dataset_manifest.json` | 件数・各ファイルの SHA-256（言語・シーンのデータ） |
| `control/gains.json` | 制御周期ごとの離散時間 LQR のゲイン（Q・R・離散化と Riccati の反復の条件つき）と PID のゲイン |
| `control/imitation_train.json`・`control/imitation_eval.json` | LQR を教師とする模倣学習のデータ（入力の特徴、飽和させない教師の制御入力 [N·m]）。学習用（seed 101、600 件）と評価用（seed 202、300 件 ＋ 範囲外 60 件）は別 |

命令の項目：`{"id", "text", "lang"（ja・en・mixed）, "level"（A〜F、R は拒否・確認要求が正解）, "category", "source", "template_id", "expected"}`。
`expected` は `{"status": "accept"|"reject"|"clarify", "tasks": [...], "reason": ...}`。

**分割**：命令候補と評価用は分けています。評価用の文は、category が `known`（意図的に命令候補と同じ文：再認識）の場合を除き、
命令候補と同じ文・同じテンプレートを使っていません（`tests/test_data.py` で確かめる）。

**注意**：語彙辞書と評価データは同じ作成者が作ったので、ルールベースの評価は楽観的になりがちです（`unseen_vocabulary` は辞書にない語）。
独自研究では、チームで書いた別の評価文（実名・個人情報を含めない）でも確かめてください。
