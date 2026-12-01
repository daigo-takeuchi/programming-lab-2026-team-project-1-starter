# F5 統合 Starter v1.0：教員レビュー用 最終報告（承認候補）

作成：2026-12-01。ブランチ `feature/f5-integrated-starter`（ローカルのみ）。**正式承認・push・PR・merge・正式登録・本物の T018 への導入・
実機の接続はしていない。**数値は参照実装（solutions/、Git 管理外）を WSL（Python 3.12.3）で実行したもので、環境によって変わる。

## A. 開発結果と承認候補の状態

| 項目 | 内容 |
| --- | --- |
| 状態 | **承認候補**（2026-12-01 教員レビュー済み・正式承認前）。ローカルコミット 5（b73c20b・a04a50c・b7ce29e・2fd1d08・ccbac26）＋ 教員レビューの記録のコミット |
| 配布 ZIP | `f5-open-research-project/dist/f5-generative-ai-robotics-starter.zip`（Git 管理外）：**44 ファイル、196,537 B、SHA-256 `e49676da34dc7e77580cada0b777ec5e9bc2cdeae948c1a32806a81320bc6158`** |
| 構成 | 単一のメイン Notebook（230 セル、Stage 0〜5）、学生実装課題 30（全員必須 7・ルート別の必須 19・発展 4）、教員提供モジュール 11、テスト 153 |
| 検証 | 状態 10 通り（A・コアのみ・コア＋A/B/E/F/EF・C・matplotlib なし・親フォルダから）すべて合格、誤りの例 94/94 を unittest・Notebook の両方で検出、ZIP 単独（ネットワーク遮断）・模擬導入 合格 |

## B. 既存 F5 教材の調査

- 旧 F5（7e2966d）：自由テーマの汎用 Starter。`starter.py`・`algorithms/`（線形探索・二分探索の**完成コード**のデモ）・`experiments/`・`notebooks/` 01〜04・`textbook/README.md`。
  教科書のコードは import していなかった。Git 管理外のファイルはなかった。
- 旧履歴にあるデモの完成コードは新しい F5 の学生課題ではない（履歴は書き換えていない）。旧 README は `docs/legacy/README_legacy.md`、対応は `docs/legacy_mapping.md`。
- teams.json の F5 は「未改訂」、T018 は初回コミット 1 つ（4087d8e、remote なし）。D3 は承認・merge 済み（PR #11）で、作業ツリーの競合はなかった。

## C. 学生の希望の反映

当初の希望（自然言語 → 生成 AI が制御コード・制御信号 → ロボット）は、層に分けた研究に再定義した。生成 AI は高レベルの目標（構造化タスク）だけを作り、
検証してから許可された動作プリミティブ・目標状態に変換する。制御信号は PID・LQR・ANN・SNN が計算する。任意のコード生成は**実行しない**研究案として残した。
教員の追加指示（2026-12-01）で、運動制御（PID・LQR・ANN・SNN）とニューロモルフィック（疎結合・イベント駆動）の比較研究を加えた。

## D. 正式トピック名と研究タイトル

正式トピック名「自由テーマによるアルゴリズム研究」とディレクトリ名 `f5-open-research-project` は変えていない。チームの研究タイトル
「生成 AI を用いた自然言語指示に基づくロボット動作計画と安全な実行制御」（英題あり）は Notebook・README の中だけ。teams.json・T018 の README は変更していない。
親 README は F5 の説明の行（主なアルゴリズムの欄、Notebook の一覧、notebooks/ の一覧）だけを変更した（難易度の表は未変更）。

## E. システムアーキテクチャ（制御の階層）

自然言語の解釈 → タスク・動作系列 → 安全性の検証（学生）＋強制チェック（教員提供）→ 軌道・目標状態 → 運動制御入力（共通の Controller：reset・step・resources、
飽和は全制御器で共通）→ 制御対象の物理（数理モデル・MuJoCo）→ 観測（ノイズ）とフィードバック。Backend：Mock（必須）・MuJoCo（選択）・実機（既定で無効の Adapter の枠）。
生成 AI の出力をトルク等として送る経路はない。

## F. 動作プリミティブと状態遷移

HOME・MOVE・GRASP・LIFT・PLACE・RELEASE（引数・前提条件・実行後・コスト・失敗の条件を README・Notebook 第1.4章に表で定義）。**PLACE は把持を解除しない**
（RELEASE が必要）で統一。非常停止はプリミティブではない（ハードウェアの安全機構）。状態：位置・把持・下ろしている場所・物体の位置。シーン 6（tiny・basic・
obstacle・unreachable・holding・narrow）と規模を変える人工のシーン。

## G. 自然言語データセット

命令候補 52、Tiny（候補 4・命令 8）、Small 31、Benchmark 138（15 category、ja・en）、Robustness 33（ja・en・mixed）、E2E 22。由来：synthetic_template・
synthetic_perturbation・**assistant_authored（開発時に AI コーディング支援が書いた文。LLM の API による生成でも、人や学生が書いた文でもない）**・
fixture_simulated（LLM の模擬応答）。命令候補と評価用の重複・同じテンプレートは、テストで検査（known は意図的な再認識）。
**注意**：語彙辞書と評価データを同じ作成者が作ったので、ルールベースの評価は楽観的（unseen_vocabulary 12 件で確認できるようにした）。

## H. 自然言語解釈アルゴリズム

コア：ルールベース（16 段の判定表）。Route A：編集距離（DP、O(mn)）・文字 2-gram の TF-IDF（構築 O(G)・検索 O(N·k)）・閾値つき検索。発展：LLM（方式 1・2）。
参照実装の結果（Benchmark）：rule exact 0.84・誤受理 0・誤拒否 0.21、edit 0.36・誤受理 0.54、TF-IDF 0.59・誤受理 0.73（閾値で受理と拒否のバランスが変わる）。

## I. 動作計画アルゴリズム

コア：BFS（動作数の最小）・Dijkstra（コストの最小）・経路の復元。Route B：Template・A*。basic の赤→右：BFS 7 動作・コスト 15、Dijkstra 8 動作・コスト 12、
A* 同じコストで展開 23（Dijkstra 50）。obstacle では Template が失敗し探索は成功。

## J. 複数タスク最適化（旧ルート C → Route B）

Greedy（最近傍）・全探索（8 タスクまで）は B の必須、ビット DP（12 まで）・2-opt は発展。タスク間のコストの事前計算（近似）と毎回の計画の違いを実験 B3 で示す。

## K. LLM Backend

RecordedResponseBackend（模擬応答 83 件（解釈 79・動作系列 4）：正しい JSON・コードブロック・説明文つき・余分なキー・未知の物体・壊れた JSON・型の誤り・安全の無効化に従う応答、
方式 2 の動作系列を含む）、Local・API（学生が用意する generate_fn。**モジュールに通信のコードはない**、allow_live と環境変数 F5_ENABLE_LIVE_LLM=1 の二重の有効化）。
WSL に LLM の SDK・API キー・ローカル LLM はなく、Windows の Python に openai SDK はあるがキーはない。**ライブの LLM は一度も呼んでいない（RQ7 は未検証）**。

## L. Mock Backend の検証結果

正しい計画は成功、許可されていない動作・作業範囲外・長すぎる系列は rejected_by_safety（何も実行しない）、前提条件の違反は refused、GRASP の失敗の模擬（seed 固定で再現）。
「何でも valid と答える壊れた検証」でも Backend が止めることを Notebook で示す。

## M. MuJoCo の利用可能性と検証結果

MuJoCo 3.13.0 は既存の `~/snn_agent/.venv` にだけあり、**その Python を読み取り専用で借用**（`-I -B`、作業フォルダは scratchpad、前後で snn_agent の git status が同じ）。
モデルファイル（menagerie・PiPER）は複製していない。教育用のモデルを Python の中の MJCF で作った。

- Pick-and-Place（直交ロボット、**アームではない・Digital Twin ではない**）：計画のある 28 件すべて実行・物理的に配置。位置のずれ 3 cm・摩擦 0.3 で 10 回中 4 回成功、
  摩擦 0.1 は全失敗、「実行できたが箱の外」も発生（実行と物理的な成功を分けて数える）。
- 1 自由度の関節：同じパラメータの数理モデルとほぼ一致（例：LQR RMSE 0.1036 と 0.1037）。モデルの対応の確認であり、シミュレーションと実機の差の評価ではない。
- 学生の環境で MuJoCo を使えるかは未確認（requirements では任意）。記録：`teacher_audit/f5/mujoco_check.json`。

## N. 実機 Backend の設計と未確認事項

`RealRobotBackend`：enable=True・環境変数・教員の許可の記録・Adapter（send_primitive・hardware_estop_ready）・Mock の dry-run 成功が**すべて**揃わない限り not_executed。
機種固有のコマンドはない。**実機は接続も動作もしていない。**未確認：機種・SDK・通信・制御モード（位置／速度／トルク）・制御の権限・安全設備・数値の制限。
実機の内部サーボを置き換えるコードは作っていない（上位制御と下位制御を区別）。

## O. 安全性検証

二層：学生の validate_action_sequence（理由コード 8 種類）と教員提供の強制チェック（SAFETY_* の別体系）。実験 C4b：正しい計画と規則で壊した計画で、
学生の検証と Backend が止めたものを比べる。LLM の応答は厳密な JSON・スキーマの検査（説明文つきは拒否）。配布モジュールは構文木で exec・eval・subprocess・
通信を検査。**ソフトウェアの検証だけでは実機の安全は保証できない**と明記し、実機のチェックリスト 11 項目を用意。

## P. Research Questions

コア：RQ1・RQ4・RQ5・RQ6。A：RQ2・RQ3・（主要な発展）RQ7。B：RQ4・RQ8。E：RQ11（制御性能）・RQ12（計算資源・リアルタイム性）。F：RQ12・RQ13（疎結合・
イベント駆動）。発展：RQ14（Pareto）。Stage 4：RQ9（MuJoCo）・RQ10（実機）。使っていない LLM・MuJoCo・実機は「未検証」と書くよう Notebook に明記。

## Q. 実験の構成と参照実装による結果（代表）

| 実験 | 結果（参照実装） |
| --- | --- |
| E1 一定の目標 | 整定時間：LQR 0.43 s・ANN 0.45 s・SNN 0.79 s・PID 1.70 s（PID はオーバーシュート 20%） |
| E4 重力（非線形） | 定常偏差：PID 0.0016 rad、LQR 0.018・ANN 0.020・SNN 0.020（設計モデルが線形で積分がないため。**PID が有利な条件**） |
| E4 慣性 2 倍 | PID のオーバーシュート 38%、LQR・ANN はほぼ 0 |
| E5 ノイズ | SNN の整定時間 1.96 s、制御入力の大きさは PID 0.67・SNN 0.43・LQR 0.11 |
| E6 制御周期 | 20 ms で SNN は不成功（10 ms の LQR を模倣したため）、2 ms で SNN の締め切り超過 0.1%（予算 20%） |
| E7 規模 | 1 回の時間：PID・LQR 約 1 μs、ANN(N=32) 18 μs、SNN(N=32, K=20) 87 μs。N=8・16 の SNN は定常偏差 0.026〜0.054 で不成功 |
| F1 シナプス | N=128・密度 0.05・発火率 0.02：イベント駆動 485 μs ＜ NumPy の密行列 575 μs ＜ 純 Python の密行列 10.7 ms。密度 1・発火率 0.74：**NumPy の密行列 602 μs ＜ イベント駆動 8.7 ms** |
| F2・F3 | 開ループの誤差（N=32）：ANN 0.038・RNN 0.043・SNN 0.42 N·m。条件 C（演算数 ≤ 2000）でも ANN が最良。SNN は開ループの誤差が大きいが、閉ループでは成功する条件がある |
| C1〜C5・A・B | H・I 節 |

**特定の手法が常に優れる結果にはなっていない**（重力では PID、整定では LQR・ANN、低い発火率ではイベント駆動、高い発火率・密な結合では NumPy の密行列）。

## R. 計算量評価

Notebook 第3.0章に 16 アルゴリズムの入力サイズ・時間・空間計算量の表（SNN は密 K·N²、イベント駆動 K·N + S·f を区別し、「SNN が常に小さい」とは書かない）。
実測：中央値・p95・最大・CPU 時間・tracemalloc（Python が確保した分だけと明記）・パラメータの数・演算数（estimate_operation_count）・スパイク数・
締め切り超過率。演算数・発火数をエネルギーとして報告しない。通常の Python・WSL の計測はハードリアルタイムの保証ではないと明記。

## S. 選択研究ルート

A（Language）・B（Planning、旧 C を含む）・E（Motor Control）・F（Neuromorphic）。旧 D は Stage 4。E・F 共通の 4 関数は第2N章で 1 回だけ定義。

## T. 学生実装関数と参照実装の行数

| 区分 | 関数（参照実装の行数） | 合計 |
| --- | --- | --- |
| コア（全員） | normalize_command 5・rule_based_interpret 32・evaluate_predictions 45・reconstruct_plan 12・bfs_plan 24・dijkstra_plan 29・validate_action_sequence 61 | 208 |
| A | levenshtein_distance 9・build_tfidf_index 12・cosine_similarity 8・retrieve_command 26 | 55 |
| B | template_plan 27・astar_plan 30・nearest_neighbor_task_order 10・exhaustive_task_order 11 | 78 |
| E | plant_step 7・pid_step 8・lqr_step 3・evaluate_controller 40 ＋ 共通 4 | 112 |
| 共通（E・F） | ann_forward 15・lif_step 15・decode_spikes 5・snn_step 19 | 54 |
| F | 共通 4 ＋ rnn_step 4・event_driven_synapse 8・estimate_operation_count 18 | 84 |
| 発展 | compare_llm_outputs 20・dp_task_order 28・two_opt_task_order 16・pareto_front 13 | 77 |

1 ルートを選んだ場合の必須：**11〜15 関数・263〜320 行**（コア＋A 11・263、コア＋B 11・286、コア＋E 15・320、コア＋F 14・292）。コア＋E・F（18 関数・350 行）は選択的な発展の構成で、全チームには求めない（教員の判断）。最長は validate_action_sequence（61 行）。

## U. Notebook の章・セル・確認セル

230 セル（Markdown 153・コード 77）。Stage 0（目次・ロードマップ・ルート選択表・設定）、Stage 1（第1.1〜1.8章）、Stage 2（2A.1〜2A.3・2B.1〜2B.2・2E.1〜2E.3・2N・2F）、
Stage 3（3.0・3A・3B・3E・3F・3P）、Stage 4（4.1・4.2）、Stage 5（5.1）。各章の冒頭に区分・前提の関数・学習目標・実験・評価指標・次の章の表。動作確認 17 か所（約 160 項目）。

## V. 教員提供モジュール

robotdata・robotenv・robotsafety・robotbackend・robotllm・robotbench・robotcheck・robotviz・robotmujoco・robotcontrol・robotneuro（11、2,564 行）。
学生の関数は引数で受け取り、完成解答を含まない（配布物の生成時に参照実装との 3 行一致を検査）。LQR のゲインの計算（Riccati）・出力層のリッジ回帰・
密行列のシナプスの基準・LQR の制御則による教師データの生成（scripts/、配布しない）は教員側。**注意**：lqr_step（3 行）は制御則の式そのもので、
教師データの生成スクリプト（公開リポジトリの scripts/）に同じ式がある。

## W. 学生用テスト

153 テスト（test_nlp・test_planning・test_safety・test_control・test_neural・test_optional・test_data・test_backend）。期待値は手計算、別の方法（状態の列挙＋
Bellman–Ford 型の緩和、編集のグラフの探索、全列挙による Pareto の定義）、または不変条件。制御器固有：ゼロ誤差・符号・状態の更新・閾値とリセット・デコード・
初期化・NaN と発散・飽和・制御周期と内部時間刻み・演算数・同じ seed での再現性。

## X. Mutation testing

学生の誤り 96（30 関数すべて。同値の候補 2：norm_no_typecheck・twoopt_alias）、教員提供の誤り 6。最終の実行（2026-12-01 22:51、3 並列、メモリ上限 2 GB、
記録 `teacher_audit/f5/mutations/`・`reference_check_20261201_225107.json`）：**同値の候補を除く 94 件すべてを unittest と Notebook の両方で検出**、
同値の候補 2 は検出されない（想定どおり）、教員提供 6/6 を検出、**判定保留 0**。検出の内訳：失敗 97、例外 2、メモリ上限 1（rec_no_cycle_guard）、
Notebook のセルの例外 1。途中の実行で検出漏れ（7 件）を見つけ、テストと確認セルを補強してから全件を再実行した。

## Y. 状態の検証

| 状態 | unittest（153） | Notebook |
| --- | --- | --- |
| A（全部未実装） | 成功（スキップ 192 件の小テスト） | [OK] 0・[NG] 0・[エラー] 0・例外 0 |
| コアのみ | 成功 | [OK] 61・[NG] 0、コアの実験 C1〜C5 の表あり |
| コア＋A／B／E／F／E・F | 成功 | [NG] 0・[エラー] 0、それぞれのルートの実験の表あり |
| C（全部） | 成功（スキップ 0） | [OK] 160・[未実装] 0、全実験の表あり。matplotlib なし・親フォルダからも同じ |

ルートの独立性：コア＋1 ルートでそのルートの実験がすべて動く（E と F は共通の 4 関数に依存）。実際の LLM・MuJoCo（Notebook の中）・実機は未実施。

## Z. Windows ネイティブと WSL

WSL（Python 3.12.3）：unittest・Notebook（nbclient）すべて。Windows ネイティブ（Python 3.12.4）：**最終の ZIP を展開したもので** unittest の State A・State C
（153 テスト）が成功（終了コード 0、`-B` でキャッシュを書かない）。Windows の Python に nbclient・ipykernel がないため、**Windows での Notebook の実行は未検証**。Windows では確認の時間の上限（SIGALRM）が働かない。

## AA. ZIP

44 ファイル、196,537 B（展開後 約 0.6 MB）、SHA-256 `e49676da…c6158`。同じ内容から 3 回作り**バイト単位で一致**。ファイルの一覧・各 SHA-256 は
`dist/f5-generative-ai-robotics-starter_manifest.txt`。Notebook の出力なし、教員用のメタデータなし、CLAUDE.md・solutions・scripts・docs なし。

## AB. ZIP 単独のオフライン検証

`mktemp -d` の新しいフォルダに展開（rm は使っていない）。`unshare -rn` の別のネットワーク名前空間（loopback だけ）で、外部への接続が errno 101・
DNS 失敗になることを確認してから実行。unittest State A・C、import 11 モジュール、Notebook State A・C（参照実装はメモリ上の一時コピーにだけ差し込み）、
**すべて終了コード 0**、[NG]・[エラー]・例外・タイムアウト・カーネル停止なし。展開したファイル・配布 ZIP・Git の Notebook の SHA-256 は変化なし。
記録：`teacher_audit/f5/zip_standalone_check/`。

## AC. T018 の模擬導入

本物と同じハッシュの管理スクリプト（install_team_starters.py `ee073799…`・create_team_repositories.py `3c25f5f4…`）を一時フォルダにコピーし、T018 の clone に導入。
dry-run・apply・check・再 apply（スキップ）すべて終了コード 0。導入時の import 11 モジュール・テスト 153（成功）。README の置き換え 3 か所・チーム情報・
「担当サブテーマ：未確定」・開発状況・.gitignore（.env を含む）・STARTER_ORIGIN.md を確認。git archive の 45 ファイルだけで unittest・Notebook が終了コード 0。
模擬導入のためだけに一時コピーの approved を true にした。**本物の T018 は変化なし**（HEAD 4087d8e、コミット 1、変更 0）。

## AD. 管理テスト

管理スクリプト・管理ファイルは変更していない（ハッシュ照合）。管理システムの検証の範囲：main_notebook の未実装の数（30）・出力なし・禁止ファイル／文字列・
JSON／CSV の構文・import・学生用テスト。

## AE. ローカルコミットと Git 履歴の監査

b73c20b（データ・教員提供モジュール）、a04a50c（Notebook・学生向け文書・親 README の F5 の行）、b7ce29e（テスト・検証スクリプト）、docs のコミット。
新規のコミットに参照実装の 3 行一致・秘密情報の形・Notebook の出力・教員環境のパス（配布物）・ZIP・solutions はない。mainへの直接コミット・push はしていない。

## AF. 既存資産の保護

作業開始時の記録（`teacher_audit/f5/baseline_start.txt`）と照合し、24 チームのリポジトリ（HEAD・変更・remote）、teams.json・starter_packages.json・
starter_installations.json・TEAM_REPOSITORIES.md・team_repositories.csv・workspace・管理スクリプトとテスト、teacher_private、teacher_audit/d3、
programming-lab-algo・programming-lab-maze、snn_agent（git status のハッシュ）、承認済みの各 ZIP、Starter リポジトリの既存ブランチと main がすべて同じ。

## AG. ディスク容量の推移（C ドライブ）

開始 7.5 GB → 検証中の最小 約 7.2 GB → 終了時 約 7.7 GB（2 GB 未満・500 MB 未満にはならなかった）。記録：`teacher_audit/f5/disk_log.txt`（30 秒ごと）。

## AH. 難易度の提案（教員の承認待ち）

現在：概念 ★★☆☆☆〜・実装 ★★★☆☆・総合 ★★★★☆（※1、最小構成）。提案：**概念 ★★★★☆、実装 ★★★☆☆、総合 ★★★★☆**。根拠：必須 11〜15 関数・
263〜320 行（1 ルート。E・F の両方は発展の構成で 350 行）、必須の実験はコア 5＋ルート 3〜7、制御の階層・二層の安全・目的関数の違い・（E・F）制御理論とスパイクの符号化の理解が必要。
LLM・MuJoCo・実機の導入の負荷は含めない。Route E・F は他のルートより重い（E は 15 関数・320 行）。

## AI. 未確認事項と既知の制約

- ライブの LLM（RQ7）・学生の環境での MuJoCo・実機（RQ10）は未検証。Windows での Notebook の実行は未検証。
- データは合成（assistant_authored を含む、教員のレビュー前）。ルールベースの評価は楽観的。
- PID は手で調整、LQR は計算したゲインで、調整の条件が違う。ANN・SNN は出力層だけを学習し、SNN の結果は τ・dt・K に強く依存する。
- 教員提供の強制チェックと Mock 環境の状態遷移のコードは学生から見えるので、validate_action_sequence の一部に流用される余地がある（理由コードの体系は別）。
- lqr_step は 3 行の式で、同じ式が公開の scripts/ にある。
- 障害物は離散的なモデルの中だけ。MuJoCo のモデルは教育用で、実機の形状・自由度・動特性と違う。

## AJ. 教員に判断してほしい事項

1. 承認するか（このままの ZIP、または修正の指示）。
2. 難易度（概念 ★4・実装 ★3・総合 ★4）と親 README の ※1 の書き換え。
3. 共通必須コアの範囲（7 関数）と、各ルートの必須の数（E 15 は多いか）。
4. assistant_authored のデータを教員がレビューして承認するか（必要なら名称の変更）。
5. MuJoCo を学生の環境に入れるか、Route E の実機（機種・制御モード・安全設備）をいつ確認するか。
6. LLM の API の利用（料金・許可の手順・記録の保存先）。
7. snn_agent の Python を MuJoCo の検証に借用した扱いを認めるか（今後は別の環境を用意するか）。
8. subtheme_undecided=true（研究ルートは学生が選ぶ）でよいか。

## AK. 正式登録用 JSON 候補（starter_packages.json の "F5"。**未登録**）

```json
{
 "version": "1.0",
 "source_directory": "f5-open-research-project",
 "zip_path": "f5-open-research-project/dist/f5-generative-ai-robotics-starter.zip",
 "sha256": "e49676da34dc7e77580cada0b777ec5e9bc2cdeae948c1a32806a81320bc6158",
 "merge_commit": null,
 "pull_request": null,
 "expected_file_count": 44,
 "expected_zip_bytes": 196537,
 "zip_root": "f5-generative-ai-robotics-starter",
 "main_notebook": "F5_generative_ai_robotics_starter.ipynb",
 "expected_student_functions": 30,
 "has_tests": true,
 "subtheme_undecided": true,
 "approved": false,
 "readme_replacements": [
  {"old": "GitHub（または LMS の ZIP）から取得したファイルと Python だけで進められます。", "new": "このチーム専用リポジトリのファイルと Python だけで進められます。"},
  {"old": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このフォルダ（`f5-open-research-project`、ZIP の場合は `f5-generative-ai-robotics-starter`）を開く。",
   "new": "2. **フォルダを開く**：VS Code の「ファイル → フォルダーを開く」で、このリポジトリのフォルダ（clone したフォルダ）を開く。"},
  {"old": "```text\nf5-open-research-project/\n", "new": "```text\n（このリポジトリ）/\n"}
 ],
 "max_uncompressed_bytes": 5000000
}
```

merge_commit・pull_request は未確定（存在しない番号を書かない）。同じ内容は `teacher_audit/f5/starter_packages_F5_candidate.json`。

## AL. 正式承認後の作業予定

1. 教員の指示に応じた修正（その場合は ZIP の SHA が変わるので再検証）。2. 難易度・親 README の更新、承認のコミット。3. push・PR・merge（教員の指示の後）。
4. starter_packages.json に登録（merge_commit・PR 番号・approved=true）、teams.json の F5 の改訂状況。5. T018 に導入（dry-run → apply → check）。
6. 管理表の更新と記録。

## 教員レビューの結果と正式承認前の最終確認（2026-12-01）

### 教員の判断（反映済み・学生配布物は変更なし）

- 採用：単一 Notebook・Stage 0〜5・230 セル・学生実装 30 関数、共通必須コア 7、Route A・B・E・F、Route E の必須 15 関数・320 行。
  **Route E＋F（18 関数）は選択的な発展の構成**で、全チームには求めない。
- 難易度：**概念 ★4・実装 ★3・総合 ★4**（親 README の変更は正式承認のコミットで行う）。正式トピック名・研究タイトルは変えない。subtheme_undecided=true。
  教科書のサンプルコードは求めない。管理スクリプトは変えない。
- 生成 AI と制御：現在の階層（生成 AI は高次の目標・構造化タスク・動作系列だけ。検証を経て実行）と動作レパートリー（HOME・MOVE・GRASP・LIFT・PLACE・RELEASE）を採用。
  生成された任意のコード・制御信号を直接実行する経路は設けない。
- 制御器の比較：PID・LQR・ANN・SNN を維持。ANN・SNN の学習条件（出力層だけ、LQR の模倣）、PID の積分補償、調整の方法の違いは**結果の解釈の制約**。
  **SNN が一般に優れる・劣るという結論は出さない。**LQI・重力補償・学習条件と違う外乱への適応・制御性能と計算資源の Pareto 分析は独自研究の発展候補（新しい必須課題は追加しない）。
- 計算資源：現在の評価（時間・空間計算量、実測時間、メモリ、演算数、発火数、deadline miss rate）を維持。演算数・発火数を消費電力と同一視しない。
  tracemalloc の範囲（ネイティブのメモリを含まない）、ハードリアルタイム性の制約を維持。
- assistant_authored：AI 生成の合成データを採用する方針は承認。**実物の教員レビューは未完了**。レビュー用ページ（非公開の Artifact、データは変更せず提示だけ）：
  https://claude.ai/artifact/GP5tu6dxp1nxkZyqoCPkaT （同じ HTML は teacher_audit/f5/data_review/）。135 件（benchmark 61・robustness 24・e2e 22・tiny 12・small 9・
  candidates 7）、重複の検査はすべて 0。
- MuJoCo：教育用のモデルを採用（直交ロボットは多関節アームでも PiPER の Digital Twin でもない）。学生の環境への導入は後日判断。多関節アームのシミュレーションと
  実機の接続は今後の発展研究。機種・SDK・制御モード・安全設備の確認まで実機を接続・動作させない。snn_agent の Python の読み取り専用の借用は今回の検証として認める
  （学生教材の実行時の依存関係にはしない。配布物は snn_agent に依存しない）。
- ライブ LLM：任意の発展課題。API は教員の事前許可が必要。API キー・個人情報・秘密情報を Git・実験記録に含めない。料金・上限・記録の保存先は利用前に決める。今回 API は呼んでいない。

### 既知の制約（教員が認めたもの）

- lqr_step の制御則（3 行）が教師データの生成スクリプト（`scripts/make_control_data.py`、公開リポジトリ、配布 ZIP には入らない）にもある。標準の制御則を学ぶことが目的なので、隠すための改訂はしない。
- 教員提供の強制安全チェック（robotsafety）と Mock 環境の状態遷移（robotenv._apply）は学生が閲覧できる。
- 上記以外の学生課題の完成解答は、新規の Git 履歴（5 コミット・ファイルの 72 版）と配布 ZIP（44 ファイル）に含まれていない（参照実装との 3 行一致・短い関数の全体一致を検査、2026-12-01 23:0x）。

### 最終確認の結果（読み取り専用の確認と管理テスト）

| 項目 | 結果 |
| --- | --- |
| ローカルコミット（main..HEAD） | 5：b73c20b09da7・a04a50c5b379・b7ce29ef14f5・2fd1d08593f4・ccbac26afdf6（この記録の追加で 6） |
| HEAD | ccbac26afdf62230883df1752e691ace7e0160b6（feature/f5-integrated-starter。この記録のコミットの前） |
| main・origin/main | どちらも 7b1425286d7b490b84d92b50a4729e1cd740228f（変更なし） |
| 作業ツリー | クリーン（Git 管理外：dist/・solutions/・scripts/__pycache__/） |
| 承認候補 ZIP | 44 ファイル・196,537 B・SHA-256 e49676da…c6158。今のソースから作る配布ファイルと中身が同じ。学生課題 30 |
| Mutation の記録 | 102 件すべて、今のファイル・誤りのコード・検証スクリプトの指紋と一致（再実行なし） |
| 管理テスト 48 件 | `python3 -B -m unittest test_create_team_repositories test_install_team_starters`：**48 件成功（終了コード 0、8.9 秒）**。実行の前後で管理ファイル・24 チームは変化なし（記録 teacher_audit/f5/management_tests_48.log） |
| バックグラウンドのシェル | 残っていない |
| C ドライブ | 7,728,201,728 B（2026-12-01T23:07:56+09:00） |

### 正式承認を妨げる未解決事項

- **assistant_authored のデータの実物の教員レビュー**（ページは用意済み。承認の条件にするかは教員の判断）。
- それ以外の技術的な未解決事項はない（学生配布物の変更が必要な点は見つかっていない）。

## 正式承認（2026-12-01 JST）

- **承認日**：2026-12-01（日本時間）。**教員が F5 Integrated Starter v1.0 を正式に承認した。**
- **承認対象 ZIP**：`f5-open-research-project/dist/f5-generative-ai-robotics-starter.zip`、44 ファイル、196,537 B、
  SHA-256 `e49676da34dc7e77580cada0b777ec5e9bc2cdeae948c1a32806a81320bc6158`、ZIP ルート f5-generative-ai-robotics-starter、メインの Notebook
  F5_generative_ai_robotics_starter.ipynb（230 セル、学生実装課題 30＝共通必須コア 7・ルート別の必須 19・発展 4）、教員提供モジュール 11、配布テスト 153。
- **難易度**：概念 ★★★★☆・実装 ★★★☆☆・総合 ★★★★☆（親 README の表と ※1 を更新）。
- **教員の判断**：正式トピック名・ディレクトリ名・研究タイトルは変えない。単一 Notebook・Stage 0〜5・30 関数・コア 7・Route A/B/E/F・Stage 4（MuJoCo・実機への展開）・
  Stage 5（独自研究）を採用。実装の負荷（コアのみ 7・208 行、A 11・263、B 11・286、E 15・320、F 14・292、E＋F 18・350）を承認し、E＋F は選択の発展構成。
  各チームはコアと少なくとも 1 ルート。生成 AI とロボット制御の階層・動作プリミティブ（HOME・MOVE・GRASP・LIFT・PLACE・RELEASE）を採用し、任意のコード・制御信号を直接
  実行する経路は設けない。Route E・F（PID・LQR・ANN・RNN・SNN、密行列とイベント駆動）を採用し、特定の制御器が優れるという結論を前提にしない。MuJoCo の教育用モデル
  （直交ロボット・1 自由度の関節。多関節アーム・PiPER の Digital Twin ではない）を採用し、学生の環境への導入は選択。subtheme_undecided=true。
- **assistant_authored の最終監査**：Claude Code が 135 件を確認し、重大な期待ラベルの誤り・安全性の誤り・ライセンスの問題はなかった（教員本人の全件レビューではない）。
  記録：`teacher_audit/f5/assistant_authored_final_audit.md`。
- **既存の検証の再利用の根拠**：承認の時点の HEAD 95f9f14 で、ZIP の中身が今のソースから作る配布ファイルと同じ、Mutation の記録 102 件すべての指紋（配布物の全ファイル・
  誤りのコード・検証スクリプトの SHA-256）が一致（94/94・同値 2・教員提供 6/6・判定保留 0）。10 条件の検証・ZIP 単独のオフライン検証・Windows の unittest・T018 の
  模擬導入・管理テスト 48/48 は同じ配布物に対する結果。大規模な再実行はしていない。
- **既知の制約**：lqr_step の式が教師データの生成スクリプト（配布物の外）にもある。強制安全チェックと Mock の状態遷移は学生が閲覧できる。旧履歴 7e2966d のデモのコードは書き換えない。
- **未検証**：Windows ネイティブでの Notebook の実行、ライブの LLM、学生の環境の MuJoCo、実機、学生による実際の利用・GitHub からの clone。
- **実機は接続・動作させていない。**API は呼んでいない。snn_agent は変更・複製していない（MuJoCo の検証で Python を読み取り専用で借用しただけ）。
